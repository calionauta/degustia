**Investimento:** alto. Instala, mantém infra, atualiza. Só para quem tem
equipe técnica ou o próprio cliente é técnico.

---
nome: Windmill self-host
tag: [Automação]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Self-host grátis (Apache-2.0/AGPLv3 dual); paga só infra/VPS."
url: "https://github.com/windmill-labs/windmill"
descricao_curta: "Automação + painéis internos self-host (scripts TS/Python/Go/Bash, App Builder, GitOps) sem limite de execução — paga só infra."
perfil_minimo: Intermediario

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "cliente precisa de automação + painéis internos (dashboards) com dados sensíveis"
  - "flexibilidade máxima de scripts customizados sem limite de execução"
  - "time de engenharia que prefere GitOps e workflow as code"
quando_nao:
  - "time sem capacidade de infra (Docker/servidor)"
  - "volume baixo que não justifica manter servidor (use Windmill cloud, N3)"
complementa: []
substitui: []
substituido_por: []
features:
  - "self-host"
  - "App Builder"
  - "workflow as code"
  - "GitOps"
  - "scripts TS/Python/Go/Bash"
  - "secrets management"
  - "dashboards internos"
licenca: "Apache-2.0"
regiao: [Global]
---
- **[Automação] Windmill self-host** — Mesmo que o Nível 3, mas na sua infra.
  **Quando usar:** cliente precisa de automação + painéis internos com
  dados sensíveis, ou quer flexibilidade máxima de scripts customizados
  sem limite de execução. Total controle, sem custo por execução.
<!-- multica.ai e eigent.ai foram movidos para experimental.md (🔬 Fronteira) -->
---
nome: Mercury Agent self-host
tag: [Agente]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT $0; paga só LLM API e infra (daemon no servidor do cliente)."
url: "https://mercuryagent.sh"
descricao_curta: "Agente multi-canal (Slack/Discord/Telegram/Signal/CLI) self-host na infra do cliente — mesma skill system, autopilot e second brain do cloud (N4)."
perfil_minimo: Intermediario

tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "cliente testou na cloud (N4) e quer migrar para self-host por custo, latência ou dados sensíveis"
  - "quer operar sem dependência de nuvem (roda 24/7 como daemon)"
  - "precisa de agente multi-canal com skill system na própria infra"
quando_nao:
  - "cliente sem capacidade técnica para manter daemon/servidor (use cloud N4)"
  - "hardware mínimo (Pi/Android) — PicoClaw é mais leve"
complementa: [PicoClaw]
substitui: []
substituido_por: []
features:
  - "multi-canal"
  - "skill system"
  - "autopilot"
  - "second brain"
  - "daemon 24/7"
  - "Slack"
  - "Discord"
  - "Telegram"
  - "Signal"
  - "CLI"
licenca: "MIT"
regiao: [Global]
---
- **[Agente] Mercury Agent self-host** — Agente multi-canal na sua infra.
  **O que faz:** mesma skill system, autopilot e second brain do Mercury
  Agent cloud (Nível 4), mas na sua própria infraestrutura. Roda 24/7
  como daemon. Conecta como bot no Slack, Discord, Telegram, Signal e CLI.
  **Canais:** Slack (bot por canal com @menção e DM), Discord (comandos
  via bot), Telegram (mensagens diretas), Signal, CLI.
  **Quando usar:** cliente testou na cloud (Nível 4) e quer migrar para
  self-host por questões de custo, latência ou dados sensíveis, ou quer
  controle total da operação (sem dependência de nuvem).
---
nome: PicoClaw
tag: [Agente]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT, US$ 0 — paga só a API do LLM (OpenAI, Anthropic, Gemini, DeepSeek, OpenRouter ou modelo local)."
url: "https://github.com/afjcjsbx/picoclaw"
descricao_curta: "Assistente pessoal de IA em Go, fork ativo do PicoClaw: 10-20 MB de RAM, 19+ canais, MCP e A2A, um binário em RISC-V/ARM/MIPS/x86."
perfil_minimo: Intermediario

tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "agente pessoal 24/7 com privacidade total em hardware barato (Pi, RISC-V, MIPS, Android)"
  - "quer 19+ canais e Web UI de operação sem montar stack própria"
  - "gateway mode: expor a IA por MCP/A2A para outros agents, ou orquestrar multi-agent no mesmo binário"
  - "quer memória local sem nuvem: contexto compactado em SQLite/FTS5 (opcional) + fatos em MEMORY.md/USER.md"
quando_nao:
  - "precisa de orquestração de coding agents com PR/worktree (use Multica ou OpenHands)"
  - "quer TUI de coding full-screen no terminal — o core não traz TUI"
  - "precisa de memória semântica (embedding) nativa — aqui só via plugin externo (Mem0, Honcho, Hindsight, Supermemory)"
complementa: [Mercury Agent self-host]
substitui: []
substituido_por: []
features:
  - "single binary"
  - "10-20 MB RAM"
  - "19+ canais"
  - "30+ providers"
  - "MCP nativo"
  - "A2A 1.0"
  - "Agent Plugins 1.0"
  - "Web UI"
  - "memoria: arquivos 2.2k + FTS5"
  - "5 arquiteturas"
