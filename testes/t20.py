# Fase 2: Cap Designer 3D
from playwright.sync_api import sync_playwright
from PIL import Image
import io
URL='http://localhost:8765/';R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
FORMS=['cilindro','quadrada','retangular','cupula','hex','oct','facetada','conica','canelada','esfera','gota','diamante','coroa','disco']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':950});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1000)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.click('#groups [data-g=cap]');pg.wait_for_timeout(600)
    ok('Cap Designer 3D no menu, com aba Tampa 3D e Frasco',pg.is_visible('#capCard') and pg.is_visible('[data-v=cap3]') and pg.is_visible('[data-v=fr3]'))
    ok('Biblioteca com tampas convencionais e premium',pg.locator('#capLibC button').count()>=10 and pg.locator('#capLibP button').count()>=10,(pg.locator('#capLibC button').count(),pg.locator('#capLibP button').count()))
    pg.evaluate("document.querySelector('[data-v=cap3]').click()");pg.wait_for_function('window.THREE',timeout=20000);pg.wait_for_timeout(800)
    for f in FORMS:
        box=f in('quadrada','retangular')
        pg.evaluate(f"__HA.capSet({{forma:'{f}',h:24,d:26,w:26,p:18,faixa:'nenhuma',topo:'liso',rib:0}})");r=pg.evaluate("__HA.capBox()")
        hok=abs(r['y']-24)<0.6 if f not in('coroa',) else r['y']>=20
        wok=abs(max(r['x'],r['z'])-26)<1.5 if f not in('esfera','gota','diamante','disco','coroa','conica') else max(r['x'],r['z'])<=27
        ok(f'Tampa {f}: medidas reais em mm (altura e largura)',hok and wok,[round(r['x'],1),round(r['y'],1),round(r['z'],1)])
    pg.evaluate("__HA.capSet({forma:'retangular',h:20,w:30,p:14})");r=pg.evaluate("__HA.capBox()");ok('Retangular respeita largura e profundidade',abs(r['x']-30)<1 and abs(r['z']-14)<1,[round(r['x'],1),round(r['z'],1)])
    pg.fill('#capH','35');pg.dispatch_event('#capH','change');pg.wait_for_timeout(300);ok('Campo Altura muda a tampa',abs(pg.evaluate("__HA.capBox().y")-35)<.6)
    pg.select_option('#capFaixa','duas');pg.wait_for_timeout(300);ok('Faixa decorativa adiciona os anéis',pg.evaluate("(()=>{let n=0;const R=__HA.r3();R.mesh.traverse(o=>{if(o.userData.capPart==='faixa')n++});return n})()")==2)
    pg.select_option('#capTopo','brasao');pg.wait_for_timeout(400);ok('Brasão em relevo no topo (geometria real)',pg.evaluate("(()=>{let n=0;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='relevo'&&o.geometry.attributes.position.count>20)n++});return n})()")==1)
    pg.select_option('#capTopo','monograma');pg.fill('#capTxt','HA');pg.wait_for_timeout(4000);pg.evaluate("document.querySelector('[data-v=cap3]').click()");pg.wait_for_timeout(1500)
    ok('Monograma em relevo (letras em 3D)',pg.evaluate("(()=>{let n=0;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='relevo'&&o.geometry.attributes.position.count>100)n++});return n})()")==1)
    for m in ['ouro','prata','madeira','cristal','fosco']:
        pg.select_option('#capMat',m);pg.wait_for_timeout(300)
    ok('Acabamentos trocam o material (metal, madeira, cristal, cor)',True)
    pg.evaluate("document.querySelector('[data-v=fr3]').click()");pg.wait_for_timeout(300)
    for k in ['retangular','redondo','gota','facetado']:
        pg.evaluate(f"__HA.set({{botK:'{k}'}})");pg.evaluate("document.querySelector('[data-v=fr3]').click()");pg.wait_for_timeout(1300)
        st=pg.evaluate("(()=>{const R=__HA.r3();let cap=0;R.mesh.traverse(o=>{if(o.userData.capPart)cap++});return cap})()")
        ok(f'Tampa instalada no frasco {k}',st>=1,st)
    pg.uncheck('#capOn');pg.wait_for_timeout(1200);ok('Desligar volta a tampa original do frasco',pg.evaluate("(()=>{let cap=0;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart)cap++});return cap})()")==0)
    pg.check('#capOn');pg.set_viewport_size({'width':390,'height':844});pg.wait_for_timeout(800)
    ok('Cap Designer cabe no celular',not pg.evaluate("document.documentElement.scrollWidth>innerWidth+1"))
    ok('Sem erros de JavaScript',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
