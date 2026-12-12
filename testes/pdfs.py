import json,os,sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,PageBreak,KeepTogether
from PIL import Image as PI
E='/home/claude/evid';OUT='/home/claude/out'
GOLD=colors.HexColor('#8a6d2c');INK=colors.HexColor('#2b2620');MUT=colors.HexColor('#6f675d')
H1=ParagraphStyle('h1',fontName='Helvetica-Bold',fontSize=20,leading=24,textColor=INK,spaceAfter=6)
H2=ParagraphStyle('h2',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=GOLD,spaceBefore=8,spaceAfter=4)
P=ParagraphStyle('p',fontName='Helvetica',fontSize=10.5,leading=14.5,textColor=INK,spaceAfter=4)
SM=ParagraphStyle('sm',fontName='Helvetica',fontSize=8.5,leading=11,textColor=MUT)
BL=ParagraphStyle('bl',parent=P,leftIndent=12,bulletIndent=2)
W=180*mm
def img(f,w=W,maxh=120*mm):
    p=f if f.startswith('/') else f'{E}/{f}';im=PI.open(p);r=im.height/im.width;h=w*r
    if h>maxh:h=maxh;w=h/r
    return Image(p,width=w,height=h)
def grid(files,cols=3,w=W,cap=None,maxh=60*mm):
    cw=w/cols;cells=[];row=[]
    for i,f in enumerate(files):
        c=[img(f,cw-4*mm,maxh)]
        if cap:c.append(Paragraph(cap[i],SM))
        row.append(c)
        if len(row)==cols:cells.append(row);row=[]
    if row:cells.append(row+[[Spacer(1,1)] for _ in range(cols-len(row))])
    t=Table(cells,colWidths=[cw]*cols);t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('ALIGN',(0,0),(-1,-1),'CENTER'),('BOTTOMPADDING',(0,0),(-1,-1),6)]));return t
def bul(items):return [Paragraph(x,BL,bulletText='•') for x in items]
def foot(c,d,title):
    c.saveState();c.setFont('Helvetica',8);c.setFillColor(MUT);c.drawString(15*mm,10*mm,title);c.drawRightString(195*mm,10*mm,f'página {d.page}');c.restoreState()
def build(name,story,title):
    doc=SimpleDocTemplate(f'{OUT}/{name}',pagesize=A4,leftMargin=15*mm,rightMargin=15*mm,topMargin=14*mm,bottomMargin=16*mm,title=title,author='Henry Ateliê')
    doc.build(story,onFirstPage=lambda c,d:foot(c,d,title),onLaterPages=lambda c,d:foot(c,d,title))
f=lambda k:sorted(x for x in os.listdir(E) if k in x and x.endswith('.png'))[0]
MODELS=['cartucho','automatico','rigida','luva','gaveta','travesseiro','hexagonal','cilindrica','livro','vitrine']
MN={'cartucho':'Cartucho','automatico':'Fundo automático','rigida':'Rígida com tampa','luva':'Luva','gaveta':'Gaveta','travesseiro':'Travesseiro','hexagonal':'Hexagonal','cilindrica':'Cilíndrica','livro':'Livro','vitrine':'Vitrine'}
# ================= GUIA =================
s=[Paragraph('Henry Ateliê',H1),Paragraph('Guia passo a passo: da ideia à caixa impressa',H2),Spacer(1,4),img(f('modelo_cartucho_3d'),120*mm,110*mm),Spacer(1,6),
 Paragraph('Site: <b>henry-atelie.vercel.app</b>. Funciona no computador e no celular, sem instalar nada. Você escolhe o modelo, personaliza, vê a caixa montada em 3D e baixa o molde em tamanho real para imprimir em casa ou mandar para a gráfica.',P),
 Paragraph('O caminho tem 6 passos, sempre nesta ordem: <b>1 Caixa · 2 Personalizar · 3 Textos · 4 Berço · 5 Rotulagem · 6 Imprimir</b>. Use os botões <b>Voltar</b> e <b>Próximo</b> embaixo dos passos.',P),PageBreak()]
s+=[Paragraph('Começando',H1),img(f('boas_vindas'),W,95*mm),Paragraph('Ao abrir o site, escolha por onde começar:',P)]
s+=bul(['<b>Criar minha caixa</b>: um atalho de 6 perguntas que monta a caixa para você.','<b>Fazer rótulos e tags</b>: vai direto ao passo Rotulagem.','<b>Testar meu rótulo num frasco 3D</b>: veja o rótulo em um dos 23 frascos.','<b>Explorar sozinho</b>: abre o editor no passo 1, com tudo liberado.'])
s+=[PageBreak(),Paragraph('Caminho rápido: 6 perguntas',H1),Paragraph('Responda e a caixa fica pronta. Dá para ajustar tudo depois no editor.',P),
 grid([f('assistente_1'),f('assistente_2_marca'),f('assistente_3'),f('assistente_4'),f('assistente_5'),f('assistente_6')],3,cap=['1. Produto e tamanho','2. Marca e logo (crie um logo com 1 toque)','3. Fragrância e família','4. Estilo e fonte','5. Estrutura (opcional)','6. Pronta: baixe o PDF'],maxh=48*mm),PageBreak()]
