import base64,trimesh,numpy as np
from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();err=[];pg.on('pageerror',lambda x:err.append(str(x)))
    pg.goto('http://127.0.0.1:8765/atelie.html?ha-test');pg.wait_for_function('window.__HA',timeout=30000)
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
    def bore(fn,z=3):
        m=trimesh.load(fn,force='mesh');sec=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]).to_2D()[0]
        import shapely.geometry as sg
        best=0
        for poly in sec.polygons_full:
            for h in poly.interiors:
                P=sg.Polygon(h)
                if P.distance(sg.Point(0,0))<1 or P.contains(sg.Point(0,0)): best=2*np.sqrt(P.area/np.pi)
        hit=m.ray.intersects_location([[0,0,-1]],[[0,0,1]])[0];top=min(hit[:,2]) if len(hit) else None
        return m,best,top
    fn=grab('leao0',{'on':True,'forma':'animal','an':'leao','est':'realista','fur':False,'gro':False})
    ok('Leão sem furo sai igual a antes',open(fn,'rb').read()==open('/tmp/caps/animal_leao.stl','rb').read())
    fn=grab('leao_furo',{'on':True,'forma':'animal','an':'leao','est':'realista','fur':True,'fg':15,'fol':.2,'fpf':8})
    m,d,top=bore(fn);mb=max(m.split(only_watertight=False),key=lambda q:abs(q.volume));ok('Leão com furo: corpo fechado, diâmetro e fundo certos',mb.is_watertight and abs(d-15.4)<.25 and top and abs(top-8)<.3,f'corpo fechado={mb.is_watertight} (sobras de volume zero: {len(m.split(only_watertight=False))-1}), diâm {d:.2f} mm, teto do furo a {top:.2f} mm, medidas {np.round(m.extents,1)}')
    fn=grab('urso_furo',{'on':True,'forma':'animal','an':'urso','est':'realista','fur':True,'fg':15,'fol':.2,'fpf':8})
    m,d,top=bore(fn);ok('Urso (base separada) com furo',abs(d-15.4)<.1 and top and abs(top-8)<.05,f'diâm {d:.2f}, teto {top:.2f}')
    r=grab('urso_fundo',{'on':True,'forma':'animal','an':'urso','est':'realista','fur':True,'fg':15,'fol':.2,'fpf':12})
    ok('Furo mais fundo que a base: recusa com aviso',isinstance(r,str) and 'não cabe' in r,str(r)[:120])
    pg.evaluate("window.__HA.capSet({fur:false,forma:'cilindro'})")
    ok('Sem erro de JavaScript',not err,err[:2])
    b.close()
print(f'{sum(R)}/{len(R)}')
