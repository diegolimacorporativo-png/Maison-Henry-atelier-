# Etapa 7: gera amostras reais de todos os modelos e confere as medidas dentro dos arquivos
import re, zlib, json, os, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/';OUT=os.environ.get('HA_TEST_OUTPUT','/tmp/henry-atelier-amostras')\nos.makedirs(OUT,exist_ok=True)
MODELS=[('cartucho','Cartucho',"dh:11.5,dw:5.8,dd:3.6"),('cilindrica','Cilindrica',"cd:6,ch:10,clh:3"),('rigida','Rigida',"rl:12,rw:8,rh:5"),('luva','Luva',"rl:10,rw:7,rh:4"),('gaveta','Gaveta',"rl:10,rw:7,rh:4"),('travesseiro','Travesseiro',"rl:10,rw:7,rh:4"),('hexagonal','Hexagonal',"rl:6,rw:6,rh:10"),('livro','Caixa livro',"rl:12,rw:8,rh:4"),('vitrine','Vitrine',"rl:12,rw:8,rh:4"),('automatico','Fundo automatico',"rl:11.5,rw:5.8,rh:3.6")]
def bbox(pls):
    xs=[x for pl in pls for x,y in pl];ys=[y for pl in pls for x,y in pl];return (min(xs),min(ys),max(xs),max(ys))
rows=[];fails=0
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    for k,nome,st in MODELS:
        pg.evaluate("(()=>{__HA.set({model:'%s',%s,ins:false,tagOn:false,labOn:false,imp:false,mInt:true,pT:.4,vMarks:true,vSafe:true});})()"%(k,st))
        V=pg.evaluate("__HA.vec()");val=pg.evaluate("__HA.val()")
        files={}
        for btn,suf in [('dlpdf','casa.pdf'),('pdfPro','grafica.pdf'),('svgOut','vetorial.svg')]:
            with pg.expect_download(timeout=180000) as d: pg.evaluate(f"document.getElementById('{btn}').click()")
            fn=f'{OUT}/{nome} - {suf}';d.value.save_as(fn);files[suf]=fn
        # PDF de casa: páginas
        data=open(files['casa.pdf'],'rb').read();casa=[(round(float(a)/72*25.4),round(float(c)/72*25.4)) for a,c in re.findall(rb'/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]',data)]
        # PDF gráfica: confere a faca da 1ª folha dentro do PDF
        data=open(files['grafica.pdf'],'rb').read();mb=[(float(a)/72*25.4,float(c)/72*25.4) for a,c in re.findall(rb'/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]',data)]
        streams=[]
        for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream',data,re.S):
            try: streams.append(zlib.decompress(m.group(1)))
            except Exception: streams.append(m.group(1))
        vec=sorted([s for s in streams if s.count(b' l\n')>3],key=lambda s:-s.count(b' l\n'))
        cb=bbox(V[0]['vec']['cut'])
        def found(sheet):
            c=bbox(sheet['vec']['cut']);PH=sheet['PH']
            for st_ in vec:
                pts=[(float(x)/72*25.4,PH-float(y)/72*25.4) for x,y in re.findall(rb'([\d.]+) ([\d.]+) [ml]\n',st_)]
                if pts and all(any(abs(v-q)<.05 for v in vals) for q,vals in [(c[0],[x for x,y in pts]),(c[2],[x for x,y in pts]),(c[1],[y for x,y in pts]),(c[3],[y for x,y in pts])]):return True
            return False
        pdf_ok=all(found(sh) for sh in V if sh['vec'] and sh['vec']['cut'])
        # SVG: faca da 1ª folha
        root=ET.fromstring(open(files['vetorial.svg'],encoding='utf-8').read())
        g=[x for x in root.iter('{http://www.w3.org/2000/svg}g') if (x.get('id') or '')=='corte-1'][0]
        sp=[[tuple(map(float,q.split(','))) for q in pl.get('points').split()] for pl in g.iter('{http://www.w3.org/2000/svg}polyline')]
        sb=bbox(sp);svg_ok=abs((sb[2]-sb[0])-(cb[2]-cb[0]))<.05 and abs((sb[3]-sb[1])-(cb[3]-cb[1]))<.05
        inside=all(0<=x<=sh['PW'] and 0<=y<=sh['PH'] for sh in V for pl in sh['vec']['cut']+sh['vec']['fold'] for x,y in pl)
        ok=pdf_ok and svg_ok and inside and not val['E']
        fails+=0 if ok else 1
        rows.append({'modelo':nome,'medidas':st.replace(':',' ').replace(',',' · '),'folhas_casa':len(casa),'tam_folhas':sorted(set(f'{min(a)}×{max(a)}' for a in casa)),'faca_mm':f'{cb[2]-cb[0]:.1f} × {cb[3]-cb[1]:.1f}','cortes':sum(len(x['vec']['cut']) for x in V),'vincos':sum(len(x['vec']['fold']) for x in V),'pdf_ok':pdf_ok,'dentro_da_folha':inside,'svg_ok':svg_ok,'avisos':val['W']})
        print(('OK    ' if ok else 'FALHA ')+json.dumps(rows[-1],ensure_ascii=False))
    print('erros JS:',errs[:2]);b.close()
json.dump(rows,open('/tmp/amostras.json','w'),ensure_ascii=False,indent=1)
print(f'\n{len(rows)-fails}/{len(rows)} modelos conferidos')
