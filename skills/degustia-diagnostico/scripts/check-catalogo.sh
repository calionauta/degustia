#!/usr/bin/env bash
# check-catalogo.sh — o ÚNICO comando para validar o catálogo de ferramentas.
#
# Existe porque "rodar 4 comandos na ordem certa" é instrução que LLM (e humano)
# pula. Aqui a ordem é a correta, a saída é curta, e QUALQUER falha retorna
# exit != 0 — que é o que faz um agente parar em vez de seguir.
#
# Uso:
#   ./scripts/check-catalogo.sh          # valida (exit 1 se algo falhar)
#   ./scripts/check-catalogo.sh --fix    # regenera index.json antes de validar
#
# Saída: uma linha ✅/❌ por gate. Nada de parede de texto.
set -uo pipefail
cd "$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)" || exit 1

FIX=0
[ "${1:-}" = "--fix" ] && FIX=1
FAIL=0

step() { printf '  %-42s' "$1"; }
ok()   { printf '✅\n'; }
bad()  { printf '❌ %s\n' "$1"; FAIL=1; }

if [ "$FIX" = 1 ]; then
  step "regenerando index.json"
  if python3 scripts/build-index.py > /tmp/cc-fix.log 2>&1; then ok; else bad "$(tail -1 /tmp/cc-fix.log)"; fi
fi

step "index.json sincronizado com os .md"
if python3 scripts/build-index.py --check > /tmp/cc-bi.log 2>&1; then ok
else bad "$(tail -2 /tmp/cc-bi.log | tr '\n' ' ')"; fi

step "schema docs em sincronia"
if python3 scripts/build-schema-docs.py --check > /tmp/cc-bs.log 2>&1; then ok
else bad "$(tail -1 /tmp/cc-bs.log)"; fi

step "sem drift .md <-> index.json"
if python3 scripts/check-drift.py > /tmp/cc-drift.log 2>&1; then ok
else bad "$(grep -E '^  •' /tmp/cc-drift.log | head -3 | tr '\n' ' ')"; fi

step "política de recomendação (regras)"
if python3 tests/validate-recommendation-policy.py > /tmp/cc-policy.log 2>&1; then ok
else bad "$(grep -E 'AssertionError' /tmp/cc-policy.log | head -1 | cut -c1-160)"; fi

step "suíte da skill"
if python3 -m pytest tests/ -q > /tmp/cc-pytest.log 2>&1; then
  ok
else bad "$(tail -1 /tmp/cc-pytest.log)"; fi

step "precisão do ranker"
if python3 tests/eval-rank-precision.py > /tmp/cc-rank.log 2>&1; then ok
else bad "$(grep -E 'Precisão' /tmp/cc-rank.log | tail -1)"; fi

echo
if [ "$FAIL" = 0 ]; then
  echo "✅ Catálogo válido. Pode commitar."
  exit 0
fi
echo "❌ Catálogo INVÁLIDO — NÃO commite."
echo
echo "   Se o problema for só 'index.json dessincronizado':"
echo "     ./scripts/check-catalogo.sh --fix"
echo "   Se for regra de curadoria (duplicata, nivel, tag, relação):"
echo "     veja references/MANUTENCAO.md#como-adicionar-uma-ferramenta-ao-catálogo"
exit 1
