from playwright.sync_api import sync_playwright
import subprocess
R=[]
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''),flush=True)
U='http://127.0.0.1:8765'
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True,accept_downloads=True);pg=ctx.new_page();err=[];pg.on('pageerror',lambda x:err.append(str(x)))
    pg.goto(U+'/criar?ha-test');pg.wait_for_function('window.__HA',timeout=30000);pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('#groups .gsteps [data-g=pers]').click()");pg.wait_for_timeout(600)
    ok('Atalho do editor no passo 2',pg.is_visible('#goArte'))
    pg.evaluate("document.getElementById('goArte').click()");pg.wait_for_timeout(1500)
    vis=pg.evaluate("['arteTop','maCard','patCard','freeCard','capGoCard'].map(id=>{const e=document.getElementById(id);return id+':'+(e&&!e.hidden)})")
    ok('Editor abre em /editor-arte com fundo, estampa e camadas',('/editor-arte' in pg.url) and vis[:4]==['arteTop:true','maCard:true','patCard:true','freeCard:true'] and vis[4]=='capGoCard:false',(pg.url,vis))
    ok('Título da aba',pg.title().startswith('Editor de arte'),pg.title())
    # estampa losango só na lateral direita
    before=pg.evaluate("window.__HA.vec?1:0")
    pg.select_option('#pat','losango');pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('#patOnde [data-k=lat1]').click()");pg.wait_for_timeout(1200)
    st=pg.evaluate("[window.__HA.S.pat,window.__HA.S.patOnde]");ok('Estampa losango só na lateral direita',st==['losango','lat1'],st)
    pg.screenshot(path='/tmp/arte1.png')
    # código de barras
    pg.evaluate("document.getElementById('freeFaceBack').click()");pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('freeAddBar').click()");pg.wait_for_timeout(800)
    els=pg.evaluate("window.__HA.S.freeEls.filter(e=>e.type==='barcode').map(e=>[e.face,e.text])");ok('Código de barras no verso',els==[['back','7890000000000']],els)
    pg.evaluate("document.getElementById('arteLines').click()");pg.wait_for_timeout(600)
    ok('Liga/desliga linhas',pg.evaluate("window.__HA.S.lines")==False)
    pg.evaluate("document.getElementById('arteLines').click()");pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('arteVer').click()");pg.wait_for_timeout(4000)
    pg.screenshot(path='/tmp/arte3d.png')
    ok('Ver resultado abre o 3D',pg.evaluate("document.querySelector('#tabs [data-v=\"3d\"]').getAttribute('aria-selected')")=='true')
    pg.evaluate("document.getElementById('arteBack').click()");pg.wait_for_timeout(1500)
    ok('Voltar para a embalagem',('/criar' in pg.url) and pg.is_visible('#goArte'),pg.url)
    ok('Sem erro de JavaScript',not err,err[:3])
    b.close()
print(f'{sum(R)}/{len(R)}')
