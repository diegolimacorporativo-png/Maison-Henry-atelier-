# Berço no 3D usa o frasco escolhido (cada modelo de frasco muda a forma no 3D)
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
SIG="""(()=>{const R=__HA.r3();let v=0,n=0,bx=new THREE.Box3();R.grp.traverse(o=>{if(o.isMesh&&o.userData.inside&&o.geometry&&o.geometry.attributes.position){const c=o.geometry.attributes.position.count;if(c>60){v+=c;n++;o.updateWorldMatrix(true,false);bx.expandByObject(o)}}});const z=new THREE.Vector3();bx.getSize(z);return [n,v,+z.x.toFixed(3),+z.y.toFixed(3),+z.z.toFixed(3)]})()"""
KS=['retangular','facetado','redondo','gota','splash','rollon','ambar','cilindro']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1100,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_function('window.THREE',timeout=20000);pg.wait_for_timeout(800)
    for nome,base in [('em pé (cartucho)',"model:'cartucho',dh:11.5,dw:5.8,dd:3.6,ins:true,see3d:true,insShape:'frasco',bH:10.5,bW:5.3,bD:3.1,insH:3"),('deitado (rígida)',"model:'rigida',rl:14,rw:9,rh:5,ins:true,see3d:true,insShape:'deitado',bH:10.5,bW:5.3,bD:3.1,insH:1.5")]:
        sig={}
        for k in KS:
            pg.evaluate("__HA.set({%s,botK:'%s'});__HA.b3()"%(base,k));pg.wait_for_timeout(300)
            sig[k]=tuple(pg.evaluate(SIG))
        ok(f'Frasco aparece dentro do berço — {nome}',all(s[0]>0 for s in sig.values()),{k:v[:2] for k,v in sig.items()})
        ok(f'Cada modelo de frasco gera uma forma diferente — {nome}',len(set(sig.values()))==len(KS),len(set(sig.values())))
        sz=[max(s[2:]) for s in sig.values()]
        ok(f'Frasco no tamanho da caixa (não estoura) — {nome}',all(0.3<x<3 for x in sz),sz)
    pg.evaluate("__HA.set({model:'cilindrica',cd:8,ch:10,ins:true,see3d:true,insShape:'frasco',bH:9,bW:5,bD:5,insH:2})")
    sig={}
    for k in ['cilindro','redondo','ambar']:
        pg.evaluate("__HA.set({botK:'%s'});__HA.b3()"%k);pg.wait_for_timeout(300);sig[k]=tuple(pg.evaluate(SIG))
    ok('Caixa cilíndrica também troca o frasco',len(set(sig.values()))==3 and all(s[0]>0 for s in sig.values()),sig)
    pg.evaluate("__HA.set({see3d:false});__HA.b3()");pg.wait_for_timeout(300)
    ok('Sem "ver por dentro" o frasco some',pg.evaluate(SIG)[0]==0)
    ok('Sem erros de JavaScript',not errs,errs[:2])
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
