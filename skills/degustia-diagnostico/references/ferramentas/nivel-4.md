
**Investimento:** médio-alto. Agente compartilhado no time, com memória,
canais e delegação. Requer plano pago (Team/Enterprise).

---
nome: Claude Tag
tag: [IA]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Requer plano Claude Team/Enterprise."
url: "https://claude.ai"
descricao_curta: "Claude como membro do time no Slack: aprende com canais, age assincronamente e pode ser marcado como @Claude. Requer plano Team/Enterprise."
perfil_minimo: Iniciante

tags_secundarios: [Atendimento, Dev]
quando_usar:
  - "time usa Slack e quer IA integrada ao fluxo de trabalho diário (dúvidas, tickets, decisões)"
  - "suporte a DM com o bot e @menção em canais públicos"
  - "alternativa aos Workspace Agents e Gemini Managed Agents"
quando_nao:
  - "cliente sem Slack ou sem plano Claude Team/Enterprise"
  - "precisa de agente que atue fora do Slack (use Mercury Agent)"
complementa: []
substitui: []
substituido_por: []
features:
  - "Slack"
  - "@Claude"
  - "agente assíncrono"
  - "contexto de canais"
  - "DM"
  - "Team/Enterprise"
licenca: "Proprietary"
regiao: [Global]
---
- **[IA] Claude Tag** — Claude como membro do time no Slack.
  **O que faz:** agente de IA que aprende com canais do Slack, age
  assincronamente e pode ser marcado como @Claude em qualquer canal.
  Modo ambiente para contexto contínuo.
  **Quando usar:** time usa Slack e quer IA integrada ao fluxo de
  trabalho diário — responde dúvidas, analisa tickets, ajuda em
  decisões. Suporta DM com o bot, @menção em canais públicos.
  Requer Claude Team/Enterprise.
  Alternativa direta aos Workspace Agents e Gemini Managed Agents.
---
nome: ChatGPT Workspace Agents
tag: [IA]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "GA em Business/Enterprise/Edu (fora Free/Go/Plus/Pro); incluso até 06/jul/2026, depois créditos à parte."
url: "https://chatgpt.com/features/workspace-agents/"
descricao_curta: "Agentes compartilhados do time no ChatGPT/Slack: templates, apps+skills+MCP, agenda e API, com RBAC e analytics."
perfil_minimo: Iniciante

tags_secundarios: [Atendimento, Automação]
quando_usar:
  - "empresa no ChatGPT Business/Enterprise/Edu quer agentes de fundo em canais (Slack/ChatGPT)"
  - "rotina repetível com apps, arquivos e agenda (de template ou do zero, com preview antes de publicar)"
  - "substituir Custom GPTs organizacionais (aposentam 11/dez/2026)"
quando_nao:
  - "cliente fora do Business/Enterprise/Edu (sem acesso em Free/Go/Plus/Pro)"
  - "precisa de agentes fora do ecossistema OpenAI"
  - "orçamento não comporta cobrança por créditos (vigora após jul/2026)"
complementa: [ChatGPT Plugins (diretório)]
substitui: []
substituido_por: []
features:
  - "agentes de fundo"
  - "Slack"
  - "templates"
  - "skills+arquivos+MCP"
  - "agendamento"
  - "API trigger"
  - "MCP Events (webhook, draft)"
  - "knowledge base"
  - "RBAC"
  - "analytics"
  - "Custom GPTs migram"
licenca: "Proprietary"
regiao: [Global]
---
- **[IA] ChatGPT Workspace Agents** — Agentes de fundo do workspace (GA em
  Business, Enterprise e Edu).
  **O que faz:** transforma rotina repetível em agente compartilhado —
  cria de template ou do zero por conversa, conecta apps (Drive, Calendar,
  Slack, SharePoint), soma skills + arquivos + MCP custom, testa em preview
  e publica (privado, por link ou no diretório). Roda sob demanda, agendado,
  via API ou dentro do Slack, com safeguards por app, version history e
  analytics. Triggers por evento chegam via MCP Events (webhook do draft,
  em rollout — cobertura depende de cada plugin implementar). Admin governa via RBAC (quem cria, publica e usa no Slack):
  Business vem ligado, Enterprise nasce desligado (admin habilita). A OpenAI
  aposenta Custom GPTs em 11/dez/2026 em favor de plugins e Workspace Agents.
  **Quando usar:** empresa no ChatGPT Business/Enterprise/Edu quer rotina
  que anda sozinha nos canais que o time já usa, com a knowledge e os apps
  da empresa — ou precisa migrar GPTs organizacionais antes da aposentadoria.
  **Diferencial:** vs Claude Tag / Gemini Managed Agents — mesma ideia de
  agente no canal, mas com templates, agenda, trigger via API e MCP custom;
  vs Dots — agente do **time** (compartilhado, governado) em vez de agente
  **pessoal**.
  **Quando evitar:** fora do Business/Enterprise/Edu; fora do ecossistema
  OpenAI; orçamento que não comporta créditos (após 06/jul/2026 o uso sai
  do incluso e vira crédito comprado à parte — confirmar preço vigente).
  **DICA_RAPIDA:** "Em Agents na sidebar, descreva a rotina ('toda 2ª às 9h,
  resuma os tickets do Slack e atualize a página do projeto'), conecte os
  apps, teste no preview e publique no diretório do workspace."
---
nome: Gemini Managed Agents
tag: [IA]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Requer Google Workspace Enterprise."
url: "https://workspace.google.com"
descricao_curta: "Agentes gerenciados no Google Workspace com integração nativa a Gmail, Drive, Calendar e Docs — governança e segurança gerenciadas pelo Google."
perfil_minimo: Iniciante

tags_secundarios: [Atendimento, Dev]
quando_usar:
  - "empresa usa Google Workspace e quer agentes dentro dos apps Google sem configurar integrações externas"
  - "RAG nativo sobre Drive/Gmail"
  - "@menção via Google Chat + governança gerenciada (sem gateway externo)"
quando_nao:
  - "cliente sem Google Workspace Enterprise"
  - "precisa de multi-provedor/gateway (use Bifrost/Executor)"
complementa: []
substitui: []
substituido_por: []
features:
  - "Gmail"
  - "Drive"
  - "Calendar"
  - "Docs"
  - "governança gerenciada"
  - "Google Chat"
  - "RAG nativo"
licenca: "Proprietary"
regiao: [Global]
---
- **[IA] Gemini Managed Agents** — Agentes gerenciados no Google Workspace.
  **O que faz:** categoria de agentes de IA com integração nativa a Gmail,
  Drive, Calendar e Docs — governança, segurança e implantação gerenciadas.
---
nome: ChatGPT Workspace Agents
tag: [IA]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
  Apresentados no Google I/O 2026 como a alternativa Google a Claude Tag
  e ChatGPT Workspace Agents.
  **Quando usar:** empresa usa Google Workspace e quer agentes de IA que
  ajam dentro dos apps Google (e-mail, documentos, agenda) sem configurar
  integrações externas. Suporta @menção via integração com Google Chat
  — o agente pode ser mencionado em espaços e canais do Workspace.
  **Diferencial:** governança e segurança gerenciadas pelo Google — não
  precisa de gateway externo (Bifrost/Executor). Integração Workspace é
  nativa (RAG sobre Drive/Gmail sem configurar nada).
  Requer Google Workspace Enterprise (preço sob consulta).
  Uso free não disponível.
---
nome: Mercury Agent
tag: [Agente]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://mercuryagent.sh"
descricao_curta: "Agente multi-canal (CLI, Telegram, Discord, Slack, Signal) com skill system, autopilot e second brain — versão cloud."
perfil_minimo: Iniciante

tags_secundarios: [Orquestrador, Dev]
quando_usar:
  - "agente que não fique preso a um único ecossistema (Slack vs ChatGPT)"
  - "skills modulares para múltiplos canais simultâneos"
  - "alternativa open-source a Claude Code/Codex"
quando_nao:
  - "cliente quer agente gerenciado de prateleira (Claude Tag / Workspace Agents)"
  - "hardware mínimo self-host (use PicoClaw, N5)"
complementa: [PicoClaw]
substitui: []
substituido_por: []
features:
  - "multi-canal"
  - "skill system"
  - "autopilot"
  - "second brain"
  - "CLI"
  - "Telegram"
  - "Discord"
  - "Slack"
  - "Signal"
licenca: "MIT"
regiao: [Global]
---
- **[Agente] Mercury Agent (cloud)** — Agente multi-canal com skill system.
  **O que faz:** agente que opera via CLI, Telegram, Discord, Slack e
  Signal com sistema de skills, autopilot e second brain. Conecta-se
  como bot nos canais: recebe comandos, responde a menções e executa
  tarefas automaticamente. Versão cloud disponível.
  **Integrações:** Slack (bot que entra no canal), Discord (bot com
  comandos), Telegram (bot com mensagens diretas), Signal, CLI.
  **Quando usar:** cliente quer um agente que não fique preso a um
  único ecossistema (Slack vs ChatGPT) e precisa de skills modulares
  para atuar em múltiplos canais simultaneamente.
  Alternativa open-source a Claude Code/Codex.
