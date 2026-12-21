# Dentro da tampa: Instagram, contato e QR code + nome da marca repetido.
# Complementa teste_impressao_interna.py. QR gerado localmente (sem rede);
# decodificado com cv2.QRCodeDetector a partir da vista de dentro da tampa.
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

def amostra(page, im, x, y):
    px, py = molde_para_pagina(page, x, y)
    axis = page['inner']['axis']
    px, py = (page['PW'] - px, py) if axis == 'x' else (px, page['PH'] - py)
    ix = min(im.width - 1, max(0, int(px / page['PW'] * im.width)))
    iy = min(im.height - 1, max(0, int(py / page['PH'] * im.height)))
    return im.getpixel((ix, iy))

def vista_interna(page, im, panel, place, W=320):
    r, w, h = panel['rect'], panel['w'], panel['h']
    H = max(40, int(W * h / w))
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

def escuros(im, caixa=(0, 0, 1, 1)):
    x0, y0, x1, y1 = caixa; n = 0
    for y in range(int(y0 * im.height), int(y1 * im.height)):
        for x in range(int(x0 * im.width), int(x1 * im.width)):
            r, g, b = im.getpixel((x, y))
            if r + g + b < 360: n += 1
    return n

def vermelhos(im):
    return sum(1 for r, g, b in im.getdata() if r > 150 and g < 90 and b < 90)

BASE = dict(cat='perfume', ins=False, tagOn=False, labOn=False, imp=False,
            prSplitA4=False, prMode='auto', prMar=3, innerPat='nenhum',
            innerTxt='', innerLogo=False, innerFlip='auto', innerAdjX=0, innerAdjY=0,
            innerIgOn=False, innerCtOn=False, innerQrOn=False, innerBrandOn=False,
            b1='Maison', b2='Henry')
