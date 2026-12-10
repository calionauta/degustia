# plugin — Sommelier de IA (Agent Plugin + MCP determinístico)

Pacote portátil (**Agent Plugins 1.0**: `plugin.json` + `skills/` + `mcp.json`)
com **duas metades de visibilidade diferente**:

| Metade | O que é | Visibilidade |
|---|---|---|
| **Skill fina** (`skills/degustia/SKILL.md`) | Entrevista + formato | 👀 legível por quem instala (o "wrapper") |
| **MCP** (`degustia-mcp.py`) | Catálogo, preços, ranqueamento, priorização, render | 🔒 **fechado** — só a metadata das tools é pública |

**Por que assim:** quem raciocina é o **agente host do usuário**, então **o host
paga a inferência**. O MCP é **determinístico — não chama LLM** — logo custa ~zero.

## Estrutura

```
plugin/
├── plugin.json                 # manifesto Agent Plugins 1.0 (schema-valid)
├── mcp.json                    # conexão: stdio (dev)
├── mcp.remote.json             # conexão: streamable-http (publicação)
├── degustia-mcp.py             # o MCP (fechado)
├── skills/degustia/SKILL.md
├── .codex-plugin/plugin.json   # empacotamento OpenAI/Codex
├── deploy/                     # systemd + cloudflared + runbook
├── legal/                      # privacidade.html + termos.html (rascunhos)
├── SUBMISSAO.md                # checklist + casos de teste
└── tests/test_mcp.py
```

## Rodar

```bash
python3 plugin/degustia-mcp.py            # stdio, de dentro do repo
python3 plugin/degustia-mcp.py --http     # streamable-http 127.0.0.1:8098/mcp
DEGUSTIA_MCP_TOKEN=segredo python3 plugin/degustia-mcp.py --http   # com auth
python3 -m pytest plugin/tests/ -q
```

### O plugin é fino: ele NÃO carrega o catálogo

`plugin/` é o que se publica, e ele não contém `index.json`, `rank_candidates.py`
nem `i18n.py`. Esses vivem na skill (`skills/degustia-diagnostico/`,
repo privado) e o MCP os reaproveita via `DEGUSTIA_SKILL_DIR`. Consequência
prática, e é de propósito:

| Caminho | Precisa do quê | Catálogo no cliente? |
|---|---|---|
| MCP **remoto** (`mcp.remote.json`) — o do plugin publicado | nada, só a URL | **não** |
| stdio de dentro do repo | o checkout | sim (é a máquina de quem mantém) |
| stdio de um clone do `plugin/` sozinho | `DEGUSTIA_SKILL_DIR` apontando para o checkout/hub | sim |

Uma cópia solta do `degustia-mcp.py` **não roda**: ela sai com a mensagem
apontando `DEGUSTIA_SKILL_DIR` (antes era um `ModuleNotFoundError` cru). Isso é o
que mantém o catálogo fora do cliente no caminho publicado — e é por isso que
publicar `mcp.remote.json` em vez do stdio é requisito, não preferência.

O MCP reaproveita a skill completa em `skills/degustia-diagnostico`
(`rank_candidates.rank`, `index.json`, `render.py`, `validate_report.py`) — ajuste
`DEGUSTIA_SKILL_DIR` se rodar fora do repo.

## Tools (determinísticas, sem LLM)

Todo código/API em **inglês** (convenção do repo); os **registros** do catálogo
mantêm campos em pt-BR (dado de domínio).

Idioma: a entrevista é perguntada em **passo 0** (`pt-BR` | `en-US`) e todo o
resto segue a escolha; um host que já sabe o idioma do cliente passa `idioma`
adiante e a pergunta não acontece.

**Modo público** (`DEGUSTIA_MCP_ANON=1`) — *recommendation-only*, não expõe as
tools que listam o catálogo (`search_tools`, `get_tool`, `list_tags`):

**Por que isso é paywall técnico, não jurídico.** `recommend` devolve nomes do
catálogo por construção, e isso é o produto. O que ele **não** faz é servir de
raspador: no modo público cada chamada aceita no máximo **4 dores** e **k≤2**
(`DEGUSTIA_MCP_PUBLIC_MAX_PAINS` / `_PUBLIC_MAX_K`), o que dá ~12 registros por
request. Antes desse teto, 20 dores × k=10 × 2 requests enumeravam **51 das 101
ferramentas**; hoje 10 requests chegam a **15**. Um diagnóstico real tem 1–8
dores, então o teto é invisível para quem usa de boa-fé.

Se a exigência for "o catálogo não pode ser reconstruível", teto de taxa não
resolve: o caminho é não devolver alternativas em modo público ou manter isso
atrás do MCP privado com token. Decida pelo **termo**, não pelo flag.

