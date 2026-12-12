# Navegação em 6 passos (impressão por último) e 14 novas artes na caixa inteira
import io
from PIL import Image
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
NEW=['artdeco','chevron','losangos','xadrez','geometrico','terrazzo','aquarela','guilhoche','estrelas','coracoes','borboletas','botanico','conchas','arabesco']
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1200)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    steps=pg.evaluate("[...document.querySelectorAll('#groups .gsteps button')].map(b=>[b.dataset.g,b.textContent])")
    ok('Menu com 6 passos em ordem e Imprimir por último',[s[0] for s in steps]==['caixa','pers','textos','extras','rot','imprimir'] and steps[-1][1].endswith('Imprimir'),[s[1] for s in steps])
    ok('Ferramentas separadas dos passos (biblioteca, tampas, animais, editor 3D, molde, atalho, como montar, conferir, projetos)',pg.evaluate("[...document.querySelectorAll('#groups .gtools button:not([hidden])')].map(b=>b.dataset.g).join(',')")=='lib,cap,animal,ed3d,molde,monte,tut,arq,proj')
    ok('Todos os passos ficam visíveis, sem modo escondido',pg.evaluate("[...document.querySelectorAll('#groups .gsteps button')].every(b=>b.getBoundingClientRect().width>0)"))
    ok('Abre no passo 1 com "Passo 1 de 6"',pg.inner_text('#gHint').startswith('Passo 1 de 6'),pg.inner_text('#gHint')[:40])
    seen=[]
    for i in range(6):
        seen.append(pg.evaluate("document.querySelector('#groups .gsteps button[aria-pressed=true]').dataset.g"))
        if i<5: pg.click('#stNext');pg.wait_for_timeout(250)
    ok('Botão "Próximo" percorre os 6 passos até Imprimir',seen==['caixa','pers','textos','extras','rot','imprimir'],seen)
    ok('No último passo não há "Próximo" e há "Voltar"',pg.evaluate("document.getElementById('stNext').hidden && !document.getElementById('stPrev').hidden"))
    pg.click('#stPrev');pg.wait_for_timeout(250)
    ok('"Voltar" volta um passo',pg.evaluate("document.querySelector('#groups .gsteps button[aria-pressed=true]').dataset.g")=='rot')
    pg.evaluate("__HA.sg('imprimir')");pg.wait_for_timeout(200)
    vis=lambda i:pg.evaluate(f"(()=>{{const e=document.getElementById('{i}');return !!e&&!e.closest('[hidden]')&&e.closest('section').dataset.g}})()")
    ok('Régua e sobras ficam no passo Imprimir',vis('ruler')=='imprimir' and vis('bleedHome')=='imprimir' and vis('bleedMM')=='imprimir')
    pg.evaluate("__HA.sg('pers')");pg.wait_for_timeout(200)
    secs=pg.evaluate("[...document.querySelectorAll('section.card[data-g=pers]')].filter(s=>!s.hidden).map(s=>s.querySelector('h2').textContent)")
    ok('Personalizar reúne cores, logo, ícone, arte, estampa e moldura',secs[:2]==['Cores da caixa','Logo'] and 'Ícone principal' in secs and 'Arte na caixa inteira' in secs,secs)
    pg.evaluate("__HA.sg('extras')");pg.wait_for_timeout(200)
    ok('Passo Berço sem a régua',pg.evaluate("[...document.querySelectorAll('section.card[data-g=extras]')].map(s=>s.querySelector('h2').textContent)")==['Berço interno'])
    # artes novas
    opts=pg.evaluate("[...document.querySelectorAll('#bd option')].map(o=>o.value)")
    ok('14 artes novas no seletor (37 no total, com Arabian Luxury, renda e Natal)',all(k in opts for k in NEW) and len(opts)==37,len(opts))
    chips=pg.evaluate("[...document.querySelectorAll('#wzBd button')].map(b=>b.dataset.v)")
    ok('Artes novas também no atalho de 6 perguntas',all(k in chips for k in NEW),len(chips))
    pg.evaluate("__HA.set({model:'cartucho',dh:11.5,dw:5.8,dd:3.6,bdOp:40,bdN:24,bdScale:100,bd:'nenhum'});__HA.sg('caixa')");pg.wait_for_timeout(400)
    snap=lambda:Image.open(io.BytesIO(pg.locator('#pv').screenshot())).convert('L')
    base=snap()
    for k in NEW:
        pg.evaluate(f"__HA.set({{bd:'{k}'}})");pg.wait_for_timeout(250);im=snap()
        diff=sum(1 for a,c in zip(base.getdata(),im.getdata()) if abs(a-c)>12)/(base.size[0]*base.size[1])
        ok(f'Arte "{k}" aparece na caixa',diff>0.01,f'{diff*100:.1f}% da prévia mudou')
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