CAIXA = dict(model='cartucho', dh=11.5, dw=5.8, dd=3.6, vol='50 ML')

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_function('window.__HA'); pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'):
        pg.click('#welcome [data-go=free]')

    def set_case(**kw):
        st = dict(BASE); st.update(CAIXA); st.update(kw)
        pg.evaluate("o=>__HA.set(o)", st); pg.wait_for_timeout(300)

    # desligado = idêntico por hash, mesmo com tudo novo ligado/mexido
    set_case(innerOn=False)
    h_off = [hashlib.sha256(x['img'].encode()).hexdigest()
             for x in pg.evaluate("__HA.homePages(true)")]
    set_case(innerOn=False, innerIgOn=True, innerIg='@x', innerCtOn=True,
             innerCt='123', innerQrOn=True, innerQr='https://exemplo.com',
             innerBrandOn=True, innerBrandMode='estampa', innerBrandColor='#ff0000')
    off2 = pg.evaluate("__HA.homePages(true)")
    ok('desligado: páginas idênticas (hash) mesmo com Instagram/QR/marca mexidos',
       [hashlib.sha256(x['img'].encode()).hexdigest() for x in off2] == h_off
       and all(x['inner'] is None for x in off2))

    # tampa: Instagram + contato + QR visíveis; QR decodifica da vista de dentro
    set_case(innerOn=True, innerMode='todas', innerAll='#f3e9d7', innerFrontOn=False,
             innerIgOn=True, innerIg='maisonhenry', innerCtOn=True,
             innerCt='WhatsApp (11) 99999-9999', innerQrOn=True,
             innerQr='https://instagram.com/maisonhenry', innerTopColor='#222222')
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    vista = vista_interna(pages[1], img_of(pages[1]), info['panels']['top'],
                          info['place'], W=640)
    dec = ''
    try:
        import cv2, numpy as np
        det = cv2.QRCodeDetector()
        dec, _, _ = det.detectAndDecode(
            cv2.cvtColor(np.array(vista), cv2.COLOR_RGB2BGR))
    except Exception as e:
        dec = f'sem cv2: {e}'
    ok('tampa interna: QR decodificável da vista de dentro (não espelhado)',
       dec == 'https://instagram.com/maisonhenry', (dec, info['qr']))
    ok('tampa interna: Instagram normalizado e sem avisos',
       info['ig'] == '@maisonhenry' and info['warn'] == []
       and escuros(vista, (0.2, 0.02, 0.8, 0.30)) > 200,
       (info['ig'], info['warn'], escuros(vista, (0.2, 0.02, 0.8, 0.30))))
    # quiet zone: faixa branca ao redor do QR (parte inferior da vista)
    # caixa dos módulos pretos do QR (metade inferior) e anel ao redor dela
    px = vista.load(); pts = [(x, y) for y in range(vista.height // 2, vista.height)
                              for x in range(vista.width)
                              if sum(px[x, y]) < 200]
    bx0, bx1 = min(x for x, y in pts), max(x for x, y in pts)
    by0, by1 = min(y for x, y in pts), max(y for x, y in pts)
    anel = [px[max(0, bx0 - 6), (by0 + by1) // 2], px[min(vista.width - 1, bx1 + 6), (by0 + by1) // 2],
            px[(bx0 + bx1) // 2, max(0, by0 - 6)], px[(bx0 + bx1) // 2, min(vista.height - 1, by1 + 6)]]
    ok('QR com margem de silêncio branca e módulos pretos (contraste alto)',
       all(min(c) > 240 for c in anel) and len(pts) > 2000, (anel, len(pts)))

    # texto não espelhado: contato "L" grande na tampa
    set_case(innerOn=True, innerMode='branco', innerCtOn=True, innerCt='L',
             innerCtSize=250, innerTopColor='#222222')
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    vista = vista_interna(pages[1], img_of(pages[1]), info['panels']['top'],
                          info['place'], W=320)
    esq_cima = escuros(vista, (0.35, 0.15, 0.5, 0.45))
    dir_cima = escuros(vista, (0.5, 0.15, 0.65, 0.45))
    dir_baixo = escuros(vista, (0.5, 0.55, 0.65, 0.9))
    ok('contato na tampa legível ao abrir (letra L não espelhada)',
       esq_cima > dir_cima * 2 and dir_baixo > dir_cima,
       (esq_cima, dir_cima, dir_baixo))

    # campo vazio ligado: aviso claro, sem QR vazio, sem quebrar
    set_case(innerOn=True, innerIgOn=True, innerIg='', innerCtOn=True, innerCt='',
             innerQrOn=True, innerQr='')
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    warn_dom = pg.evaluate("document.getElementById('innerWarn').textContent")
    ok('ligado com campo vazio: aviso claro e PDF continua em pares',
       len(pages) == 2 and info['qr'] is None and len(info['warn']) >= 3
       and 'vazio' in warn_dom, (info['warn'], warn_dom[:80]))
    set_case(innerOn=True, innerQrOn=True, innerQr='https://exemplo.com/' + 'a' * 400)
    info = pg.evaluate("__HA.inner()")
    ok('QR com link longo demais: aviso, sem quebrar',
       info['qr'] is None and any('longo demais' in w for w in info['warn']),
       info['warn'])

    # marca uma vez só nos lados escolhidos
    set_case(innerOn=True, innerMode='branco', innerBrandOn=True,
             innerBrandMode='uma', innerBrandColor='#e02020', innerBrandOp=100,
             innerBrFront=True, innerBrBack=False, innerBrLat=False,
             innerBrTop=False, innerBrBottom=False)
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    im_in = img_of(pages[1])
    verm = {k: vermelhos(vista_interna(pages[1], im_in, info['panels'][k],
                                       info['place'], W=200))
            for k in ('front', 'back', 'lat1', 'top')}
    ok('marca uma vez: só na frente interna escolhida',
       verm['front'] > 300 and verm['back'] < 20 and verm['lat1'] < 20
       and verm['top'] < 20, verm)

    # marca em estampa: várias repetições nos lados escolhidos
    set_case(innerOn=True, innerMode='branco', innerBrandOn=True,
             innerBrandMode='estampa', innerBrandColor='#e02020', innerBrandOp=100,
             innerBrFront=True, innerBrBack=True, innerBrLat=False,
             innerBrTop=True, innerBrBottom=True)
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    im_in = img_of(pages[1])
    vista_f = vista_interna(pages[1], im_in, info['panels']['front'],
                            info['place'], W=240)
    faixas = sum(1 for j in range(10)
                 if vermelhos(vista_f.crop((0, j * vista_f.height // 10,
                                            vista_f.width,
                                            (j + 1) * vista_f.height // 10))) > 30)
    verm_lat = vermelhos(vista_interna(pages[1], im_in, info['panels']['lat1'],
                                       info['place'], W=200))
    verm_top = vermelhos(vista_interna(pages[1], im_in, info['panels']['top'],
                                       info['place'], W=200))
    ok('marca em estampa: repete em várias faixas da frente/tampa, fora da lateral',
       faixas >= 6 and verm_top > 200 and verm_lat < 20,
       (faixas, verm_top, verm_lat))

    # fundo automático: tampa com QR também funciona
    set_case(model='automatico', rl=11.5, rw=5.8, rh=3.6, innerOn=True,
             innerMode='todas', innerAll='#f3e9d7', innerIgOn=True,
             innerIg='@maisonhenry', innerQrOn=True,
             innerQr='https://instagram.com/maisonhenry', innerBrandOn=True)
    pages = pg.evaluate("__HA.homePages(false)")
    info = pg.evaluate("__HA.inner()")
    ok('fundo automático: par fora/dentro com QR/marca, sem avisos',
       len(pages) == 2 and info['qr'] and info['warn'] == [],
       (len(pages), info['qr'], info['warn']))

    # salvar/recarregar + projeto antigo + saneamento
    set_case(innerOn=True, innerIgOn=True, innerIg='@maisonhenry', innerIgSize=150,
             innerCtOn=True, innerCt='WhatsApp 99999', innerQrOn=True,
             innerQr='https://instagram.com/maisonhenry', innerQrSize=130,
             innerBrandOn=True, innerBrandMode='uma', innerBrLat=False,
             innerBrandOp=80, innerBrandColor='#123456')
    pg.wait_for_timeout(600); pg.reload()
    pg.wait_for_function('window.__HA'); pg.wait_for_timeout(1200)
    st = pg.evaluate("""({ig:__HA.S.innerIg,igs:__HA.S.innerIgSize,ct:__HA.S.innerCt,
        qr:__HA.S.innerQr,qrs:__HA.S.innerQrSize,br:__HA.S.innerBrandOn,
        mode:__HA.S.innerBrandMode,lat:__HA.S.innerBrLat,op:__HA.S.innerBrandOp,
        cor:__HA.S.innerBrandColor})""")
    ok('salvar/recarregar preserva Instagram/contato/QR/marca',
       st == {'ig': '@maisonhenry', 'igs': 150, 'ct': 'WhatsApp 99999',
              'qr': 'https://instagram.com/maisonhenry', 'qrs': 130, 'br': True,
              'mode': 'uma', 'lat': False, 'op': 80, 'cor': '#123456'}, st)
    antigo = pg.evaluate("__HA.clean({model:'cartucho',dh:11.5})")
    limpo = pg.evaluate("""__HA.clean({model:'cartucho',innerQrSize:9999,
        innerBrandOp:-5,innerBrandColor:'vermelho',innerTopColor:'#00ff00'})""")
    ok('projeto antigo abre desligado; valores novos inválidos limitados',
       not antigo.get('innerIgOn') and not antigo.get('innerBrandOn')
       and limpo.get('innerQrSize') == 250 and limpo.get('innerBrandOp') == 5
       and 'innerBrandColor' not in limpo and limpo.get('innerTopColor') == '#00ff00',
       (antigo.get('innerIgOn'), limpo))

    # interface no celular
    pg.evaluate("""__HA.set({model:'cartucho',innerOn:true,innerIgOn:true,
        innerQrOn:true,innerBrandOn:true}); __HA.sg('imprimir')""")
    pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('innerIg').scrollIntoView({block:'center'})")
    pg.wait_for_timeout(300)
    ui = pg.evaluate("""({ig:!document.getElementById('innerIgBox').hidden,
        qr:!document.getElementById('innerQrBox').hidden,
        br:!document.getElementById('innerBrandBox').hidden,
        lados:['innerBrFront','innerBrBack','innerBrLat','innerBrTop','innerBrBottom']
          .every(id=>!!document.getElementById(id)),
        overflow:document.documentElement.scrollWidth>innerWidth+1})""")
    ok('interface 390px: controles da tampa/marca visíveis, sem rolagem horizontal',
       ui['ig'] and ui['qr'] and ui['br'] and ui['lados'] and not ui['overflow'], ui)
    ok('sem erros de JavaScript', not errs, errs[:3])
    b.close()

fail = [n for n, c in R if not c]
print(f'{len(R) - len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
