#!/usr/bin/env python3
"""Roda um teste do Playwright servindo as bibliotecas do CDN (three, jsPDF, QR, opentype, pdf.js)
a partir de cópias locais, para a suíte não depender de internet nem do cdnjs/jsDelivr.

Uso: python3 testes/rodar_com_cdn_local.py testes/teste_xxx.py
(também ativa testes/_selects.py: rodar o teste direto, sem este executor, não funciona em select escondido)

As cópias vêm do npm, nas mesmas versões que js/carregador.js pede, e ficam em testes/.cdn-cache
(HA_CDN_DIR aponta para outra pasta com node_modules, se preferir). Se não houver npm nem cópias,
o teste roda normalmente, falando com o CDN real. Um teste que bloqueia o CDN de propósito
(ex.: teste_etapa5) continua bloqueando: a rota dele é registrada depois e tem prioridade.
"""
import os, re, runpy, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get('HA_CDN_DIR') or os.path.join(RAIZ, 'testes', '.cdn-cache')
NM = os.path.join(CACHE, 'node_modules') + os.sep
PACOTES = ['three@0.128.0', 'jspdf@2.5.1', 'qrcode-generator@1.4.4', 'opentype.js@1.3.4', 'pdfjs-dist@2.16.105']
ARQUIVOS = {  # sufixo da URL do CDN -> arquivo dentro de node_modules
    r'three\.js/r128/three\.min\.js': 'three/build/three.min.js',
    r'three@0\.128\.0/build/three\.min\.js': 'three/build/three.min.js',
    r'three@0\.128\.0/examples/js/(.+)': lambda g: 'three/examples/js/' + g[0],
    r'jspdf/2\.5\.1/jspdf\.umd\.min\.js': 'jspdf/dist/jspdf.umd.min.js',
    r'jspdf@2\.5\.1/dist/jspdf\.umd\.min\.js': 'jspdf/dist/jspdf.umd.min.js',
    r'qrcode-generator/1\.4\.4/qrcode\.min\.js': 'qrcode-generator/qrcode.js',
    r'qrcode-generator@1\.4\.4/qrcode\.js': 'qrcode-generator/qrcode.js',
    r'opentype\.js/1\.3\.4/opentype\.min\.js': 'opentype.js/dist/opentype.min.js',
    r'opentype\.js@1\.3\.4/dist/opentype\.min\.js': 'opentype.js/dist/opentype.min.js',
    r'pdf\.js/2\.16\.105/pdf\.min\.js': 'pdfjs-dist/build/pdf.min.js',
    r'pdf\.js/2\.16\.105/pdf\.worker\.min\.js': 'pdfjs-dist/build/pdf.worker.min.js',
    r'pdfjs-dist@2\.16\.105/build/pdf\.min\.js': 'pdfjs-dist/build/pdf.min.js',
    r'pdfjs-dist@2\.16\.105/build/pdf\.worker\.min\.js': 'pdfjs-dist/build/pdf.worker.min.js',
}
CDN = re.compile(r'https://(cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net)/')

def preparar():
    """Garante as cópias locais. Devolve True se existem."""
    if os.path.exists(NM + 'three/build/three.min.js') and os.path.exists(NM + 'jspdf/dist/jspdf.umd.min.js'):
        return True
    if not shutil.which('npm'):
        print('AVISO: sem npm e sem cópias locais; o teste vai usar o CDN real.', file=sys.stderr)
        return False
    os.makedirs(CACHE, exist_ok=True)
    r = subprocess.run(['npm', 'install', '--prefix', CACHE, '--no-audit', '--no-fund', '--silent'] + PACOTES,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print('AVISO: npm install falhou; o teste vai usar o CDN real.\n' + r.stderr[-300:], file=sys.stderr)
        return False
    return True

def arquivo_local(url):
    u = url.split('?')[0]
    for padrao, destino in ARQUIVOS.items():
        g = re.search(padrao + r'$', u)
        if g:
            return NM + (destino(g.groups()) if callable(destino) else destino)
    return None

def instalar_rota(ctx):
    if getattr(ctx, '_cdn_local', False):
        return
    def atende(r):
        f = arquivo_local(r.request.url)
        if f and os.path.exists(f):
            r.fulfill(path=f, content_type='application/javascript', headers={'access-control-allow-origin': '*'})
        else:
            r.fallback()  # fontes e o resto seguem para a rede (ou para a rota do próprio teste)
    ctx.route(CDN, atende)
    ctx._cdn_local = True

def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    if preparar():
        from playwright.sync_api import Browser
        nova_ctx, nova_pg = Browser.new_context, Browser.new_page
        def new_context(self, *a, **k):
            c = nova_ctx(self, *a, **k); instalar_rota(c); return c
        def new_page(self, *a, **k):
            p = nova_pg(self, *a, **k); instalar_rota(p.context); return p
        Browser.new_context, Browser.new_page = new_context, new_page
    import _selects  # noqa: F401  select escondido pelos botões do #44: select_option muda o valor direto
    alvo = os.path.abspath(sys.argv[1])
    sys.argv = sys.argv[1:]
    sys.path.insert(0, os.path.dirname(alvo))
    runpy.run_path(alvo, run_name='__main__')

if __name__ == '__main__':
    main()
