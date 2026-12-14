from playwright.sync_api import sync_playwright
import os
U=os.environ.get('HA_URL','http://localhost:8769/');R=[]
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
PG={'criar':'caixa','biblioteca':'lib','rotulos':'rot','tampas':'cap','animais':'animal','editor-3d':'ed3d','molde':'molde','conferir':'arq','projetos':'proj','como-montar':'tut'}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1440,'height':950});E=[];pg.on('pageerror',lambda e:E.append(str(e)))
    for k,g in PG.items():
        pg.goto(U+k);pg.wait_for_function('window.__HA_READY && window.__HA');pg.wait_for_function(f"document.querySelector('#pmSide a[data-p=\\\"{k}\\\"]')?.classList.contains('on')",timeout=10000)
        first={'caixa':'net','lib':'3d','rot':'lab','cap':'cap3','animal':'cap3','ed3d':'ed3','molde':'mold3','arq':'arq','proj':'net','tut':'net'}[g]
        pg.wait_for_function(f"document.querySelector('section.card[data-g=\\\"{g}\\\"]:not([hidden])')",timeout=10000)
        pg.wait_for_function(f"document.querySelector('#tabs [data-v=\\\"{first}\\\"]')?.getAttribute('aria-selected')==='true'",timeout=10000)
        if g=='ed3d':pg.wait_for_function("document.querySelector('#tabs [data-v=ed3]')?.getAttribute('aria-selected')==='true'",timeout=10000)
        if g=='arq':pg.wait_for_function("document.querySelector('#tabs [data-v=arq]')?.getAttribute('aria-selected')==='true'",timeout=10000)
        r=pg.evaluate(f"""(()=>{{const vis=[...document.querySelectorAll('section.card[data-g]')].filter(s=>!s.hidden).map(s=>s.dataset.g);const w=document.getElementById('welcome');
         return {{vis:[...new Set(vis)],tab:(document.querySelector('#tabs [aria-selected=true]')||{{}}).dataset?.v,on:(document.querySelector('#pmSide a.on')||{{}}).dataset?.p,wel:!w||w.hidden,side:!document.getElementById('pmSide').hidden,title:document.title,h1:document.querySelector('header.top h1').textContent}}}})()""")
        content_ok=(r['tab']=='ed3' if g=='ed3d' else r['tab']=='arq' if g=='arq' else r['vis']==[g])
        ok(f'/{k}: mostra a função correta, menu certo, sem boas-vindas',content_ok and r['on']==k and r['wel'] and r['side'],r)
        if k in('criar','tampas','biblioteca'):pg.screenshot(path=f'/tmp/pg_{k}.png')
    pg.goto(U+'criar');pg.wait_for_function('window.__HA');pg.wait_for_timeout(1000)
    pg.click('#groups [data-g=pers]');pg.wait_for_timeout(500);ok('/criar: os 6 passos continuam navegando na mesma página',pg.url.endswith('/criar') and pg.evaluate("[...document.querySelectorAll('section.card[data-g=pers]')].some(s=>!s.hidden)"))
    pg.evaluate("__HA.set({b1:'Marca',b2:'Teste'})");pg.wait_for_timeout(300)
    pg.goto(U+'biblioteca');pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200)
    ok('O trabalho continua ao trocar de página',pg.evaluate("__HA.S.b1")=='Marca')
    pg.evaluate("document.querySelector('[data-g=lib] [data-a=usar], [data-g=lib] button[data-act=usar]')||0")
    btn=pg.evaluate("(()=>{const b=[...document.querySelectorAll('#libGrid [data-act]')].find(x=>!['ver','salvar','fav'].includes(x.dataset.act));if(b){b.click();return b.dataset.act+':'+b.textContent.trim()}return null})()")
    pg.wait_for_timeout(2500)
    ok('Biblioteca: usar um modelo leva para Criar embalagem',btn and '/criar' in pg.url,(btn,pg.url))
    pg.goto(U+'atelie.html#ir=cap');pg.wait_for_function("location.pathname==='/tampas' && document.querySelector('#groups [data-g=cap]')?.getAttribute('aria-pressed')==='true'",timeout=10000);ok('Link antigo #ir=cap leva para Cap Designer',pg.url.endswith('/tampas') and pg.evaluate("document.querySelector('#groups [data-g=cap]').getAttribute('aria-pressed')==='true'"),pg.url)
    pg.goto(U);pg.wait_for_timeout(1500);pg.click('a[href="/criar"]');pg.wait_for_function("location.pathname==='/criar'",timeout=10000);ok('CTA da página inicial abre Criar embalagem',pg.url.includes('/criar'),pg.url)
    m=b.new_page(viewport={'width':390,'height':844});m.goto(U+'tampas');m.wait_for_function('window.__HA');m.wait_for_timeout(1500);m.screenshot(path='/tmp/pg_mob.png')

    # troca de página pelo menu sem recarregar
    pg.goto(U+'criar');pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200);pg.evaluate("window.__marca=1")
    pg.click('#pmSide a[data-p=rotulos]');pg.wait_for_timeout(600)
    r=pg.evaluate("[window.__marca===1,location.pathname,[...document.querySelectorAll('section.card[data-g]')].filter(s=>!s.hidden).map(s=>s.dataset.g)[0],document.querySelector('header.top h1').textContent]")
    ok('Menu troca de página na hora, sem recarregar',r[0] and r[1]=='/rotulos' and r[2]=='rot',r)
    pg.click('#pmSide a[data-p=tampas]');pg.wait_for_timeout(600);pg.go_back();pg.wait_for_timeout(600)
    r=pg.evaluate("[window.__marca===1,location.pathname,[...document.querySelectorAll('section.card[data-g]')].filter(s=>!s.hidden).map(s=>s.dataset.g)[0]]");ok('Botão voltar do navegador volta para a página anterior',r[1]=='/rotulos' and r[2]=='rot',r)
    pg2=b.new_page();fl=[]
    pg2.goto(U+'tampas',wait_until='commit')
    for i in range(30):
        try:fl.append(pg2.evaluate("(()=>{const h=document.querySelector('header.top h1');return h&&getComputedStyle(h).visibility!=='hidden'?h.textContent:null})()"))
        except Exception:pass
        pg2.wait_for_timeout(100)
    vis=[x for x in fl if x];ok('Ao abrir /tampas não aparece a página Criar antes',vis and all(x=='Cap Designer 3D' for x in vis),set(vis))
    ok('Sem erros de JavaScript',not E,E[:3]);b.close()
print(f'{sum(R)}/{len(R)}')
