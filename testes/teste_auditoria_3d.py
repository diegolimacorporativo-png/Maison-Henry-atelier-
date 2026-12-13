#!/usr/bin/env python3
"""Auditoria 3.0 (frente 3D/exportação): regressões dos bugs críticos.

Cobre: frasco exportado em mm reais sem rotação de apresentação; animal
exportado antes do GLB carregar (nunca só a base); validador contando
degenerados sem descartar na solda e arquivo STL/GLB sem degenerados/normais
zero; prévia GLB em mm reais; mensagem do molde só aprovando com bordas,
não-manifold, degenerados e orientação ok; DXF do cartucho com camada COLA;
mesmo nome não fundindo peças no 3MF; importação OBJ de 1,5 mm sem virar
1.500 mm. Não declara fabricação aprovada: animais reprovados por geometria
voxel (ex.: cobra) seguem pendência identificada no relatório da malha.
"""
from playwright.sync_api import sync_playwright
import io
import json
import struct
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

URL = "http://127.0.0.1:8765/"
errors = []


def measure_stl(data):
    n = struct.unpack_from("<I", data, 80)[0]
    assert len(data) == 84 + 50 * n, "STL: comprimento binário inválido"
    lo = [1e18] * 3
    hi = [-1e18] * 3
    deg = zero_normals = 0
    for i in range(n):
        o = 84 + 50 * i
        nx, ny, nz = struct.unpack_from("<3f", data, o)
        if nx == 0 and ny == 0 and nz == 0:
            zero_normals += 1
        pts = [struct.unpack_from("<3f", data, o + 12 + 12 * k) for k in range(3)]
        for p in pts:
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
        u = [pts[1][k] - pts[0][k] for k in range(3)]
        v = [pts[2][k] - pts[0][k] for k in range(3)]
        cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
              u[0] * v[1] - u[1] * v[0])
        if cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2 < 1e-16:
            deg += 1
    return {"tri": n, "bbox": [hi[k] - lo[k] for k in range(3)],
            "deg": deg, "zero_normals": zero_normals}


