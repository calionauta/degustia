#!/usr/bin/env bash
# Deploy do degustia-mcp a partir da última TAG do repo público.
#
# Roda por `degustia-mcp-deploy.timer` a cada 15 min e sai em silêncio quando
# não há tag nova. Sai != 0 (e o journal guarda) quando o restart não chegou a
# responder /health com a versão da tag — nesse caso o marker NÃO avança, então
# a próxima execução tenta de novo.
#
# O diretório de deploy não é clone: é árvore sincronizada por rsync SEM
# `--delete`. O diretório da skill guarda artefato de runtime que não está no
# repo; `--delete` apagaria.
#
# O clone de máquina mora em ~/.local/share/degustia-deploy/repo, NUNCA em
# ~/repos/degustia: o script troca de tag com `switch --force`, e apontá-lo para
# um checkout humano come commits locais (ou deixa o checkout em HEAD
# desanexado — aconteceu em 2026-12-13).
#
# O script NÃO se atualiza sozinho. Já foi assim e o efeito foi o oposto do
# esperado: um deploy reiniciava a cópia instalada com a versão da TAG, apagando
# melhoria que ainda não tinha sido cortada em release. Mudou o script? `install
# -m 755 plugin/deploy/deploy-on-release.sh ~/bin/degustia-deploy.sh` e commite.
set -euo pipefail

REPO_URL="${DEGUSTIA_REPO_URL:-https://github.com/calionauta/degustia.git}"
CLONE="${DEGUSTIA_CLONE_DIR:-$HOME/.local/share/degustia-deploy/repo}"
DEST="${DEGUSTIA_DEPLOY_DIR:-$HOME/.local/share/degustia-deploy/live}"
SERVICE="${DEGUSTIA_SERVICE:-degustia-mcp.service}"
HEALTH="${DEGUSTIA_HEALTH_URL:-http://127.0.0.1:8098/health}"
MARKER="$HOME/.local/state/degustia-mcp/deployed-tag"

force=0
case "${1:-}" in
  --force) force=1 ;;
  "") ;;
  *) echo "uso: $0 [--force]" >&2; exit 2 ;;
esac

[ -d "$CLONE/.git" ] || git clone --quiet "$REPO_URL" "$CLONE"
git -C "$CLONE" fetch --quiet --tags --force origin

tag=$(git -C "$CLONE" tag --list 'v*' --sort=-v:refname | head -1)
if [ -z "$tag" ]; then
  echo "nenhuma tag v* em $REPO_URL" >&2
  exit 1
fi
if [ "$force" -eq 0 ] && [ "$tag" = "$(cat "$MARKER" 2>/dev/null || true)" ]; then
  exit 0
fi

git -C "$CLONE" switch --quiet --force --detach "$tag"
mkdir -p "$DEST/plugin" "$DEST/skills/degustia-diagnostico"
rsync -a --exclude '__pycache__' --exclude 'tests' \
  "$CLONE/plugin/" "$DEST/plugin/"
rsync -a --exclude '__pycache__' --exclude 'tests' --exclude 'degustia-output' \
  "$CLONE/skills/degustia-diagnostico/" "$DEST/skills/degustia-diagnostico/"

sudo -n systemctl restart "$SERVICE"

want="${tag#v}"
got=""
for _ in $(seq 1 30); do
  sleep 1
  got=$(curl -fsS -m 2 "$HEALTH" 2>/dev/null \
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("versao",""))' \
      2>/dev/null || true)
  [ "$got" = "$want" ] && break
done

if [ "$got" != "$want" ]; then
  echo "$(date -Is) ERRO: tag $tag não respondeu em /health (esperado $want, obtido '${got}')" >&2
  exit 1
fi

mkdir -p "$(dirname "$MARKER")"
printf '%s\n' "$tag" >"$MARKER"

echo "$(date -Is) deploy $tag ok (health $got)"