---
nome: LobeHub
tag: [Agente]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://lobehub.com"
descricao_curta: "Hub central de agentes de IA (73k+ estrelas): agent groups, workspace com RBAC, memória, RAG, agendamento cron e deploy via Docker."
perfil_minimo: Iniciante

tags_secundarios: [Orquestrador, Dev, IA]
quando_usar:
  - "time quer um hub central onde múltiplos agentes trabalham juntos com contexto compartilhado"
  - "orquestrar agentes (pesquisa, escrita, código) com permissões e histórico"
quando_nao:
  - "chat avulso simples com um modelo só (o app do provedor basta, sem hub)"
  - "foco em gestão de tarefas de engenharia (use multica.ai)"
complementa: [multica.ai]
substitui: []
substituido_por: []
features:
  - "agent groups"
  - "RBAC"
  - "memória"
  - "RAG"
  - "cron"
  - "Docker"
  - "73k+ estrelas"
  - "Discord"
  - "Slack"
  - "Feishu"
licenca: "LobeHub Community License"
regiao: [Global]
---
- **[Agente] [Orquestrador] LobeHub** — "Chief Agent Operator": plataforma que
  contrata, escala e coordena agentes como um time 24/7.
  **O que faz:** plataforma completa de agentes com 25+ provedores de IA,
  10.000+ skills MCP, agent groups, workspace com RBAC, memória, RAG,
  agendamento (cron para agentes) e deploy via Docker. Integra com Discord,
  Slack e Feishu.
  **Quando usar:** time quer um hub central onde múltiplos agentes trabalham
  juntos com contexto compartilhado — não chat avulso. Equipes que querem
  orquestrar agentes (pesquisa, escrita, código) com permissões e histórico.
  **Diferencial:** maior ecossistema open-source de agentes (73k+ estrelas).
  Agentes como "unidade de trabalho" com memória editável e aprendizado
  contínuo. Agent Groups para orquestração.
  (GitHub: github.com/lobehub/lobehub. Self-host via Docker. Cloud: lobehub.com.)
---
nome: multica.ai
tag: [Orquestrador]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://multica.ai"
descricao_curta: "Gestão de coding agents como membros da equipe de engenharia: conecta Claude Code/Codex/Cursor a Issues, boards, status e Skills reutilizáveis — daemon local + servidor."
perfil_minimo: Avancado

tags_secundarios: [Dev, Agente]
quando_usar:
  - "time de engenharia que já usa coding agents e quer gerenciá-los como força de trabalho formal (Issues, atribuição, status)"
  - "múltiplos agentes e repositórios com visibilidade para o tech lead"
  - "Skills como memória organizacional do time"
quando_nao:
  - "time sem coding agents"
  - "chat-driven simples (use LobeHub ou Mercury)"
complementa: [OpenHands]
substitui: []
substituido_por: []
features:
  - "coding agents"
  - "Issues"
  - "boards"
  - "Skills reutilizáveis"
  - "daemon local"
  - "self-host Docker"
  - "Slack"
licenca: "Apache-2.0"
regiao: [Global]
---
- **[Orquestrador] [Dev] multica.ai** — Gestão de agentes de IA como membros
  da equipe de engenharia.
  **O que faz:** plataforma que conecta coding agents (Claude Code, Codex,
  Gemini CLI, OpenCode, Cursor) a Issues, boards, status, comentários e
  Skills reutilizáveis. Daemon local executa código na máquina do usuário;
  servidor coordena tarefas, filas e progresso. Suporta self-host via Docker.
  **Integração com Slack:** cada agente pode ser conectado a um bot do Slack
  próprio. Membros do time enviam DM, @mencionam em canais, e digita `/issue`
  para criar tarefa.
  **Quando usar:** time de engenharia que já usa coding agents e quer
  gerenciá-los como força de trabalho formal — com Issues, atribuição,
  status, Skills reutilizáveis e visibilidade para o tech lead. Ideal para
  times com múltiplos agentes e repositórios.
  **Diferencial:** ao contrário de chat-driven (Raft) ou plataforma geral
  (LobeHub), Multica foca em gestão de tarefas de engenharia com Skills
  como "memória organizacional" do time. Self-host disponível.
  (GitHub: github.com/multica-ai/multica. Self-host via Docker Compose. Cloud: multica.ai.)
---
nome: OpenHands
tag: [Orquestrador, Dev]
nivel: 4
custo_min: 0
custo_max: 20
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT self-host $0 (só LLM API); Cloud free tier; planos cloud ~$20/mo (BYOK ou modelos a custo)."
url: "https://github.com/OpenHands/OpenHands"
descricao_curta: "Agent Canvas: control center self-hosted/cloud para coding agents (ACP) e automations — cron ou webhook, pre-built Slack/GitHub/Linear/Notion, BYOM."
perfil_minimo: Avancado

tags_secundarios: [Agente, Automação]
quando_usar:
  - "time de engenharia que quer agents rodando de forma contínua e automatizada (relatórios periódicos, auto-review de PRs, decomposição de issues)"
  - "painel único para múltiplos agents/backends (Claude Code/Codex) via ACP"
  - "automations cron/webhook com pre-built Slack/GitHub/Linear/Notion"
quando_nao:
  - "cliente sem capacidade técnica de dev (agents, backends, automações)"
  - "automação de fluxos não-dev (use n8n/Zapier, N3)"
  - "precisa de agente de prateleira (ChatGPT Workspace Agents / Claude Tag)"
complementa: [multica.ai, Executor]
substitui: []
substituido_por: []
features:
  - "ACP"
  - "automations"
  - "cron"
  - "webhooks"
  - "BYOM"
  - "self-host"
  - "cloud"
  - "Slack"
  - "GitHub"
  - "Linear"
  - "Notion"
licenca: "MIT"
regiao: [Global]
---
- **[Orquestrador] [Dev] OpenHands (Agent Canvas)** — Control center
  self-hosted para coding agents e automações.
  **Camada:** orquestrador de coding agents + automações. Roda agents
  (OpenHands nativo ou qualquer ACP: Claude Code, Codex, Gemini) em
  múltiplos backends — local, Docker, VM, servidor próprio, OU cloud
  (OpenHands Cloud / Enterprise). NÃO é gateway MCP (Executor.sh / Bifrost MCP Gateway) nem
  gateway LLM (Bifrost LLM Gateway).
  **O que faz:** UI + backend (um comando `agent-canvas` ou imagem
  Docker) que vira um "time de engenharia sempre-ligado": conversas
  com agents e **automations** — tarefas agendadas (cron) ou
  event-driven (webhooks: PR aberto, issue comentada). Pre-built:
  relatório que publica no Slack, decompor issue do GitHub em tasks,
  auto-review de PR, triagem de issues, integração com Linear, Notion,
  Datadog. Cada automation roda uma conversa completa com LLM settings,
  secrets e integrações do usuário (git credentials inclusas por
  padrão). Bring Your Own Model (qualquer LLM).
  **Automations (detalhe):** view "Automate" = control center
  (browse, enable/disable, Run now, run history). Status de run:
  PENDING/RUNNING/COMPLETED/FAILED/CANCELLED/SKIPPED (SKIPPED por
  limite de concorrência do backend). Export/import de automações em
  JSON versionado (`<slug>.automation.json`) — dá pra versionar no git
  e compartilhar entre times/backends. Importados entram desabilitados.
  **Quando usar:** time de engenharia que quer agents rodando de forma
  contínua e automatizada — relatórios periódicos, auto-review de PRs,
  decomposição de issues — sem depender de dev ficar acionando na mão.
  Time que já usa Claude Code/Codex e quer um painel único pra
  múltiplos agents/backends.
  **Quando evitar:** cliente sem capacidade técnica de dev (agents,
  backends, automações exigem quem configure) — prefira ChatGPT
  Workspace Agents ou Claude Tag. Para automação de fluxos não-dev,
  n8n/Zapier (N3).
  **O que considerar antes de escolher:**
  - Rodar agents sem sandbox dá acesso total ao filesystem da máquina
    (usar Docker sandbox em produção; self-host exige hardening).
  - Requisitos: Node 22.12+ e `uv` (local) ou Docker.
  - Custo variável: $0 no software (MIT); self-host paga só LLM API;
    cloud tem free tier + planos ~$20/mo (BYOK ou modelos a custo).
  - Status beta; ecossistema ACP ainda em formação.
  (Web: openhands.dev. Cloud: app.all-hands.dev. GitHub:
  github.com/OpenHands/OpenHands. MIT, 80k+ stars.)
---
nome: Executor
tag: [Gateway]
nivel: 4
custo_min: 0
custo_max: 15
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Cloud grátis até 3 membros com integrações ilimitadas; Team US$ 15/membro/mês. Self-host MIT grátis (1 container Docker)."
url: "https://executor.sh"
descricao_curta: "Camada de integração para agentes: apps em TypeScript transformam contas (API key/OAuth) em tools expostas por um endpoint MCP único, sem credencial no modelo."
perfil_minimo: Intermediario

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "cliente tem agentes que acessam sistemas reais (CRM, planilhas, e-mail, banco) sem expor chaves"
  - "múltiplos agentes compartilhando o mesmo catálogo de tools"
  - "skills de IA que precisam de tools externas sem chaves no prompt"
  - "quer que o próprio agente escreva e publique uma app nova (com versão e rollback)"
  - "BYOK é aceitável (cliente tem as contas)"
