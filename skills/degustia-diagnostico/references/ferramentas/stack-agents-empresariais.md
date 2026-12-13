---
tags: [Orquestrador, Gateway, Wiki, Agente]
andaime: 0
leitura_condicional: true
perfil_alvo: [Avancado]
nivel_alvo: [4, 5]
---

# Stack de conhecimento + ferramentas para agents empresariais

> **Quando ler este arquivo:** SOMENTE quando o cliente tiver perfil técnico
> (capacidade Avançada) E dor de "agents empresariais" — agents de IA
> executando tarefas de engenharia/conhecimento/operações num servidor
> controlado, acionados por @mention/issue. Não é leitura padrão.
>
> **Fonte de verdade:** as ferramentas individuais (OpenKnowledge N2,
> Executor N4, multica N4) vivem no catálogo `nivel-X.md` + `index.json`.
> Este arquivo é a **receita de combinação** — como as três se encaixam,
> arquitetura, canais e POC. Se divergir do catálogo, o catálogo vence.
>
> **No relatório:** recomendável apenas no Encorpado, como alternativa de
> estrutura para perfil Avançado (mesma disciplina do experimental.md —
> nunca no Sutil).

## Visão geral

Stack auto-hospedada que dá a agents de IA acesso a (a) conhecimento da
empresa e (b) ferramentas de API, sob um orquestrador de trabalho. Agents
executam tarefas de engenharia, conhecimento e operações; humanos os
acionam por @mention ou assign de issue.

**Produtos (3 principais + 1 camada paralela opcional):**
1. **OpenKnowledge** — base de conhecimento markdown local-first, MCP nativo.
2. **Executor** — gateway MCP de ferramentas internas (um endpoint que agrega MCP/OpenAPI/GraphQL do que o time já tem).
3. **Multica** — orquestrador de agents (issues, tasks, squads, runtimes, `mcp_config`).
4. **Treg (camada paralela opcional)** — gateway de ferramentas EXTERNAS com catálogo pré-pago (~2.617 endpoints / 42 provedores: SEO, ads, social, enrichment). Diferente do Executor (BYOK obrigatório sobre o que o cliente já tem), Treg carrega as assinaturas e cobra pay-per-call — resolve a dor "preciso de dados externos sem comprar 5 SaaS por $99+/mês". Complementa Executor lado a lado via MCP; não substitui. Perfil Avançado.

**Complemento opcional — Mercury Agent (canais de conversa):** o Mercury
(mercuryagent.sh, MIT, roda no servidor) cobre os canais de conversa —
Telegram, Discord, Slack, Signal, Web, CLI. Ele NÃO consome MCP (sem
`mcp_servers`); conecta-se à stack via CLI/REST (Multica CLI, Executor CLI,
OpenKnowledge REST) e usa o **Bifrost** como provider LLM. Ver seção
"Complemento opcional: Mercury para canais de conversa".

**Arquitetura de execução:** agents NÃO rodam na nuvem do Multica — rodam em
servidor que o time controla, via daemon do Multica + CLIs de agents locais
(ex.: opencode, pi, codex).

## O que cada produto faz

### 1. OpenKnowledge (conhecimento + MCP) — N2 no catálogo

- Editor markdown "AI-native" (WYSIWYG); conhecimento é markdown puro,
  versionado em git/GitHub.
- **MCP nativa (21 tools):** `exec` (shell read-only), `search` (BM25 +
  recência, ranking semântico opcional), `links` (grafo de wiki-links),
  `history`/`restore_version`, `skills`, CRUD (`write`/`edit`/`delete`/`move`),
  `config`, `palette`, `preview_url`, `import`, `install`.
- **Agentic search sem vector DB:** agent busca, greps e segue backlinks em
  loop sobre arquivos vivos, com contexto de grafo em cada leitura.
- Roda em Mac (desktop) e Linux (web + CLI `ok`). configuração: `ok init` + registra
  MCP nos agents detectados (Claude, Cursor, Codex, OpenCode, OpenClaw, Pi,
  Antigravity, Hermes).
- Docs: https://openknowledge.ai/docs/reference/mcp

### 2. Executor (gateway MCP de ferramentas) — N4 no catálogo

