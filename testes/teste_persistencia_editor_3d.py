# Regressão E2E: salvamento automático e recuperação de cenas do Editor 3D.
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/"
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    page.wait_for_function("window.__HA", timeout=30000)
    print('E2E: página carregada', flush=True)
    page.wait_for_timeout(500)
    if page.locator('#welcome').is_visible():
        page.locator('#welcome [data-go="free"]').click()
        page.wait_for_function("document.querySelector('#welcome').hidden", timeout=5000)

    # Abre o Editor 3D e cria uma peça com posição diferente de zero.
    page.evaluate("window.__HA.sg('ed3d')")
    page.wait_for_timeout(500)
    page.evaluate("window.__HA.edAddPrim('cubo')")
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Cubo')")
    print('E2E: cubo criado', flush=True)
    page.locator("#edPx").fill("37")
    page.locator("#edPx").dispatch_event("change")
    page.wait_for_timeout(900)  # aguarda a janela de debounce do autosave (650 ms)
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('Cena salva automaticamente')", timeout=15000)
    print('E2E: autosave inicial', flush=True)

    # Hierarquia: renomear, ocultar/mostrar e excluir objetos individualmente.
    page.locator("#edNome").fill("Cubo principal")
    page.locator("#edNome").dispatch_event("change")
    assert "Cubo principal" in page.locator("#edList").inner_text()
    print('E2E: renomeação OK', flush=True)
    # Primeiro clique logo apos renomear: o change do blur nao pode engolir o clique.
    page.locator("#edList button[data-edvis]").click()
    page.wait_for_function("document.querySelector('#edList button[data-edvis]').textContent==='Exibir'")
    assert page.evaluate("window.__HA.ED().items[0].root.visible") is False
    print('E2E: ocultação OK', flush=True)
    page.locator("#edList button[data-edvis]").click()
    page.wait_for_function("document.querySelector('#edList button[data-edvis]').textContent==='Ocultar'")
    assert page.evaluate("window.__HA.ED().items[0].root.visible") is True
    print('E2E: exibição OK', flush=True)
    page.evaluate("window.__HA.edAddPrim('esfera')")
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Esfera')")
    print('E2E: esfera criada', flush=True)
    page.locator("#edList button[data-eddel]").last.click()
    page.wait_for_function("!document.querySelector('#edList').textContent.includes('Esfera')")
    assert "Esfera" not in page.locator("#edList").inner_text()
    print('E2E: exclusão individual OK', flush=True)
    assert "Cubo principal" in page.locator("#edList").inner_text()
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('Cena salva automaticamente')", timeout=15000)

    print('E2E: hierarquia validada', flush=True)
    # Gerador paramétrico: cria gargalo e tampa como objetos independentes.
    page.click('#edMakeThread')
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Gargalo roscado') && document.querySelector('#edList').textContent.includes('Tampa roscada')")
    assert 'Par roscado criado' in page.locator('#edThreadMsg').inner_text()
    assert 'Folga radial teórica nos flancos: 0,25 mm' in page.locator('#edThreadMsg').inner_text()
    assert page.locator('#edList button[data-i]').count() >= 3

    print('E2E: rosca criada', flush=True)
    # Testa fechamento por pressão, rosca com O-ring e preset dimensional.
    page.locator("#edClosureType").select_option("pressure")
    page.click("#edMakeThread")
    page.wait_for_function("document.querySelector('#edThreadMsg').textContent.includes('pressão criado')")
    assert "Gargalo para pressão" in page.locator("#edList").inner_text()
    assert "interferência geométrica nominal do ressalto: 0,04 mm" in page.locator("#edThreadMsg").inner_text()
    page.locator("#edClosureType").select_option("threadSeal")
    page.click("#edMakeThread")
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Anel O-ring')")
    assert "O-ring" in page.locator("#edThreadMsg").inner_text()
    assert "canal, compressão e vedação não são calculados" in page.locator("#edThreadMsg").inner_text()
    page.locator("#edClosureType").select_option("thread")
    page.locator("#edThreadPreset").select_option("m20x2")
    assert page.locator("#edThreadNeckD").input_value() == "20"
    assert page.locator("#edThreadPitch").input_value() == "2"

    print('E2E: fechamentos testados', flush=True)
    # Mantém o cubo selecionado para as verificações de posição e recuperação.
    page.locator('#edList button[data-i="0"]').click()

    print('E2E: cubo selecionado', flush=True)
    # Salva também uma cópia nomeada na biblioteca local de cenas.
    page.locator("#edSceneName").fill("Teste persistência 3D")
    page.click("#edSceneSave")
    page.wait_for_function("document.querySelector('#edSaved').textContent.includes('Teste persistência 3D')", timeout=15000)

    # Abrir uma cena nomeada deve atualizar também a recuperação automática.
    page.locator("#edPx").fill("55")
    page.locator("#edPx").dispatch_event("change")
    page.wait_for_timeout(900)  # aguarda a janela de debounce do autosave (650 ms)
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('Cena salva automaticamente')", timeout=15000)
    page.locator('#edSaved button[data-edact="open"]').click()
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('aberta')", timeout=15000)
    assert page.locator("#edPx").input_value() == "37", "a cena nomeada não restaurou a posição original"

    # Exporta a cena portátil e importa o mesmo arquivo depois de alterar a peça.
    with page.expect_download() as download_info:
        page.click("#edExportJson")
    download = download_info.value
    assert download.suggested_filename.endswith(".henry3d.json")
    # download.path() e um temporario sem extensao; a importacao decide pelo
    # nome do arquivo, entao salva com o nome sugerido antes de reimportar.
    import os, tempfile
    json_path = os.path.join(tempfile.mkdtemp(prefix="henry3d-"), download.suggested_filename)
    download.save_as(json_path)
    page.locator("#edPx").fill("55")
    page.locator("#edPx").dispatch_event("change")
    page.wait_for_timeout(900)  # aguarda a janela de debounce do autosave (650 ms)
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('Cena salva automaticamente')", timeout=15000)
    page.locator("#edFile").set_input_files(json_path)
    page.wait_for_function("document.querySelector('#edMsg').textContent.includes('importada')", timeout=20000)
    assert page.locator("#edPx").input_value() == "37", "o JSON não restaurou a posição exportada"

    print('E2E: JSON importado', flush=True)
    # Oculta o cubo e confirma que continua oculto depois da recarga.
    page.locator('#edList button[data-i="0"]').click()
    page.locator("#edList button[data-edvis]").first.click()
    page.wait_for_function("document.querySelector('#edList button[data-edvis]').textContent==='Exibir'")
    page.wait_for_timeout(1200)  # debounce do autosave (650 ms) + gravacao
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('Cena salva automaticamente')", timeout=15000)
    # A recarga deve reconstruir o objeto e suas transformações.
    page.reload()
    page.wait_for_function("window.__HA", timeout=30000)
    page.wait_for_function("document.querySelector('#edPersistMsg').textContent.includes('recuperada automaticamente')", timeout=20000)
    page.evaluate("window.__HA.sg('ed3d');document.querySelector('[data-g=\\\"ed3d\\\"]').click()")
    page.wait_for_function("document.querySelector('#edList').textContent.includes('Cubo')")
    restored_x = page.locator("#edPx").input_value()
    assert restored_x == "37", f"posição X não foi recuperada: {restored_x!r}"
    assert page.locator("#edList button[data-edvis]").first.inner_text() == "Exibir", "peça oculta voltou visível após reload"
    assert page.evaluate("window.__HA.ED().items[0].root.visible") is False
    print('E2E: peça oculta persistiu após reload', flush=True)

    # Confirma que a cena nomeada também continua disponível depois do reload.
    page.wait_for_function("document.querySelector('#edSaved').textContent.includes('Teste persistência 3D')")
    assert not errors, f"erros JavaScript: {errors[:3]}"
    print("PASSOU: cena nomeada, exportação/importação JSON e recuperação após reload.")
    browser.close()