s+=[Paragraph('Passo 1 · Caixa',H1),Paragraph('Escolha o modelo e as medidas. A prévia mostra o molde (aba Molde) e a caixa montada (aba Caixa montada).',P),
 grid([f(f'modelo_{m}_3d') for m in MODELS],5,cap=[MN[m] for m in MODELS],maxh=34*mm)]
s+=bul(['Digite a medida do produto em cm; o molde ganha a folga do papel sozinho.','Se tiver só a medida do frasco, use <b>Calcular pela medida</b>.','A mensagem de conferência avisa se algo não cabe na folha.'])
s+=[img(f('passo1_medidas'),W,85*mm),PageBreak()]
s+=[Paragraph('Passo 2 · Personalizar',H1),grid([f('passo2_cores'),f('passo2_logo'),f('passo2_icone'),f('passo2_arte')],2,cap=['Cores: toque numa paleta ou escolha cada cor','Logo: envie o seu ou toque num modelo pronto','Ícone principal da frente','Arte na caixa inteira (25 opções)'],maxh=62*mm)]
s+=bul(['<b>Logo pronto</b>: um toque já troca o logo. Se mudar de ideia, toque em <b>Voltar ao logo anterior</b>.','Seu próprio logo: PNG com fundo transparente fica melhor. Ajuste tamanho e posição em Opções.','<b>Estampa</b> espalha pequenos ícones pela caixa; <b>Etiqueta e moldura</b> muda o quadro da frente.'])
s+=[PageBreak(),Paragraph('Passo 3 · Textos',H1),img(f('passo3_textos'),W,85*mm)]
s+=bul(['Marca (linha 1 e 2), iniciais da tampa, nome da fragrância, tipo e volume.','Fontes e tamanho dos textos ficam no mesmo card.','Rotulagem obrigatória e código de barras/QR: o site confere se o código EAN é válido.'])
s+=[Spacer(1,4),img(f('passo3_codigos'),W,70*mm),PageBreak()]
s+=[Paragraph('Passo 4 · Berço',H1),Paragraph('O berço segura o frasco dentro da caixa. Marque <b>Incluir berço</b>, escolha o formato e o modelo do frasco.',P),
 grid([f('passo4_berco.png'),f('passo4_berco_3d')],2,cap=['Molde do berço','No 3D, marque "Ver por dentro" para ver o frasco escolhido'],maxh=80*mm)]
s+=bul(['Formatos: redondo, retangular, base do frasco (em pé) ou frasco deitado.','Se o frasco não couber, o aviso aparece em vermelho no molde. Ajuste as medidas.'])
s+=[PageBreak(),Paragraph('Passo 5 · Rotulagem',H1),grid([f('passo5_rotulo'),f('passo5_tags')],2,cap=['Rótulo do frasco (aba Rótulo)','Tags de presente com furo para fita (aba Tags)'],maxh=85*mm)]
s+=bul(['Escolha formato, cores e fontes do rótulo; ele usa a mesma marca da caixa.','Tags: frente com a arte e verso com mensagem.','Teste o rótulo num frasco 3D no card <b>Frasco 3D</b>.'])
s+=[PageBreak(),Paragraph('Passo 6 · Imprimir',H1),img(f('passo6_imprimir'),W,90*mm)]
s+=bul(['<b>Em casa</b>: Imprimir ou Baixar PDF (molde + arte). Imprima em <b>100% / tamanho real</b>, nunca "ajustar à página". Confira com a régua de 5 cm impressa na folha.','<b>Na gráfica</b>: PDF com sangria, marcas de corte e a faca em vetor.','<b>Para editar</b>: SVG em camadas para Illustrator, Inkscape ou CorelDRAW.','Régua em cm e a sobra (sangria) em volta do molde ficam aqui, no último passo.'])
s+=[grid([f('saida_dlpdf-1'),f('saida_pdfPro-1'),f('saida_pdfPro-2')],3,cap=['PDF para casa','PDF para gráfica: arte com sangria','PDF para gráfica: faca (corte e vinco)'],maxh=70*mm),PageBreak()]
s+=[Paragraph('Ver a caixa montando no 3D',H1),Paragraph('Na aba <b>Caixa montada</b>, arraste a barra <b>Molde - Caixa</b> ou toque em <b>Montar</b>: o molde impresso dobra sozinho até virar a caixa. Funciona nos modelos Cartucho, Fundo automático, Luva, Gaveta, Hexagonal, Livro e Vitrine.',P),
 grid([f('montagem_000'),f('montagem_025'),f('montagem_050'),f('montagem_075'),f('montagem_100')],5,cap=['0%','25%','50%','75%','100%'],maxh=34*mm)]