licenca: "MIT"
regiao: [Global]
---
- **[Agente] PicoClaw** — Assistente pessoal de IA ultra-leve, self-host,
  escrito em Go. Esta entry acompanha o **fork `afjcjsbx/picoclaw`** (v0.5.9,
  dez/2026), que é o que roda hoje: repo próprio, com Web UI, plugins e A2A
  que o upstream não tem.
  **Camada:** agente pessoal multi-canal em hardware mínimo. Um binário
  estático de 48,1 MiB (build macOS ARM64 padrão), boot < 1s até em core de
  0,6 GHz, **10-20 MB de RAM** (RSS ocioso 37,9 MiB; footprint ~19 MiB),
  em RISC-V, ARM, MIPS, x86-64 e LoongArch — placa de US$ 10 serve, Android
  (APK/Termux) e Docker também.
  **O que faz:** **19+ canais** (Telegram, Discord, Slack, WhatsApp, Matrix,
  WeChat, QQ, LINE, WeCom, DingTalk, Feishu, VK, OneBot, MQTT, Delta Chat),
  **30+ providers** com roteamento por regra (barato para pergunta simples),
  **MCP nativo**, **Agent Plugins 1.0** (skill + MCP empacotados), **A2A 1.0**
  (agente chama e é chamado por outro agente), visão para imagem/arquivo,
  skills do ClawHub, cron e web search. **Gateway mode:** vira backend de IA
  via MCP/A2A/REST.
  **Memória (três camadas, nenhuma vetorial):**
  1. **Fatos duráveis** — a tool `memory` escreve em `memory/MEMORY.md`
     (máx. **2 200 chars**: ambiente, projetos, decisões, lições) e `USER.md`
     (máx. **1 375 chars**: quem é o usuário). Entra no system prompt como
     snapshot congelado no início da sessão — a escrita aparece na sessão
     seguinte, e é o que mantém o cache de prompt quente. Estourou o teto?
     A tool devolve `success: false` com quanto liberar, nada é descartado
     em silêncio. Ligada por padrão.
  2. **Contexto curto (Seahorse, opcional)** — `context_manager: "seahorse"`
     (o default é `legacy`, sem banco). Indexa **só o transcript das sessões**
     (JSONL é a fonte; SQLite é índice derivado) com **FTS5 tokenizer
     trigram** — busca *lexical*, sem embedding — compacta turnos antigos em
     sumário com orçamento `context_window − max_tokens`, protege as últimas
     **32** unidades da compactação e devolve detalhe por `short_grep` /
     `short_expand`. **Sem criptografia.**
  3. **Semântica: só externa** — Mem0, Honcho, Hindsight ou Supermemory pelo
     cliente MCP + hooks de Agent Plugin (`recall` antes do LLM, `capture`
     depois do turno). Com isso dá para compilar `no_seahorse` e deixar o
     externo ser a fonte da verdade.
  **Quando usar:** cliente que quer agente pessoal 24/7 com privacidade total
  em hardware barato (Pi/RISC-V/Android) — dados 100% locais, sem nuvem, e
  canais asiáticos (QQ, LINE, WeCom, DingTalk, Feishu) nativos.
  **Quando evitar:** cliente que precisa de orquestração de coding agents com
  PR/worktree (Multica, OpenHands), de TUI de coding full-screen — o core não
  traz TUI — ou de **memória semântica nativa**: aqui memória local é lexical
  (FTS5) e com teto de caracteres; embedding só via plugin externo. Para
  memória "Second Brain" consolidada com autopilot e 31+ tools prontos,
  Mercury Agent é o pacote mais completo.
  **PicoClaw vs Mercury (decisão rápida):**
  - Hardware limitado (Pi/RISC-V/Android, <512MB RAM), 19+ canais, MCP/A2A
    → **PicoClaw** (Go, 10-20 MB, ~99% menor e ~400x mais rápido no boot).
  - Servidor normal + Second Brain pronto, skill system, autopilot, 31+ tools
    → **Mercury** (Node, mais pesado; 6 canais ocidentais, sem MCP).
  - Ambos são self-host e pagam só LLM API.
  (GitHub: github.com/afjcjsbx/picoclaw. Docs do fork:
  afjcjsbx.github.io/picoclaw.)
---
nome: heypi
tag: [Agente]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT $0; paga só infra (Node + SQLite) e LLM API."
url: "https://heypi.dev"
descricao_curta: "Framework TypeScript para agentes de chat multi-usuário em canais compartilhados (Slack/Discord/Telegram) com aprovações, auditoria e ferramentas em sandbox."
perfil_minimo: Intermediario

tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "equipe usa Slack/Discord/Telegram e quer um agente de IA compartilhado no canal"
  - "precisa de governança (aprovações antes de ações sensíveis) e auditoria"
  - "dados no seu servidor (auto-hospedado)"
quando_nao:
  - "profissional individual (sem equipe) — prefira assistentes single-player"
  - "sem capacidade técnica para Node.js/Docker"
complementa: []
substitui: []
substituido_por: []
features:
  - "multi-usuário"
  - "aprovações"
  - "auditoria"
  - "sandbox Docker"
  - "memória SQLite"
  - "segredos"
  - "jobs agendados"
  - "painel admin"
licenca: "MIT"
regiao: [Global]
---
- **[Agente] heypi** — Framework TypeScript para agentes de chat multi-usuário.
  **O que faz:** agente de IA que opera em canais compartilhados do Slack, Discord
  e Telegram — toda a equipe interage com o mesmo agente. Inclui aprovações para
  ações sensíveis, trilha de auditoria, ferramentas em sandbox (Docker, just-bash),
  memória persistente (SQLite), segredos, jobs agendados e painel admin.
  **Quando usar:** cliente tem equipe usando Slack/Discord e quer um agente de IA
  compartilhado no canal da equipe — para DevOps, suporte, operações — com
  governança (aprovações antes de executar ações sensíveis) e auditoria.
  **Diferencial:** ao contrário de assistentes single-player (ChatGPT, Claude), o
  heypi é multi-usuário por design — um agente que todo o time vê e usa. Open-source
  (MIT), auto-hospedado, dados no seu servidor.
  **Quando evitar:** cliente é profissional individual (sem equipe) — prefira
  assistentes single-player. Cliente sem capacidade técnica para Node.js/Docker.
  (Self-host via npm: npm create heypi@latest. Requer Node.js + SQLite.
  GitHub: github.com/hunvreus/heypi. Docs: heypi.dev/docs.)
---
nome: RunFusion
tag: [Dev]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT $0; paga só LLM API e infra."
url: "https://github.com/Runfusion/Fusion"
descricao_curta: "Orquestrador multi-agente para dev software: agents plan, code, review e fazem ship de software em worktrees isolados."
perfil_minimo: Avancado

tags_secundarios: [Orquestrador, Agente]
quando_usar:
  - "time de desenvolvimento quer automatizar parte do ciclo de desenvolvimento (plan, code, review, ship) em background"
  - "agents trabalhando em worktrees isolados sem interferir no trabalho humano"
quando_nao:
  - "time sem devs/capacidade de operar agentes de desenvolvimento"
complementa: [OpenHands]
substitui: []
substituido_por: []
features:
  - "multi-agente"
  - "plan"
  - "code"
  - "review"
  - "ship"
  - "worktrees isolados"
licenca: "MIT"
regiao: [Global]
---
- **[Dev] RunFusion (Fusion)** — Orquestrador multi-agente para dev software.
  **O que faz:** agents plan, code, review e fazem ship de software
  em worktrees isolados. Open-source (MIT).
  **Quando usar:** time de desenvolvimento quer automatizar parte do
  ciclo de desenvolvimento — plan, code, review e ship — com agents
  rodando em worktrees isolados.
