# Rótulos das páginas do PDF de casa: cada página diz se é a do molde (imprimir em
# casa e montar) ou a arte limpa opcional (sem linhas). Vale para o caso margem 0,
# para o molde dividido em 2 A4 (4 páginas) e não vaza para a gráfica (vetor).
import base64, os, re
from playwright.sync_api import sync_playwright

URL = os.environ.get('HA_URL', 'http://localhost:8765/atelie.html?ha-test=1')
EVID = os.environ.get('HA_EVID', '')
R = []
def ok(n, c, i=''):
    R.append((n, bool(c)))
    print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

def pdf_boxes(b64):
    data = base64.b64decode(b64)
    boxes = []
    for m in re.finditer(rb'/MediaBox \[([\d.]+) ([^ ]+) ([\d.]+) ([\d.]+)\]', data):
        x0, y0, x1, y1 = (float(v) for v in m.groups())
        boxes.append((round((x1 - x0) * 25.4 / 72, 1), round((y1 - y0) * 25.4 / 72, 1)))
    return data, boxes

def set_case(pg, **extra):
    st = dict(model='cartucho', cat='perfume', mInt=True, pT=.4, ins=False,
              tagOn=False, labOn=False, imp=False, prMode='auto', prSplitA4=False,
              vText=False)
    st.update(extra)
    pg.evaluate("o=>__HA.set(o)", st)
    pg.wait_for_timeout(250)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1300, 'height': 1000})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.wait_for_function('window.__HA')
    pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'):
        pg.click('#welcome [data-go=free]')

    # --- caso exato: 11,5 × 5,8 × 3,6 cm, A4 paisagem, margem 0 ---
    set_case(pg, dh=11.5, dw=5.8, dd=3.6, prMar=0)
    hp = pg.evaluate("__HA.homePages(true).map(p=>({PW:p.PW,PH:p.PH,label:p.label}))")
    ok('caso margem 0: 2 páginas A4 paisagem 297×210',
       len(hp) == 2 and all((x['PW'], x['PH']) == (297, 210) for x in hp), hp)
    ok('caso margem 0: página 1 é o molde para imprimir em casa',
       hp[0]['label'] and hp[0]['label']['kind'] == 'molde'
       and 'IMPRIMA ESTA PÁGINA EM CASA' in hp[0]['label']['text'], hp[0]['label'])
    ok('caso margem 0: página 2 é a arte limpa opcional',
       hp[1]['label'] and hp[1]['label']['kind'] == 'arte'
       and 'ARTE LIMPA' in hp[1]['label']['text'], hp[1]['label'])
    ok('caso margem 0: rótulo em faixa livre (sem cobrir o molde)',
       all(x['label'] and 'sem-faixa' not in x['label']['strip'] for x in hp),
       [x['label']['strip'] for x in hp])
    data, boxes = pdf_boxes(pg.evaluate("__HA.pdfHome(true)"))
    ok('caso margem 0: PDF de casa com 2 páginas 297×210 mm',
       boxes == [(297.0, 210.0), (297.0, 210.0)], boxes)
    if EVID:
        os.makedirs(EVID, exist_ok=True)
        open(os.path.join(EVID, 'caso-11-5x5-8x3-6-margem0.pdf'), 'wb').write(data)
        imgs = pg.evaluate("__HA.homePages(true).map(p=>p.img)")
        for i, im in enumerate(imgs, 1):
            open(os.path.join(EVID, f'caso-margem0-pagina{i}.jpg'), 'wb').write(
                base64.b64decode(im.split(',', 1)[1]))

    # --- molde dividido 100 ml: 4 páginas rotuladas, Parte 1/2 mantidas ---
    set_case(pg, dh=13.5, dw=7.0, dd=4.2, prMar=5, prSplitA4=True)
    hp = pg.evaluate("__HA.homePages(true).map(p=>({PW:p.PW,PH:p.PH,part:p.split&&p.split.part,label:p.label}))")
    ok('dividido: 4 páginas A4 (molde 1/2 + arte 1/2)',
       len(hp) == 4 and all((x['PW'], x['PH']) == (297, 210) for x in hp), hp)
    ok('dividido: ordem molde, molde, arte, arte com Parte 1 de 2 / 2 de 2',
       [x['label']['kind'] for x in hp] == ['molde', 'molde', 'arte', 'arte']
       and [x['part'] for x in hp] == [1, 2, 1, 2]
       and 'Parte 1 de 2' in hp[0]['label']['text']
       and 'Parte 2 de 2' in hp[3]['label']['text'],
       [x['label']['text'] for x in hp])
    if EVID:
        data, boxes = pdf_boxes(pg.evaluate("__HA.pdfHome(true)"))
        open(os.path.join(EVID, 'dividido-100ml-4-paginas.pdf'), 'wb').write(data)
        imgs = pg.evaluate("__HA.homePages(true).map(p=>p.img)")
        for i, im in enumerate(imgs, 1):
            open(os.path.join(EVID, f'dividido-pagina{i}.jpg'), 'wb').write(
                base64.b64decode(im.split(',', 1)[1]))

    # --- gráfica (vetor) não ganha rótulo de PDF de casa ---
    set_case(pg, dh=11.5, dw=5.8, dd=3.6, prMar=0)
    vec = pg.evaluate("__HA.vec().map(p=>p.label)")
    ok('gráfica/vetor: nenhum rótulo de casa nas páginas', all(v is None for v in vec), vec)

    ok('sem erros de página', not errs, errs[:3])
    b.close()

falhas = [n for n, c in R if not c]
print(f"\n{len(R) - len(falhas)}/{len(R)} passaram")
raise SystemExit(1 if falhas else 0)
