from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page()
    pg.goto('https://henry-atelie.vercel.app/criar');pg.wait_for_function('window.__HA');pg.evaluate("__HA.set({model:'cartucho',base:'#000000'})");pg.wait_for_timeout(500)
    pg.goto('https://henry-atelie.vercel.app/criar#modelo=natal_noel');pg.wait_for_function('window.__HA');pg.wait_for_timeout(2500)
    print(pg.evaluate("(()=>{const st=__HA.LIB().find(p=>p.id==='natal_noel').st,bad=Object.keys(st).filter(k=>JSON.stringify(st[k])!==JSON.stringify(__HA.S[k]));return {chaves:Object.keys(st).length,diferentes:bad}})()"));b.close()
