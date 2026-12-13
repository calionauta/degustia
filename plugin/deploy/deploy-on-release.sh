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
# repo; `--delete` apagaria. O clone fica em ~/repos/degustia.
set -euo pipefail

REPO_URL="${DEGUSTIA_REPO_URL:-https://github.com/calionauta/degustia.git}"
CLONE="${DEGUSTIA_CLONE_DIR:-$HOME/repos/degustia}"
DEST="${DEGUSTIA_DEPLOY_DIR:-$HOME/degustia}"
SERVICE="${DEGUSTIA_SERVICE:-degustia-mcp.service}"
HEALTH="${DEGUSTIA_HEALTH_URL:-http://127.0.0.1:8098/health}"
MARKER="$HOME/.local/state/degustia-mcp/deployed-tag"
SELF="$HOME/bin/degustia-deploy.sh"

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

# Atualiza a cópia instalada do próprio script (o processo em execução segue no
# inode antigo, então o `mv` atômico não corrompe a execução corrente).
if [ -f "$CLONE/plugin/deploy/deploy-on-release.sh" ]; then
  mkdir -p "$(dirname "$SELF")"
  install -m 755 "$CLONE/plugin/deploy/deploy-on-release.sh" "$SELF.tmp"
  mv -f "$SELF.tmp" "$SELF"
fi

echo "$(date -Is) deploy $tag ok (health $got)"
