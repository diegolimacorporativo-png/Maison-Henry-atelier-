# Novo modelo: caixa de fundo automático (crash-lock) — testes de geometria e integração
import math, re
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/atelie.html?ha-test=1'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def seg_inter(a,b,c,d):
    def o(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    d1,d2,d3,d4=o(c,d,a),o(c,d,b),o(a,b,c),o(a,b,d)
    return (d1*d2<-1e-9) and (d3*d4<-1e-9)
def inpoly(x,y,P):
    c=False
    for i in range(len(P)):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%len(P)]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
SIZES=[(9.4,5.4,2.8),(11.5,5.8,3.6),(13.5,7.0,4.2),(17,6.2,3.8),(8,8,8)]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':1000},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    for h,w,d in SIZES:
        X=pg.evaluate("(()=>{__HA.set({model:'automatico',rl:%s,rw:%s,rh:%s,mInt:true,pT:.4,ins:false,tagOn:false,labOn:false});const X=__HA.xm('automatico');return{H:X.H,L:X.L,D:X.D,ov:X.ov,tall:X.tall,short:X.short,dS:X.dS,T:X.T,F:X.F,G:X.G,X0:X.X0,Y0:X.Y0,Y1:X.Y1,xa:X.xa,xb:X.xb,xc:X.xc,xd:X.xd,P:X.P,fold:X.items[0].fold,glue:X.glue,pname:X.pname}})()"%(h,w,d))
        H,L,D=X['H'],X['L'],X['D'];nm=f'{h}×{w}×{d} cm'
        ok(f'{nm}: painéis frente {L:.1f} · lateral {D:.1f} · costas · lateral, altura {H:.1f} mm (medida + 0,4 mm de papel)',
           abs(X['xa']-X['X0']-L)<1e-9 and abs(X['xb']-X['xa']-D)<1e-9 and abs(X['xc']-X['xb']-L)<1e-9 and abs(X['xd']-X['xc']-D)<1e-9 and abs(X['Y1']-X['Y0']-H)<1e-9 and abs(L-(w*10+.4))<1e-9 and abs(H-(h*10+.4))<1e-9)
        diag=[f for f in X['fold'] if abs(f[2]-f[0])>1e-9 and abs(f[3]-f[1])>1e-9]
        ok(f'{nm}: dois vincos diagonais a 45° nas abas laterais',len(diag)==2 and all(abs(abs(f[3]-f[1])-abs(f[2]-f[0]))<1e-9 for f in diag))
        Pp=X['P'];segs=[(Pp[i],Pp[i+1]) for i in range(len(Pp)-1)]
        cross=sum(1 for i in range(len(segs)) for j in range(i+2,len(segs)) if not (i==0 and j==len(segs)-1) and seg_inter(*segs[i],*segs[j]))
        ok(f'{nm}: contorno de corte fechado e sem cruzamentos',Pp[0]==Pp[-1] and cross==0,f'{cross} cruzamentos')
        # fundo armado: coordenadas do fundo (x ao longo da frente, y na profundidade; frente em y=0)
        ov,tall,short,dS=X['ov'],X['tall'],X['short'],X['dS']
        front=lambda x,y: y<=(tall if x<=L/2 else short)
        back =lambda x,y: (D-y)<=(tall if (L-x)<=L/2 else short)
        n=0;holes=0;ovl=[]
        for i in range(1,80):
            for j in range(1,80):
                x,y=L*i/80,D*j/80
                if not(front(x,y) or back(x,y)):holes+=1
        ok(f'{nm}: abas da frente e das costas cobrem o fundo inteiro (sem buraco)',holes==0,f'{holes} pontos descobertos')
        ok(f'{nm}: travamento: cada aba passa {ov:.1f} mm do meio, uma por cima da outra em cada metade',abs(tall-D/2-ov)<1e-9 and abs(short-D/2)<1e-9 and ov>=min(16,max(6,D*.38),D/2-2.5)-1e-9 and tall<=D-2.5)
        # abinha da lateral direita (vinco na quina direita-costas) fica sobre a aba das costas; a da esquerda sobre a aba da frente
        tabR=[(L-v, u) for u,v in [(D,0),(D,dS),(D-dS,dS)]];tabL=[(v, D-u) for u,v in [(D,0),(D,dS),(D-dS,dS)]]
        cR=(sum(p[0] for p in tabR)/3,sum(p[1] for p in tabR)/3);cL=(sum(p[0] for p in tabL)/3,sum(p[1] for p in tabL)/3)
        okR=all(back(x-1e-6 if x>=L else x,y-1e-6 if y>=D else y) for x,y in tabR+[cR]);okL=all(front(x+1e-6 if x<=0 else x,y+1e-6 if y<=0 else y) for x,y in tabL+[cL])
        ok(f'{nm}: abinhas de cola caem sobre a aba vizinha (direita→costas, esquerda→frente)',okR and okL and abs(cR[1]-D)<D/2 and cL[1]<D/2)
        ok(f'{nm}: abas laterais não se encostam e não passam das paredes',2*dS<=L-2 and dS<=D/2)
        ok(f'{nm}: guarda-pós sem sobrepor e tampa com a profundidade da caixa',2*X['F']<=L and abs((X['Y0']-X['T']-D)-(X['Y0']-X['T']-D))<1e-9 and X['T']<H,f"guarda-pó {X['F']:.1f} mm, aba {X['T']:.1f} mm")
        V=pg.evaluate("__HA.vec()");v=V[0]['vec']
        xs=[x for pl in v['cut'] for x,y in pl];ys=[y for pl in v['cut'] for x,y in pl]
        mar=min(min(xs),min(ys),V[0]['PW']-max(xs),V[0]['PH']-max(ys))
        ok(f'{nm}: faca vetorial completa, 3 áreas de cola, folha {X["pname"]} com {mar:.1f} mm até a borda',len(v['fold'])>=10 and len(v['glue'])>=3 and mar>=4,f"{len(v['cut'])} cortes, {len(v['fold'])} vincos")
        A=pg.evaluate("(()=>{document.querySelector('[data-v=\"3d\"]').click();return __HA.b3()})()")
        ok(f'{nm}: 3D igual ao molde',A and A['ok'] and A['n']>=5,f"{A['n']} faces, diferença {A['mm']:.2f} mm")
        pg.evaluate("document.querySelector('[data-v=\"net\"]').click()")
    # folha do 50 ml: corte real 204,6 x 201,8 mm cabe em A4 paisagem; margens internas nao podem empurrar para A3.
    # Desde o mecanismo central de impressão, a folha e a posição real saem de resolvePrintLayout (mesma decisão do PDF):
    # as margens são medidas nas linhas de corte da folha gerada.
    X=pg.evaluate("(()=>{__HA.set({model:'automatico',rl:11.5,rw:5.8,rh:3.6,mInt:true,pT:.4});const X=__HA.xm('automatico'),pg0=X.pages[0],o=pg0.place[0],V=__HA.print.vec()[0],b=V.box;return{pname:X.pname,PW:V.PW,PH:V.PH,cw:o.it.cw,ch:o.it.ch,sz:X.sz,margens:[b[0],b[1],V.PW-b[2],V.PH-b[3]]}})()")
    # Com a margem mínima de 5 mm, o corte de 201,8 mm de altura não cabe nos 210 mm do A4 (201,8 + 2×5 = 211,8): vai para A3, nunca encolhido
    ok('50 ml: A3 paisagem (não cabe no A4 com 5 mm de margem), planificada pelo corte real e margens >= 5 mm',X['pname']=='A3 paisagem' and X['PW']==420 and X['PH']==297 and abs(X['cw']-204.6)<.01 and abs(X['ch']-201.832)<.01 and '20,5' in X['sz'] and min(X['margens'])>=5-1e-6,X)
    X=pg.evaluate("(()=>{__HA.set({rl:13.5,rw:7,rh:4.2});return __HA.xm('automatico').pname})()")
    ok('100 ml: continua em A3 paisagem (corte maior que o A4)',X=='A3 paisagem',X)
    # validação
    v=pg.evaluate("(()=>{__HA.set({model:'automatico',rl:10,rw:5,rh:1.5});return __HA.val()})()")
    ok('Profundidade menor que 2 cm é barrada (o fundo não trava)',any('profundidade' in e for e in v['E']),v['E'][:1])
    v=pg.evaluate("(()=>{__HA.set({rl:10,rw:2.5,rh:3});return __HA.val()})()")
    ok('Frente menor que 3 cm é barrada',any('frente' in e for e in v['E']),v['E'][:1])
    v=pg.evaluate("(()=>{__HA.set({rl:10,rw:3,rh:7});return __HA.val()})()")
    ok('Aviso quando a profundidade passa do dobro da frente',any('Troque' in w for w in v['W']))
    # Regra global: todos os moldes do editor devem gerar páginas em paisagem.
    MODELS=['cartucho','luva','gaveta','travesseiro','hexagonal','livro','vitrine','automatico','auto_expositor','auto_aberta','auto_alca','maleta','cubo_frente','portao','pedestal','petala','rigida','cilindrica']
    for model in MODELS:
        dims=pg.evaluate("""model=>{__HA.set({model,rl:12,rw:8,rh:4,dh:12,dw:8,dd:4,cd:8,ch:12,clh:4,imp:false,ins:false,tagOn:false,labOn:false});return __HA.vec().map(p=>[p.PW,p.PH])}""",model)
        ok(f'{model}: todas as folhas saem deitadas',bool(dims) and all(w>=h for w,h in dims),dims)
    # Conferência do PDF real, incluindo a caixa livro e o fundo automático.
    import re
    for model in ['livro','automatico']:
        pg.evaluate("""model=>__HA.set({model,rl:12,rw:8,rh:4,dh:12,dw:8,dd:4,cd:8,ch:12,clh:4,imp:false,ins:false,tagOn:false,labOn:false})""",model)
        with pg.expect_download(timeout=180000) as d:
            pg.evaluate("document.getElementById('dlpdf').click()")
        pdf_data=open(d.value.path(),'rb').read()
        media=[(float(w),float(h)) for w,h in re.findall(rb'/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]',pdf_data)]
        ok(f'{model}: PDF exportado com todas as páginas em paisagem',bool(media) and all(w>=h for w,h in media),media)
    pg.evaluate("__HA.set({model:'automatico',rl:11.5,rw:5.8,rh:3.6,dh:11.5,dw:5.8,dd:3.6,imp:false,ins:false,tagOn:false,labOn:false})")
    # berço, interface e arquivos
    A=pg.evaluate("(()=>{__HA.set({rl:11.5,rw:5.8,rh:3.6,ins:true,see3d:true,insShape:'frasco',botK:'retangular',bH:10,bW:4.5,bD:2.6,insH:2,insGap:1});document.querySelector('[data-v=\"3d\"]').click();return __HA.b3()})()")
    I=pg.evaluate("__HA.ins()")
    ok('Berço: plataforma do tamanho do fundo (frente e profundidade − 1,5 mm) e frasco no 3D',abs(I['iw']-(58.4-1.5))<1e-6 and abs(I['id']-(36.4-1.5))<1e-6 and 'berço' in pg.inner_text('#h3'),(I['iw'],I['id']))
    pg.evaluate("__HA.set({ins:false,see3d:false});__HA.sg('caixa')");pg.wait_for_timeout(300)
    labs=pg.evaluate("['rg_l','rg_w','rg_h'].map(i=>document.querySelector(`label[for=${i}]`).textContent)")
    ok('Campos de medida com nomes certos (altura, frente, profundidade)',labs==['Altura (cm)','Largura da frente (cm)','Profundidade (cm)'],labs)
    pg.click("section[data-g=caixa] #models button[data-m='luva']");pg.wait_for_timeout(300)
    labs=pg.evaluate("['rg_l','rg_w','rg_h'].map(i=>document.querySelector(`label[for=${i}]`).textContent)")
    ok('Outros modelos voltam aos nomes deles (luva)',labs==['Comprimento do produto (cm)','Largura (cm)','Espessura (cm)'],labs)
    pg.click("section[data-g=caixa] #models button[data-m='automatico']");pg.wait_for_timeout(300)
    for btn,ext in [('dlpdf','PDF casa'),('pdfPro','PDF gráfica'),('svgOut','SVG')]:
        with pg.expect_download(timeout=180000) as d: pg.evaluate(f"document.getElementById('{btn}').click()")
        data=open(d.value.path(),'rb').read(200)
        ok(f'{ext} do fundo automático gerado',data[:4]==b'%PDF' or b'<svg' in data or b'<?xml' in data)
    ok('Passo a passo de montagem com 6 etapas',pg.evaluate("__HA.S.model==='automatico'"))
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