quando_nao:
  - "só precisa de Google Workspace (gws CLI resolve)"
  - "1 agente + 1 integração simples (MCP direto do agente basta)"
  - "cliente não tem conta em nenhum sistema interno (precisa Treg, não Executor)"
complementa: [n8n, Bifrost, gws CLI, OpenTag]
substitui: []
substituido_por: []
features:
  - "apps em TypeScript"
  - "MCP endpoint único (/mcp)"
  - "code mode (search, describe, call, execute)"
  - "contas reusadas entre apps"
  - "aprovação por tool (auto, agente, navegador)"
  - "catálogo de apps publicadas"
  - "scoped connections por cliente MCP"
  - "deploy com versão e rollback"
  - "self-host Docker"
  - "MIT"
licenca: "MIT"
regiao: [Global]
---
- **[Gateway] Executor.sh** — Gateway de ferramentas para agentes de IA.
  **Camada:** Gateway de ferramentas (MCP). Guarda as **contas**
  (API key, OAuth) e as liga a **apps** — programas TypeScript que
  transformam essas contas em tools expostas por UM endpoint MCP.
  **O que faz:** conecte a conta uma vez; toda app que usa o mesmo
  provedor reaproveita a credencial, e o agente nunca a vê (o
  Executor a injeta dentro da app). A app pode importar um spec
  OpenAPI, fazer proxy de um MCP remoto, chamar API na mão, guardar
  dados, servir UI própria, rodar em background e pedir aprovação
  antes do que é arriscado. Substitui o MCP avulso de cada agente
  por UM ponto central.
  **Quando usar:** cliente tem agentes de IA que precisam acessar
  sistemas reais (CRM, planilhas, e-mail, banco de dados) sem expor
  chaves. Ou tem múltiplos agentes e quer UM catálogo de tools.
  **Diferencial:** gateway de FERRAMENTAS (não de LLM). O agente
  recebe uma superfície fixa de tools (`skills`, `search`,
  `describe`, `call`, `execute`, `resume`) em vez de milhares de
  tools — `execute` roda um programa JS sobre as apps e devolve só
  o resultado filtrado. Aprovação por tool (sempre, nunca, ou só
  quando o input parece arriscado). Open-source MIT. CLI, desktop,
  cloud ou self-host em 1 container Docker. Roda local sem servidor.
  **Versão (2026-12):** a linha **2.0 está em beta**
  (`executor@beta`, 2.0.0-beta.90, 13/dez/2026) — é a que traz o
  modelo de apps acima, o endpoint `/mcp` com code mode e o
  self-host. O estável no npm (`executor@latest`) segue na linha
  **1.6.x** (1.6.11). Dados do v1 e do v2 ficam separados
  (`~/.executor/v2`), então testar o beta não quebra a instalação
  atual.
  **Executor.sh + n8n:** complementares. n8n orquestra o pipeline;
  Executor.sh expõe as integrações para os agentes via MCP.
  n8n NÃO substitui Executor.sh — n8n não fala MCP nativamente.
  **Executor.sh + Bifrost:** complementares. Executor.sh é a camada
  de tools e credenciais (o que o agente pode chamar e com qual
  conta); Bifrost é gateway de tráfego (roteia LLMs + agrega
  servidores MCP com governança). Para uso local, Executor.sh basta;
  para expor MCP com autenticação/filtro/health entre times,
  Bifrost MCP Gateway. Os 3 (n8n + Executor.sh + Bifrost) juntos
  fazem sentido: n8n orquestra, Executor.sh expõe tools, Bifrost
  roteia LLM e pode agregar MCP.
  **Para skills de cliente (recomendação principal):**
  sempre que uma skill de IA (Custom GPT, Claude Skill, Gem)
  precisar acessar ferramentas externas, use Executor.sh como
  camada de autenticação. O padrão é:
  1. Configure a credencial 1x no Executor.sh
  2. A skill chama Executor.sh via MCP (ou HTTP) em vez de
     carregar API keys no prompt
  3. Troca de chave = atualiza 1 lugar, não N skills
  4. Políticas de aprovação (allow/block/confirm) protegem
     ações sensíveis mesmo que o LLM sugira o contrário
  **Quando recomendar:** cliente tem agentes de IA que precisam
  agir em sistemas reais, quer skills seguras sem chaves
  embutidas, tem múltiplos agentes, ou não é dev e prefere
  configurar 1x.
  **Quando NÃO recomendar:** cliente só usa n8n (n8n já
  gerencia credenciais próprias), só precisa de Google
  Workspace (gws CLI resolve), ou tem 1 agente + 1 integração
  (MCP direto do agente basta).
  **Relação com gws CLI:** Executor.sh pode chamar Google APIs
  via OpenAPI/Discovery sem o gws. MAS se for Google-only, gws
  é mais direto (já vem com 40+ skills). Os dois podem ser usados
  juntos: Executor.sh cataloga gws como uma tool.
  **Preço (2026-12):** Cloud grátis até 3 membros com integrações
  ilimitadas; Team US$ 15/membro/mês; Enterprise (self-host com
  SSO/SAML, SCIM, audit log) sob consulta. Self-host MIT grátis.
  (npm: executor@latest = 1.6.x; executor@beta = 2.0. Web:
  executor.sh, cloud: app.executor.sh, MCP: mcp.executor.sh/mcp.
  GitHub: github.com/UsefulSoftwareCo/executor, MIT.)
---
nome: Bifrost
tag: [Gateway]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Self-host Apache 2.0. Cloud Enterprise com 14 dias grátis."
url: "https://getmaxim.ai/bifrost"
descricao_curta: "AI Gateway enterprise: LLM gateway (23+ provedores, fallback, custo) + MCP Gateway (agrega tools de múltiplos servidores MCP num endpoint único com autenticação, filtro e health monitoring)."
perfil_minimo: Intermediario

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "time usa múltiplos LLMs e quer proxy único com fallback entre provedores"
  - "precisa expor ferramentas MCP de múltiplos servidores por um único endpoint (/mcp)"
  - "controle de custo por time/chave virtual + observabilidade (latência, erro, gasto) — vale mesmo com 1 LLM só"
  - "governança central (guardrails, SSO, virtual keys com filtro de tools)"
  - "drop-in replacement de SDK (muda uma linha do cliente)"
quando_nao:
  - "pessoa física/uso pessoal (é opção empresarial)"
  - "só usa 1 provedor LLM E não precisa de observabilidade/custo nem de tools MCP"
  - "precisa de orquestração de workflows (use n8n, não Bifrost)"
complementa: [n8n, Executor, Treg]
substitui: [LiteLLM]
substituido_por: [New API]
features:
  - "LLM gateway (23+ provedores)"
  - "MCP Gateway (agrega servidores MCP, filtro por VK, health monitoring)"
  - "MCP Server Library (catálogo curado de servidores MCP com sync e busca)"
  - "fallback automático entre provedores"
  - "virtual keys com orçamento independente"
  - "guardrails e SSO"
  - "observabilidade OpenTelemetry"
  - "54x mais rápido que LiteLLM"
  - "drop-in replacement (1 linha)"
  - "Apache 2.0"
