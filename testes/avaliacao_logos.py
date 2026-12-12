# Avaliação (Refino 8): vetorizar logos enviados sem mudar a identidade visual?
# Vetoriza 4 logos de teste com ImageTracer e mede a fidelidade contra o original.
import json
from playwright.sync_api import sync_playwright
JS=open('/tmp/vt/node_modules/imagetracerjs/imagetracer_v1.2.6.js').read()
PAGE=r"""
async function mk(kind){const c=document.createElement('canvas');c.width=c.height=600;const g=c.getContext('2d');
 if(kind==='chapado'){g.fillStyle='#1c1a17';g.beginPath();g.arc(300,300,250,0,7);g.fill();g.fillStyle='#d8b262';g.font='600 120px "Cormorant Garamond", serif';g.textAlign='center';g.fillText('MH',300,345);
  g.strokeStyle='#d8b262';g.lineWidth=8;g.beginPath();g.arc(300,300,215,0,7);g.stroke()}
 if(kind==='script'){g.fillStyle='#7a3b33';g.font='160px "Great Vibes", cursive';g.textAlign='center';g.fillText('Henry',300,340)}
 if(kind==='linhas'){g.strokeStyle='#21392f';g.lineWidth=3;for(let i=0;i<14;i++){g.beginPath();g.ellipse(300,300,240-i*14,120+i*6,i*.22,0,7);g.stroke()}}
 if(kind==='degrade'){const gr=g.createRadialGradient(300,260,20,300,300,280);gr.addColorStop(0,'#fff3c4');gr.addColorStop(.6,'#d8b262');gr.addColorStop(1,'#5a3e12');g.fillStyle=gr;g.beginPath();g.arc(300,300,260,0,7);g.fill();
  g.fillStyle='rgba(0,0,0,.35)';g.font='700 140px Georgia';g.textAlign='center';g.fillText('MH',306,356);g.fillStyle='#fff';g.fillText('MH',300,350)}
 return c}
function diff(a,b){const A=a.getContext('2d').getImageData(0,0,600,600).data,B=b.getContext('2d').getImageData(0,0,600,600).data;let inkA=0,inkB=0,both=0,err=0,n=0;
 for(let i=0;i<A.length;i+=4){const ia=A[i+3]>100,ib=B[i+3]>100;if(ia)inkA++;if(ib)inkB++;if(ia&&ib){both++;err+=Math.abs(A[i]-B[i])+Math.abs(A[i+1]-B[i+1])+Math.abs(A[i+2]-B[i+2]);n++}}
 return{iou:both/(inkA+inkB-both),corMedia:n?err/n/3:0}}
async function run(kind,opt){await document.fonts.load('600 120px "Cormorant Garamond"');await document.fonts.load('160px "Great Vibes"');const src=await mk(kind),id=src.getContext('2d').getImageData(0,0,600,600);
 const svg=ImageTracer.imagedataToSVG(id,opt);const img=new Image();await new Promise(r=>{img.onload=r;img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)});
 const out=document.createElement('canvas');out.width=out.height=600;out.getContext('2d').drawImage(img,0,0);const d=diff(src,out);
 return{kind,opt:opt.nome,iou:+(d.iou*100).toFixed(2),cor:+d.corMedia.toFixed(1),kb:+(svg.length/1024).toFixed(0),caminhos:(svg.match(/<path/g)||[]).length,png:out.toDataURL(),orig:src.toDataURL()}}
"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.set_content('<html><head><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Great+Vibes&display=swap" rel="stylesheet"></head><body></body></html>');pg.wait_for_timeout(2500)
    pg.add_script_tag(content=JS);pg.add_script_tag(content=PAGE)
    res=[]
    for kind in ['chapado','script','linhas','degrade']:
        for opt in ["{nome:'padrão'}","{nome:'detalhado',ltres:.5,qtres:.5,pathomit:2,numberofcolors:8,colorquantcycles:5,roundcoords:2}","{nome:'poucas cores',numberofcolors:4,pathomit:4,ltres:.5,qtres:.5,roundcoords:2}"]:
            r=pg.evaluate(f"run('{kind}',{opt})");res.append(r);print(r['kind'],r['opt'],'IoU',r['iou'],'% · erro de cor',r['cor'],'· ',r['kb'],'KB ·',r['caminhos'],'caminhos')
    json.dump([{k:v for k,v in r.items() if k not in('png','orig')} for r in res],open('/tmp/logo_eval.json','w'),ensure_ascii=False,indent=1)
    import base64
    from PIL import Image
    import io
    tiles=[]
    for kind in ['chapado','script','linhas','degrade']:
        best=max([r for r in res if r['kind']==kind],key=lambda r:r['iou'])
        for k in ['orig','png']:
            im=Image.open(io.BytesIO(base64.b64decode(best[k].split(',')[1]))).convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);tiles.append(bg.convert('RGB').resize((220,220)))
    o=Image.new('RGB',(220*8+70,220),'#888')
    for i,t in enumerate(tiles):o.paste(t,(i*230,0))
    o.save('/tmp/logo_eval.png');b.close()
