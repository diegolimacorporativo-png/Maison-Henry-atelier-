# Impressão por dentro da caixa (frente e verso casados, só PDF de casa).
# Cartucho, fundo automático e topo inclinado; compatível com molde dividido
# em 2 A4 e várias por folha. Desligado = páginas idênticas às de hoje.
import base64, hashlib, io, os
from PIL import Image
from playwright.sync_api import sync_playwright

URL = os.environ.get('HA_URL', 'http://localhost:8765/atelie.html?ha-test=1')
R = []
def ok(n, c, i=''):
    R.append((n, bool(c)))
    print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

def img_of(page):
    return Image.open(io.BytesIO(base64.b64decode(page['img'].split(',', 1)[1]))).convert('RGB')

def molde_para_pagina(page, x, y):
    cut = page['cut']; cx, cy = (cut[0] + cut[2]) / 2, (cut[1] + cut[3]) / 2
    if page['rot']:
        return page['PW'] / 2 - (y - cy), page['PH'] / 2 + (x - cx)
    return page['PW'] / 2 + (x - cx), page['PH'] / 2 + (y - cy)

def espelho(page, px, py):
    axis = page['inner']['axis']
    return (page['PW'] - px, py) if axis == 'x' else (px, page['PH'] - py)

def amostra(page, im, x, y):
    """cor na página interna impressa atrás do ponto (x,y) do molde"""
    px, py = espelho(page, *molde_para_pagina(page, x, y))
    ix = min(im.width - 1, max(0, int(px / page['PW'] * im.width)))
    iy = min(im.height - 1, max(0, int(py / page['PH'] * im.height)))
    return im.getpixel((ix, iy))

def perto(rgb, hexcor, tol=28):
    alvo = tuple(int(hexcor[i:i + 2], 16) for i in (1, 3, 5))
    return all(abs(a - b) <= tol for a, b in zip(rgb, alvo))

def centro(ret):
    return (ret[0] + ret[2]) / 2, (ret[1] + ret[3]) / 2

def vista_interna(page, im, panel, place):
    """reconstrói o painel como se vê de dentro da caixa (u→direita, v→baixo),
    a partir da página interna impressa: desfaz a virada da folha e a reflexão
    do painel. Se a frase/logo estiverem legíveis, aparecem certos aqui."""
    r, w, h = panel['rect'], panel['w'], panel['h']
    W, H = 160, max(40, int(160 * h / w))
    out = Image.new('RGB', (W, H), 'white')
    for j in range(H):
        for i in range(W):
            u, v = (i + .5) / W * w, (j + .5) / H * h
            if panel['kind'] == 'cartucho-top':
                x, y = r[2] - v, r[3] - u
            elif panel['kind'] == 'cartucho':
                x, y = r[0] + v, r[1] + u
            else:
                x, y = r[2] - u, r[1] + v
            out.putpixel((i, j), amostra(page, im, x + place['x'], y + place['y']))
    return out

def escuros(im, caixa):
    x0, y0, x1, y1 = caixa
    n = 0
    for y in range(int(y0 * im.height), int(y1 * im.height)):
        for x in range(int(x0 * im.width), int(x1 * im.width)):
            r, g, b = im.getpixel((x, y))
            if r + g + b < 360:
                n += 1
    return n