licenca: "Apache-2.0"
regiao: [Global]
---
- **[Gateway] Bifrost** — AI Gateway enterprise: LLM + MCP Gateway.
  **Camada:** Gateway de LLM E de ferramentas MCP.
  **O que faz:** (1) **LLM Gateway:** proxy único que roteia entre 23+
  provedores (OpenAI, Anthropic, Google, AWS Bedrock etc.), com fallback
  automático, orçamento por time/chave virtual, observabilidade (latência,
  taxa de erro, gasto) e drop-in replacement (muda 1 linha do SDK).
  (2) **MCP Gateway:** conecta a múltiplos servidores MCP (filesystem,
  web search, banco de dados etc.) e os expõe por um único endpoint
  `/mcp` com autenticação por Virtual Key, filtro de tools por VK,
  health monitoring (ping a cada 10s, reconexão automática) e per-user
  auth (OAuth ou headers). Suporta Claude Desktop, Cursor e qualquer
  cliente MCP via HTTP/SSE.
  (3) **MCP Server Library:** catálogo curado de servidores MCP
  pré-configurados (sync automático, busca/filtros, install em 1 clique,
  entradas custom internas) — v1.5.12+.
  **Quando usar:** opção EMPRESARIAL. Time que usa múltiplos LLMs OU
  precisa centralizar ferramentas MCP com governança. NÃO é para pessoa
  física/uso pessoal.
  **Observabilidade vale mesmo com 1 LLM só:** o diferencial do Bifrost
  NÃO precisa de multi-provedor. Quem usa LLM único ainda ganha
  observabilidade (OpenTelemetry: latência, taxa de erro e gasto por
  time/chave virtual), orçamento, guardrails e log único. Controle de
  custo e métricas de uso costumam ser justamente o motivo de adotar
  mesmo sem fallback entre provedores.
  **Diferencial vs Executor.sh:** Executor.sh é a camada de tools e
  credenciais (apps que encapsulam as contas e são chamadas pelo
  agente via MCP). Bifrost é um GATEWAY de tráfego (roteia LLMs e
  expõe servidores MCP com autenticação/filtro/health). Para dar
  integrações ao agente, Executor.sh é mais direto. Para exposição
  de tools MCP com governança empresarial, Bifrost MCP Gateway.
  **Bifrost + n8n:** complementares. n8n orquestra workflows;
  Bifrost roteia LLMs e serve como MCP Gateway. Template "n8n+Bifrost"
  no Railway. Bifrost substitui LiteLLM, não n8n.
  **Bifrost + Executor.sh:** complementares quando usados em stack.
  Executor.sh pode rodar como servidor MCP e o Bifrost pode agregá-lo
  junto com outros servidores no MCP Gateway. Ou podem ser usados
  separadamente: Executor.sh para execução local, Bifrost para
  gateway distribuído.
  **Bifrost NÃO substitui:** n8n (orquestrador de workflows),
  gws CLI (acesso Google).
  **Alternativa padrão:** quando o cliente precisa distribuir acesso (cobrar
  assinatura, quota por usuário, console para leigos) ou não aceita a
  complexidade do Bifrost, **New API** é a alternativa padrão self-host
  (AGPL-3.0, banco próprio).
  (Cloud: getmaxim.ai/bifrost. GitHub: github.com/maximhq/bifrost.)

---
nome: open-connector
tag: [Gateway]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Apache-2.0. Self-host gratuito (local ou Cloudflare Workers/D1/R2); paga só infraestrutura."
url: "https://github.com/oomol-lab/open-connector"
descricao_curta: "Connector layer open-source (Apache-2.0) que conecta 840+ provedores SaaS a agentes de IA via MCP, HTTP/OpenAPI, SDK e CLI, com OAuth centralizado. Alternativa self-host ao Composio/Pipedream."
perfil_minimo: Intermediario

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "agentes precisam agir em SaaS do usuário (GitHub, Gmail, Notion, Sheets) com OAuth da própria conta"
  - "quer catálogo de integrações self-host sem custo por chamada (alternativa open-source ao Composio)"
  - "time dev consegue rodar em Cloudflare Workers/D1/R2 ou local"
  - "precisa expor as mesmas tools via MCP, HTTP/OpenAPI, SDK e CLI"
quando_nao:
  - "cliente não é dev e não tem quem faça o deploy self-host (prefira Executor.sh na cloud)"
  - "time não tem quem operar self-host E não tem assinatura dos provedores (use catálogo pré-pago pay-per-call: Treg para SEO/marketing, Monid para generalista/mídia)"
  - "só Google Workspace (gws CLI resolve)"
  - "1 agente + 1 integração simples (MCP direto do agente basta)"
complementa: [n8n, Executor, Bifrost]
substitui: [Composio]
substituido_por: []
features:
  - "OAuth centralizado (conta do usuário conectada 1x, tokens fora do prompt)"
  - "840+ provedores / 8.300+ actions pré-construídas"
  - "MCP server"
  - "HTTP/OpenAPI"
  - "SDK e CLI"
  - "self-host Apache-2.0"
  - "Cloudflare Workers/D1/R2"
  - "web console + runtime tokens"
licenca: "Apache-2.0"
regiao: [Global]
---
- **[Gateway] open-connector** — Connector layer open-source para agentes.
  **Camada:** Gateway de ferramentas (auth + execução de actions em SaaS).
  **O que faz:** conecta a conta do usuário em serviços externos (GitHub,
  Gmail, Notion, BigQuery, Supabase, Airtable, Slack, Google Sheets/Drive/
  Calendar, GitLab etc.) UMA vez, com OAuth centralizado, e expõe um
  catálogo de 840+ provedores / 8.300+ actions pré-construídas aos agentes
  via MCP, HTTP/OpenAPI, SDK e CLI. Credenciais, permissões e histórico de
  execução ficam no ambiente do próprio cliente.
  **Quando usar:** cliente tem agentes que precisam agir em SaaS do
  usuário (ações reais, não só leitura) e quer self-host sem custo por
  chamada. É o papel do Composio/Pipedream em código aberto.
  **Diferencial:** Apache-2.0 e roda em Cloudflare Workers/D1/R2 ou local
  — sem lock-in de nuvem e sem taxa por execução. Mesmo catálogo exposto
  em 4 superfícies (MCP, HTTP, SDK, CLI).
  **open-connector vs Executor.sh:** executam papel parecido (conectar
  SaaS e expor como MCP). Executor.sh é o caminho sem-deploy (cloud/
  desktop, MIT, políticas por tool) e também roda comandos locais — mas o
  catálogo é o que VOCÊ conecta. open-connector exige deploy próprio mas
  já vem com 840+ provedores e 8.300+ actions prontas — maior volume de
  graça self-host. Para cliente não-dev, Executor.sh; para time dev que
  quer tudo self-host com catálogo massivo, open-connector.
  **open-connector vs catálogos pré-pagos (Treg/Monid):** eixo deploy
  vs assinatura. open-connector = self-host gratuito, custo zero por
  chamada, mas exige deploy/operação E conta própria em cada provedor
  (OAuth da conta do cliente). Treg/Monid = hosted pay-per-call sem
  deploy e SEM assinatura do provedor (eles carregam as assinaturas).
  Time dev que quer custo marginal zero → open-connector. Time sem
  quem operar infra ou sem assinaturas → Treg (profundidade em
  SEO/marketing) ou Monid (generalista + mídia).
  **open-connector + Bifrost:** o Bifrost se diferencia por ser também LLM
  gateway (roteia LLMs, fallback, custo) além do MCP; open-connector é
  mais leve e focado em actions de SaaS via OAuth. Bifrost pode agregar o
  open-connector como mais um servidor MCP no MCP Gateway.
  (GitHub: github.com/oomol-lab/open-connector. Web: oomol.com)

---
nome: Treg
tag: [Gateway]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "$1.00 de crédito inicial por time novo (pay-per-call depois, frações de centavo por chamada). Self-host Apache 2.0 (instalação interna do time é permitida). Termos adicionais proíbem revender como SaaS/managed/embedded a terceiros."
url: "https://treg.to"
descricao_curta: "OpenRouter for agent tools: ~2.617 endpoints / 42 provedores (SEO, ads, social, scraping, lead enrichment, AI visibility) com credenciais injetadas no servidor. MCP nativo (6 tools), CLI sandbox com uid isolation + egress allow-list."
perfil_minimo: Avancado

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [SEO, Sales, Marketing, Analytics]
quando_usar:
  - "marketing/growth/SEO precisa enriquecer leads ou auditar backlinks sem assinar 5+ SaaS caros"
  - "precisa de AI visibility (AI Overview citations, Perplexity, Reddit)"
  - "dev/tech quer rodar binários nativos (Stripe CLI, gh, gcloud) sem a chave na máquina"
  - "testar 1-2 chamadas de API cara antes de assinar (pay-per-call)"
quando_nao:
  - "cliente Iniciante/Usuário de IA (sem Claude Code/Cursor/Codex nem fluência com billing por chamada)"
  - "cliente já assina Semrush/Moz/Apollo/Hunter (BYOK direto é mais barato)"
  - "só precisa de sistemas internos (GitHub, Jira, Stripe) — Executor resolve"
  - "só precisa de Google Workspace — gws CLI é mais direto"
complementa: [Executor, Bifrost, n8n]
substitui: []
substituido_por: []
features:
  - "catálogo pré-pago"
  - "2.617 endpoints"
  - "42 provedores"
  - "BYOK opt-in"
  - "pay-per-call"
  - "MCP nativo"
  - "CLI sandbox"
  - "uid isolation"
  - "egress allow-list"
  - "Fernet encryption"
