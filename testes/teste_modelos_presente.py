# Modelos de presente (lote 2): vitrine de vela, cubo de abas, sabonete onda, sacola, bolsinha, caixa buquê e cone de buquê.
# Confere o molde (peças sem sobreposição, dentro da peça, vincos e cortes), a impressão central e a montagem em 3D.
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/atelie.html?ha-test=1'
MODELS=['vela_vitrine','cubo_abas','sabonete_onda','sacola','bolsinha','buque_caixa','buque_cone']
EXTRA={'vela_vitrine':[(6,6,8),(14,10,12)],'cubo_abas':[(6,6,6),(14,10,12)],'sabonete_onda':[(9,3,6),(12,5,14)],'sacola':[(10,6,12),(26,10,30)],
       'bolsinha':[(6,2.5,5),(14,6,12)],'buque_caixa':[(6,6,8),(14,10,14)],'buque_cone':[(10,7,3),(22,14,6)]}
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def inpoly(x,y,P):
    c=False
    for i in range(len(P)):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%len(P)]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
def overlap(A,B,step=.9):
    ax0,ay0,ax1,ay1=min(p[0] for p in A),min(p[1] for p in A),max(p[0] for p in A),max(p[1] for p in A)
    bx0,by0,bx1,by1=min(p[0] for p in B),min(p[1] for p in B),max(p[0] for p in B),max(p[1] for p in B)
    x0,y0,x1,y1=max(ax0,bx0)+.6,max(ay0,by0)+.6,min(ax1,bx1)-.6,min(ay1,by1)-.6
    n=0;y=y0+.137
    while y<y1:
        x=x0+.211
        while x<x1:
            if inpoly(x,y,A) and inpoly(x,y,B) and all(inpoly(x+dx,y+dy,A) and inpoly(x+dx,y+dy,B) for dx,dy in((.4,0),(-.4,0),(0,.4),(0,-.4))):n+=1
            x+=step
        y+=step
    return n
GEOM="""(k)=>{const X=__HA.xm(k);return X.items.map(it=>({w:it.w,h:it.h,polys:it.polys,cut:it.cut.length,fold:it.fold.length,name:it.name}))}"""
FOLD="""()=>{const sp=foldSpecs();if(!sp)return null;return sp.map(it=>{const N=netCap(it.fn(true),it.b);const px=Math.min(5,2200/Math.max(it.b[2]-it.b[0],it.b[3]-it.b[1]));const NP=netPanels(N,it.b,px);if(!NP)return{err:'sem painéis'};const PL=foldPlan(NP,it.pose);
 const big=NP.P.filter(p=>p.area>=40).length;return{panels:NP.P.length,big,order:PL.order.length,orderBig:PL.order.filter(i=>NP.P[i].area>=40).length}})}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    for k in MODELS:
        ok(f'{k}: botão no seletor de modelos',pg.evaluate(f"document.querySelectorAll('button[data-m={k}]').length")==2)
        per={c:pg.evaluate(f"(()=>{{__HA.set({{model:'{k}',cat:'{c}'}});return sizeList().map(s=>[s.l,s.w,s.h])}})()") for c in ['perfume','splash','vela','sabonete']}
        sizes=[x for c in per for x in per[c]]+[list(x) for x in EXTRA[k]]
        ok(f'{k}: tamanhos prontos para os 4 produtos',all(len(per[c])>0 for c in per))
        bad=[]
        for l,w,h in sizes:
            pg.evaluate("__HA.set({model:'%s',rl:%s,rw:%s,rh:%s,pT:.4,ins:false,tagOn:false,labOn:false})"%(k,l,w,h))
            items=pg.evaluate(GEOM,k)
            for it in items:
                pts=[q for P in it['polys'] for q in P]
                if not(min(q[0] for q in pts)>=0 and min(q[1] for q in pts)>=0 and max(q[0] for q in pts)<=it['w'] and max(q[1] for q in pts)<=it['h']):bad.append(f'{l}×{w}×{h} {it["name"]}: fora da peça')
                if it['cut']<3 or (it['fold']<1 and it['name']!='Tag'):bad.append(f'{l}×{w}×{h} {it["name"]}: {it["cut"]} cortes, {it["fold"]} vincos')
                P=it['polys']
                for i in range(len(P)):
                    for j in range(i+1,len(P)):
                        n=overlap(P[i],P[j])
                        if n>2:bad.append(f'{l}×{w}×{h} {it["name"]}: peças {i} e {j} se sobrepõem (~{n} mm²)')
        ok(f'{k}: {len(sizes)} tamanhos com molde dentro da peça, sem peças sobrepostas, com cortes e vincos',not bad,bad[:4])
        pg.evaluate("__HA.set({model:'%s',rl:%s,rw:%s,rh:%s})"%(k,*sizes[0]))
        sh=pg.evaluate("__HA.print.sheets()")
        ok(f'{k}: impressão central resolve a folha sem reduzir o molde',bool(sh) and all(any(t in str(x.get('name','')) for t in ('A4','A3','Personalizado')) for x in sh),[x.get('name') for x in sh])
        F=pg.evaluate(FOLD);G=pg.evaluate(GEOM,k)
        ok(f'{k}: montagem 3D liga todas as peças do molde (os miolos dos furos saem no corte)',bool(F) and len(F)==len(G) and all('err' not in f and f['order']==len(g['polys']) for f,g in zip(F,G)),[(f.get('order'),len(g['polys'])) for f,g in zip(F,G)])
    # 3D na tela, sem erro
    for k in MODELS:
        pg.evaluate("()=>[...document.querySelectorAll('button[data-m=%s]')].find(x=>x.offsetParent).click()"%k);pg.wait_for_timeout(700)
        pg.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Caixa montada'&&b.offsetParent).click()");pg.wait_for_timeout(2500)
        pg.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Molde'&&b.offsetParent).click()");pg.wait_for_timeout(500)
    ok('Caixa montada dos 7 modelos sem erro de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
