#!/bin/bash
# Verifica estrutura mínima do relatório HTML + palavras proibidas + conteúdo genérico
# Uso: bash validate-report.sh <arquivo.html>
# Exit 0 se OK, 1 se encontrar problemas

FILE="$1"
FAIL=0
WARN=0

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VALIDACAO="$SKILL_DIR/references/validacao.yaml"

if [ ! -f "$FILE" ]; then
  echo "ERRO: Arquivo não encontrado: $FILE"
  exit 1
fi

carregar_lista() {
  local key="$1"
  awk -v key="$key" '
    $0 ~ "^"key":" { inlist=1; next }
    inlist && /^[a-z]/ { inlist=0; next }
    inlist && /^- / { gsub(/^- "|"$/, ""); print }
  ' "$VALIDACAO"
}

echo "--- Estrutura ---"
grep -q '<!DOCTYPE html>' "$FILE" && echo "  ✅ DOCTYPE" || { echo "  ❌ DOCTYPE"; FAIL=1; }
grep -q '</html>' "$FILE" && echo "  ✅ Fechamento html" || { echo "  ❌ Fechamento html"; FAIL=1; }
grep -q 'Sob medida, Cali' "$FILE" && echo "  ✅ Assinatura" || { echo "  ❌ Assinatura"; FAIL=1; }
grep -q 'lang="pt-br"' "$FILE" && echo "  ✅ lang=pt-br" || { echo "  ❌ lang=pt-br"; FAIL=1; }
if grep -q '\[\[[A-Z_0-9]*\]\]' "$FILE"; then
  echo "  ❌ Marcadores [[ pendentes"
  FAIL=1
else
  echo "  ✅ Sem marcadores pendentes"
fi

echo "--- Palavras/instruções proibidas no texto ---"
carregar_lista "padroes_proibidos" > /tmp/diag_proibidas.txt
while IFS= read -r PATTERN; do
  [ -z "$PATTERN" ] && continue
  if grep -qi "$PATTERN" "$FILE" > /dev/null 2>&1; then
    echo "  ❌ Contém padrão proibido: '$PATTERN'"
    FAIL=1
  fi
done < /tmp/diag_proibidas.txt
rm -f /tmp/diag_proibidas.txt
[ "$FAIL" -eq 0 ] && echo "  ✅ Sem instruções proibidas no texto do relatório"

echo "--- Conteúdo genérico (anti-bullshit) ---"
carregar_lista "palavras_genericas" > /tmp/diag_genericas.txt
while IFS= read -r WORD; do
  [ -z "$WORD" ] && continue
  if grep -qi "$WORD" "$FILE" > /dev/null 2>&1; then
    echo "  ⚠️  Palavra genérica encontrada: '$WORD'"
    WARN=1
  fi
done < /tmp/diag_genericas.txt
rm -f /tmp/diag_genericas.txt

carregar_lista "placeholders_residuais" > /tmp/diag_ph.txt
while IFS= read -r PH; do
  [ -z "$PH" ] && continue
  if grep -q "$PH" "$FILE" > /dev/null 2>&1; then
    echo "  ⚠️  Placeholder residual: '$PH'"
    WARN=1
  fi
done < /tmp/diag_ph.txt
rm -f /tmp/diag_ph.txt

if [ "$WARN" -eq 0 ]; then
  echo "  ✅ Nenhum conteúdo genérico detectado"
fi

echo ""
if [ "$FAIL" -eq 0 ] && [ "$WARN" -eq 0 ]; then
  echo "✅ Relatório válido"
  exit 0
elif [ "$FAIL" -eq 0 ] && [ "$WARN" -gt 0 ]; then
  echo "⚠️  Relatório válido com avisos (revisar recomendações genéricas ou placeholders)"
  exit 0
else
  echo "❌ Relatório com problemas"
  exit 1
fi
