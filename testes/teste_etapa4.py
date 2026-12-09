# Testes automáticos da Etapa 4: 2D x 3D, berço com folga e berço no 3D
from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
MODELS=[('cartucho',"dh:11.5,dw:5.8,dd:3.6"),('cilindrica',"cd:6,ch:10,clh:3"),('rigida',"rl:12,rw:8,rh:5"),('luva',"rl:10,rw:7,rh:4"),('gaveta',"rl:10,rw:7,rh:4"),('hexagonal',"rl:6,rw:6,rh:10"),('livro',"rl:12,rw:8,rh:4"),('vitrine',"rl:12,rw:8,rh:4")]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/atelie-de-caixas.html');pg.wait_for_timeout(3500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(1200)
    # 1) cada face do 3D tem a mesma medida e proporção do painel do molde
    for m,st in MODELS:
        for k in [1,1.6]:
            st2=','.join(f"{a.split(':')[0]}:{round(float(a.split(':')[1])*k,1)}" for a in st.split(','))
            r=pg.evaluate("(()=>{__HA.set({model:'%s',%s,ins:false,see3d:false});return __HA.b3()})()"%(m,st2))
            ok(f'{m} ({st2}): 3D igual ao molde',r and r['n']>=4 and r['ok'],f"{r['n']} faces conferidas, diferença máx. {r['mm']:.2f} mm")
    # 2) berço com folga
    g=pg.evaluate("(()=>{__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,ins:true,insShape:'frasco',botK:'retangular',bW:5.3,bD:3.1,bH:10.5,insGap:1});return __HA.ins()})()")
    ok('Berço: furo = frasco + 1 mm de folga de cada lado',abs(g['hw']-55)<1e-6 and abs(g['hd']-33)<1e-6,f"furo {g['hw']} × {g['hd']} mm para frasco 53 × 31 mm")
    g=pg.evaluate("(()=>{__HA.set({insGap:0});return __HA.ins()})()")
    ok('Berço: folga zero mantém o furo do tamanho do frasco',abs(g['hw']-53)<1e-6 and abs(g['hd']-31)<1e-6)
    pg.evaluate("localStorage.setItem('atelie_caixas_v1',JSON.stringify({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,ins:true,insShape:'frasco',bW:5.3,bD:3.1,bH:10.5}))");pg.reload();pg.wait_for_timeout(3500)
    ok('Projeto antigo: berço abre sem folga extra (igual a antes)',pg.evaluate("__HA.S.insGap")==0)
    # 3) validação de altura
    v=pg.evaluate("(()=>{__HA.set({model:'cartucho',mInt:true,dh:9.4,dw:5.8,dd:3.6,ins:true,insShape:'frasco',bH:10.5,bW:4.5,bD:2.5,insGap:1});return __HA.val()})()")
    ok('Aviso quando o frasco é mais alto que a caixa',any('não fecha' in w for w in v['W']),v['W'])
    v=pg.evaluate("(()=>{__HA.set({dh:11.5});return __HA.val()})()")
    ok('Sem aviso quando o frasco cabe (10,5 cm em caixa de 11,5 cm)',not any('mais alto' in w or 'não fecha' in w for w in v['W']),v['W'])
    v=pg.evaluate("(()=>{__HA.set({model:'rigida',rl:14,rw:9,rh:3,insShape:'deitado',insH:1.5,bD:3.1});return __HA.val()})()")
    ok('Aviso quando o frasco deitado sobre o berço passa da altura',any('deitado' in w for w in v['W']),[w for w in v['W'] if 'deitado' in w][:1])
    # 4) berço e frasco dentro da caixa no 3D
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(800)
    for m,st in [('cartucho',"dh:11.5,dw:5.8,dd:3.6,insShape:'frasco'"),('rigida',"rl:14,rw:9,rh:5,insShape:'deitado'")]:
        r=pg.evaluate("(()=>{__HA.set({model:'%s',%s,ins:true,see3d:true,bH:10.5,bW:5.3,bD:3.1,insH:1.5,insGap:1});const a=__HA.b3();let n=0;window.__R3c=0;return a})()"%(m,st))
        n=pg.evaluate("(()=>{let n=0;const c=document.getElementById('c3');return document.getElementById('h3').textContent})()")
        ok(f'{m}: 3D mostra berço e frasco dentro da caixa transparente','berço' in n and r['ok'],n)
    ok('Nenhum erro de JavaScript',not errs,errs[:3])
    b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
