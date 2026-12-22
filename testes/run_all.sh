#!/usr/bin/env bash
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-python3}"
# as bibliotecas do CDN (three, jsPDF...) são servidas de cópias locais do npm: a suíte não depende do cdnjs/jsDelivr
RUN=("$PYTHON" testes/rodar_com_cdn_local.py)
LOG_DIR="${TMPDIR:-/tmp}/henry-atelier-tests"
OUT_DIR="${TMPDIR:-/tmp}/henry-atelier-amostras"
mkdir -p "$LOG_DIR" "$OUT_DIR"

echo "== Henry Ateliê | suíte de regressão =="
echo "Raiz: $ROOT"
echo "Logs: $LOG_DIR"
echo "Amostras: $OUT_DIR"

if ! "$PYTHON" -c "import playwright, PIL, numpy, shapely" >/dev/null 2>&1; then
  echo "ERRO: instale: $PYTHON -m pip install playwright pillow numpy shapely"
  exit 2
fi
if ! command -v pdftoppm >/dev/null 2>&1 || ! command -v pdfimages >/dev/null 2>&1; then
  echo "ERRO: instale poppler-utils (pdftoppm e pdfimages) para os testes PDF."
  exit 2
fi

PIDS=()
cleanup() {
  for pid in "${PIDS[@]:-}"; do kill "$pid" 2>/dev/null || true; done
}
trap cleanup EXIT INT TERM

for port in 8765 8768 8769; do
  if [ "$port" -eq 8765 ]; then
    "$PYTHON" testes/servidor_local.py --port "$port" >"$LOG_DIR/server-$port.log" 2>&1 &
  else
    "$PYTHON" testes/servidor_local.py --port "$port" --home >"$LOG_DIR/server-$port.log" 2>&1 &
  fi
  PIDS+=("$!")
done

"$PYTHON" - <<'PY'
import time
import urllib.request
for port in (8765, 8768, 8769):
    url = f"http://127.0.0.1:{port}/atelie.html"
    for _ in range(50):
        try:
            urllib.request.urlopen(url, timeout=1).read(32)
            break
        except Exception:
            time.sleep(.2)
    else:
        raise SystemExit(f"Servidor não iniciou na porta {port}")
PY
if [ "$?" -ne 0 ]; then
  echo "ERRO: servidor local não iniciou."
  exit 2
fi

TESTS=(
  testes/teste_etapa2.py
  testes/teste_etapa3.py
  testes/teste_etapa4.py
  testes/teste_etapa5.py
  testes/teste_etapa6.py
  testes/teste_etapa7_amostras.py
  testes/teste_refino_3d.py
  testes/teste_persistencia_editor_3d.py
  testes/teste_exportacao_malhas.py
  testes/teste_refino_modulos.py
  testes/teste_refino_papel_sangria.py
  testes/teste_fundo_automatico.py
  testes/teste_icone_com_logo.py
  testes/teste_navegacao_artes.py
  testes/teste_textos_curvas.py
  testes/t14.py
  testes/t15.py
  testes/t16.py
  testes/t17.py
  testes/t18.py
  testes/t19.py
  testes/t20.py
  testes/t21.py
  testes/t22.py
  testes/t23.py
  testes/t24.py
  testes/t25_navegacao.py
  testes/t26_paginas.py
  testes/t27_modelo_do_inicio.py
  testes/t28_biblioteca_filtros.py
  testes/t29_serpente_pendente.py
  testes/t30_fluxo_criacao_unificado.py
  testes/teste_berco_inteligente.py
  testes/teste_rotulo_inteligente.py
  testes/teste_projetos_backup.py
  testes/teste_auditoria_3d.py
  testes/teste_rotulos_folha_a4.py
  testes/teste_impressao_central.py
  testes/teste_topo_inclinado.py
  testes/teste_modelos_presente.py
  testes/teste_memoria_impressao.py
  testes/teste_berco_modelos.py
  testes/teste_biblioteca_previa.py
  testes/teste_difusor_spray.py
  testes/teste_minha_arte.py
  testes/teste_molde_dividido_a4.py
  testes/teste_logo_editavel.py
  testes/teste_rotulo_tamanhos.py
  testes/teste_margem_a4_marca.py
  testes/teste_margem_conferencia.py
  testes/teste_impressao_interna.py
  testes/teste_impressao_interna_social.py
  testes/teste_pdf_casa_rotulos.py
  testes/teste_botoes_selects.py
)

PASS=0
SKIP=0
FAIL=0
for test in "${TESTS[@]}"; do
  name="$(basename "$test" .py)"
  log="$LOG_DIR/$name.log"
  echo
  echo "==> $test"
  case "$name" in
    t25_navegacao)
      HA_URL="http://127.0.0.1:8768/" "${RUN[@]}" "$test" >"$log" 2>&1
      code=$?
      ;;
    t26_paginas)
      HA_URL="http://127.0.0.1:8769/" "${RUN[@]}" "$test" >"$log" 2>&1
      code=$?
      ;;
    t27_modelo_do_inicio)
      HA_URL="http://127.0.0.1:8765/criar?ha-test" "${RUN[@]}" "$test" >"$log" 2>&1
      code=$?
      ;;
    t28_biblioteca_filtros)
      HA_URL="http://127.0.0.1:8768/" "${RUN[@]}" "$test" >"$log" 2>&1
      code=$?
      ;;
    teste_etapa7_amostras)
      HA_TEST_OUTPUT="$OUT_DIR" "${RUN[@]}" "$test" >"$log" 2>&1
      code=$?
      ;;
    *)
      "${RUN[@]}" "$test" >"$log" 2>&1
      code=$?
      ;;
  esac
  cat "$log"
  if [ "$code" -eq 0 ] && grep -q '^ADIADO:' "$log"; then
    SKIP=$((SKIP + 1))
    echo "RESULTADO: ADIADO (pendência conhecida; sem reprovação)"
  elif [ "$code" -eq 0 ] && ! grep -Eq 'FALHOU|FALHA ' "$log"; then
    PASS=$((PASS + 1))
    echo "RESULTADO: PASSOU"
  else
    FAIL=$((FAIL + 1))
    echo "RESULTADO: FALHOU (código $code; log: $log)"
  fi
done

echo
echo "== AUDITORIA MOBILE 390x844 =="
MOBILE_LOG="$LOG_DIR/auditoria-mobile.log"
if "$PYTHON" testes/auditoria_celular.py >"$MOBILE_LOG" 2>&1; then
  cat "$MOBILE_LOG"
else
  cat "$MOBILE_LOG"
  FAIL=$((FAIL + 1))
  echo "RESULTADO: FALHOU (auditoria mobile não concluiu)"
fi

echo
echo "== RESUMO =="
echo "Scripts aprovados: $PASS"
echo "Scripts adiados: $SKIP"
echo "Scripts com falha: $FAIL"
echo "Amostras geradas em: $OUT_DIR"
[ "$FAIL" -eq 0 ]
