# Refinamento 5: primeiros módulos separados (carregador, geometria e vetor)
import re, urllib.request, math
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765/'\nURL=BASE+'atelie.html'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
html=urllib.request.urlopen(URL).read().decode()
mods=re.findall(r'<script src="(js/[^"]+)"></script>',html)
ok('atelie.html carrega os 3 módulos locais antes do código principal',mods==['js/carregador.js','js/geometria-util.js','js/vetor-util.js'] and html.index(mods[-1])<html.index('VMODE=0'),mods)
for m in mods:
    src=urllib.request.urlopen(BASE+m).read().decode()
    ok(f'{m}: arquivo publicado e sem dependência do estado da aplicação',len(src)>100 and not re.search(r'\bS\.[a-zA-Z]',src) and 'document.getElementById' not in src)
for name in ['offsetConvex','ar','segs','circPoly','isConvexP','vcol','vecBounds','loadLib','loadJS']:
    ok(f'Função {name} saiu do atelie.html',not re.search(r'(function '+name+r'\(|const '+name+r'=)',html))
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA')
    r=pg.evaluate("""(()=>{const sq=[[0,0],[10,0],[10,10],[0,10]],o=offsetConvex(sq,2),xs=o.map(p=>p[0]),ys=o.map(p=>p[1]);
      return{o:[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)],a:Math.abs(ar(sq)),cv:[isConvexP(sq),isConvexP([[0,0],[10,0],[5,2],[10,10],[0,10]])],
      s:segs([[0,0],[1,0],[1,1]]).length,c:circPoly(0,0,5,8).length,col:[vcol('#d8b262').rgb,vcol('rgba(10, 20, 30, 0.5)').a],b:vecBounds({cut:[[[1,2],[5,9]]]})}})()""")
    big=abs(r['o'][2]-r['o'][0]-14)<1e-9 or abs(r['o'][2]-r['o'][0]-6)<1e-9
    ok('geometria-util: deslocamento de contorno, área, convexidade, segmentos e círculo corretos',big and r['a']==200 and r['cv']==[True,False] and r['s']==2 and r['c']==8,r)
    ok('vetor-util: cores e limites corretos',r['col']==[[216,178,98],0.5] and r['b']==[1,2,5,9],r['col'])
    pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_function("window.THREE",timeout=60000)
    ok('carregador: o 3D carrega pelo módulo separado',True)
    ok('Nenhum erro de JavaScript',not errs,errs[:2]);b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
