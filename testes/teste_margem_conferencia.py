# Tela de conferência (check()): a linha "Folha" deve mostrar a margem REAL configurada
# (prMar/prOpts().margin), não sempre "5 mm". Caso exato do Diego: caixa 11,5 × 5,8 × 3,6 cm
# com margem baixada até 0 para caber no A4.
# Autossuficiente: sobe um servidor estático local na pasta do atelie.html (pai de testes/).
# HA_URL pode apontar para um servidor já rodando, como nos outros testes.
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright

R = []
def ok(n, c, i=''):
    R.append((n, bool(c)))
    print(('PASSOU ' if c else 'FALHOU ') + n + (' — ' + str(i) if i != '' else ''))

srv = None
URL = os.environ.get('HA_URL')
if not URL:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=root)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = f'http://127.0.0.1:{srv.server_address[1]}/atelie.html?ha-test=1'

BASE = dict(model='cartucho', dh=11.5, dw=5.8, dd=3.6, rl=11.5, rw=5.8, rh=3.6,
            mInt=True, pT=.4, ins=False, tagOn=False, labOn=False, imp=False,
            prMode='auto', prSplitA4=False, vText=False)

def folha(pg):
    # texto da linha "Folha" da conferência (#check), sem o título
    return pg.evaluate("""() => {
      const li = [...document.querySelectorAll('#check li')]
        .find(e => e.querySelector('b')?.textContent === 'Folha');
      return li ? li.querySelector('span').textContent : null;
    }""")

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

    # margem padrão 5 mm: texto continua "margem de 5 mm"
    pg.evaluate("o=>__HA.set(o)", {**BASE, 'prMar': 5})
    pg.wait_for_timeout(300)
    t5 = folha(pg)
    ok('margem 5 mm: conferência mostra "margem de 5 mm"',
       bool(t5) and 'com margem de 5 mm' in t5, t5)

    # caso exato do Diego: margem 0 -> "margem de 0 mm", nunca "5 mm" nessa frase
    pg.evaluate("o=>__HA.set(o)", {**BASE, 'prMar': 0})
    pg.wait_for_timeout(300)
    t0 = folha(pg)
    ok('margem 0 mm (11,5×5,8×3,6): conferência mostra "margem de 0 mm"',
       bool(t0) and 'com margem de 0 mm' in t0, t0)
    ok('margem 0 mm: frase NÃO diz "margem de 5 mm"',
       bool(t0) and 'margem de 5 mm' not in t0, t0)
    ok('margem 0 mm: continua cabendo em A4 paisagem na frase',
       bool(t0) and 'A4 paisagem' in t0, t0)

    # margem intermediária também reflete o valor real
    pg.evaluate("o=>__HA.set(o)", {**BASE, 'prMar': 3})
    pg.wait_for_timeout(300)
    t3 = folha(pg)
    ok('margem 3 mm: conferência mostra "margem de 3 mm"',
       bool(t3) and 'com margem de 3 mm' in t3, t3)

    ok('sem erros de JavaScript', not errs, errs[:2])
    b.close()

if srv:
    srv.shutdown()

print(f"\n{sum(1 for r in R if r[1])}/{len(R)} testes aprovados")
raise SystemExit(0 if all(r[1] for r in R) else 1)
