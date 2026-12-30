"""Coroa, ilhas soltas e engrossar (manual; precisa de trimesh, shapely e manifold3d)."""
import base64,trimesh,numpy as np
from trimesh.proximity import closest_point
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
                raise
        fn=f'/tmp/caps2/{name}.stl';open(fn,'wb').write(base64.b64decode(r));return trimesh.load(fn,force='mesh')
    m=grab('faixa_furo',{'on':True,'forma':'cilindro','faixa':'duas','fmat':'ouro','fur':True,'fg':15,'fpf':8,'fol':.2})
    hit=m.ray.intersects_location([[0,0,-1]],[[0,0,1]])[0]
    ok('Faixas não tampam o furo',len(hit) and min(hit[:,2])>8-0.01,f'primeira parede no eixo a {min(hit[:,2]):.2f} mm de altura')
    m=grab('coroa_n',{'on':True,'forma':'coroa','faixa':'nenhuma','fur':False});P=m.split(only_watertight=False)
    import trimesh.boolean as tb
    U=tb.union(P,engine='manifold');loose=len(U.split(only_watertight=False))-1
    ok('Coroa: pontas e pérolas cravadas (vira uma peça só na união)',loose==0,f'{len(P)} cascas → {loose+1} peça(s) depois de unir')
    pg.evaluate("window.__HA.capSet({fur:false,faixa:'nenhuma'})")
    for an in ('tigre','gorila'):
        m=grab('an_'+an,{'on':True,'forma':'animal','an':an,'est':'realista','gro':False})
        P=m.split(only_watertight=False);tiny=[abs(q.volume) for q in P if 1e-3<abs(q.volume)<1]
        ok(f'{an}: sem pedacinhos soltos',not tiny,f'{len(P)} cascas, ilhas de 0,001 a 1 mm³: {len(tiny)} (folhas de área zero não contam)')
    m0=grab('an_urso0',{'on':True,'forma':'animal','an':'urso','est':'realista','gro':False})
    m1=grab('an_urso1',{'on':True,'forma':'animal','an':'urso','est':'realista','gro':True})
    def thin(m):
        Q=[q for q in m.split(only_watertight=False) if abs(q.volume)>50];m=max(Q,key=lambda q:q.bounds[1][2])
        pts,fi=trimesh.sample.sample_surface(m,800,seed=3);n=m.face_normals[fi];loc,ri,_=m.ray.intersects_location(pts-n*1e-3,-n,multiple_hits=False);th=np.linalg.norm(loc-pts[ri],axis=1);return (th<0.8).mean()*100,np.round(m.extents,1)
    t0,e0=thin(m0);t1,e1=thin(m1)
    ok('Urso engrossado (só o corpo): menos área fina e mesmo tamanho ±1 mm',m1.is_watertight and t1<t0 and np.all(np.abs(e1-e0)<1.0),f'fino {t0:.1f}% → {t1:.1f}%, medidas {e0} → {e1}, fechada {m1.is_watertight}')
    pg.evaluate("window.__HA.capSet({gro:false,forma:'cilindro'})")
    ok('Sem erro de JavaScript',not err,err[:2])
    b.close()
print(f'{sum(R)}/{len(R)}')
