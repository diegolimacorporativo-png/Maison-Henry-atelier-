# Edição do logo enviado: recortar (4 bordas), mover X/Y, girar e opacidade.
# Vale onde drawLogo é usado: frente, verso, tampa e rótulo. Padrões neutros
# reproduzem o desenho anterior; projetos antigos (sem os campos) abrem neutros.
import base64
import os
import urllib.request
from playwright.sync_api import sync_playwright

URL = os.environ.get('HA_URL', 'http://localhost:8765/atelie.html?ha-test=1')
OUT = os.environ.get('HA_OUT', '/tmp/henry-atelier-amostras')
os.makedirs(OUT, exist_ok=True)
R = []
def ok(n, c, i=''):
    R.append(bool(c)); print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    # jsPDF vem de CDN no site; baixa via Python e serve por interceptação
    # (mesmo truque de teste_molde_dividido_a4.py), sem depender do Chromium.
    for u in ['https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js',
              'https://cdn.jsdelivr.net/npm/jspdf@2.5.1/dist/jspdf.umd.min.js']:
        try:
            lib = urllib.request.urlopen(u, timeout=20).read()
            pg.route('**/jspdf.umd.min.js',
                     lambda r, req=None, _lib=lib: r.fulfill(body=_lib, content_type='application/javascript'))
            break
        except Exception:
            pass
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(1400)

    # logo de teste 400x200: esquerda vermelha, direita azul, faixa verde embaixo
    pg.evaluate("""async () => {
      const cv=document.createElement('canvas'); cv.width=400; cv.height=200;
      const c=cv.getContext('2d');
      c.fillStyle='#d40000'; c.fillRect(0,0,200,200);
      c.fillStyle='#0040d4'; c.fillRect(200,0,200,200);
      c.fillStyle='#00a040'; c.fillRect(0,160,400,40);
      c.fillStyle='#fff'; c.font='bold 44px sans-serif'; c.textAlign='center';
      c.fillText('MH',200,95);
      Object.assign(__HA.S,{logo:cv.toDataURL('image/png'),iconOverLogo:false,lgTint:false,
        lgMode:'full',lgSize:100,lgTop:true,lgBack:true,lgNoBg:false,
        lgCropL:0,lgCropR:0,lgCropT:0,lgCropB:0,lgX:0,lgY:0,lgRot:0,lgOp:100,
        labOn:true,labTpl:'padrao',labW:5.0,labH:7.0,lsIcon:100});
      await new Promise(r=>loadLogo(__HA.S.logo,r)); sync(); __HA.set({});
    }""")
    pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('[data-g=pers]').click()")
    pg.wait_for_timeout(500)

    ids = ['lgCropL','lgCropR','lgCropT','lgCropB','lgX','lgY','lgRot','lgOp',
           'lgRot0','lgEditReset','lgCropPrev']
    ok('controles de edição existem', all(pg.locator('#'+i).count() == 1 for i in ids))
    ok('opacidade 0-100 e giro -180..180',
       pg.get_attribute('#lgOp','max') == '100' and pg.get_attribute('#lgRot','min') == '-180')
    ok('cartão de edição visível com logo', pg.is_visible('#lgEditBox'))

    def panel(fn, w=54, h=94):
        return pg.evaluate("""([fn,w,h])=>{const cv=document.createElement('canvas');
          cv.width=w*6; cv.height=h*6; const c=cv.getContext('2d'); c.scale(6,6);
          c.fillStyle='#fff'; c.fillRect(0,0,w,h); window[fn](c,w,h);
          return cv.toDataURL()}""", [fn, w, h])
    def label():
        return pg.evaluate("""()=>{const cv=document.createElement('canvas');
          cv.width=300; cv.height=420; const c=cv.getContext('2d'); c.scale(6,6);
          drawLabel(c,0,0,50,70); return cv.toDataURL()}""")
    def set_slider(i, v):
        pg.evaluate("""([i,v])=>{const el=document.getElementById(i); el.value=v;
          el.dispatchEvent(new Event('input',{bubbles:true}))}""", [i, v])
        pg.wait_for_timeout(250)

    frente0, verso0, tampa0, rotulo0 = panel('frontPanel'), panel('backPanel'), panel('lidSmall',54,28), label()
    pg.locator('#lgEditBox').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/logo-editavel-antes-iphone.png')
    pg.locator('#lgEditBox').screenshot(path=f'{OUT}/logo-editavel-cartao-antes.png')

    # recortar: metade esquerda fora (45% + margem) -> logoCv encolhe e frente muda
    set_slider('lgCropL', 45); set_slider('lgCropB', 25)
    dims = pg.evaluate("()=>[__HA.logoCv().w,__HA.logoCv().h]")
    ok('recorte reduz o logo preparado', dims[0] < 400 and dims[1] < 200, dims)
    ok('rótulo do recorte mostra %', pg.inner_text('#lgCropLV') == '45%')
    ok('recorte muda frente e rótulo', panel('frontPanel') != frente0 and label() != rotulo0)

    # mover + girar + opacidade
    set_slider('lgX', 20); set_slider('lgY', -15)
    ok('mover muda frente, verso, tampa e rótulo',
       panel('frontPanel') != frente0 and panel('backPanel') != verso0
       and panel('lidSmall',54,28) != tampa0 and label() != rotulo0)
    antes_giro = panel('frontPanel')
    set_slider('lgRot', 30)
    ok('girar 30° muda a frente e mostra graus',
       panel('frontPanel') != antes_giro and pg.inner_text('#lgRotV') == '30°')
    pg.evaluate("document.getElementById('lgRot0').click()"); pg.wait_for_timeout(300)
    ok('botão volta o giro a 0°', pg.evaluate("()=>__HA.S.lgRot") == 0
       and panel('frontPanel') == antes_giro)
    set_slider('lgRot', 12); set_slider('lgOp', 40)
    ok('opacidade 40% muda a frente', panel('frontPanel') != antes_giro)
    pg.locator('#lgEditBox').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/logo-editavel-depois-iphone.png')
    pg.locator('#lgEditBox').screenshot(path=f'{OUT}/logo-editavel-cartao-depois.png')

    # combina com tamanho, tint, modo e lsIcon sem erro
    pg.evaluate("""()=>{Object.assign(__HA.S,{lgSize:130,lgTint:true,lgMode:'crown',lsIcon:160});
      prepLogo(); sync(); __HA.set({})}""")
    pg.wait_for_timeout(400)
    ok('combina com lgSize/lgTint/lgMode/lsIcon',
       len(panel('frontPanel')) > 1000 and len(label()) > 1000)
    pg.evaluate("""()=>{Object.assign(__HA.S,{lgSize:100,lgTint:false,lgMode:'full',lsIcon:100});
      prepLogo(); sync(); __HA.set({})}""")
    pg.wait_for_timeout(400)

    # salvar / recarregar
    pg.wait_for_timeout(600)
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1600)
    vals = pg.evaluate("""()=>[__HA.S.lgCropL,__HA.S.lgCropB,__HA.S.lgX,__HA.S.lgY,__HA.S.lgRot,__HA.S.lgOp,!!__HA.S.logo]""")
    ok('edição sobrevive ao recarregar', vals == [45,25,20,-15,12,40,True], vals)

    # PDF com a edição (jsPDF pode faltar no ambiente de teste: registra, não inventa)
    try:
        data = pg.evaluate("""async()=>await Promise.race([__HA.print.pdf(false),
          new Promise((_,rj)=>setTimeout(()=>rj(new Error('timeout jsPDF/CDN')),20000))])""")
        ok('PDF gerado com logo editado', len(data) > 1000, len(data))
        open(f'{OUT}/logo-editavel.pdf','wb').write(base64.b64decode(data))
    except Exception as e:
        print('PDF não gerado neste ambiente (CDN/jsPDF):', str(e)[:160])

    # reset volta exatamente ao desenho neutro
    pg.evaluate("document.querySelector('[data-g=pers]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('lgEditReset').click()"); pg.wait_for_timeout(500)
    ok('desfazer edição volta aos padrões neutros',
       pg.evaluate("()=>[__HA.S.lgCropL,__HA.S.lgX,__HA.S.lgY,__HA.S.lgRot,__HA.S.lgOp]") == [0,0,0,0,100])
    ok('frente neutra idêntica à de antes da edição', panel('frontPanel') == frente0)
    ok('rótulo neutro idêntico ao de antes da edição', label() == rotulo0)

    # projeto antigo sem os campos: saneamento + padrões neutros
    old = pg.evaluate("""()=>{const st=__HA.clean({logo:__HA.S.logo,lgMode:'full',lgSize:100});
      return [st.lgCropL,st.lgOp,__HA.clean({lgCropL:99,lgRot:999,lgOp:-5}).lgCropL,
              __HA.clean({lgRot:999}).lgRot,__HA.clean({lgOp:-5}).lgOp]}""")
    ok('projeto antigo abre neutro e valores absurdos são limitados',
       old == [None,None,45,180,0] or old == [0,100,45,180,0], old)
    ok('sem erros de página', not errs, errs[:3])
    b.close()

print(f'RESUMO: {sum(R)}/{len(R)}')
raise SystemExit(0 if all(R) else 1)
