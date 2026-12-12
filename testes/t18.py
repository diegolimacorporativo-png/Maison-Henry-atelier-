# Vídeo-aula dentro do site
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/';R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp,mob in [((1366,800),False),((390,844),True)]:
        pg=b.new_page(viewport={'width':vp[0],'height':vp[1]},is_mobile=mob,has_touch=mob);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200);tag=f'{vp[0]}px'
        ok(f'{tag}: botão da vídeo-aula na tela de boas-vindas',pg.is_visible('#welcome [data-vid]'))
        pg.click('#welcome [data-vid]');pg.wait_for_timeout(600)
        ok(f'{tag}: abre o player por cima',pg.is_visible('#vidModal video'))
        d=pg.evaluate("new Promise(r=>{const v=document.getElementById('vidEl');if(v.readyState>=1)return r(v.duration);v.addEventListener('loadedmetadata',()=>r(v.duration));v.load();setTimeout(()=>r(-1),15000)})")
        ok(f'{tag}: vídeo carrega (duração)',d>100,round(d,1))
        pg.screenshot(path=f'/tmp/vid_{vp[0]}.png')
        w=pg.evaluate("document.querySelector('#vidModal video').getBoundingClientRect().width")
        ok(f'{tag}: player cabe na tela',w<=vp[0] and w>300,round(w))
        pg.keyboard.press('Escape');pg.wait_for_timeout(300);ok(f'{tag}: Esc fecha e pausa',not pg.is_visible('#vidModal') and pg.evaluate("document.getElementById('vidEl').paused"))
        pg.click('#welcome [data-vid]');pg.wait_for_timeout(300);pg.click('#vidClose');pg.wait_for_timeout(300);ok(f'{tag}: botão Fechar fecha',not pg.is_visible('#vidModal'))
        ok(f'{tag}: boas-vindas continua com os 4 caminhos',pg.locator('#welcome [data-go]').count()==4)
        pg.click('#welcome [data-go=free]');pg.wait_for_timeout(500);pg.evaluate("__HA.sg('tut')");pg.wait_for_timeout(500)
        ok(f'{tag}: vídeo-aula também em "Como montar"',pg.is_visible('.vidIn') and pg.evaluate("document.querySelector('.vidIn').src").endswith('/video/como-usar-henry-atelie.mp4'))
        ok(f'{tag}: sem erros de JavaScript',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
