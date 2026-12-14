# Sem direção pela embalagem escolhida: ?modelo=/&categoria=/&cor=/&textura=
# e #modelo= NÃO aplicam modelo nenhum; /criar abre na aba Criar embalagem
# (passo Caixa), mesmo com autosave/projeto salvo no aparelho.
# Requer servidor local com ?ha-test.
import json
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get('HA_URL', 'http://127.0.0.1:8765/criar?ha-test=1')

AUTOSAVE = {
    'cat': 'perfume', 'model': 'cartucho', 'base': '#123456',
    'b1': 'Maison', 'b2': 'Henry', 'name': 'Projeto Salvo', 'vol': '50 ML',
}
PROJETOS = [{'id': 'p1', 'name': 'Projeto Salvo', 'date': 1, 'state': AUTOSAVE}]

fails = []
def ok(name, cond, info=''):
    print(('PASSOU ' if cond else 'FALHOU ') + name + (f' — {info}' if info else ''))
    if not cond:
        fails.append(name)

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                              device_scale_factor=3, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(
        "localStorage.setItem('henry_seen','1');"
        "localStorage.setItem('atelie_caixas_v1', %s);"
        "localStorage.setItem('atelie_projetos_v1', %s)"
        % (json.dumps(json.dumps(AUTOSAVE)), json.dumps(json.dumps(PROJETOS))))

    def estado():
        return page.evaluate("""(() => ({
            url: location.pathname + location.search + location.hash,
            page: window.__HAPAGE,
            caixaVisivel: !document.querySelector('section.card[data-g="caixa"]').hidden,
            projVisivel: !document.querySelector('section.card[data-g="proj"]').hidden,
            stageVisivel: !document.getElementById('stage').hidden,
            model: __HA.S.model, base: __HA.S.base, name: __HA.S.name,
            lib: __HA.S.lib || null,
        }))()""")

    for nome, url in [
        ('/criar direto', BASE),
        ('/criar com modelo da vitrine', BASE + '&modelo=cilindrica&categoria=vela&cor=verde&textura=marmore'),
        ('/criar com #modelo=', BASE + '#modelo=natal_noel'),
    ]:
        page.goto(url, wait_until='domcontentloaded')
        page.wait_for_function('window.__HA')
        page.wait_for_timeout(1800)
        e = estado()
        print(nome, e)
        ok(nome + ': abre em Criar embalagem', e['page'] == 'criar' and e['caixaVisivel'] and not e['projVisivel'], e)
        ok(nome + ': nenhum modelo aplicado', e['model'] == 'cartucho' and e['base'] == '#123456'
           and e['name'] == 'Projeto Salvo' and not e['lib'], e)
        ok(nome + ': parâmetros da vitrine limpos', 'modelo=' not in e['url'] and 'categoria=' not in e['url'], e['url'])

    # Meus projetos só no toque explícito, e sem a prévia do molde vazando.
    page.evaluate("document.querySelector('#pmSide a[data-p=\"projetos\"]').click()")
    page.wait_for_timeout(700)
    e = estado()
    print('projetos explícito', e)
    ok('Meus projetos abre no toque explícito', e['page'] == 'projetos' and e['projVisivel'], e)
    ok('Prévia não vaza para Meus projetos', not e['stageVisivel'], e)

    # Voltar pelo histórico: sempre Criar embalagem.
    page.go_back()
    page.wait_for_timeout(900)
    e = estado()
    print('voltar', e)
    ok('Voltar pelo histórico cai em Criar embalagem', e['page'] == 'criar' and e['caixaVisivel'] and not e['projVisivel'], e)

    page.evaluate("document.querySelector('#pmSide a[data-p=\"projetos\"]').click()")
    page.wait_for_timeout(500)
    page.evaluate("document.querySelector('#pmSide a[data-p=\"criar\"]').click()")
    page.wait_for_timeout(700)
    e = estado()
    print('criar pelo menu', e)
    ok('Criar embalagem pelo menu abre o passo Caixa', e['page'] == 'criar' and e['caixaVisivel'] and not e['projVisivel'], e)

    ok('zero pageerrors', not errors, errors[:3])
    browser.close()

assert not fails, f'{len(fails)} falha(s): {fails}'
print('PASSOU: sem direção pela embalagem; /criar sempre em Criar embalagem')
