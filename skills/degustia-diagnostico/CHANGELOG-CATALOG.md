# CHANGELOG-CATALOG

Registro de remoções e consolidações do catálogo (adicionar tool é só criar
entry; **remover/mergear exige log aqui**). Formato: `YYYY-MM-DD — o quê —
por quê — ref (kata/commit)`.

## 2026-11-14
- **Adicionadas `Activepieces` (N3, [Automação]) e `Activepieces self-host`
  (N5, [Automação])**. Por quê: o catálogo citava Activepieces só como menção
  em prosa (`principios.md`, `tool-caveats.md`, descrição do Google Sheets) —
  nenhuma entry. Na mesma janela, o n8n Cloud **perdeu o plano gratuito
  permanente** (confirmado em n8n.io/pricing: só trial de 14 dias; Starter
  €20/mês anual com 2.500 execuções; Pro €50/mês), o que deixava a tag
  `[Automação]` sem nenhuma alternativa com cloud grátis para recomendar.
  Activepieces é o único dos orquestradores com Cloud Free US$ 0 permanente
  (1.000 créditos/mês, fluxos ilimitados, até 5 usuários, sem cartão) **e**
  self-host MIT ilimitado no mesmo produto, com 775 peças (6.759 ações) —
  mais que os 400+ do n8n. Também tem chat-to-automation (descreve o fluxo em
  linguagem natural) e template Docker de 1 clique na Hostinger
  (hostinger.com/br/applications/activepieces, VPS KVM 1 a partir de
  R$ 29,99/mês). `index.json`: 97 → 99 tools.
- **Corrigido o entry do `n8n` (N3)**: `plano_free` era `true` com
  "Cloud free: 2.000 execuções/mês" — plano inexistente. Passou a
  `plano_free: false`, `custo_min` 0 → 20 (Starter €20/mês anual) e
  `custo_max` 0 → 50 (Pro). A versão gratuita real é a Community Edition
  auto-hospedada (entry `n8n self-host`, N5). Mesma correção em
  `references/tool-caveats.md` e na nota de decisão do Zapier (N3).
  Um review interno de 2026-08-18 já apontava esse texto como incorreto
  (`degustia-output/2026-08-18-alumiou-encorpado-reviewer-factual.json`).
- **Efeito colateral no ranker** (BM25): `expand_query` injeta os sinônimos
  da tag nos tokens da query, e "n8n" é sinônimo de `[Automação]` — ou seja,
  toda dor de automação pontua o token "n8n". Um competidor que mencione
  "n8n" em campo indexado (`descricao_curta`/`quando_usar`/`features`) herda
  esse token e passa à frente da marca dona. Por isso a comparação entre
  n8n e Activepieces foi para `quando_nao` (não indexado) e para a narrativa
  (não indexada), e o `descricao_curta` do n8n passou a abrir com "n8n —".
  Protegido por `tests/test_catalogo_automacao.py::TestTokenDeMarcaNaoEhRoubado`.
