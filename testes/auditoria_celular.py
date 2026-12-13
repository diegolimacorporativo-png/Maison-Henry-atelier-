# Auditoria de usabilidade no celular (390 px): overflow, alvos de toque e zoom iOS.
# Relatório diagnóstico: não altera o produto nem reprova por heurísticas ainda não calibradas.
from playwright.sync_api import sync_playwright
import json, os

URL = 'http://localhost:8765/'
OUT = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'henry-atelier-tests', 'auditoria-mobile.json')
JS = r"""(g)=>{const vw=innerWidth,out=[],small=[],zoom=[];
 const vis=e=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'&&!e.closest('[hidden]')};
 for(const e of document.querySelectorAll('body *')){if(!vis(e)||e.closest('#stage canvas'))continue;const r=e.getBoundingClientRect();let sc=false;for(let a=e.parentElement;a;a=a.parentElement){const o=getComputedStyle(a).overflowX;if(o==='auto'||o==='scroll') {sc=true;break}}if((r.right>vw+1||r.left < -1)&&!sc&&getComputedStyle(e).position!=='fixed')out.push({el:e.id||e.tagName,text:(e.textContent||'').trim().slice(0,32),left:Math.round(r.left),right:Math.round(r.right),width:Math.round(r.width)})}
 for(const e of document.querySelectorAll('button,a.btn,label.btn,select,input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=range]):not([type=color])')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.height<40||r.width<40)small.push({el:e.id||e.textContent.trim().slice(0,32)||e.tagName,width:Math.round(r.width),height:Math.round(r.height)})}
 for(const e of document.querySelectorAll('input[type=text],input[type=number],input[type=email],input:not([type]),select,textarea')){if(!vis(e)&&!e.matches(':focus'))continue;const fs=parseFloat(getComputedStyle(e).fontSize);if(fs<16)zoom.push({el:e.id||e.name||e.type,fontSize:fs})}
 return{group:g,viewport:vw,documentWidth:document.documentElement.scrollWidth,bodyWidth:document.body.scrollWidth,overflow:out.slice(0,40),small:small.slice(0,80),zoom:zoom.slice(0,80)}}"""
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    page.goto(URL)
    page.wait_for_function('window.__HA')
    if page.is_visible('#welcome'):
        page.click('#welcome [data-go=free]')
    reports=[]
    for advanced in (False, True):
        page.evaluate(f"__HA.set({{adv:{str(advanced).lower()}}})")
        for group in ['monte','rot','imprimir','tut','caixa','pers','textos','extras','arq','proj']:
            page.evaluate(f"__HA.sg('{group}')")
            page.wait_for_timeout(300)
            item=page.evaluate(JS, ('avancado' if advanced else 'simples')+'/'+group)
            reports.append(item)
    browser.close()

summary={k:sum(len(r[k]) for r in reports) for k in ('overflow','small','zoom')}
payload={'viewport':'390x844','modes':['simples','avancado'],'groups':len(reports),'summary':summary,'reports':reports}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT,'w',encoding='utf-8') as fp:
    json.dump(payload,fp,ensure_ascii=False,indent=2)
print('AUDITORIA MOBILE 390x844')
print('Cenários:',len(reports),'(10 grupos × 2 modos)')
print('Ocorrências brutas:',json.dumps(summary,ensure_ascii=False))
for r in reports:
    if r['overflow'] or r['small'] or r['zoom'] or r['documentWidth']>390:
        print(json.dumps(r,ensure_ascii=False))
print('RELATORIO_JSON:',OUT)
