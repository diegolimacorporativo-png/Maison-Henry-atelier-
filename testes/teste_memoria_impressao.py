# Memória de desenho na impressão (iPhone): as folhas e as medições liberam o canvas, e uma folha que volte vazia é refeita
# em resolução menor em vez de sair preta no PDF.
import base64,subprocess,tempfile,os
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/atelie.html?ha-test=1'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))
INIT="""(()=>{window.__cv={bytes:0,freed:0};const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(...a){if(!this.__c){this.__c=1;window.__cv.bytes+=this.width*this.height*4}return g.apply(this,a)};
for(const k of['width','height']){const d=Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype,k);Object.defineProperty(HTMLCanvasElement.prototype,k,{get(){return d.get.call(this)},set(v){if(this.__c&&v===0){window.__cv.freed+=this.__w0*this.__h0*4;this.__c=0}d.set.call(this,v)}})}
const g2=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(...a){if(!this.__w0){this.__w0=this.width;this.__h0=this.height}return g2.apply(this,a)}})()"""
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1300,'height':1000});ctx.add_init_script(INIT);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')
    pg.evaluate("__HA.set({model:'cartucho',cat:'vela',labOn:true,tagOn:true})");pg.wait_for_timeout(800)
    m0=pg.evaluate("({a:__cv.bytes,f:__cv.freed})")
    d=pg.evaluate("__HA.print.pdf(false)")
    m1=pg.evaluate("({a:__cv.bytes,f:__cv.freed})")
    made=(m1['a']-m0['a'])/1e6;live=((m1['a']-m1['f'])-(m0['a']-m0['f']))/1e6
    ok(f'PDF libera as folhas depois de usar (criou {made:.0f} MB, ficaram {live:.0f} MB presos)',made>50 and live<40,(made,live))
    tmp=tempfile.mkdtemp();fn=os.path.join(tmp,'a.pdf');open(fn,'wb').write(base64.b64decode(d))
    subprocess.run(['pdftoppm','-r','12','-png',fn,os.path.join(tmp,'p')],check=True)
    from PIL import Image
    pgs=sorted(f for f in os.listdir(tmp) if f.endswith('.png'));pretas=[]
    for f in pgs:
        im=Image.open(os.path.join(tmp,f)).convert('L');px=list(im.getdata());dark=sum(1 for v in px if v<20)/len(px)
        if dark>.9:pretas.append(f)
    ok(f'Nenhuma das {len(pgs)} folhas do PDF sai preta (caixa, tags e rótulos)',len(pgs)>=3 and not pretas,pretas)
    # simula o iPhone sem memória: o primeiro canvas grande volta vazio
    pg.evaluate("""()=>{const g=CanvasRenderingContext2D.prototype.getImageData;let n=0;CanvasRenderingContext2D.prototype.getImageData=function(x,y,w,h){const r=g.call(this,x,y,w,h);if(w===1&&h===1&&this.canvas.width>1500&&n++===0){r.data[3]=0}return r}}""")
    d2=pg.evaluate("__HA.print.pdf(false)")
    fn2=os.path.join(tmp,'b.pdf');open(fn2,'wb').write(base64.b64decode(d2));subprocess.run(['pdftoppm','-r','12','-png',fn2,os.path.join(tmp,'q')],check=True)
    q=sorted(f for f in os.listdir(tmp) if f.startswith('q'));pretas2=[f for f in q if sum(1 for v in Image.open(os.path.join(tmp,f)).convert('L').getdata() if v<20)/len(list(Image.open(os.path.join(tmp,f)).convert('L').getdata()))>.9]
    ok('Folha que volta vazia é refeita em resolução menor (não sai preta)',len(q)==len(pgs) and not pretas2,(len(q),pretas2))
    ok('Sem erros de JavaScript',not errs,errs[:3])
    b.close()
fail=[n for n,c in R if not c]
print(f'{len(R)-len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
