# Margem mínima de 5 mm nas folhas de impressão (A4/A3) e marca inteira na frente do topo inclinado.
# Não depende de CDN: só usa funções do próprio site (layout de folha e desenho em canvas).
import os
from playwright.sync_api import sync_playwright

URL = os.environ.get('HA_URL', 'http://localhost:8765/atelie.html?ha-test=1')
R = []
def ok(n, c, i=''):
    R.append((n, bool(c)))
    print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1300, 'height': 1000})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.wait_for_function('window.__HA', timeout=60000)
    pg.wait_for_timeout(1500)
    if pg.is_visible('#welcome'):
        pg.click('#welcome [data-go=free]')

    # 1) margem padrão e mínima
    pad = pg.evaluate("(()=>({def:__HA.S.prMar,min:document.getElementById('prMar').min,o:__HA.print.margin()}))()")
    ok('margem padrão do molde é 5 mm', pad['def'] == 5 and pad['o'] == 5, pad)
    ok('campo de margem não aceita menos de 5 mm', pad['min'] == '5', pad['min'])
    for v in (0, 3, 4.9):
        m = pg.evaluate("v=>{__HA.set({prMar:v});return __HA.print.margin()}", v)
        ok(f'margem {v} mm é elevada para 5 mm', m == 5, m)
    m = pg.evaluate("()=>{__HA.set({prMar:12});return __HA.print.margin()}")
    ok('margem maior que 5 mm é respeitada (12 mm)', m == 12, m)

    # 2) cabeçalho a 5 mm da borda: folha normal A4/A3 e as duas metades do molde dividido
    casos = [('cartucho 8×4×2,5 cm (A4 inteira)', 'cartucho', 8.0, 4.0, 2.5, False, 'A4'),
             ('cartucho 50 ml (A3 inteira, não cabe no A4 com 5 mm)', 'cartucho', 11.5, 5.8, 3.6, False, 'A3'),
             ('automatico 13,5×7×4,2 (dividido)', 'automatico', 13.5, 7.0, 4.2, True, 'A4'),
             ('auto_inclinada 13,5×7×4,2 (dividido)', 'auto_inclinada', 13.5, 7.0, 4.2, True, 'A4'),
             ('cartucho 13,5×7×4,2 (dividido)', 'cartucho', 13.5, 7.0, 4.2, True, 'A4')]
    for nome, model, h, w, d, split, papel in casos:
        st = dict(model=model, dh=h, dw=w, dd=d, rl=h, rw=w, rh=d, mInt=True, pT=.4, ins=False, tagOn=False,
                  labOn=False, imp=False, prMode='auto', prMar=5, prSplitA4=split, vText=False)
        pg.evaluate("o=>__HA.set(o)", st)
        pg.wait_for_timeout(250)
        res = pg.evaluate("split=>__HA.print.hdrInk(split)", split)
        if not res:
            ok(f'{nome}: há folha para medir', False)
            continue
        for i, r in enumerate(res, 1):
            ok(f'{nome} · folha {i}: papel {papel}', str(r['paper']).startswith(papel), r['paper'])
            ok(f'{nome} · folha {i}: margem do corte ≥ 5 mm', r['margin'] >= 5 - 1e-6, r['margin'])
            ok(f'{nome} · folha {i}: régua e título a ≥ 5 mm da borda do papel',
               r['n'] == 0 or r['min'] >= 5 - 1e-6, f"mais perto: {r['min']} mm" if r['min'] is not None else 'sem cabeçalho')

    # 3) cabeçalho: faixa livre curta demais não desenha nada (em vez de encostar na borda)
    r = pg.evaluate("()=>__HA.print.hdrFor(297,210,[110,110,80,80])")
    ok('faixa livre de 25 mm em cima/embaixo recebe régua e título', r['ruler'] and r['title'], r)
    r = pg.evaluate("()=>__HA.print.hdrFor(297,210,[148,148,95,95])")
    ok('faixa livre de 10 mm só comporta o título de 1 linha, sem régua', (not r['ruler']) and r['title'], r)

    # 4) topo inclinado: a frente mostra a marca inteira (antes só a primeira palavra)
    pg.evaluate("o=>__HA.set(o)", dict(model='auto_inclinada', rl=13.5, rw=7.0, rh=4.2, dh=13.5, dw=7.0, dd=4.2,
                                         mInt=True, pT=.4, b1='Maison', b2='Henry', imp=False))
    pg.wait_for_timeout(250)
    cap = pg.evaluate("__HA.print.kxTexts()")
    ok('topo inclinado: frente desenha "Maison Henry" inteiro', any(t == 'MAISON HENRY' for t in cap), cap)
    pg.evaluate("o=>__HA.set(o)", dict(b1='Sua', b2=''))
    pg.wait_for_timeout(150)
    cap = pg.evaluate("__HA.print.kxTexts()")
    ok('topo inclinado: sem segunda linha, sem espaço sobrando', any(t == 'SUA' for t in cap), cap)

    ok('sem erros de JavaScript', not errs, errs[:2])
    b.close()

print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes aprovados")
raise SystemExit(0 if all(r[1] for r in R) else 1)
