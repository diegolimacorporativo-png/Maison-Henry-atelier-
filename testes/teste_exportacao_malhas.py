#!/usr/bin/env python3
"""Valida a classificação básica de malha e os cabeçalhos dos formatos de exportação."""
from playwright.sync_api import sync_playwright
import io
import struct
import zipfile
import xml.etree.ElementTree as ET

URL = "http://127.0.0.1:8765/"
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    page.wait_for_function("window.__HA", timeout=30000)
    page.evaluate("window.__HA.sg('ed3d')")
    page.wait_for_timeout(500)
    page.evaluate("window.__HA.edAddPrim('cubo')")
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Cubo')")

    for kind, signature in (("stl", [72, 101, 110, 114]), ("obj", [35, 32, 72, 101]), ("3mf", [80, 75, 3, 4])):
        result = page.evaluate("(kind) => window.__HA.edFile(kind, false)", kind)
        assert result["size"] > 0, f"{kind}: arquivo vazio"
        assert result["bytes"] == signature, f"{kind}: assinatura inválida: {result['bytes']}"
        data = bytes(result["data"])
        assert len(data) == result["size"], f"{kind}: tamanho do buffer divergente"
        report = result["rep"]
        assert report["tri"] > 0, f"{kind}: nenhum triângulo"
        assert report["open"] == 0, f"{kind}: {report['open']} bordas abertas"
        assert report["nm"] == 0, f"{kind}: {report['nm']} arestas não-manifold"
        assert report["deg"] == 0, f"{kind}: {report['deg']} faces degeneradas"
        assert report["orient"] == 0, f"{kind}: {report['orient']} arestas com orientação inconsistente"
        assert report["ok"] is True, f"{kind}: malha fechada não aprovada na checagem básica"
        assert all(abs(v - 20) < 0.01 for v in report["sz"]), f"{kind}: escala inesperada {report['sz']}"
        if kind == "stl":
            assert len(data) >= 84, "STL: cabeçalho truncado"
            count = struct.unpack_from("<I", data, 80)[0]
            assert count == report["tri"], f"STL: {count} triângulos no arquivo vs {report['tri']} no relatório"
            assert len(data) == 84 + 50 * count, "STL: comprimento binário inválido"
        elif kind == "obj":
            lines = data.decode("utf-8").splitlines()
            vertices = [line for line in lines if line.startswith("v ")]
            faces = [line for line in lines if line.startswith("f ")]
            assert len(vertices) > 0 and len(faces) == report["tri"], "OBJ: vértices/faces ausentes ou divergentes"
            for face in faces:
                ids = [int(token.split("/")[0]) for token in face.split()[1:]]
                assert len(ids) == 3 and all(1 <= idx <= len(vertices) for idx in ids), "OBJ: índice de face inválido"
        elif kind == "3mf":
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                names = set(archive.namelist())
                assert {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"} <= names, "3MF: estrutura ZIP incompleta"
                model = ET.fromstring(archive.read("3D/3dmodel.model"))
                assert model.attrib.get("unit") == "millimeter", "3MF: unidade diferente de milímetro"
                ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
                verts = model.findall(".//m:vertex", ns)
                tris = model.findall(".//m:triangle", ns)
                assert len(verts) > 0 and len(tris) == report["tri"], "3MF: malha ausente ou contagem divergente"
                for tri in tris:
                    assert all(0 <= int(tri.attrib[k]) < len(verts) for k in ("v1", "v2", "v3")), "3MF: índice de triângulo inválido"

    assert not errors, f"erros JavaScript: {errors[:3]}"
    print("PASSOU: checagem básica da malha e assinaturas STL/OBJ/3MF.")
    browser.close()
