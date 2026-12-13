# Deploy do `degustia-mcp` (server.calionauta.com)

**Status: NO AR** — `https://degustia-mcp.calionauta.com/mcp`
(systemd ativo, Caddy roteando, DNS + túnel configurados em 06/out/2026).

Este runbook reflete o que foi **de fato executado** (a infra real difere do
primeiro esboço). Guarde os gotchas — eles custam tempo.

## O que já está feito

| Peça | Onde |
|---|---|
| Código | `~/.local/share/degustia-deploy/live/` — deploy output (`plugin/` + `skills/degustia-diagnostico/`), não é checkout |
| Secrets | `/home/deploy/.secrets/degustia-mcp.env` (chmod 600) |
| Serviço | `/etc/systemd/system/degustia-mcp.service` (bind `127.0.0.1:8098`) |
| Ingress | `/home/deploy/Caddyfile.final` → host `degustia-mcp.calionauta.com` → `127.0.0.1:8098` |
| DNS | CNAME `degustia-mcp.calionauta.com` → `<tunnel>.cfargotunnel.com` (proxied) |
| Túnel | config **remoto** (`/home/deploy/.tunnel-config.json`) com o hostname |

## Gotchas (importantes)

1. **O túnel é gerenciado REMOTAMENTE.** Editar `/etc/cloudflared/config.yml`
   **não** basta — o edge sobrescreve com a config remota. Para adicionar hostname:
   edite `/home/deploy/.tunnel-config.json` e faça `PUT` via API (ou use
   `~/bin/update-tunnel.sh`). Confirme no log: `docker logs cloudflared | grep "Updated to new configuration"`.
2. **O Caddy lê `/home/deploy/Caddyfile.final`** (montado em `/etc/caddy/Caddyfile`),
   **não** `/opt/ingress/Caddyfile`. Reload: `docker exec ingress caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile`.
3. **Token Cloudflare tem restrição de IP** e o server resolve por IPv6 → use
   **`curl -4`** nas chamadas à API, senão dá `code 9109`.
4. O `cloudflare-dns.sh` referencia `CLOUDFLARE_ZONE_NAME` **antes** de carregar o
   env — rode com o env já exportado: `set -a; . ~/.secrets/cloudflare.env; set +a`.
5. Backup sempre: `cp -a <arquivo> <arquivo>.bak.$(date +%s)`.

## Publicar uma mudança de código (o caso comum)

O repo não publica o MCP: **o CI só publica a landing**. O deploy do MCP é
**automático a partir da tag**, por um timer no servidor.

### Como funciona

`degustia-mcp-deploy.timer` roda a cada 15 min (system timer, `User=deploy`) e
executa `/home/deploy/bin/degustia-deploy.sh`, cópia de
`plugin/deploy/deploy-on-release.sh`. **O script não se atualiza sozinho:** mudou
o deploy, rode `install -m 755 plugin/deploy/deploy-on-release.sh
~/bin/degustia-deploy.sh` e commite. (Já se atualizava na primeira versão, e o
resultado era o oposto do esperado: um deploy reiniciava o script com a versão da
*tag*, apagando melhoria que ainda não tinha virado release.)

### Cortar a release

A tag **tem** de casar com `VERSAO`: o script compara a tag com o `versao` que o
`/health` responde, e se não casarem o marker nunca avança — o timer reintenta a
cada 15 min para sempre. Então:

```bash
# 1) subir a versão (fonte: plugin/degustia-mcp.py) e os dois manifests
#    VERSAO="0.x.y" em plugin/degustia-mcp.py, plugin/plugin.json,
#    plugin/.codex-plugin/plugin.json — plugin/tests/test_manifests.py confere

# 2) gates (exit != 0 = não commitar)
PATH=$PWD/.venv/bin:$PATH skills/degustia-diagnostico/scripts/check-catalogo.sh
PATH=$PWD/.venv/bin:$PATH python3 -m pytest plugin/tests/ skills/degustia-diagnostico/tests/ -q
python3 tests/test_no_client_data.py

# 3) commit, push, tag, release
git commit -am "chore(release): 0.x.y — <o que muda>" && git push origin main
git tag -a v0.x.y -m "v0.x.y — <o que muda>" && git push origin v0.x.y
gh release create v0.x.y --title "v0.x.y — <o que muda>" --notes "<o que muda>"
```

O timer pega a tag em até 15 min. Para não esperar:
`sudo systemctl start degustia-mcp-deploy.service` — é a mesma unidade, sem
`--force`, então o teste continua valendo.

