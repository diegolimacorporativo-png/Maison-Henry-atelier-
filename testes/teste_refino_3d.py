# Refinamento 3 e 4: faces curvas do travesseiro e berço no 3D de mais modelos
import math
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def old_arcs(W,L,d,loft,nu=40,nv=60):
    au=0;px=pz=0
    for i in range(nu+1):
        u=i/nu;x=(u-.5)*W*.96;z=loft/2*math.sin(math.pi*u)**.55
        if i: au+=math.hypot(x-px,z-pz)
        px,pz=x,z
    av=0;py=pz=0
    for j in range(nv+1):
        v=j/nv;y=2*d+v*(L-2*d);z=loft/2*math.sin(math.pi*v)**.3
        if j: av+=math.hypot(y-py,z-pz)
        py,pz=y,z
    return au,av
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1000)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(1200)
    # 3) travesseiro: arco da face curva = largura/comprimento do papel
    for st in ["rl:10,rw:7,rh:4","rl:16,rw:10,rh:6","rl:8,rw:5,rh:2"]:
        r=pg.evaluate("(()=>{__HA.set({model:'travesseiro',%s,ins:false,see3d:false});const a=__HA.b3();const X=__HA.xm('travesseiro');return{a,X:{W:X.W,L:X.L,d:X.d,loft:X.loft}}})()"%st)
        c=r['a']['curved'];X=r['X'];au,av=old_arcs(X['W'],X['L'],X['d'],X['loft'])
        ok(f'Travesseiro ({st}): face curva com a mesma largura e comprimento do papel',len(c)==2 and r['a']['ok'] and max(x['err'] for x in c)<.05,
           f"largura {c[0]['largura']:.2f}/{c[0]['papel_largura']:.2f} mm, comprimento {c[0]['comprimento']:.2f}/{c[0]['papel_comprimento']:.2f} mm (antes: {au:.2f} e {av:.2f} mm)")
    # 4) berço visível e compatível no 3D
    for m,st in [('gaveta',"rl:10,rw:7,rh:4"),('livro',"rl:12,rw:8,rh:4"),('vitrine',"rl:12,rw:8,rh:4"),('cilindrica',"cd:6,ch:10,clh:3"),('cartucho',"dh:11.5,dw:5.8,dd:3.6"),('rigida',"rl:14,rw:9,rh:5")]:
        r=pg.evaluate("(()=>{__HA.set({model:'%s',%s,ins:true,see3d:true,insShape:'frasco',bH:8,bW:3,bD:2,insA:3,insH:1.5,insGap:1});return __HA.b3()})()"%(m,st))
        h=pg.inner_text('#h3');bc=[x for x in r.get('curved',[]) if x['face']=='berço']
        need=m in ['gaveta','livro','vitrine','cilindrica']
        ok(f'{m}: berço e frasco aparecem no 3D'+(' e a plataforma cabe na caixa' if need else ''),'berço' in h and r['ok'] and (not need or (bc and bc[0]['err']==0)),(f"plataforma {bc[0]['iw']:.1f} × {bc[0]['id']:.1f} mm em espaço de {bc[0]['dL']:.1f} × {bc[0]['dW']:.1f} mm" if bc else h))
    r=pg.evaluate("(()=>{__HA.set({model:'gaveta',ins:true,see3d:false});return __HA.b3()})()")
    ok('Com a opção desligada, o 3D volta ao normal (sem berço)',not any(x['face']=='berço' for x in r.get('curved',[])))
    pg.evaluate("localStorage.setItem('atelie_caixas_v1',JSON.stringify({model:'gaveta',rl:10,rw:7,rh:4,ins:true,see3d:true,insShape:'frasco'}))");pg.reload();pg.wait_for_timeout(3000)
    ok('Site abre normalmente com um projeto salvo com berço no 3D ligado',pg.evaluate("!!window.__HA"))
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