---
nome: Cal.com self-host
tag: [Agenda, Dev]
nivel: 5
custo_min: 0
custo_max: 50
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Self-host é grátis. VPS R$ 50/mês."
url: "https://github.com/calcom/cal.com"
descricao_curta: "Cal.com auto-hospedado (Docker): mesma plataforma de agendamento do N1 na sua infra — controle total de dados."
perfil_minimo: Avancado

tags_secundarios: [Base]
quando_usar:
  - "agendamento com dados sensíveis (controle total, sem dependência de SaaS)"
  - "branding completo / customização ilimitada"
  - "volume alto de bookings que justifica manter a infra própria"
quando_nao:
  - "cliente sem capacidade de infra (Docker/VPS) — use Cal.com cloud (N1)"
  - "volume baixo (o N1 free resolve)"
complementa: [Cal.com]
substitui: []
substituido_por: []
features:
  - "self-host"
  - "Docker"
  - "booking"
  - "sincroniza calendário"
  - "Stripe"
  - "Zoom/Meet/Cal Video"
licenca: "MIT"
regiao: [Global]
---
- **[Agenda] Cal.com self-host** — Cal.com auto-hospedado (Docker). Requer dev.
  **O que faz:** mesma plataforma de agendamento do Nível 1, mas na sua
  própria infraestrutura. Controle total de dados, customização ilimitada,
  sem dependência de SaaS.
  **Quando usar:** cliente precisa de agendamento com dados sensíveis,
  quer branding completo, ou tem volume alto de bookings que justifica
  manter a infra própria.
---
nome: n8n self-host
tag: [Automação, Dev]
nivel: 5
custo_min: 0
custo_max: 50
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Self-host é grátis. VPS a partir de R$ 30/mês (Hostinger com instalação de 1 clique)."
url: "https://github.com/n8n-io/n8n"
descricao_curta: "n8n auto-hospedado: mesma automação visual do N3, sem limite de execução e com dados no seu servidor. Hostinger oferece instalação de 1 clique (VPS KVM, a partir de R$ 30/mês), sem necessidade de Docker."
perfil_minimo: Iniciante

tags_secundarios: [Orquestrador]
quando_usar:
  - "volume alto de execuções que estoura o plano cloud Starter (N3)"
  - "dados sensíveis que não podem sair da infra do cliente"
quando_nao:
  - "sem capacidade de infra E sem budget mínimo de VPS — use Activepieces cloud free (N3) ou o Starter do n8n"
complementa: []
substitui: []
substituido_por: []
features:
  - "self-host"
  - "1 clique via Hostinger"
  - "visual workflow"
  - "webhooks"
  - "execuções ilimitadas"
licenca: "Sustainable Use License"
regiao: [Global]
---
- **[Automação] n8n self-host** — n8n auto-hospedado, sem limite de execuções. Hostinger oferece instalação de 1 clique a partir de R$ 30/mês (VPS KVM), sem necessidade de Docker. HostGator e KingHost também oferecem instalação automática no Brasil. Para clientes no Brasil, o self-host deixou de exigir conhecimento de Docker.

---
nome: Activepieces self-host
tag: [Automação, Dev]
nivel: 5
custo_min: 0
custo_max: 30
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Community Edition (MIT): software grátis, execuções ilimitadas e todas as 775 integrações. Só se paga o servidor — VPS Hostinger KVM 1 a partir de R$ 29,99/mês (24 meses; renovação R$ 59,99/mês) com template Docker de 1 clique."
url: "https://github.com/activepieces/activepieces"
descricao_curta: "Activepieces auto-hospedado (MIT): 775 integrações, chat-to-automation e execuções ilimitadas sem custo de licença. Hostinger tem template Docker de 1 clique a partir de R$ 29,99/mês."
perfil_minimo: Iniciante
tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "quer automação self-hosted sem custo de licença e sem limite de execuções"
  - "credenciais e dados do cliente não podem sair da própria infra"
  - "quer o mesmo produto que o cliente já usa na cloud, só que no servidor dele"
  - "cliente não tem容器 Docker: a Hostinger instala com 1 clique"
quando_nao:
  - "sem servidor e sem orçamento de VPS — use Activepieces cloud free (N3)"
  - "precisa de SSO/SCIM, projetos e audit log (features EE pagas)"
  - "a equipe exige o ecossistema de templates e a comunidade maiores do n8n"
complementa: []
substitui: []
substituido_por: []
features:
  - "self-host MIT"
  - "775 integrações"
  - "1 clique via Hostinger"
  - "chat-to-automation"
  - "execuções ilimitadas"
  - "MCP server com todas as peças"
  - "steps de código JS/Python"
licenca: "MIT"
regiao: [Global]
---
- **[Automação] Activepieces self-host** — Activepieces auto-hospedado, MIT e ilimitado.
  **O que faz:** a mesma automação visual do Nível 3 rodando no servidor do
  cliente: 775 peças (6.759 ações), chat-to-automation (descreve o fluxo em
  linguagem natural e ele monta), construtor de agentes de IA, Tables e um
  MCP server que expõe todas as integrações para Claude, Cursor ou
  qualquer cliente MCP. Passos de código em JS/Python para o que o no-code
  não cobre.
  **Custo:** Community Edition é MIT — sem custo de licença, sem limite de
  execuções, todas as 775 integrações incluídas. Só se paga a
  infraestrutura. Duas formas de instalar: um único container Docker com
  banco embutido (PGLite, ideal para uso pessoal) ou o self-host completo
  com Docker Compose + PostgreSQL + Redis, que é o que aguenta produção.
  **Quando usar:** cliente quer automação self-hosted sem custo de licença,
  os dados e as credenciais não podem sair da infra dele, ou quer
  continuar usando o mesmo produto que já usa na cloud.
  **Diferencial:** único dos orquestradores open-source com cloud gratuito
  permanente E self-host no mesmo produto — o n8n só é gratuito
  auto-hospedado. MIT de verdade: o self-host não é "edição limitada".
  **Quando evitar:** sem servidor e sem orçamento de VPS (use a cloud free).
  Governança corporativa (SSO/SCIM, projetos, audit log) é feature
  Enterprise paga. E se o time exige o ecossistema de templates e a
  comunidade maiores, o n8n self-host é mais maduro.
  **1 clique na Hostinger:** hostinger.com/br/applications/activepieces
  entrega template Docker pronto no VPS — KVM 1 a partir de R$ 29,99/mês
  (pagamento em 24 meses; renovação R$ 59,99/mês), com Gerenciador Docker,
  updates em 1 clique e domínio grátis por 1 ano.