Um `.venv` local resolve os gates: `pydantic`, `pytest` **e `pyyaml`** (o
`test_scripts.py` importa `yaml`; sem ele a coleta inteira falha).

O script:

1. clona (`~/.local/share/degustia-deploy/repo`) ou faz `fetch --tags` do repo
   público. Esse clone é da máquina de deploy, **nunca `~/repos/degustia`**: ele
   troca de tag com `switch --force`, que come commits locais;
2. pega a **última tag `v*`** (só tag: commit no `main` não entra no ar);
3. sai em silêncio se ela é igual à do marker
   `~/.local/state/degustia-mcp/deployed-tag`;
4. faz `rsync` (sem `--delete`) de `plugin/` e de `skills/degustia-diagnostico/`
   para `~/.local/share/degustia-deploy/live/`, reinicia o serviço e espera o
   `/health` responder a versão da tag. Só então o marker avança — se falhar, a
   próxima execução tenta de novo.

Consequência prática: **cortar a release é o deploy.** `git push` + tag + release
no GitHub e o servidor se atualiza dentro de 15 min, sem sessão SSH. Para ver o
que aconteceu: `journalctl -u degustia-mcp-deploy.service -n 20`.

### Deploy manual (break-glass: antes do timer, tag fora do repo, debug)

```bash
~/bin/degustia-deploy.sh            # idempotente: só age se houver tag nova
~/bin/degustia-deploy.sh --force    # reaplica a tag corrente (rsync + restart)

# ou o caminho à mão, de qualquer checkout para o dir que o serviço roda:
rsync -a --exclude '__pycache__' --exclude 'tests' plugin/ \
  ~/.local/share/degustia-deploy/live/plugin/
rsync -a --exclude '__pycache__' --exclude 'tests' --exclude 'degustia-output' \
  skills/degustia-diagnostico/ \
  ~/.local/share/degustia-deploy/live/skills/degustia-diagnostico/
sudo systemctl restart degustia-mcp.service
curl -s http://127.0.0.1:8098/health          # local
curl -s https://degustia-mcp.calionauta.com/health   # pelo ingress
```

**Nunca use `--delete` no sync da skill.** O diretório deployado contém runtime
que não existe no repo (ex.: `.pi/repair-log/*.jsonl`); `--delete` apagaria.

**O `/health` responde `versao`** — é assim que se confirma que o código novo
está no ar.

```
$ curl -s https://degustia-mcp.calionauta.com/health
{"ok": true, "versao": "0.10.0", "protocolo": "2026-07-28", ...}
```

`versao` é lida de `VERSAO` no `degustia-mcp.py` e é a **mesma** que o
`initialize` reporta ao host. Também é a mesma que `plugin/plugin.json` declara
(um teste garante; antes disso o manifesto dizia `0.1.0` contra `0.10.0` do
servidor, e ninguém sabia o que estava instalado).

### `DEGUSTIA_MCP_STATE_KEY` — obrigatória quando a entrevista tem estado

Sem essa chave no env do serviço, o segredo do selo HMAC é gerado **por
processo**: a cada restart, toda entrevista em curso volta como estado adulterado
e o respondente perde o que já tinha respondido — numa entrevista de 32 turnos.

```bash
# uma vez, no servidor (não versionar o valor)
# `grep -q` primeiro: `>>` NÃO é idempotente, e rodar duas vezes deixa a chave
# duplicada no arquivo. O systemd usa a ÚLTIMA ocorrência, então o estrago é
# silencioso — mas se as duas rodadas geraram chaves diferentes, metade das
# entrevistas em voo morre sem explicação.
grep -q '^DEGUSTIA_MCP_STATE_KEY=.' /home/deploy/.secrets/degustia-mcp.env || \
printf 'DEGUSTIA_MCP_STATE_KEY=%s\n' "$(openssl rand -hex 32)" \
  >> /home/deploy/.secrets/degustia-mcp.env
# Use o caminho ABSOLUTO acima: com `~` a linha vai para o HOME de quem executou.
# Rodando num shell root, ela cai em /root/.secrets/ e o serviço nunca a vê —
# o sintoma é o mesmo de não ter chave nenhuma.
sudo systemctl restart degustia-mcp.service
```

Confira que ela chegou ao arquivo que a unit lê (nomes de chave, nunca valores):

```bash
grep -o '^[A-Z_]*=' /home/deploy/.secrets/degustia-mcp.env | grep STATE_KEY
```

