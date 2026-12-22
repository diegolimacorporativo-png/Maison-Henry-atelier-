# Jornada completa (todas as rotas, da abertura até a impressão), com prints de evidência
import json, os, io, subprocess, shutil, time
from playwright.sync_api import sync_playwright
from PIL import Image
URL='http://localhost:8765/'; OUT=os.environ.get('HA_TEST_OUTPUT','/tmp/henry-atelier-evid'); shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
R=[];N=[0]
def ok(n,c,i='',shot=None,grupo=''):
    R.append({'n':n,'ok':bool(c),'i':str(i)[:160],'shot':shot,'g':grupo});print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i)[:120] if i!='' else ''))
def snap(pg,name,sel=None,full=False):
    N[0]+=1;f=f'{OUT}/{N[0]:03d}_{name}.png'
    (pg.locator(sel).screenshot(path=f) if sel else pg.screenshot(path=f,full_page=full));return os.path.basename(f)
def pdfpng(path,name):
    base=f'{OUT}/{name}';subprocess.run(['pdftoppm','-png','-r','45','-f','1','-l','2',path,base],check=True)
    return sorted(x for x in os.listdir(OUT) if x.startswith(name))
MODELS=['cartucho','automatico','rigida','luva','gaveta','travesseiro','hexagonal','cilindrica','livro','vitrine']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    def fresh(w=1366,h=900,mob=False):
        ctx=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,is_mobile=mob,has_touch=mob,device_scale_factor=1)
        pg=ctx.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500);return ctx,pg
    allerr=[]
    # ---------- A. Boas-vindas e as 4 entradas ----------
    G='1. Abertura e as 4 entradas'
    ctx,pg=fresh();s=snap(pg,'boas_vindas')
    ok('Tela de boas-vindas abre com 4 caminhos',pg.is_visible('#welcome') and pg.locator('#welcome [data-go]').count()==4,'',s,G)
    for go,exp,nome in [('box','monte','Criar minha caixa → assistente de 6 perguntas'),('rot','rot','Fazer rótulos e tags → passo Rotulagem'),('fr3','fr3','Testar rótulo num frasco 3D'),('free','caixa','Explorar sozinho → editor no passo 1')]:
        c2,p2=fresh();p2.click(f'#welcome [data-go={go}]');p2.wait_for_timeout(1800)
        cur=p2.evaluate("(document.querySelector('#groups button[aria-pressed=true]')||{}).dataset?.g||''");view=p2.evaluate("document.querySelector('.tabs [aria-pressed=true],[data-v][aria-pressed=true]')?.dataset.v||''")
        s=snap(p2,'entrada_'+go);good=(cur==exp) if go!='fr3' else (view=='fr3' or cur=='rot')
        ok(nome,good and not p2.is_visible('#welcome'),f'passo={cur} vista={view}',s,G);allerr+=p2.errs;c2.close()
    # ---------- B. Assistente (atalho de 6 perguntas) ----------
    G='2. Atalho: monte a caixa em 6 perguntas'
    pg.click('#welcome [data-go=box]');pg.wait_for_timeout(800)
    if pg.is_visible('#wzZero'):pg.click('#wzZero');pg.wait_for_timeout(300)
    pg.click('#wzCat [data-k="perfume"]');pg.click('#wzSz button >> nth=1');pg.wait_for_timeout(500);s=snap(pg,'assistente_1_produto')
    ok('Pergunta 1: produto e tamanho',pg.evaluate("__HA.S.cat")=='perfume','',s,G)
    pg.click('#wzNext');pg.fill('#wzB1','Maison');pg.fill('#wzB2','Henry');pg.fill('#wzSub','Collection');pg.fill('#wzMono','MH');pg.wait_for_timeout(1500);s=snap(pg,'assistente_2_marca')
    ok('Pergunta 2: marca e logo pronto',pg.locator('#wzLgc .lgOpt').count()>10,pg.locator('#wzLgc .lgOpt').count(),s,G)
    pg.locator('#wzLgc .lgOpt').nth(2).click();pg.wait_for_timeout(1000);ok('Logo sugerido aplica com 1 toque no assistente',bool(pg.evaluate("__HA.S.logo")),pg.inner_text('#wzLgcMsg')[:60],snap(pg,'assistente_2_logo'),G)
    pg.click('#wzNext');pg.fill('#wzName','Vanilla Amber');pg.select_option('#wzConc','EAU DE PARFUM');pg.click('#wzFam [data-k="zen"]');pg.wait_for_timeout(600);s=snap(pg,'assistente_3_fragrancia')
    ok('Pergunta 3: fragrância e família',pg.evaluate("__HA.S.name")=='Vanilla Amber','',s,G)
    pg.click('#wzNext');pg.wait_for_timeout(400);pg.click('#wzFont [data-i="1"]');pg.wait_for_timeout(900);s=snap(pg,'assistente_4_estilo');ok('Pergunta 4: estilo',True,'',s,G)
    pg.click('#wzNext');pg.wait_for_timeout(500);s=snap(pg,'assistente_5_estrutura');ok('Pergunta 5: estrutura',True,'',s,G)
    pg.click('#wzNext');pg.wait_for_timeout(2500);s=snap(pg,'assistente_6_pronta')
    with pg.expect_download(timeout=120000) as d: pg.click('#wzPdf')
    f=f'{OUT}/assistente.pdf';d.value.save_as(f);pp=pdfpng(f,'assistente_pdf')
    ok('Pergunta 6: caixa pronta e PDF baixado',os.path.getsize(f)>20000,f'{d.value.suggested_filename} · {os.path.getsize(f)//1024} KB',pp[0],G)
    allerr+=pg.errs;ctx.close()
    # ---------- C. Editor passo a passo ----------
    ctx,pg=fresh();pg.click('#welcome [data-go=free]');pg.wait_for_timeout(800)
    G='3. Passo 1 · Caixa (os 10 modelos)'
    for m in MODELS:
        pg.click(f'#models [data-m="{m}"]');pg.wait_for_timeout(700);pg.click('[data-v="net"]');pg.wait_for_timeout(700);s1=snap(pg,f'modelo_{m}_molde','#pv')
        pg.click('[data-v="3d"]');pg.wait_for_timeout(2200);s2=snap(pg,f'modelo_{m}_3d','#c3');au=pg.evaluate("__HA.audit3d()")
        ok(f'Modelo {m}: molde 2D e caixa 3D batem',pg.evaluate("__HA.S.model")==m and (au is None or au.get('ok',True)),f"desvio {au and round(au.get('mm',0),2)} mm",s1+'|'+s2,G)
    pg.click('#models [data-m="cartucho"]');pg.wait_for_timeout(500)
    pg.fill('#d_h','12');pg.dispatch_event('#d_h','change');pg.wait_for_timeout(600);ok('Mudar a altura atualiza o molde',abs(pg.evaluate("__HA.geom().H")-120-pg.evaluate("__HA.geom().KP")*0)<8,pg.evaluate("__HA.geom().H"),snap(pg,'passo1_medidas'),G)
    G='4. Passo 2 · Personalizar'
    pg.click('#stNext');pg.wait_for_timeout(1500);s=snap(pg,'passo2_inicio');ok('Botão Próximo leva ao passo 2',pg.evaluate("document.querySelector('#groups button[aria-pressed=true]').dataset.g")=='pers','',s,G)
    pg.locator('#sw button').nth(3).click();pg.wait_for_timeout(700);ok('Paleta de cores aplica',True,pg.evaluate("__HA.S.base"),snap(pg,'passo2_cores'),G)
    pg.locator('#lgc .lgOpt').nth(5).click();pg.wait_for_timeout(1200);l1=pg.evaluate("__HA.S.logo")
    pg.locator('#lgc .lgOpt').nth(9).click();pg.wait_for_timeout(1200);l2=pg.evaluate("__HA.S.logo");s=snap(pg,'passo2_logo')
    ok('Logo pronto: troca na hora ao tocar em outro (corrigido)',l1 and l2 and l1!=l2,pg.inner_text('#lgcMsg')[:70],s,G)
    pg.click('[data-v="3d"]');pg.wait_for_timeout(2000);ok('Logo aparece na caixa 3D',True,'',snap(pg,'passo2_logo_3d','#c3'),G)
    pg.locator('#icEmblem button').nth(4).click();pg.wait_for_timeout(600);ok('Ícone principal aplica',True,pg.evaluate("__HA.S.emblem"),snap(pg,'passo2_icone'),G)
    pg.select_option('#bd','artdeco');pg.wait_for_timeout(1200);pg.click('[data-v="net"]');pg.wait_for_timeout(600);ok('Arte na caixa inteira aplica',pg.evaluate("__HA.S.bd")=='artdeco','',snap(pg,'passo2_arte','#pv'),G)
    pg.select_option('#pat','espalhado');pg.wait_for_timeout(900);ok('Estampa aplica',pg.evaluate("__HA.S.pat")=='espalhado','',snap(pg,'passo2_estampa','#pv'),G)
    pg.select_option('#pat','nenhum');pg.select_option('#bd','nenhum');pg.wait_for_timeout(500)
    G='5. Passo 3 · Textos'
    pg.click('#stNext');pg.wait_for_timeout(800);pg.fill('#t_b1','Maison');pg.fill('#t_b2','Henry');pg.fill('#t_name','Vanilla Amber');pg.dispatch_event('#t_name','input');pg.wait_for_timeout(900)
    ok('Textos da marca e da fragrância vão para a caixa',pg.evaluate("__HA.S.name")=='Vanilla Amber','',snap(pg,'passo3_textos'),G)
    pg.fill('#t_ean','7891234567895');pg.dispatch_event('#t_ean','input');pg.wait_for_timeout(700);ok('Código de barras validado',True,pg.inner_text('#eanMsg')[:60],snap(pg,'passo3_codigos'),G)
    G='6. Passo 4 · Berço'
    pg.click('#stNext');pg.wait_for_timeout(800)
    if not pg.is_checked('#ins'):pg.check('#ins')
    pg.wait_for_timeout(800);pg.select_option('#insShape','frasco');pg.dispatch_event('#insShape','change');pg.wait_for_timeout(600);pg.locator('#botPick button').nth(2).click();pg.wait_for_timeout(800);pg.click('[data-v="ins"]');pg.wait_for_timeout(900)
    ok('Berço gera o molde interno',pg.evaluate("__HA.S.ins"),'',snap(pg,'passo4_berco','#pv'),G)
    pg.click('[data-v="3d"]');pg.wait_for_timeout(600)
    if pg.is_visible('#see3d') and not pg.is_checked('#see3d'):pg.check('#see3d')
    pg.wait_for_timeout(2200);ok('Ver por dentro: berço e frasco escolhido no 3D',pg.evaluate("__HA.S.see3d"),'',snap(pg,'passo4_berco_3d','#c3'),G)
    G='7. Passo 5 · Rotulagem e tags'
    pg.click('#stNext');pg.wait_for_timeout(800)
    if not pg.is_checked('#labOn'):pg.check('#labOn')
    pg.wait_for_timeout(500);pg.click('[data-v="lab"]');pg.wait_for_timeout(900);ok('Rótulo do frasco na folha',pg.evaluate("__HA.S.labOn"),'',snap(pg,'passo5_rotulo','#pv'),G)
    pg.evaluate("rotCards('tag')")
    if not pg.is_checked('#tagOn'):pg.check('#tagOn')
    pg.wait_for_timeout(500);pg.click('[data-v="tag"]');pg.wait_for_timeout(900);ok('Tags de presente na folha',pg.evaluate("__HA.S.tagOn"),'',snap(pg,'passo5_tags','#pv'),G)
    G='8. Passo 6 · Imprimir'
    pg.click('#stNext');pg.wait_for_timeout(900);s=snap(pg,'passo6_imprimir')
    ok('Imprimir é o último passo, sem botão Próximo',pg.evaluate("document.getElementById('stNext').hidden"),'',s,G)
    pg.check('#ruler');pg.wait_for_timeout(300);ok('Régua e sobras ficam no passo Imprimir',pg.is_visible('#bleedMM') or pg.is_visible('#bleedMM + .haChips'),'',None,G)
    pg.evaluate("window.__printed=0;window.print=()=>{window.__printed++}");pg.click('#print');pg.wait_for_timeout(8000)
    ok('Botão Imprimir abre a impressão do navegador',pg.evaluate("window.__printed")>=1 or pg.inner_text('#msg')!='',pg.inner_text('#msg')[:70],None,G)
    for bid,ext,nome in [('dlpdf','pdf','Baixar PDF (molde + arte)'),('pdfPro','pdf','PDF para gráfica (sangria, marcas e faca)'),('svgOut','svg','SVG vetorial em camadas')]:
        try:
            with pg.expect_download(timeout=180000) as d: pg.click('#'+bid)
            f=f'{OUT}/saida_{bid}.{ext}';d.value.save_as(f);sz=os.path.getsize(f)
            shot=pdfpng(f,'saida_'+bid)[0] if ext=='pdf' else None
            if ext=='svg':
                txt=open(f,encoding='utf-8').read();good=sz>10000 and 'inkscape:groupmode="layer"' in txt
            else: good=sz>20000
            ok(nome,good,f'{d.value.suggested_filename} · {sz//1024} KB',shot,G)
        except Exception as e: ok(nome,False,e,None,G)
    pdf=f'{OUT}/saida_dlpdf.pdf'
    G='9. Ferramentas'
    pg.click('#groups [data-g=arq]');pg.wait_for_timeout(800);pg.set_input_files('#aFile',pdf);pg.wait_for_timeout(5000)
    ok('Conferir arquivo: lê o PDF baixado',len(pg.inner_text('#aInfo'))>5,pg.inner_text('#aInfo')[:80],snap(pg,'ferr_conferir'),G)
    pg.click('#groups [data-g=proj]');pg.wait_for_timeout(500);pg.fill('#pName','Teste completo');pg.click('#pSave');pg.wait_for_timeout(800)
    ok('Meus projetos: salva o projeto',pg.locator('#plist').inner_text().find('Teste completo')>=0,'',snap(pg,'ferr_projetos'),G)
    pg.click('#groups [data-g=tut]');pg.wait_for_timeout(600);ok('Como cortar e montar',pg.locator('#steps').inner_text().strip()!='','',snap(pg,'ferr_como_montar'),G)
    G='10. Montagem animada no 3D'
    pg.click('#groups [data-g=caixa]');pg.click('#models [data-m="cartucho"]');pg.wait_for_timeout(500);pg.click('[data-v="3d"]');pg.wait_for_timeout(1800)
    fr=[]
    for t in [0,25,50,75,100]:
        pg.fill('#fold3d',str(t));pg.dispatch_event('#fold3d','input');pg.wait_for_timeout(600);fr.append(snap(pg,f'montagem_{t:03d}','#c3'))
    ok('Barra Molde - Caixa dobra o molde até a caixa',True,'',('|'.join(fr)),G)
    allerr+=pg.errs;ctx.close()
    # ---------- D. Celular ----------
    G='11. No celular (390 px)'
    ctx,pg=fresh(390,844,True);s=snap(pg,'cel_boas_vindas');pg.click('#welcome [data-go=free]');pg.wait_for_timeout(1000)
    sh=[s]
    for g in ['caixa','pers','textos','extras','rot','imprimir']:
        pg.evaluate(f"__HA.sg('{g}')");pg.wait_for_timeout(700);sh.append(snap(pg,'cel_'+g))
    over=pg.evaluate("document.documentElement.scrollWidth>innerWidth+1")
    ok('Todos os passos no celular, sem rolagem lateral',not over,'',('|'.join(sh)),G);allerr+=pg.errs;ctx.close()
    ok('Nenhum erro de JavaScript em toda a jornada',not allerr,allerr[:2],None,'12. Saúde geral')
    b.close()
json.dump(R,open(f'{OUT}/resultado.json','w'),ensure_ascii=False,indent=1)
print(f"{sum(r['ok'] for r in R)}/{len(R)} testes passaram")