| Tool | O que faz |
|---|---|
| `recommend(pains, profile, region, client_tools, max_cost, k)` | por dor: ferramenta **recomendada** + alternativas (hierarquia 1a "já usa" > catálogo). **Sem** `score`/`matched_tokens` |
| `render_report(type, report, transcript?)` | JSON validado → HTML autocontido (locale-aware; +UTM). Com `transcript`, anexa a entrevista ao **mesmo** arquivo (seção final + metadados), para o usuário guardar um documento só |
| `validate_report(type, report)` | veredito do schema (0/2 ok, 1 erro), ciente do idioma |
| `report_schema(type)` | schema Pydantic do `encorpado` OU do `processo` (o segundo consumidor da mesma entrevista) |
| `guide()` | devolve o texto da skill (roteiro da entrevista) — autossuficiente em **prosa**: quem instala nada precisa, mas o MCP ainda depende do checkout para o catálogo |
| `entrevista(pergunta_id?, resposta?, request_state?, idioma?)` | **um passo da entrevista com o branching no servidor**. Sem argumentos: começa e devolve `proxima_pergunta` + `request_state`. Depois: manda pergunta+resposta+estado, recebe a próxima. `completa: true` no fim, com as `answers` soltas para `recommend`/`render_report` |
| `processo_mapa(answers?, request_state?)` | monta o **`processo.json`** (passos, ferramentas por passo, quem aprova, volume, taxa de erro, sistemas, limite de governança) — o artefato que uma equipe de automação consome. Determinístico, sem LLM. Devolve `perguntas_abertas` e `completo` para o consumidor não assumir um mapa inteiro |

**Modo privado** (token; uso interno) adiciona:

| Tool | O que faz |
|---|---|
| `search_tools(pain, tag, profile, max_cost, k, region)` | ranqueia o catálogo (BM25+MMR) |
| `get_tool(name)` | ficha fechada (planos, preços, caveats) |
| `list_tags()` | tags/perfis/taxonomia/idiomas |

## Entrevista com estado no servidor (`entrevista`)

Sem esta tool, conduzir as ~32 perguntas custava ao host **3,25k tokens por
turno**: ele recebia a prosa inteira do `guide()` e decidia `show_if` sozinho a
cada passo. O servidor sempre soube qual é a próxima pergunta — só não tinha
como dizer. `entrevista` devolve um par pergunta/resposta por chamada
(~3,3k tokens para a entrevista **inteira**, medido) e o branching deixa de ser
uma inferência do modelo.

**Por que não `InputRequiredResult` (o MRTR literal do `2026-07-28`).** O
`requestState` selado é a mesma postura — estado opaco que atravessa o cliente,
tratado como entrada do atacante, com HMAC e TTL — mas a tool **sempre responde
um `result` normal**, então funciona em hosts que não negociaram `2026-07-28`
nem declaram `elicitation`. Trocar para `InputRequiredResult` quando o host
negociar a revisão é um caminho de uma linha; hoje seria só um jeito de quebrar
os hosts atuais.

O estado é `base64url(json).base64url(hmac-sha256[:16])`. Sem
`DEGUSTIA_MCP_STATE_KEY` ele ainda barra adulteração, mas com chave efêmera por
processo — entrevista que cruzar um restart não retoma; com a variável setada
(depois de um deploy, por exemplo) ela retoma. `DEGUSTIA_MCP_STATE_TTL` (86400s)
limita a janela. Estado inválido nunca derruba a conversa: a tool devolve
`reiniciar: true` e o host recomeça ou usa `guide` + `report_schema`.

## Os dois caminhos da MESMA entrevista

A entrevista alimenta dois artefatos que **não se substituem**:

| Caminho | Pergunta que responde | Tool | Precisa de LLM |
|---|---|---|---|
| **Curadoria** | "que ferramenta eu compro?" | `recommend` → `render_report` | sim, para o HTML |
| **Mapa de processo** | "como esse trabalho acontece, para eu automatizar?" | `processo_mapa` | **não** |

O segundo existia só dentro do web-agent (`app/processo.py`), então um host que
conduzia a entrevista pelo MCP conseguia a curadoria e **não** conseguia o mapa —
justamente o caminho que interessa a quem vai automatizar. Hoje `processo_mapa`
produz exatamente o `processo.json` que o `turvez` valida em
`clients/<c>/discovery/*.processo.json`, e o app reexporta o mesmo módulo da
skill (`processo_mapa.py`), então não há duas verdades.

O que **não** existe: `render_report(type="processo")`. Esse modo não gera
documento, gera dado; renderizá-lo seria vender HTML onde o cliente precisa de
input para uma ferramenta.

## Entrega ao usuário (relatório + conversa)