def measure_glb(data):
    ln = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + ln])
    bin_off = 20 + ln + 8

    def mat(node):
        if "matrix" in node:  # glTF: matriz 4x4 em ordem de coluna
            m = node["matrix"]
            return [[m[j * 4 + i] for j in range(4)] for i in range(4)]
        s = node.get("scale", [1, 1, 1])
        t = node.get("translation", [0, 0, 0])
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        R = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
             [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
             [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        M = [[R[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)]
        return M + [[0, 0, 0, 1]]

    def mul(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)]
                for i in range(4)]

    def acc(idx):
        a = g["accessors"][idx]
        bv = g["bufferViews"][a["bufferView"]]
        off = bin_off + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        comp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        fmt = {5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]]
        stride = bv.get("byteStride", struct.calcsize(fmt) * comp)
        return [struct.unpack_from("<" + fmt * comp, data, off + i * stride)
                for i in range(a["count"])]

    lo = [1e18] * 3
    hi = [-1e18] * 3
    tri = deg = 0

    def walk(ni, M):
        nonlocal tri, deg
        node = g["nodes"][ni]
        M = mul(M, mat(node))
        if "mesh" in node:
            for prim in g["meshes"][node["mesh"]]["primitives"]:
                pos = acc(prim["attributes"]["POSITION"])
                idx = ([x[0] for x in acc(prim["indices"])]
                       if "indices" in prim else list(range(len(pos))))
                wp = []
                for p in pos:
                    q = [sum(M[i][k] * (p[k] if k < 3 else 1) for k in range(4))
                         for i in range(3)]
                    wp.append(q)
                    for k in range(3):
                        lo[k] = min(lo[k], q[k])
                        hi[k] = max(hi[k], q[k])
                for i in range(0, len(idx) - 2, 3):
                    tri += 1
                    a, b, cc = (wp[idx[i + j]] for j in range(3))
                    u = [b[k] - a[k] for k in range(3)]
                    v = [cc[k] - a[k] for k in range(3)]
                    cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
                          u[0] * v[1] - u[1] * v[0])
                    if cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2 < 1e-24:
                        deg += 1
        for ch in node.get("children", []):
            walk(ch, M)

    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    for ni in g["scenes"][g.get("scene", 0)]["nodes"]:
        walk(ni, ident)
    return {"tri": tri, "bbox": [hi[k] - lo[k] for k in range(3)], "deg": deg}


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader",
                                      "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    page.wait_for_function("window.__HA", timeout=30000)
    if page.is_visible('#welcome'):
        page.click('#welcome [data-go=free]')
    page.click('#groups [data-g=cap]')
    page.wait_for_timeout(600)

    # captura os blobs gerados (prévia/download) e segura o GLB do animal
    page.evaluate("""() => { window.__caps = [];
      const o = URL.createObjectURL.bind(URL);
      URL.createObjectURL = b => { window.__caps.push(b); return o(b) };
      window.__of = window.fetch.bind(window);
      window.__holdAnimal = false; window.__release = null;
      window.fetch = (u, ...a) => {
        if (window.__holdAnimal && String(u).includes('/assets/modelos/'))
          return new Promise(res => { window.__release = () => res(window.__of(u, ...a)) });
        return window.__of(u, ...a) }; }""")

    def last_blob(mime):
        return bytes(page.evaluate("""async (mime) => {
          const b = [...window.__caps].reverse().find(x => x.type === mime);
          return Array.from(new Uint8Array(await b.arrayBuffer())) }""", mime))

    def pv_state():
        return page.evaluate("""() => { const m = document.getElementById('pvModal');
          return { modal: !!m, hidden: m ? m.hidden : null,
            rep: document.getElementById('pvRep')?.textContent || '',
            msgs: [...document.querySelectorAll('.p3msg')].map(e => e.textContent) } }""")

    def wait_preview(timeout=120000):
        page.wait_for_function(
            """() => { const m = document.getElementById('pvModal');
              return m && !m.hidden && /mm/.test(
                document.getElementById('pvRep')?.textContent || '') }""",
            timeout=timeout)
        return pv_state()

    def close_preview():
        page.evaluate("document.getElementById('pvX')?.click()")

    # ---- 1) animal da biblioteca exportado antes de carregar: nunca só a base
    page.evaluate("window.__holdAnimal = true; "
                  "document.querySelector('#tabs [data-v=\"cap3\"]').click()")
    page.wait_for_timeout(600)
    page.click('#capLibP button[data-i="22"]')  # Leão realista
    page.wait_for_timeout(800)
    page.click('#capCard .p3x [data-x="stl"]')
    page.wait_for_timeout(2000)
    during = pv_state()
    assert not (during["modal"] and not during["hidden"]), \
        f"animal ainda carregando já abriu prévia (só a base?): {during}"
    assert any("carregando" in m.lower() for m in during["msgs"]), \
        f"sem aviso de carregamento ao exportar animal: {during['msgs']}"
    page.evaluate("window.__holdAnimal = false; window.__release && window.__release()")
    after = wait_preview()
    stl = measure_stl(last_blob('model/stl'))
    assert stl["tri"] > 2000, f"STL do leão com {stl['tri']} tri (só a base tem 1152)"
    assert abs(stl["bbox"][2] - 40) < 1.5, f"altura do leão {stl['bbox']} != ~40 mm"
    assert stl["deg"] == 0 and stl["zero_normals"] == 0, f"STL leão degenerados: {stl}"
    close_preview()

    # ---- 2) adicionar tampa animal ao Editor antes de carregar
    page.evaluate("window.__holdAnimal = true; window.__HA.capSet("
                  "{forma:'animal',an:'urso',est:'realista',ah:30,bh:10,bd:22,"
                  "mat:'ouro',on:true})")
    page.wait_for_timeout(800)
    before = page.evaluate("window.__HA.ED().items.length")
    page.evaluate("document.querySelector('#groups [data-g=\"ed3d\"]').click();"
                  "document.querySelector('#tabs [data-v=\"ed3\"]').click()")
    page.wait_for_timeout(500)
    page.click("#edAddCap")
    page.wait_for_timeout(2000)
    assert page.evaluate("window.__HA.ED().items.length") == before, \
        "tampa animal entrou no Editor ainda carregando (só a base)"
    page.evaluate("window.__holdAnimal = false; window.__release && window.__release()")
    page.wait_for_function(f"window.__HA.ED().items.length > {before}", timeout=120000)
    rep = page.evaluate("window.__HA.edFile('stl', false)")["rep"]
    assert abs(rep["sz"][2] - 40) < 1.5, f"urso no Editor com altura {rep['sz']}"

    # ---- 3) frasco 88 mm exporta 88 mm (STL) / 0,088 m (GLB), sem rotação
    page.evaluate("window.__HA.set({botK:'cilindro',bH:8.8,bW:4.9,bD:2.3,"
                  "f3Mode:'modelo'}); window.__HA.capSet({on:false,forma:'cilindro'})")
    page.click('#groups [data-g=rot]')
    page.wait_for_timeout(500)
    page.evaluate("document.querySelector('#tabs [data-v=\"fr3\"]').click()")
    page.wait_for_timeout(2500)
    page.click("#f3Stl")
    pv = wait_preview()
    stl = measure_stl(last_blob('model/stl'))
    assert abs(stl["bbox"][2] - 88) < 0.6, f"frasco STL bbox {stl['bbox']} != 88 mm de altura"
    assert abs(stl["bbox"][0] - 49) < 1.5, f"frasco STL largura {stl['bbox']}"
    assert stl["deg"] == 0 and stl["zero_normals"] == 0, f"frasco STL degenerados: {stl}"
    close_preview()
    page.click("#f3Glb")
    pv = wait_preview()
    glb = measure_glb(last_blob('model/gltf-binary'))
    assert abs(glb["bbox"][1] - 0.088) < 0.001, f"frasco GLB bbox {glb['bbox']} != 0,088 m"
    assert "0 × 0 × 0" not in pv["rep"], f"prévia GLB zerada: {pv['rep']}"
    close_preview()

    # ---- 4) validador conta degenerados; arquivo sai limpo e conferível
    page.evaluate("window.__HA.capSet({on:true,forma:'cilindro',h:20,d:24,"
                  "mat:'ouro',faixa:'nenhuma',topo:'liso'})")
    page.evaluate("document.querySelector('#groups [data-g=\"cap\"]').click();"
                  "document.querySelector('#tabs [data-v=\"cap3\"]').click()")
    page.wait_for_timeout(800)
    cap = page.evaluate("window.__HA.capFile('stl', false)")
    rep = cap["rep"]
    assert rep["deg"] > 0 and rep["degCol"] == rep["deg"], \
        f"degenerados dos polos não contados antes da solda: {rep}"
    assert rep["degArea"] == 0 and rep["ok"] is True, \
        f"polo removível não deveria reprovar a tampa: {rep}"
    page.click('#capCard .p3x [data-x="stl"]')
    pv = wait_preview()
    stl = measure_stl(last_blob('model/stl'))
    assert stl["tri"] == rep["tri"], f"STL {stl['tri']} tri != relatório {rep['tri']}"
    assert stl["deg"] == 0 and stl["zero_normals"] == 0, f"STL tampa degenerados: {stl}"
    assert all(abs(a - b) < 0.05 for a, b in zip(stl["bbox"], [24, 24, 20])), stl["bbox"]
    close_preview()
    page.click('#capCard .p3x [data-x="glb"]')
    pv = wait_preview()
    glb = measure_glb(last_blob('model/gltf-binary'))
    assert abs(glb["bbox"][0] - 0.024) < 0.0005 and abs(glb["bbox"][1] - 0.020) < 0.0005, \
        f"tampa GLB bbox {glb['bbox']}"
    assert glb["deg"] == 0, f"GLB tampa com {glb['deg']} degenerados"
    assert "24" in pv["rep"] and "0 × 0 × 0" not in pv["rep"], \
        f"prévia GLB não mostra mm reais: {pv['rep']}"
    close_preview()

    # degenerado sintético continua reprovando (pendência não some da solda)
    syn = page.evaluate("""() => window.__HA.P3().check([{a: new Float32Array([
      0,0,0, 10,0,0, 0,10,0,   0,0,0, 0,10,0, 0,0,10,
      0,0,0, 0,0,10, 10,0,0,   10,0,0, 0,0,10, 0,10,0,
      0,0,0, 5,0,0, 10,0,0])}])""")
    assert syn["degArea"] >= 1 and syn["ok"] is False, f"check sintético: {syn}"

    # ---- 5) mesmo nome não funde peças no 3MF
    page.evaluate("window.__HA.sg('ed3d')")
    page.wait_for_timeout(500)
    page.evaluate("""async () => { await window.__HA.edAddPrim('cubo');
      await window.__HA.edAddPrim('cubo');
      const its = window.__HA.ED().items;
      its.at(-1).name = 'Mesma peca'; its.at(-2).name = 'Mesma peca' }""")
    mf = page.evaluate("window.__HA.edFile('3mf', false)")
    with zipfile.ZipFile(io.BytesIO(bytes(mf["data"]))) as z:
        model = ET.fromstring(z.read("3D/3dmodel.model"))
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    names = [o.attrib.get("name") for o in model.findall(".//m:object", ns)]
    same = [n for n in names if n and n.startswith("Mesma peca")]
    assert len(same) == 2 and len(set(same)) == 2, f"3MF fundiu mesmo nome: {names}"
    assert mf["rep"]["parts"] == len(names), f"peças relatório x 3MF: {mf['rep']} {names}"

    # ---- 6) OBJ miniatura de 1,5 mm não vira 1.500 mm
    tetra = ("v 0 0 0\nv 1.5 0 0\nv 0 1.5 0\nv 0 0 1.5\n"
             "f 1 3 2\nf 1 2 4\nf 1 4 3\nf 2 3 4\n")
    page.evaluate("(t) => window.__HA.edImportText('mini.obj', t)", tetra)
    page.wait_for_timeout(800)
    # cena inteira já tem peças grandes; mede o item importado sem a escala da vista
    sz = page.evaluate("""() => { const it = window.__HA.ED().items.at(-1);
      const keep = it.root.parent; if (keep) keep.remove(it.root);
      it.root.position.set(0,0,0); it.root.rotation.set(0,0,0);
      it.root.scale.set(1,1,1); it.root.updateMatrixWorld(true);
      const r = window.__HA.P3().report(it.root);
      if (keep) keep.add(it.root); return r.sz }""")
    assert max(sz) < 3, f"miniatura importada com {sz} mm (heurística metros)"

    # ---- 7) DXF do cartucho inclui camada COLA
    page.evaluate("window.__HA.set({model:'cartucho',imp:false,ins:false,"
                  "tagOn:false,labOn:false})")
    page.wait_for_timeout(500)
    dxf = page.evaluate("window.__HA.makeDxf()")
    lines = dxf["t"].splitlines()
    layers = Counter()
    for i, ln in enumerate(lines[:-1]):
        if ln.strip() == "LINE":
            for j in range(i + 1, min(i + 6, len(lines) - 1)):
                if lines[j].strip() == "8":
                    layers[lines[j + 1].strip()] += 1
                    break
    assert layers["CORTE"] > 0 and layers["VINCO"] > 0, f"DXF sem corte/vinco: {layers}"
    assert layers["COLA"] > 0, f"DXF do cartucho sem COLA: {layers}"

    # ---- 8) molde: mensagem só aprova se open/nm/deg/orient estiverem ok
    page.evaluate("window.__HA.capSet({forma:'cilindro',on:true})")
    page.evaluate("document.querySelector('#groups [data-g=\"molde\"]').click()")
    page.wait_for_function(
        "document.getElementById('moldMsg').textContent.includes('ml')",
        timeout=240000)
    mold = page.evaluate("""() => { const R = window.__HA.moldBuild();
      return { msg: document.getElementById('moldMsg').innerText, info: R.info } }""")
    info = mold["info"]
    for k in ("open", "nm", "deg", "orient"):
        assert k in info, f"moldBuild().info sem {k}: {info}"
    bad = info["open"] + info["nm"] + info["deg"] + info["orient"]
    if bad:
        assert "prontas para o fatiador" not in mold["msg"], \
            f"molde aprovou com pendências {info}: {mold['msg']}"
    assert "fabricação" in mold["msg"], \
        f"mensagem do molde sem ressalva de fabricação: {mold['msg']}"

    assert not errors, f"erros JavaScript: {errors[:3]}"
    print("PASSOU: auditoria 3D/exportação (frasco mm, preload animal, "
          "validador, prévia GLB, molde, DXF COLA, 3MF mesmo nome, importação).")
    browser.close()
