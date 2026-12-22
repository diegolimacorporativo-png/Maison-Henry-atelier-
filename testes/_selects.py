"""Compatibilidade dos testes com os selects trocados por botões (PR #44, navegação mobile).

O site esconde todo <select> de 2 a 6 opções e mostra botões no lugar. O Playwright não
escolhe opção em campo invisível, então aqui select_option() passa a mudar o valor direto
na página (e dispara input/change, como o navegador faria) quando o select está escondido.
Campo visível continua com o select_option original.

Uso: `import _selects  # noqa: F401` no topo do teste, depois do import do Playwright.
"""
from playwright.sync_api import Locator, Page

_JS = """(el, a) => {
  const alvo = [].concat(a.valores);
  const ops = [...el.options];
  const marcar = (o) => { o.selected = true; };
  if (!el.multiple) ops.forEach(o => { o.selected = false; });
  let achou = 0;
  ops.forEach((o, i) => {
    const bate = alvo.some(v => o.value === v || o.label === v || o.textContent.trim() === v)
      || a.labels.some(v => o.label === v || o.textContent.trim() === v)
      || a.indices.includes(i);
    if (bate && (el.multiple || achou === 0)) { marcar(o); achou++; }
  });
  if (!achou) throw new Error('select_option: nenhuma opção bate com ' + JSON.stringify(a));
  el.dispatchEvent(new Event('input', {bubbles: true}));
  el.dispatchEvent(new Event('change', {bubbles: true}));
  return ops.filter(o => o.selected).map(o => o.value);
}"""

def _pedido(value, kw):
    if value is None:
        valores = []
    else:
        valores = value if isinstance(value, (list, tuple)) else [value]
    labels = kw.get('label') or []
    labels = labels if isinstance(labels, (list, tuple)) else [labels]
    idx = kw.get('index')
    idx = [] if idx is None else (list(idx) if isinstance(idx, (list, tuple)) else [idx])
    return {'valores': list(valores), 'labels': list(labels), 'indices': idx}

def _escondido(loc):
    try:
        return loc.count() >= 1 and not loc.first.is_visible()
    except Exception:
        return False

_loc_original = Locator.select_option
_pg_original = Page.select_option

def _loc_select(self, value=None, **kw):
    if _escondido(self):
        return self.first.evaluate(_JS, _pedido(value, kw))
    return _loc_original(self, value, **kw)

def _pg_select(self, selector, value=None, **kw):
    loc = self.locator(selector)
    if _escondido(loc):
        return loc.first.evaluate(_JS, _pedido(value, kw))
    return _pg_original(self, selector, value, **kw)

Locator.select_option = _loc_select
Page.select_option = _pg_select