licenca: "Apache-2.0+termos"
regiao: [Global]
---
- **[Gateway] Treg** — OpenRouter para ferramentas de agentes de IA.
  **Camada:** Gateway de ferramentas com catálogo PRÉ-PAGO.
  Diferente do Executor.sh (BYOK obrigatório sobre integrações que
  o cliente já tem), Treg carrega ele mesmo assinaturas caras
  (Semrush $139/mo, Moz $99/mo, Crunchbase $99/mo, Hunter $34/mo,
  Apollo $59/seat) e cobra frações de centavo por chamada — o
  cliente não abre conta no provedor pra usar. A chave própria do
  cliente (BYOK) sempre ganha: chamadas via BYOK não são metradas.
  **O que faz:**
  1. **Catálogo próprio:** ~2.617 endpoints em 42 provedores
     agrupados por trabalho (não por vendor): keyword & rank
     tracking, backlinks & authority, AI visibility (AI Overview
     citations, Perplexity, Reddit), trending & discovery (TikTok,
     X, IG, YouTube, LinkedIn), publishing em socials (X, IG,
     LinkedIn, YouTube via OAuth), enrichment de pessoas e empresas
     (Hunter, Apollo, Lusha, PDL, Crunchbase, Diffbot, Coresignal),
     ads (Google Ads, Meta Ads, TikTok Ads, Microsoft Ads, Snap),
     measurement (GA4, Pinterest Ads, Business Profile).
  2. **Suas ferramentas:** registra endpoints HTTP (`.env`),
     CLIs nativas (Stripe CLI, gh, vercel, gcloud, flyctl) e skills
     (`SKILL.md` + secrets) sob credenciais do time. A chave fica
     criptografada (Fernet) no servidor; o agente nunca segura.
  3. **MCP nativo:** mountado em `/mcp/` com 6 tools
     (`catalog_search`, `catalog_get`, `call`, `balance`,
     `my_tools`, `catalog_request`). Serve OAuth como authorization
     server (DCR + CIMD, ambos Claude Code e ChatGPT). CLI
     instala MCP em Claude Code, Cursor, OpenCode automaticamente
     via `treg mcp install`.
  4. **Sandbox de CLI:** dedicated user `treg-run` (uid isolation,
     funciona em Linux e macOS via `dscl`), egress allow-list via
     `pf` (macOS) / `nftables` (Linux), opt-in `--fs-jail` (seatbelt
     no macOS). Output redacted de chaves injetadas quando rodando
     com chave compartilhada. Deny rules server-side para subcommands
     que imprimiriam a chave (`gh auth token`, `doppler run`, etc.).
  **Quando usar:**
  - Time de marketing/growth/SEO que precisa enriquecer leads
    (Hunter/Apollo/PDL), auditar backlinks (Semrush/Moz/Majestic)
    ou puxar AI Overview citations SEM assinar 5+ SaaS por
    $99+/mês cada.
  - Dev/tech que precisa rodar binários nativos (Stripe CLI, gh,
    gcloud, vercel, flyctl) num agente sem a chave chegar à
    máquina local.
  - Time que quer testar 1-2 chamadas de uma API cara antes de
    assinar (Treg cobra pay-per-call, BYOK depois).
  **Quando NÃO recomendar:**
  - Cliente Iniciante/Usuário de IA (sem Claude Code/Cursor/Codex
    nem fluência com modelo de billing por chamada).
  - Cliente já assina Semrush/Moz/Apollo/Hunter — BYOK direto é
    mais barato que o centavo-por-chamada do Treg.
  - Cliente só precisa de sistemas internos (GitHub, Jira, Stripe,
    Linear) → Executor.sh resolve com BYOK obrigatório e free
    tier generoso (10k execuções/mês).
  - Cliente só precisa de Google Workspace → gws CLI é mais
    direto.
  **Diferencial:** **catálogo pré-pago**. Nenhum outro gateway do
  catálogo resolve "extrair backlinks de um domínio" ou "enriquecer
  uma lista de leads" sem o cliente ter conta no provedor.
  Executor.sh é BYOK puro (cliente traz a chave de TUDO que
  conecta); Bifrost é AI gateway (LLM + MCP Gateway, mas requer
  contas nos provedores); OpenTag é gateway de coding agents.
  Treg é a única opção quando o cliente quer usar APIs externas
  SEM comprar assinatura.
  **Treg + Executor.sh:** complementares, não substitutos.
  Treg = APIs externas (SEO, ads, enrichment, social);
  Executor.sh = sistemas internos do cliente (GitHub, Jira, Stripe,
  Linear, Sentry). Time maduro roda os dois lado a lado,
  orquestrados pelo mesmo agente via MCP.
  **Treg + Bifrost:** camadas diferentes. Bifrost roteia LLMs
  (custo, fallback, virtual keys); Treg serve tools. Os dois via
  MCP convivem no mesmo agente.
  **Treg + n8n:** Treg resolve uma chamada; n8n orquestra um
  pipeline que pode incluir Treg como uma das tools (Treg expõe
  cada endpoint como MCP tool consumível pelo n8n via MCP client).
  **Licença:** Apache 2.0 + termos adicionais — self-host interno
  do próprio time é explicitamente permitido e encorajado;
  oferecer Treg como SaaS/managed/embedded a terceiros exige
  autorização escrita do licensor (`jason@superdesign.dev`).
  Implicação prática: catálogo recomenda pro próprio time do
  cliente usar; o catálogo NÃO oferece Treg como serviço
  embutido num produto (a skill não faria isso de qualquer
  forma).
  **O que considerar antes de escolher:**
  - Modelo de billing por chamada exige acompanhamento de saldo
    (`treg balance`) e budget. Cliente Avançado.
  - Preços do catálogo do Treg são definidos pelo volume deles
    com vendors (não 100% sob nosso controle). Self-host
    elimina o repasse mas exige operação.
  - Host padrão é Render (treg.to); uso intenso + SLA pede
    self-host.
  - 425 stars no GitHub vs Executor.sh 3k+ (ago/2026): menos
    tração/maturidade que Executor.sh. Documentação é densa e
    primária (`docs/context/architecture/*.md`) — sinal positivo
    de transparência.
  (Web: treg.to. GitHub: github.com/superdesigndev/treg. PyPI:
  tools-registry. Apache 2.0 + termos adicionais.)

---
nome: Monid
tag: [Gateway]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "$1.00 de crédito inicial para conta nova (pay-per-call depois, ex.: $0.0013 por chamada). discover e inspect são gratuitos; só run consome saldo."
url: "https://monid.ai"
descricao_curta: "OpenRouter for agent tools generalista: 1.700+ tools em 55+ provedores (busca web, scraping, enrichment, social, reviews, geração de vídeo/imagem/voz) com uma chave e um saldo. Skill + MCP remoto + CLI, health e latência ao vivo por endpoint."
perfil_minimo: Avancado

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [Marketing, Sales, Analytics, Design]
quando_usar:
  - "agente precisa gerar mídia (vídeo, imagem, voz) sem assinar 3+ SaaS caros (pay-per-call por geração)"
  - "agente precisa de dado web variado (scraping, enrichment, reviews, social) sem abrir conta em cada provedor"
  - "endpoint recebe só URL pública e o input é arquivo local (provedor sfs com 1 GB free faz staging)"
  - "testar 1-2 chamadas de API cara antes de assinar (pay-per-call)"
quando_nao:
  - "cliente Iniciante/Usuário de IA (sem Claude Code/Cursor/Codex nem fluência com billing por chamada)"
  - "cliente já tem chave própria do provedor (BYOK/chave direta é mais barato)"
  - "só precisa de sistemas internos (GitHub, Jira, Stripe) — Executor resolve"
  - "profundidade em SEO/marketing (backlinks, AI visibility) — Treg tem catálogo maior"
  - "só precisa de Google Workspace — gws CLI é mais direto"
complementa: [Executor, Bifrost, n8n]
substitui: []
substituido_por: []
features:
  - "1.700+ tools"
  - "55+ provedores"
  - "pay-per-call"
  - "discover/inspect gratuitos"
  - "MCP remoto"
  - "CLI própria"
  - "health ao vivo"
  - "p50/p95 por endpoint"
  - "sfs staging (1 GB free)"
  - "BYOK opt-in"
