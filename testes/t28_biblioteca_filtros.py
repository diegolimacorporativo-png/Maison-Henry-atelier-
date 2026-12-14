from playwright.sync_api import sync_playwright
import os

U = os.environ.get("HA_URL", "http://localhost:8768/")
R = []

def ok(name, condition, info=""):
    R.append(bool(condition))
    print(("PASSOU " if condition else "FALHOU ") + name + (f" — {info}" if info else ""))

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1440, "height": 950})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(U.rstrip("/") + "/atelie.html#ir=lib")
    page.wait_for_function("window.__HA")
    page.wait_for_timeout(1800)

    initial = page.locator("#libCount").inner_text()
    ok("Biblioteca carrega os 87 modelos", "87 de 87" in initial, initial)

    page.fill("#libQ", "árabe")
    page.wait_for_timeout(300)
    filtered = page.locator("#libCount").inner_text()
    ok("Busca filtra modelos por texto", "87 de 87" not in filtered, filtered)
    ok("Botão limpar filtros aparece quando há busca", page.locator("#libClear").is_visible())

    # Os filtros avançados ficam dentro de <details> recolhido por padrão.
    # Abra a seção antes de selecionar uma opção para não confundir invisibilidade
    # intencional com falha funcional do seletor.
    more_filters = page.locator("details.libMore")
    more_filters.locator("summary").click()
    product_filter = page.locator("#libProd")
    product_filter.wait_for(state="visible")
    product_filter.select_option(label="Vela")
    page.wait_for_timeout(200)
    ok("Filtro de produto combina com a busca", page.locator("#libCount").inner_text() != initial)

    page.click("#libClear")
    page.wait_for_timeout(250)
    reset = page.locator("#libCount").inner_text()
    ok("Limpar filtros restaura os 87 modelos", "87 de 87" in reset, reset)
    ok("Busca e filtros voltam ao padrão", page.locator("#libQ").input_value() == "" and page.locator("#libProd").input_value() == "")

    page.locator('#libGrid button[data-act="fav"]').first.click()
    page.wait_for_timeout(150)
    fav_before = page.evaluate("JSON.parse(localStorage.getItem('henry_lib_fav') || '[]').length")
    page.locator('#libVis button[data-v="fav"]').click()
    page.wait_for_timeout(150)
    ok("Botão limpar aparece na visualização de favoritos", page.locator("#libClear").is_visible())
    page.click("#libClear")
    page.wait_for_timeout(200)
    ok("Visão Todos é restaurada", page.locator('#libVis button[data-v="todos"]').get_attribute("aria-pressed") == "true")
    fav_after = page.evaluate("JSON.parse(localStorage.getItem('henry_lib_fav') || '[]').length")
    ok("Limpar filtros preserva favoritos salvos", fav_after == fav_before and fav_after > 0, (fav_before, fav_after))

    page.fill("#libQ", "ambre vanille")
    page.wait_for_timeout(400)
    ambre = page.locator("#libCount").inner_text()
    ok("Busca encontra Ambré Vanille", "1 de 87" in ambre, ambre)
    card = page.locator('.libCard[data-id="ambre_vanille"]')
    ok("Cartão Ambré Vanille visível", card.count() == 1)
    # Sem foto encenada: o cartão mostra a embalagem real, renderizada pelo
    # motor 3D do editor (canvas), igual ao que o Personalizar aplica.
    ok("Cartão sem foto/cenário", card.locator("img").count() == 0)
    page.wait_for_function(
        "document.querySelector('.libCard[data-id=\"ambre_vanille\"] canvas')?.dataset.done === '1'",
        timeout=20000,
    )
    preview = card.locator("canvas").evaluate(
        """(cv) => {
            const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
            let painted = 0, amber = 0;
            for (let i = 0; i < d.length; i += 16) {
                if (d[i + 3] > 0) painted++;
                if (d[i] > 110 && d[i] < 215 && d[i + 1] > 55 && d[i + 1] < 135 && d[i + 2] < 80) amber++;
            }
            return {done: cv.dataset.done, error: cv.dataset.previewError, painted, amber};
        }"""
    )
    ok("Prévia 3D real da embalagem no cartão", preview["done"] == "1" and not preview["error"] and preview["painted"] > 1000 and preview["amber"] > 200, preview)
    card.locator('button[data-act="usar"]').click()
    page.wait_for_timeout(700)
    applied = page.evaluate("({lib: window.__HA.S.lib, model: window.__HA.S.model, cat: window.__HA.S.cat, name: window.__HA.S.name, vol: window.__HA.S.vol, base: window.__HA.S.base})")
    ok("Personalizar aplica cartucho âmbar 100 ml", applied == {"lib": "ambre_vanille", "model": "cartucho", "cat": "perfume", "name": "Ambré Vanille", "vol": "100 ML", "base": "#a85a24"}, applied)
    page.evaluate("document.querySelector('[data-g=lib]').click()")
    page.wait_for_timeout(300)
    page.click("#libClear")
    page.wait_for_timeout(250)

    try:
        page.wait_for_function(
            "Array.from(document.querySelectorAll('#libGrid img')).every(i => i.complete && i.naturalWidth > 0)",
            timeout=20000,
        )
    except Exception:
        pass
    image_ok = page.locator("#libGrid img").evaluate_all("(imgs) => imgs.length > 0 && imgs.every(i => i.complete && i.naturalWidth > 0)")
    ok("Imagens dos cartões visíveis carregam", image_ok)
    ok("Sem erros de JavaScript", not errors, errors[:3])
    browser.close()

print(f"{sum(R)}/{len(R)} testes aprovados")
