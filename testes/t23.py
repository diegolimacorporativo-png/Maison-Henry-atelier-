# Biblioteca: navegação (quadros paginados, carrossel, tela cheia, filtros em chips) e tamanhos da categoria certa
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/';R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
with sync_playwright() as p:
    b=p.chromium.launch()
    for vw,vh,per in [(1300,900,12),(390,844,6)]:
        pg=b.new_page(viewport={'width':vw,'height':vh});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(900);pg.evaluate("localStorage.removeItem('henry_lib_mode')")
        pg.evaluate("document.querySelector('#welcome [data-go=free]')&&document.querySelector('#welcome [data-go=free]').click()");pg.wait_for_timeout(300)
        pg.evaluate("document.querySelector('#groups [data-g=lib]').click()");pg.wait_for_timeout(1200)
        n=pg.locator('#libGrid .libCard').count();ok(f'[{vw}px] Quadros: {per} modelos por página, sem rolagem infinita',n==per and 'página 1 de' in pg.inner_text('#libCount'),pg.inner_text('#libCount'))
        pg.click('#libPager [data-pg="1"]');pg.wait_for_timeout(400);ok(f'[{vw}px] Troca de página',pg.locator('#libPager [aria-current=true]').inner_text()=='2')
        pg.click('#libProdC [data-v="Body splash"]');pg.wait_for_timeout(400);ok(f'[{vw}px] Filtro em chips (Body splash)',pg.locator('#libGrid .libCard').count()==5 and pg.inner_text('#libCount').startswith('5 de'))
        pg.click('#libProdC [data-v=""]');pg.click('#libEstC [data-v="Árabe"]');pg.wait_for_timeout(300);ok(f'[{vw}px] Filtro de estilo em chips',pg.locator('#libGrid .libCard').count()>=6);pg.click('#libEstC [data-v=""]')
        pg.click('#libVis [data-v=natal]');pg.wait_for_timeout(300);ok(f'[{vw}px] Especial de Natal: 12 embalagens natalinas',pg.inner_text('#libCount').startswith('12 de'));pg.click('#libVis [data-v=todos]');pg.wait_for_timeout(200)
        pg.click('#libMode [data-m=car]');pg.wait_for_timeout(400);ok(f'[{vw}px] Carrossel desliza para o lado',pg.evaluate("(()=>{const g=document.getElementById('libGrid');return g.scrollWidth>g.clientWidth*2&&g.clientHeight<700})()") and pg.is_visible('#libNext'))
        pg.click('#libNext');pg.wait_for_function("document.getElementById('libGrid').scrollLeft>50",timeout=5000);ok(f'[{vw}px] Setas do carrossel',pg.evaluate("document.getElementById('libGrid').scrollLeft>50"))
        pg.click('#libMode [data-m=full]');pg.wait_for_timeout(500);ok(f'[{vw}px] Tela cheia abre por cima',pg.evaluate("getComputedStyle(document.getElementById('libCard')).position")=='fixed' and pg.is_visible('#libClose'))
        pg.keyboard.press('Escape');pg.wait_for_timeout(300);ok(f'[{vw}px] Fechar a tela cheia',pg.evaluate("getComputedStyle(document.getElementById('libCard')).position")!='fixed')
        pg.click('#libProdC [data-v="Body splash"]');pg.wait_for_timeout(300);pg.click('.libCard[data-id=tropical] [data-act=usar]');pg.wait_for_timeout(1200)
        pg.evaluate("document.querySelector('#groups [data-g=caixa]').click()");pg.wait_for_timeout(500)
        t=pg.evaluate("[...document.querySelectorAll('button[data-i]')].filter(b=>b.offsetParent).map(b=>b.textContent.trim()).join('|')")
        ok(f'[{vw}px] Modelo de body splash mostra os tamanhos de body splash',('120 ml' in t) and ('30 ml' not in t),t[:80])
        pg.click('button[data-i="0"]:visible');pg.wait_for_timeout(400);ok(f'[{vw}px] Escolher tamanho mantém body splash',pg.evaluate("[__HA.S.cat,__HA.S.rl]")==['splash',13],pg.evaluate("[__HA.S.cat,__HA.S.rl]"))
        if vw==1300:
            import os
            pg.evaluate("__HA.libApply('maleta_trio')");pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(2500)
            n=pg.evaluate("(()=>{let n=0,j=0;__HA.r3().mesh.traverse(o=>{if(o.isMesh){n++;if(o.geometry.type==='CylinderGeometry')j++}});return[n,j]})()")
            ok('Caixa de envio (maleta) montada em 3D com tampa aberta e 3 velas no berço de estrela',n[0]>=15 and n[1]>=6,n)
            pg.evaluate("document.querySelector('[data-v=net]').click()");pg.wait_for_timeout(800)
            with pg.expect_download(timeout=180000) as d: pg.evaluate("document.getElementById('dlpdf').click()")
            f='/tmp/'+d.value.suggested_filename;d.value.save_as(f);ok('Caixa de envio: PDF do molde',os.path.getsize(f)>20000)
            with pg.expect_download(timeout=120000) as d: pg.evaluate("document.getElementById('dxfOut').click()")
            f='/tmp/'+d.value.suggested_filename;d.value.save_as(f);t=open(f,encoding='utf-8',newline='').read();ok('Caixa de envio: DXF da faca',t.count('\nLINE\r')>40)
        if vw==1300:
            pg.evaluate("__HA.set({model:'cilindrica',cd:6,ch:10.5,clh:3})");pg.evaluate("document.querySelector('#groups [data-g=caixa]').click()");pg.wait_for_timeout(400)
            for t,nm in [('pescoco','Pescoço interno'),('pescoco_vis','Pescoço aparente')]:
                pg.evaluate(f"document.querySelector('#cyTipo [data-t={t}]').click()");pg.wait_for_timeout(500)
                C=pg.evaluate("(()=>{const C=__HA.cyl();return{n:C.items.length,Dn:C.Dn,D:C.D,Dl:C.Dl,H:C.H,Hl:C.Hl,Hn:C.Hn,out:C.out,inB:C.inB,gv:C.gv,tk:C.tk}})()")
                okg=C['n']==4 and C['Dl']==C['D'] and C['Dn']<C['D']-2*C['tk'] and abs(C['H']+C['Hl']+C['gv']-105)<1 and abs(C['out']-(C['Hl']-C['tk']-.5+C['gv']))<.01
                ok(f'Tubo {nm}: 3 peças, base e tampa com o mesmo Ø, pescoço menor e na medida',okg,C)
            pg.evaluate("document.querySelector('[data-v=\"3d\"]').click()");pg.wait_for_timeout(2000)
            ok('Tubo com pescoço montado em 3D',pg.evaluate("(()=>{let n=0;__HA.r3().mesh.traverse(o=>{if(o.isMesh&&o.geometry.type==='CylinderGeometry')n++});return n})()")>=4)
            pg.evaluate("document.querySelector('#cyTipo [data-t=telescopio]').click()");pg.wait_for_timeout(300)
        ok(f'[{vw}px] Sem erros e sem sair da largura',not errs and pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),errs[:1]);pg.close()
    b.close()
print(f"{sum(c for _,c in R)}/{len(R)} testes passaram")
