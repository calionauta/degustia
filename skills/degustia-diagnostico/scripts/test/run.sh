#!/bin/bash
# Resolve paths relative to the script's location, regardless of how it's invoked
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$SKILL_DIR" || exit 1

echo "=== Test Suite ==="
echo ""
PASS=0
FAIL=0

echo "--- validate-markers.sh ---"
bash scripts/validate-markers.sh scripts/test/fixtures/clean.html && PASS=$((PASS+1)) || FAIL=$((FAIL+1))
bash scripts/validate-markers.sh scripts/test/fixtures/dirty.html && FAIL=$((FAIL+1)) || PASS=$((PASS+1))
bash scripts/validate-markers.sh scripts/test/fixtures/empty.html && PASS=$((PASS+1)) || FAIL=$((FAIL+1))
echo ""

echo "--- validate-report.sh ---"
bash scripts/validate-report.sh scripts/test/fixtures/clean.html && PASS=$((PASS+1)) || FAIL=$((FAIL+1))
bash scripts/validate-report.sh scripts/test/fixtures/dirty.html && FAIL=$((FAIL+1)) || PASS=$((PASS+1))
echo ""

echo "--- recommendation policy (sem blocklist hardcoded) ---"
set +e
POLICY_OUTPUT=$(python3 tests/validate-recommendation-policy.py 2>&1)
POLICY_STATUS=$?
set -e
if [ "$POLICY_STATUS" -eq 0 ]; then
  echo "OK: política de recomendação (varredura por tag, sem blocklist hardcoded) verificada"
  PASS=$((PASS+1))
else
  echo "FALHA: política de recomendação não cumpre os requisitos"
  echo "$POLICY_OUTPUT"
  FAIL=$((FAIL+1))
fi
echo ""

echo "--- validator sem blocklist (Twenty deve passar; prioridade é o catálogo) ---"
set +e
TWENTY_OUTPUT=$(python3 scripts/validate_report.py scripts/test/fixtures/forbidden-tool.html --tipo sutil 2>&1)
TWENTY_STATUS=$?
set -e
if [ "$TWENTY_STATUS" -ne 0 ] && [[ "$TWENTY_OUTPUT" == *"não está no catálogo e não tem URL verificada"* ]]; then
  echo "OK: validator ainda rejeita ferramentas fora do catálogo e sem URL verificada"
  PASS=$((PASS+1))
else
  echo "FALHA: validator deveria rejeitar 'Twenty' por ausência de catálogo/URL"
  echo "$TWENTY_OUTPUT"
  FAIL=$((FAIL+1))
fi
echo ""

echo "Resultados: $PASS passaram, $FAIL falharam"

[ "$FAIL" -eq 0 ] && exit 0 || exit 1
