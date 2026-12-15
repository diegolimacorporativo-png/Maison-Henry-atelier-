# Mecanismo central de impressão: escala 1:1, papel A4/A3/personalizado, paisagem/retrato, automático/manual,
# consistência biblioteca × editor × PDF e dimensões físicas do PDF (MediaBox).
import os,sys,json,base64,subprocess,re,tempfile
from playwright.sync_api import sync_playwright
U=os.environ.get('HA_URL','http://127.0.0.1:8768/');R=[];OUT=os.environ.get('HA_OUT','/tmp/henry-atelier-amostras');os.makedirs(OUT,exist_ok=True)
def ok(n,c,i=''):R.append(bool(c));print(('PASSOU ' if c else 'FALHOU ')+n+(' — '+str(i)[:240] if i!='' else ''),flush=True)
PT=72/25.4
def mediabox(b64,tag):
    f=os.path.join(OUT,tag+'.pdf');open(f,'wb').write(base64.b64decode(b64))
    o=subprocess.run(['pdfinfo','-box','-f','1','-l','99',f],capture_output=True,text=True).stdout
    return f,[tuple(float(x) for x in m) for m in re.findall(r'Page\s+\d+\s+MediaBox:\s+[\d.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)',o)]
MODES=[('auto',{'prMode':'auto'}),('A4 paisagem',{'prMode':'manual','prPaper':'A4','prOri':'paisagem'}),('A4 retrato',{'prMode':'manual','prPaper':'A4','prOri':'retrato'}),
 ('A3 paisagem',{'prMode':'manual','prPaper':'A3','prOri':'paisagem'}),('A3 retrato',{'prMode':'manual','prPaper':'A3','prOri':'retrato'}),('personalizado 600×400',{'prMode':'manual','prPaper':'custom','prOri':'paisagem','prCW':600,'prCH':400})]