---
nome: Campfire (ONCE)
tag: [Atendimento]
nivel: 5
custo_min: 0
custo_max: 50
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Software 100% grátis (MIT, sem assinatura); paga só o servidor (VPS ~R$50/mês)"
url: "https://once.com/campfire"
descricao_curta: "Chat interno self-host (37signals, MIT): salas, DMs, @menções, arquivos e busca num container Docker; sem mensalidade por usuário."
perfil_minimo: Intermediario
tags_secundarios: [Dev]
quando_usar:
  - "time quer chat interno próprio sem mensalidade por usuário (fuga do Slack/Teams)"
  - "dados precisam ficar no próprio servidor (inclusive rede isolada/air-gap)"
  - "alguém consegue operar um VPS (instalação em 1 comando, updates automáticos)"
quando_nao:
  - "time depende de integrações (Jira, GitHub, PagerDuty) ou threads (prefira Slack/Mattermost)"
  - "precisa de app mobile nativo, SSO/LDAP ou auditoria/compliance (inexistentes)"
  - "ninguém para cuidar de servidor, backup e updates (prefira Slack cloud, N1)"
complementa: []
substitui: []
substituido_por: []
features:
  - "self-host Docker"
  - "salas com controle de acesso"
  - "DMs"
  - "@menções"
  - "arquivos com preview"
  - "busca"
  - "Web Push"
  - "PWA mobile"
  - "bot API HTTP"
  - "MIT sem assinatura"
