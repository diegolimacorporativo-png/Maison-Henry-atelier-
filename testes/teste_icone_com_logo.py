# Correção: "Ícone principal" (Desenhos e estampas) não mudava nada quando havia logo enviado
import base64,io
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
im=Image.new('RGBA',(300,300),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((20,20,280,280),fill=(230,230,250,255));d.ellipse((90,40,300,250),fill=(0,0,0,0))
buf=io.BytesIO();im.save(buf,'PNG');logo='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
SNAP="(()=>{const c=document.getElementById('pv');return c.toDataURL()})()"
def same(a,b):
    A=Image.open(io.BytesIO(base64.b64decode(a.split(',')[1]))).convert('L');B=Image.open(io.BytesIO(base64.b64decode(b.split(',')[1]))).convert('L')
    if A.size!=B.size:return False
    return sum(1 for x,y in zip(A.getdata(),B.getdata()) if abs(x-y)>30)/ (A.size[0]*A.size[1]) < 0.0005
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,adv:true,emblem:'coroa'});document.getElementById('advTg').click();__HA.sg('pers')");pg.wait_for_timeout(500)
    # sem logo: o desenho muda a caixa
    a=pg.evaluate(SNAP);pg.click("#icEmblem button[data-k='flor']");pg.wait_for_timeout(600);b2=pg.evaluate(SNAP)
    ok('Sem logo: escolher um desenho muda a caixa',not same(a,b2))
    # com logo: antes da correção nada mudava
    pg.set_input_files('#lgFile',files=[{'name':'logo.png','mimeType':'image/png','buffer':buf.getvalue()}]);pg.wait_for_timeout(1500)
    ok('Com logo: aviso explica que o logo aparece no lugar do desenho',pg.is_visible('#icNote') and 'logo' in pg.inner_text('#icNoteT'),pg.inner_text('#icNoteT'))
    a=pg.evaluate(SNAP);pg.click("#icEmblem button[data-k='margarida']");pg.wait_for_timeout(800);b2=pg.evaluate(SNAP)
    ok('Com logo: escolher um desenho agora muda a caixa (desenho no lugar do logo)',not same(a,b2) and pg.evaluate("__HA.S.iconOverLogo")==True)
    ok('Com logo: botão "Voltar a usar meu logo" aparece',pg.is_visible('#icBack'))
    c2=pg.evaluate(SNAP);pg.click("#icEmblem button[data-k='estrela']");pg.wait_for_timeout(800);d2=pg.evaluate(SNAP)
    ok('Trocar de desenho continua funcionando',not same(c2,d2))
    pg.click('#icBack');pg.wait_for_timeout(800);e2=pg.evaluate(SNAP)
    ok('Voltar a usar meu logo: a caixa volta a mostrar o logo',same(e2,a) and pg.evaluate("__HA.S.iconOverLogo")==False)
    pg.click("#icEmblem button[data-k='lua']");pg.wait_for_timeout(500);pg.set_input_files('#lgFile',files=[{'name':'logo.png','mimeType':'image/png','buffer':buf.getvalue()}]);pg.wait_for_timeout(1500)
    ok('Enviar um logo novo volta a mostrar o logo',pg.evaluate("__HA.S.iconOverLogo")==False)
    pg.evaluate("localStorage.setItem('atelie_caixas_v1',JSON.stringify({model:'cartucho',emblem:'flor'}))");pg.reload();pg.wait_for_function('window.__HA')
    ok('Projeto antigo abre com o logo como antes',pg.evaluate("__HA.S.iconOverLogo")==False)
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
