#!/usr/bin/env python3
"""Caixa montada a partir do estado salvo (sem direção pela embalagem da home), com as regras reais do WebKit/Safari.

Conferido no WebKit real: drawImage fora dos limites NÃO lança; quem lança
IndexSizeError é getImageData/createImageData com dimensão zero, arc/ellipse
com raio negativo, createRadialGradient com raio negativo e addColorStop fora
de [0,1]. Este teste emula essas regras (e também destino/fonte zero em
drawImage/createPattern, que no iPhone viram canvas inválido) e cobre:
- os caminhos da home animada;
- o caso do Diego: perfume cartucho vinho 30 ml, arte botânica, placa clara
  no verso, vindo da home com autosave pré-existente;
- estado salvo degenerado com lgSize=0 e logo (drawLogo com destino 0x0);
- montagem animada (fold 0/.5/1) e berço/frasco visível.
Requer servidor local (testes/servidor_local.py).
"""
import json
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get('HA_URL', 'http://127.0.0.1:8765/criar?ha-test=1')
SHOT = os.environ.get('HA_SHOT', '')

STRICT = r"""
window.__errs=[];
(function(){
  const P=CanvasRenderingContext2D.prototype;
  const bad=(api,args)=>{window.__errs.push([api,...args]);
    throw new DOMException('The index is not in the allowed range.','IndexSizeError')};
  const od=P.drawImage;
  P.drawImage=function(...a){
    const src=a[0];
    if(src && (src.width===0 || src.height===0)) bad('drawImage-src-zero',[src.width,src.height]);
    if(a.length===3 && src && src.width!=null && !(src.width>0&&src.height>0)) bad('drawImage-src',[src.width,src.height]);
    if(a.length===5 && !(a[3]>0&&a[4]>0)) bad('drawImage-dest',[a[3],a[4]]);
    if(a.length>=9){
      const [sx,sy,sw,sh,dx,dy,dw,dh]=a.slice(1,9);
      if(!(sw>0&&sh>0&&dw>0&&dh>0)) bad('drawImage-rect',[sx,sy,sw,sh,dw,dh]);
      if(src && src.width!=null && (sx<-0.01||sy<-0.01||sx+sw>src.width+0.01||sy+sh>src.height+0.01))
        bad('drawImage-fora',[sx,sy,sw,sh,src.width,src.height]);
    }
    return od.apply(this,a);
  };
  const og=P.getImageData;
  P.getImageData=function(x,y,w,h){if(!(w!==0&&h!==0))bad('getImageData',[x,y,w,h]);return og.apply(this,arguments)};
  const oc=P.createImageData;
  P.createImageData=function(...a){const w=a[0]&&a[0].width!=null?a[0].width:a[0],h=a[0]&&a[0].height!=null?a[0].height:a[1];
    if(!(w>0&&h>0))bad('createImageData',[w,h]);return oc.apply(this,a)};
  const oa=P.arc;
  P.arc=function(x,y,r,...rest){if(r<0)bad('arc',[r]);return oa.call(this,x,y,r,...rest)};
  const oe=P.ellipse;
  P.ellipse=function(x,y,rx,ry,...rest){if(rx<0||ry<0)bad('ellipse',[rx,ry]);return oe.call(this,x,y,rx,ry,...rest)};
  const orad=P.createRadialGradient;
  P.createRadialGradient=function(x0,y0,r0,x1,y1,r1){if(r0<0||r1<0)bad('radial',[r0,r1]);
    const g=orad.apply(this,arguments),oas=g.addColorStop.bind(g);
    g.addColorStop=(o,c)=>{if(!(o>=0&&o<=1))bad('addColorStop',[o]);return oas(o,c)};return g};
  const olin=P.createLinearGradient;
  P.createLinearGradient=function(...a){const g=olin.apply(this,a),oas=g.addColorStop.bind(g);
    g.addColorStop=(o,c)=>{if(!(o>=0&&o<=1))bad('addColorStop',[o]);return oas(o,c)};return g};
  const opat=P.createPattern;
  P.createPattern=function(src,rep){if(src&&(src.width===0||src.height===0))bad('createPattern-zero',[src.width,src.height]);
    return opat.apply(this,arguments)};
})();
"""