licenca: "MIT (repo conectores); plataforma hosted proprietária"
regiao: [Global]
---
- **[Gateway] Monid** — OpenRouter generalista para ferramentas de agentes de IA.
  **Camada:** Gateway de ferramentas com catálogo PRÉ-PAGO.
  Mesmo modelo do Treg (uma chave, um saldo, frações de centavo
  por chamada, $1.00 de crédito inicial), mas generalista: além de
  busca/scraping/enrichment/social, cobre geração de mídia (vídeo,
  imagem, voz) e traz o provedor sfs (staging de arquivos com
  1 GB free) para endpoints que só aceitam URL pública. Três formas
  de conectar no mesmo registry e saldo: Skill (uma linha no chat
  do agente), MCP remoto e CLI (`npm install -g @monid-ai/cli`).
  **O que faz:**
  1. **Catálogo próprio:** 1.700+ tools em 55+ provedores
     agrupados por trabalho: busca web e scraping, enrichment de
     pessoas e empresas, plataformas sociais, reviews e market
     data, geração de vídeo/imagem/voz.
  2. **Três verbos:** `discover` (ranqueia o catálogo por tarefa,
     com preço, health ao vivo e latência p50/p95 + hints de
     alternativa mais barata) e `inspect` são gratuitos; `run`
     consome saldo. Cada conector declara o próprio modelo de uso
     (flat por chamada, por resultado, por unidade).
  3. **sfs:** provedor de storage (1 GB free) para staged files —
     upload, URL assinada com TTL, download — sem sair do CLI.
  4. **Chave própria (BYOK):** usa a ferramenta do usuário quando
     ele já tem MCP/chave dedicada; Monid cobre só as lacunas
     (a própria SKILL.md manda não gastar saldo à toa).
  **Quando usar:**
  - Agente precisa gerar mídia (Seedance, Veo, ElevenLabs,
    MiniMax) sem assinar cada SaaS — paga por geração.
  - Agente precisa de dado web variado (scraping, enrichment,
    reviews, posts de social) sem abrir conta em cada provedor.
  - Endpoint recebe só URL pública e o input é arquivo local —
    sfs faz o staging.
  - Testar 1-2 chamadas de API cara antes de assinar.
  **Quando NÃO recomendar:**
  - Cliente Iniciante/Usuário de IA (billing por chamada exige
    acompanhamento de saldo com `monid balance`).
  - Cliente já tem a chave do provedor — direto é mais barato.
  - Só sistemas internos (GitHub, Jira, Stripe) → Executor.
  - Profundidade em SEO/marketing (backlinks, AI visibility,
    2.630 endpoints) → Treg tem catálogo maior e mais maduro.
  **Diferencial:** **geração de mídia + sfs no mesmo saldo**.
  Nenhum outro gateway do catálogo junta pay-per-call de vídeo/
  imagem/voz com staging de arquivos. Treg é mais profundo em
  SEO/marketing (backlinks, AI visibility, CLI sandbox com uid
  isolation); Monid é mais amplo e generalista, com 3 vias de
  conexão (Skill/MCP/CLI). Executor.sh é BYOK puro; Bifrost é AI
  gateway (LLM + MCP).
  **Monid + Executor.sh:** complementares. Monid = APIs externas
  e mídia; Executor.sh = sistemas internos do cliente.
  **O que considerar antes de escolher:**
  - Startup jovem (repo com ~306 stars, 44 commits, set/2026;
    Monid Inc, Delaware C-Corp): tração menor que Treg/Executor —
    vendor risk maior, revalidar antes de recomendar em caso
    crítico.
  - Runs gastam saldo de verdade (a SKILL.md do Monid avisa:
    array de queries multiplica custo por resultado) — começar
    com limites pequenos (5-10 itens, 1 query por chamada).
  - discover/inspect gratuitos: dá para validar fit sem gastar.
  (Web: monid.ai. Docs: docs.monid.ai. GitHub:
  github.com/monid-ai/monid. MIT no repo de conectores;
  plataforma hosted proprietária. Preços verificados set/2026 —
  confirmar free credit e per-call no mês/ano atual.)

---
nome: OpenTag
tag: [Gateway]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT $0, 100% local (sem cloud). Requer Node 22.14+ e subscricao dos coding agents que o time ja usa."
url: "https://github.com/amplifthq/opentag"
descricao_curta: "Gateway local-first entre threads do time e coding agents: menciona @opentag no Slack/GitHub, roda Claude Code/Codex local e responde com evidencia."
perfil_minimo: Avancado

# Campos estruturados (ver SCHEMA.md)
tags_secundarios: [Dev, Orquestrador]
quando_usar:
  - "time de engenharia vive em Slack/GitHub e quer coding agents a partir das conversas"
  - "pedido vira PR real com aprovação humana no meio"
  - "privacidade conta (código, credenciais e traces nunca saem da máquina)"
quando_nao:
  - "time sem dev pra instalar (npm global + Node 22.14+)"
  - "quer agente de prateleira (para isso existe Mercury Agent)"
  - "precisa de SLA/suporte (é 100% local, sem cloud)"
complementa: [n8n, Executor, Bifrost, Treg]
substitui: []
substituido_por: []
features:
  - "ACP"
  - "local-first"
  - "@opentag"
  - "audit ledger"
  - "evidência verificável"
  - "receipt de aprovação"
  - "Slack"
  - "GitHub"
  - "GitLab"
  - "Linear"
licenca: "MIT"
regiao: [Global]
---
- **[Gateway] OpenTag** — Gateway local-first entre as threads do time
  e coding agents (ACP).
  **Camada:** Gateway de coding agents (Agent Client Protocol). NÃO é
  agente nem LLM — é a ponte: plataformas recebem as mensagens, o
  OpenTag coordena o run, o coding agent executa NA MÁQUINA local.
  **O que faz:** menção `@opentag` no Slack, GitHub, GitLab, Linear ou
  Lark/Feishu (full; Telegram, Discord e Teams em preview) dispara um
  coding agent local — Codex, Claude Code, Cursor, OpenCode, Hermes,
  OpenClaw, ou runner custom — via protocolo ACP. Responde na mesma
  thread com evidência, não só resumo: "Done" só conta com prova
  verificável (PR criado, checks verdes, merge) e o trail completo
  fica num audit ledger local. Ações de escrita propostas pelo agente
  aparecem como receipt de aprovação no thread; `Apply` só quando o
  dispatcher confirma que consegue executar.
  **Quando usar:** time de engenharia que vive em Slack/GitHub e quer
  que coding agents trabalhem a partir das conversas — pedido vira
  PR real com aprovação humana no meio — sem amarrar a um vendor
  (troca de agente = troca de executor, não de configuração). Privacidade
  conta: código, credenciais e traces nunca saem da máquina.
  **Quando evitar:** time sem dev pra instalar (npm global + Node
  22.14+, credenciais de plataforma, serviço em background) ou que
  quer agente de prateleira — para isso existe Mercury Agent.
  **O que considerar antes de escolher:**
  - 100% local-first e sem nuvem: quem roda é o time; não há serviço
    gerenciado, SLA ou suporte — o custo real é a manutenção + as
    subscrições dos coding agents já usados.
  - Setup técnico (CLI, LaunchAgent/systemd, webhooks/tokens).
  - Slack, GitHub, GitLab, Linear e Lark/Feishu estáveis; Telegram,
    Discord e Teams são preview.
  (Web: opentag.im. GitHub: github.com/amplifthq/opentag. MIT.)

---
nome: camofox-browser
tag: [Browser]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT. Self-host. Requer Docker ou VPS (binário ~300MB no primeiro start). Não é SaaS gerenciado — o cliente roda a infra."
url: "https://github.com/jo-inc/camofox-browser"
descricao_curta: "Browser anti-detect (Camoufox = Firefox com fingerprint spoofing em C++) exposto via REST + MCP. Para agentes que precisam raspar sites que bloqueiam Playwright/Chrome headless."
perfil_minimo: Avancado

# Campos estruturados (schema novo — entry nova nasce completa; ver SCHEMA.md)
tags_secundarios: [Dev, Marketing]
quando_usar:
  - "site bloqueia Playwright/Chrome headless consistentemente"
  - "scraping de SERPs, ads (Meta Ad Library), preços de e-commerce"
  - "QA de produto com WAF/bot protection próprio"
  - "enriquecimento em massa (LinkedIn, Apollo, Crunchbase) com Cloudflare"
quando_nao:
  - "site não tem anti-bot (Playwright resolve em ~90% dos casos)"
  - "cliente Iniciante/Usuário de IA (sem Docker/VPS)"
  - "existe API pública (use a API — mais barato e legal)"
  - "operação que viola ToS do site-alvo sem justificativa"
complementa: [Playwright MCP, Browser-Use, Vercel agent-browser]
substitui: []
substituido_por: []
features:
  - "Camoufox engine"
  - "C++ fingerprint spoofing"
  - "REST API"
  - "MCP server"
  - "accessibility snapshot"
  - "element refs estáveis"
  - "search macros"
  - "yt-dlp transcript"
  - "VNC plugin"
  - "OpenClaw plugin"
licenca: "MIT"
regiao: [Global]
---
- **[Browser] camofox-browser** — Browser anti-detect para agentes de IA.
  **Camada:** Browser server (REST + MCP) que wrappa o **Camoufox**
  (Firefox fork com fingerprint spoofing em C++). Único no catálogo que
  resolve "site bloqueia Playwright/Chrome headless".
  **⚠️ Risco ético-legal (LEIA ANTES DE RECOMENDAR):** bypass de bot
  detection **viola os Termos de Serviço** de Google, Cloudflare, LinkedIn,
  Meta e outros. O cliente pode tomar ban de IP, conta ou domínio. Use
  apenas quando (a) o caso de uso justifica, (b) o site-alvo permite
  scraping em seus ToS ou robots.txt, ou (c) o cliente tem autorização
  escrita. Não é ferramenta para scraping indiscriminado.
  **O que faz:** REST API + MCP server sobre um Firefox patched em C++.
  Acesso via `npx @askjo/camofox-browser` (Node), Docker, Fly.io, Railway.
  Snapshot de acessibilidade (~90% menor que HTML cru), element refs
  estáveis (e1/e2/e3), search macros (@google_search, @youtube_search,
  @amazon_search, @reddit_subreddit), YouTube transcript via yt-dlp,
  VNC para login assistido, plugin OpenClaw, proxy/GeoIP. Memória ~40MB
  em idle (roda em Raspberry Pi / VPS de $5). Telemetria anonimizada por
  padrão com opt-out (CAMOFOX_CRASH_REPORT_ENABLED=false).
  **Quando usar:**
  - Site bloqueia Playwright/Chrome headless consistentemente
  - Scraping de SERPs, ads (Meta Ad Library), preços de e-commerce
  - QA de produto com WAF/bot protection próprio
  - Enriquecimento em massa (LinkedIn, Apollo, Crunchbase) com Cloudflare
  **Quando NÃO recomendar:**
  - Site não tem anti-bot (Playwright resolve ~90% dos casos)
  - Cliente Iniciante/Usuário de IA (perfil Avançado mínimo; precisa
    Docker/VPS)
  - Existe API pública (use a API — mais barato e legal)
  - ToS do site proíbe scraping e o caso não justifica
  **Diferencial vs Playwright:** Camoufox é Firefox (não Chromium),
  spoofing em C++ (não shims JS), drop-in do Playwright Python. Não é
  "mais um stealth plugin" — é um engine separado.
  **Relação com outras ferramentas:**
  - **complementa** Playwright MCP, Browser-Use, Vercel agent-browser
    (são frameworks de automação; camofox é o engine)
  - **substitui** Playwright puro APENAS quando fingerprinting é o
    blocker (não em sites limpos)
  - **independente** de Treg, Executor, Bifrost (camadas diferentes:
    camofox é browser, os outros são gateway de API)
  **O que considerar antes de escolher:**
  - Servidor próprio (Docker) ou VPS barato ($5/mo)
  - Binário Camoufox ~300MB no primeiro start
  - Plugins: vnc (login assistido), youtube (transcript), persistence
  - Telemetria anonimizada por padrão (opt-out via env var)
   (Web: github.com/jo-inc/camofox-browser. MIT. 8.6k+ stars.)

