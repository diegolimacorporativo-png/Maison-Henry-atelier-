#!/usr/bin/env python3
"""Caixa montada vindo da home 3D, com a regra do Safari/WebKit.

O Safari lança IndexSizeError quando o retângulo fonte do drawImage passa
do canvas, nem que seja por arredondamento (<1 px); o Chrome só recorta.
Isso quebrava a Caixa montada da cilíndrica e da bandeja com tampa (crop0
recortava 0,3–0,4 px além da folha). Este teste emula a regra do Safari
(drawImage fora dos limites lança) e confere os caminhos da home animada:
a malha 3D precisa montar, sem erro de página e sem recorte fora do canvas.
Requer servidor local (testes/servidor_local.py).
"""
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get('HA_URL', 'http://127.0.0.1:8765/criar?ha-test=1')

STRICT = r"""
window.__errs=[];
(function(){
  const P=CanvasRenderingContext2D.prototype, od=P.drawImage;
  P.drawImage=function(...a){
    const src=a[0];
    if(a.length>=9 && src && src.width!=null){
      const [sx,sy,sw,sh]=a.slice(1,5);
      if(!(sw>0&&sh>0) || sx<0||sy<0||sx+sw>src.width+0.01||sy+sh>src.height+0.01){
        window.__errs.push([sx,sy,sw,sh,src.width,src.height]);
        throw new DOMException('The index is not in the allowed range.','IndexSizeError');
      }
    }
    return od.apply(this,a);
  };
})();
"""

PATHS = [
    ('perfume', 'modelo=cartucho&categoria=perfume&cor=bordo&textura=liso'),
    ('cilindrica', 'modelo=cilindrica&categoria=perfume&cor=verde&textura=liso'),
    ('bandeja-tampa', 'modelo=bandeja-tampa&categoria=vela&cor=bordo&textura=liso'),
    ('natal-tubo', 'modelo=natal-tubo&categoria=perfume&cor=verde&textura=liso'),
    ('natal-bandeja', 'modelo=natal-bandeja&categoria=vela&cor=bordo&textura=liso'),
]

fails = 0
with sync_playwright() as p:
    browser = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for name, q in PATHS:
        ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                                  device_scale_factor=3, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        pageerrors = []
        page.on('pageerror', lambda e: pageerrors.append(str(e)))
        page.add_init_script(STRICT)
        page.goto(BASE + '&' + q, wait_until='domcontentloaded')
        page.wait_for_timeout(3500)
        page.evaluate("document.querySelector('[data-v=\"3d\"]').click()")
        page.wait_for_timeout(3500)
        info = page.evaluate("""(()=>({mesh:!!(window.__HA&&__HA.r3()&&__HA.r3().mesh),
            model:window.__HA?__HA.S.model:'?', errs:window.__errs}))()""")
        ok = info['mesh'] and not info['errs'] and not pageerrors
        print(('PASSOU' if ok else 'FALHOU'), name, info, pageerrors[:1])
        fails += 0 if ok else 1
        ctx.close()
    browser.close()

assert fails == 0, f'{fails} caminho(s) da home quebraram a Caixa montada'
print('PASSOU: Caixa montada monta em todos os caminhos (regra do Safari)')
