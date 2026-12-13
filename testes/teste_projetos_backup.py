#!/usr/bin/env python3
"""Projetos/backup/biblioteca: saneamento, homônimo, current, favoritos, fallback.

Executável sem servidor nem navegador: extrai as funções reais de atelie.html
(sanitizeState/cleanState, plist, saveProject, libLS) e as roda em Node com
stubs de localStorage/confirm; o restante (aviso local, import do current,
imagem de reserva dos cartões 3D, home sem WebGL) é conferido no HTML.
Uso: python3 testes/teste_projetos_backup.py   (requer node no PATH)
"""
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ATELIE = (ROOT / "atelie.html").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
R = []


def ok(name, cond, info=""):
    R.append(bool(cond))
    print(("PASSOU " if cond else "FALHOU ") + name + (f" — {info}" if info and not cond else ""))


def segment(start, end):
    i = ATELIE.index(start)
    j = ATELIE.index(end, i) + len(end)
    return ATELIE[i:j]


def line(prefix):
    m = re.search(r"^" + re.escape(prefix) + r".*$", ATELIE, re.M)
    assert m, prefix
    return m.group(0)


# ---------- parte funcional (Node, funções reais extraídas) ----------
node = shutil.which("node")
ok("node disponível para rodar as funções reais", node)
if node:
    harness = r"""
const store={};let confirmAnswer=false,confirmCalls=0;
const localStorage={getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)}};
const confirm=()=>{confirmCalls++;return confirmAnswer};
const $=()=>({value:''});const msg={textContent:''};
let R=[];const ok=(n,c)=>{R.push(!!c);console.log((c?'PASSOU ':'FALHOU ')+n)};
"""
    harness += segment("const CATS={", "/*HA-CLEAN-END*/") + "\n"
    harness += r"""
let S={...DEF};var curP=null;
const stKey=()=>JSON.stringify(S);const dirtyTick=()=>{};const pdraw=()=>{};
"""
    harness += line("const PKEY=") + "\n" + line("function plist()") + "\n"
    harness += segment("/*HA-SAVE-START*/", "/*HA-SAVE-END*/") + "\n"
    harness += line("function cleanState(st)") + "\n" + line("function backupCurrentState(o)") + "\n"
    harness += line("const libLS=") + "\n"
    harness += r"""
// 1) import/autosave sem saneamento não derruba o app
let c=cleanState({cat:'zzz',model:'modelo_inexistente',dh:1e9,dw:-5,dd:2.8,b1:'Maison'});
let merged={...DEF,...c};
ok('cat inválida cai para o padrão (app abre)',merged.cat==='perfume');
ok('model inválido cai para o padrão (app abre)',merged.model==='cartucho');
ok('medida absurda é limitada (dh 1e9 -> 100)',c.dh===100);
ok('medida negativa é limitada (dw -5 -> 0,1)',c.dw===0.1);
ok('medida válida é preservada',c.dd===2.8&&c.b1==='Maison');
ok('estado não-objeto é recusado',cleanState(null)===null&&cleanState([])===null&&cleanState('x')===null);
c=cleanState({sz:99,sides:7,insN:99,base:'vermelho',acc:'#d8b262',lixo:{a:1},evil:'<script>'});
ok('sz/sides/insN fora da faixa são corrigidos',c.sz===3&&c.sides===6&&c.insN===4);
ok('cor inválida é descartada, válida fica',!('base' in c)&&c.acc==='#d8b262');
ok('chave desconhecida não entra no estado',!('lixo' in c)&&!('evil' in c));
c=cleanState({logo:'javascript:alert(1)'});ok('logo que não é data URL de imagem é limpo',c.logo==='');
c=cleanState({logo:'data:image/png;base64,iVBORw0KGgo='});ok('logo data URL válido é preservado',c.logo.startsWith('data:image/png'));

// 3) cleanState preserva aninhados + compatibilidade com projeto antigo
c=cleanState({cat:'vela',model:'rigida',cap:{forma:'animal',an:'leao',h:9999,mat:'ouro',on:true,zzz:1},
 fxEls:{logo:false,texto:true,arte:'sim'},mold:{esp:6,folga:.25,ver:'aberto',pino:false},
 lib:'natal_noel',lgEd:{ts:120,col:'#111111'},kOpen:40});
ok('cap é preservado (com limite e sem chave estranha)',c.cap.forma==='animal'&&c.cap.an==='leao'&&c.cap.h===500&&c.cap.on===true&&!('zzz' in c.cap));
ok('fxEls é preservado (tipo errado descartado)',c.fxEls.logo===false&&c.fxEls.texto===true&&!('arte' in c.fxEls));
ok('mold é preservado',c.mold.esp===6&&c.mold.folga===.25&&c.mold.ver==='aberto'&&c.mold.pino===false);
ok('lib/lgEd/kOpen fora do DEF são preservados',c.lib==='natal_noel'&&c.lgEd.ts===120&&c.kOpen===40);
c=cleanState({cat:'perfume',model:'cartucho'});
ok('projeto antigo sem mInt/insGap mantém comportamento da época',c.mInt===false&&c.insGap===0);
c=cleanState({mInt:true,insGap:2});ok('projeto atual preserva mInt/insGap',c.mInt===true&&c.insGap===2);

// 3) backup: current é respeitado (saneado), ausente vira null
let cur=backupCurrentState({app:'henry-atelie',current:{cat:'zzz',model:'gaveta',b1:'Caixa do backup',cap:{forma:'cilindro',h:20}},projects:[]});
ok('current do backup volta saneado com cap',cur&&cur.b1==='Caixa do backup'&&cur.model==='gaveta'&&!('cat' in cur)&&cur.cap.h===20);
ok('backup antigo sem current não inventa caixa',backupCurrentState({projects:[]})===null&&backupCurrentState(null)===null);

// plist/libLS corrompidos não zeram nem quebram
store[PKEY]='{"nao":"array"}';ok('projetos corrompidos (objeto) viram lista vazia',plist().length===0);
store[PKEY]=JSON.stringify([{id:1,name:'Bom',date:1,state:{cat:'perfume'}},'lixo',{name:'Sem state'},null]);
ok('plist filtra itens danificados e mantém os bons',plist().length===1&&plist()[0].name==='Bom');
store['henry_lib_fav']='"corrompido"';ok('favoritos corrompidos não zeram a biblioteca',Array.isArray(libLS('henry_lib_fav'))&&libLS('henry_lib_fav').length===0);
store['henry_lib_fav']='{"a":1}';ok('favoritos objeto viram lista vazia',libLS('henry_lib_fav').length===0);
store['henry_lib_rec']=JSON.stringify(['natal_noel',42,null,'ar_oud']);
ok('recentes mantém só ids de texto',JSON.stringify(libLS('henry_lib_rec'))===JSON.stringify(['natal_noel','ar_oud']));

// 2) salvar homônimo só sobrescreve com confirmação
store[PKEY]=JSON.stringify([{id:'old',name:'Noite Bordada',date:1,state:{model:'cartucho',cat:'perfume'}}]);
S={...DEF,model:'automatico',cat:'perfume'};curP=null;confirmAnswer=false;confirmCalls=0;
ok('salvar homônimo cancelado retorna cancel',saveProject('Noite Bordada')==='cancel'&&confirmCalls===1);
ok('cancelar mantém o projeto antigo intacto',plist().length===1&&plist()[0].id==='old'&&plist()[0].state.model==='cartucho');
confirmAnswer=true;
ok('salvar homônimo confirmado substitui',saveProject('Noite Bordada')===true&&plist().length===1&&plist()[0].state.model==='automatico');
confirmAnswer=false;confirmCalls=0;
ok('salvar nome novo não pede confirmação',saveProject('Projeto Novo')===true&&confirmCalls===0&&plist().length===2);
curP={id:plist().find(p=>p.name==='Projeto Novo').id,name:'Projeto Novo',j:''};confirmCalls=0;
ok('atualizar o próprio projeto aberto não pede confirmação',saveProject('Projeto Novo')===true&&confirmCalls===0);
console.log('TOTAL '+R.filter(Boolean).length+'/'+R.length);
process.exit(R.every(Boolean)?0:1);
"""
    run = subprocess.run([node, "-e", harness], capture_output=True, text=True, timeout=60)
    print(run.stdout, end="")
    if run.stderr:
        print(run.stderr[:2000], file=sys.stderr)
    m = re.search(r"TOTAL (\d+)/(\d+)", run.stdout)
    ok("funções reais em Node (saneamento/backup/homônimo/favoritos)",
       run.returncode == 0 and m and m.group(1) == m.group(2),
       f"exit={run.returncode}")

