# Mede o carregamento: versão antiga x nova, com internet de celular simulada (4G lento: 1,6 Mbps, 150 ms)
import time
from playwright.sync_api import sync_playwright
def run(url,label):
    with sync_playwright() as p:
        b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page()
        cdp=ctx.new_cdp_session(pg);cdp.send('Network.enable');cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
        cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':1.6e6/8,'uploadThroughput':750e3/8,'connectionType':'cellular4g'})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        t0=time.time();pg.goto(url,wait_until='commit')
        pg.wait_for_function("window.__HA || (document.getElementById('info')&&document.getElementById('info').textContent.length>5)",timeout=300000,polling=50);t1=time.time()-t0
        pg.wait_for_function("document.readyState==='complete'",timeout=300000,polling=50);t2=time.time()-t0
        res=pg.evaluate("performance.getEntriesByType('resource').map(r=>[r.name.split('/').pop(),Math.round(r.transferSize||r.encodedBodySize)]).concat([['(página)',performance.getEntriesByType('navigation')[0].transferSize]])")
        blocking=pg.evaluate("[...document.querySelectorAll('script[src]')].length")
        print(f"{label}: editor pronto para usar {t1:.1f} s · página carregada {t2:.1f} s · scripts no fim: {blocking} · HTML {res[-1][1]/1e6:.2f} MB · erros {len(errs)}")
        b.close()
run('http://localhost:8766/','ANTES ')
run('http://localhost:8765/','DEPOIS')
