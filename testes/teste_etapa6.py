# Testes automáticos da Etapa 6: interface no celular, tablet e computador
import json,subprocess,re
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
UX_SOURCE=open(__file__.replace('teste_etapa6.py','auditoria_celular.py'),encoding='utf-8').read()
m=re.search(r'\bJS\s*=\s*r?"""(.*?)"""',UX_SOURCE,re.S)
if not m:
    raise RuntimeError('Não foi possível localizar o JavaScript da auditoria mobile (JS = r"""...""").')
UXJS=m.group(1)
with sync_playwright() as p:
    for w,h,nome in [(390,844,'celular'),(768,1024,'tablet'),(1300,900,'computador')]:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':w,'height':h},is_mobile=w<800,has_touch=w<800);pg.goto(URL);pg.wait_for_function('window.__HA')
        if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
        tot={'overflow':[],'small':[],'zoom':[]}
        for adv in ['false','true']:
            pg.evaluate("document.getElementById('advTg').click()") if adv=='true' else None
            for g in ['monte','rot','imprimir','tut','caixa','pers','textos','extras','arq','proj']:
                pg.evaluate(f"__HA.sg('{g}')");pg.wait_for_timeout(150);r=pg.evaluate(UXJS,g)
                for k in tot: tot[k]+=[g+': '+x for x in r[k]]
        ok(f'{nome} ({w}px): nada passa da largura da tela',not tot['overflow'],tot['overflow'][:3])
        if w<800:
            ok(f'{nome}: botões e campos com pelo menos 40 px para o dedo',not tot['small'],tot['small'][:3])
            ok(f'{nome}: campos com letra de 16 px (o iPhone não dá zoom ao tocar)',not tot['zoom'],tot['zoom'][:3])
        b.close()
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_function('window.__HA')
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("__HA.sg('imprimir')");pg.wait_for_timeout(300)
    vis=pg.evaluate("['print','dlpdf','pdfPro','svgOut'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.width>0&&r.height>=40})")
    ok('Modo simples: os três destinos (casa, gráfica, editar) aparecem com botões',vis)
    t=pg.inner_text('#advTg');pg.evaluate("document.getElementById('advTg').click()");t2=pg.inner_text('#advTg')
    ok('Botão de modo com nome claro (simples ↔ avançado)','avançado' in t.lower() and 'simples' in t2.lower(),(t,t2))
    pg.evaluate("__HA.set({b1:'Teste Reset'})")
    pg.once('dialog',lambda d:d.dismiss());pg.evaluate("document.getElementById('reset').click()");pg.wait_for_timeout(300)
    ok('Recomeçar: se cancelar, nada é apagado',pg.evaluate("__HA.S.b1")=='Teste Reset')
    pg.once('dialog',lambda d:d.accept());pg.evaluate("document.getElementById('reset').click()");pg.wait_for_timeout(600)
    H=pg.evaluate("JSON.parse(localStorage.getItem('atelie_hist_v1')||'[]')")
    ok('Recomeçar: confirma e guarda a caixa anterior em Versões recentes',pg.evaluate("__HA.S.b1")!='Teste Reset' and any(h['state'].get('b1')=='Teste Reset' for h in H))
    pg.evaluate("__HA.sg('rot')");pg.wait_for_timeout(200);pg.evaluate("document.getElementById('msg').textContent='Teste de aviso'");pg.wait_for_timeout(400)
    ok('Aviso flutuante aparece quando a mensagem está fora da tela',pg.evaluate("document.getElementById('toast').classList.contains('on')&&document.getElementById('toast').textContent==='Teste de aviso'"))
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
