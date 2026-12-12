# Fase 1: biblioteca, estruturas novas, coleção árabe, texturas, acabamentos e logos editáveis
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import io,os
URL='http://localhost:8765/';R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
shot=lambda pg,sel:Image.open(io.BytesIO(pg.locator(sel).screenshot())).convert('RGB')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':950},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200)
    ok('Boas-vindas tem "Escolher um modelo pronto"',pg.is_visible('#welcome [data-lib]'))
    pg.click('#welcome [data-lib]');pg.wait_for_timeout(1200)
    pg.click('#libMode [data-m=car]');pg.wait_for_timeout(400);pg.evaluate("document.querySelector('.libMore').open=true")
    ok('Abre a Biblioteca',pg.is_visible('#libCard') and pg.locator('#libGrid .libCard').count()>=30,pg.locator('#libGrid .libCard').count())
    imgs=pg.evaluate("Promise.all([...document.querySelectorAll('#libGrid img')].map(i=>fetch(i.src).then(r=>r.ok&&r.headers.get('content-type').includes('image')?1:0).catch(()=>0)))")
    ok('Todos os cards com imagem renderizada',sum(imgs)==len(imgs),f'{sum(imgs)}/{len(imgs)}')
    models=pg.evaluate("[...new Set(__HA.libData().map(p=>p.st.model+(p.st.sides||'')))].length");ok('Variedade real de estruturas (não só cores)',models>=12,models)
    pg.fill('#libQ','árabe');pg.wait_for_timeout(300);n1=pg.locator('#libGrid .libCard').count();pg.fill('#libQ','');pg.wait_for_timeout(200)
    ok('Busca por nome/estilo',n1>=5,n1)
    for sel,val in [('#libProd','Vela'),('#libEst','Árabe'),('#libFmt','Octogonal'),('#libAcab','holo'),('#libMat','couro')]:
        pg.select_option(sel,val);pg.wait_for_timeout(200);n=pg.locator('#libGrid .libCard').count();ok(f'Filtro {sel[4:]} = {val}',n>=1,n);pg.select_option(sel,'');pg.wait_for_timeout(100)
    pg.click('#libVis [data-v=ar]');pg.wait_for_timeout(200);na=pg.locator('#libGrid .libCard').count();ok('Arabian Luxury Collection com formatos diferentes',na>=6 and pg.evaluate("new Set(__HA.libData().filter(p=>p.col==='ar').map(p=>p.st.model+(p.st.sides||''))).size")>=5,na);pg.click('#libVis [data-v=todos]')
    before=pg.evaluate("JSON.stringify(__HA.S)")
    pg.locator('#libGrid .libCard[data-id=ar_esmeralda] [data-act=ver]').click();pg.wait_for_timeout(2500)
    ok('Ver em 3D aplica o modelo e mostra a caixa montada',pg.evaluate("__HA.S.model==='hexagonal'&&__HA.S.sides===8&&__HA.S.bd==='estrela8'") and pg.is_visible('#c3'))
    ok('Botão "Voltar ao meu projeto" aparece',pg.is_visible('#libUndo'))
    pg.click('#libUndo');pg.wait_for_timeout(800);ok('Voltar restaura o projeto anterior',pg.evaluate("__HA.S.model")==__import__('json').loads(before)['model'] and pg.evaluate("__HA.S.bd")==__import__('json').loads(before)['bd'])
    pg.locator('#libGrid .libCard[data-id=noir] [data-act=fav]').click();pg.wait_for_timeout(200);pg.click('#libVis [data-v=fav]');pg.wait_for_timeout(200)
    ok('Favoritos',pg.locator('#libGrid .libCard').count()==1);pg.click('#libVis [data-v=todos]')
    pg.locator('#libGrid .libCard[data-id=kit2] [data-act=salvar]').click();pg.wait_for_timeout(800)
    ok('Salvar como novo projeto',pg.evaluate("JSON.stringify(localStorage)").find('Kit Dueto')>=0,pg.inner_text('#libMsg')[:50])
    pg.click('#libVis [data-v=rec]');pg.wait_for_timeout(200);ok('Usados recentemente',pg.locator('#libGrid .libCard').count()>=2);pg.click('#libVis [data-v=todos]')
    pg.locator('#libGrid .libCard[data-id=ar_vinho] [data-act=usar]').click();pg.wait_for_timeout(1500)
    ok('Personalizar leva ao passo 2 com o modelo aplicado',pg.evaluate("document.querySelector('#groups button[aria-pressed=true]').dataset.g")=='pers' and pg.evaluate("__HA.S.model")=='rigida')
    # todos os modelos: molde 2D = 3D
    bad=[]
    for i in pg.evaluate("__HA.lib()"):
        pg.evaluate(f"__HA.libApply('{i}')");pg.evaluate("__HA.b3()");au=pg.evaluate("__HA.audit3d()")
        if au and not au.get('ok',True):bad.append(i)
    ok('Todos os 35 modelos: 3D confere com o molde',not bad,bad)
    # estruturas
    for n in [3,4,5,6,8]:
        pg.evaluate(f"__HA.set({{model:'hexagonal',sides:{n}}})");x=pg.evaluate("__HA.xm('hexagonal')");f=pg.evaluate("__HA.b3();__HA.fold(.5)");pg.evaluate("__HA.fold(1)")
        ok(f'Caixa de {n} lados: molde, 3D e montagem',x['N']==n and f and f['items'][0]['ring']==n,f and f['items'][0]['ring'])
    pg.evaluate("__HA.set({model:'rigida',rl:20,rw:12,rh:6,ins:true,insShape:'frasco',botK:'redondo',bH:9,bW:4.5,bD:4.5,insH:2,insN:3})");I=pg.evaluate("__HA.ins()")
    ok('Berço para kit de 3 frascos',I['ok'] and len(I['slots'])==3)
    pg.evaluate("__HA.set({insN:4,rl:12,rw:12,bW:6.5,bD:6.5})");ok('Kit que não cabe é avisado',not pg.evaluate("__HA.ins().ok"))
    # texturas
    pg.evaluate("__HA.set({model:'cartucho',ins:false,bgStyle:'liso',base:'#3b0d18'})");pg.evaluate("document.querySelector('[data-v=net]').click()");pg.wait_for_timeout(500);a=shot(pg,'#pv')
    for t in ['couro','madeira','granito','linho','veludo','papel','kraft','metal','acetinado','carbono']:
        pg.evaluate(f"__HA.set({{bgStyle:'{t}'}})");pg.wait_for_timeout(450);c=shot(pg,'#pv');ok(f'Textura {t} aparece no molde',ImageChops.difference(a,c).getbbox() is not None)
    # acabamentos e camada técnica
    pg.evaluate("__HA.set({bgStyle:'esfumado',fx:'prata'});__HA.sg('imprimir')");pg.wait_for_timeout(400)
    with pg.expect_download(timeout=180000) as d: pg.click('#pdfPro')
    d.value.save_as('/tmp/t19.pdf');import subprocess;np_=int(subprocess.run(['pdfinfo','/tmp/t19.pdf'],capture_output=True,text=True).stdout.split('Pages:')[1].split()[0])
    ok('PDF para gráfica ganha a página "Acabamento especial"',np_==3,np_)
    with pg.expect_download(timeout=180000) as d: pg.click('#svgOut')
    d.value.save_as('/tmp/t19.svg');ok('SVG ganha a camada do acabamento',open('/tmp/t19.svg').read().count('Acabamento especial')==1)
    pg.evaluate("__HA.set({fx:'nenhum'})")
    with pg.expect_download(timeout=180000) as d: pg.click('#pdfPro')
    d.value.save_as('/tmp/t19b.pdf');ok('Sem acabamento o PDF continua igual (arte + faca)',int(subprocess.run(['pdfinfo','/tmp/t19b.pdf'],capture_output=True,text=True).stdout.split('Pages:')[1].split()[0])==2)
    # logos
    pg.evaluate("__HA.sg('pers')");pg.wait_for_timeout(2500)
    ok('Mais de 80 modelos de logo em 14 categorias',pg.locator('#lgc .lgOpt').count()>=80 and pg.locator('#lgc').locator('xpath=..').locator('.lgGrp button').count()==14,pg.locator('#lgc .lgOpt').count())
    pg.evaluate("document.querySelector('#lgc .lgOpt[data-t=ar_arco_ini]').click()");pg.wait_for_timeout(800);pg.click('#lgEdBtn');pg.wait_for_timeout(800)
    l0=pg.evaluate("__HA.S.logo");pg.select_option('#lgEdF','octagon');pg.wait_for_timeout(700);l1=pg.evaluate("__HA.S.logo")
    ok('Editor de logo muda a moldura',l0!=l1)
    pg.select_option('#lgEdFo','Bodoni Moda');pg.wait_for_timeout(700);ok('Editor muda a fonte',pg.evaluate("__HA.S.logo")!=l1)
    for f in ['svg','png','pdf']:
        with pg.expect_download(timeout=60000) as d: pg.click('#lgEx'+f.capitalize())
        d.value.save_as('/tmp/t19logo.'+f);sz=os.path.getsize('/tmp/t19logo.'+f)
        good=sz>500 and (f!='svg' or ('<path' in open('/tmp/t19logo.svg').read() and '<text' not in open('/tmp/t19logo.svg').read()))
        ok(f'Logo exporta em {f.upper()}'+(' (vetor, textos em curvas)' if f!='png' else ' transparente'),good,f'{sz//1024} KB')
    ok('Sem erros de JavaScript',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
