#!/usr/bin/env bash
# Atualiza a allowlist de egress da OpenAI do degustia-mcp.
# Os ranges mudam; o doc da OpenAI recomenda atualizar automaticamente.
# Roda como root (edita o env do deploy e reinicia o serviço). Idempotente.
#
# ATENÇÃO (efeito colateral): o restart só acontece quando a allowlist muda —
# mas quando acontece, ele TAMBÉM coloca no ar qualquer código novo que tenha
# sido copiado para o diretório de deploy. Ou seja: um deploy de código pode
# entrar sozinho no próximo ciclo deste timer (00:00 UTC). Isso é aceitável
# (o restart é o mesmo), mas não conte com o timer para deploy: use o comando
# do README e confirme pela versão em /health.
set -euo pipefail

ENV=/home/deploy/.secrets/degustia-mcp.env
URL=https://openai.com/chatgpt-connectors.json

# Postura ABERTA (padrão 2026-10: o MCP é público e gratuito, protege-se por
# rate limit + superfície mínima em modo ANON, não por IP). Com OPEN=1 o timer
# não toca na allowlist — sem isso ele a reescreveria todo dia e fecharia o
# servidor para opencode/Claude/curl de novo.
if grep -q '^DEGUSTIA_MCP_OPEN=1$' "$ENV" 2>/dev/null; then
  echo "postura aberta (DEGUSTIA_MCP_OPEN=1): allowlist intocada"
  exit 0
fi

JSON=$(curl -s -m 20 "$URL" || true)
RANGES=$(printf '%s' "$JSON" | python3 -c \
  "import sys,json;d=json.load(sys.stdin);print(','.join((p.get('ipv4Prefix') or p.get('ipv6Prefix')) for p in d.get('prefixes',[])))" 2>/dev/null || true)
[ -n "$RANGES" ] || { echo "sem ranges; abortando"; exit 0; }

NOVO="DEGUSTIA_MCP_ALLOW_IPS=$RANGES"
ATUAL=$(grep '^DEGUSTIA_MCP_ALLOW_IPS=' "$ENV" || true)
if [ "$NOVO" != "$ATUAL" ]; then
  sed -i '/^DEGUSTIA_MCP_ALLOW_IPS=/d' "$ENV"
  echo "$NOVO" >> "$ENV"
  systemctl restart degustia-mcp
  echo "allowlist atualizada ($(printf '%s' "$RANGES" | tr ',' '\n' | wc -l) ranges); serviço reiniciado"
else
  echo "allowlist já atualizada"
fi
