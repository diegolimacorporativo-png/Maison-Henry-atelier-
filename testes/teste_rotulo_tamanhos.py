# Tamanhos por elemento do rótulo: marca, nome, tipo, volume/ml, textos
# extras/frase/rodapé e ícone/logo, nos modelos clássico, minimalista e botânico.
import os
from playwright.sync_api import sync_playwright

URL = os.environ.get('HA_URL', 'http://localhost:8765/atelie.html?ha-test=1')
OUT = os.environ.get('HA_OUT', '/tmp/henry-atelier-amostras')
os.makedirs(OUT, exist_ok=True)
R = []
def ok(n, c, i=''):
    R.append(bool(c)); print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

BASE = dict(labOn=True, labTpl='padrao', labW=5.0, labH=7.0, name='Âmbar Dourado',
            vol='120 ML', type='EAU DE PARFUM', labExtra='Notas de baunilha',
            lsAll=100, lsBrand=100, lsName=100, lsType=100, lsVol=100,
            lsExtra=100, lsIcon=100)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1200)
    pg.evaluate("o=>__HA.set(o)", BASE); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('[data-g=rot]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('[data-v=lab]')?.click()"); pg.wait_for_timeout(400)

    ids = ['lsAll', 'lsBrand', 'lsName', 'lsType', 'lsVol', 'lsExtra', 'lsIcon']
    ok('sliders do rótulo existem', all(pg.locator('#' + i).count() == 1 for i in ids))
    ok('ml vai até 300%', pg.get_attribute('#lsVol', 'max') == '300')
    pg.locator('#lsVol').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    pg.screenshot(path=f'{OUT}/rotulo-controles-iphone.png')

    def label_png():
        return pg.evaluate("""()=>{const cv=document.createElement('canvas');cv.width=500;cv.height=700;
          const c=cv.getContext('2d');c.scale(10,10);drawLabel(c,0,0,50,70);return cv.toDataURL()}""")
    antes = label_png()
    pg.evaluate("""()=>{const el=document.getElementById('lsVol');el.value=250;
      el.dispatchEvent(new Event('input',{bubbles:true}))}""")
    pg.wait_for_timeout(400)
    ok('slider do ml mostra 250%', pg.inner_text('#lsVolV') == '250%')
    depois = label_png()
    ok('ml ampliado muda o desenho do rótulo', antes != depois)
    pg.evaluate("o=>__HA.set(o)", dict(lsBrand=160, lsName=170, lsType=160,
                                        lsExtra=160, lsIcon=180))
    pg.wait_for_timeout(300)
    ok('marca/nome/tipo/extra/ícone ampliados mudam o desenho', label_png() != depois)

    for tpl in ['minimal', 'botanico', 'padrao']:
        pg.evaluate("o=>__HA.set(o)", dict(labTpl=tpl)); pg.wait_for_timeout(300)
        ok(f'modelo {tpl} desenha sem erro', len(label_png()) > 1000)
    pg.screenshot(path=f'{OUT}/rotulo-ampliado-iphone.png')

    # salvamento e reabertura: estado vai para o localStorage e volta igual
    pg.evaluate("o=>__HA.set(o)", dict(labTpl='padrao')); pg.wait_for_timeout(600)
    pg.reload(); pg.wait_for_timeout(1200)
    vals = pg.evaluate("()=>[document.getElementById('lsVol').value,"
                       "document.getElementById('lsIcon').value,"
                       "document.getElementById('lsVolV').textContent]")
    ok('tamanhos sobrevivem ao recarregar', vals == ['250', '180', '250%'], vals)

    pg.evaluate("document.querySelector('[data-g=rot]').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('lsReset').click()"); pg.wait_for_timeout(300)
    ok('botão volta aos tamanhos normais',
       pg.evaluate("()=>document.getElementById('lsVol').value") == '100')
    ok('sem erros de página', not errs, errs[:3])
    b.close()

print(f'RESUMO: {sum(R)}/{len(R)}')
raise SystemExit(0 if all(R) else 1)
