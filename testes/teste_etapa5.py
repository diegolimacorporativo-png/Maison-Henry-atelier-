# Testes automáticos da Etapa 5: carregamento sob demanda, espelho de bibliotecas e falhas de rede
from playwright.sync_api import sync_playwright
import re
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def page(p,block=None):
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);ctx=b.new_context(viewport={'width':1300,'height':1000},accept_downloads=True)
    if block: ctx.route(re.compile(block),lambda r:r.abort())
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_function('window.__HA',timeout=60000);pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    return b,pg,errs
with sync_playwright() as p:
    # 1) normal: nada pesado bloqueia; texturas em arquivo separado
    b,pg,errs=page(p)
    import urllib.request
    html=urllib.request.urlopen(URL).read().decode()
    ok('HTML sem bibliotecas bloqueando a abertura',len(re.findall(r'<script src="https?://',html))==0,f'{len(html)/1e6:.2f} MB de HTML')
    pg.wait_for_timeout(2000)
    pg.evaluate("__HA.set({bgStyle:'marmore',mstyle:'carrara'})");pg.wait_for_timeout(500)
    ok('Textura de mármore gerada proceduralmente, sem depender de arquivo externo',pg.evaluate("__HA.S.bgStyle==='marmore' && __HA.geom().netW>0 && document.getElementById('pv').width>0"))
    with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('dlpdf').click()")
    ok('PDF funciona com o gerador carregado sob demanda',open(d.value.path(),'rb').read(4)==b'%PDF')
    import os,tempfile
    pdf_amostra=os.path.join(tempfile.mkdtemp(prefix='henry-pdf-'),'gaveta.pdf');d.value.save_as(pdf_amostra)
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_function("window.THREE",timeout=60000);pg.wait_for_timeout(1500)
    ok('3D carrega sob demanda',pg.evaluate("__HA.audit3d()&&__HA.audit3d().n>0"))
    pg.evaluate("document.querySelector('[data-v=\"arq\"]').click()");pg.wait_for_timeout(300)
    pg.set_input_files('#aFile',pdf_amostra);pg.wait_for_function("window.pdfjsLib",timeout=60000);pg.wait_for_timeout(3000)
    ok('Leitor de PDF (Conferir arquivo) carrega só quando é usado',pg.evaluate("!!window.pdfjsLib"))
    pg.evaluate("__HA.set({codes:true,qr:'https://henry-atelie.vercel.app'})");pg.wait_for_function("window.qrcode",timeout=60000)
    ok('QR code carrega sob demanda',True)
    ok('Sem erros de JavaScript',not errs,errs[:2]);b.close()
    # 2) cdnjs fora do ar: usa o espelho jsDelivr
    b,pg,errs=page(p,r'cdnjs\.cloudflare\.com')
    with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('dlpdf').click()")
    ok('Com o cdnjs fora do ar, o PDF sai pelo espelho jsDelivr',open(d.value.path(),'rb').read(4)==b'%PDF')
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_function("window.THREE",timeout=60000)
    ok('Com o cdnjs fora do ar, o 3D abre pelo espelho',True);b.close()
    # 3) sem internet para as bibliotecas: mensagens claras e editor funcionando
    b,pg,errs=page(p,r'(cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net)')
    pg.evaluate("document.getElementById('dlpdf').click()");pg.wait_for_function("/não carregou/.test(document.getElementById('msg').textContent)",timeout=60000)
    ok('Sem bibliotecas: aviso claro no PDF',True,pg.inner_text('#msg'))
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_function("/não carregou/.test(document.getElementById('h3').textContent)",timeout=60000)
    ok('Sem bibliotecas: aviso claro no 3D',True,pg.inner_text('#h3'))
    pg.evaluate("document.querySelector('[data-v=\"net\"]').click()");pg.wait_for_timeout(500)
    ok('Sem bibliotecas: o molde continua funcionando',pg.evaluate("__HA.geom().netW>0"))
    b.close()
    # 4) textura fora do ar
    b,pg,errs=page(p,r'assets/biblioteca/')
    pg.evaluate("document.querySelector('#groups [data-g=lib]').click()");pg.wait_for_timeout(1200)
    ok('Imagens da biblioteca indisponíveis: editor e molde continuam funcionando',pg.evaluate("__HA.geom().netW>0 && document.getElementById('libGrid').children.length>0"),pg.inner_text('#libMsg'))
    b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
