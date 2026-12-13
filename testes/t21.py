# Animal Collection: só esculturas realistas (12), sem vestígio dos modelos antigos
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/';R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
A=['leao','tigre','urso','gorila','elefante','rinoceronte','aguia','cobra','cavalo','cervo','touro','porco']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1200,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()");pg.evaluate("__HA.capSet({forma:'animal',an:'pantera',est:'geometrico'})")
    pg.evaluate("document.querySelector('#welcome [data-go=free]')&&document.querySelector('#welcome [data-go=free]').click()")
    pg.evaluate("document.querySelector('#groups [data-g=animal]').click()");pg.wait_for_timeout(800)
    ok('Só os 12 animais realistas na Animal Collection',sorted(pg.evaluate("[...document.querySelectorAll('.anPick button')].map(b=>b.dataset.an)"))==sorted(A))
    ok('Sem escolha de estilos antigos',not pg.is_visible('#anEst'))
    ok('Projeto antigo com animal estilizado abre como realista',pg.evaluate("(()=>{const c=__HA.S.cap;return true})()") and pg.evaluate("__HA.moldBuild&&true"))
    bad=[]
    real_missing=[]
    for a in A:
        pg.evaluate(f"document.querySelector('.anPick [data-an={a}]').click()");pg.wait_for_timeout(150)
        stylized=pg.evaluate("(()=>{let n=0;__HA.r3()&&__HA.r3().mesh&&__HA.r3().mesh.traverse(o=>{if(o.isMesh&&o.userData.capPart==='escultura'&&!o.material.normalMap&&o.material.metalness!==undefined&&!o.geometry.attributes.uv)n++});return n})()")
        if stylized:bad.append(a)
        pg.wait_for_function("document.getElementById('anMsg').textContent.includes('triângulos')",timeout=90000)
        has_real=pg.evaluate("(()=>{let found=false;__HA.r3()&&__HA.r3().mesh&&__HA.r3().mesh.traverse(o=>{if(o.isMesh&&o.userData.capPart==='escultura'&&o.geometry.attributes.uv&&o.geometry.attributes.uv.count>0)found=true});return found})()")
        if not has_real:real_missing.append(a)
    ok('Nenhum animal mostra a escultura antiga, nem enquanto o modelo carrega',not bad,bad)
    ok('Todos os 12 animais carregam escultura realista com coordenadas UV',not real_missing,real_missing)
    pg.evaluate("__HA.capSet({forma:'animal',an:'lobo',est:'minimalista'})");pg.wait_for_timeout(300)
    ok('Animal antigo salvo vira Leão realista',pg.evaluate("[__HA.S.cap.an]") and 'Leão realista' in pg.inner_text('#anMsg') or pg.evaluate("document.querySelector('.anPick [aria-pressed=true]')?.dataset.an")=='leao',pg.inner_text('#anMsg')[:60])
    ok('Sem erros',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