---
nome: Rome OS
tag: [Orquestrador]
nivel: 4
custo_min: 0
custo_max: 40
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free no Mac próprio; self-host Docker MIT grátis (localhost:7663, volumes persistentes); Pro US$20/mês (2 CPU + 2GB, hosted), Max US$40/mês (4 CPU + 4GB, hosted), Enterprise custom (deploy no seu servidor) — Cloud em preview."
url: "https://romeos.cc"
descricao_curta: "Agentic OS privado (MIT, 228 stars): ambiente guardrailed onde agents constroem harnesses/SOPs e viram Rome Apps persistentes — Cloud preview + self-host Docker 1 comando."
perfil_minimo: Intermediario

# Campos estruturados (schema novo — entry nova nasce completa; ver SCHEMA.md)
tags_secundarios: [Agente, Dev, Automação]
quando_usar:
  - "time quer OS agêntico privado onde colaboração humano+agente compõe (agents constroem harnesses/SOPs/workflows e viram Apps reutilizáveis — inbox, code review loop, price tracker)"
  - "precisa de Apps persistentes com interface própria, dados e workflows que sobrevivem à sessão (não chat descartável) — Apps com Actions/Agents/Skills/Hooks/Web UI & APIs/DB"
  - "quer self-host MIT com controle total de dados (Docker 1 comando, localhost:7663) ou Cloud hosted Pro/Max sem lock-in de LLM (BYOM: Claude Code/Codex/Cursor)"
quando_nao:
  - "precisa de agente pronto de prateleira sem configuração (prefira Mercury Agent cloud ou Claude Tag/Workspace Agents)"
  - "time sem capacidade para Docker/infra e quer SaaS simples estável — Rome Cloud ainda em preview (228 stars, verificado ago/2026)"
  - "só precisa de automação determinística entre SaaS (use n8n/Zapier, N3) ou gateway puro de tools (Executor/Bifrost) — Rome é OS completo, overkill"
complementa: [Executor, Bifrost, n8n, OpenHands, OpenTag]
substitui: []
substituido_por: []
features:
  - "agentic OS guardrailed"
  - "Rome Apps (Actions/Agents/Skills/Hooks/Web UI/DB)"
  - "persistent workflows & memory"
  - "self-host Docker 1 comando"
  - "MIT 228 stars"
  - "BYOM Claude Code/Codex"
  - "App Store compartilhável"
  - "pnpm monorepo"
licenca: "MIT"
regiao: [Global]
---
- **[Orquestrador] [Agente] Rome OS** — Agentic OS privado para humanos e agentes colaborarem onde o trabalho **compõe**.
  **Camada:** OS agêntico + plataforma de Apps. Roda agents num ambiente guardrailed (memória, canais, playbooks, políticas) e transforma capacidades comprovadas em **Rome Apps** — produto instalável com interface própria, dados persistentes e workflows reutilizáveis.
  **O que faz:** cada App parte de `app.yaml` e declara só o que usa: **Actions** (operações tipadas), **Agents** (colaboradores do app), **Skills** (procedimentos em linguagem natural), **Hooks** (ciclo de mensagem/evento/turn), **Web UI & APIs** (interface dedicada + HTTP), **Database & files** (estado privado persistente). Stack: `packages/core` (agent runtime, sessions, actions, events, channels, policies, memory), `packages/web` (dashboard guardian-only), `packages/desktop` (Electron + runtime local), `rome_apps/` (first-party Apps), SDKs públicos `@rome-os/app-runtime` (backend) e `@rome-os/app-web-sdk` (frontend + CLI `rome`).
  **Quando usar:**
  - Time quer um lugar privado onde agents acumulam contexto/SOPs e viram Apps que sobrevivem ao chat — ex.: inbox que tria e lembra, loop de code review que inspeciona, price tracker que vigia, brief matinal agendado.
  - Precisa de Apps que o próprio Rome constrói sob demanda: descreva em linguagem natural → Rome especifica, scaffolda, builda e itera na mesma conversa (código git-tracked, não estado escondido; pode publicar no App Store).
  - Quer BYOM (usa coding agents/planos que já tem) e controle de dados: private & trusted (você decide o que Rome acessa/conecta/lembra).
  **Quando NÃO recomendar:**
  - Cliente quer agente de prateleira sem fricção (Mercury Agent cloud, Claude Tag). Rome exige escolha de onde roda (Mac local vs Cloud hosted) e entendimento do modelo de Apps.
  - Time sem dev/infra para Docker/Node 24/pnpm 11.6 — para cloud, ainda em **preview** (228 stars, ago/2026; time ex-Anthropic/Google/TikTok/ByteDance/Meta/Dropbox — tração baixa, risco de roadmap).
  - Só precisa resolver 1 integração ou 1 workflow → n8n/Zapier (N3) ou gateway (Executor/Bifrost) é mais barato e direto; Rome é OS completo.
  **Diferencial vs concorrentes do catálogo:**
  - vs **Mercury Agent (N4/N5)**: Mercury é agente multi-canal (Telegram/Discord/Slack) com skill system; Rome é **OS** com Apps persistentes e App Store — foco em **produto** (noun) vs workflow (verb).
  - vs **eigent.ai (🔬 Fronteira)**: eigent é Cowork Desktop multiagente local (File/Terminal/Browser Toolkit, sem canais ainda); Rome já tem Apps, dashboard web, App Store e Cloud hosted (Pro/Max) — mais superfície de produto, mesmo risco de preview.
  - vs **OpenHands / multica.ai (N4)**: OpenHands é control center de coding agents com automations cron/webhook; multica é gestão de coding agents como membros do time. Rome é camada acima: OS que pode **orquestrar** esses agents via Apps/Skills.
  - vs **Type / Raft / Buzz (🔬)**: mesma família workspace humano+IA, mas Rome é MIT auto-hospedável com Docker 1 comando (`curl -fsSL .../quickstart-docker.sh | bash` → `http://localhost:7663`) e volumes nomeados (upgrade sem perder dados).
  **O que considerar antes de escolher:**
  - Onde roda: **Free** no seu Mac (local), **Pro $20/mês** (2 CPU + 2GB, hosted, limited browser/network, always-on), **Max $40/mês** (4 CPU + 4GB, hosted), **Enterprise custom** (deploy no seu servidor, preço sob consulta). Telemetria export off por padrão (`OTEL_EXPORTER_OTLP_ENDPOINT` opt-in). Dashboard em `localhost:7663` (loopback-only; `--bind` para expor).
  - Instalação self-host: `curl -fsSL https://raw.githubusercontent.com/rome-os/rome/main/scripts/quickstart-docker.sh | bash` ou `git clone ... && ./scripts/quickstart-docker.sh` (checa Docker, pull imagem, sobe container). Dev: Node 24+, Corepack + pnpm 11.6, Docker Compose, `pnpm dev:all` (conecta em `romeos.cc` por padrão; `ROME_DEV_PANTHEON_ORIGIN` para outro deploy).
  - SDK: `@rome-os/app-runtime` (backend: actions, agents, hooks, DB, HTTP, WebSockets, routines/events, favores, telemetry), `@rome-os/app-runtime/browser` (CDP), `@rome-os/app-web-sdk` (frontend).
  - Licença MIT, 228 stars, TypeScript, pnpm monorepo, tópicos `agent`, `agent-os`, `claude-code`, `codex`, `llm`. Cloud em preview — confirmar preço/disponibilidade na web antes de recomendar (verificado ago/2026).
  (Web: romeos.cc. GitHub: github.com/rome-os/rome. Docs: romeos.cc/docs/rome, romeos.cc/docs/building-apps.)

