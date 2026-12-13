# Rótulo inteligente: seleção mostra sugestão e só aplica no botão (A3/M4/M5/M6)
from playwright.sync_api import sync_playwright
URL='http://localhost:8765/'
R=[]
def ok(n,c,i=''):
    R.append((n,bool(c)));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i) if i!='' else ''))

with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=3)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_function('window.__HA');pg.wait_for_timeout(800)
    if pg.is_visible('#welcome'): pg.click('#welcome [data-go=free]')

    # Estado manual montado: selecionar produto NÃO pode alterar nada antes de aplicar
    r=pg.evaluate("""()=>{const snap=()=>({cat:__HA.S.cat,botK:__HA.S.botK,bH:__HA.S.bH,bW:__HA.S.bW,bD:__HA.S.bD,
        labW:__HA.S.labW,labH:__HA.S.labH,vol:__HA.S.vol,type:__HA.S.type,dh:__HA.S.dh,dw:__HA.S.dw,dd:__HA.S.dd});
      __HA.set({model:'cartucho',cat:'perfume',dh:20,dw:12,dd:9,botK:'retangular',bH:9.9,bW:4.4,bD:2.2,
        labW:9.9,labH:8.8,labOn:true,type:'MEU TIPO',vol:'50 ML',labManual:true});
      __HA.sg('rot');const antes=snap();
      const sl=document.getElementById('slProduct');sl.value='vela';sl.dispatchEvent(new Event('change'));
      const aposSelecionar={...snap(),preview:document.getElementById('slPreview').textContent,
        keepHidden:document.getElementById('slKeep').hidden};
      document.getElementById('slKeep').click();
      const aposManter={...snap(),preview:document.getElementById('slPreview').textContent};
      sl.value='vela';sl.dispatchEvent(new Event('change'));
      document.getElementById('slApply').click();
      const aposAplicar={...snap(),status:document.getElementById('slStatus').textContent,
        preview:document.getElementById('slPreview').textContent};
      return{antes,aposSelecionar,aposManter,aposAplicar}}""")
    manual=('cat','botK','bH','bW','bD','labW','labH','vol','type','dh','dw','dd')
    ok('A3 selecionar vela não altera o projeto (medidas manuais intactas)',
       all(r['aposSelecionar'][k]==r['antes'][k] for k in manual),r['aposSelecionar'])
    ok('A3 sugestão mostrada com frasco/medidas/volume/rótulo/caixa, ainda não aplicada',
       'ainda não aplicada' in r['aposSelecionar']['preview'] and 'Pote de vela' in r['aposSelecionar']['preview']
       and '100 G' in r['aposSelecionar']['preview'] and 'rótulo' in r['aposSelecionar']['preview']
       and 'caixa' in r['aposSelecionar']['preview'] and not r['aposSelecionar']['keepHidden'],
       r['aposSelecionar']['preview'])
    ok('A3 “Manter o meu” preserva tudo',
       all(r['aposManter'][k]==r['antes'][k] for k in manual)
       and 'Mantidas as suas medidas' in r['aposManter']['preview'],r['aposManter'])
    ok('A3 “Aplicar sugestão” (1 toque) aplica frasco/rótulo/caixa e diz Aplicado',
       r['aposAplicar']['cat']=='vela' and r['aposAplicar']['botK']=='pote'
       and r['aposAplicar']['labW']>0 and r['aposAplicar']['dh']>=r['aposAplicar']['bH']
       and r['aposAplicar']['status'].startswith('Aplicado:'),r['aposAplicar'])

    # M5: difusor/creme não herdam caixa errada; caixa é estimativa identificada e comporta o frasco
    for cat,tipo in [('difusor','DIFUSOR DE AMBIENTE'),('creme','HIDRATANTE')]:
        r=pg.evaluate("""cat=>{const sl=document.getElementById('slProduct');sl.value=cat;sl.dispatchEvent(new Event('change'));
          const preview=document.getElementById('slPreview').textContent,smart=__HA.smart();
          const antes={dh:__HA.S.dh,botK:__HA.S.botK};
          document.getElementById('slApply').click();
          return{preview,smart,antes,depois:{dh:__HA.S.dh,dw:__HA.S.dw,dd:__HA.S.dd,bH:__HA.S.bH,bW:__HA.S.bW,bD:__HA.S.bD,type:__HA.S.type}}}""",cat)
        d=r['depois']
        ok(f'M5 {cat}: prévia identifica caixa estimada e não aplica antes do botão',
           'estimativa' in r['preview'] and 'ainda não aplicada' in r['preview'],r['preview'])
        ok(f'M5 {cat}: caixa aplicada comporta o frasco (não herda tamanho errado)',
           d['dh']>=d['bH'] and d['dw']>=d['bW'] and d['dd']>=d['bD'] and d['type']==tipo,d)

    # M6: home spray existe, sugere e aplica com tipo HOME SPRAY e caixa que comporta
    r=pg.evaluate("""()=>{const sl=document.getElementById('slProduct');
      const tem=[...sl.options].some(o=>o.value==='home_spray');
      sl.value='home_spray';sl.dispatchEvent(new Event('change'));
      const preview=document.getElementById('slPreview').textContent,smart=__HA.smart();
      document.getElementById('slApply').click();
      return{tem,preview,smart,depois:{type:__HA.S.type,botK:__HA.S.botK,dh:__HA.S.dh,dw:__HA.S.dw,dd:__HA.S.dd,bH:__HA.S.bH,bW:__HA.S.bW,bD:__HA.S.bD}}}""")
    d=r['depois']
    ok('M6 home spray está no seletor e a sugestão é HOME SPRAY',
       r['tem'] and r['smart']['type']=='HOME SPRAY' and 'ainda não aplicada' in r['preview'],r['preview'])
    ok('M6 home spray aplicado com caixa que comporta o frasco',
       d['type']=='HOME SPRAY' and d['dh']>=d['bH'] and d['dw']>=d['bW'] and d['dd']>=d['bD'],d)

    # M4: botFit redondo reprova rótulo maior que a volta; folha vazia bloqueia
    r=pg.evaluate("""()=>{__HA.set({botK:'cilindro',bH:11,bW:6,bD:6,labW:19,labH:3,labOn:true});
      const maior={fit:__HA.botFit(),val:__HA.val()};
      __HA.set({labW:10});const cabe=__HA.botFit();
      __HA.set({labW:25,labH:30});const vazia=__HA.val();
      return{maior,cabe,vazia}}""")
    ok('M4 rótulo maior que a circunferência é reprovado no botFit',
       not r['maior']['fit']['ok'] and 'maior que a volta' in r['maior']['fit']['msg'],r['maior']['fit'])
    ok('M4 valCheck avisa o rótulo maior que a volta',
       any('maior que a volta' in w for w in r['maior']['val']['W']),r['maior']['val'])
    ok('M4 rótulo que cabe na volta continua aprovado',r['cabe']['ok'],r['cabe'])
    ok('M4 folha de rótulos vazia (25×30) bloqueia na validação',
       any('não cabe na folha A4' in e for e in r['vazia']['E']),r['vazia'])

    # Categoria da caixa com rótulo ligado: frasco/rótulo manuais ficam até aplicar
    r=pg.evaluate("""()=>{__HA.set({model:'cartucho',cat:'perfume',dh:11.5,dw:5.8,dd:3.6,botK:'retangular',
        bH:9.9,bW:4.4,bD:2.2,labW:9.9,labH:8.8,labOn:true,vol:'50 ML'});
      __HA.sg('rot');
      document.querySelector('#cats button[data-k="sabonete"]').click();
      return{botK:__HA.S.botK,bW:__HA.S.bW,labW:__HA.S.labW,labH:__HA.S.labH,
        preview:document.getElementById('slPreview').textContent}}""")
    ok('A3 trocar categoria da caixa não arrasta frasco/rótulo manual',
       r['botK']=='retangular' and r['bW']==4.4 and r['labW']==9.9 and r['labH']==8.8
       and 'ainda não aplicada' in r['preview'],r)

    # Rótulo manual não é redimensionado ao trocar o frasco no Frasco 3D
    r=pg.evaluate("""()=>{__HA.set({labW:9.9,labH:8.8,labManual:true});
      document.querySelector('#f3Pick button[data-k="pote"]').click();
      return{botK:__HA.S.botK,labW:__HA.S.labW,labH:__HA.S.labH}}""")
    ok('Rótulo manual preservado ao trocar o frasco 3D',
       r['botK']=='pote' and r['labW']==9.9 and r['labH']==8.8,r)

    ok('Nenhum erro de JavaScript',not errs,errs[:3])
    b.close()
print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes passaram")
raise SystemExit(0 if all(r[1] for r in R) else 1)