licenca: "MIT"
regiao: [Global]
---
- **[Atendimento] Campfire (ONCE)** — Chat interno self-host da 37signals.
  **O que faz:** salas com controle de acesso, DMs, @menções, anexos com
  preview, busca, notificações Web Push e mobile via PWA — o básico do Slack
  num container Docker único (Rails + SQLite + SSL automático), instalável
  com 1 comando (`curl https://get.once.com/campfire | sh`) em VPS, servidor
  local ou até rede isolada. Updates automáticos diários (desligável).
  Software grátis (MIT, código em github.com/basecamp/once-campfire);
  paga-se só o servidor (~R$50/mês; 250 usuários cabem em 2 GB/1 CPU).
  **Quando usar:** time que só conversa (sem integrações) e quer zerar a
  mensalidade por usuário, ou precisa de dados 100% próprios/air-gap.
  Conta real: Slack Pro em 50 assentos ≈ US$4.350/ano para sempre; Campfire
  ≈ R$600/ano de VPS. Ideal como chat primário simples, backup do Slack ou
  espaço privado isolado (diretoria, evento, comunidade via QR).
  **Diferencial:** vs Slack — custo recorrente zero e dados próprios; vs
  Mattermost/Rocket.Chat — bem mais simples de operar, porém sem o
  ecossistema de integrações e recursos enterprise deles.
  **Quando evitar:** fluxos vivem de integrações/threads (só tem bot API
  HTTP simples — sem loja de apps, sem import de Slack/Teams); mobile é PWA
  (sem app nativo); sem SSO/LDAP, retenção, exports de compliance ou SLA.
  Single-tenant (grupos separados = deploys separados); e-mail do admin
  aparece na página de login.
  **DICA_RAPIDA:** "Suba num VPS com o comando de 1 linha, crie as salas
  (#geral, #projetos, #avisos) e convide o time por e-mail. Teste 2 semanas
  em paralelo ao Slack antes de migrar."

---
nome: Postmill
nivel: 5
custo_min: 0
custo_max: 249
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Self-host grátis (AGPL-3.0) + 30 dias de trial no cloud. AGPL permite hospedar para clientes, mas mudanças no código precisam ser publicadas."
url: "https://postmill.ai"
perfil_minimo: Avancado
tag:
- Social
descricao_curta: "Gestão de redes sociais open-source (AGPL) para agências e times multi-marca: calendário, 45+ canais, designer de imagem/vídeo embutido, analytics e inbox — self-host ou cloud."
tags_secundarios: [Design]
quando_usar:
  - "agência ou time multi-marca que quer calendário, inbox, analytics e design num só lugar, com dados na própria infra"
  - "cliente quer substituir Buffer/Hootsuite/Sprout economizando 5-10x e aceita manter Docker/Postgres"
  - "precisa de canais que os SaaS baratos não cobrem (Mastodon, Bluesky, Nostr, WordPress, Telegram, Discord)"
quando_nao:
  - "cliente sem capacidade técnica nem VPS — use Postiz cloud ou Buffer (SaaS)"
  - "quer ferramenta pronta com plano grátis de verdade — o self-host exige Postgres, Redis e deploy"
  - "precisa de suporte com SLA (self-host não tem compromisso de suporte)"
complementa: [Postiz]
substitui: [Buffer, Hootsuite]
substituido_por: []
features:
  - "calendário visual"
  - "45+ canais"
  - "designer imagem+vídeo"
  - "AI Designer"
  - "BYOK 31 provedores"
  - "inbox de comentários"
  - "analytics persistido"
  - "RSS auto-post"
  - "webhooks"
  - "API + MCP + SDK"
  - "multi-marca (Brand Studio)"
  - "campanhas com relatório de cliente"
licenca: "AGPL-3.0"
regiao: [Global]
---
- **[Social] Postmill** — Gestão de redes sociais open-source para agências (>45 canais + designer).
  **O que faz:** calendário visual de publicação, 45+ canais (X, LinkedIn,
  Instagram, Threads, TikTok, YouTube, Pinterest, Mastodon, Bluesky, Nostr,
  WordPress, Telegram, Discord…), composer único com preview por canal,
  inbox de comentários de todas as redes, analytics persistido com comparação
  de período e melhores horários, campaigns com relatório de cliente, e um
  designer embutido de imagem **e vídeo** (canvas em camadas + timeline, 46
  ferramentas de mídia) — sem ida e volta ao Canva/CapCut. IA com chaves
  próprias (BYOK, 31 provedores), então sem crédito nem taxa por assento de IA.
  **Quando usar:** agência ou time multi-marca que hoje paga Buffer, Hootsuite
  ou Sprout Social por canal/assento e quer consolidar publicação **e** design
  num só lugar, na própria infraestrutura. A conta fecha fácil: Starter do
  cloud custa US$9/mês (3 canais) contra US$5-10/canal/mês do Buffer, e
  US$99 do plano Team (10 assentos, 30 canais) compra **um** assento de
  Hootsuite.
  **Diferencial:** é o único desta lista que junta **agendamento + editor de
  imagem/vídeo + inbox + analytics + campanha** com licença AGPL — o designer
  embutido elimina o Canva e o CapCut do fluxo de social. Também é o que tem
  a maior cobertura de canais entre as opções self-host (inclui redes
  federadas e blog/chat, não só as redes grandes).
  **Quando evitar:** cliente sem quem cuide de VPS (Postgres + Redis +
  deploy) nem de updates — nesse caso use o cloud da própria Postmill, ou
  Buffer/Metricool, que são SaaS. Se o cliente **só** precisa agendar e o
  volume é pequeno, a complexidade não se paga: Buffer resolve.
  (Cloud: postmill.ai — Starter US$9/mês (1 assento, 3 canais, 100 posts),
  Pro US$29 (3 assentos, 10 canais, API+MCP), Team US$99 (10 assentos, 30
  canais, RBAC), Agency US$249 (25 assentos, 100 canais), 30 dias grátis com
  cartão. Self-host: grátis sob AGPL-3.0, imagem
  `ghcr.io/postmill-ai/postmill-app`. Verificar preços atuais na web.)
  **Nota de licença:** nasceu como fork do Postiz (crédito no README). A
  AGPL vale para quem **hospeda para terceiros**: é permitido comercialmente,
  mas alterações no código precisam ser publicadas — para um cliente que só
  usa a ferramenta internamente, isso é irrelevante.

---
nome: Hermoso
nivel: 5
custo_min: 0
custo_max: 149
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Cloud grátis com 165 créditos (30 no cadastro + 135 progressivos), sem cartão; até 10 posts em 3 canais e o selo Hermoso. O self-host é grátis (Apache-2.0), mas usa IA hospedada por padrão."
url: "https://hermoso.ai"
perfil_minimo: Avancado
tag:
- Marketing
descricao_curta: "Plataforma de marketing open-source (Apache-2.0) dirigida por IA via MCP: cria os anúncios, publica em todas as redes, roda as campanhas pagas, envia e-mail, automatiza DMs e monta o site."
tags_secundarios: [Social]
quando_usar:
  - "cliente quer produção de anúncio + distribuição + campanha paga no mesmo lugar, comandado pelo agente que ele já usa (ChatGPT, Claude, Cursor) via MCP"
  - "quer controle dos dados e das chaves de IA, sem markup de modelo nem taxa por assento"
  - "precisa da esteira completa: anúncio, post, e-mail, DM, CRM, analytics e site"
quando_nao:
  - "a dor é só agendar posts — escopo grande demais e mais complexo de operar (prefira Postmill, Postiz ou Buffer)"
  - "cliente sem capacidade técnica: o caminho de self-host exige Docker e conexão de contas próprias; o caminho hospedado é outro SaaS (e cobra por crédito)"
  - "precisa de garantia de dados 100% próprios — por padrão a IA e a conexão de plataformas passam pelo serviço hospedado da Hermoso"
complementa: [Postmill, Postiz]
substitui: [Buffer, Hootsuite, Mailchimp, ManyChat]
substituido_por: []
features:
  - "pesquisa de anúncio (Ad Spy)"
  - "criação de anúncio com IA"
  - "anúncios em 16 plataformas"
  - "publicação e agendamento"
  - "inbox unificado"
  - "automação de DM"
  - "e-mail"
  - "SMS e voz"
  - "CRM"
  - "analytics"
  - "comércio (Shopify)"
  - "criadores"
  - "sites e apps (Launch)"
  - "MCP + CLI"
  - "aprovação antes de publicar/gastar"
licenca: "Apache-2.0"
regiao: [Global]
---
- **[Marketing] Hermoso** — Plataforma de marketing open-source dirigida por IA via MCP.
  **O que faz:** é a esteira de marketing inteira num só sistema: pesquisa os
  anúncios que já funcionam no mercado (bibliotecas da Meta, Google e
  LinkedIn), gera criativos (imagem, vídeo, UGC, storyboard, legenda),
  **publica e agenda** em todas as redes, roda as campanhas pagas em 16
  plataformas, envia e-mail, automatiza DM, tem CRM, analytics, comércio
  (Shopify) e até monta o site/app (Launch). Tudo operável pelo agente que o
  cliente já usa — ChatGPT, Claude, Cursor — via MCP, ou pelo agente embutido.
  **Quando usar:** cliente quer **produzir anúncio e distribuí-lo** no mesmo
  fluxo, com o agente comandando — e principalmente quando hoje ele paga
  Higgsfield (criativo), Hootsuite/Buffer (post), Mailchimp (e-mail) e
  ManyChat (DM) separadamente. Também faz sentido quando quer as chaves de IA
  próprias sem markup de modelo.
  **Diferencial:** é a única opção do catálogo que liga **pesquisa → criativo
  → publicação → campanha paga → site** no mesmo lugar, e a única feita
  MCP-first: o cliente não troca de ferramenta, só pluga o agente. Nada que
  publique, gaste ou apague roda sem confirmação explícita — o que responde
  direto à objeção "não quero IA postando sozinha".
  **Quando evitar:** se a dor é **só agendar posts**, o escopo é grande demais
  e a operação é mais pesada que Postmill, Postiz ou Buffer — não use um
  canivete suíço para um parafuso. Cliente sem perfil técnico também sofre: o
  self-host pede Docker e conectar as contas em cada plataforma; o caminho
  hospedado resolve, mas é outro SaaS.
  (Self-host: grátis sob Apache-2.0, imagem `ghcr.io/hermoso-ai/hermoso` e
  npm. Cloud: grátis com 165 créditos; Starter US$29/mês (1.000 créditos,
  post ilimitado), Pro US$69 (2.400), Studio US$149 (5.200). Créditos só são
  gastos em rodar modelo de IA e na pesquisa do Ad Spy — publicar, agendar e
  analytics não consomem crédito. Verificar preços atuais na web.)
  **Nota de disponibilidade:** "open-source" aqui é da **plataforma**, não do
  serviço. Por padrão, modelos, conexão das contas de anúncio e hospedagem
  dos sites passam pelo serviço hospedado da Hermoso; rodar 100% com as
  próprias chaves e contas exige abrir app de desenvolvedor em cada
  plataforma. O CLI e os plugins instalados pelo repositório são MIT.

---
nome: GoModel
tag: [Gateway, Dev]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT, self-host grátis e ilimitado. Recursos Pro (routing inteligente, SSO) exigem licença paga; o core é aberto."
url: "https://github.com/ENTERPILOT/GoModel"
descricao_curta: "AI Gateway em Go (um binário, Docker): 30+ provedores, cache semântico, budgets por time, failover, MCP gateway e OTel."
perfil_minimo: Avancado
tags_secundarios: [Automação, Orquestrador]
quando_usar:
  - "time usa 2+ provedores de LLM e quer endpoint único com failover automático"
  - "precisa cortar custo de token com cache exato e semântico na camada de gateway"
  - "quer budget por usuário, time ou chave, com bloqueio suave ao estourar"
  - "precisa agregar servidores MCP atrás de um único endpoint autenticado"
  - "infra pequena: um binário Go consome bem menos que gateways em Python"
quando_nao:
  - "pessoa física com 1 provedor e sem preocupação de custo (o SDK resolve)"
  - "precisa de orquestração de fluxos de trabalho (use n8n ou Windmill)"
  - "cliente não tem perfil técnico para manter e atualizar serviço self-host"
complementa: [n8n self-host, Windmill self-host]
substitui: []
substituido_por: []
features:
  - "30+ provedores de LLM"
  - "OpenAI, Anthropic e Gemini compatíveis"
  - "cache exato e semântico"
  - "budgets por usuário, time e chave"
  - "failover e retry automático"
  - "MCP gateway"
  - "guardrails e plugins"
  - "métricas Prometheus e OpenTelemetry"
  - "binário único em Go"
  - "MIT"
licenca: "MIT"
regiao: [Global]
---
- **[Gateway] GoModel** — AI Gateway self-host em Go, um binário só.
  **O que faz:** proxy único na frente de 30+ provedores de LLM (OpenAI,
  Anthropic, Gemini, Bedrock, Groq, Mistral, Ollama, vLLM, SGLang e outros),
  expondo API compatível com OpenAI (`/v1`), Anthropic (`/v1/messages`) e
  Gemini (`/v1beta`). Traz cache exato e semântico, budgets por usuário/time/
  chave, failover e retry, roteamento inteligente, guardrails, MCP gateway,
  métricas Prometheus/OpenTelemetry e passthrough para APIs nativas.
  **Quando usar:** time que já paga 2+ provedores e quer cortar custo e
  ganhar resiliência sem trocar de SDK — a compatibilidade com as três APIs
  mais usadas significa mudar a URL, não o código. O cache semântico é o
  diferencial econômico: prompts parecidos respondem sem nova chamada paga.
  **Quando evitar:** pessoa física com um provedor só; quem precisa
  orquestrar fluxos (isso é n8n/Windmill, não gateway); cliente sem perfil
  técnico para manter serviço self-host.
  **Diferencial vs Bifrost:** mesma categoria (LLM + MCP gateway), licenças
  diferentes — Bifrost é Apache-2.0 com cloud Enterprise pago; GoModel é MIT
  com recursos Pro sob licença. GoModel é um binário Go único (mais leve);
  Bifrost tem catálogo de servidores MCP e cloud gerenciado. Escolha pelo
  peso da infra e pela licença que o cliente aceita.
  **GoModel + n8n/Windmill:** complementares. O orquestrador decide o fluxo;
  o gateway cuida de roteamento, custo e credencial de LLM.
  (Self-host: grátis sob MIT — `docker run -p 8080:8080 enterpilot/gomodel`.
  Recursos Pro exigem licença; verificar preços atuais na web.)

---

nome: New API
tag: [Gateway, Dev]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "AGPL-3.0, self-host grátis e ilimitado. Não há plano pago oficial."
url: "https://github.com/QuantumNous/new-api"
descricao_curta: "Gateway de IA self-host (AGPL): 4 protocolos, quotas e assinaturas por usuário, console web, plugins JS e gateway MCP."
perfil_minimo: Avancado
tags_secundarios: [Automação, Base]
quando_usar:
  - "precisa cobrar ou distribuir acesso a LLM por usuário, grupo ou assinatura"
  - "quer console web para gerenciar canais, modelos, quotas e logs de uso"
  - "precisa falar OpenAI, Anthropic, Gemini e Responses no mesmo endpoint"
  - "quer API key restrita por grupo, com permissões finas"
  - "precisa de tarefas assíncronas de imagem/vídeo extensíveis por plugin JS"
quando_nao:
  - "só precisa de proxy com fallback simples (GoModel ou Bifrost têm menos superfície)"
  - "licença AGPL-3.0 é impedimento legal para o cliente"
  - "cliente sem capacidade de manter serviço self-host com banco de dados"
  - "precisa de orquestração de workflows (use n8n ou Windmill)"
complementa: [n8n self-host, Windmill self-host]
substitui: [Bifrost]
substituido_por: []
features:
  - "OpenAI, Anthropic, Gemini e Responses"
  - "quotas e assinaturas por usuário"
  - "console web multi-idioma"
  - "grupos e permissões finas"
  - "OAuth, OIDC, passkey e 2FA"
  - "plugins JS para tarefas assíncronas"
  - "gateway MCP"
  - "precificação por expressão"
  - "cache e logs de uso"
  - "AGPL-3.0"
licenca: "AGPL-3.0"
regiao: [Global]
---
- **[Gateway] New API** — gateway de IA self-host com cara de produto.
  **O que faz:** consolida OpenAI Chat/Responses, Anthropic Messages e Gemini
  atrás de uma API só, com console web para configurar canais, mapear
  modelos, definir quotas, cobrar assinaturas e auditar uso. Tem grupos com
  permissões finas, API keys restritas, OAuth/OIDC/passkey/2FA, precificação
  por expressão (tiers de uso), cache contabilizado e plugins JavaScript que
  estendem APIs de tarefa assíncrona (imagem, vídeo).
  **Quando usar:** quando o problema não é só rotear LLM, mas **distribuir
  acesso** — vários usuários, times ou até clientes usando o mesmo gateway
  com quota e cobrança separadas. É o mais próximo de um "painel de provedor
  de IA interno" entre as opções open-source.
  **Quando evitar:** se a dor é só fallback entre provedores, GoModel ou
  Bifrost resolvem com menos superfície. Licença **AGPL-3.0** é copyleft forte
  — se o cliente distribui software ou tem política contra AGPL, descarte
  antes de propor. Exige banco de dados e manutenção de serviço.
  **Diferencial vs Bifrost/GoModel:** New API é sobre **gestão de acesso e
  cobrança** (usuários, grupos, assinatura, console); Bifrost e GoModel são
  sobre **roteamento e governança de tráfego** (fallback, cache, guardrails).
  Podem coexistir, mas raramente faz sentido empilhar os três.
  (Self-host: grátis sob AGPL-3.0, imagem Docker oficial. Verificar canais
  suportados e preços atuais na web.)

---

nome: Beszel
tag: [Dev]
nivel: 5
custo_min: 0
custo_max: 30
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "MIT, self-host grátis e ilimitado. O custo real é a VPS."
url: "https://github.com/henrygd/beszel"
descricao_curta: "Monitoramento de servidores leve (hub + agent, PocketBase): CPU, disco, Docker, alertas e histórico, roda em 1 VPS."
perfil_minimo: Intermediario
tags_secundarios: [Analytics, Automação]
quando_usar:
  - "precisa saber que um servidor ou container caiu antes do cliente reclamar"
  - "quer histórico de CPU, memória, disco e rede de várias máquinas num painel só"
  - "precisa de alerta por Telegram, Discord, Slack ou e-mail quando algo passa do limite"
  - "quer métricas por container Docker, não só do host"
  - "infra pequena: precisa ser mais leve que Zabbix, Grafana ou Prometheus"
quando_nao:
  - "precisa de métricas de aplicação (APM, trace, erro por endpoint)"
  - "precisa de monitoramento de Kubernetes com métricas de cluster e service mesh"
  - "quer dashboard totalmente customizável com queries próprias (Grafana é o caminho)"
complementa: [Windmill self-host, n8n self-host]
substitui: []
substituido_por: []
features:
  - "hub e agent"
  - "histórico de CPU, memória e disco"
  - "métricas por container Docker"
  - "alertas multi-canal"
  - "multi-usuário"
  - "OAuth e OIDC"
  - "monitoramento de rede"
  - "backup automático"
  - "leve"
  - "MIT"
licenca: "MIT"
regiao: [Global]
---
- **[Dev] Beszel** — monitoramento de servidores leve, self-host.
  **O que faz:** arquitetura hub + agent. O hub (PocketBase) mostra um painel
  com histórico de CPU, memória, disco, I/O e rede de cada máquina; alertas
  configuráveis por limite, com notificação em Telegram, Discord, Slack,
  ntfy, Gotify, Pushover, PagerDuty ou webhook. Mede também por container
  Docker/Podman e suporta multi-usuário, OAuth/OIDC e backup automático.
  **Quando usar:** quando o cliente tem servidor, VPS ou máquina on-premise e
  ninguém sabe que algo caiu até o cliente reclamar. É a opção mais leve da
  categoria: roda confortavelmente em 1 VPS pequena, sem Prometheus nem
  banco externo. Instala em minutos e o agent é um binário só.
  **Quando evitar:** não é APM — não mostra erro de aplicação, trace nem
  latência por endpoint. Para Kubernetes com métricas de cluster, ou para
  dashboards com queries próprias (Grafana), outra ferramenta é o caminho.
  **Diferencial vs Pulse:** Beszel tem foco em host/container com setup
  simples e leve. Pulse é mais forte em Proxmox (cobertura de backup, PBS) e
  Kubernetes, com camada de IA opcional (Patrol). Para 2-5 VPS, Beszel
  resolve com menos peças.
  (Self-host: grátis sob MIT — `docker run henrygd/beszel`. Verificar preços
  e planos de nuvem na web.)

---

nome: Pulse
tag: [Dev]
nivel: 5
custo_min: 0
custo_max: 30
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Comunidade (MIT): monitoramento self-host completo, sem limite de sistemas. Pro (Patrol com investigação, RBAC, auditoria, relatórios) é pago."
url: "https://github.com/rcourtman/Pulse"
descricao_curta: "Monitoramento self-host de Proxmox, Docker, Kubernetes e TrueNAS: histórico, cobertura de backup, alertas e Patrol com IA."
perfil_minimo: Avancado
tags_secundarios: [Analytics, Automação]
quando_usar:
  - "cliente tem Proxmox e precisa ver VM sem backup ou job de sync falhando"
  - "precisa monitorar Docker, Kubernetes, TrueNAS e hosts no mesmo painel"
  - "quer histórico de métricas sem manter Prometheus nem banco externo"
  - "precisa de checagem de disponibilidade (ping, TCP, UDP, HTTP, TLS) com alerta"
  - "quer investigação assistida por IA dos incidentes (Patrol) com provedor próprio"
quando_nao:
  - "infra é só 2-3 VPS simples e sem Proxmox (Beszel resolve mais leve)"
  - "precisa de APM com trace e erro por requisição"
  - "cliente não tem perfil técnico para manter o serviço"
  - "precisa das funções Pro e não aceita pagar licença"
complementa: [Windmill self-host]
substitui: []
substituido_por: []
features:
  - "Proxmox e PBS"
  - "Docker e Kubernetes"
  - "TrueNAS"
  - "histórico de métricas"
  - "cobertura de backup"
  - "alertas multi-canal"
  - "checagem de disponibilidade e TLS"
  - "Patrol com IA"
  - "pulse-mcp"
  - "MIT (Community)"
licenca: "MIT"
regiao: [Global]
---
- **[Dev] Pulse** — monitoramento self-host com foco em Proxmox e virtualização.
  **O que faz:** um servidor leve que acompanha Proxmox VE, Proxmox Backup
  Server, Docker/Podman, Kubernetes, TrueNAS e hosts Linux/Windows/macOS.
  Traz histórico de CPU, memória, disco, rede e filesystem sem banco externo,
  **cobertura de backup** (mostra guest desprotegido, backup velho e job de
  sync que falhou), checagem de disponibilidade (ping, TCP, UDP, HTTP, TLS) e
  alertas por e-mail, Discord, Slack, Telegram, ntfy, Gotify, Pushover,
  PagerDuty ou webhook. Tem ainda o **Patrol** (checagens agendadas usando o
  provedor de IA do próprio cliente ou modelo local) e o `pulse-mcp`, que liga
  Claude Code ou Codex ao painel.
  **Quando usar:** quando a infra é virtualizada — Proxmox é o alvo
  principal. O diferencial que decide a compra é a **cobertura de backup**:
  saber qual VM está sem backup ou com backup velho é a pergunta que a maioria
  dos painéis não responde. Kubernetes e TrueNAS no mesmo painel evitam
  montar três ferramentas.
  **Quando evitar:** para 2-3 VPS simples, Beszel entrega o essencial com
  menos peças. Não é APM. As funções Pro (Patrol com investigação e correção,
  perfis centralizados, RBAC, auditoria, relatórios) são pagas — a Community
  é MIT e não tem limite de sistemas.
  (Self-host: Community grátis sob MIT — `docker run -p 7655:7655
  rcourtman/pulse`. Pro e MSP são pagos; verificar preços na web.)

---
nome: SolidPing
tag: [Dev]
nivel: 5
custo_min: 0
custo_max: 45
moeda: EUR
periodo: mes
plano_free: true
plano_free_limitacao: "AGPL-3.0: self-host grátis e ilimitado (sem recurso retido). Hospedado: free com 100 monitores, 5 membros e 1 domínio de status page, sem cartão; planos pagos de €5 a €45/mês. SMS/voz só no self-host."
url: "https://github.com/fclairamb/solidping"
descricao_curta: "Monitoramento de uptime self-host (1 binário Go): 46 tipos de checagem, status page pública, plantão on-call e alerta em 16 canais, grátis sob AGPL-3.0."
perfil_minimo: Intermediario
tags_secundarios: [Analytics, Automação]
quando_usar:
  - "precisa saber que site, API ou servidor caiu antes do cliente reclamar"
  - "quer checar HTTPS, DNS, certificado SSL e validade de domínio, não só ping"
  - "precisa de status page pública com atualização de incidente"
  - "precisa de plantão (on-call) com escalonamento e rotação, sem pagar Better Stack"
  - "quer monitorar de várias regiões, ou de dentro da rede privada do cliente via agent"
  - "já usa Uptime Kuma, Gatus ou UptimeRobot e quer migrar com importador"
quando_nao:
  - "precisa de APM com trace e erro por requisição (é uptime, não observabilidade de app)"
  - "licença AGPL-3.0 é impedimento legal para o cliente"
  - "quer só CPU, RAM e disco de 2-3 VPS (Beszel resolve com menos peças)"
  - "cliente não tem perfil técnico para manter serviço self-host"
complementa: [Beszel]
substitui: []
substituido_por: []
features:
  - "46 tipos de checagem"
  - "workers multi-região"
  - "agentes privados (rede interna)"
  - "status pages com domínio próprio"
  - "incidentes e on-call com escalonamento"
  - "16 canais de alerta"
  - "REST API e endpoint MCP"
  - "PostgreSQL ou SQLite"
  - "Terraform, Ansible e SDKs"
  - "AGPL-3.0"
licenca: "AGPL-3.0"
regiao: [Global]
---
- **[Dev] SolidPing** — monitoramento de uptime self-host, de endpoint e de
  infra, num binário Go só.
  **O que faz:** agenda checagens que rodam em workers distribuídos (ou em
  agents instalados dentro da rede do cliente) sobre 46 tipos: HTTP/HTTPS com
  assert de status, corpo, JSON e header; TCP, UDP, ICMP, DNS e DNSBL; SSL,
  validade de domínio, NTP; bancos (PostgreSQL, MySQL, MSSQL, Oracle,
  ClickHouse, MongoDB, Redis); SMTP, IMAP, POP3 e recebimento real de e-mail;
  SSH, RDP, FTP, gRPC, Kafka, RabbitMQ, MQTT; Docker, systemd, Kubernetes,
  recursos de host, Prometheus. Fecha o ciclo com **heartbeat** (alerta quando o
  cron para de pingar), **status page** pública com domínio próprio e
  atualização de incidente, e **on-call** com rotação, override, feed iCal e
  escalonamento em vários passos — inclusive no plano grátis.
  **Quando usar:** quando a pergunta é "está no ar?" e não "por que está
  lento?". É o caso de cliente com site, loja, API ou integração que só
  descobre a queda pelo WhatsApp de um usuário. O diferencial é juntar num
  produto só o que normalmente exige três assinaturas: checagem externa,
  status page com marca e plantão escalonado. Monitorar de outra região (ou de
  dentro da rede privada, via agent) responde a pergunta que o ping feito do
  próprio servidor não responde.
  **Diferencial vs Beszel/Pulse:** Beszel e Pulse medem o **host** (CPU, RAM,
  disco, containers) e servem para capacidade; SolidPing mede o **endpoint e o
  certificado** e serve para disponibilidade e comunicação de incidente. Os
  dois convivem: Beszel acha o disco cheio, SolidPing avisa que o site parou.
  **Quando evitar:** não é APM — para trace e erro por requisição a resposta é
  outra camada. A licença é AGPL-3.0: se o cliente distribui software ou tem
  política que barra copyleft, self-host do SolidPing não passa pela revisão
  jurídica (o serviço hospedado não tem esse problema, porque lá não há
  distribuição). Versão ainda 0.x (v0.68.0 em dez/2026): API muda de release
  para release, então não trate como plataforma congelada.
  (Self-host: `docker run --pull always -p 4000:4000 -v solidping-data:/data
  ghcr.io/fclairamb/solidping` — SQLite por padrão, PostgreSQL em produção.
  Hospedado: free de 100 monitores e 5 membros; pago de €5 a €45/mês. Os 46
  tipos e o on-call valem em todos os planos; o que muda é volume de checagem,
  monitores e quantos domínios de status page. SMS e voz não estão nos planos
  hospedados — só self-host com as credenciais do próprio cliente.)

### DICA_RAPIDA — Nível 5

Link para demo cloud / trial gratuito / comando Docker / npm install inicial.
Confirme na web se há ambiente de teste gratuito.

Ex.: "Teste grátis em [url da web] sem instalar nada. Se fizer sentido para
o dia a dia, podemos configurar o self-host juntos."
