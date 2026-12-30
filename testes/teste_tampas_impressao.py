"""Tampas convencionais: furo de encaixe opcional (manual; precisa de trimesh e shapely). Servidor local na porta 8765."""
import base64,trimesh,numpy as np,hashlib,sys
from playwright.sync_api import sync_playwright
forms=['cilindro','quadrada','retangular','cupula','hex','oct','facetada','conica','canelada','esfera','gota','diamante','coroa','disco']
R=[]
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();err=[];pg.on('pageerror',lambda x:err.append(str(x)))
    pg.goto('http://127.0.0.1:8765/atelie.html?ha-test');pg.wait_for_function('window.__HA',timeout=30000)
    pg.evaluate("()=>{const P=window.__HA.P3(),f=P.file.bind(P);P.file=async(...a)=>{const bl=await f(...a);window.__last=bl;return bl}}")
    def grab(name,cfg):
        pg.evaluate("c=>window.__HA.capSet(c)",cfg)
        try:
            r=pg.evaluate("async()=>{const x=await window.__HA.capFile('stl',true);const u=new Uint8Array(await window.__last.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return {rep:x.rep,b64:btoa(s),msg:document.getElementById('capPrintMsg').textContent}}")
        except Exception as e:
            if 'não cabe' in str(e): return None,{'msg':'não cabe: '+str(e).split('Error: ')[-1][:90]}
            raise
        fn=f'/tmp/caps2/{name}.stl';data=base64.b64decode(r['b64']);open(fn,'wb').write(data);return fn,r
    for f in forms:
        fn,r=grab(f,{'on':True,'forma':f,'fur':False})
    for f in forms:
        fn,r=grab(f+'_furo',{'on':True,'forma':f,'fur':True,'fg':15,'fpf':8,'fol':.2})
        if fn is None:
            ok(f'{f}: furo recusado com aviso (não sai quebrado)',True,r['msg'][:90]);continue
        m=trimesh.load(fn,force='mesh');body=max(m.split(only_watertight=False),key=lambda x:abs(x.volume))
        if 'não cabe' in r['msg'] or 'Não' in r['msg']:
            ok(f'{f}: furo recusado com aviso (não sai quebrado)',True,r['msg'][:90]);continue
        # mede o furo: raio do vazio no fundo
        hit=body.ray.intersects_location([[0,0.01,0]],[[1,0,0]])[0] if False else None
        sec=body.section(plane_origin=[0,0,2],plane_normal=[0,0,1]).to_2D()[0]
        holes=[pp for pp in sec.polygons_full[0].interiors] if sec.polygons_full else []
        import shapely.geometry as sg
        hd=2*np.sqrt(sg.Polygon(holes[0]).area/np.pi) if holes else 0
        top=body.section(plane_origin=[0,0,8.6],plane_normal=[0,0,1])
        tholes=len(top.to_2D()[0].polygons_full[0].interiors) if top is not None else -1
        ok(f'{f}: furo fechado e na medida',body.is_watertight and abs(hd-15.4)<.1 and tholes==0,f'diâm {hd:.2f} mm, fechada={body.is_watertight}, furo acima do fundo={tholes}, rep={ {k:r["rep"].get(k) for k in ("open","nm","orient")} }')
    # coroa/esfera/gota agora numa peça
    for f in ('coroa','esfera','gota'):
        m=trimesh.load(f'/tmp/caps2/{f}.stl',force='mesh');print(f,'peças',len(m.split(only_watertight=False)),'fechada',m.is_watertight)
    ok('Sem erro de JavaScript',not err,err[:2])
    b.close()
print(f'{sum(R)}/{len(R)}')
