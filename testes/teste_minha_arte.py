# Minha arte: foto do usuário na caixa toda (contínua) e por face (frente, verso, tampa), no molde, 3D, PDF e projeto salvo.
import os,sys,tempfile,base64
from PIL import Image
from playwright.sync_api import sync_playwright
URL=os.environ.get('HA_URL','http://localhost:8765/atelie.html')+'?ha-test=1'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
T=tempfile.mkdtemp()
TB=os.path.join(T,'cima_vermelho_baixo_azul.jpg');im=Image.new('RGB',(1200,1600),(220,30,30));im.paste((30,40,220),(0,800,1200,1600));im.save(TB,quality=95)
GR=os.path.join(T,'verde.jpg');Image.new('RGB',(1000,1400),(20,170,60)).save(GR,quality=95)
SM=os.path.join(T,'pequena.png');Image.new('RGB',(200,150),(240,200,20)).save(SM)
near=lambda p,c,t=40:all(abs(a-b)<t for a,b in zip(p,c))
RED,BLUE,GREEN=(220,30,30),(30,40,220),(20,170,60)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);ctx=b.new_context(viewport={'width':1300,'height':1000});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("__HA.set({model:'cartucho',cat:'perfume',bgStyle:'liso',base:'#203040',bd:'nenhum',pat:'nenhum'})");pg.wait_for_timeout(300)
    pg.evaluate("showGroup('pers')")
    try: pg.wait_for_function("document.querySelectorAll('#maSlots .maSlot').length===4&&!!document.getElementById('maCard').offsetParent",timeout=20000)
    except Exception: pass
    pg.wait_for_timeout(300)
    ok('Cartão “Minha arte” aparece em Personalizar com frente, verso, tampa e caixa toda',pg.evaluate("document.querySelectorAll('#maSlots .maSlot').length")==4 and pg.is_visible('#maCard'))
    ok('Assistente tem atalho “Usar minha foto ou arte”',pg.evaluate("!!document.getElementById('wzMa')"))
    def up(slot,f):
        pg.set_input_files(f'#maSlots .maSlot[data-s={slot}] input[type=file]',f);pg.wait_for_function(f"__HA.print.maInfo().ids[{['All','Front','Back','Top'].index(slot)}]!==''&&__HA.print.maInfo().loaded.includes(__HA.print.maInfo().ids[{['All','Front','Back','Top'].index(slot)}])",timeout=15000);pg.wait_for_timeout(700)
    up('All',TB)
    P=pg.evaluate("__HA.print.maPanels()")
    ok('Caixa toda: a foto cobre frente, laterais e verso',all(not near(P[k]['c'],(32,48,64),25) for k in ['lat1','front','lat2','back']),{k:P[k]['c'] for k in P})
    ok('Caixa toda: foto de pé na caixa montada (vermelho em cima, azul embaixo da frente)',near(P['front']['a'],RED) and near(P['front']['b'],BLUE),(P['front']['a'],P['front']['b']))
    ok('Caixa toda: tampa e fundo ficam na cor lisa da caixa',near(P['top']['c'],(32,48,64),30) and near(P['bottom']['c'],(32,48,64),30),(P['top']['c'],P['bottom']['c']))
    pg.select_option('#maFlaps','foto');pg.wait_for_timeout(400);P2=pg.evaluate("__HA.print.maPanels()")
    ok('Caixa toda com “continuar a foto”: a foto passa também pela tampa e pelo fundo',not near(P2['top']['c'],(32,48,64),30) and not near(P2['bottom']['c'],(32,48,64),30),(P2['top']['c'],P2['bottom']['c']))
    pg.select_option('#maFlaps','cor');pg.wait_for_timeout(300)
    inf=pg.text_content('#maSlots .maSlot[data-s=All] [data-a=inf]')
    ok('Caixa toda: mostra a qualidade de impressão em dpi',('dpi' in inf),inf)
    # zoom e posição mexem na foto
    pg.evaluate("__HA.set({maAllZ:300,maAllY:-100})");pg.wait_for_timeout(200);a2=pg.evaluate("__HA.print.maPanels()")['lat1']
    ok('Zoom e posição mudam o enquadramento da foto',near(a2['a'],RED,60) and near(a2['b'],RED,60),(a2['a'],a2['b']))
    pg.evaluate("__HA.set({maAllZ:100,maAllY:0})")
    # frente própria por cima da contínua
    up('Front',GR);P=pg.evaluate("__HA.print.maPanels()")
    share=sum(near(q,GREEN) for q in P['front']['pts'])/len(P['front']['pts'])
    ok('Frente: a foto da frente aparece na frente (com a etiqueta do site por cima)',share>.2,share)
    ok('Frente: laterais continuam com a foto da caixa toda',not near(P['lat1']['c'],GREEN) and not near(P['lat1']['c'],(32,48,64),25),P['lat1']['c'])
    # textos por cima / desligados
    pg.uncheck('#maTxt');pg.wait_for_timeout(400);P=pg.evaluate("__HA.print.maPanels()")
    share2=sum(near(q,GREEN,20) for q in P['front']['pts'])/len(P['front']['pts'])
    ok('Sem textos do site: a frente fica só com a foto do usuário',share2==1,share2)
    ok('Com textos do site ligados havia texto/logo por cima da foto',share<1,share)
    # foto pequena avisa qualidade baixa
    up('Back',SM);pg.wait_for_timeout(600)
    inf=pg.text_content('#maSlots .maSlot[data-s=Back] [data-a=inf]')
    ok('Foto pequena demais avisa qualidade baixa',('baixa' in inf),inf)
    P=pg.evaluate("__HA.print.maPanels()")
    sh=sum(near(q,(240,200,20)) for q in P['back']['pts'])/81
    ok('Verso: a foto do verso cobre o verso',sh>.95,sh)
    pg.check('#maTxt');pg.wait_for_timeout(300)
    # cor da foto
    pg.click('#maCor');pg.wait_for_timeout(300)
    ok('“Usar a cor da foto” muda a cor da caixa para a cor das bordas da foto',pg.evaluate("__HA.S.base")!='#203040',pg.evaluate("__HA.S.base"))
    # PDF e 3D sem erro
    pdf=base64.b64decode(pg.evaluate("__HA.print.pdf(false)"))
    ok('PDF de impressão sai com a foto (arquivo gerado com imagem)',len(pdf)>50000 and b'/Image' in pdf,len(pdf))
    pg.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Caixa montada'&&b.offsetParent).click()");pg.wait_for_timeout(3000)
    ok('Caixa montada em 3D com as fotos sem erro',not errs and pg.evaluate("!!(__HA.r3()&&__HA.r3().mesh)"),errs[:2])
    # salvar projeto e recarregar a página: as fotos voltam do aparelho
    ids=pg.evaluate("__HA.print.maInfo().ids")
    pg.reload();pg.wait_for_function('window.__HA');pg.wait_for_timeout(2500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.wait_for_function("__HA.print.maInfo().loaded.length>=3",timeout=15000);pg.wait_for_timeout(500)
    inf=pg.evaluate("__HA.print.maInfo()")
    ok('Depois de recarregar a página as fotos voltam sozinhas',inf['ids']==ids and all(i in inf['loaded'] for i in ids if i),inf)
    pg.evaluate("__HA.set({model:'cartucho',maTxt:false})");P=pg.evaluate("__HA.print.maPanels()")
    ok('Depois de recarregar a caixa continua com a foto',sum(near(q,GREEN) for q in P['front']['pts'])/81>.95)
    pg.evaluate("showGroup('pers')");pg.wait_for_timeout(300)
    # outros modelos: foto contínua aparece em todos
    pg.evaluate("__HA.set({maFront:'',maBack:'',maTop:'',maTxt:false,maFlaps:'foto'})")
    bad=[]
    for m in ['automatico','rigida','gaveta','luva','travesseiro','hexagonal','livro','vitrine','maleta','cubo_frente','vela_vitrine','sacola','bolsinha','buque_cone','cilindrica','auto_inclinada']:
        r=pg.evaluate("([m])=>{__HA.set({model:m});return __HA.print.maShare([220,30,30],45).concat(__HA.print.maShare([30,40,220],45))}",[m])
        n=len(r)//2;sh=max(r[i]+r[n+i] for i in range(n))
        if sh<.35: bad.append((m,round(sh,2)))
    ok('Foto da caixa toda aparece no molde dos outros modelos',not bad,bad)
    # tampa separada
    pg.evaluate("__HA.set({model:'rigida',maAll:''})");up('Top',GR)
    r=pg.evaluate("__HA.print.maShare([20,170,60],40)")
    ok('Tampa: a foto aparece na tampa da caixa rígida',max(r)>.08,r)
    # remover
    pg.click('#maSlots .maSlot[data-s=Top] [data-a=rm]');pg.wait_for_timeout(300)
    ok('Remover tira a foto da caixa',max(pg.evaluate("__HA.print.maShare([20,170,60],40)"))<.02)
    # planificação pronta (arte da caixa inteira)
    pg.evaluate("__HA.set({model:'cartucho',maAll:'',maFront:'',maBack:'',maTop:'',maTxt:true})");pg.wait_for_timeout(200)
    ok('Planificação pronta: campo para enviar imagem ou PDF',pg.evaluate("document.getElementById('maPlanF').accept").find('pdf')>=0)
    pg.set_input_files('#maPlanF',TB);pg.wait_for_function("__HA.print.maInfo().mp&&__HA.print.maInfo().mp.dw",timeout=15000);pg.wait_for_timeout(500)
    mp=pg.evaluate("__HA.print.maInfo().mp")
    ok('Planificação: logo, textos e informações do perfume continuam por cima da arte',pg.evaluate("__HA.S.maTxt")!=False)
    ok('Planificação com proporção diferente: avisa e não estica',abs(mp['m']-1)>.04 and 'diferente' in pg.text_content('#maPlanInf'),(mp,pg.text_content('#maPlanInf')[:90]))
    dw,dh=mp['dw'],mp['dh'];k=10
    for nm,(W,H) in [('sem sangria',(dw,dh)),('com sangria',(dw+6,dh+6))]:
        # arte feita do tamanho do molde (desenhada de pé: altura da caixa na vertical => girada como o molde)
        im=Image.new('RGB',(round(H*k),round(W*k)),(200,40,140));fp=os.path.join(T,f'plan_{nm[:3]}.png');im.save(fp)
        pg.set_input_files('#maPlanF',fp);pg.wait_for_function(f"__HA.print.maInfo().plan&&__HA.print.maInfo().loaded.includes(__HA.print.maInfo().plan)&&__HA.print.maInfo().mp&&__HA.print.maInfo().mp.R!==undefined",timeout=15000);pg.wait_for_timeout(600)
        pg.evaluate("__HA.set({maTxt:false})");pg.wait_for_timeout(300)  # mede só o encaixe da arte (textos do site desligados à mão)
        if nm=='com sangria': pg.evaluate("maUI()");pg.check('#maPlanSg');pg.wait_for_timeout(500)
        mp=pg.evaluate("__HA.print.maInfo().mp");inf=pg.text_content('#maPlanInf')
        ok(f'Planificação no tamanho do molde ({nm}): encaixa sem diferença e chega até o corte',abs(mp['m']-1)<.01 and mp['cut'] and 'bate' in inf,(mp,inf[:80]))
        P=pg.evaluate("__HA.print.maPanels()");allp=[q for n in ['lat1','front','lat2','back','top','bottom'] for q in P[n]['pts']]
        ok(f'Planificação ({nm}): a arte cobre todas as faces do molde, sem texto do site por cima',sum(near(q,(200,40,140),25) for q in allp)/len(allp)==1)
    ok('Planificação com sangria: cobre a sangria',mp['bleed'],(mp,pg.evaluate('__HA.BL()')))
    r0=pg.evaluate("__HA.print.maInfo().mp.R");pg.click('#maPlanRot');pg.wait_for_timeout(300)
    ok('Girar 90° gira a arte',pg.evaluate("__HA.print.maInfo().mp.R")==(r0+90)%360)
    pg.click('#maPlanFit');pg.wait_for_timeout(300)
    ok('Encaixar de novo volta ao encaixe automático',pg.evaluate("__HA.print.maInfo().mp.R")==r0 and pg.evaluate("__HA.S.maPlanS")==100)
    pdfp=os.path.join(T,'arte.pdf');Image.new('RGB',(round(dh*k),round(dw*k)),(40,160,200)).save(pdfp)
    pg.set_input_files('#maPlanF',pdfp);pg.wait_for_function("__HA.print.maInfo().plan&&__HA.print.maInfo().loaded.includes(__HA.print.maInfo().plan)",timeout=30000)
    pg.evaluate("__HA.set({maTxt:false})");pg.wait_for_timeout(300)  # mede só o encaixe da arte (textos do site desligados à mão)
    # o pdf.js desenha a página depois de carregar: espera a cor aparecer (até 15 s) em vez de um tempo fixo
    for _ in range(60):
        P=pg.evaluate("__HA.print.maPanels()")
        if near(P['front']['c'],(40,160,200),25): break
        pg.wait_for_timeout(250)
    ok('Planificação em PDF também funciona',near(P['front']['c'],(40,160,200),25),P['front']['c'])
    pg.evaluate("__HA.set({model:'rigida'})");pg.wait_for_timeout(500);pg.evaluate("maUI()")
    ok('Caixa de duas peças avisa que a planificação não entra',('mais de uma peça' in pg.text_content('#maPlanInf')),pg.text_content('#maPlanInf')[:80])
    # molde em branco: baixa, desenha por cima (como no Canva) e volta encaixando exato
    pg.evaluate("__HA.set({model:'cartucho'})");pg.wait_for_timeout(300)
    with pg.expect_download() as dli: pg.click('#maTpl')
    tp=os.path.join(T,'molde_branco.png');dli.value.save_as(tp);msg=pg.text_content('#maMsg')
    tim=Image.open(tp).convert('RGB');W,H=tim.size
    ok('Molde em branco: baixa um PNG de pé com as medidas no nome',dli.value.suggested_filename.startswith('Molde em branco') and H>W*0.8 and 'mm' in dli.value.suggested_filename,(dli.value.suggested_filename,W,H))
    px=list(tim.getdata());dark=sum(1 for q in px if q[0]<90 and q[1]<90 and q[2]<90)/len(px);blue=sum(1 for q in px if q[2]>200 and q[0]<80)/len(px)
    ok('Molde em branco: tem linhas de corte e de sangria',dark>.001 and blue>.0005,(dark,blue))
    ok('Molde em branco: explica como usar no Canva com o tamanho em mm',('Canva' in msg and 'mm' in msg),msg[:80])
    art=Image.new('RGB',(W,H),(220,30,30));art.paste((30,40,220),(0,H//2,W,H));ap=os.path.join(T,'arte_no_molde.png');art.save(ap)
    pg.set_input_files('#maPlanF',ap);pg.wait_for_function("__HA.print.maInfo().mp&&__HA.print.maInfo().mp.tpl!==undefined&&__HA.print.maInfo().loaded.includes(__HA.print.maInfo().plan)",timeout=15000);pg.wait_for_timeout(600)
    pg.evaluate("__HA.set({maTxt:false})");pg.wait_for_timeout(300)  # mede só o encaixe da arte (textos do site desligados à mão)
    mp=pg.evaluate("__HA.print.maInfo().mp");inf=pg.text_content('#maPlanInf')
    ok('Arte feita sobre o molde em branco: encaixe exato, com corte e sangria cobertos',mp['tpl'] and abs(mp['m']-1)<.006 and mp['cut'] and mp['bleed'] and 'encaixe exato' in inf,(mp,inf[:60]))
    P=pg.evaluate("__HA.print.maPanels()")
    ok('Arte feita sobre o molde em branco: fica de pé na caixa (topo da frente vermelho, base azul)',near(P['front']['a'],RED) and near(P['front']['b'],BLUE) and near(P['top']['c'],RED) and near(P['bottom']['c'],BLUE),(P['front']['a'],P['front']['b'],P['top']['c'],P['bottom']['c']))
    for m in ['automatico','vela_vitrine','auto_inclinada']:
        pg.evaluate(f"__HA.set({{model:'{m}',maPlan:''}})");pg.wait_for_timeout(300)
        with pg.expect_download() as d2: pg.click('#maTpl')
        f2=os.path.join(T,f'm_{m}.png');d2.value.save_as(f2);w2,h2=Image.open(f2).size;Image.new('RGB',(w2,h2),(200,40,140)).save(f2+'.png')
        pg.set_input_files('#maPlanF',f2+'.png');pg.wait_for_function("__HA.print.maInfo().loaded.includes(__HA.print.maInfo().plan)&&__HA.print.maInfo().mp&&__HA.print.maInfo().mp.tpl!==undefined",timeout=15000);pg.wait_for_timeout(500)
        pg.evaluate("__HA.set({maTxt:false})");pg.wait_for_timeout(300)  # mede só o encaixe da arte (textos do site desligados à mão)
        mp=pg.evaluate("__HA.print.maInfo().mp");sh=max(pg.evaluate("__HA.print.maShare([200,40,140],25)"))
        ok(f'Molde em branco do modelo {m}: a arte volta encaixando exato e cobre o molde',mp['tpl'] and mp['cut'] and mp['bleed'] and sh>.9,(mp,round(sh,3)))
    pg.evaluate("__HA.set({model:'cartucho'})");pg.click('#maPlanRm');pg.wait_for_timeout(300)
    ok('Remover planificação volta os textos do site',pg.evaluate("__HA.S.maTxt")==True and pg.evaluate("__HA.S.maPlan")=='')
    ok('Nenhum erro de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
