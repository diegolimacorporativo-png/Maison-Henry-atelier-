# Testes automáticos da Etapa 2: geometria, validação, compatibilidade e projetos
import json, math, sys
from playwright.sync_api import sync_playwright
R=[]
def ok(name,cond,info=''):
    R.append((name,bool(cond),info));print(('PASSOU ' if cond else 'FALHOU ')+name+(' — '+str(info) if info else ''))
JSNAN="(o)=>{let bad=0;const walk=v=>{if(typeof v==='number'){if(!isFinite(v))bad++}else if(Array.isArray(v))v.forEach(walk);else if(v&&typeof v==='object')Object.values(v).forEach(walk)};walk(o);return bad}"
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000},accept_downloads=True);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    # 1) compatibilidade: projeto antigo (sem mInt) continua igual
    pg.goto('file:///home/claude/atelie-de-caixas.html');pg.wait_for_timeout(3500)
    pg.evaluate("localStorage.setItem('atelie_caixas_v1',JSON.stringify({model:'cartucho',dh:11.5,dw:5.8,dd:3.6}))");pg.reload();pg.wait_for_timeout(3500)
    g=pg.evaluate("(()=>{const G=__HA.geom();return{KP:G.KP,H:G.H,W:G.W,D:G.D,m:__HA.S.mInt}})()")
    ok('Projeto antigo abre sem compensação (mesmo molde de antes)',g['KP']==0 and abs(g['H']-115)<1e-6 and abs(g['W']-58)<1e-6 and abs(g['D']-36)<1e-6 and g['m'] is False,g)
    # 2) projeto novo: medidas internas + papel
    pg.evaluate("localStorage.clear()");pg.reload();pg.wait_for_timeout(3500)
    for pt in [0.3,0.4,0.5]:
        g=pg.evaluate(f"(()=>{{__HA.set({{model:'cartucho',mInt:true,pT:{pt},dh:11.5,dw:5.8,dd:3.6}});const G=__HA.geom();return{{H:G.H,W:G.W,D:G.D,netW:G.netW,netH:G.netH,T:G.T,G:G.G}}}})()")
        ok(f'Cartucho interno 11,5×5,8×3,6 + papel {pt} mm',abs(g['H']-(115+pt))<1e-6 and abs(g['W']-(58+pt))<1e-6 and abs(g['D']-(36+pt))<1e-6 and abs(g['netW']-(g['H']+2*(g['D']+g['T'])))<1e-6 and abs(g['netH']-(2*g['D']+2*g['W']+g['G']))<1e-6,g)
    # 3) geometria de todos os modelos em vários tamanhos: sem NaN, cabe na folha, sem erro
    sizes={'cartucho':[(4,2,1.5),(11.5,5.8,3.6),(25,15,12)],'cilindrica':[(3,4,1),(8,12,3),(12,25,6)],'rigida':[(4,4,2),(15,10,5),(30,20,10)]}
    for m in ['luva','gaveta','travesseiro','hexagonal','livro','vitrine']: sizes[m]=[(4,3,2),(12,8,4),(25,18,9)]
    for m,L in sizes.items():
        for a,b2,c in L:
            st={'model':m}
            if m=='cartucho': st.update(dh=a,dw=b2,dd=c)
            elif m=='cilindrica': st.update(cd=a,ch=b2,clh=c)
            else: st.update(rl=a,rw=b2,rh=c)
            r=pg.evaluate("(st)=>{__HA.set(st);const M=st.model,G=M==='cartucho'?__HA.geom():M==='cilindrica'?__HA.cyl():M==='rigida'?__HA.rig():__HA.xm(M);const P=G.pages||[{PW:G.PW,PH:G.PH,items:[]}];return{G:JSON.parse(JSON.stringify({cut:G.cut||null,fold:G.fold||null,bounds:G.bounds||null,pages:(G.pages||[]).map(p=>({PW:p.PW,PH:p.PH}))})),v:__HA.val()}}",st)
            nan=pg.evaluate(JSNAN,r['G'])
            ok(f'{m} {a}×{b2}×{c}: geometria válida',nan==0 and not r['v']['E'],{'NaN':nan,'erros':r['v']['E'],'avisos':len(r['v']['W'])})
    # 4) validação bloqueia medidas impossíveis
    for st,desc in [({'model':'cartucho','dh':0,'dw':5,'dd':3},'altura zero'),({'model':'cartucho','dh':float('nan') if False else -2,'dw':5,'dd':3},'altura negativa'),({'model':'cilindrica','cd':6,'ch':5,'clh':6},'tampa maior que a caixa'),({'model':'rigida','rl':80,'rw':10,'rh':5},'comprimento de 80 cm')]:
        v=pg.evaluate("(st)=>{__HA.set(st);return __HA.val()}",st)
        ok(f'Validação barra {desc}',len(v['E'])>0,v['E'][:1])
    # PDF bloqueado quando inválido
    pg.evaluate("__HA.set({model:'cartucho',dh:0,dw:5,dd:3})");
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("document.getElementById('dlpdf').click()");pg.wait_for_timeout(800)
    ok('PDF não é gerado com medida inválida','Não gerei o PDF' in pg.inner_text('#msg'),pg.inner_text('#msg'))
    # 5) PDF real com medidas válidas: tamanho da página em mm
    pg.evaluate("__HA.set({model:'cartucho',mInt:true,pT:.4,dh:11.5,dw:5.8,dd:3.6})")
    with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('dlpdf').click()")
    path=d.value.path();data=open(path,'rb').read()
    import re
    boxes=[tuple(float(x) for x in m) for m in re.findall(rb'/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]',data)]
    mm=[(round(w/72*25.4,1),round(h/72*25.4,1)) for w,h in boxes]
    ok('PDF gerado com páginas em tamanho real (A4 = 210×297 mm)',len(mm)>0 and all(sorted(x)==[210.0,297.0] or sorted(x)==[297.0,420.0] for x in mm),mm)
    # 6) projetos: salvar, duplicar, renomear, backup e restaurar
    pg.evaluate("localStorage.removeItem('atelie_projetos_v1')")
    pg.evaluate("document.querySelector('[data-g=proj]')?.click()")
    pg.evaluate("document.getElementById('pName').value='Teste Maison'");pg.evaluate("document.getElementById('pSave').click()");pg.wait_for_timeout(300)
    pg.on('dialog',lambda dlg: dlg.accept('Teste Renomeado') if dlg.type=='prompt' else dlg.accept())
    pg.evaluate("[...document.querySelectorAll('#plist button')].find(b=>b.textContent==='Duplicar').click()");pg.wait_for_timeout(200)
    L=pg.evaluate("JSON.parse(localStorage.getItem('atelie_projetos_v1'))")
    ok('Duplicar projeto',len(L)==2 and any('cópia' in x['name'] for x in L),[x['name'] for x in L])
    pg.evaluate("[...document.querySelectorAll('#plist button')].find(b=>b.textContent==='Renomear').click()");pg.wait_for_timeout(200)
    L=pg.evaluate("JSON.parse(localStorage.getItem('atelie_projetos_v1'))")
    ok('Renomear projeto',any(x['name']=='Teste Renomeado' for x in L),[x['name'] for x in L])
    pg.evaluate("__HA.set({dh:12})");pg.wait_for_timeout(200)
    dirty=pg.inner_text('#pDirty')
    with pg.expect_download() as d: pg.evaluate("document.getElementById('pBak').click()")
    bk=json.load(open(d.value.path()))
    ok('Backup baixado com todos os projetos',bk.get('app')=='henry-atelie' and len(bk['projects'])==2,len(bk['projects']))
    pg.evaluate("localStorage.removeItem('atelie_projetos_v1')")
    pg.set_input_files('#pImp',d.value.path());pg.wait_for_timeout(500)
    L=pg.evaluate("JSON.parse(localStorage.getItem('atelie_projetos_v1')||'[]')")
    ok('Restaurar backup depois de apagar tudo',len(L)==2,[x['name'] for x in L])
    # backup malicioso
    open('/tmp/mal.json','w').write(json.dumps({'app':'henry-atelie','projects':[{'name':'x','state':{'logo':'data:image/svg+xml;base64,PHN2Zz4=','dh':'<script>','evil':'1'}}]}))
    pg.set_input_files('#pImp','/tmp/mal.json');pg.wait_for_timeout(400)
    L=pg.evaluate("JSON.parse(localStorage.getItem('atelie_projetos_v1')||'[]')")
    st=L[-1]['state'] if L else {}
    ok('Backup suspeito é limpo (sem SVG, sem campos estranhos, sem texto no lugar de número)',st.get('logo','')=='' and 'evil' not in st and 'dh' not in st,st)
    open('/tmp/lixo.json','w').write('isso não é json')
    pg.set_input_files('#pImp','/tmp/lixo.json');pg.wait_for_timeout(300)
    ok('Arquivo inválido é recusado com aviso','não é um backup válido' in pg.inner_text('#msg'),pg.inner_text('#msg'))
    # histórico
    H=pg.evaluate("JSON.parse(localStorage.getItem('atelie_hist_v1')||'[]')")
    ok('Versões recentes guardadas automaticamente',len(H)>=1,len(H))
    ok('Aviso de alterações não salvas aparece','não salvas' in dirty,dirty[:60])
    ok('Nenhum erro de JavaScript na página',not errs,errs[:3])
    b.close()
n=sum(1 for r in R if r[1]);print(f'\n{n}/{len(R)} testes passaram')