BASE = dict(cat='perfume', ins=False, tagOn=False, labOn=False, imp=False,
            prSplitA4=False, prMode='auto', prMar=3, innerPat='nenhum',
            innerTxt='', innerLogo=False, innerFlip='auto',
            innerAdjX=0, innerAdjY=0)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.wait_for_function('window.__HA')
    pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'):
        pg.click('#welcome [data-go=free]')

    def set_case(**kw):
        st = dict(BASE); st.update(kw)
        pg.evaluate("o=>__HA.set(o)", st)
        pg.wait_for_timeout(300)

    # --- desligado = páginas idênticas (mesmo mexendo nas opções internas) ---
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=False)
    off = pg.evaluate("__HA.homePages(true)")
    h_off = [hashlib.sha256(x['img'].encode()).hexdigest() for x in off]
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=False,
             innerMode='partes', innerCFront='#ff0000', innerTxt='Teste',
             innerLogo=True, innerPat='pontos', innerAdjX=2)
    off2 = pg.evaluate("__HA.homePages(true)")
    ok('desligado: páginas idênticas mesmo com opções internas mexidas',
       [hashlib.sha256(x['img'].encode()).hexdigest() for x in off2] == h_off
       and all(x['inner'] is None for x in off2), [x['title'] for x in off2])
    vec_off = pg.evaluate("__HA.print.vec()")

    # --- cartucho ligado: par fora/dentro, cores por parte atrás do painel ---
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=True,
             innerMode='partes', innerCFront='#f6d8a8', innerCBack='#cfe3c0',
             innerCLat='#bcd3ea', innerCTop='#f2b8c6', innerCBottom='#d9c7ea')
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    ok('cartucho ligado: 2 páginas casadas (fora, dentro), mesmo tamanho',
       len(pages) == 2 and pages[0]['inner']['inner'] is False
       and pages[1]['inner']['inner'] is True
       and pages[0]['PW'] == pages[1]['PW'] and pages[0]['PH'] == pages[1]['PH']
       and 'FORA' in pages[0]['title'] and 'DENTRO DA CAIXA' in pages[1]['title']
       and 'borda longa' in pages[1]['title'],
       [(x['PW'], x['PH'], x['title']) for x in pages])
    im_in = img_of(pages[1])
    esperado = {'front': '#f6d8a8', 'back': '#cfe3c0', 'lat1': '#bcd3ea',
                'lat2': '#bcd3ea', 'top': '#f2b8c6', 'bottom': '#d9c7ea'}
    cores = {}
    for nome, cor in esperado.items():
        x, y = centro(info['panels'][nome]['rect'])
        cores[nome] = amostra(pages[1], im_in, x, y)
    ok('cartucho: cada painel interno cai atrás do externo, com a sua cor',
       all(perto(cores[n], c) for n, c in esperado.items()), cores)
    cola = info['glue'][0]
    ok('cartucho: aba de cola sem tinta por dentro',
       perto(amostra(pages[1], im_in, cola[0], cola[1]), '#ffffff', 12),
       amostra(pages[1], im_in, cola[0], cola[1]))
    ok('gráfica (vetor) sem página interna mesmo com a opção ligada',
       pg.evaluate("__HA.print.vec()") == vec_off)
    art = pg.evaluate("__HA.homePages(true)")
    ok('cartucho com arte: pares casados também na página de arte (4 páginas)',
       len(art) == 4 and [x['inner']['inner'] for x in art] == [False, True, False, True],
       [x['title'] for x in art])

    # --- caso exato do Diego: 11,5 × 5,8 × 3,6 cm, margem 0, continua no A4 ---
    # (base nova: margem menor desde 0 mm + rótulos do PDF de casa; com dentro
    # ligado, cada página ganha a irmã casada sem sair do A4 paisagem)
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', prMar=0,
             innerOn=True, innerMode='todas', innerAll='#f3e9d7',
             innerTxt='Obrigado', innerTxtPanel='tampa')
    pages = pg.evaluate("__HA.homePages(true)")
    cortes = [(round(x['cut'][2] - x['cut'][0], 1), round(x['cut'][3] - x['cut'][1], 1))
              if x['cut'] else None for x in pages]
    ok('A4 margem 0 (11,5×5,8×3,6): molde 217×204 no A4 paisagem, dentro casado e rótulos',
       len(pages) == 4
       and all((x['PW'], x['PH']) == (297, 210) for x in pages)
       and all(x['name'] == 'A4 paisagem' for x in pages)
       and [x['label'] and x['label']['kind'] for x in pages]
           == ['molde', 'dentro', 'arte', 'dentro']
       and 'IMPRIMA ESTA PÁGINA EM CASA' in pages[0]['label']['text']
       and 'DENTRO DA CAIXA' in pages[1]['label']['text']
       and 'ARTE LIMPA' in pages[2]['label']['text']
       and all(c and abs(c[0] - 217) < 1.5 and abs(c[1] - 204) < 1.5 for c in cortes),
       ([(x['PW'], x['PH'], x['name'], x['label'] and x['label']['kind']) for x in pages], cortes))

    # --- só frase: legível de dentro (letra L não espelhada), fundo branco ---
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=True,
             innerMode='branco', innerTxt='L', innerTxtPanel='tampa',
             innerTxtSize=250, innerTxtColor='#222222', innerLogo=False)
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    vista = vista_interna(pages[1], img_of(pages[1]), info['panels']['top'], info['place'])
    esq_cima = escuros(vista, (0.25, 0.15, 0.5, 0.45))
    dir_cima = escuros(vista, (0.5, 0.15, 0.75, 0.45))
    dir_baixo = escuros(vista, (0.5, 0.6, 0.75, 0.9))
    ok('só frase: letra L legível ao abrir (não espelhada) e fundo branco',
       esq_cima > dir_cima * 2 and dir_baixo > dir_cima
       and perto(vista.getpixel((4, 4)), '#ffffff', 12),
       (esq_cima, dir_cima, dir_baixo))

    # --- só logo: logo enviado legível de dentro, sem frase ---
    pg.evaluate("""async () => { const cv=document.createElement('canvas');
      cv.width=400; cv.height=200; const c=cv.getContext('2d');
      c.fillStyle='#e02020'; c.fillRect(0,0,200,200);
      c.fillStyle='#2020e0'; c.fillRect(200,0,200,200);
      Object.assign(__HA.S,{logo:cv.toDataURL('image/png'),iconOverLogo:false,lgTint:false,
        lgCropL:0,lgCropR:0,lgCropT:0,lgCropB:0,lgX:0,lgY:0,lgRot:0,lgOp:100});
      await new Promise(r=>loadLogo(__HA.S.logo,r)); }""")
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=True,
             innerMode='branco', innerTxt='', innerLogo=True,
             innerLogoPanel='frente', innerLogoSize=100, innerLogoOp=100)
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    vista = vista_interna(pages[1], img_of(pages[1]), info['panels']['front'], info['place'])
    esq = vista.getpixel((int(vista.width * .40), vista.height // 2))
    dir_ = vista.getpixel((int(vista.width * .60), vista.height // 2))
    ok('só logo: metade vermelha à esquerda e azul à direita de dentro (não espelhado)',
       esq[0] > 150 and esq[2] < 110 and dir_[2] > 150 and dir_[0] < 110, (esq, dir_))
    pg.evaluate("__HA.S.logo=''; loadLogo('',()=>{})")

    # --- fundo automático e topo inclinado: pares + cola sem tinta ---
    for model in ('automatico', 'auto_inclinada'):
        set_case(model=model, rl=11.5, rw=5.8, rh=3.6, vol='50 ML', innerOn=True,
                 innerMode='partes', innerCFront='#f6d8a8', innerCBack='#cfe3c0',
                 innerCLat='#bcd3ea', innerCTop='#f2b8c6', innerCBottom='#d9c7ea',
                 innerTxt='Obrigado', innerTxtPanel='tampa')
        pages = pg.evaluate("__HA.homePages(false)")
        info = pg.evaluate("__HA.inner()")
        im_in = img_of(pages[1]) if len(pages) > 1 else None
        cores = {}
        if im_in:
            for nome in ('front', 'back', 'lat1', 'top'):
                x, y = centro(info['panels'][nome]['rect'])
                # centro da tampa tem a frase: amostra deslocada
                if nome == 'top':
                    x = info['panels'][nome]['rect'][0] + 4
                cores[nome] = amostra(pages[1], im_in, x + info['place']['x'],
                                      y + info['place']['y'])
        cola_ok = im_in and all(
            perto(amostra(pages[1], im_in, gx + info['place']['x'],
                          gy + info['place']['y']), '#ffffff', 14)
            for gx, gy in info['glue'])
        ok(f'{model}: par fora/dentro, cores atrás dos painéis, cola sem tinta',
           len(pages) == 2 and pages[1]['inner']['inner'] is True
           and perto(cores.get('front', (0, 0, 0)), '#f6d8a8')
           and perto(cores.get('back', (0, 0, 0)), '#cfe3c0')
           and perto(cores.get('lat1', (0, 0, 0)), '#bcd3ea')
           and perto(cores.get('top', (0, 0, 0)), '#f2b8c6') and cola_ok,
           (cores, cola_ok, [x['title'] for x in pages]))

    # --- dividido em 2 A4 + dentro: 4 páginas casadas ---
    set_case(model='cartucho', dh=13.5, dw=7.0, dd=4.2, vol='100 ML',
             prSplitA4=True, innerOn=True, innerMode='todas',
             innerAll='#f3e9d7', innerTxt='Obrigado', innerTxtPanel='tampa')
    pages = pg.evaluate("__HA.homePages(false)")
    ok('dividido + dentro: Parte 1 fora/dentro, Parte 2 fora/dentro (4 páginas A4)',
       len(pages) == 4
       and [(x['split']['part'], x['inner']['inner']) for x in pages]
           == [(1, False), (1, True), (2, False), (2, True)]
       and all((x['PW'], x['PH']) == (297, 210) for x in pages),
       [(x['title'], x['PW'], x['PH']) for x in pages])

    # --- várias por folha + dentro: folha interna espelhada ---
    set_case(model='cartucho', dh=6.0, dw=4.0, dd=2.0, vol='30 ML', imp=True,
             impPaper='A4', impMode='auto', impGap=2, innerOn=True,
             innerMode='todas', innerAll='#f2b8c6', innerFrontOn=False)
    pages = pg.evaluate("__HA.homePages(false)")
    im_in = img_of(pages[1]) if len(pages) > 1 else None
    rosa = 0
    if im_in:
        px = im_in.resize((210, 297))
        rosa = sum(1 for rgb in px.getdata() if perto(rgb, '#f2b8c6', 30))
    ok('várias por folha + dentro: 2 folhas A4, interna com a cor de dentro',
       len(pages) == 2 and pages[1]['inner']['inner'] is True and rosa > 800
       and '2 por folha' in pages[0]['title'],
       (len(pages), rosa, [x['title'] for x in pages]))

    # --- modelo sem suporte: aviso claro, sem página interna, sem quebrar ---
    set_case(model='rigida', rl=12, rw=8.5, rh=5, innerOn=True)
    pages = pg.evaluate("__HA.homePages(false)")
    ui = pg.evaluate("""({msg:document.getElementById('innerMsg').textContent,
        disabled:document.getElementById('innerOn').disabled,
        opts:document.getElementById('innerOpts').hidden})""")
    ok('rígida: aviso claro, opção desativada e nenhuma página interna',
       all(x['inner'] is None for x in pages) and ui['disabled'] and ui['opts']
       and 'ainda não está disponível' in ui['msg'], ui)

    # --- salvar / recarregar preserva; projeto antigo abre desligado ---
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=True,
             innerMode='partes', innerCFront='#123456', innerTxt='Volte sempre',
             innerTxtPanel='frente', innerTxtSize=140, innerLogo=True,
             innerAdjX=1.5, innerAdjY=-1)
    pg.wait_for_timeout(600)
    pg.reload()
    pg.wait_for_function('window.__HA')
    pg.wait_for_timeout(1200)
    st = pg.evaluate("""({on:__HA.S.innerOn,mode:__HA.S.innerMode,front:__HA.S.innerCFront,
        txt:__HA.S.innerTxt,panel:__HA.S.innerTxtPanel,size:__HA.S.innerTxtSize,
        logo:__HA.S.innerLogo,ax:__HA.S.innerAdjX,ay:__HA.S.innerAdjY})""")
    ok('salvar/recarregar preserva as opções de dentro da caixa',
       st == {'on': True, 'mode': 'partes', 'front': '#123456',
              'txt': 'Volte sempre', 'panel': 'frente', 'size': 140,
              'logo': True, 'ax': 1.5, 'ay': -1}, st)
    antigo = pg.evaluate("__HA.clean({model:'cartucho',dh:11.5})")
    limpo = pg.evaluate("__HA.clean({model:'cartucho',innerOn:true,innerAdjX:99,innerAll:'vermelho'})")
    ok('projeto antigo abre desligado; valores inválidos são limitados',
       not antigo.get('innerOn') and limpo.get('innerAdjX') == 3
       and 'innerAll' not in limpo, (antigo.get('innerOn'), limpo))

    # --- borda curta + ajuste fino + berço depois dos pares ---
    set_case(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML', innerOn=True,
             innerFlip='curta', innerAdjX=2, innerAdjY=-1.5, ins=True)
    pages = pg.evaluate("__HA.homePages(false)")
    ok('borda curta: título e eixo trocam; berço sai depois do par',
       len(pages) == 3 and 'borda curta' in pages[1]['title']
       and pages[1]['inner']['axis'] == 'x'
       and 'BERÇO' in pages[2]['title'],
       [(x['title'], x['inner'] and x['inner']['axis']) for x in pages])

    # --- interface no celular: bloco visível no passo Imprimir ---
    pg.evaluate("__HA.set({model:'cartucho',innerOn:true,innerFlip:'auto',ins:false}); __HA.sg('imprimir')")
    pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('innerCard').scrollIntoView()")
    pg.wait_for_timeout(300)
    vis = pg.evaluate("""({card:!document.getElementById('innerCard').hidden,
        opts:!document.getElementById('innerOpts').hidden,
        msg:document.getElementById('innerMsg').textContent})""")
    ok('interface: bloco “Dentro da caixa” visível com controles e explicação',
       vis['card'] and vis['opts'] and 'borda longa' in vis['msg'], vis['msg'][:90])

    ok('sem erros de JavaScript', not errs, errs[:3])
    b.close()

fail = [n for n, c in R if not c]
print(f'{len(R) - len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
