# Molde dividido em 2 folhas A4 (impressão caseira/prova) — Cartucho, Fundo automático
# e Topo inclinado. Gráfica/SVG/DXF continuam inteiros em A3 com a opção ligada.
import base64, io, os, re, urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright

URL = os.environ.get('HA_URL', 'http://localhost:8765/atelie.html?ha-test=1')
R = []
def ok(n, c, i=''):
    R.append((n, bool(c)))
    print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

# jsPDF/opentype vêm de CDN no site; baixa via Python (respeita proxy do ambiente)
# e serve por interceptação, para o teste não depender do Chromium alcançar o CDN.
LIBS = {}
for nome, urls in {
    'jspdf': ['https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js',
              'https://cdn.jsdelivr.net/npm/jspdf@2.5.1/dist/jspdf.umd.min.js'],
    'opentype': ['https://cdnjs.cloudflare.com/ajax/libs/opentype.js/1.3.4/opentype.min.js',
                 'https://cdn.jsdelivr.net/npm/opentype.js@1.3.4/dist/opentype.min.js'],
}.items():
    for u in urls:
        try:
            LIBS[nome] = urllib.request.urlopen(u, timeout=20).read()
            break
        except Exception:
            pass

def pdf_pages(b64):
    data = base64.b64decode(b64)
    boxes = []
    for m in re.finditer(rb'/MediaBox \[([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)\]', data):
        x0, y0, x1, y1 = (float(v) for v in m.groups())
        boxes.append((round((x1 - x0) * 25.4 / 72, 1), round((y1 - y0) * 25.4 / 72, 1)))
    return data, boxes

def set_case(pg, model, h, w, d, split=True, **extra):
    st = dict(model=model, dh=h, dw=w, dd=d, rl=h, rw=w, rh=d, mInt=True, pT=.4,
              ins=False, tagOn=False, labOn=False, imp=False, prMode='auto',
              prMar=5, prSplitA4=split, vText=False)
    st.update(extra)
    pg.evaluate("o=>__HA.set(o)", st)
    pg.wait_for_timeout(250)

