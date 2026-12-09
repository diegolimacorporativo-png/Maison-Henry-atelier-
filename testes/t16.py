# Montagem animada no 3D (molde → caixa) e logos prontos aplicando com 1 toque
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import io
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
FOLD=['cartucho','automatico','luva','gaveta','hexagonal','livro','vitrine','rigida'];CUS=['cilindrica','travesseiro']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':950});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.click('[data-v="3d"]');pg.wait_for_function('window.THREE',timeout=20000);pg.wait_for_timeout(1000)
    ok('Barra "Molde - Caixa" aparece no 3D',pg.is_visible('#foldRow') and pg.is_visible('#foldPlay'))
    for m in FOLD:
        pg.evaluate("__HA.set({model:'%s',ins:false});__HA.b3()"%m);pg.wait_for_timeout(400)
        a=pg.evaluate("__HA.fold(0)");pg.wait_for_timeout(200);flat=pg.evaluate("(()=>{const R=__HA.r3(),b=new THREE.Box3().setFromObject(R.rig),z=b.getSize(new THREE.Vector3());return[z.x,z.y,z.z]})()")
        pg.evaluate("__HA.fold(.995)");pg.wait_for_timeout(200);box=pg.evaluate("(()=>{const R=__HA.r3(),b=new THREE.Box3().setFromObject(R.rig),z=b.getSize(new THREE.Vector3());return[z.x,z.y,z.z]})()")
        nf=sum(1 for x in a['items'] for _ in x['folds']) if a else 0
        ok(f'{m}: molde separado em painéis com dobras',a and a['on'] and nf>=3,a and [(x['n'],x['ring']) for x in a['items']])
        ok(f'{m}: aberto fica deitado (achatado) e montado fica em pé',flat[1]<min(flat[0],flat[2])*.5 and box[1]>flat[1]*2,[round(v,2) for v in flat+box])
        r=pg.evaluate("__HA.fold(1)");ok(f'{m}: no fim volta para a caixa montada completa',pg.evaluate("__HA.r3().mesh.visible && !__HA.r3().rig.visible"))
    pg.evaluate("__HA.set({model:'cartucho'});__HA.b3()");pg.wait_for_timeout(300)
    pg.evaluate("__HA.set({model:'hexagonal'});__HA.b3()");pg.wait_for_timeout(300);h=pg.evaluate("__HA.fold(.5)");pg.evaluate("__HA.fold(1)")
    ok('Hexagonal dobra a 60° (6 lados)',h['items'][0]['ring']==6 and h['items'][0]['folds'].count(60)>=5,h['items'][0]['folds'])
    for m in CUS:
        pg.evaluate("__HA.set({model:'%s'});__HA.b3()"%m);pg.wait_for_timeout(400)
        ok(f'{m}: barra de montagem aparece',pg.is_visible('#foldRow'))
        a=pg.evaluate("__HA.fold(0)");pg.wait_for_timeout(200);w0=pg.evaluate("(()=>{const R=__HA.r3(),b=new THREE.Box3().setFromObject(R.rig),z=b.getSize(new THREE.Vector3());return[z.x,z.y,z.z]})()")
        pg.evaluate("__HA.fold(.99)");pg.wait_for_timeout(200);w1=pg.evaluate("(()=>{const R=__HA.r3(),b=new THREE.Box3().setFromObject(R.rig),z=b.getSize(new THREE.Vector3());return[z.x,z.y,z.z]})()")
        ok(f'{m}: papel aberto vira a peça montada (curva e fecha)',a and a['custom'] and max(w0[0],w0[2])>max(w1[0],w1[2])*1.3,[round(v,2) for v in w0+w1])
        pg.evaluate("__HA.fold(1)");ok(f'{m}: no fim volta para a caixa montada completa',pg.evaluate("__HA.r3().mesh.visible && !__HA.r3().rig.visible"))
    pg.evaluate("__HA.set({model:'cartucho'});__HA.b3()");pg.wait_for_timeout(300)
    pg.fill('#fold3d','30');pg.dispatch_event('#fold3d','input');pg.wait_for_timeout(300)
    ok('Arrastar a barra mostra o molde dobrando',pg.evaluate("__HA.r3().rig&&__HA.r3().rig.visible&&!__HA.r3().mesh.visible"))
    pg.click('#foldPlay');pg.wait_for_timeout(300);mid=int(pg.input_value('#fold3d'));pg.wait_for_timeout(5000)
    ok('▶ Montar anima até a caixa pronta',pg.input_value('#fold3d')=='100' and pg.evaluate("__HA.r3().mesh.visible"),mid)
    pg.evaluate("__HA.set({model:'automatico'});__HA.b3()");pg.wait_for_timeout(300);pg.fill('#fold3d','40');pg.dispatch_event('#fold3d','input');pg.wait_for_timeout(200)
    pg.evaluate("__HA.set({base:'#1d3557'});__HA.b3()");pg.wait_for_timeout(500)
    ok('Mudar a cor com a barra no meio refaz o molde dobrado',pg.evaluate("__HA.r3().rig&&__HA.r3().rig.visible"))
    pg.fill('#fold3d','100');pg.dispatch_event('#fold3d','input')
    # logos
    pg.evaluate("__HA.set({model:'cartucho',logo:''});__HA.sg('pers')");pg.wait_for_timeout(1500)
    pg.click('[data-v="net"]');pg.wait_for_timeout(600);a=Image.open(io.BytesIO(pg.locator('#pv').screenshot())).convert('RGB')
    o=pg.locator('#lgc .lgOpt');o.nth(1).click();pg.wait_for_timeout(1200);l1=pg.evaluate("__HA.S.logo");b1=Image.open(io.BytesIO(pg.locator('#pv').screenshot())).convert('RGB')
    ok('Logo pronto aplica com um toque',bool(l1) and ImageChops.difference(a,b1).getbbox() is not None)
    o.nth(4).click();pg.wait_for_timeout(1200);l2=pg.evaluate("__HA.S.logo")
    ok('Com logo já aplicado, tocar em outro troca na hora (sem segundo toque)',l2 and l2!=l1,pg.inner_text('#lgcMsg')[:60])
    ok('Modelo escolhido fica marcado',pg.evaluate("document.querySelectorAll('#lgc .lgOpt')[4].getAttribute('aria-pressed')")=='true')
    pg.click('#lgcMsg button');pg.wait_for_timeout(1200)
    ok('"Voltar ao logo anterior" desfaz a troca',pg.evaluate("__HA.S.logo")==l1)
    for j,m in enumerate(['automatico','rigida','luva','cilindrica','travesseiro','hexagonal','livro','vitrine','gaveta']):
        pg.evaluate("__HA.set({model:'%s'})"%m);pg.wait_for_timeout(500);x=Image.open(io.BytesIO(pg.locator('#pv').screenshot())).convert('RGB')
        o.nth(6+j).click();pg.wait_for_timeout(1000);y=Image.open(io.BytesIO(pg.locator('#pv').screenshot())).convert('RGB')
        ok(f'{m}: trocar o logo muda a arte',ImageChops.difference(x,y).getbbox() is not None)
    m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);m.goto(URL);m.wait_for_function('window.__HA');m.wait_for_timeout(1200)
    if m.is_visible('#welcome'): m.click('#welcome [data-go=free]')
    m.click('[data-v="3d"]');m.wait_for_function('window.THREE',timeout=20000);m.wait_for_timeout(1500);m.screenshot(path='/tmp/fold_mobile.png')
    ok('No celular a barra Molde - Caixa aparece (prévia fixa no topo)',m.is_visible('#foldRow') and m.is_visible('#foldPlay'))
    ok('Sem erros de JavaScript',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
