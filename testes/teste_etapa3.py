# Testes automáticos da Etapa 3: faca vetorial, PDF para gráfica e SVG
import json, re, zlib, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
def bbox(pls):
    xs=[x for pl in pls for x,y in pl];ys=[y for pl in pls for x,y in pl];return (min(xs),min(ys),max(xs),max(ys)) if xs else None
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000},accept_downloads=True);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(3500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    # 1) cartucho: a faca vetorial tem exatamente o tamanho do molde planificado
    for h,w,d in [(9.4,5.4,2.8),(11.5,5.8,3.6),(13.5,7,4.2)]:
        r=pg.evaluate(f"(()=>{{__HA.set({{model:'cartucho',mInt:true,pT:.4,dh:{h},dw:{w},dd:{d},ins:false,tagOn:false,labOn:false,imp:false}});const G=__HA.geom();return{{G:{{netW:G.netW,netH:G.netH,rot:G.rot}},P:__HA.vec()}}}})()")
        v=r['P'][0]['vec'];bb=bbox(v['cut']);bw,bh=bb[2]-bb[0],bb[3]-bb[1]
        if r['G']['rot']: bw,bh=bh,bw
        ok(f'Cartucho {h}×{w}×{d}: faca vetorial = molde ({r["G"]["netW"]:.1f} × {r["G"]["netH"]:.1f} mm)',abs(bw-r['G']['netW'])<.05 and abs(bh-r['G']['netH'])<.05 and len(v['fold'])>0,f'faca {bw:.2f} × {bh:.2f} mm, {len(v["cut"])} cortes, {len(v["fold"])} vincos')
        inside=all(0<=x<=r['P'][0]['PW'] and 0<=y<=r['P'][0]['PH'] for pl in v['cut']+v['fold'] for x,y in pl)
        ok(f'Cartucho {h}×{w}×{d}: faca inteira dentro da folha',inside)
        ok(f'Cartucho {h}×{w}×{d}: área segura gerada (6 painéis)',len(v['safe'])>=6,len(v['safe']))
    # 2) todos os modelos geram faca com corte e vinco
    for m in ['cilindrica','rigida','luva','gaveta','travesseiro','hexagonal','livro','vitrine']:
        st={'model':m,'ins':False,'tagOn':False,'labOn':False}
        st.update({'cd':6,'ch':10,'clh':3} if m=='cilindrica' else {'rl':10,'rw':7,'rh':4})
        P=pg.evaluate("(st)=>{__HA.set(st);return __HA.vec()}",st)
        nc=sum(len(x['vec']['cut']) for x in P if x['vec']);nf=sum(len(x['vec']['fold']) for x in P if x['vec'])
        ok(f'{m}: faca vetorial com corte e vinco',nc>0 and nf>0,f'{len(P)} folha(s), {nc} cortes, {nf} vincos')
    P=pg.evaluate("(()=>{__HA.set({model:'hexagonal',rl:6,rw:6,rh:10,ins:false,tagOn:false,labOn:false});return __HA.vec()})()")
    ok('Área de cola sai como camada vetorial separada (hexagonal)',sum(len(x['vec']['glue']) for x in P)>=1)
    # 3) berço, tags dobradas e rótulos
    P=pg.evaluate("(()=>{__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,ins:true,insShape:'rect',tagOn:true,tagFold:true,tagShape:'arredondada',labOn:true});return __HA.vec()})()")
    ok('Berço, tags e rótulos também saem com faca vetorial',len(P)>=4 and all(x['vec'] and len(x['vec']['cut'])>0 for x in P),[len(x['vec']['cut']) for x in P])
    tg=P[2]['vec'];fold=tg['fold']
    near=0
    for f in fold:
        (x1,y1),(x2,y2)=f[0],f[-1]
        for t in [.25,.5,.75]:
            qx,qy=x1+(x2-x1)*t,y1+(y2-y1)*t
            near+=any(abs(x-qx)<.15 and abs(y-qy)<.15 for pl in tg['cut'] for x,y in pl)
    ok('Tag dobrada: o corte não passa por cima da linha de dobra',len(fold)>0 and near==0,f'{len(fold)} vincos, {near} pontos de corte sobre a dobra')
    # 4) PDF para gráfica: páginas reais, arte + faca vetorial
    pg.evaluate("__HA.set({model:'cartucho',mInt:true,pT:.4,dh:11.5,dw:5.8,dd:3.6,ins:false,tagOn:false,labOn:false,vMarks:true,vSafe:true})")
    with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('pdfPro').click()")
    data=open(d.value.path(),'rb').read()
    mb=[(round(float(a)/72*25.4,1),round(float(c)/72*25.4,1)) for a,c in re.findall(rb'/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]',data)]
    # margem mínima de 5 mm: o 50 ml (corte de 204 mm de altura) não cabe nos 210 mm do A4, então a folha é A3
    ok('PDF para gráfica: 2 páginas por folha (arte + faca), tamanho real (A3, margem de 5 mm)',len(mb)==2 and all(sorted(x)==[297.0,420.0] for x in mb),mb)
    streams=[]
    for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream',data,re.S):
        try: streams.append(zlib.decompress(m.group(1)))
        except Exception: streams.append(m.group(1))
    vec=[s for s in streams if s.count(b' l\n')>20]
    ok('PDF para gráfica: linhas de corte e vinco são vetores (não imagem)',len(vec)>=1,f'{max((s.count(b" l") for s in streams),default=0)} segmentos vetoriais')
    # mede a faca dentro do PDF: os extremos do corte gravado têm que aparecer nas coordenadas do PDF
    if vec:
        P=pg.evaluate("__HA.vec()");cb=bbox(P[0]['vec']['cut']);hit=[False]*4
        PHmm=P[0].get('PH',297)  # altura real da folha decidida pelo mecanismo central (A4 paisagem = 210 mm)
        for st_ in vec:
            pts=[(float(x)/72*25.4,PHmm-float(y)/72*25.4) for x,y in re.findall(rb'([\d.]+) ([\d.]+) [ml]\n',st_)]
            h=[any(abs(x-cb[0])<.05 for x,y in pts),any(abs(x-cb[2])<.05 for x,y in pts),any(abs(y-cb[1])<.05 for x,y in pts),any(abs(y-cb[3])<.05 for x,y in pts)]
            if all(h):hit=h;break
        ok('PDF para gráfica: a faca dentro do PDF está na posição e medida exatas',all(hit),f'faca {cb[2]-cb[0]:.2f} × {cb[3]-cb[1]:.2f} mm na folha')
    # 5) SVG vetorial
    with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('svgOut').click()")
    raw=open(d.value.path(),encoding='utf-8').read();root=ET.fromstring(raw);ns={'s':'http://www.w3.org/2000/svg'}
    ok('SVG: arquivo válido em milímetros',root.get('width','').endswith('mm') and root.get('viewBox') is not None,(root.get('width'),root.get('height')))
    ids=[g.get('id') for g in root.iter('{http://www.w3.org/2000/svg}g')]
    ok('SVG: camadas separadas de arte, corte, vinco, área segura e marcas',all(any(i and i.startswith(k) for i in ids) for k in ['arte-','corte-','vinco-','area-segura-','marcas-']),[i for i in ids if i][:8])
    cut=[g for g in root.iter('{http://www.w3.org/2000/svg}g') if (g.get('id') or '').startswith('corte-1')][0]
    pls=[[tuple(map(float,q.split(','))) for q in pl.get('points').split()] for pl in cut.iter('{http://www.w3.org/2000/svg}polyline')]
    bb=bbox(pls);bw,bh=bb[2]-bb[0],bb[3]-bb[1];G=pg.evaluate("(()=>{const G=__HA.geom();return{netW:G.netW,netH:G.netH,rot:G.rot}})()")
    if G['rot']: bw,bh=bh,bw
    ok('SVG: medida da faca de corte confere com o molde',abs(bw-G['netW'])<.05 and abs(bh-G['netH'])<.05,f'{bw:.2f} × {bh:.2f} mm')
    ok('SVG: sem scripts dentro do arquivo','<script' not in raw.lower())
    # 6) PDF de casa continua igual (regressão)
    with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('dlpdf').click()")
    data=open(d.value.path(),'rb').read()
    ok('PDF de casa continua funcionando',data[:4]==b'%PDF' and len(re.findall(rb'/Type /Page\b',data))>=2)
    ok('Nenhum erro de JavaScript',not errs,errs[:3])
    b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