# molde aberto (linha de corte, mm) medido no navegador, com compensação de papel
# mInt (+0,4 mm por medida): confere as fórmulas do diagnóstico nos 5 casos
CASOS = [
    ('perfume 100 ml', 13.5, 7.0, 4.2, {'cartucho': (250.2, 240.6), 'automatico': (240.6, 233.0), 'auto_inclinada': (240.6, 236.9)}),
    ('vela média', 7.5, 7.5, 7.5, {'cartucho': (256.2, 316.6), 'automatico': (316.6, 222.5), 'auto_inclinada': (316.6, 227.8)}),
    ('vela grande', 8.5, 8.0, 8.0, {'cartucho': (276.2, 336.6), 'automatico': (336.6, 240.0), 'auto_inclinada': (336.6, 246.7)}),
    ('body splash 200 ml', 17.0, 6.2, 3.8, {'cartucho': (277.2, 216.6), 'automatico': (216.6, 260.6), 'auto_inclinada': (216.6, 262.4)}),
    ('body splash 260 ml', 19.0, 6.8, 4.2, {'cartucho': (305.2, 236.6), 'automatico': (236.6, 288.0), 'auto_inclinada': (236.6, 291.9)}),
]

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1300, 'height': 1000})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if 'jspdf' in LIBS:
        pg.route('**/jspdf.umd.min.js', lambda r: r.fulfill(body=LIBS['jspdf'], content_type='application/javascript'))
    if 'opentype' in LIBS:
        pg.route('**/opentype.min.js', lambda r: r.fulfill(body=LIBS['opentype'], content_type='application/javascript'))
    pg.goto(URL)
    pg.wait_for_function('window.__HA')
    pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'):
        pg.click('#welcome [data-go=free]')

    # --- números das fórmulas nos 5 casos × 3 modelos ---
    for nome, h, w, d, esp in CASOS:
        for model, (ew, eh) in esp.items():
            set_case(pg, model, h, w, d, split=False)
            sp = pg.evaluate("__HA.split()")
            cw = sp['wholeCut'][2] - sp['wholeCut'][0]
            ch = sp['wholeCut'][3] - sp['wholeCut'][1]
            ok(f'{nome} · {model}: molde aberto {cw:.1f} × {ch:.1f} mm (fórmula {ew} × {eh})',
               abs(cw - ew) < .15 and abs(ch - eh) < .15)

    # --- os 3 modelos divididos ---
    for model, h, w, d, dobra in [('cartucho', 13.5, 7.0, 4.2, 'dobra frente|lateral'),
                                  ('automatico', 7.5, 7.5, 7.5, 'dobra lateral|costas'),
                                  ('auto_inclinada', 8.5, 8.0, 8.0, 'dobra lateral|costas')]:
        set_case(pg, model, h, w, d, split=True,
                 base='#7a1f2b', lab='#7a1f2b', frame='sem', bd='nenhum',
                 bgStyle='liso', two=False, marble=False)
        sp = pg.evaluate("__HA.split()")
        ok(f'{model}: divide com corte na {dobra} e aba de 12 mm',
           sp['ok'] and sp['seam'] == dobra and sp['tab'] == 12, sp.get('reason', '')[:90])
        ok(f'{model}: cada metade (com aba) cabe em A4 com margem e régua de 5 cm',
           all(L['name'].startswith('A4') and L['fits'] and L['hdr'] for L in sp['layouts']),
           [(round(L['content']['w'], 1), round(L['content']['h'], 1), L['name'], L['rot']) for L in sp['layouts']])
        ui = pg.evaluate("({hidden:document.getElementById('prSplitBox').hidden,"
                         "msg:document.getElementById('prSplitMsg').textContent})")
        ok(f'{model}: opção visível e mensagem explica emenda A com A + gráfica inteira',
           not ui['hidden'] and 'A com A' in ui['msg'] and 'gráfica' in ui['msg'], ui['msg'][:90])
        ok(f'{model}: rótulos inequívocos (aba “cole aqui”, faixa rosa “encaixe aqui”)',
           '“cole aqui”' in ui['msg'] and '“encaixe aqui”' in ui['msg'], ui['msg'][:110])
        hp = pg.evaluate("__HA.homePages(false).map(p=>({PW:p.PW,PH:p.PH,part:p.split&&p.split.part}))")
        ok(f'{model}: PDF de casa = 2 páginas A4 (Parte 1 e Parte 2)',
           hp == [{'PW': 297, 'PH': 210, 'part': 1}, {'PW': 297, 'PH': 210, 'part': 2}], hp)
        if 'jspdf' in LIBS:
            _, boxes = pdf_pages(pg.evaluate("__HA.pdfHome(false)"))
            ok(f'{model}: arquivo PDF com 2 páginas A4 em tamanho real (297 × 210 mm)',
               boxes == [(297.0, 210.0), (297.0, 210.0)], boxes)
        # vetor da prova: nenhum segmento fora da região da metade (não cruza a emenda)
        pv = pg.evaluate("__HA.provaVec()")
        fora = 0
        for pagina in pv:
            cut, rot, PW, PH = pagina['cut'], pagina['rot'], pagina['PW'], pagina['PH']
            cx, cy = (cut[0] + cut[2]) / 2, (cut[1] + cut[3]) / 2
            for k in ('cut', 'fold', 'glue'):
                for pl in pagina['vec'][k]:
                    for q in pl:
                        dx, dy = q[0] - PW / 2, q[1] - PH / 2
                        x, y = (cx + dy, cy - dx) if rot else (cx + dx, cy + dy)
                        a = x if sp['axis'] == 'x' else y
                        o = y if sp['axis'] == 'x' else x
                        dentro = a >= sp['at'] - .05 if pagina['split']['part'] == 2 else \
                            (a <= sp['at'] + .05 or (a <= sp['at'] + 12.05 and sp['s0'] - .05 <= o <= sp['s1'] + .05))
                        fora += 0 if dentro else 1
        ok(f'{model}: vetor da prova recortado por metade, nada cruza a emenda',
           len(pv) == 2 and fora == 0, f'{fora} pontos fora')
        # arte contínua sobre a aba: páginas de arte, mesmos pontos do desenho nas 2 metades
        imgs = pg.evaluate("__HA.homePages(true).map(p=>p.img)")
        ok(f'{model}: com arte são 4 páginas (molde 1/2 + arte 1/2)', len(imgs) == 4, len(imgs))
        if len(imgs) == 4:
            difs = []
            for idx, part in ((2, 1), (3, 2)):
                im = Image.open(io.BytesIO(base64.b64decode(imgs[idx].split(',', 1)[1]))).convert('RGB')
                cut = sp['parts'][part - 1]['cut']
                cx, cy = (cut[0] + cut[2]) / 2, (cut[1] + cut[3]) / 2
                rot = sp['layouts'][part - 1]['rot']
                pts = []
                for da in (3, 6, 9):
                    for fo in (.2, .35, .65, .8):
                        a, o = sp['at'] + da, sp['s0'] + (sp['s1'] - sp['s0']) * fo
                        x, y = (a, o) if sp['axis'] == 'x' else (o, a)
                        dx, dy = x - cx, y - cy
                        sx, sy = (297 / 2 - dy, 210 / 2 + dx) if rot else (297 / 2 + dx, 210 / 2 + dy)
                        pts.append(im.getpixel((int(sx / 297 * im.width), int(sy / 210 * im.height))))
                difs.append(pts)
            dif = sum(abs(a[i] - b[i]) for a, b in zip(*difs) for i in range(3)) / (len(difs[0]) * 3)
            ok(f'{model}: arte da aba idêntica à faixa da Parte 2 (contínua, sem fio branco)',
               dif < 14, f'diferença média {dif:.1f}')
            # nada solto fora do contorno: componente escuro fino e desconectado
            # (pedaço de sangria da outra metade) nas páginas de arte das 2 partes
            soltos = 0
            for idx in (2, 3):
                im = Image.open(io.BytesIO(base64.b64decode(imgs[idx].split(',', 1)[1]))).convert('L')
                small = im.resize((im.width // 4, im.height // 4)); px = small.load()
                W, H = small.size; seen = set()
                for j in range(H):
                    for i in range(W):
                        if px[i, j] < 90 and (i, j) not in seen:
                            stack = [(i, j)]; seen.add((i, j)); pts = []
                            while stack:
                                x, y = stack.pop(); pts.append((x, y))
                                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                                    n = (x + dx, y + dy)
                                    if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and px[n] < 90:
                                        seen.add(n); stack.append(n)
                            bw = (max(q[0] for q in pts) - min(q[0] for q in pts)) / W * 297
                            bh = (max(q[1] for q in pts) - min(q[1] for q in pts)) / H * 210
                            ymin = min(q[1] for q in pts) / H * 210; ymax = max(q[1] for q in pts) / H * 210
                            if 200 < len(pts) < 6000 and max(bw, bh) > 14 and min(bw, bh) < 6 and 20 < ymin and ymax < 192 and not (min(q[0] for q in pts) / W * 297 < 15 and ymin > 160):  # régua de 5 cm
                                soltos += 1
            ok(f'{model}: nenhum pedaço solto fora do contorno nas 2 partes',
               soltos == 0, f'{soltos} pedaços soltos')

    # --- aviso sem encolher: cartucho body splash 260 ml ---
    set_case(pg, 'cartucho', 19.0, 6.8, 4.2, split=True)
    sp = pg.evaluate("__HA.split()")
    ui = pg.evaluate("document.getElementById('prSplitMsg').textContent")
    hp = pg.evaluate("__HA.homePages(false).map(p=>({PW:p.PW,PH:p.PH,part:p.split&&p.split.part}))")
    ok('cartucho splash 260: avisa que não cabe nem dividido e não encolhe',
       not sp['ok'] and 'Não cabe nem dividido' in ui and 'não foi encolhido' in ui
       and abs(sp['wholeCut'][2] - sp['wholeCut'][0] - 305.2) < .15, ui[:110])
    ok('cartucho splash 260: PDF de casa continua inteiro em A3 (1 página)',
       hp == [{'PW': 420, 'PH': 297, 'part': None}], hp)
    if 'jspdf' in LIBS:
        _, boxes = pdf_pages(pg.evaluate("__HA.pdfHome(false)"))
        ok('cartucho splash 260: arquivo PDF em A3 (420 × 297 mm), sem redução',
           boxes == [(420.0, 297.0)], boxes)

    # --- já cabe em A4: opção nem aparece ---
    set_case(pg, 'cartucho', 9.4, 5.4, 2.8, split=True)
    sp = pg.evaluate("__HA.split()")
    hidden = pg.evaluate("document.getElementById('prSplitBox').hidden")
    hp = pg.evaluate("__HA.homePages(false).map(p=>({PW:p.PW,part:p.split&&p.split.part}))")
    ok('perfume 30 ml já cabe em A4: opção escondida e folha única sem divisão',
       sp['fitsA4'] and hidden and hp == [{'PW': 297, 'part': None}], hp)

    # --- identidade desligada + gráfica/SVG/DXF inteiros com a opção ligada ---
    set_case(pg, 'automatico', 13.5, 7.0, 4.2, split=False,
             base='#0e0d0c', lab='#080808', frame='dupla', bgStyle='esfumado', marble=True)
    off_home = pg.evaluate("__HA.homePages(false).map(p=>({PW:p.PW,PH:p.PH,part:p.split&&p.split.part}))")
    off_vec = pg.evaluate("__HA.print.vec()")
    off_svg = pg.evaluate("__HA.svgA().then(s=>s.match(/width=\"([\\d.]+)mm\" height=\"([\\d.]+)mm\"/).slice(1))")
    off_dxf = pg.evaluate("__HA.makeDxf().then(r=>r.n)")
    set_case(pg, 'automatico', 13.5, 7.0, 4.2, split=True)
    on_vec = pg.evaluate("__HA.print.vec()")
    on_svg = pg.evaluate("__HA.svgA().then(s=>s.match(/width=\"([\\d.]+)mm\" height=\"([\\d.]+)mm\"/).slice(1))")
    on_dxf = pg.evaluate("__HA.makeDxf().then(r=>r.n)")
    ok('gráfica (vetor) inteira em A3 mesmo com a opção ligada',
       on_vec == off_vec and on_vec[0]['PW'] == 420, on_vec)
    ok('SVG inteiro em A3 mesmo com a opção ligada', on_svg == off_svg == ['420', '297'], on_svg)
    ok('DXF inteiro mesmo com a opção ligada (mesmas linhas)', on_dxf == off_dxf, on_dxf)
    if 'jspdf' in LIBS:
        _, boxes_pro = pdf_pages(pg.evaluate("__HA.print.pdf(true)"))
        ok('PDF de gráfica inteiro em A3 mesmo com a opção ligada (arte + faca)',
           boxes_pro == [(420.0, 297.0), (420.0, 297.0)], boxes_pro)
        _, boxes_prova = pdf_pages(pg.evaluate(
            "__HA.makeProva().then(async b=>{const u=new Uint8Array(await b.arrayBuffer());"
            "let t='';for(let i=0;i<u.length;i+=32768)t+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(t)})"))
        ok('folha de prova dividida: ficha A4 + Parte 1 e Parte 2 em A4',
           boxes_prova[-2:] == [(297.0, 210.0), (297.0, 210.0)]
           and all(bx == (210.0, 297.0) for bx in boxes_prova[:-2]), boxes_prova)
    set_case(pg, 'automatico', 13.5, 7.0, 4.2, split=False)
    ok('desligada de novo: comportamento atual idêntico (A3 inteiro)',
       pg.evaluate("__HA.homePages(false).map(p=>({PW:p.PW,PH:p.PH,part:p.split&&p.split.part}))") == off_home
       and pg.evaluate("__HA.print.vec()") == off_vec, off_home)

    ok('sem erros de JavaScript', not errs, errs[:3])
    b.close()

fail = [n for n, c in R if not c]
print(f'{len(R) - len(fail)}/{len(R)} testes aprovados')
raise SystemExit(1 if fail else 0)
