import base64,trimesh,numpy as np,time
from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(**p.devices['iPhone 13']);pg=ctx.new_page();err=[];pg.on('pageerror',lambda x:err.append(str(x)))
    pg.goto('http://127.0.0.1:8765/criar?ha-test');pg.wait_for_function('window.__HA',timeout=30000);pg.wait_for_timeout(2500)
    pg.click('#groups .gsteps [data-g=pers]');pg.wait_for_timeout(600)
    ok('Card "Tampa 3D do frasco" aparece em Criar embalagem',pg.is_visible('#goCap'))
    pg.click('#goCap');pg.wait_for_timeout(1500)
    ok('Botão abre as tampas',pg.is_visible('#capCard') and '/tampas' in pg.url,pg.url)
    pg.click('#capBack');pg.wait_for_timeout(1500)
    ok('Voltar leva de novo à embalagem',pg.is_visible('#goCap') and '/criar' in pg.url,pg.url)
    pg.evaluate("()=>{const P=window.__HA.P3(),f=P.file.bind(P);P.file=async(...a)=>{const bl=await f(...a);window.__last=bl;return bl}}")
    def grab(name,cfg):
        pg.evaluate("c=>window.__HA.capSet(c)",cfg)
        for k in range(40):
            try:
                r=pg.evaluate("async()=>{const x=await window.__HA.capFile('stl',true);const u=new Uint8Array(await window.__last.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}");break
            except Exception as e:
                if 'carregando' in str(e): pg.wait_for_timeout(1500);continue
                return str(e)
        fn=f'/tmp/caps2/{name}.stl';open(fn,'wb').write(base64.b64decode(r));return fn
    def bore(fn):
        m=trimesh.load(fn,force='mesh');hit=m.ray.intersects_location([[0,0,-1]],[[0,0,1]])[0];top=min(hit[:,2]) if len(hit) else None
        import shapely.geometry as sg
        p=m.section(plane_origin=[0,0,3],plane_normal=[0,0,1]).to_2D()[0];d=[2*np.sqrt(sg.Polygon(h).area/np.pi) for P in p.polygons_full for h in P.interiors]
        return top,(d[0]/2 if d else None)
    for an,est in [('pantera','minimalista'),('lobo','geometrico'),('leao','ornamental')]:
        fn=grab(f'{an}_{est}',{'on':True,'forma':'animal','an':an,'est':est,'fur':True,'fg':15,'fol':.2,'fpf':8})
        top,rad=bore(fn);ok(f'{an} {est}: furo com as medidas digitadas',top and abs(top-8)<.05 and abs(2*rad-15.4)<.1,f'fundo {top}, diâm {2*rad if rad else None}')
    # prévia do leão realista com furo
    pg.evaluate("window.__HA.capSet({on:true,forma:'animal',an:'leao',est:'realista',fur:true,fg:15,fol:.2,fpf:8})")
    pg.wait_for_timeout(500);t=time.time()
    pg.evaluate("document.querySelector('#tabs [data-v=\"cap3\"]')&&document.querySelector('#tabs [data-v=\"cap3\"]').click()")
    pg.wait_for_timeout(9000)
    msg=pg.text_content('#capPrintMsg');ok('Leão realista: prévia com furo e aviso certo',('Furo de 15,4' in msg),msg)
    pg.screenshot(path='/tmp/leao_previa.png')
    ok('Sem erro de JavaScript',not err,err[:2])
    b.close()
print(f'{sum(R)}/{len(R)}')