- **Ajustados os budgets de 2 cards do ranker** (`tests/eval-rank-precision.py`
  e `tests/test_rank_candidates.py`): o caso `golden-volume-1` usava
  `custo_max=0` porque o catálogo afirmava que o n8n cloud era gratuito.
  Com o `custo_max` real (50 — o próprio golden registra "US$ 20/mês (cloud)
  ou R$ 50/mês (auto-hospedado)"), o n8n volta ao top-1. Adicionado o caso
  `golden-volume-1-sem-budget` (orçamento zero → `Activepieces` no top-3) que
  trava a regressão "n8n cloud grátis voltou a ser recomendada".
  Precisão do ranker: 15/15 (com tag) e 14/14 (sem tag).

## 2026-10-06
- **Taxonomia `Atendimento`**: adicionados sinônimos `whatsapp`, `mensagem`,
  `pedido`. Por quê: a expansão era 100% helpdesk (`zendesk/support/chat`) e
  derrubava o WhatsApp Business do top-3 num caso Iniciante (PME BR que
  responde preço por mensagem) após a entrada de 4 tools novas no catálogo
  mudar o BM25. Corrige o golden `iniciante-3` (13/14 → 14/14) com melhoria
  real para o contexto BR (não overfit). ref: `tests/eval-rank-precision.py`.

## 2026-10-05
- **Removido stub duplicado `Claude Tag`** (frontmatter órfão em
  `references/ferramentas/nivel-4.md` com `url: null` e corpo que na
  verdade descrevia Workspace Agents com plano extinto "Team US$25/mês").
  O `index.json` deduplicava pelo `nome` e o ignorava (95 tools, 1 Claude
  Tag) — remoção sem perda de cobertura. Info válida do corpo (planos p/
  criar) foi incorporada à entry canônica `ChatGPT Workspace Agents`,
  atualizada com GA (Business/Enterprise/Edu), créditos a partir de
  06/jul/2026 e templates/agenda/API/RBAC.
- **Adicionados `ChatGPT Sites` (N2, [Site]), `ChatGPT Dots` (N4,
  [Agente]), `ChatGPT Plugins (diretório)` (N4, [IA]) e `Campfire (ONCE)`**
  (N5, [Atendimento]); nota Custom GPT atualizada com aposentadoria em
  11/dez/2026. `index.json`: 91 → 95 tools.
- **Corrigido `scripts/audit-catalogo.py`**: `TAGS_VALIDAS` agora inclui
  `Site`, `E-commerce`, `Pagamento` e `Browser` (todas no enum de
  `00-intro.md` e no schema) — zera 16 falsos "tag desconhecida".

## 2026-10-03
- **Corrigido bug de andaime no ranker:** 7 entradas tinham `perfil_minimo`
  acentuado (`Avançado`, `Intermediário` — Claude API, v0, Lovable, Framer,
  Shopify, Stripe, Mercado Pago) enquanto `PERFIL_ORD` só aceitava as formas
  sem acento. O `.get(..., 0)` do filtro caía no default **0 = Iniciante**,
  então ferramenta de nicho passava o filtro para cliente iniciante — o
  oposto da regra de andaime em `05-rota-decisao.md` (Passo 4). Era latente
  (não aparecia nos top-8 testados) mas é defeito de integridade.
  Corrigido com accent-folding (`_fold`) + default **restritivo** (2) para
  perfil fora do enum: esconder tool é o erro barato, vazar é o caro.
- **Auditoria: as tags `Marketing`, `Pensamento` e `Sales` NÃO estão vazias.**
  Uma leitura inicial as marcou como sem ferramenta; existem como
  `tags_secundarios` (Pensamento→ChatGPT/Claude/Gemini; Marketing e Sales→
  Treg/Monid) e `_tag_match` casa primária **e** secundária. O mapa em
  `05-rota-decisao.md` é honrado. Registrado em `docs/estado-catalogo.md`.
- **Diagnóstico de escala:** 91 ferramentas é o alvo real, não @150.
  `usage_telemetry` mostra 7 usadas em 2 relatórios — n=2 não sustenta
  conclusão de "dead weight". Teto declarado é 200, e a condição de
  reavaliação (200 entradas **E** queda medida) está longe.
- **4 testes novos** em `test_rank_candidates.py`: perfil acentuado não vaza,
  default restritivo, tags do mapa têm ferramenta, taxonomia sem tag órfã.
  Red-proof verificado: reintroduzir o accent-folding faz 3 testes falharem.

## 2026-08-19
- **Pre-commit verde**: corrigidos 2 drifts legados do commit 442bb03
  ("citação flexionada") — regenerado `01-schemas.md` via
  `build-schema-docs.py`; registrados os marcadores dinâmicos
  `[[CITE_CITACAO]]`/`[[PRONOME_CITE]]` em `check-render-sync.py`
  (DYNAMIC_MARKERS) e atualizado o token esperado na Regra 41 do
  `validate-recommendation-policy.py` (template agora usa o marcador, não
  a literal "o que você disse na conversa").
- **Adicionado `open-connector`** (N4, tag Gateway) — connector layer
  self-host Apache-2.0, 840+ provedores/8.3k actions, alternativa ao
  Composio/Pipedream via MCP+HTTP+SDK+CLI. Entry com schema completo.
- **Bifrost: anotado `MCP Server Library`** — catálogo curado de servidores
  MCP (sync, busca, install 1-clique, custom entries), v1.5.12+.

## 2026-08-16
- **Consolidadas 4 colisões de nome** (Cal.com, Windmill, Mercury Agent,
  Tarefas Agendadas) — entries cloud vs self-host compartilhavam o mesmo
  `nome` e o index.json deduplicava, perdendo uma delas. Renomeadas com
  sufixo disambiguador: `Windmill self-host`, `Mercury Agent self-host`,
  `Tarefas Agendadas (planos pagos)`; Cal.com manteve nome + self-host
  passou a ser distinguido. index.json: 76 → 75 tools, 0 duplicatas.
- **Migradas 4 entries N1–N3 usadas nos golden reais** para schema
  estruturado (WhatsApp Business, Slack, n8n, WhatsApp Business API) —
  exigido pelo eval de precisão do ranker (issue 4t9m): sem descricao_curta/
  quando_usar/features, o ranker não conseguia pontuar as ferramentas que
  os relatórios reais recomendam.
- **Migração em massa N1–N3 via `migrate-frontmatter.py` (prosa-aware):**
  +33 entries ganharam `quando_usar`/`quando_nao`/`descricao_curta`
  extraídos fielmente dos corpos (descricao_curta 43→67, quando_usar
  27→53, quando_nao 27→41 de 75). Cobertura N1–N3 segue o critério do
  plano ("conforme uso"): N4/N5 100%, N1–N3 parcial. Blocos de continuação
  com nome trocado no source (ex.: FM "Tally" com corpo do Google Agenda)
  foram protegidos por guard — não migrados para não contaminar.
- **Corrigido bug latente:** Airtable tinha frontmatter fragmentado sem
  `nome:` (continuation block) — build-index gerava entry placeholder.
  Frontmatter consolidado + campos estruturados completos.
- **Adicionado `tests/eval-rank-precision.py`** (issue 4t9m) — 9 casos
  rotulados (6 golden reais + 3 curadoria N4), gate precisão@3 ≥80%;
  resultado atual 9/9 = 100%. Roda no pre-commit e no CI.
- **Adicionado `camofox-browser`** (N4, tag Browser) — gap de anti-detection
  browsing; entry nasce com schema completo (7/7 campos estruturados).
- **Migradas as 4 gateways para schema estruturado** (Executor, Bifrost, Treg,
  OpenTag) — PoC da Fase 2 do plano de escala (catalogo @150). Nenhuma remoção.
- **Criados infra de escala:** `tag_taxonomy.json`, `scripts/rank_candidates.py`,
  `scripts/usage_telemetry.py`, `docs/watchlist.md`, `docs/HARDENING-150.md`,
  `SCHEMA.md`. Teto de crescimento: ≤ 200 tools (Regra 38).

## 2026-08-16 (2ª rodada)
- **Ranker: overlap ponderado → BM25 real** (`rank_candidates.py`): IDF
  calculado do corpus em memória (sem SQLite — BM25 é fórmula, FTS5 só é
  um engine que a implementa). Termos comuns ("cliente", "precisa") perdem
  peso. Eval segue 14/14 = 100%. Testes de determinismo + IDF no
  `test_rank_candidates.py`.
- **Curadoria manual automatizada: 33 entries N1–N3 preenchidas** (as
  anteriores "precisam de curadoria manual" foram resolvidas via script
  cirúrgico com conteúdo fiel aos corpos markdown — o agente pesquisa/decide
  em vez de deixar para humano). 75/75 entries agora têm `descricao_curta` +
  `quando_usar` + `quando_nao`. 6 entries que estavam em fallback básico
  (sem FM nenhum: Gemini, Adobe Firefly, Google AI Studio, Ideogram,
  Metricool, OpenSEO) ganharam FM completo.
- **Prevenção de recorrência no check-drift:** novas checagens —
  `descricao_curta` placeholder (invisível pro ranker), falta de
  `quando_usar`/`quando_nao`, e FM fragmentado sem `nome:` antes do bullet
  (causa raiz do bug Airtable — entry caía no fallback e sumia do ranking).
  +3 testes. Regra 40 no validate-recommendation-policy (100% do catálogo
  com tradeoffs estruturados).
- **Proposta 1 — Citação por ferramenta (`evidencia`):** campo opcional
  1–3 trechos LITERAIS do transcript no card "Mão na massa" (mini-quotes
  empilhadas, cada uma com aspas próprias — comunica que são trechos
  diferentes, não parágrafo). Citação do topo movida para DENTRO do card
  "A dor" com cite real "o que você disse na conversa" (era "citação
  destacada" genérica). Anti-alucinação mecânica: `run-golden-reais.py`
  valida que cada trecho é substring do transcript correspondente.
- **Proposta 2 — Diagrama "Seu processo atual" (`fluxo_atual`):** seção
  opcional (2–8 etapas) mostrando como o cliente trabalha HOJE, antes da
  mudança. Diagrama CSS puro (flex + setas →) gerado dos dados validados
  — a LLM nunca escreve HTML do diagrama, não quebra em mobile/print.
  Etapas tipadas: confirmado (cliente descreveu) / lacuna (algo entre
  passos — detalhe OBRIGATÓRIO com hipóteses, renderizado como "Não
  assumimos:") / duvida (incerto — detalhe obrigatório). NUNCA assume
  passo não dito no transcript. Regra 41 no policy validator.