- Vem de “um endpoint MCP por agente” para **contas + apps**: a conta
  (API key/OAuth) é salva 1x, cada **app** (programa TypeScript) transforma
  essas contas em tools, e todo agente alcança as apps pelo mesmo endpoint
  `/mcp`.
- Uma app pode importar OpenAPI, fazer proxy de um MCP remoto, chamar API na
  mão, guardar dados, servir UI própria, rodar em background e pedir
  aprovação antes do que é arriscado.
- **Context efficiency:** o `tools/list` é fixo independente do número de apps
  (`skills`, `search`, `describe`, `call`, `execute`, `resume`) — no v1 eram
  ~1.044 tokens contra ~278.800 de expor tudo.
- **Codemode:** `execute` roda JS sobre as apps e devolve só o resultado
  filtrado; credenciais são injetadas host-side na chamada, nunca no modelo.
- **Segurança preservada:** mantém semântica (GET vs DELETE, destructiveHint)
  — agentes auto-rodam o seguro, pedem aprovação pro destrutivo; aprovação
  pode ir pelo agente, pelo navegador ou pelo próprio client MCP.
- **Versão:** 2.0 em beta (`executor@beta` = 2.0.0-beta.90, 13/dez/2026);
  estável no npm (`executor@latest`) = 1.6.x. Dados v1 e v2 separados.
- Distribuição: Desktop/Local (MIT), CLI (`npm i -g executor`), Cloud
  (app.executor.sh, MCP em mcp.executor.sh/mcp) e self-host em 1 container
  Docker. Pode importar OpenKnowledge como tool MCP.
- Preço: Cloud grátis até 3 membros; Team US$ 15/membro/mês; Enterprise
  (SSO/SAML, SCIM, audit log) sob consulta. Self-host MIT grátis.
- Docs: https://executor.sh/docs

### 3. Multica (orquestrador de agents) — N4 no catálogo

- Workspace humano+agents: issues, comments, @mentions, squads, autopilot.
- Agents como "teammates" (nome, instructions, skills, runtime, model, access).
- **Execução local:** daemon (parte do CLI) roda na máquina/servidor e invoca
  CLIs locais (opencode, pi, codex, claude, cursor — 20 suportados). Multica
  coordena; a execução acontece no hardware do time.
- **`mcp_config` nos agents:** 11 runtimes consomem (Claude Code, CodeBuddy,
  Codex, Cursor, Hermes, Kimi, Kiro, OpenCode, OpenClaw, Qoder, Trae) — é
  assim que agents ganham acesso ao MCP do OpenKnowledge e do Executor.
- **Canais/ingress self-host oficiais** (docs.multica.ai/docs/channels): Slack
  (bot próprio), Feishu/Lark (QR), DingTalk, WeCom. VCS: GitHub, GitLab,
  Gitea, Forgejo (self-host). Telegram NÃO é canal do Multica — quem cobre
  Telegram/Discord/Signal é o Mercury (complemento opcional).
- Self-host: Postgres + API + web. Docs: https://multica.ai/docs

## Stack integrada

```
Humano  (GitHub / Slack / Feishu-Lark — canais oficiais do Multica)
   │  @mention ou assign issue
   ▼
┌─────────────────────────────────────────────────────────┐
│  MULTICA  (orquestrador)                                 │
│  issues · tasks · squads · agents · skills · mcp_config  │
└───────────────────────┬─────────────────────────────────┘
                        │ cria task → daemon (servidor)
                        ▼
┌─────────────────────────────────────────────────────────┐
│  DAEMON + RUNTIME  (servidor controlado)                 │
│  multica-daemon → opencode / pi / codex (CLIs locais)     │
└───────────────────────┬─────────────────────────────────┘
                        │ o agent tem MCP configurado:
                        ▼
        ┌───────────────────────────┴───────────────────────────────────┐
        ▼                                                               ▼
┌──────────────────┐                                          ┌──────────────────┐
│  OPENKNOWLEDGE    │  MCP (21 tools)                          │  EXECUTOR         │
│  conhecimento     │  search · write · links · ...            │  gateway INTERNO  │
│  (markdown+git)   │                                          │  (BYOK obrigatório)│
└──────────────────┘                                          └────────┬─────────┘
        ▲                                                              │ importa
        └────── Executor também pode importar OpenKnowledge ───────────┘
                                                                       ▼
                                                GitHub · Stripe · Jira · Linear · APIs internas

Opcionalmente, uma SEGUNDA camada de tools externas:

        ┌────────────────────────────────────────────────────────────┐
        │  TREG  (camada paralela opcional)                            │
        │  MCP (6 tools: catalog_search · catalog_get · call · ...)    │
        │  ~2.617 endpoints / 42 provedores (SEO, ads, social,        │
        │  enrichment); pay-per-call ou BYOK opt-in                   │
        └────────────────────────────────────────────────────────────┘
                            ▼
            Semrush · Moz · Apollo · Crunchbase · Hunter · PostHog · ...
```

