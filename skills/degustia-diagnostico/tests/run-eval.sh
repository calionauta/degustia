#!/bin/bash
# run-eval.sh — Roda bateria de testes contra golden + regressão transcripts.
#
# Uso: bash tests/run-eval.sh
#
# Para cada transcript em tests/golden/transcript-* e regressao-*:
#   1. Verifica validation card em tests/golden/expected/
#   2. Roda validate_report.py contra os checks (se houver HTML esperado)
#   3. Verifica termos proibidos
#
# Nota: os cards de `regressao-*` são checados por PRESENÇA de termo (grep) sobre
# o HTML esperado. Para prosa de relatório isso vale como *refusal-shape check*
# (termos proibidos / topologia), não como prova de que a regra funciona — quem
# prova isso é red-proof.py.

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
GOLDEN_DIR="$SKILL_DIR/tests/golden"
EXPECTED_DIR="$GOLDEN_DIR/expected"
PASS=0
FAIL=0
TOTAL=0

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "🧪 DegustIA Eval Suite"
echo "========================"
echo ""

# Verifica python3
if ! command -v python3 &> /dev/null; then
  echo -e "${RED}ERRO: python3 não encontrado${NC}"
  exit 1
fi

# Garante dependências
python3 -c "import yaml, pydantic" 2>/dev/null || {
  echo -e "${YELLOW}Instalando dependências...${NC}"
  pip3 install pyyaml pydantic --quiet 2>/dev/null || true
}

echo -e "${YELLOW}[recommendation-policy]${NC}"
python3 "$SKILL_DIR/tests/validate-recommendation-policy.py"
echo ""

run_test() {
  local transcript="$1"
  local basename
  basename=$(basename "$transcript" .txt)
  TOTAL=$((TOTAL + 1))

  # Extrai tipo (padrão: encorpado)
  local tipo
  # `grep` returns 1 when the optional metadata is absent. With `set -e` and
  # `pipefail`, preserve that expected case so the documented fallback applies.
  tipo=$(grep "^Tipo:" "$transcript" 2>/dev/null | sed 's/Tipo: *//' || true)
  tipo=${tipo:-encorpado}

  # Busca validation card: expected/<basename>.json
  local vcard="$EXPECTED_DIR/$basename.json"
  if [ ! -f "$vcard" ]; then
    echo -e "  ${YELLOW}⚠️  $basename: sem validation card — pulando${NC}"
    return
  fi

  echo -e "${YELLOW}[$basename]${NC}"

  # Verifica termos proibidos no próprio transcript (meta-checagem)
  local erros=0
  local nao_pode
  nao_pode=$(python3 -c "
import json
with open('$vcard') as f:
    card = json.load(f)
for item in card.get('nao_pode_conter', []):
    print(item)
" 2>/dev/null || true)

  # Se houver HTML esperado, valida estrutura
  local expected_html="$EXPECTED_DIR/$(echo "$basename" | sed 's/^regressao-//;s/^transcript-//').html"
  if [ ! -f "$expected_html" ]; then
    expected_html=""
  fi

  if [ -n "$expected_html" ]; then
    # Validação estrutural básica
    if python3 "$SKILL_DIR/scripts/validate_report.py" "$expected_html" --tipo "$tipo" 2>/dev/null; then
      echo -e "  ${GREEN}✅ validate_report.py${NC}"
    else
      echo -e "  ${RED}❌ validate_report.py falhou${NC}"
      erros=$((erros + 1))
    fi
  fi

  # Verifica termos proibidos (se tiver HTML esperado)
  if [ -n "$expected_html" ]; then
    while IFS= read -r termo; do
      [ -z "$termo" ] && continue
      if grep -qi "$termo" "$expected_html" 2>/dev/null; then
        echo -e "  ${RED}❌ Contém termo proibido: '$termo'${NC}"
        erros=$((erros + 1))
      fi
    done <<< "$nao_pode"
  fi

  # Verifica termos obrigatórios
  local deve_conter
  deve_conter=$(python3 -c "
import json
with open('$vcard') as f:
    card = json.load(f)
for item in card.get('deve_conter', []):
    print(item)
" 2>/dev/null || true)

  if [ -n "$expected_html" ]; then
    while IFS= read -r termo; do
      [ -z "$termo" ] && continue
      if ! grep -qi "$termo" "$expected_html" 2>/dev/null; then
        echo -e "  ${RED}❌ Termo obrigatório ausente: '$termo'${NC}"
        erros=$((erros + 1))
      fi
    done <<< "$deve_conter"
  fi

  # Warning if no expected HTML but validation card has terms
  if [ -z "$expected_html" ] && { [ -n "$nao_pode" ] || [ -n "$deve_conter" ]; }; then
    echo -e "  ${YELLOW}⚠️  Sem HTML esperado — validação diferida${NC}"
    echo -e "     Gere com: python3 tests/harness/regressao-harness.py tests/golden/$basename.txt"
  fi

  if [ "$erros" -eq 0 ]; then
    echo -e "  ${GREEN}✅ Todos os checks passaram${NC}"
    PASS=$((PASS + 1))
  else
    echo -e "  ${RED}❌ $erros falha(s)${NC}"
    FAIL=$((FAIL + 1))
  fi
  echo ""
}

# Roda todos os transcripts (golden + regressão)
for transcript in "$GOLDEN_DIR"/transcript-*.txt "$GOLDEN_DIR"/regressao-*.txt; do
  [ -f "$transcript" ] && run_test "$transcript"
done

echo "========================"
echo -e "${GREEN}✅ $PASS passaram${NC} ${RED}❌ $FAIL falharam${NC} de $TOTAL testes"

# Lista regras cobertas pelas fixtures de regressão
echo ""
echo "📋 Regras cobertas por fixtures de regressão:"
for vcard in "$EXPECTED_DIR"/regressao-*.json; do
  [ -f "$vcard" ] || continue
  echo ""
  echo "--- $(basename "$vcard" .json) ---"
  python3 -c "
import json
with open('$vcard') as f:
    card = json.load(f)
for r in card.get('regras_testadas', []):
    print(f'  • {r}')
" 2>/dev/null || true
done

[ "$FAIL" -gt 0 ] && exit 1 || exit 0
