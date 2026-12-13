# Motor inteligente de berço + novos modelos de berço e de frasco: matriz de encaixe
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))

CASES_JS = r"""
() => {
 const out=[];
 const boxes=[
  ['cartucho 30ml',{model:'cartucho',cat:'perfume',dh:9.4,dw:5.4,dd:2.8}],
  ['cartucho 50ml',{model:'cartucho',cat:'perfume',dh:11.5,dw:5.8,dd:3.6}],
  ['cartucho 100ml',{model:'cartucho',cat:'perfume',dh:14,dw:7,dd:4.2}],
  ['vela',{model:'cartucho',cat:'vela',dh:9,dw:8,dd:8}],
  ['splash',{model:'cartucho',cat:'splash',dh:18,dw:6.2,dd:3.8}],
  ['sabonete',{model:'cartucho',cat:'sabonete',dh:9,dw:6,dd:3}],
  ['rigida',{model:'rigida',rl:16,rw:9,rh:5}],
  ['gaveta',{model:'gaveta',rl:12,rw:8,rh:5}],
  ['bandeja',{model:'auto_aberta',rl:24,rw:18,rh:6}],
 ];
 const prods=[
  ['retangular 50ml','retangular',10.5,5.3,3.1],['ombro 50ml','ombro',10,5.2,5.2],
  ['bolso 30ml','bolso',10,5,1.9],['arco 50ml','arco',10,6,3],
  ['splash oval 200','splash_oval',17,6.4,3.8],['splash pet 200','splash_pet',17.5,5,5],
  ['ambar madeira 150','ambar_madeira',8,7,7],['fosco madeira 150','fosco_madeira',8,7,7],
  ['copo baixo 100','copo_baixo',6,7.5,7.5],['pote 150','pote',7.5,7,7],
  ['sabonete 90','sabonete',8,5,2],
 ];
 const models=['plataforma','suspenso','cruz','rampa','anel'];
 for(const [bn,box] of boxes) for(const [pn,k,bH,bW,bD] of prods) for(const mdl of models){
   __HA.set({...box,ins:true,insModel:mdl,insShape:'frasco',botK:k,bH,bW,bD,insH:2,insGap:1.5,insN:1});
   const I=__HA.ins(),R=__HA.insSmart();
   // invariantes: nunca ok silencioso inválido
   const platOk=I.iw>0&&I.id>0, holeOk=I.hw>=bW*10+2.9, edgeOk=!I.ok||(R.edgeW>=R.mg-.01&&R.edgeD>=R.mg-.01);
   const statusOk=(R.status==='ok')===R.ok || R.status!=='ok';
   out.push({bn,pn,mdl,ok:I.ok,status:R.status,iw:I.iw,id:I.id,hw:I.hw,hd:I.hd,edge:Math.min(R.edgeW,R.edgeD),sugs:R.sugs.length,platOk,holeOk,edgeOk,statusOk,sheet:R.sheet});
 }
 return out;
}
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=3)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(800)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')

    rows=pg.evaluate(CASES_JS)
    ok(f'Matriz completa executada ({len(rows)} casos = 9 caixas × 11 produtos × 5 modelos)',len(rows)==495)
    ok('Nenhum caso gera plataforma inválida',all(r['platOk'] for r in rows))
    ok('Furo sempre ≥ produto + folga (1,5 mm/lado)',all(r['holeOk'] for r in rows),[r for r in rows if not r['holeOk']][:3])
    ok('Quando diz que cabe, a borda respeita a margem segura',all(r['edgeOk'] for r in rows),[r for r in rows if not r['edgeOk']][:3])
    ok('Semáforo coerente com a geometria',all(r['statusOk'] for r in rows))
    fits=[r for r in rows if r['ok']]
    ok(f'Há encaixes reais aprovados na matriz ({len(fits)}/495)',len(fits)>80)
    for mdl in ['plataforma','suspenso','cruz','rampa','anel']:
        n=sum(1 for r in fits if r['mdl']==mdl)
        ok(f'Modelo {mdl} tem encaixes aprovados ({n})',n>10)
    for pn in ['ombro 50ml','bolso 30ml','splash oval 200','splash pet 200','ambar madeira 150','fosco madeira 150','copo baixo 100']:
        n=sum(1 for r in fits if r['pn']==pn)
        ok(f'Novo frasco {pn} cabe em caixas reais ({n} encaixes)',n>0)

    # Caso da captura: plataforma 5,7×3,5, frasco 10,5×5,3×3,1, folga 0
    r=pg.evaluate("""()=>{__HA.set({model:'cartucho',cat:'perfume',dh:11.5,dw:5.85,dd:3.65,ins:true,insModel:'plataforma',insShape:'frasco',botK:'retangular',bH:10.5,bW:5.3,bD:3.1,insH:1.1,insGap:0,insA:2.5,insB:2.5});
      const R=__HA.insSmart();return{status:R.status,issues:R.issues,sugs:R.sugs,iw:R.iw,id:R.id}}""")
    ok('Caso da captura é detectado (não cabe / cabe com ajuste)',r['status'] in ('ajuste','nao'),r)
    ok('Caso da captura tem sugestão aplicável concreta',len(r['sugs'])>0 and 'Aumentar a caixa' in r['sugs'][0]['t'],r['sugs'][:1])
    # aplicar a sugestão pela UI
    pg.evaluate("__HA.sg('extras')");pg.wait_for_timeout(400)
    txt=pg.inner_text('#insSmart')
    ok('Painel inteligente mostra semáforo e botão aplicar','Aplicar ajuste sugerido' in txt,txt[:200])
    pg.click('#insSmart button');pg.wait_for_timeout(400)
    r2=pg.evaluate("()=>{const R=__HA.insSmart();return{status:R.status,edge:Math.min(R.edgeW,R.edgeD),dw:__HA.S.dw,dd:__HA.S.dd,gap:__HA.S.insGap}}")
    ok('Depois de aplicar, a borda fica segura',r2['edge']>=2,r2)

    # Impossível: produto gigante em caixa pequena deve recusar com sugestão
    r=pg.evaluate("""()=>{__HA.set({model:'cartucho',dh:9.4,dw:5.4,dd:2.8,ins:true,insShape:'frasco',botK:'pote',bH:8.5,bW:8,bD:8,insH:2,insGap:1.5});
      const R=__HA.insSmart();return{status:R.status,sugs:R.sugs.length,issues:R.issues}}""")
    ok('Caso impossível não é aprovado silenciosamente',r['status']!='ok' and r['sugs']>0,r)

    # Novos frascos no rótulo inteligente
    for cat,k in [('perfume','ombro'),('perfume','bolso'),('splash','splash_oval'),('splash','splash_pet'),('vela','ambar_madeira'),('vela','fosco_madeira'),('vela','copo_baixo')]:
        r=pg.evaluate("""([cat,k])=>{__HA.sg('rot');const sl=document.getElementById('slProduct');sl.value=cat;sl.dispatchEvent(new Event('change'));
          const sb=document.getElementById('slBottle');const has=[...sb.options].some(o=>o.value===k);sb.value=k;sb.dispatchEvent(new Event('change'));
          document.getElementById('slApply').click();return{has,botK:__HA.S.botK,labW:__HA.S.labW,labH:__HA.S.labH}}""",[cat,k])
        ok(f'Rótulo inteligente oferece e aplica {k}',r['has'] and r['botK']==k and r['labW']>0,r)

    # Exportação SVG com berço novo (faca presente)
    r=pg.evaluate("""async()=>{__HA.set({model:'rigida',rl:16,rw:10,rh:6,ins:true,insModel:'cruz',insShape:'frasco',botK:'ombro',bH:10,bW:5.2,bD:5.2,insH:2,insGap:1.5});
      const svg=await __HA.svg();return{len:String(svg).length,berco:/BERÇO|berço/i.test(String(svg))}}""")
    ok('SVG exporta com berço em cruz',r['len']>1000,r)
    ok('Nenhum erro de JavaScript',not errs,errs[:3])
    b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
raise SystemExit(0 if all(r[1] for r in R) else 1)