**Fluxo ponta a ponta:**
1. Humano @menciona um agent no GitHub/Slack (ou assigna issue) no Multica.
2. Multica cria task; daemon no servidor a reclama.
3. Runtime (ex.: opencode) executa **localmente**, com MCP apontando pra
   OpenKnowledge + Executor (+ Treg opcional pra dados externos).
4. Agent busca conhecimento (OpenKnowledge), chama ferramentas internas
   (Executor) e — se preciso — APIs externas via catálogo do Treg.
5. Resultado volta ao thread original (callback no GitHub/Slack).

## Guia de integração de canais no Multica

### Canais suportados (oficiais)

Canais de chat do Multica: **Slack, Feishu/Lark, DingTalk, WeCom** (cada Bot
liga a um agent). **Telegram NÃO é canal do Multica** — para Telegram,
Discord ou Signal, usar o Mercury Agent (complemento opcional desta stack).

### GitHub (self-host — GitHub App próprio)

1. Crie um **GitHub App** (Developer settings → GitHub Apps):
   - Homepage URL: `https://<seu-host>` (frontend Multica)
   - Setup URL: `https://<api-host>/api/github/setup` (Redirect on update ON)
   - Webhook URL: `https://<api-host>/api/webhooks/github`
   - Webhook secret: string aleatória (longa, guarde)
   - Permissões: Metadata, Pull requests, Checks, Commit statuses (read-only)
   - Events: Pull request, Check suite, Check run, Status
2. Configure no `.env` do Multica:
   ```
   GITHUB_APP_SLUG=<slug, ex: multica-acme>
   GITHUB_WEBHOOK_SECRET=<o webhook secret acima>
   GITHUB_APP_ID=<id numérico>
   GITHUB_APP_PRIVATE_KEY=<PEM completo, com BEGIN/END>
   FRONTEND_ORIGIN=https://<seu-host>
   ```
   Sem `GITHUB_APP_ID`/`PRIVATE_KEY` o app degrada graciosamente: PRs linkam
   e o issue fecha no merge, mas sem card de CI/mergeability.
3. `make migrate-up`, reinicie o backend.
4. Settings → GitHub: master switch ON → Connect GitHub → autorize repos.
5. Uso: abra issue `MUL-123`, assigne ao agent (ou @-mention). PR com
   `mul-123-...` na branch ou `Closes MUL-123` no body → Multica linka,
   mostra CI/mergeability, move pra Done no merge.

### Slack (self-host — bot próprio por agente)

1. Crie um **Slack app** (manifest):
   - Scopes: `app_mentions:read`, `channels:history`, `groups:history`,
     `im:history`, `mpim:history`, `chat:write`, `reactions:write`,
     `users:read`, `commands`
   - Socket Mode ON (sem URL pública) → App-Level Token (`xapp-...`) com
     scope `connections:write`
2. No Multica: Agents → Integrations → Connect Slack → cole Bot token
   (`xoxb-...`) + App-level token (`xapp-...`). Multica verifica que vêm do
   mesmo app; tokens criptografados no server.
3. Uso: DM (sem mention), @-mention em canal (cada thread = sessão própria),
   `/issue` pra criar issue.
4. **Um app = um agente.** Para vários agents, um app por agente.
5. Self-host: `MULTICA_SLACK_SECRET_KEY` (chave 32-byte base64).
6. Primeiro contato: bot envia link de account binding (login no Multica).

### Feishu/Lark (self-host — QR)

