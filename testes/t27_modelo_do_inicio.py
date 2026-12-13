# Modelo da pagina inicial via #modelo=; requer servidor local com ?ha-test.
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get('HA_URL', 'http://127.0.0.1:8765/criar?ha-test')

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    page = browser.new_page()
    try:
        page.goto(BASE)
        page.wait_for_function('window.__HA')
        page.evaluate("__HA.set({model:'cartucho',base:'#000000'})")
        page.wait_for_timeout(500)

        page.goto(BASE + '#modelo=natal_noel')
        page.wait_for_function('window.__HA')
        page.wait_for_timeout(2500)
        result = page.evaluate("""(() => {
            const model = __HA.LIB().find(item => item.id === 'natal_noel');
            if (!model) return { error: 'Modelo natal_noel não encontrado' };
            const expected = model.st || {};
            const actual = __HA.S || {};
            const keys = Object.keys(expected);
            const different = keys.filter(key => JSON.stringify(expected[key]) !== JSON.stringify(actual[key]));
            return { keys: keys.length, different, missingModel: false };
        })()""")
        print(f"Modelo natal_noel: {result}")
        assert not result.get('error'), result.get('error')
        assert result['keys'] > 0, 'O preset natal_noel não possui configurações para validar'
        assert not result['different'], f"Configurações do preset não foram aplicadas: {result['different']}"
        print('PASSOU: preset natal_noel aplicado integralmente')
    finally:
        browser.close()
