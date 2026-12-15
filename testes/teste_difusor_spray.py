# Difusor e home spray: produtos, tamanhos, berço (frasco + varetas em pé ou deitadas; válvula e gatilho), impressão e 3D.
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/atelie.html?ha-test=1'
MS=['cartucho','rigida','luva','gaveta','travesseiro','hexagonal','livro','vitrine','automatico','auto_expositor','auto_aberta','auto_inclinada','auto_alca','maleta','cubo_frente','portao','pedestal','petala','vela_vitrine','cubo_abas','sabonete_onda','sacola','bolsinha','buque_caixa','buque_cone','cilindrica']
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
ST="""()=>{const S=__HA.S,A=__HA.axes(),Sm=__HA.insSmart();let kc=null;if(S.insShape==='kit')kc=kitCav(A.iw,A.id).map(v=>({k:v.k,w:v.w,h:v.h,ok:v.ok}));
 return{type:S.type,botK:S.botK,b:[S.bW,S.bD,S.bH],shape:S.insShape,kit:S.insKit,box:[S.dh,S.dw,S.dd],smart:Sm&&Sm.status,iss:Sm&&Sm.issues,kc,sheets:__HA.print.sheets().map(x=>x.name),geo:__HA.print.geo().netW,sw:__HA.print.sheets()[0].content.w}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    cats=pg.evaluate("[...document.querySelectorAll('#cats button')].map(b=>b.dataset.k)")
    ok('Difusor e Home spray aparecem na escolha do produto',{'difusor','home_spray'}<=set(cats),cats)
    ok('Assistente também oferece Difusor e Home spray',pg.evaluate("document.querySelectorAll('#wzCat [data-k=difusor],#wzCat [data-k=home_spray]').length")==2)
    def pick(cat,i):
        pg.evaluate(f"()=>document.querySelector('#cats button[data-k={cat}]').click()");pg.wait_for_timeout(400)
        pg.evaluate(f"()=>document.querySelector('#sz button[data-i=\"{i}\"]').click()");pg.wait_for_timeout(400)
        pg.evaluate("__HA.set({ins:true})");pg.wait_for_timeout(300)
        return pg.evaluate(ST)
    for i,(nm,kit) in enumerate([('100 ml em pé','difusor_pe'),('100 ml deitadas','difusor_deitado'),('250 ml em pé','difusor_pe'),('250 ml deitadas','difusor_deitado')]):
        r=pick('difusor',i);r['reed']=24.5 if i<2 else 29.5
        ok(f'Difusor {nm}: tipo, frasco e encaixe do berço certos',r['type']=='DIFUSOR DE AMBIENTES' and r['botK']=='difusor' and r['shape']=='kit' and r['kit']==kit,(r['type'],r['botK'],r['shape'],r['kit']))
        ok(f'Difusor {nm}: frasco e varetas cabem no berço e o berço inteligente aprova',r['kc'] and all(v['ok'] for v in r['kc']) and r['smart']=='ok',(r['kc'],r['smart'],r['iss']))
        if kit=='difusor_pe':ok(f'Difusor {nm}: caixa tem a altura das varetas em pé ({r["reed"]} cm)',r['box'][0]>=r['reed'],r['box'])
        else:
            sl=[v for v in r['kc'] if v['k']=='varetas'][0]
            ok(f'Difusor {nm}: canal das varetas comporta o comprimento ({r["reed"]} cm)',max(sl['w'],sl['h'])>=r['reed']*10,sl)
        ok(f'Difusor {nm}: folha resolvida sem reduzir o molde e igual à caixa atual',r['sheets'] and abs(r['geo']-r['sw'])<.5,(r['sheets'],r['geo'],r['sw']))
    for i,(nm,bk) in enumerate([('válvula','splash_bomba'),('gatilho','gatilho')]):
        r=pick('home_spray',i)
        ok(f'Home spray {nm}: tipo, frasco e berço aprovados',r['type']=='HOME SPRAY' and r['botK']==bk and r['shape']=='frasco' and r['smart']=='ok' and r['box'][0]>=r['b'][2],(r['botK'],r['shape'],r['smart'],r['iss'],r['box'],r['b']))
    # outros modelos recebem tamanhos calculados
    bad=[]
    for m in MS:
        for cat in ['difusor','home_spray']:
            x=pg.evaluate("""([m,cat])=>{try{__HA.set({model:m,cat,ins:true});const L=sizeList();if(!L||!L.length)return 'sem tamanhos';const z=L[0];if(m==='cilindrica')__HA.set({cd:z.d,ch:z.h});else if(m!=='cartucho')__HA.set({rl:z.l,rw:z.w,rh:z.h});const Sm=__HA.insSmart();return Sm&&Sm.status?'':'sem berço'}catch(e){return String(e).slice(0,120)}}""",[m,cat])
            if x:bad.append((m,cat,x))
    ok('Todos os 26 modelos têm tamanhos e berço para Difusor e Home spray',not bad,bad[:4])
    # a folha acompanha a troca de produto (não reaproveita a caixa anterior)
    pg.evaluate("()=>document.querySelector('#models button[data-m=cartucho]').click()");pg.wait_for_timeout(600)
    pick('splash',3);r=pick('perfume',0)
    ok('Folha de impressão acompanha a caixa nova ao trocar de produto',abs(r['geo']-r['sw'])<.5,(r['geo'],r['sw']))
    pick('difusor',0);pg.evaluate("__HA.set({see3d:true})")
    pg.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Caixa montada'&&b.offsetParent).click()");pg.wait_for_timeout(2500)
    pick('home_spray',1);pg.wait_for_timeout(2000)
    ok('Caixa montada com frasco, varetas e gatilho sem erro de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
