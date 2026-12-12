# Testes: textos da arte em curvas (vetor) no PDF para gráfica e no SVG
import re, subprocess, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
MODELS=[('cartucho',"dh:11.5,dw:5.8,dd:3.6"),('cilindrica',"cd:6,ch:10,clh:3"),('rigida',"rl:12,rw:8,rh:5"),('luva',"rl:10,rw:7,rh:4"),('gaveta',"rl:10,rw:7,rh:4"),('travesseiro',"rl:10,rw:7,rh:4"),('hexagonal',"rl:6,rw:6,rh:10"),('livro',"rl:12,rw:8,rh:4"),('vitrine',"rl:12,rw:8,rh:4")]
def render(pdf,pre):
    for f in os.listdir('/tmp'):
        if f.startswith(pre):os.remove('/tmp/'+f)
    subprocess.run(['pdftoppm','-r','100','-f','1','-l','1','-png',pdf,'/tmp/'+pre],check=True);subprocess.run(['pdfimages','-f','1','-l','1','-png',pdf,'/tmp/'+pre+'img'],check=True)
    pg_=[f for f in os.listdir('/tmp') if f.startswith(pre+'-')][0];im=[f for f in os.listdir('/tmp') if f.startswith(pre+'img')][0]
    return np.array(Image.open('/tmp/'+pg_).convert('L')).astype(int),np.array(Image.open('/tmp/'+im).convert('L')).astype(int)
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1300,'height':1000},accept_downloads=True);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    # 1) todos os modelos: textos convertidos
    for m,st in MODELS:
        r=pg.evaluate("(async()=>{__HA.set({model:'%s',%s,ins:false,tagOn:false,labOn:false,vText:true});return await __HA.vtxt()})()"%(m,st))
        n=sum(x['n'] for x in r['pages'])
        ok(f'{m}: textos da arte viram curvas',n>0 and not r['fail'],f'{n} textos')
    # 2) aparência igual e texto fora da imagem (cartucho e hexagonal, com dourado metálico)
    for m,st in [('cartucho',"dh:11.5,dw:5.8,dd:3.6"),('hexagonal',"rl:6,rw:6,rh:10")]:
        for metal in ['false','true']:
            pdfs={}
            for vt in ['true','false']:
                pg.evaluate("__HA.set({model:'%s',%s,metal:%s,vText:%s})"%(m,st,metal,vt))
                with pg.expect_download(timeout=180000) as d: pg.evaluate("document.getElementById('pdfPro').click()")
                fn=f'/tmp/v_{m}_{metal}_{vt}.pdf';d.value.save_as(fn);pdfs[vt]=fn
            pv,iv=render(pdfs['true'],'pv');pr,ir=render(pdfs['false'],'pr')
            look=(abs(pv-pr)>60).mean()*100;gone=(abs(iv-ir)>60).mean()*100
            ok(f'{m}{" metálico" if metal=="true" else ""}: página com textos em curvas fica igual à de antes',look<1.0,f'{look:.2f}% de pixels diferentes')
            ok(f'{m}{" metálico" if metal=="true" else ""}: os textos saíram da imagem (estão em vetor)',gone>0.05,f'{gone:.2f}% da imagem mudou')
    # 3) SVG com camada de textos e degradê do dourado
    pg.evaluate("__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,metal:true,vText:true})")
    svg=pg.evaluate("__HA.svgA()")
    ok('SVG: camada "Textos em curvas" com caminhos vetoriais',('id="textos-1"' in svg) and svg.count('<path d="M')>20,svg.count('<path d="M'))
    ok('SVG: dourado metálico mantido como degradê vetorial','<linearGradient' in svg)
    ok('SVG: sem <text> nem fontes externas (não depende da fonte na gráfica)','<text' not in svg and '@font-face' not in svg)
    # 4) acentos e cedilha
    r=pg.evaluate("(async()=>{__HA.set({b1:'Ação',b2:'Pétala Çã',metal:false});return await __HA.vtxt()})()")
    ok('Acentos e cedilha viram curvas (Ação, Pétala Çã)',sum(x['n'] for x in r['pages'])>0 and not r['fail'])
    # 5) opção desligada
    pg.evaluate("__HA.set({b1:'Maison',b2:'Henry',vText:false})");svg=pg.evaluate("__HA.svgA()")
    ok('Opção desligada: textos continuam como imagem','id="textos-1"' not in svg)
    ok('Sem erros de JavaScript',not errs,errs[:2]);b.close()
    # 6) fontes fora do ar: avisa e gera mesmo assim
    b=p.chromium.launch();ctx=b.new_context(accept_downloads=True);ctx.route(re.compile(r'@fontsource'),lambda r:r.abort());pg=ctx.new_page();pg.goto(URL);pg.wait_for_function('window.__HA')
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,vText:true,metal:false})")
    with pg.expect_download(timeout=180000) as d: pg.evaluate("document.getElementById('pdfPro').click()")
    ok('Fontes fora do ar: o PDF sai mesmo assim e avisa que os textos foram como imagem',open(d.value.path(),'rb').read(4)==b'%PDF' and 'como imagem' in pg.inner_text('#msg'),pg.inner_text('#msg'))
    b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
