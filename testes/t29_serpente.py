#!/usr/bin/env python3
"""Tampa de serpente (cobra realista): a malha exportada tem de sair fechada.

Antes: 6 arestas abertas e 1 aresta não-manifold na malha fechada pelo campo de
distância (vértices a ~0,001 mm uns dos outros, que a solda do STL juntava).
Agora o campo é afastado do zero antes da extração. Confere o relatório do
próprio site (P3) sem e com o furo de encaixe.
"""
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/atelie.html?ha-test"
falhas = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.goto(URL)
    pg.wait_for_function("window.__HA", timeout=30000)
    for fur in (False, True):
        pg.evaluate("c=>window.__HA.capSet(c)", {"on": True, "forma": "animal", "an": "cobra", "est": "realista",
                                                  "fur": fur, "fg": 15, "fol": .2, "fpf": 8, "gro": False})
        rep = None
        for _ in range(60):
            try:
                rep = pg.evaluate("async()=>(await window.__HA.capFile('stl',true)).rep")
                break
            except Exception as e:
                if "carregando" in str(e):
                    pg.wait_for_timeout(1500)
                    continue
                raise
        nome = "serpente com furo" if fur else "serpente"
        ok = rep and rep["ok"] and rep["open"] == 0 and rep["nm"] == 0
        print(("PASSOU " if ok else "FALHOU ") + f"{nome}: malha fechada — abertas {rep and rep['open']}, não-manifold {rep and rep['nm']}")
        if not ok:
            falhas.append(nome)
    if erros:
        falhas.append("erro JS")
        print("FALHOU erros de JavaScript", erros[:2])
    b.close()
if falhas:
    raise SystemExit(f"{len(falhas)} falha(s): {falhas}")
print("2/2 testes passaram")
