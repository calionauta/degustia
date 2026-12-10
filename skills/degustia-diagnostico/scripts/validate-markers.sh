#!/bin/bash
# Verifica se o arquivo HTML contém marcadores [[ não preenchidos
# Uso: bash validate-markers.sh <arquivo.html>
# Exit 0 se OK, 1 se encontrar [[ pendentes

FILE="$1"
if [ ! -f "$FILE" ]; then
  echo "ERRO: Arquivo não encontrado: $FILE"
  exit 1
fi

PENDING=$(grep -o '\[\[[A-Z_0-9]*\]\]' "$FILE" 2>/dev/null | wc -l)
if [ "$PENDING" -gt 0 ]; then
  echo "FALHA: $PENDING marcadores [[ pendentes no relatório"
  grep -o '\[\[[A-Z_0-9]*\]\]' "$FILE" 2>/dev/null | head -5
  exit 1
fi

echo "OK: Nenhum marcador [[ pendente"
exit 0