---
nome: ChatGPT Dots
tag: [Agente]
nivel: 4
custo_min: 100
custo_max: 500
moeda: USD
periodo: mes
plano_free: false
plano_free_limitacao: "Sem free: exige Pro (US$100+/mês), Business Premium (~US$100/user/mês) ou Enterprise (admin habilita). Fora Free/Go/Plus."
url: "https://chatgpt.com/features/dots/"
descricao_curta: "Agente always-on com computador+navegador próprios na nuvem, memória entre conversas e 4.000+ apps via plugins; primeiro dot incluso no plano."
perfil_minimo: Iniciante
tags_secundarios: [Orquestrador, IA]
quando_usar:
  - "responsabilidade contínua com supervisão (monitorar, acompanhar, manter material atualizado)"
  - "cliente já paga Pro/Business Premium/Enterprise e vive no ChatGPT"
  - "delegar rotina sem montar infra (sem Docker/servidor)"
quando_nao:
  - "cliente no Free/Go/Plus (sem acesso) ou menor de 18 anos"
  - "dados que não podem sair da infra (prefira Mercury self-host/PicoClaw, N5)"
  - "orquestração de coding agents com governança de engenharia (prefira multica/OpenHands/OpenTag)"
  - "volume alto determinístico (prefira n8n/Windmill, N3)"
complementa: []
substitui: []
substituido_por: []
features:
  - "always-on"
  - "tarefas agendadas"
  - "cloud computer"
  - "memória entre conversas"
  - "4.000+ apps via plugins"
  - "Custom Rules"
  - "Auto-review"
  - "Slack/Teams"
  - "chamada de voz"
  - "proactive research read-only"
licenca: "Proprietary"
regiao: [Global]
---
- **[Agente] ChatGPT Dots** — Agente always-on com computador próprio na nuvem.
  **O que faz:** recebe uma responsabilidade ("mantenha X atualizado") e segue
  trabalhando entre conversas — por conta própria, em horário agendado ou
  reagindo a eventos (quando o plugin expõe): pesquisa, analisa, prepara
  código a Work/Codex e volta com resultado ou pedido de decisão. Memória
  (conversas + notas próprias), 4.000+ apps via plugins, voz, Slack/Teams,
  regras próprias (permitir/exigir aprovação/bloquear) e pesquisa proativa
  read-only (não envia nada sozinho nesse modo). Primeiro dot incluso no
  plano; conversa com o dot não consome limite do ChatGPT (tasks Work/Codex sim).
  **Quando usar:** rotina que hoje depende de alguém lembrar (acompanhar
  números, atualizar deck/proposta, triar feedback, monitorar prazos) em time
  que já paga Pro/Business Premium/Enterprise.
  **Diferencial:** vs Claude Tag/Workspace Agents — computador+navegador
  próprios na nuvem + pesquisa proativa; vs Mercury self-host — gerenciado,
  sem servidor para operar.
  **Quando evitar:** Plus/Free/Go, <18, restrição regional (Pro fora de
  EEA/UK/CH); dado sensível sob controle próprio (N5); coding-team formal
  (multica/OpenHands); alto volume determinístico (N3).
  **DICA_RAPIDA:** "Crie o dot no app desktop, conecte 1 app (ex.: e-mail),
  defina a regra 'só rascunhar, nunca enviar' e dê um primeiro trabalho
  pequeno (resumir a semana)."
---
nome: ChatGPT Plugins (diretório)
tag: [IA]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Diretório acessível inclusive no Free; plugins específicos e custom apps podem exigir plano pago; Business on by default, Enterprise requer habilitação do admin."
url: "https://chatgpt.com/features/plugins/"
descricao_curta: "Diretório de skills+apps que conecta o ChatGPT a Slack, Drive, Jira e milhares de ferramentas, com permissões por usuário e auditoria."
perfil_minimo: Iniciante
tags_secundarios: [Gateway, Automação]
quando_usar:
  - "ChatGPT precisa ler/agir nos sistemas que o time já usa (CRM, docs, código, analytics)"
  - "workspace quer padronizar integrações com permissão por usuário e log de auditoria"
  - "conectar base interna via custom app MCP (developer mode)"
quando_nao:
  - "só precisa conversar (o chat base resolve, sem plugin)"
  - "automação determinística de alto volume (prefira n8n/Windmill, N3)"
  - "gateway multi-LLM com fallback e custo (prefira Bifrost)"
complementa: [ChatGPT Dots]
substitui: []
substituido_por: []
features:
  - "diretório de plugins"
  - "skills+apps"
  - "permissão por usuário"
  - "RBAC"
  - "audit logs"
  - "custom MCP apps"
  - "MCP Events (webhook, rollout)"
  - "company knowledge"
  - "Sign in with ChatGPT"
licenca: "Proprietary"
regiao: [Global]
---
- **[IA] ChatGPT Plugins (diretório)** — Conectores que ligam o ChatGPT aos
  sistemas do time.
  **O que faz:** empacota skills, apps e templates num diretório instalável
  (`@Nome` no chat ou menu Ferramentas): Slack, Drive, Jira, Figma, GitHub
  etc. Cada usuário conecta a própria conta (OAuth) e o ChatGPT só enxerga o
  que ele já pode ver; Business/Enterprise/Edu não treinam modelo com esses
  dados por default. Admin decide o que fica disponível, para quem (RBAC) e
  audita uso (logs). Custom apps via developer mode ligam base interna
  (Business/Enterprise/Edu; Pro só leitura). Company knowledge responde com
  citações a partir dos apps conectados. **Atenção:** o store antigo de
  plugins (2023–2024) foi encerrado — não confundir; e Custom GPTs aposentam
  em 11/dez/2026 migrando para este formato.
  **Quando usar:** time no ChatGPT Business/Enterprise quer respostas e ações
  sobre os sistemas reais (resumir projetos, criar task, enriquecer lead) sem
  sair da conversa; combina com Dots (o dot usa esses mesmos apps) e Sites
  (a página lê os apps do visitante). Eventos dos apps (MCP Events, webhook
  do draft em rollout) aparecem ao lado das tools na página do plugin —
  cobertura varia por integração.
  **Diferencial:** vs Executor.sh — nativo OpenAI, sem deploy nem servidor;
  vs Bifrost — sem multi-LLM, só ecossistema ChatGPT/Codex.
  **Quando evitar:** tarefa só de conversa; pipeline determinístico de volume
  (N3); multi-LLM com governança de custo (Bifrost).
  **DICA_RAPIDA:** "No diretório, instale 1 plugin (ex.: Drive), conecte sua
  conta e teste: '@Drive resuma o doc X'. Admin: libere no Workspace →
  Plugins antes de padronizar pro time."
---
### Mapa: gateways e ferramentas de integração

Use esta matriz para decidir qual ferramenta usar em cada camada:

| Ferramenta | Camada | O que faz | Substitui | Complementa |
|------------|--------|-----------|-----------|-------------|
| **Executor.sh** | Gateway de ferramentas (MCP) | Cataloga, autentica e expõe APIs como tools MCP p/ agentes | MCP avulso de cada agente | n8n (orquestração), Bifrost (LLM), **Treg (APIs externas)** |
| **Treg** | Gateway de ferramentas c/ catálogo pré-pago | ~2.617 endpoints (SEO, ads, social, enrichment); BYOK opt-in; pay-per-call; CLI sandbox c/ uid isolation | Comprar 5+ SaaS caras pra cobrir o catálogo | Executor.sh (sistemas internos), Bifrost (LLM), n8n |
| **Bifrost** | Gateway de LLM | Roteia chamadas LLM c/ fallback, custo, virtual keys | LiteLLM | n8n, Executor.sh, Treg |
| **OpenTag** | Gateway de coding agents (ACP) | Ponte thread↔coding agent local c/ evidência e aprovação | MCP avulso de cada agente | n8n (orquestração), Executor.sh (tools), Bifrost (LLM), Treg |
| **n8n** | Orquestrador de workflows | Automação visual de processos | Zapier/Make | Executor.sh, Bifrost |
| **gws CLI** | CLI Google Workspace | Expõe Google APIs como comandos + agent skills | N/A (Google-only) | Executor.sh (como tool) |
| **Google Opal** | Construtor de mini-apps | Fluxos multi-etapa descritos em linguagem natural | N/A (outra categoria) | N/A |

> **Stack completa para agents empresariais (perfil Avançado):** se o
> cliente quer a combinação OpenKnowledge (conhecimento) + Executor
> (tools MCP) + Multica (orquestrador) num servidor controlado, com
> guias de integração de canais (GitHub/Slack/Feishu/Telegram), leia
> `stack-agents-empresariais.md` — receita de combinação, não catálogo.

### DICA_RAPIDA — Nível 4

Prompt + contexto + como configurar o canal e delegar tarefas. Para Tag/Workspace
Agents: como o admin configura o agente no canal.

Ex.: "No Claude Tag, um admin conecta o @Claude ao canal #suporte no Slack.
Qualquer pessoa do canal pode digitar '@Claude analise os tickets prioritários'.
O agente aprende com o histórico do canal."
