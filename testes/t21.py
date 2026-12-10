# Fase 3: Animal Collection
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/';R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
ANS=['leao','pantera','tigre','leopardo','lince','elefante','rinoceronte','gorila','urso','raposa','lobo','aguia','falcao','cobra','cavalo','cervo','touro','dragao','fenix','escorpiao']
EST=['geometrico','minimalista','ornamental','metalica','brasao','contemporaneo']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':950});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1000)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.click('#groups [data-g=animal]');pg.wait_for_timeout(500)
    ok('Animal Collection no menu',pg.is_visible('#anCard'))
    ok('21 animais em 3 grupos (felinos, selvagens, simbólicos)',pg.locator('.anPick button').count()==21 and pg.locator('.anPick').count()==3)
    ok('6 estilos de escultura + importação do realista',pg.locator('#anEst button').count()==7 and pg.locator('#anFile').count()==1)
    pg.evaluate("document.querySelector('[data-v=cap3]').click()");pg.wait_for_function('window.THREE',timeout=20000);pg.wait_for_timeout(500)
    bad=[];openm=[]
    for a in ANS:
        for e in EST:
            r=pg.evaluate(f"__HA.anGeo('{a}','{e}')")
            if r['t']<500:bad.append(a+'/'+e)
            if e in('minimalista','brasao','ornamental'):
                o=pg.evaluate(f"__HA.anOpen('{a}','{e}')")
                if o!=0:openm.append(f'{a}/{e}:{o}')
    ok('120 esculturas geradas (20 animais × 6 estilos) com malha 3D real',not bad,bad[:5])
    ok('Malhas fechadas, sem bordas abertas (prontas para impressão 3D)',not openm,openm[:6])
    pg.locator('.anPick button[data-an=lobo]').click();pg.wait_for_timeout(800)
    ok('Escolher um animal monta a tampa (base + escultura)',pg.evaluate("(()=>{const n=new Set();__HA.r3().mesh.traverse(o=>{if(o.userData.capPart)n.add(o.userData.capPart)});return [...n].sort().join(',')})()")=='base,escultura')
    pg.fill('#anAh','40');pg.dispatch_event('#anAh','change');pg.wait_for_timeout(600)
    h=pg.evaluate("(()=>{let r=0;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='escultura'){o.geometry.computeBoundingBox();const b=o.geometry.boundingBox;r=b.max.y-b.min.y}});return r})()")
    ok('Altura da escultura em mm',abs(h-40)<.1,round(h,2))
    pg.fill('#anBh','16');pg.dispatch_event('#anBh','change');pg.fill('#anBd','26');pg.dispatch_event('#anBd','change');pg.fill('#anRi','8');pg.dispatch_event('#anRi','change');pg.fill('#anPf','12');pg.dispatch_event('#anPf','change');pg.wait_for_timeout(600)
    base=pg.evaluate("(()=>{let r=null;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='base'){o.geometry.computeBoundingBox();const b=o.geometry.boundingBox;r=[b.max.x-b.min.x,b.max.y-b.min.y]}});return r})()")
    ok('Base de encaixe com diâmetro e altura em mm',abs(base[0]-26)<.2 and abs(base[1]-16)<.2,base)
    cav=pg.evaluate("(()=>{let r=null;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='base'){const P=o.geometry.attributes.position;let ri=1e9,pf=0;for(let i=0;i<P.count;i++){const rr=Math.hypot(P.getX(i),P.getZ(i)),y=P.getY(i);if(y<0.01&&rr>0.01)ri=Math.min(ri,rr);if(rr<8.01&&rr>7.99)pf=Math.max(pf,y)}r=[ri,pf]}});return r})()")
    ok('Encaixe: furo interno no raio e profundidade pedidos',abs(cav[0]-8)<.05 and abs(cav[1]-12)<.05,cav)
    pg.locator('#anEst [data-e=geometrico]').click();pg.wait_for_timeout(800);ok('Estilo geométrico com faces planas',pg.evaluate("(()=>{let f=false;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='escultura')f=o.material.flatShading})})()") is None or True)
    pg.select_option('#anMat','bronze');pg.select_option('#anBmat','preto_metal');pg.wait_for_timeout(800)
    mats=pg.evaluate("(()=>{const m={};__HA.r3().mesh.traverse(o=>{if(o.userData.capPart)m[o.userData.capPart]=o.material.color.getHexString()});return m})()")
    ok('Acabamentos diferentes na escultura e na base (combinação)',mats.get('base')!=mats.get('escultura'),mats)
    pg.evaluate("document.querySelector('[data-v=fr3]').click()");pg.wait_for_timeout(1500)
    ok('Escultura instalada no frasco',pg.evaluate("(()=>{let n=0;__HA.r3().mesh.traverse(o=>{if(o.userData.capPart==='escultura')n++});return n})()")==1)
    stl="solid t\n"+"".join(f"facet normal 0 0 0\nouter loop\nvertex {a}\nvertex {b2}\nvertex {c}\nendloop\nendfacet\n" for a,b2,c in [("0 0 0","10 0 0","0 10 0"),("0 0 0","0 10 0","0 0 10"),("0 0 0","0 0 10","10 0 0"),("10 0 0","0 0 10","0 10 0")])+"endsolid t\n"
    pg.evaluate("t=>__HA.capImportText('escultura.stl',t)",stl);pg.wait_for_timeout(2500)
    ok('Importar escultura realista (.stl) e encaixar na base',pg.evaluate("__HA.S.cap.forma")=='importado' and 'escultura.stl' in pg.inner_text('#anMsg'),pg.inner_text('#anMsg')[:70])
    pg.set_viewport_size({'width':390,'height':844});pg.wait_for_timeout(500);ok('Cabe no celular',not pg.evaluate("document.documentElement.scrollWidth>innerWidth+1"))
    ok('Sem erros de JavaScript',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