O relatório é um **HTML autocontido**. Quando o host passa `transcript`, a
entrevista entra no **mesmo arquivo**: um payload `<meta name="degustia:transcript">`
no `<head>` (para o assistente do usuário ler a conversa como arquivo, sob demanda)
e uma seção final com o diálogo, mais um botão **Salvar em PDF** (impressão do
próprio navegador — nada de serviço externo).

Por que anexar em vez de servir um segundo arquivo: o MCP é público e **sem
estado** (ver `legal/privacidade.html`) — não há login para amarrar dois downloads
à mesma pessoa, e o sandbox do MCP Apps bloqueia download direto (`allow-downloads`
não é setado). Anexar resolve os dois: um arquivo, nenhum estado no servidor, e o
transcript nunca sai do host do usuário.

O transcript vai **verbatim** (as citações do relatório têm de continuar sendo
trechos literais dele) e **fora** do corpo validado — o validador varre o HTML
inteiro e rejeitaria falas com padrões proibidos.

## Instalar no host

Uma linha por host (pi, opencode, Codex, Claude Code, Claude Desktop, ChatGPT,
Cursor/Copilot): **`INSTALL.md`** nesta pasta. Todos apontam para o mesmo
endereço — o catálogo nunca vai ao cliente.

## Transportes

- **stdio** — padrão MCP para hosts locais (opencode, pi, Claude Code, Cursor).
- **Streamable HTTP** (`--http`) — `POST /mcp` com `Accept: application/json,text/event-stream`
  (resposta JSON **ou** SSE), `Mcp-Session-Id`, `MCP-Protocol-Version`, `GET → 405`,
  `DELETE → 204`. Rotas extras: `/health` e `/.well-known/openai-apps-challenge`
  (verificação de domínio).
- **Auth:** duas posturas, por env —
  - **`DEGUSTIA_MCP_ANON=1`** → **anônimo read-only** (recomendado para o **plugin
    público no ChatGPT**, que não envia header estático). Proteja com **rate limit**
    (`DEGUSTIA_MCP_RATE`) + **allowlist de IP** (`DEGUSTIA_MCP_ALLOW_IPS`, ex.: egress
    da OpenAI — atualizada pelo timer `degustia-mcp-allowlist.timer`).
  - **`DEGUSTIA_MCP_TOKEN`** (e `ANON=0`) → exige `Authorization: Bearer` (uso privado,
    ex.: opencode/Claude com header).
  - **OAuth 2.1** só quando houver dados do usuário / ações de escrita (não é o caso).

## Idiomas e região (2026)

- **Idioma** (`idioma`, BCP-47): a Curadoria sai em **pt-BR** (default) ou **en-US**.
  O relatório herda o idioma do JSON; os labels são resolvidos por locale
  (`assets/locales/`), os validadores de estilo são por idioma. Plano: `I18N.md`.
- **Região** (`regiao` do catálogo): `global` + localizado (hoje `BR`). Passar
  `regiao` evita recomendar ferramenta local de outro país.

## Publicar

O artefato público sai de `public-mirror/` (raiz do repo), não daqui: a skill é
copiada para lá por `scripts/build-public-mirror.sh` e publicada como o repo
`calionauta/degustia` com `git subtree push`. Editar `plugin/skills/degustia/`
é o certo; editar `public-mirror/` não é.

- Ver **`SUBMISSAO.md`** (checklist + 5 casos positivos + 3 negativos).
- Conexão publicada = **`mcp.remote.json`** (streamable-http) — o catálogo **não** vai ao cliente.
- Deploy: ver **`deploy/README.md`** (systemd + cloudflared + runbook).
- Sem upsell dentro do plugin (política). Link do site + UTM no relatório.

## Configuração (env)

| Var | Default | Para quê |
|---|---|---|
| `MCP_HOST` / `MCP_PORT` | `127.0.0.1` / `8098` | bind |
| `DEGUSTIA_MCP_TOKEN` | vazio | Bearer exigido no HTTP |
| `DEGUSTIA_MCP_RATE` / `_JANELA` | `120` / `60` | rate limit por IP |
| `OPENAI_APPS_CHALLENGE` | vazio | token de verificação de domínio |
| `DEGUSTIA_UTM` | `utm_source=plugin…` | UTM nos links do relatório |
| `DEGUSTIA_SKILL_DIR` | repo | onde está a skill (julgamento) |
| `DEGUSTIA_PYTHON` | `sys.executable` | python p/ render/validate |

## Limites conhecidos

- **Streamable HTTP** implementado em stdlib (POST JSON/SSE + sessão). Recursos
  avançados (SSE longo, `prompts`/`resources`, OAuth 2.1 completo) pedem a SDK
  oficial do MCP — caminho de produção quando for ao diretório.
- MCP **sem auth por usuário** (token é segredo compartilhado). OK p/ v0.
- Encorpado fora do escopo (Passo 5.15 exige subagentes).
- `legal/*.html` são rascunhos — revisar e publicar no site antes da submissão.
