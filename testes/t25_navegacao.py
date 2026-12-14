from playwright.sync_api import sync_playwright
import json
R=[];ok=lambda n,c,i='':(R.append(c),print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else '')))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1440,'height':950});E=[];pg.on('pageerror',lambda e:E.append(str(e)))
    import os;U=os.environ.get('HA_URL','http://localhost:8768/')
    pg.goto(U);pg.wait_for_timeout(2500);ok('Início abre',pg.title().startswith('Henry Ateliê'));pg.screenshot(path='/tmp/h1.png')
    for g in ['cap','animal','ed3d','molde','lib','rot','arq','proj','tut']:
        pg.goto(U+'atelie.html#ir='+g);pg.wait_for_function('window.__HA_READY && window.__HA');pg.wait_for_function(f"document.querySelector('#groups [data-g={g}]')?.getAttribute('aria-pressed')==='true'",timeout=10000)
        on=pg.evaluate(f"document.querySelector('#groups [data-g={g}]').getAttribute('aria-pressed')");wel=pg.evaluate("(()=>{const w=document.getElementById('welcome');return !w||w.hidden})()")
        ok(f'Atalho {g} abre a ferramenta certa, sem a tela de boas-vindas',on=='true' and wel,(on,wel))
    pg.evaluate("__HA.set({b1:'Teste',b2:'Projeto'})");pg.evaluate("document.querySelector('#groups [data-g=proj]').click()");pg.wait_for_timeout(300)
    pg.fill('#pName','Projeto teste');pg.click('#pSave');pg.wait_for_timeout(500)
    pid=pg.evaluate("JSON.parse(localStorage.getItem('atelie_projetos_v1'))[0].id")
    pg.evaluate("__HA.set({b1:'Outro',b2:'Nome'})")
    pg.goto(U+'projetos');pg.wait_for_function('window.__HA_READY && window.__HA');pg.wait_for_function("document.querySelector('#plist .pitem')",timeout=10000);t=pg.inner_text('#plist');ok('Meus projetos mostra o projeto salvo de verdade','Projeto teste' in t,t[:120])
    pg.click('#plist .pitem button');pg.wait_for_function('window.__HA_READY && window.__HA');pg.wait_for_timeout(500)
    ok('Clicar no projeto abre ele no ateliê',pg.evaluate("__HA.S.b1")=='Teste',pg.evaluate("__HA.S.b1"))
    pg.goto(U+'#p=abc');pg.wait_for_timeout(1500);ok('Link antigo com # vai para o ateliê','atelie.html' in pg.url,pg.url)
    pg.goto(U+'inicio/');pg.wait_for_timeout(1500);ok('Endereço /inicio volta para o início',pg.url.rstrip('/')==U.rstrip('/') or pg.url==U,pg.url)
    pg.goto(U+'atelie.html');pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200);pg.screenshot(path='/tmp/h2.png')
    pg.evaluate("document.getElementById('welcome').hidden=true");pg.click('.hhome');pg.wait_for_timeout(1000);ok('Botão Início volta para a página inicial',pg.url==U,pg.url)
    ok('Sem erros de JavaScript',not E,E[:3]);b.close()
print(f'{sum(R)}/{len(R)}')