SZ={'A4 paisagem':(297,210),'A4 retrato':(210,297),'A3 paisagem':(420,297),'A3 retrato':(297,420),'personalizado 600×400':(600,400)}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1366,'height':900});E=[];pg.on('pageerror',lambda e:E.append(str(e)[:200]))
    pg.goto(U+'criar');pg.wait_for_function('window.__HA');pg.wait_for_timeout(1500)
    ev=lambda js:pg.evaluate(js)
    # 1) regra do modo automático (A4 paisagem → A3 paisagem → personalizado → impossível)
    r=[ev(f"__HA.print.resolve({{w:{w},h:{h}}},{{mode:'auto',paper:'A4',orient:'paisagem',custom:[500,350],margin:3}})") for w,h in[(200,150),(280,190),(300,250),(500,300),(2500,300)]]
    ok('Automático: 200×150 → A4 paisagem',r[0]['name']=='A4 paisagem' and r[0]['fits'],r[0]['name'])
    ok('Automático: 280×190 → A4 paisagem (área útil 291×204)',r[1]['name']=='A4 paisagem',r[1]['name'])
    ok('Automático: 300×250 → A3 paisagem',r[2]['name']=='A3 paisagem',r[2]['name'])
    ok('Automático: 500×300 → folha personalizada maior',r[3]['paper']=='custom' and r[3]['fits'],r[3]['name'])
    ok('Automático: 2500 mm → informa que não é possível',not r[4]['fits'] and '2 × 2 m' in r[4]['reason'],r[4]['reason'])
    m=ev("__HA.print.resolve({w:300,h:200},{mode:'manual',paper:'A4',orient:'paisagem',custom:[500,350],margin:3})")
    ok('Manual que não cabe: aviso com quanto falta e recomendação, sem reduzir',not m['fits'] and m['short']['w']==9 and m['short']['h']==0 and 'não é reduzido' in m['reason'] and m['recommended']['name']=='A3 paisagem',m['reason'])
    # 2) geometria + todas as seleções: escala 1:1, nada cortado, folha e orientação conforme a escolha
    CASES=[('cartucho perfume 50 ml','cartucho',{'dh':10.5,'dw':5.3,'dd':3.1}),('cartucho perfume 100 ml','cartucho',{'dh':12.8,'dw':6.4,'dd':3.7}),
           ('fundo automático (kraft)','lib:kraft',{}),('rígida tampa e fundo + berço (natal_renas)','lib:natal_renas',{}),('caixa portão 2 peças (kit_trio)','lib:kit_trio',{}),
           ('cartucho com janela (visor)','lib:visor',{}),('maleta de envio (maleta_trio)','lib:maleta_trio',{})]
    for nm,src,dims in CASES:
        ev("__HA.print.set({prMode:'auto'})")
        if src.startswith('lib:'):ev(f"__HA.libApply('{src[4:]}')")
        else:ev("__HA.set({model:'cartucho'})");ev(f"__HA.set({json.dumps(dims)})")
        pg.wait_for_timeout(300)
        g=ev("__HA.print.geo()")
        for mn,mo in MODES:
            ev(f"__HA.print.set({json.dumps(mo)})");pg.wait_for_timeout(120)
            sh=ev("__HA.print.sheets()");V=[v for v in ev("__HA.print.vec()") if not v['fixed']];blk=ev("__HA.print.block()")
            prob=[]
            if len(V)!=len(sh)*1:prob.append(('nº de folhas',len(V),len(sh)))
            for s_,v in zip(sh,V):
                if (round(v['PW']),round(v['PH']))!=(round(s_['PW']),round(s_['PH'])):prob.append(('folha diferente da decisão',v['PW'],v['PH'],s_['PW'],s_['PH']))
                if mn!='auto' and (round(s_['PW']),round(s_['PH']))!=SZ[mn]:prob.append(('papel ≠ escolhido',s_['name']))
                if mn=='auto' and not s_['PW']>s_['PH']:prob.append(('auto não é paisagem',s_['name']))
                if s_['fits'] and v['box']:
                    x0,y0,x1,y1=v['box']
                    if x0<-.01 or y0<-.01 or x1>v['PW']+.01 or y1>v['PH']+.01:prob.append(('corte fora da folha',v['box']))
                    mg=ev('__HA.print.opts()')['margin']
                    if x0<mg-.05 or y0<mg-.05 or x1>v['PW']-mg+.05 or y1>v['PH']-mg+.05:prob.append(('corte invade a margem',[round(t,1) for t in v['box']]))
            if g and sh and sh[0]['fits']:
                x0,y0,x1,y1=V[0]['box'];w,h=x1-x0,y1-y0;ew,eh=(g['netH'],g['netW']) if V[0]['rot'] else (g['netW'],g['netH'])
                if abs(w-ew)>.05 or abs(h-eh)>.05:prob.append(('escala ≠ 1:1',round(w,2),round(h,2),ew,eh))
            anyBad=any(not s_['fits'] for s_ in sh)
            if anyBad and not blk:prob.append('não cabe mas a exportação não foi bloqueada')
            if not anyBad and blk:prob.append(('bloqueou sem motivo',blk))
            ok(f'{nm} · {mn}: '+(' + '.join(s_['name']+('' if s_['fits'] else ' (não cabe)') for s_ in sh)),not prob,prob)
    # 3) PDF real: MediaBox igual à decisão, 1:1 conferido pelas linhas de corte
    ev("__HA.print.set({prMode:'auto'})")
    for nm,src,mo,exp in [('A4 paisagem','lib:kraft',{'prMode':'auto'},(297,210)),('A3 paisagem','lib:ambre_vanille',{'prMode':'auto'},(420,297)),('A3 retrato','lib:ambre_vanille',{'prMode':'manual','prPaper':'A3','prOri':'retrato'},(297,420)),('A4 retrato','lib:rose',{'prMode':'manual','prPaper':'A4','prOri':'retrato'},(210,297)),('personalizado','lib:maleta_trio',{'prMode':'auto'},None)]:
        ev(f"__HA.libApply('{src[4:]}')");ev(f"__HA.print.set({json.dumps(mo)})");pg.wait_for_timeout(300)
        sh=ev("__HA.print.sheets()");f,mb=mediabox(ev("__HA.print.pdf(true)"),'impressao_'+nm.replace(' ','_'))
        e=exp or (sh[0]['PW'],sh[0]['PH'])
        okmb=all(abs(w/PT-e[0])<.6 and abs(h/PT-e[1])<.6 for w,h in mb[:2])
        ok(f'PDF {nm}: MediaBox {", ".join(f"{w/PT:.1f}×{h/PT:.1f} mm" for w,h in mb[:2])}',mb and okmb and sh[0]['fits'],f)
        if nm=='A3 paisagem':subprocess.run(['pdftoppm','-r','40','-png','-f','1','-l','2',f,os.path.join(OUT,'impressao_A3_visual')])
    # 4) consistência biblioteca × editor × PDF
    ev("__HA.print.set({prMode:'auto'})")
    diff=[]
    for lid in['kraft','noir','natal_renas','kit_trio','renda_noite','visor','rose','maleta_trio']:
        pg.goto(U+'biblioteca');pg.wait_for_function('window.__HA');pg.wait_for_timeout(900);ev(f"__HA.libApply('{lid}')");pg.wait_for_timeout(400);a=[s_['name'] for s_ in ev("__HA.print.sheets()")]
        pg.goto(U+'criar#modelo='+lid);pg.wait_for_function('window.__HA');pg.wait_for_timeout(1800);c=[s_['name'] for s_ in ev("__HA.print.sheets()")];v=[x['name'] for x in ev("__HA.print.vec()") if not x['fixed']]
        if not(a==c==v):diff.append((lid,a,c,v))
    ok('Biblioteca, editor e PDF mostram a mesma folha nos 8 modelos',not diff,diff)
    ok('Sem erros de JavaScript',not E,E[:3]);b.close()
print(f'{sum(R)}/{len(R)} testes passaram')
sys.exit(0 if all(R) else 1)