s+=bul(['Arraste a caixa para girar. "Baixar imagem" salva um PNG para divulgação.','Acabamento na prévia: fosco, brilho ou dourado (hot stamping).'])
s+=[Paragraph('Ferramentas',H2),grid([f('ferr_conferir'),f('ferr_projetos'),f('ferr_como_montar')],3,cap=['Conferir arquivo: abra um PDF/imagem e confira medidas','Meus projetos: salve e volte depois','Como cortar e montar'],maxh=45*mm)]
s+=[PageBreak(),Paragraph('Cortar e montar',H1)]
s+=bul(['Papel: 250 a 300 g/m² (cartão supremo, couché fosco ou kraft). Para caixa rígida, papelão 1,5 a 2 mm revestido.','Linha contínua = corte. Linha tracejada vermelha = vinco (dobra).','Vinque primeiro, com régua e uma caneta sem tinta; depois corte com estilete sobre base de corte.','Dobre todos os vincos para dentro antes de colar. Cole a aba com cola branca ou fita dupla face.','Feche o fundo, coloque o berço e o frasco, e encaixe a tampa.'])
s+=[Spacer(1,6),Paragraph('No celular',H2),grid([f('cel_boas_vindas'),f('cel_caixa'),f('cel_imprimir')],3,cap=['Boas-vindas','Passo 1','Passo 6'],maxh=80*mm),
 Paragraph('Precisa de ajuda? Suporte no WhatsApp (11) 98564-6821.',P)]
build('Henry Atelie - Guia passo a passo.pdf',s,'Henry Ateliê · Guia passo a passo')
# ================= EVIDÊNCIAS =================
R=json.load(open(f'{E}/resultado.json'));extra=json.load(open('/tmp/bat.json')) if os.path.exists('/tmp/bat.json') else []
tot=sum(r['ok'] for r in R)
s=[Paragraph('Henry Ateliê · Relatório de testes',H1),Paragraph(f'Data: 09/12/2026 · site testado: build publicado em henry-atelie.vercel.app (mesmo arquivo), Chromium automatizado em tela de computador (1366 px) e de celular (390 px).',P),
 Paragraph(f'<b>Jornada completa (cliques reais, da abertura à impressão): {tot}/{len(R)} passaram.</b>',P)]
if extra:
    t=Table([['Bateria','Resultado']]+extra,colWidths=[130*mm,50*mm]);t.setStyle(TableStyle([('FONT',(0,0),(-1,-1),'Helvetica',9),('FONT',(0,0),(-1,0),'Helvetica-Bold',9),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#d8d2c8')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#f3efe7'))]));s+=[Paragraph('Baterias automáticas',H2),t]
s+=[Paragraph('O que estes testes não provam',H2),Paragraph('Eles conferem o site, os arquivos gerados e as medidas no papel digital. Não substituem imprimir, cortar e montar uma caixa de verdade: a gramatura do papel, a impressora e o corte à mão ainda precisam ser testados na prática.',P),PageBreak()]
grp=[];[grp.append(r['g']) for r in R if r['g'] not in grp]
for g in grp:
    rows=[[('OK' if r['ok'] else 'FALHOU'),Paragraph(r['n'],SM),Paragraph(r['i'],SM)] for r in R if r['g']==g]
    t=Table([['','Teste','Detalhe']]+rows,colWidths=[16*mm,80*mm,84*mm]);t.setStyle(TableStyle([('FONT',(0,0),(-1,-1),'Helvetica',8.5),('FONT',(0,0),(-1,0),'Helvetica-Bold',8.5),('TEXTCOLOR',(0,1),(0,-1),colors.HexColor('#1e7a3c')),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#d8d2c8')),('VALIGN',(0,0),(-1,-1),'TOP')]))
    shots=[x for r in R if r['g']==g and r['shot'] for x in r['shot'].split('|')]
    s+=[Paragraph(g,H2),t,Spacer(1,4)]
    if shots:s+=[grid(shots,4 if len(shots)>3 else 3,cap=[x.split('_',1)[1].rsplit('.',1)[0].replace('_',' ') for x in shots],maxh=48*mm)]
s+=[PageBreak(),Paragraph('Montagem animada: os 7 modelos dobrando',H2),img('/tmp/fold_evid.png',W,200*mm)] if os.path.exists('/tmp/fold_evid.png') else []
build('Henry Atelie - Relatorio de testes.pdf',s,'Henry Ateliê · Relatório de testes')
print('ok')
