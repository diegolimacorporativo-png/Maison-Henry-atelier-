from playwright.sync_api import sync_playwright
import os
U=os.environ.get('HA_URL','http://localhost:8769/')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1366,'height':768});E=[];pg.on('pageerror',lambda e:E.append(str(e)))
    pg.goto(U+'criar');pg.wait_for_function('window.__HA');pg.wait_for_timeout(800);pg.evaluate("__HA.set({b1:'Antigo',b2:'X'})");pg.wait_for_timeout(300)
    pg.goto(U);pg.wait_for_timeout(3000)
    # avança até a Natal Noel (2ª caixa) e abre
    pg.click('#next');pg.wait_for_timeout(1500)
    r=pg.evaluate("(()=>{const c=document.getElementById('gl').getBoundingClientRect();return [c.left,c.top,c.width,c.height]})()")
    pg.mouse.click(r[0]+r[2]/2,r[1]+r[3]*.45);pg.wait_for_timeout(1500)
    h=pg.evaluate("document.getElementById('ovH').textContent");print('abriu',h)
    pg.click('#ovGo');pg.wait_for_function('window.__HA');pg.wait_for_timeout(2500)
    st=pg.evaluate("[__HA.S.model,__HA.S.b1,__HA.S.pat||'',location.pathname,[...document.querySelectorAll('section.card[data-g]')].filter(s=>!s.hidden).map(s=>s.dataset.g)[0]]")
    print('ateliê:',st);ok='natal' in str(st).lower() or st[1]!='Antigo';print('PASSOU' if ok and st[3]=='/criar' else 'FALHOU','modelo aplicado ao personalizar');pg.screenshot(path='/tmp/md.png');print(E[:3]);b.close()