- Gere QR no Multica, autorize escaneando com o app Feishu. Long connection.
  Self-host: `MULTICA_LARK_SECRET_KEY`.
- Exceção: novas conexões de mainland-China Feishu; Lark internacional
  existente segue funcionando.

### Chaves de criptografia de canais (self-host)

```
MULTICA_LARK_SECRET_KEY=<base64 32-byte>
MULTICA_SLACK_SECRET_KEY=<base64 32-byte>
MULTICA_DINGTALK_SECRET_KEY=<base64 32-byte>
MULTICA_WECOM_SECRET_KEY=<base64 32-byte>
```

## Decisões de arquitetura (justificadas)

- **OpenKnowledge como base de conhecimento:** markdown puro + git = sem
  lock-in, auditável, versionado. MCP nativo = agent-agnostic. Sem vector DB
  (agentic search via links).
- **Executor como gateway interno (BYOK):** evita inflar o contexto com
  milhares de tools; centraliza credenciais com sandbox seguro. Resolve
  "conecta meu GitHub/Stripe/Jira ao agente" sem a chave chegar ao LLM.
  Complementa OpenKnowledge (ferramentas de API vs conhecimento).
- **Treg como gateway externo (catálogo pré-pago) — opcional:** resolve a
  dor que Executor não cobre: APIs externas SEM comprar 5+ SaaS.
  Time maduro roda Executor + Treg lado a lado (Treg pra fora, Executor
  pra dentro), ambos via MCP no mesmo agente. Treg exige perfil Avançado
  (modelo de billing por chamada + operação do saldo) e não substitui
  Executor — são complementares por escopo (externo vs interno).
- **Multica como orquestrador:** cobre dispatch de mentions, execução local
  (daemon) e `mcp_config` nos agents. Peça central.
- **Execução no servidor:** agents rodam onde o time controla (daemon + CLIs
  locais). Dados e código não saem do hardware do time.

## Pontos abertos / decisões futuras

- Servidor dedicado: stack num servidor próprio (não o de dev). Multica
  self-host (ou Cloud), Executor (CLI/server), OpenKnowledge (CLI no server
  pra agents + desktop pra humanos).
- OpenKnowledge multi-máquina: desktop (humanos) + CLI `ok` no server
  (agents), sincronizados via git/GitHub.
- Canais Discord/Teams: OpenKnowledge/Executor/Multica não têm nativo
  (roadmap). Mercury já cobre Discord e Signal; Teams segue sem cobertura.

## Roteiro de validação (POC)

1. **OpenKnowledge:** no servidor, `ok init` num repo de conhecimento;
   confirmar MCP ativo (`ok mcp` lista 21 tools) e agent faz `search`/`write`
   via MCP.
2. **Executor:** `npm i -g executor`; conectar 1-2 tools (ex.: GitHub);
   confirmar endpoint MCP responde e o modelo vê 1 tool.
3. **(Opcional) Treg:** `pip install tools-registry`, `treg login`,
   `treg mcp install`. Confirmar que o agente enxerga os 6 tools MCP
   (`catalog_search`, `catalog_get`, `call`, `balance`, `my_tools`,
   `catalog_request`) e que uma chamada de teste responde (ex.:
   `treg catalog search "backlinks for a domain"`).
4. **Multica self-host:** criar agent com runtime `opencode` (ou `pi`) e
   `mcp_config` apontando pra OpenKnowledge + Executor (+ Treg opcional).
5. **Fluxo ponta a ponta:** @mencionar o agent num issue GitHub; verificar que
   ele (a) busca conhecimento no OpenKnowledge, (b) chama tool interna via
   Executor, (c) opcionalmente puxa dado externo via Treg, (d) responde
   no thread.
6. **Canais:** confirmar Slack e GitHub respondendo via Multica (self-host).

---

## Complemento opcional: Mercury Agent (canais de conversa)

### O que é

Mercury (mercuryagent.sh, MIT, `@cosmicstack/mercury-agent`) é um agente
"soul-driven" com memória (Second Brain SQLite), skill system, scheduler,
31+ tools internos, permission modes e **6 canais**: CLI, Web dashboard,
Telegram, Discord, Slack, Signal. Roda como daemon (systemd) no servidor.

### Capacidades