# ---------- parte estática (HTML/fluxos) ----------
_i = ATELIE.index('<section class="card" data-g="proj">')
proj = ATELIE[_i:ATELIE.index('<section class="card" data-g="caixa">', _i)]
ok("aviso em Meus projetos: só neste navegador, sem sincronização, faça backup",
   all(t in proj for t in ["só neste navegador", "sem sincronização", "faça backup", "sem conta"]))
ok("autosave é saneado na carga", "sanitizeState(JSON.parse(localStorage.getItem('atelie_caixas_v1')" in ATELIE)
ok("abrir projeto passa pelo saneamento", "function openProj(it){const st=cleanState(it&&it.state)" in ATELIE)
imp = ATELIE[ATELIE.index("$('pImp').addEventListener"):ATELIE.index("$('pHist').addEventListener")]
ok("import pergunta antes de restaurar a caixa atual (current)",
   "backupCurrentState(o)" in imp and "Restaurar também essa caixa atual?" in imp
   and "histTick(true)" in imp and "caixa atual do backup foi restaurada" in imp)
ok("import avisa quando passa de 300 projetos", "limite de 300 por importação" in imp)
lib_salvar = ATELIE[ATELIE.index("if(a==='salvar')"):ATELIE.index("LIBUNDO=null", ATELIE.index("if(a==='salvar')"))]
ok("Salvar como projeto da biblioteca respeita o cancelar",
   "saveProject(P.n)" in lib_salvar and "ele foi mantido" in lib_salvar and "$('pSave').click()" not in lib_salvar)
ok("cartão 3D tem imagem existente atrás do canvas (fallback sem CDN/WebGL)",
   'class="libFallback"' in ATELIE and "libImg(p.id)" in ATELIE
   and ".libImg img.libFallback{position:absolute;inset:0}" in ATELIE)
ok("falha da prévia 3D esconde o canvas e mostra a imagem",
   ATELIE.count("canvas.style.display='none'") >= 1 and ATELIE.count("cv.style.display='none'") >= 1)
ok("home: erro esconde o loading e oferece o editor",
   "function showErr(msg){" in INDEX and "l.classList.add('gone')" in INDEX and "a.href='/criar'" in INDEX)
ok("home: WebGL indisponível não fica preso no loading",
   "probe.getContext('webgl2')" in INDEX and "WebGL indisponível" in INDEX
   and "renderer = new THREE.WebGLRenderer" in INDEX)
ok("sem login/nuvem adicionado", "firebase" not in ATELIE.lower() and "supabase" not in ATELIE.lower())

print(f"{sum(R)}/{len(R)} testes aprovados")
sys.exit(0 if all(R) else 1)
