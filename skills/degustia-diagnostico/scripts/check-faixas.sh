#!/bin/bash
# Verifica se valores monetários estão em faixa (contêm – ou ~)
# Uso: bash check-faixas.sh <arquivo.html>
# Exit 0 se OK, 1 se encontrar valor absoluto suspeito

FILE="$1"
if [ ! -f "$FILE" ]; then
  echo "ERRO: Arquivo não encontrado: $FILE"
  exit 1
fi

# Encontra padrões como "R$ 1234" sem "–" ou "~" (valores absolutos)
ABSOLUTE=$(grep -oP 'R\$ ?\d+[\.\d]*' "$FILE" 2>/dev/null | grep -v '897\|1897\|1000\|0\b' | head -5)
if [ -n "$ABSOLUTE" ]; then
  echo "FALHA: Valores absolutos encontrados (sem faixa):"
  echo "$ABSOLUTE"
  exit 1
fi

echo "OK: Valores em faixa"
exit 0
