# Estúdio de Rótulos: folha A4 cheia automática (grade, PDF em tamanho real)
import re
from playwright.sync_api import sync_playwright

URL = 'http://localhost:8765/estudio-rotulos.html'
R = []

def ok(n, c, i=''):
    R.append((n, bool(c)))
    print(('PASSOU ' if c else 'FALHOU ') + n + ((' — ' + str(i)) if i != '' else ''))

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=3,
                    accept_downloads=True)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.wait_for_timeout(600)

    # Caso da captura: 50 x 70 mm, encaixe misto Seguro -> 11 cópias (2 colunas em pé x3 + 1 deitada x5)
    title = pg.inner_text('#sheetTitle')
    info = pg.inner_text('#sheetInfo')
    cells = pg.eval_on_selector_all('#sheetPreview rect', 'els => els.length')
    ok('50x70 Seguro mostra 11 cópias na folha A4', '11 cópias' in title, title)
    ok('info explica encaixe misto em tamanho real', '2 colunas em pé × 3' in info and '1 coluna deitada × 5' in info and 'tamanho real' in info, info)
    ok('prévia da folha tem 11 células + fundo', cells == 12, cells)

    # PDF da folha: A4 em pé (595.28 x 841.89 pt), 1 página, imagem 300 dpi
    with pg.expect_download() as dl:
        pg.click('#sheetPdf')
    path = dl.value.path()
    data = open(path, 'rb').read()
    m = re.search(rb'/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]', data)
    wpt, hpt = float(m.group(1)), float(m.group(2))
    ok('PDF é A4 em pé em tamanho real (210x297 mm)',
       abs(wpt - 595.28) < 1 and abs(hpt - 841.89) < 1, (wpt, hpt))
    ok('PDF tem 1 página', len(re.findall(rb'/Type /Page[^s]', data)) == 1 and b'/Count 1' in data)
    ok('nome do PDF diz 11 cópias', '11-copias' in dl.value.suggested_filename,
       dl.value.suggested_filename)
    ok('PDF não é vazio (folha renderizada 300 dpi)', len(data) > 20000, len(data))

    # SVG da folha: 10 imagens de rótulo, folha 210x297 mm
    with pg.expect_download() as dl:
        pg.click('#sheetSvg')
    svg = open(dl.value.path(), encoding='utf-8').read()
    ok('SVG da folha tem 11 cópias', svg.count('<image') == 11, svg.count('<image'))
    ok('SVG da folha é 210x297 mm', 'width="210mm"' in svg and 'height="297mm"' in svg)

    # Modo Máximo: 50x70 -> 14 cópias, com aviso de corte apertado
    pg.select_option('#sheetMode', 'max'); pg.wait_for_timeout(200)
    t, i = pg.inner_text('#sheetTitle'), pg.inner_text('#sheetInfo')
    ok('50x70 Máximo mostra 14 cópias', '14 cópias' in t, t)
    ok('Máximo avisa corte apertado', 'corte apertado' in i, i)
    pg.select_option('#sheetMode', 'safe'); pg.wait_for_timeout(200)

    # Outros tamanhos: pequeno, redondo, grande que só cabe 1, maior que A4
    def set_size(w, h, shape=None):
        pg.fill('#w', str(w)); pg.fill('#h', str(h))
        if shape:
            pg.select_option('#shape', shape)
        pg.click('#applySize'); pg.wait_for_timeout(200)
        return pg.inner_text('#sheetTitle'), pg.inner_text('#sheetInfo')

    t, i = set_size(30, 30)
    ok('30x30 rende 40 cópias', '40 cópias' in t, t)
    t, i = set_size(50, 50, 'circle')
    ok('redondo 50x50 rende 15 cópias', '15 cópias' in t, t)
    t, i = set_size(250, 100, 'rect')
    ok('250x100 cabe 1 cópia girada', '1 cópia' in t, t)
    t, i = set_size(300, 300)
    ok('300x300 avisa que não cabe no A4', 'não cabe' in i, i)

    # Export de 1 rótulo continua existindo
    ok('SVG/PNG de 1 rótulo preservados',
       pg.is_visible('#svgExport') and pg.is_visible('#pngExport'))
    ok('sem erros de página', not errs, errs)
    b.close()

falhas = [n for n, c in R if not c]
print(f'\n{len(R) - len(falhas)}/{len(R)} passaram')
raise SystemExit(1 if falhas else 0)