**Prove que funciona, não que o arquivo tem a linha.** Arranque uma entrevista,
reinicie o serviço e responda o próximo turno com o `request_state` antigo: ele
tem de continuar válido. Uma vez eu confirmei a chave no arquivo, anunciei
"pronto" — e o restart seguinte ainda invalidava, porque quem lê o arquivo é o
processo, não o shell onde ele foi escrito.

O sintoma de que falta, sem ler o env: entrevista longa que falha em restart
com `<estado inválido>`, e nada nos testes locais (eles rodam num processo só). Se a versão não mudou depois do restart, o sync não chegou ou o
serviço não subiu (veja `journalctl -u degustia-mcp.service -n 30`).

### O timer de allowlist (não habilitado neste host)

`degustia-mcp-allowlist.timer` roda às **00:00 UTC** e, **quando a allowlist da
OpenAI muda**, o script faz `systemctl restart degustia-mcp`. **Medido em
2026-12-13: está `disabled` neste servidor** — não há restart noturno. Se for
habilitado, um código já copiado para o diretório de deploy entra no ar nesse
ciclo sem passar pelo timer de release.

## Repetir o deploy do zero

```bash
# 1) código (da sua máquina) — caminho do diretório de deploy
rsync -az plugin/ deploy@server.calionauta.com:~/.local/share/degustia-deploy/live/plugin/
rsync -az --exclude '__pycache__' --exclude 'degustia-output' --exclude 'tests' \
  skills/degustia-diagnostico/ \
  deploy@server.calionauta.com:~/.local/share/degustia-deploy/live/skills/degustia-diagnostico/

# 2) secrets (no server)
install -m 600 /dev/null ~/.secrets/degustia-mcp.env   # preencher a partir do .env.example

# 3) systemd (root)
scp plugin/deploy/degustia-mcp.service root@server.calionauta.com:/etc/systemd/system/
ssh root@server.calionauta.com 'systemctl daemon-reload && systemctl enable --now degustia-mcp'

# 4) Caddy (root): inserir bloco @degustia-mcp em /home/deploy/Caddyfile.final e reload
docker exec ingress caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile

# 5) túnel remoto (root): adicionar hostname em ~/.tunnel-config.json + PUT -4 na API
#    (ou ~/bin/update-tunnel.sh com o env carregado)

# 6) DNS (root, curl -4): CNAME degustia-mcp -> <tunnel>.cfargotunnel.com (proxied)

# 7) verificação
curl -s https://degustia-mcp.calionauta.com/health
```

## Operação

```bash
systemctl status degustia-mcp --no-pager     # estado
journalctl -u degustia-mcp -f                # logs
systemctl restart degustia-mcp               # reiniciar
```

## Segurança

- Bind em `127.0.0.1:8098`; só o ingress/túnel expõe.
- **Postura: MCP público e gratuito** (`DEGUSTIA_MCP_ANON=1`,
  `DEGUSTIA_MCP_OPEN=1`, sem `DEGUSTIA_MCP_ALLOW_IPS`). A proteção é por
  **rate limit** (`DEGUSTIA_MCP_RATE`, default 120/min por IP) + **superfície
  mínima**: em modo ANON só as tools de recomendação são expostas, o catálogo
  nunca sai do servidor (coberto por `test_http_anonimo_recommend_only`).
  Qualquer cliente Streamable HTTP funciona sem header: ChatGPT, Claude,
  Cursor, opencode, curl.
- **Por que não allowlist?** Ela só admitia o egress da OpenAI (para o plugin
  do ChatGPT) e devolvia `403 forbidden` para todo o resto — inclusive
  opencode e Claude, que o site anuncia como suportados. O `/health` passava
  (não checa IP), o que mascarava o problema: `GET /mcp → 405` parecia "no
  ar", mas o handshake real (`POST initialize`) era barrado.
- **O timer de allowlist respeita a postura aberta**: com
  `DEGUSTIA_MCP_OPEN=1` no env, `update-allowlist.sh` sai sem tocar em nada.
  Para voltar a fechar (só-ChatGPT), remova a linha `OPEN` e defina
  `DEGUSTIA_MCP_ALLOW_IPS` — o timer volta a atualizar sozinho à 00:00 UTC.
- **Uso privado com token** (`ANON=0` + `DEGUSTIA_MCP_TOKEN`, exige
  `Authorization: Bearer`): só se um dia houver dado de usuário/escrita.
  Clientes que enviam header (opencode via `headers`, Claude custom
  connector) funcionam. **ChatGPT public plugin espera OAuth 2.1 ou modo
  anônimo** — para a submissão ao diretório, planeje OAuth (Fase pós-v0) ou
  anônimo+rate-limit.
- O MCP **não** chama LLM: custo de CPU ~zero.