# Estado o mais próximo da captura do Diego (perfume cartucho vinho 30 ml).
CAPTURA = {
    'cat': 'perfume', 'sz': 0, 'dh': 9.4, 'dw': 5.4, 'dd': 2.8,
    'model': 'cartucho', 'b1': 'Maison', 'b2': 'Henry', 'mono': 'MH',
    'name': 'Velvet Gold', 'sub': 'Collection Maria Helena',
    'vol': '30 ML', 'type': 'EAU DE PARFUM',
    'base': '#4a0f1d', 'vein': '#7a2a3a', 'acc': '#d8b062', 'lab': '#330913',
    'bd': 'folhas_ouro', 'corner': 'floral', 'frame': 'medalhao',
    'finish': 'foil', 'fx': 'ouro', 'backPlate': 'rounded',
    'backPlateColor': '#ffffff', 'backPlateOpacity': 88,
    'ins': True, 'see3d': True,
}

# Logo PNG 1x1 válido para o caso degenerado lgSize=0.
LOGO_1PX = ('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwC'
            'AAAAC0lEQVR42mP8Xw8AAwMCAO+ip1sAAAAASUVORK5CYII=')

# Sem parâmetros de modelo: cada caso entra pelo estado salvo no aparelho,
# como quem toca em "Criar embalagem" na animação e cai no editor genérico.
PATHS = [
    ('perfume-captura', '', CAPTURA),
    ('perfume-lgSize0', '', {**CAPTURA, 'lgSize': 0, 'logo': LOGO_1PX, 'lgTint': True}),
    ('cilindrica', '', {'cat': 'perfume', 'model': 'cilindrica'}),
    ('bandeja-tampa', '', {'cat': 'vela', 'model': 'auto_aberta', 'tampaOn': True}),
    ('natal-tubo', '', {'cat': 'perfume', 'model': 'cilindrica', 'bd': 'natal_noel'}),
    ('natal-bandeja', '', {'cat': 'vela', 'model': 'auto_aberta', 'tampaOn': True, 'bd': 'natal_noel'}),
]

fails = 0
with sync_playwright() as p:
    browser = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for name, q, autosave in PATHS:
        ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                                  device_scale_factor=3, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        pageerrors = []
        page.on('pageerror', lambda e: pageerrors.append(str(e)))
        page.add_init_script(STRICT)
        if autosave is not None:
            page.add_init_script(
                "localStorage.setItem('henry_seen','1');"
                "localStorage.setItem('atelie_caixas_v1', %s)" % json.dumps(json.dumps(autosave)))
        page.goto(BASE + ('&' + q if q else ''), wait_until='domcontentloaded')
        page.wait_for_timeout(3500)
        page.evaluate("document.querySelector('[data-v=\"3d\"]').click()")
        page.wait_for_timeout(3500)
        # Montagem animada + berço/frasco: dobra e desdobra sem lançar.
        page.evaluate("""(()=>{try{__HA.fold(0);__HA.fold(.5);__HA.fold(1)}catch(e){window.__errs.push(['fold',String(e&&e.message||e)])}})()""")
        page.wait_for_timeout(800)
        info = page.evaluate("""(()=>({mesh:!!(window.__HA&&__HA.r3()&&__HA.r3().mesh),
            model:window.__HA?__HA.S.model:'?', lgSize:window.__HA?__HA.S.lgSize:'?',
            h3:document.getElementById('h3')?document.getElementById('h3').textContent:'',
            errs:window.__errs}))()""")
        ok = info['mesh'] and not info['errs'] and not pageerrors
        print(('PASSOU' if ok else 'FALHOU'), name, info, pageerrors[:1])
        fails += 0 if ok else 1
        if SHOT and name == 'perfume-captura':
            page.screenshot(path=SHOT)
        ctx.close()
    browser.close()

assert fails == 0, f'{fails} caminho(s) da home quebraram a Caixa montada'
print('PASSOU: Caixa montada monta em todos os caminhos (regras do WebKit)')
