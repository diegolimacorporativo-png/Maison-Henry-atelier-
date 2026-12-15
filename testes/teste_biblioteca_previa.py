# Prévia 3D dos cartões da Biblioteca: sem a foto de reserva atrás quando o 3D funciona e sem a montagem do editor na foto.
import os
from playwright.sync_api import sync_playwright
U=os.environ.get("HA_URL","http://localhost:8768/")
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(U+'criar');pg.wait_for_timeout(4000)
    pg.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Caixa montada'&&b.offsetParent).click()");pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const r=document.getElementById('fold3d');r.value=85;r.dispatchEvent(new Event('input'))}");pg.wait_for_timeout(1500)
    pg.goto(U+'biblioteca');pg.wait_for_timeout(4000);pg.fill('#libQ','mármore');pg.wait_for_timeout(1500)
    pg.locator('.libCard').first.scroll_into_view_if_needed()
    pg.wait_for_function("()=>[...document.querySelectorAll('.lib3dCanvas')].some(c=>c.dataset.done)",timeout=60000);pg.wait_for_timeout(3000)
    r=pg.evaluate("""()=>[...document.querySelectorAll('.libImg')].filter(d=>d.querySelector('canvas.lib3dCanvas[data-done]')).map(d=>{const c=d.querySelector('canvas'),f=d.querySelector('.libFallback');return{err:c.dataset.previewError,fb:f?getComputedStyle(f).display:'sem foto'}})""")
    ok('Cartões com 3D pronto escondem a foto de reserva',r and all(x['err']=='1' or x['fb'] in('none','sem foto') for x in r),r[:4])
    ok('Sem erros de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
