# Caixas novas (cubo com frente, portão, pedestal, pétala) e berço de kit com vários produtos
import os,json
from playwright.sync_api import sync_playwright
from shapely.geometry import Polygon
URL=os.environ.get('HA_URL','http://localhost:8765/');R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
MS={'cubo_frente':1,'portao':2,'pedestal':2,'petala':1}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1200,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(900)
    pg.evaluate("document.querySelector('#welcome [data-go=free]')&&document.querySelector('#welcome [data-go=free]').click()");pg.evaluate("document.querySelector('#groups [data-g=caixa]').click()");pg.wait_for_timeout(300)
    for m,ni in MS.items():
        pg.evaluate(f"document.querySelector('#models [data-m={m}]').click()");pg.wait_for_timeout(700)
        for sides in ([4,5,6,8] if m=='petala' else [0]):
            if sides:pg.evaluate(f"__HA.set({{sides:{sides}}})");pg.wait_for_timeout(200)
            X=json.loads(pg.evaluate("JSON.stringify(__HA.XM()[__HA.S.model].g().items.map(i=>({n:i.name,w:i.w,h:i.h,cut:i.cut.length,fold:i.fold.length,polys:i.polys})))"))
            tag=m+(f' {sides} lados' if sides else '')
            ok(f'{tag}: {ni} peça(s) com corte e vinco',len(X)==ni and all(i['cut']>0 and i['fold']>0 for i in X),[(i['n'],i['cut'],i['fold']) for i in X])
            bad=[]
            for it in X:
                P=[Polygon(q) for q in it['polys']]
                if not all(q.is_valid and q.area>1 for q in P):bad.append((it['n'],'polígono inválido'))
                for i in range(len(P)):
                    for j in range(i+1,len(P)):
                        a=P[i].intersection(P[j]).area
                        if a>0.05:bad.append((it['n'],i,j,round(a,2)))
                xs=[v[0] for q in it['polys'] for v in q];ys=[v[1] for q in it['polys'] for v in q]
                if min(xs)<0 or min(ys)<0 or max(xs)>it['w'] or max(ys)>it['h']:bad.append((it['n'],'fora da folha'))
            ok(f'{tag}: peças sem sobreposição e dentro da folha',not bad,bad[:4])
        pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(2500)
        n=pg.evaluate("(()=>{let n=0;__HA.r3().mesh.traverse(o=>{if(o.isMesh)n++});return n})()");ok(f'{m}: 3D montado',n>=8,n)
        st=pg.evaluate("(()=>{const r=[];__HA.r3().mesh.traverse(o=>{if(o.isMesh){o.updateMatrixWorld();r.push(o.matrixWorld.elements.join(','))}});return r.join('|')})()")
        pg.evaluate("__HA.set({kOpen:0})");pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(1800)
        st2=pg.evaluate("(()=>{const r=[];__HA.r3().mesh.traverse(o=>{if(o.isMesh){o.updateMatrixWorld();r.push(o.matrixWorld.elements.join(','))}});return r.join('|')})()")
        pg.evaluate("__HA.set({kOpen:65})")
        ok(f'{m}: abertura no 3D muda a caixa',st!=st2)
        r=pg.evaluate("__HA.fold(.5)");ok(f'{m}: animação Montar funciona',bool(r) and r.get('on') and all(it['n']>=8 for it in r['items']),r and [it['n'] for it in r['items']])
        r=pg.evaluate("__HA.fold(.995)");bx=pg.evaluate("(()=>{const b=new THREE.Box3().setFromObject(__HA.r3().rig),z=b.getSize(new THREE.Vector3());return[z.x,z.y,z.z].map(v=>+v.toFixed(3))})()");ok(f'{m}: no fim da animação a caixa está de pé (tem altura)',min(bx)>0.2,bx);pg.evaluate("__HA.fold(1)")
        pv=pg.evaluate("(async()=>{const b=await __HA.makeProva();return b.size})()");ok(f'{m}: folha de prova em PDF',pv>3000,pv)
        txt=pg.inner_text('#steps');ok(f'{m}: tutorial de montagem',len(txt)>120,len(txt))
        dx=pg.evaluate("(async()=>{try{const d=await __HA.makeDxf();const t=d&&d.t||'';return [t.length, (t.match(/CORTE/g)||[]).length, (t.match(/VINCO/g)||[]).length]}catch(e){return String(e)}})()")
        ok(f'{m}: DXF com corte e vinco',isinstance(dx,list) and dx[1]>0 and dx[2]>0,dx)
    # pétala: lados 3 escondido; portão bandeja colorida
    pg.evaluate("document.querySelector('#models [data-m=petala]').click()");pg.wait_for_timeout(500)
    ok('Pétala: escolha de 4 a 8 lados (triangular escondida)',pg.is_visible('#sidesBox') and not pg.is_visible('#sidesPick [data-n="3"]'))
    # berço de kit
    KITS=[('livro','frasco_cartao',22,16,7,2),('rigida','difusor',26,18,9,3),('livro','spa',30,22,9,5),('livro','vela_fosforo',17,11,9,2),('portao','trio',24,12,9,3),('cubo_frente','vela_fosforo',14,10,12,2)]
    for m,k,l,w,h,nc in KITS:
        pg.evaluate(f"document.querySelector('#models [data-m={m}]').click()");pg.wait_for_timeout(500)
        pg.evaluate(f"__HA.set({{rl:{l},rw:{w},rh:{h},ins:true,see3d:true,insShape:'kit',insKit:'{k}',insH:3,botK:'retangular',bW:5,bD:3,bH:9}})");pg.wait_for_timeout(300)
        I=json.loads(pg.evaluate("JSON.stringify(__HA.insGeom())"))
        cav=I.get('cav') or [];prob=[]
        for i,v in enumerate(cav):
            if abs(v['x'])+v['w']/2>I['iw']/2-2 or abs(v['y'])+v['h']/2>I['id']/2-2:prob.append((v['k'],'encosta na borda'))
            for u in cav[i+1:]:
                if abs(v['x']-u['x'])<(v['w']+u['w'])/2+2 and abs(v['y']-u['y'])<(v['h']+u['h'])/2+2:prob.append((v['k'],u['k'],'sem ponte de 2 mm'))
        fr=[v for v in cav if v['k']=='frasco']
        if fr and not (sorted([fr[0]['w'],fr[0]['h']])>=sorted([51,31]) or not I.get('fitAll')):prob.append('furo do frasco menor que o frasco')
        ok(f'Berço kit {k} em {m}: {nc} furos, com pontes de cartão entre eles',len(cav)==nc and I['ok'] and not prob,prob or [(v['k'],round(v['w']),round(v['h'])) for v in cav])
        msg=pg.inner_text('#insMsg');ok(f'Berço kit {k}: mensagem lista os itens e a folha certa',('furos' in msg) and ('A4' in msg or 'A3' in msg),msg[:110])
        pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(2200)
        n=pg.evaluate("(()=>{let n=0;__HA.r3().mesh.traverse(o=>{if(o.isMesh&&o.userData.inside)n++});return n})()");ok(f'Berço kit {k}: produtos no 3D',n>=nc+2,n)
    pg.evaluate("document.querySelector('#models [data-m=livro]').click()");pg.wait_for_timeout(300);pg.evaluate("__HA.set({rl:12,rw:8,rh:7,insKit:'spa',insShape:'kit',ins:true})");pg.wait_for_timeout(300)
    ok('Berço kit avisa quando a caixa é pequena demais',('pequena' in pg.inner_text('#insMsg') or 'Atenção' in pg.inner_text('#insMsg')),pg.inner_text('#insMsg')[:100])
    pg.evaluate("document.querySelector('#models [data-m=rigida]').click()");pg.wait_for_timeout(300);ok('Trocar de modelo mantém o berço de kit',pg.evaluate('__HA.S.insShape')=='kit')
    # biblioteca
    NEW=['kit_salvia','kit_difusor','kit_spa','kit_legado','kit_trio','cubo_seda','pedestal_luxe','pedestal_oceano','portao_musgo','portao_oliva','petala_velvet']
    have=pg.evaluate(f"{json.dumps(NEW)}.filter(k=>__HA.LIB().some(p=>p.id===k)).length");ok('Biblioteca: 11 modelos novos (Kit de luxo)',have==11,have)
    im=pg.evaluate(f"Promise.all({json.dumps(NEW)}.map(k=>fetch('assets/biblioteca/'+k+'.jpg').then(r=>r.ok)))");ok('Biblioteca: miniaturas dos 11 modelos',all(im),im)
    pg.evaluate("__HA.libApply('cubo_seda')");ok('Modelo sem berço não herda o berço do anterior',pg.evaluate("__HA.S.ins")==False)
    ok('Sem erros de JavaScript',not errs,errs[:3]);b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
