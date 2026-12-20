# Refinamento 1, 2 e 6: papel nos outros modelos, sangria configurável, sangria e área segura em todos os modelos
import json, subprocess, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
XMS=[('luva',"rl:10,rw:7,rh:4"),('gaveta',"rl:10,rw:7,rh:4"),('travesseiro',"rl:10,rw:7,rh:4"),('hexagonal',"rl:6,rw:6,rh:10"),('livro',"rl:12,rw:8,rh:4"),('vitrine',"rl:12,rw:8,rh:4")]
def bbox(pls):
    xs=[x for pl in pls for x,y in pl];ys=[y for pl in pls for x,y in pl];return (min(xs),min(ys),max(xs),max(ys))
CMP="(a,b)=>{const A=JSON.stringify(a.cut||a.items.map(i=>i.cut)),B=JSON.stringify(b.cut||b.items.map(i=>i.cut));if(A===B)return 0;const fa=A.match(/-?[\\d.]+(e-?\\d+)?/g).map(Number),fb=B.match(/-?[\\d.]+(e-?\\d+)?/g).map(Number);if(fa.length!==fb.length)return 1e9;return Math.max(...fa.map((v,i)=>Math.abs(v-fb[i])))}"
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("()=>{window.__cmp="+CMP+"}")
    # 1) compensação = mesmas medidas + espessura em cada dimensão
    for m,st in XMS:
        kv=dict(x.split(':') for x in st.split(','));plus=','.join(f"{k}:{float(v)+0.04}" for k,v in kv.items())
        r=pg.evaluate("(()=>{__HA.set({model:'%s',%s,mInt:true,pT:.4});const a=__HA.xm('%s'),keep=JSON.stringify([__HA.S.rl,__HA.S.rw,__HA.S.rh]);__HA.set({%s,mInt:false});const b=__HA.xm('%s');__HA.set({%s});return{d:__cmp(a,b),keep}})()"%(m,st,m,plus,m,st))
        ok(f'{m}: medidas internas = molde com +0,4 mm de papel em cada medida',r['d']<1e-6,f"diferença {r['d']:.2e} mm")
        r2=pg.evaluate("(()=>{__HA.set({model:'%s',%s,mInt:true,pT:.4});__HA.xm('%s');return [__HA.S.rl,__HA.S.rw,__HA.S.rh]})()"%(m,st,m))
        ok(f'{m}: as medidas digitadas não mudam depois do cálculo',[round(x,6) for x in r2]==[float(kv['rl']),float(kv['rw']),float(kv['rh'])],r2)
    r=pg.evaluate("(()=>{__HA.set({model:'cilindrica',cd:6,ch:10,clh:3,mInt:true,pT:.4});const a=__HA.cyl();__HA.set({cd:6.04,ch:10.04,mInt:false});const b=__HA.cyl();__HA.set({cd:6,ch:10});return{a:a.Cb,b:b.Cb,d:__cmp({cut:a.items.map(i=>i.name)},{cut:b.items.map(i=>i.name)})}})()")
    ok('Cilíndrica: medidas internas usam diâmetro + espessura (volta = π × (D + 0,4 mm))',abs(r['a']-r['b'])<1e-9 and abs(r['a']-3.141592653589793*60.4)<1e-6,f"volta {r['a']:.2f} mm")
    r=pg.evaluate("(()=>{__HA.set({model:'rigida',rl:12,rw:8,rh:5,mInt:true});const a=JSON.stringify(__HA.rig().boards);__HA.set({mInt:false});const b=JSON.stringify(__HA.rig().boards);return a===b})()")
    ok('Rígida não muda (o papelão já tem a compensação própria)',r)
    pg.evaluate("localStorage.setItem('atelie_caixas_v1',JSON.stringify({model:'luva',rl:10,rw:7,rh:4}))");pg.reload();pg.wait_for_function('window.__HA');pg.evaluate("()=>{window.__cmp="+CMP+"}")
    r=pg.evaluate("(()=>{const a=__HA.xm('luva'),b=__HA.xmraw('luva');return{m:__HA.S.mInt,d:__cmp(a,b),bl:__HA.BL()}})()")
    ok('Projeto antigo de luva abre igual (sem compensação, sangria 3 mm)',r['m'] is False and r['d']<1e-9 and r['bl']==3,r)
    # 6) sangria configurável
    for B in [2,3,5]:
        V=pg.evaluate("(()=>{__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,mInt:true,pT:.4,bleedMM:%d,vBleed:true,vSafe:true,ins:false,tagOn:false,labOn:false});return __HA.vec()})()"%B)
        cb=bbox(V[0]['vec']['cut']);bb=bbox(V[0]['vec']['bleed'])
        dl=[cb[0]-bb[0],cb[1]-bb[1],bb[2]-cb[2],bb[3]-cb[3]];ok(f'Cartucho com sangria de {B} mm: limite da sangria a {B} mm do corte',sum(abs(v-B)<.05 for v in dl)>=3 and max(dl)<=B*1.2,'lados: '+', '.join(f'{v:.2f}' for v in dl)+' mm (o lado maior é a quina chanfrada da aba)')
    G=pg.evaluate("(()=>{__HA.set({bleedMM:3});const G=__HA.geom();return [G.pname,G.netW,G.netH]})()")
    # margem mínima de 5 mm: 204 + 2×5 = 214 mm passa dos 210 mm do A4, então o 50 ml agora vai para A3 (medidas do molde iguais)
    ok('Sangria padrão (3 mm): cartucho 50 ml com as mesmas medidas, em A3 paisagem pela margem de 5 mm',G[0].startswith('A3') and abs(G[1]-217.4)<.01 and abs(G[2]-204)<.01,G)
    # 2) sangria e área segura nos outros modelos
    for m,st in XMS+[('cilindrica',"cd:6,ch:10,clh:3"),('rigida',"rl:12,rw:8,rh:5")]:
        V=pg.evaluate("(()=>{__HA.set({model:'%s',%s,bleedMM:3,vBleed:true,vSafe:true});return __HA.vec()})()"%(m,st))
        nb=sum(len(x['vec']['bleed']) for x in V);ns=sum(len(x['vec']['safe']) for x in V)
        ok(f'{m}: limite da sangria e área segura gerados',nb>0 and ns>0,f'{nb} contornos de sangria, {ns} de área segura')
    # arte passa do corte (sem borda branca) na luva: confere o pixel 1,5 mm fora do corte
    pg.evaluate("__HA.set({model:'luva',rl:10,rw:7,rh:4,bleedMM:3,base:'#1a1a1a',bgStyle:'liso'})");V=pg.evaluate("__HA.vec()");cb=bbox(V[0]['vec']['cut'])
    with pg.expect_download(timeout=180000) as d: pg.evaluate("document.getElementById('pdfPro').click()")
    d.value.save_as('/tmp/luva_pro.pdf');subprocess.run(['pdftoppm','-r','200','-f','1','-l','1','-png','/tmp/luva_pro.pdf','/tmp/luvap'],check=True)
    im=np.array(Image.open([f'/tmp/{f}' for f in os.listdir('/tmp') if f.startswith('luvap-')][0]).convert('L'));px=200/25.4
    ym=(cb[1]+cb[3])/2;out=im[int(ym*px),int((cb[0]-1.5)*px)];far=im[int(ym*px),int((cb[0]-6)*px)]
    ok('Luva: a arte passa 3 mm do corte (sem borda branca) e para depois disso',out<100 and far>200,f'1,5 mm fora: {out} · 6 mm fora: {far} (0 = preto, 255 = branco)')
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
