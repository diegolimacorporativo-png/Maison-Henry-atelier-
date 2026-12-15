# Berço em todos os modelos de caixa: gera o molde, a base do berço cabe no fundo da caixa e a altura livre é a da parte mais baixa.
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/atelie.html?ha-test=1'
MS=['cartucho','rigida','luva','gaveta','travesseiro','hexagonal','livro','vitrine','automatico','auto_expositor','auto_aberta','auto_inclinada','auto_alca','maleta','cubo_frente','portao','pedestal','petala','vela_vitrine','cubo_abas','sabonete_onda','sacola','bolsinha','buque_caixa','buque_cone','cilindrica']
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    for m in MS:
        bad=[]
        for cat in ['perfume','splash','vela','sabonete']:
            r=pg.evaluate("""([m,cat])=>{try{__HA.set({model:m,cat,ins:true});const z=sizeList()[0];if(z&&m!=='cartucho'){if(m==='cilindrica')__HA.set({cd:z.d,ch:z.h});else __HA.set({rl:z.l,rw:z.w,rh:z.h})}
              const A=__HA.axes(),G=__HA.ins(),Sm=__HA.insSmart();return {iw:A.iw,id:A.id,hi:A.hi,ok:!!(G&&(G.items||G.cut)),st:Sm&&Sm.status}}catch(e){return {erro:String(e).slice(0,140)}}}""",[m,cat])
            if 'erro' in r or not r['ok'] or not r['st'] or not(r['iw']>0 and r['id']>0 and r['hi']>0):bad.append((cat,r))
        ok(f'{m}: berço gera molde e o berço inteligente responde nos 4 produtos',not bad,bad[:2])
    # casos com geometria especial
    r=pg.evaluate("(()=>{__HA.set({model:'buque_cone',rl:15,rw:9,rh:4,ins:true});return __HA.axes()})()")
    ok('Cone de buquê: berço no fundo quadrado (4 × 4 cm), não na boca',abs(r['iw']-38.5)<.01 and abs(r['id']-38.5)<.01 and abs(r['hi']-150)<.01,r)
    r=pg.evaluate("(()=>{__HA.set({model:'auto_inclinada',rl:12.5,rw:7.5,rh:7.5,ins:true});const X=__HA.xm('auto_inclinada');return {hi:__HA.axes().hi,Hf:X.Hf}})()")
    ok('Topo inclinado: altura livre do berço é a da frente baixa',abs(r['hi']-(r['Hf']-.4))<1.5,r)
    ok('Sem erros de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