| Capabilidade | Mercury |
|---|---|
| Telegram | ✅ nativo (inline keyboards, pin status, streaming, org access) |
| Discord / Slack / Signal | ✅ nativo |
| Web dashboard / CLI | ✅ |
| 24/7 daemon | ✅ (serviço) |
| Memória (Second Brain) / skills / scheduler | ✅ |
| **Consome MCP** (OpenKnowledge, Executor) | ❌ não (sem `mcp_servers`) |
| Provider LLM | OpenAI-compat (DeepSeek, OpenAI, Anthropic, Grok, Ollama, **endpoint custom = Bifrost**) |

### Como se conecta à stack

Mercury **não fala MCP** — não acessa diretamente as 21 tools do
OpenKnowledge nem o gateway do Executor. As pontes são via **CLI/REST** que o
Mercury executa com suas tools internas (`run_command`, `fetch_url`):

```
Telegram @bot  →  MERCURY  ──run_command──▶  multica CLI (criar issue / assignar agent / ler tasks)
                              ──run_command──▶  executor CLI (chamar tool de API: GitHub, Stripe…)
                              ──fetch_url──▶  OpenKnowledge REST / ok CLI (buscar / escrever nota)
                              ──provider──▶  bifrost (LLM gateway, endpoint OpenAI-compat)
                              ──skills──▶  skills de conversa (ex.: web-search, notes-search)
```

### Papel na arquitetura (o que faz sentido)

| Peça | Papel | Telegram? | MCP? | Comunicação |
|---|---|---|---|---|
| **Multica** | Orquestrador de trabalho (issues, coding agents) | ❌ | ✅ | MCP (OpenKnowledge/Executor nos agents) |
| **Mercury** | Agente de conversa/canais (Telegram/Discord/Slack/Signal) + memória | ✅ | ❌ | CLI/REST → Multica, Executor, OpenKnowledge |
| **OpenKnowledge** | Conhecimento | ❌ | ✅ server | MCP + REST/CLI |
| **Executor** | Ferramentas de API | ❌ | ✅ server | MCP + CLI |

**Decisão prática:**
- **Multica** = orquestração de trabalho assíncrono (issues, coding agents, GitHub).
- **Mercury** = agente de conversa síncrona (Telegram/Discord/Slack/Signal),
  memória, e gateway humano que pode despachar para o Multica via CLI.
- **Não duplicar:** não usar o Mercury para orquestrar coding agents (Multica
  faz melhor); não usar o Multica para canais Telegram/Discord/Signal
  (não suporta).

### configuração sugerido (Mercury)

1. Telegram: configurado no servidor (`~/.mercury/mercury.yaml` →
   `channels.telegram`, admins com `chatId`). Validar que o bot responde.
2. Discord/Slack/Signal: opcional — cada um precisa de bot/token próprio na
   mesma config.
3. Provider → **Bifrost**: apontar o Mercury para o Bifrost (OpenAI-compat)
   como provider, compartilhando a infra de LLM:
   ```yaml
   providers:
     openaiCompat:
       baseUrl: http://127.0.0.1:8081/v1
       model: mercury-chat
   ```
4. Integração com Multica: skill no Mercury que usa o `multica` CLI (ex.:
   skill `multica-dispatch` que cria issue e assigna ao agent).

### Limitações a considerar

- Mercury **não tem** `mcp_servers` — sem MCP nativo (verificar versões
  futuras). A integração com OpenKnowledge/Executor é via CLI/REST (menos
  rica que MCP).
- Discord/Slack/Signal exigem bots próprios (mais configuração) — Telegram é o
  mais pronto.
- Mercury e Multica são ferramentas distintas com modelos de execução
  diferentes; a ponte é via CLI do Multica (não é um orquestrador de coding
  agents).

---

## Referências

- OpenKnowledge: https://openknowledge.ai · docs MCP: https://openknowledge.ai/docs/reference/mcp
- Executor: https://executor.sh · docs: https://executor.sh/docs
- Multica: https://multica.ai · docs: https://multica.ai/docs · self-host: https://github.com/multica-ai/multica
- Mercury Agent: https://mercuryagent.sh · docs: https://mercuryagent.sh/docs · repo: https://github.com/cosmicstack-labs/mercury-agent
