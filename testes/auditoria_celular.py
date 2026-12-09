# Auditoria de usabilidade no celular (390 px): estouro lateral, botões pequenos, campos que dão zoom no iPhone
from playwright.sync_api import sync_playwright
import json,sys
URL='http://localhost:8765/'
JS=r"""(g)=>{const vw=innerWidth,out=[],small=[],zoom=[],seen=new Set();
 const vis=e=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'&&!e.closest('[hidden]')};
 for(const e of document.querySelectorAll('body *')){if(!vis(e)||e.closest('#stage canvas'))continue;const r=e.getBoundingClientRect();let sc=false;for(let a=e.parentElement;a;a=a.parentElement){const o=getComputedStyle(a).overflowX;if(o==='auto'||o==='scroll'){sc=true;break}}if(r.right>vw+1&&!sc&&getComputedStyle(e).position!=='fixed')out.push((e.id||e.tagName)+' '+Math.round(r.right))}
 for(const e of document.querySelectorAll('button,a.btn,label.btn,select,input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=range]):not([type=color])')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.height<40||r.width<40)small.push((e.id||e.textContent.trim().slice(0,22)||e.tagName)+` ${Math.round(r.width)}×${Math.round(r.height)}`)}
 for(const e of document.querySelectorAll('input[type=text],input[type=number],input[type=email],input:not([type]),select,textarea')){if(!vis(e))continue;if(parseFloat(getComputedStyle(e).fontSize)<16)zoom.push(e.id||e.name||e.type)}
 return{g,overflow:[...new Set(out)].slice(0,8),small:[...new Set(small)],zoom:[...new Set(zoom)],docW:document.documentElement.scrollWidth}}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);pg.goto(URL);pg.wait_for_function('window.__HA')
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    tot={'overflow':0,'small':0,'zoom':0}
    for adv in [False,True]:
        pg.evaluate(f"__HA.set({{adv:{str(adv).lower()}}})")
        for g in ['monte','rot','imprimir','tut','caixa','pers','textos','extras','arq','proj']:
            pg.evaluate(f"__HA.sg('{g}')");pg.wait_for_timeout(250)
            r=pg.evaluate(JS,g)
            for k in tot: tot[k]+=len(r[k])
            if r['overflow'] or r['small'] or r['zoom']: print(('AVANÇADO ' if adv else 'SIMPLES  ')+json.dumps(r,ensure_ascii=False)[:600])
    print('TOTAL',tot)
    b.close()
