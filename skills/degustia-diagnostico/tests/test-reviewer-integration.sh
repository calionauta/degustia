#!/bin/bash
# test-reviewer-integration.sh — Testa validate_report.py com --reviewer-json
#
# Gera dados mock, roda o script e verifica os exit codes esperados.
# Uso: bash tests/test-reviewer-integration.sh
# Exit 0 se todos os cenários passarem, 1 se algum falhar.

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PASS=0
FAIL=0
TOTAL=0

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

TEMP_DIR=$(mktemp -d)
trap 'rm -rf "$TEMP_DIR"' EXIT

echo -e "${YELLOW}🧪 Teste de integração: validate_report.py --reviewer-json${NC}"
echo "================================================================"
echo ""

run_scenario() {
    local name="$1"
    local reviewer_json="$2"
    local html_content="$3"
    local expected_exit="$4"
    TOTAL=$((TOTAL + 1))

    echo -e "${YELLOW}[$name]${NC}"

    # Escreve arquivos
    echo "$reviewer_json" > "$TEMP_DIR/reviewer.json"
    echo "$html_content" > "$TEMP_DIR/output.html"

    # Roda o script
    set +e
    python3 "$SKILL_DIR/scripts/validate_report.py" \
        "$TEMP_DIR/output.html" \
        --tipo encorpado \
        --reviewer-json "$TEMP_DIR/reviewer.json" \
        > "$TEMP_DIR/stdout.txt" 2>&1
    actual_exit=$?
    set -e

    if [ "$actual_exit" -eq "$expected_exit" ]; then
        echo -e "  ${GREEN}✅ Exit $actual_exit (esperado: $expected_exit)${NC}"
        PASS=$((PASS + 1))
    else
        echo -e "  ${RED}❌ Exit $actual_exit (esperado: $expected_exit)${NC}"
        echo "  Saída:"
        sed 's/^/    /' "$TEMP_DIR/stdout.txt"
        FAIL=$((FAIL + 1))
    fi
    echo ""
}

# ── Cenário 1: Revisor aprovou (status: approved) ──
run_scenario \
    "Revisor aprovou" \
    '{"reviewer":"factual","status":"approved","summary":"Tudo ok","warnings":[],"tools_checked":[{"name":"ChatGPT","url":"https://chat.openai.com","http_status":200,"free_plan_available":true}]}' \
    '<!DOCTYPE html><html lang="pt-br"><body><a href="https://chat.openai.com">ChatGPT</a><p>Sob medida, Cali</p></body></html>' \
    2  # exit 2 porque tem warning de "Nenhum blockquote" (válido)

# ── Cenário 2: Revisor bloqueou (status: blocked) ──
run_scenario \
    "Revisor bloqueou" \
    '{"reviewer":"factual","status":"blocked","summary":"Ferramenta inexistente","warnings":[{"severity":"🔴","type":"ferramenta_inexistente","issue":"Ferramenta X nao existe","recommendation":"Substituir"}]}' \
    '<!DOCTYPE html><html lang="pt-br"><body><p>Sob medida, Cali</p></body></html>' \
    1  # exit 1 porque blocked gera erro

# ── Cenário 3: Link quebrado (HTTP 404) ──
run_scenario \
    "Link quebrado" \
    '{"reviewer":"factual","status":"warnings","summary":"Link com erro","warnings":[],"tools_checked":[{"name":"ToolX","url":"https://toolx-exemplo.com","http_status":404,"free_plan_available":false}]}' \
    '<!DOCTYPE html><html lang="pt-br"><body><a href="https://toolx-exemplo.com">ToolX</a><p>Sob medida, Cali</p></body></html>' \
    2  # exit 2 porque tem warnings

# ── Cenário 4: JSON inválido ──
run_scenario \
    "JSON invalido" \
    'isto não é json' \
    '<!DOCTYPE html><html lang="pt-br"><body><p>Sob medida, Cali</p></body></html>' \
    2  # exit 2 porque JSON inválido gera warning, não erro

# ── Cenário 5: Plano gratuito indisponível ──
run_scenario \
    "Plano gratuito indisponivel" \
    '{"reviewer":"factual","status":"warnings","summary":"Free plan ended","warnings":[],"tools_checked":[{"name":"ToolY","url":"https://tooly-exemplo.com","http_status":200,"free_plan_available":false}]}' \
    '<!DOCTYPE html><html lang="pt-br"><body><a href="https://tooly-exemplo.com">ToolY</a><p>Sob medida, Cali</p></body></html>' \
    2  # exit 2 porque free_plan_available=false gera warning

echo "================================================================"
echo -e "${GREEN}✅ $PASS passaram${NC} ${RED}❌ $FAIL falharam${NC} de $TOTAL cenários"

[ "$FAIL" -gt 0 ] && exit 1 || exit 0
