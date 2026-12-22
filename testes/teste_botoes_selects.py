# Botões no lugar dos selects curtos (PR #44): os botões acompanham as opções quando o site troca a lista.
import os
from playwright.sync_api import sync_playwright
URL=os.environ.get('HA_URL','http://localhost:8765/atelie.html')+'?ha-test=1'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
JS="""()=>[...document.querySelectorAll('select[data-ha-chips]')].map(s=>{const bx=s.nextElementSibling,a=[...s.options].map(o=>o.value).join('|'),c=bx?[...bx.children].map(b=>b.dataset.v).join('|'):'';return a===c?null:s.id+': '+a+' x '+c}).filter(Boolean)"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(2500)
    ok('Selects curtos viraram botões',pg.evaluate("document.querySelectorAll('select[data-ha-chips]').length")>10)
    for m,cat in [('automatico','difusor'),('rigida','home_spray'),('cartucho','vela'),('cartucho','perfume')]:
        pg.evaluate(f"()=>{{__HA.set({{model:'{m}',cat:'{cat}'}});sync()}}");pg.wait_for_timeout(1800)
        bad=pg.evaluate(JS);ok(f'{cat}: botões iguais às opções de cada select',not bad,bad[:3])
    pg.evaluate("()=>{__HA.set({model:'automatico',cat:'difusor'});sync()}");pg.wait_for_timeout(1800)
    v=pg.evaluate("()=>{const s=document.getElementById('wzConc'),bx=s.nextElementSibling,b=[...bx.children].find(x=>x.dataset.v!==s.value);b.click();return [b.dataset.v,s.value,b.getAttribute('aria-pressed')]}")
    ok('Tocar num botão escolhe a mesma opção no select',v[0]==v[1] and v[2]=='true',v)
    ok('Nenhum erro de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c];print(f'{len(R)-len(fail)}/{len(R)} testes aprovados');raise SystemExit(1 if fail else 0)
