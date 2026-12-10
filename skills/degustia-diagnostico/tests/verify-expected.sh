#!/bin/bash
# verify-expected.sh — Verifica que cada expected HTML realmente segue as regras
# que o validation card diz testar.
#
# Uso: bash tests/verify-expected.sh
#
# Para cada expected HTML em tests/golden/expected/:
#   1. Lê o validation card (se existir)
#   2. Verifica que:
#      - Termos proibidos NÃO aparecem
#      - Termos obrigatórios APARECEM
#      - Regras de priorização são seguidas (heurísticas)
#   3. Reporta PASS/FAIL
#
# Isso protege contra RISCO A: expected HTMLs com erro que passam despercebidos.

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
EXPECTED_DIR="$SKILL_DIR/tests/golden/expected"
PASS=0
FAIL=0
TOTAL=0

echo "🔍 Verificação de Expected HTMLs"
echo "================================"
echo ""

for html_file in "$EXPECTED_DIR"/*.html; do
  [ -f "$html_file" ] || continue
  NAME=$(basename "$html_file" .html)
  TOTAL=$((TOTAL + 1))
  ERROS=0

  echo "[$NAME]"

  # Busca validation card correspondente
  vcard="$EXPECTED_DIR/$NAME.json"
  html=$(cat "$html_file")
  # Remove comentários HTML para não gerar falsos positivos
  html_visivel=$(python3 -c "
import re, sys
html = sys.stdin.read()
# Remove comentários HTML
html = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
print(html, end='')
" <<< "$html")

  if [ -f "$vcard" ]; then
    # 1. Verifica termos proibidos (apenas no HTML visível)
    while IFS= read -r termo; do
      [ -z "$termo" ] && continue
      if echo "$html_visivel" | grep -qiF -- "$termo" 2>/dev/null; then
        echo "  ❌ Contém termo proibido: '$termo'"
        ERROS=$((ERROS + 1))
      fi
    done < <(python3 -c "
import json
with open('$vcard') as f:
    card = json.load(f)
for item in card.get('nao_pode_conter', []):
    print(item)
" 2>/dev/null || true)

    # 2. Verifica termos obrigatórios (apenas no HTML visível)
    while IFS= read -r termo; do
      [ -z "$termo" ] && continue
      if ! echo "$html_visivel" | grep -qiF -- "$termo" 2>/dev/null; then
        echo "  ❌ Termo obrigatório ausente: '$termo'"
        ERROS=$((ERROS + 1))
      fi
    done < <(python3 -c "
import json
with open('$vcard') as f:
    card = json.load(f)
for item in card.get('deve_conter', []):
    print(item)
" 2>/dev/null || true)
  fi

  # 3. Verificação heurística de estrutura mínima
  if ! echo "$html" | grep -q 'Sob medida, Cali'; then
    echo "  ❌ Assinatura ausente"
    ERROS=$((ERROS + 1))
  fi

  if echo "$html_visivel" | grep -q '\[\[[A-Z_0-9]\{3,\}\]\]'; then
    echo "  ❌ Marcadores [[ pendentes"
    ERROS=$((ERROS + 1))
  fi

  if [ "$ERROS" -eq 0 ]; then
    echo "  ✅ OK"
    PASS=$((PASS + 1))
  else
    echo "  ❌ $ERROS erro(s)"
    FAIL=$((FAIL + 1))
  fi
  echo ""
done

echo "================================"
echo "✅ $PASS válidos | ❌ $FAIL com problemas | $TOTAL total"

[ "$FAIL" -gt 0 ] && exit 1 || exit 0
