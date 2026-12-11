#!/usr/bin/env python3
"""Valida a classificação básica de malha e os cabeçalhos dos formatos de exportação."""
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/"
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    page.wait_for_function("window.__HA", timeout=30000)
    page.evaluate("window.__HA.sg('ed3d');document.querySelector('[data-g=\\\"ed3d\\\"]').click()")
    page.wait_for_timeout(500)
    page.evaluate("window.__HA.edAddPrim('cubo')")
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Cubo')")

    for kind, signature in (("stl", [72, 101, 110, 114]), ("obj", [35, 32, 72, 101]), ("3mf", [80, 75, 3, 4])):
        result = page.evaluate("(kind) => window.__HA.edFile(kind, false)", kind)
        assert result["size"] > 0, f"{kind}: arquivo vazio"
        assert result["bytes"] == signature, f"{kind}: assinatura inválida: {result['bytes']}"
        report = result["rep"]
        assert report["tri"] > 0, f"{kind}: nenhum triângulo"
        assert report["open"] == 0, f"{kind}: {report['open']} bordas abertas"
        assert report["nm"] == 0, f"{kind}: {report['nm']} arestas não-manifold"
        assert report["deg"] == 0, f"{kind}: {report['deg']} faces degeneradas"
        assert report["orient"] == 0, f"{kind}: {report['orient']} arestas com orientação inconsistente"
        assert report["ok"] is True, f"{kind}: malha fechada não aprovada na checagem básica"
        assert all(abs(v - 20) < 0.01 for v in report["sz"]), f"{kind}: escala inesperada {report['sz']}"
        if kind == "stl":
            assert result["size"] == 84 + 50 * report["tri"], "STL: tamanho não corresponde ao número de triângulos"

    assert not errors, f"erros JavaScript: {errors[:3]}"
    print("PASSOU: checagem básica da malha e assinaturas STL/OBJ/3MF.")
    browser.close()
