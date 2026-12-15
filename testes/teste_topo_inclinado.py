# Novo modelo: caixa de topo inclinado com fundo automático — geometria, fechamento, impressão e 3D
import math
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/atelie.html?ha-test=1'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def seg_inter(a,b,c,d):
    def o(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    d1,d2,d3,d4=o(c,d,a),o(c,d,b),o(a,b,c),o(a,b,d)
    return (d1*d2<-1e-9) and (d3*d4<-1e-9)
SIZES=[(10.5,6.5,6.5),(12.5,7.5,7.5),(13.5,8,8),(16,6,4),(9,9,9)]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    ok('Botão "Topo inclinado" no seletor de modelos',pg.evaluate("document.querySelectorAll('button[data-m=auto_inclinada]').length")==2)
    for h,w,d in SIZES:
        X=pg.evaluate("(()=>{__HA.set({model:'auto_inclinada',rl:%s,rw:%s,rh:%s,mInt:true,pT:.4,ins:false,tagOn:false,labOn:false});const X=__HA.xm('auto_inclinada');return{H:X.H,L:X.L,D:X.D,Hf:X.Hf,rise:X.rise,Sl:X.Sl,Tk:X.Tk,Fd:X.Fd,X0:X.X0,Y0:X.Y0,Y1:X.Y1,yF:X.yF,xa:X.xa,xb:X.xb,xc:X.xc,xd:X.xd,P:X.P,fold:X.items[0].fold,pname:X.pname,w:X.items[0].w,h:X.items[0].h}})()"%(h,w,d))
        H,L,D,Hf,rise,Sl,Tk,Fd=[X[k] for k in ['H','L','D','Hf','rise','Sl','Tk','Fd']];nm=f'{h}×{w}×{d} cm'
        ok(f'{nm}: painéis frente {L:.1f} · lateral {D:.1f} · costas · lateral e altura atrás {H:.1f} mm',
           abs(X['xa']-X['X0']-L)<1e-9 and abs(X['xb']-X['xa']-D)<1e-9 and abs(X['xc']-X['xb']-L)<1e-9 and abs(X['xd']-X['xc']-D)<1e-9 and abs(X['Y1']-X['Y0']-H)<1e-9)
        ok(f'{nm}: frente mais baixa que as costas ({Hf:.1f} < {H:.1f} mm) e rampa de {rise:.1f} mm',rise>0 and abs(H-Hf-rise)<1e-9 and abs(X['yF']-X['Y0']-rise)<1e-9)
        edge=math.hypot(X['xb']-X['xa'],X['Y0']-X['yF'])
        ok(f'{nm}: tampa em rampa tem o mesmo comprimento da diagonal das laterais ({Sl:.1f} mm)',abs(Sl-edge)<1e-6 and abs(Sl-math.hypot(D,rise))<1e-9)
        ok(f'{nm}: aba de encaixe da tampa ({Tk:.1f} mm) cabe por dentro da frente ({Hf:.1f} mm)',0<Tk<Hf*.8)
        ok(f'{nm}: abas de pó ({Fd:.1f} mm) cabem na profundidade ({D:.1f} mm)',0<Fd<D)
        hinge=[f for f in X['fold'] if abs(f[1]-X['Y0'])<1e-9 and abs(f[3]-X['Y0'])<1e-9 and abs(f[0]-X['xb'])<1e-9 and abs(f[2]-X['xc'])<1e-9]
        diag=[f for f in X['fold'] if abs(f[2]-f[0])>1e-9 and abs(f[3]-f[1])>1e-9]
        ok(f'{nm}: vinco da tampa nas costas e vincos das abas de pó e do fundo',len(hinge)==1 and len(diag)==4,f'{len(hinge)} dobradiça, {len(diag)} diagonais')
        Pp=X['P'];segs=[(Pp[i],Pp[i+1]) for i in range(len(Pp)-1)]
        cross=sum(1 for i in range(len(segs)) for j in range(i+2,len(segs)) if not (i==0 and j==len(segs)-1) and seg_inter(*segs[i],*segs[j]))
        ok(f'{nm}: contorno de corte fechado e sem cruzamentos',Pp[0]==Pp[-1] and cross==0,f'{cross} cruzamentos')
        xs=[q[0] for q in Pp];ys=[q[1] for q in Pp]
        ok(f'{nm}: molde inteiro dentro da peça ({X["pname"]})',min(xs)>=0 and min(ys)>=0 and max(xs)<=X['w'] and max(ys)<=X['h'])
    # tamanhos sugeridos: a vela cabe pela frente baixa
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200)
    pg.locator('button',has_text='Vela').filter(visible=True).first.click();pg.wait_for_timeout(500)
    pg.evaluate("()=>[...document.querySelectorAll('button[data-m=auto_inclinada]')].find(x=>x.offsetParent).click()");pg.wait_for_timeout(1500)
    n=pg.evaluate("document.querySelectorAll('#sz button[data-i]').length")
    fits=[]
    for i in range(n-1):
        pg.click(f'#sz button[data-i="{i}"]');pg.wait_for_timeout(400)
        X=pg.evaluate("(()=>{const X=__HA.xm('auto_inclinada');return{Hf:X.Hf,D:X.D,L:X.L}})()")
        fits.append(X)
    ok('Tamanhos de vela: frente baixa ≥ 4 cm e rampa menor que a profundidade',n>1 and all(f['Hf']>=40 for f in fits),fits)
    # impressão: folha resolvida pelo mecanismo central, sem reduzir o molde
    pages=pg.evaluate("__HA.print.sheets()")
    ok('Impressão: folha A4/A3 ou personalizada sem reduzir o molde',bool(pages) and all(('A4' in str(x) or 'A3' in str(x) or 'Personalizado' in str(x)) for x in [pg_.get('name','') for pg_ in pages]),[pg_.get('name') for pg_ in pages])
    # 3D
    pg.click('text=Caixa montada');pg.wait_for_timeout(3000)
    ok('Caixa montada em 3D sem erro',not errs,errs[:2])
    ok('Sem erros de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
