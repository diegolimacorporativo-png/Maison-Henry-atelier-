import os,subprocess
from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def EV(pg,expr):
    return pg.evaluate('__ER.ev(function(E){with(E){return (%s)}})'%expr)
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(**p.devices['iPhone 13'],accept_downloads=True);pg=ctx.new_page();e=[];pg.on('pageerror',lambda x:e.append(str(x)));alerts=[]
    pg.on('dialog',lambda d:(alerts.append(d.message),d.accept()))
    pg.goto('http://localhost:8765/estudio-rotulos.html');pg.wait_for_timeout(1500)
    pg.evaluate("localStorage.removeItem('henry_rotulo_folha_mista_v1')");pg.reload();pg.wait_for_timeout(1200)
    ok('Folha mista aparece vazia',pg.is_visible('#mixBox') and 'vazia' in pg.text_content('#mixInfo'))
    sz=EV(pg,"[W/10,H/10]");full=EV(pg,"sheetLayout().count")
    pg.fill('#mixName','Vanilla Amber');pg.fill('#mixQty','5');pg.click('#mixAdd');pg.wait_for_timeout(300)
    EV(pg,"(bg='#1b3a5c',render(),0)");pg.wait_for_timeout(200)
    pg.fill('#mixName','Oud Royal');pg.fill('#mixQty','7');pg.click('#mixAdd');pg.wait_for_timeout(300)
    info=pg.text_content('#mixInfo');ok('Dois rótulos diferentes na mesma folha, com total e folhas',('2 rótulos' in info and '12 cópias' in info),info)
    pl=EV(pg,"(()=>{const P=mixPlan();return {per:P.L.count,pages:P.pages.length}})()")
    ok('Usa o mesmo encaixe da folha cheia',pl['per']==full,(pl['per'],full))
    ok('Prévia mostra os dois rótulos',pg.evaluate("document.querySelectorAll('#mixPreview image').length")==min(12,full))
    pg.click('#mixList [data-mx="+"][data-i="0"]');ok('Botão + aumenta a quantidade',EV(pg,"MIX[0].qty")==6)
    # tamanho diferente é recusado
    EV(pg,"(W=W+100,render(),0)");pg.click('#mixAdd');pg.wait_for_timeout(300)
    ok('Tamanho diferente é recusado com aviso',alerts and 'tamanho só' in alerts[-1] and EV(pg,"MIX.length")==2,alerts[-1:] )
    EV(pg,"(W=W-100,render(),0)")
    pg.reload();pg.wait_for_timeout(1200);ok('Folha mista continua salva depois de recarregar',EV(pg,"MIX.length")==2)
    # muitas cópias -> várias folhas
    EV(pg,"(MIX[1].qty=%d,mixSave(),mixUI(),0)"%(full+3));pg.wait_for_timeout(200)
    with pg.expect_download() as d: pg.click('#mixPdf')
    f='/tmp/mista.pdf';d.value.save_as(f);info2=subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout
    npg=[l for l in info2.splitlines() if l.startswith('Pages')][0].split()[-1];size=[l for l in info2.splitlines() if 'Page size' in l][0]
    exp=EV(pg,"mixPlan().pages.length")
    ok('PDF com várias folhas A4 em tamanho real',int(npg)==exp and ('(A4)' in size),(npg,exp,size))
    ppi=subprocess.run(['pdfimages','-list',f],capture_output=True,text=True).stdout.splitlines()[2].split()
    ok('PDF em 300 dpi',ppi[12]=='300' or ppi[12]=='301',ppi[12:14])
    pg.locator('#mixBox').screenshot(path='/tmp/mix_box.png')
    ok('Sem erro de JavaScript',not e,e[:2])
    b.close()
print(f'{sum(R)}/{len(R)} testes aprovados')
