"""Regressão: ações de criação da vitrine 3D usam o estúdio unificado /criar."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright
import os

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
BASE = os.environ.get("HA_URL", "http://127.0.0.1:8768/")
fails = []

def ok(name, cond, info=""):
    print(("PASSOU " if cond else "FALHOU ") + name + (f" — {info}" if info else ""))
    if not cond:
        fails.append(name)

# Os três modelos 3D de destaque não podem encaminhar para páginas de
# produto/molde individuais. O clique deve abrir o estúdio geral de embalagens.
calls = re.findall(r"capStand\([\s\S]*?\},\s*[-\d.]+,\s*'([^']+)'\);", HTML)
ok("Todos os modelos 3D de destaque levam a /criar",
   len(calls) == 3 and all(url == "/criar" for url in calls), calls)

# O CTA de Rótulos & Tags também é uma ação de criação e usa o estúdio unificado.
zone = re.search(r"rotulos:\s*\{[\s\S]*?cta:'([^']+)'[\s\S]*?href:SITE\s*\+\s*'([^']+)'", HTML)
ok("CTA Rótulos & Tags direciona para Criar embalagem",
   bool(zone) and zone.group(1) == "Criar embalagem" and zone.group(2) == "/criar",
   zone.groups() if zone else "bloco rotulos não encontrado")

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="domcontentloaded")
    page.wait_for_timeout(1800)
    intro = page.locator(".intro-cta")
    ok("CTA principal da abertura abre /criar",
       intro.count() == 1 and intro.get_attribute("href") == "/criar",
       intro.get_attribute("href") if intro.count() else "CTA ausente")

    page.locator('#dock button[data-zone="rotulos"]').click()
    page.wait_for_timeout(500)
    cta = page.locator("#z-cta")
    ok("Botão de criação na área Rótulos abre /criar",
       cta.get_attribute("href") == "/criar" and cta.inner_text().strip().casefold() == "criar embalagem",
       (cta.get_attribute("href"), cta.inner_text().strip()))

    ok("A vitrine não apresenta erro JavaScript", not errors, errors[:3])
    browser.close()

assert not fails, f"{len(fails)} falha(s): {fails}"
print("PASSOU: fluxo de criação unificado na abertura 3D")
