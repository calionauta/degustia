
**Investimento:** zero. O cliente já tem a ferramenta ou pega grátis em segundos.

---
nome: ChatGPT
tag:
- IA
tags_secundarios: [Pensamento]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- cliente precisa de IA genérica para tarefas variadas de texto
- "responder e-mails, resumir reuniões, gerar conteúdo, analisar documentos."
- Ideal como porta de entrada (todo mundo conhece).
descricao_curta: Chat + assistente personalizável com memória e conhecimento
quando_nao:
- cliente precisa de análise de documentos longos com contexto do negócio (prefira Claude)
- cliente vive no ecossistema Google e quer IA integrada a Gmail/Docs (prefira Gemini)
---
- **[IA] ChatGPT** — Chat + assistente personalizável com memória e conhecimento.
  **O que faz:** assistente de IA conversacional para texto, análise, resumo,
  geração de conteúdo e raciocínio. Custom GPTs empacotam instruções fixas e
  arquivos de conhecimento. Planos Team/Enterprise adicionam knowledge base
  corporativa que o modelo consulta automaticamente.
  **Projects (gratuito, TODOS os planos):** espaço com instruções fixas + memória
  persistente entre chats do projeto; Free: até 5 arquivos/projeto, Plus: 25.
  Para manter o tom de escrita do cliente SEM custo, configure um Projects antes
  de cogitar assistente dedicado (Custom GPT aposenta em 11/dez/2026 e migra
  para plugins — ver entrada Custom GPT no N2).
  **Deep Research (pensamento crítico):** pesquisa e compara em múltiplas fontes
  com relatório estruturado (Plus/Pro; disponível em dose limitada no Free).
  É a opção [Pensamento] para "analisar, comparar, pesquisar" quando o cliente
  já tem ChatGPT.
  **Quando usar:** cliente precisa de IA genérica para tarefas variadas de
  texto — responder e-mails, resumir reuniões, gerar conteúdo, analisar
  documentos. Ideal como porta de entrada (todo mundo conhece).
  (Planos: Free limitado, Plus ~US$20/mês.)
---
nome: Claude
tag:
- IA
tags_secundarios: [Pensamento]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
descricao_curta: Assistente de IA com foco em análise longa e precisão
quando_usar:
- "cliente precisa analisar documentos longos (contratos, relatórios, PDFs) com precisão"
- análise profunda de documentos com contexto recorrente via Projects
quando_nao:
- cliente só precisa de tarefas rápidas e variadas de texto (ChatGPT é porta de entrada mais conhecida)
- cliente vive no ecossistema Google e quer IA integrada a Gmail/Docs (prefira Gemini)
---
- **[IA] Claude** — Assistente de IA com foco em análise longa e precisão.
  **O que faz:** modelo de IA para conversação, análise de documentos longos,
  escrita e raciocínio. Projects permitem contexto recorrente com knowledge
  base (upload de PDFs, docs, código como referência fixa do projeto).
  **Pesquisa com fontes:** análise crítica de documentos longos com citações
  (contratos, relatórios, PDFs) — opção [Pensamento] para "analisar, comparar,
  pesquisar" com precisão.
  **Quando usar:** cliente precisa analisar documentos longos (contratos,
---
nome: Gemini
tag:
- IA
tags_secundarios: [Pensamento]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://gemini.google.com"
descricao_curta: "Assistente integrado ao Google Workspace (Gmail, Docs, Drive, Calendar); Gems e NotebookLM gratuitos"
perfil_minimo: Iniciante
quando_usar:
- "cliente vive dentro do Google Workspace e quer IA sem sair do ecossistema — resumir e-mails, analisar Docs, criar conteúdo a partir do Drive"
- Gems e NotebookLM (grátis) para ensinar o tom do cliente com exemplos
quando_nao:
- cliente precisa de análise de documentos longos com precisão máxima (prefira Claude)
- cliente não usa Google Workspace (prefira ChatGPT)
---
- **[IA] Gemini** — Assistente integrado ao Google Workspace.
  **O que faz:** IA conversacional do Google, nativa no ecossistema Google
  (Gmail, Docs, Drive, Calendar). Gems são assistentes salvos com instruções
  e arquivos de conhecimento (disponíveis também no plano gratuito, com
  limites menores — verificado jul/2026).
  **Gemini Notebooks (gratuito, plano Standard do app NotebookLM):** até 50 fontes
  por notebook (URL atual: notebook.google.com), respostas com base apenas nas
  fontes enviadas (menos risco de inventar estilo) — ideal para "ensinar" o tom
  do cliente com exemplos de posts antigos. Alternativa gratuita ao Projects do
  ChatGPT para quem já usa Google. Novidade 2026: notebooks também dentro do
  chat do Gemini (rollout: planos pagos → gratuito).
  **Deep Research:** pesquisa em múltiplas fontes com relatório (plano Advanced);
  NotebookLM cobre o caso [Pensamento] "analisar fontes que eu já tenho" no
  plano gratuito.
  **Quando usar:** cliente vive dentro do Google Workspace e quer IA sem sair
  do ecossistema — resumir e-mails, analisar Docs, criar conteúdo a partir
---
nome: Tarefas Agendadas
tag: [IA]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "ChatGPT Free não cobre; Plus (até 5 tarefas) e Pro/Enterprise (até 15)."
url: "https://chat.openai.com"
descricao_curta: "Execução automática de prompts em horário fixo no ChatGPT (Scheduled Tasks) — até 5 tarefas no Plus, 15 no Pro/Enterprise."
perfil_minimo: Iniciante

tags_secundarios: [Automação]
quando_usar:
  - "tarefas repetitivas de IA em horário fixo (lembretes, resumos diários, follow-ups)"
  - "cliente já usa ChatGPT Plus/Pro"
quando_nao:
  - "tarefas que exigem integração com sistemas externos (use automação n8n/Windmill)"
  - "precisa de scripts/actions (é o nível 2)"
complementa: []
substitui: []
substituido_por: []
features:
  - "scheduled tasks"
  - "ChatGPT Plus"
  - "notificação push/e-mail"
  - "até 15 tarefas"
licenca: "Proprietary"
regiao: [Global]
---
- **[IA] Tarefas Agendadas (Scheduled Tasks)** — Execução automática de prompts
  em horário fixo. Cada plataforma chama de um jeito:
  **ChatGPT — "Scheduled Tasks" (Tarefas Agendadas):** crie em linguagem natural
  ("me lembre todo dia às 9h de resumir os e-mails"). Disponível no plano Plus
  (até 5 tarefas) e Pro/Enterprise (até 15 tarefas). Notificação push ou e-mail.
  Não funciona com Custom GPTs nem chats de voz.
---
nome: Gemini
tag: [IA]
nivel: 1
custo_min: 0
---
nome: Gemini
tag: [IA]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
---
nome: Tarefas Agendadas
tag: [IA]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
url: null
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
  **Gemini — "Ações Agendadas" (Scheduled Actions):** integrado ao Google
  Workspace (Gmail, Calendar, Drive). Painel em "Configurações → Ações
  agendadas". Disponível para assinantes Google One AI Premium.
  **Claude — "Scheduled Tasks" via Claude Code:** execução cloud (infra
  Anthropic) ou local. Usa comandos como `/loop` ou ferramentas cron.
  **Casos de uso por plataforma:**
  - ChatGPT: briefings diários, lembretes, monitoramento de sites, resumo de
    e-mails recorrentes
---
nome: Tarefas Agendadas
tag: [IA]
nivel: 2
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
  - Gemini: resumo automático da agenda do dia, rastreamento de tópicos,
    relatórios financeiros semanais (integração nativa com Google Agenda,
    Gmail, Drive)
  - Claude: monitoramento de builds, verificação de PRs, scripts de manutenção
    — focado em desenvolvimento técnico
  **Quando usar:** cliente tem tarefas mentais que se repetem em horário
  fixo e quer automatizar sem configurar workflow técnico. Para tarefas de
  texto/raciocínio (resumos, briefings, relatórios), prefira ChatGPT ou Gemini
  (sem código). Para tarefas de desenvolvimento/scripts, prefira Claude.
  (Planos: ChatGPT Plus US$20/mês, Google One AI Premium ~US$20/mês,
  Claude Pro US$20/mês para Claude Code.)
  
  **Para usuários avançados:** se o time precisa de agendamento multi-agente
  com orquestração entre agentes (não só tarefas fixas), veja multica.ai
  e eigent.ai em 🔬 Fronteira (`references/ferramentas/experimental.md`).
  Essas plataformas permitem agendar workflows que envolvem múltiplos
  agentes de IA colaborando — mas exigem capacidade técnica Avançada.
---
nome: Notion
tag: [Wiki, CMS, Site, Formulário]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: equipe até 3 pessoas, blocos ilimitados; formulários nativos gravam direto no banco; Notion Sites: 1 domínio *.notion.site grátis; custom domain próprio exige paid plan + add-on"
url: "https://notion.so"
descricao_curta: "Workspace com docs, wikis, databases, CRM leve, formulários nativos e site publishing (Notion Sites nativo; 1 subdomínio *.notion.site grátis — domínio próprio é pago à parte: plano pago + US$ 8/mês)"
perfil_minimo: Iniciante
quando_usar:
- cliente precisa de wiki/docs compartilhados e já usa Notion ou quer algo simples
  sem aprender ferramenta nova.
- Ideal para documentação, notas de reunião, base de conhecimento leve, **CRM pessoal**
  (acompanhamento de leads, histórico de clientes, pipeline de vendas simples), e
  qualquer caso que exija organização de dados com baixo atrito.
quando_nao:
- volume alto de dados (milhares+ registros) ou dados que exijam queries SQL/relacionais
  complexas
- prefira Airtable, Baserow ou Postgres.
---
- **[Wiki/CMS/Site/Formulário] Notion** — Workspace all-in-one com docs,
  wikis, databases, CRM pessoal, formulários nativos e site publishing
  nativo (Notion Sites).
  **O que faz:** plataforma de documentação e gestão com editor rich text,
  bases de dados embutidas (tabelas, kanban, calendário, galeria, timeline),
  wiki com links e templates. Muito usado para documentação interna, gestão
  de projetos, CRM pessoal/leve, rastreamento de leads, inventário, e
  planejamento editorial. Possui centenas de templates prontos para diversos
  casos de uso — incluindo CRM de clientes, gestão de tarefas, OKRs, e muito
  mais (ver: notion.com/templates). Desde **out/2024** também oferece
  **formulários nativos** (Forms) que gravam respostas direto em databases,
  disponíveis em todos os planos (Free incluso) — alternativa ao Google Forms
  quando o cliente já vive no Notion.
  **Quando usar:** cliente precisa de wiki/docs compartilhados e já usa
  Notion ou quer algo simples sem aprender ferramenta nova. Ideal para
  documentação, notas de reunião, base de conhecimento leve, **CRM pessoal**
  (acompanhamento de leads, histórico de clientes, pipeline de vendas simples),
  e qualquer caso que exija organização de dados com baixo atrito.
  **Quando evitar:** volume alto de dados (milhares+ registros) ou dados
  que exijam queries SQL/relacionais complexas — prefira Airtable, Baserow
  ou Postgres.
  **Notion Sites (feature nativa, jun/2024):** Notion tem publishing
  nativo (botão "Publish") que transforma página em site público em
  `*.notion.site` — sem ferramenta externa.
  - **Free plan:** unlimited sites publicados, **1 domínio
    `*.notion.site` grátis**, indexação Google ativável por página.
  - **Paid plans (Plus/Business/Enterprise):** até 5 domínios
    `*.notion.site` grátis + SEO customization (title/description),
    themes, Google Analytics, homepage, custom header/favicon/light-
    dark mode, remove branding.
  - **Custom domain próprio:** add-on pago **US$ 8/mês por domínio**
    (anual) ou US$ 10/mês (mensal); exige paid plan. Suporta até 25
    domínios. Notion não vende domínios — usa o que você já tem.
  - **Limitações reais:**
    - **SEO:** indexação funciona mas é manual (ativar por página).
      Conteúdo carrega via JS (crawlers podem não esperar), mas o
      Google indexa razoavelmente bem após ativação.
    - **Sem editar HTML/CSS:** posicionamento limitado ao editor de
      blocos do Notion. Responsivo funciona mas não é customizável.
    - **Performance:** mais lento que site estático (carrega app
      Notion).
  - **Quando vale:** cliente já vive no Notion e precisa de uma
    página pública (doc, portfólio leve, link-in-bio, landing
    simples) sem aprender outra ferramenta. Free basta para a
    maioria dos casos com domínio `*.notion.site`.
  - **Multi-site ilimitado:** Notion Sites publica unlimited sites
    em todos os planos (Free e Paid). Útil para quem precisa
    de vários microsites separados (ex: 1 por projeto/cliente).
    Compare com Carrd Pro Standard (10 sites) ou Wix (1 site por
    plano básico).
  - **Custo real do custom domain:** add-on $8/mês ($96/ano).
    **Se já tem Notion (Plus/Business/Enterprise):** paga só
    $96/ano total — vale pela consolidação do ecossistema
    único. **Se NÃO tem Notion:** precisa Plus ($120/ano) +
    add-on ($96/ano) = $216/ano — nesse caso Carrd Pro
    Standard é 11× mais barato ($19/ano) e tem custom domain
    + embeds + 10 sites. Use Notion Sites para custom domain
    quando já tem Notion; senão prefira Carrd.
  - **Quando evitar:** site institucional sério, e-commerce, ou
    qualquer coisa que dependa de SEO orgânico agressivo —
    prefira Carrd, Wix ou WordPress.
  - **Quando NÃO usar como landing page de vendas:** controle
    limitado de layout (sem custom CSS, sem hero customizado,
    sem CTA acima da dobra de forma controlada), responsivo
    funciona mas é genérico, e converter bem depende de
    testes A/B que o Notion não oferece nativamente. Para
    landing page de curso/assinatura com checkout, prefira
    Carrd (R$ 8/mês com domínio próprio incluso) ou outro
    builder dedicado. Para landing page de curso/assinatura com checkout,
    prefira Carrd (R$ 8/mês com domínio próprio incluso) ou outro builder
    dedicado — Notion Sites atende página pública, não landing de vendas
    otimizada para conversão.
---
nome: Google Forms
tag: [Formulário]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Grátis, sem limites; respostas vão nativamente para Google Sheets"
url: "https://forms.google.com"
descricao_curta: "Formulário gratuito do Google; respostas vão para Google Sheets (não integra nativamente com Notion)"
perfil_minimo: Iniciante
quando_usar:
- cliente já usa Google Workspace e precisa de um formulário simples sem aprender
  ferramenta nova.
- Ideal para ficha de anamnese digital, formulário de contato, pesquisa de satisfação.
quando_nao:
- precisa de design mais bonito, condicionais complexas, cálculo, assinatura digital,
  upload de arquivos
- prefira Tally.
---
- **[Formulário] Google Forms (Formulários Google)** — Criador de formulários
  gratuito integrado ao Google Workspace. Nome oficial no Brasil: "Formulários Google".
  **O que faz:** formulários online para coleta de dados (contato, pesquisa,
  lead gen, inscrição). Respostas vão direto para uma planilha do Google Sheets.
  Grátis, sem limites.
  **Quando usar:** cliente já usa Google Workspace e precisa de um formulário
  simples sem aprender ferramenta nova. Ideal para ficha de anamnese digital,
  formulário de contato, pesquisa de satisfação.
  **Diferencial:** grátis, integração nativa com Google Sheets, zero configuração.
  **Quando evitar:** precisa de design mais bonito, condicionais complexas,
  cálculo, assinatura digital, upload de arquivos — prefira Tally.
  **Para enviar respostas ao Notion (sem integração nativa):**
  se o cliente já usa (ou pode usar) Notion, **migrar para Notion Forms**
  (grátis, nativo, gravam em databases, link compartilhável com qualquer
  pessoa); caso contrário, middleware open-source self-hosted (n8n,
  Activepieces) criando registro no Notion a partir do Google Sheets.
  Ver Princípio 18 (evite pegadinhas: conectores one-feature pagos não
  são primeira linha).
  **⚠️ PEGADINHA — embed em site externo:** o Notion Forms se compartilha
  por **link** (abre o form do Notion em aba/página própria). Embutir em
  site externo via iframe/embed NÃO é garantido: tutoriais citam um
  botão "Embed this form", mas está em rollout faseado (não disponível
  para todos) e usuários relatam iframe quebrado; a doc oficial do Notion
  só documenta link. Para landing page que exige **form embutido na
  página** (seção do site com o form visível), o caminho confiável é
  **Tally embed** (nativo, grátis, inline/popup/full page) ou Google Forms
  embed — e o Notion Forms entra como link/botão "preencher formulário".
  Compensação: Tally embute bonito, mas as respostas chegam ao Notion via
  integração nativa Tally→Notion (grátis, partner oficial, sync em tempo
  real — verificado em tally.so/help/notion-integration) — são 2 passos
  a mais que o Notion Forms (conectar, selecionar database, mapear
  campos). O Notion Forms grava direto no database, sem integração;
  o Tally embute na página e sincroniza depois.
  (Web: forms.google.com ou workspace.google.com/intl/pt-BR/products/forms/.)

---
nome: Tally
tag: [Formulário]
nivel: 1
custo_min: 0
custo_max: 29
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Grátis com 99% das features (sem limite de forms/submissões dentro de fair use); Pro US$ 29/mês total (não per-user) libera branding próprio, domínio customizado, code injection e team collab"
url: "https://tally.so"
descricao_curta: "Formulário gratuito tipo Notion com integração nativa Notion, conditional logic grátis, payments e API; Pro US$ 29/mês"
perfil_minimo: Iniciante
quando_usar:
- cliente precisa de formulário bonito com conditional logic, payments, integração
  nativa com Notion, ou quer embedar em site/Notion.
- Ideal para briefings, quizzes, lead gen com pagamento, formulários com lógica condicional
  complexa.
quando_nao:
- precisa só de pesquisa simples sem condicional (Google Forms basta) ou não vai usar
  nenhuma das features acima (Notion Forms nativo já resolve no ecossistema Notion).
- Tally não é site builder
- para landing pages com copy/seções/hero, combine Tally com Notion-as-website ou
  Carrd/Framer free.
---
- **[Formulário] Tally** — Criador de formulários gratuito, sem código,
  partner oficial Notion.
  **O que faz:** formulários online bonitos (contato, pesquisa, lead gen,
  inscrição, pagamento) com editor tipo Notion — só digitar as perguntas.
  Inclui condicional, calculadora, assinatura, upload, notas e payments
  integrados. Forms standalone são mobile-responsive por padrão.
  **Integrações nativas (grátis):** Notion (sync tempo real, partner
  oficial), Google Sheets, Airtable, Slack, Discord, Linear, Attio.
  **Automação:** Zapier (6000+ apps), Make, n8n, webhooks.
  **Embed (grátis):** Notion, WordPress, Webflow, Framer e qualquer
  no-code builder. Tipos: Standard (inline), Popup (modal), Full page.
  **API:** REST completa + MCP server + Claude Connector + ChatGPT app.
  **Pro (US$ 29/mês TOTAL, não per-user):** remove branding Tally,
  domínio customizado (subdomain.brand.com), code injection CSS/JS,
  partial submissions, team collab, Google Analytics, Meta Pixel.
  **Vantagem sobre Notion Forms:** conditional logic e payments são
  grátis no Tally (Notion Forms exige plano Business+ pra conditional
  logic e não tem payments). Quando o cliente usa Notion e precisa de
  conditional logic, Tally é o caminho mais barato.
  **Quando usar:** cliente precisa de formulário bonito com conditional
  logic, payments, integração nativa com Notion, ou quer embedar em
  site/Notion. Ideal para briefings, quizzes, lead gen com pagamento,
  formulários com lógica condicional complexa.
  **Quando evitar:** precisa só de pesquisa simples sem condicional
  (Google Forms basta) ou não vai usar nenhuma das features acima
  (Notion Forms nativo já resolve no ecossistema Notion). Tally não é
  site builder — para landing pages com copy/seções/hero, combine Tally
  com Notion-as-website ou Carrd/Framer free.
  **Diferencial:** grátis de verdade com features que Notion Forms só
  tem em plano pago; partner oficial Notion com integração nativa.
  (Web: tally.so. Integrações: tally.so/help/integrations. Sem self-host — SaaS.)
---
nome: Google Agenda
tag:
- Agenda
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
descricao_curta: Página de agendamento integrada
quando_usar:
- cliente já usa Google Agenda e quer um link de agendamento sem aprender ferramenta nova
- "configuração em 2 minutos (Criar > Agendamento de horários); lembretes automáticos por e-mail"
quando_nao:
- "precisa de múltiplos profissionais na mesma página, customização profunda de branding ou self-host (prefira Cal.com)"
---
- **[Agenda] Google Agenda (Agendamento de horários)** — Página de agendamento integrada
  ao Google Agenda. Nome oficial: "Agendamento de horários" (Criar > Agendamento de horários
  no Google Agenda). Grátis com conta Google.
---
nome: Tally
tag: [Formulário]
nivel: 1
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
  **O que faz:** link público de agendamento onde clientes escolhem horário e recebem
  confirmação automática. Lembrete automático por e-mail antes do horário. Integração
  nativa com Google Agenda.
  **Quando usar:** cliente já usa Google Agenda e quer um link de agendamento sem
  aprender ferramenta nova. configuração em 2 minutos: Google Agenda → "Criar" → "Agendamento de horários".
  **Diferencial:** zero configuração para quem já está no ecossistema Google. Premium:
  receber pagamentos (Stripe), páginas ilimitadas, lembretes por e-mail (Business Standard+).
  **Quando evitar:** precisa de múltiplos profissionais na mesma página, customização
  profunda de branding, ou self-host — prefira Cal.com.
  (Web: workspace.google.com/intl/pt-BR/resources/appointment-scheduling/. Grátis com conta Google.)
---
nome: Google Meet
tag:
- Vídeo
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: Relatório de presença exige Google Workspace Business Plus+ (ou Enterprise/Education Plus); transcrição/gravação em planos pagos
url: "https://meet.google.com"
descricao_curta: Videochamadas; relatório de presença só Business Plus+; transcrição/gravação em planos pagos
perfil_minimo: Iniciante
quando_usar:
- cliente já usa Google Workspace e precisa de videochamadas com gravação/transcrição (planos pagos com Gemini)
- relatório de presença para organizadores (Business Plus+ ou superior)
quando_nao:
- cliente não tem plano Workspace pago e precisa de transcrição grátis (prefira Tactiq ou TranscripTonic)
---
- **[Vídeo] Google Meet** — Videochamadas com transcrição, gravação e legendas integradas.
---
nome: Google Agenda
tag: [Agenda]
nivel: 1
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
  **O que faz:** plataforma de videochamadas do Google. Em planos premium inclui:
  transcrição automática da reunião (salva no Drive), gravação com captura do
  apresentador, breakout rooms, tradução de fala em tempo real, e "take notes
  for me" com Gemini. As transcrições são salvas automaticamente no Google
  Drive do organizador, na pasta "Google Meet".
  **Planos com Attendance Tracking (relatório de presença):** Workspace
  Essentials, Business **Plus** (não Standard/Starter), Enterprise Starter/
  Essentials/Standard/Plus, Education Plus, Teaching and Learning Upgrade.
  Demais Business/Standard e Workspace Individual **não** têm attendance
  tracking. Live stream reports: Enterprise Standard+ e Education Plus+.
  **Quando usar:** cliente já usa Google Workspace e precisa de gravação/transcrição de reuniões sem ferramenta extra. Para transcrição gratuita sem plano pago, use Tactiq ou TranscripTonic (Nível 1).
  **Diferencial:** integração nativa com Google Calendar, Drive e Gemini. Zero configuração para quem já está no ecossistema Google.
  **Quando evitar:** cliente não tem plano Google Workspace pago e precisa de transcrição — prefira Tactiq (plano free) ou TranscripTonic (grátis, open-source).
  (Web: meet.google.com. Transcrição/gravação: requer planos pagos com Gemini. Attendance tracking: Business Plus+, não Business Standard.)

---
nome: Tactiq
tag:
- Transcrição
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- cliente quer transcrição automática de reuniões sem precisar de plano Workspace pago.
- O plano Free cobre 10 transcrições/mês com 5 créditos de IA
- suficiente para uso individual leve.
descricao_curta: "Transcrição ao vivo e resumo com IA para Google Meet, Zoom e Teams"
quando_nao:
- cliente precisa de transcrição gratuita ilimitada sem resumo de IA (prefira TranscripTonic)
- volume alto acima de 10 transcrições/mês no plano free (avaliar Pro)
---
- **[Transcrição] Tactiq** — Transcrição ao vivo e resumo com IA para Google Meet, Zoom e Teams.
  **O que faz:** extensão Chrome que transcreve reuniões ao vivo, gera resumos com IA, identifica itens de ação e permite exportar/compartilhar. Suporta Google Meet, Zoom e Microsoft Teams. Integra-se com ferramentas via webhooks.
  **Quando usar:** cliente quer transcrição automática de reuniões sem precisar de plano Workspace pago. O plano Free cobre 10 transcrições/mês com 5 créditos de IA — suficiente para uso individual leve. Ideal para consultores que querem registro das calls com clientes.
  **Diferencial:** ao contrário da transcrição nativa do Google Meet (que exige plano pago), o Tactiq funciona no plano gratuito. Gera resumos e action items automaticamente.
  (Web: tactiq.io. Extensão Chrome. Planos: Free (10 transcrições/mês), Pro US$8/mês (ilimitado). Verificar preços atuais na web.)

---
nome: TranscripTonic
tag:
- Transcrição
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://github.com/vivek-nexus/transcriptonic"
perfil_minimo: Iniciante
descricao_curta: "Transcrição simples e gratuita do Google Meet, open-source"
quando_usar:
- "cliente quer transcrição gratuita sem limites, sem plano pago, sem conta e com privacidade (processamento local no navegador)"
quando_nao:
- "cliente precisa de resumo com IA, action items ou integração com produtividade (prefira Tactiq)"
---
- **[Transcrição] TranscripTonic** — Transcrição simples e gratuita do Google Meet, open-source.
---
nome: Google Meet
tag: [Vídeo]
nivel: 1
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
  **O que faz:** extensão Chrome open-source que captura as legendas do Google Meet e salva como arquivo de texto ao final da reunião. Processamento local (os dados não saem do navegador). Dois modos: automático (transcreve todas as reuniões) e manual (ativa por clique). Suporta webhooks para integração com outras ferramentas.
  **Quando usar:** cliente quer transcrição gratuita sem limites, sem plano pago, sem conta, e com privacidade (dados processados localmente). Ideal como alternativa simples ao Tactiq quando não precisa de resumo com IA.
  **Diferencial:** 100% gratuito, open-source (185+ stars no GitHub), processamento local (privacidade total), salva em .txt. configuração em 1 clique.
  **Quando evitar:** cliente precisa de resumo com IA, action items ou integração com ferramentas de produtividade — prefira Tactiq.
  **⚠️ Atenção legal:** diferente da transcrição nativa do Google Meet (que mostra aviso para todos), esta ferramenta não notifica os participantes. Por segurança jurídica — LGPD no Brasil, leis de all-party consent em 13 estados dos EUA — avise no início: "Só avisando que estou usando uma ferramenta pra transcrever automaticamente pra eu não perder nada — ok pra todo mundo?"
  (Chrome Web Store: TranscripTonic. GitHub: github.com/vivek-nexus/transcriptonic. Grátis, sem plano pago.)

---
nome: Cal.com
tag: [Agenda]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Plano Individual Free permite Cal Video sem limite de duração; gravação/transcrição exigem Teams+."
url: "https://cal.com"
descricao_curta: "Agendamento de reuniões open-source: link de booking que sincroniza com calendário, detecta fuso, lembretes, pagamento (Stripe) e vídeo (Zoom/Meet/Cal Video)."
perfil_minimo: Iniciante

tags_secundarios: [Base]
quando_usar:
  - "link de agendamento sem vai e volta de e-mails"
  - "pagamento (Stripe) no plano gratuito"
  - "branding/customização e múltiplos serviços/durações"
quando_nao:
  - "transcrição/gravação do Cal Video (Free não cobre — use Tactiq/TranscripTonic)"
  - "cliente já tem Google Agenda Booking Page suficiente"
complementa: [Google Agenda]
substitui: []
substituido_por: []
features:
  - "booking"
  - "sincroniza calendário"
  - "fuso automático"
  - "lembretes"
  - "Stripe"
  - "Zoom/Meet/Cal Video"
licenca: "MIT"
regiao: [Global]
---
- **[Agenda] Cal.com** — Agendamento de reuniões open-source.

  **O que faz expandido:** plano Individual Free permite reuniões Cal Video
  sem limite de duração, mas **não inclui gravação nem transcrição do Cal Video**.
  Esses recursos exigem plano Teams ou superior.

---
nome: TranscripTonic
tag: [Transcrição]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
---
nome: Cal.com
tag: [Agenda]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
plano_free: true
plano_free_limitacao: null
url: null
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
  **Quando evitar:** não recomende Cal.com Free como solução de gravação ou
  transcrição. Para Google Meet, prefira Tactiq Free ou TranscripTonic.

  **O que faz:** link de booking que sincroniza com calendário (Google,
  Outlook, Apple), detecta fuso, envia lembretes, suporta pagamentos
  (Stripe) e vídeo (Zoom, Google Meet, Cal Video). Alternativa open-source
  ao Calendly.
  **Quando usar:** cliente precisa de link de agendamento sem vai e volta
---
nome: Cal.com
tag: [Agenda]
nivel: 5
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
  de e-mails. Ideal para consultores, prestadores de serviços, times de
  vendas/suporte. Grátis para uso individual.
  **Diferencial:** código aberto (AGPLv3), plano free generoso (ilimitado),
  pode self-host (Nível 5) para controle total de dados.
   (Cloud: cal.com. Self-host: GitHub. Planos: Free ilimitado, Teams pago.)

---
nome: WhatsApp Business
tag: [Atendimento]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://whatsapp.com/business"
descricao_curta: "Versão gratuita do WhatsApp para empresas: Catálogo de produtos, Respostas Rápidas, Etiquetas/Listas e Estatísticas. Sem configuração técnico."
perfil_minimo: Iniciante
tags_secundarios: [Social]
quando_usar:
  - "cliente já usa WhatsApp pessoal pra atender e precisa organizar sem pagar nada"
  - "responder preços e horários repetidos (Respostas Rápidas eliminam a digitação)"
  - "mostrar Catálogo de produtos/serviços com fotos, preços e descrição"
quando_nao:
  - "múltiplos atendentes simultâneos ou automação com API (precisa WhatsApp Business API)"
  - "chatbot (API paga via integrador, R$ 99-199/mês)"
features:
  - "Catálogo"
  - "Respostas Rápidas"
  - "Etiquetas"
  - "Estatísticas"
  - "perfil comercial"
  - "grátis"
licenca: "Proprietary"
regiao: [BR, Global]
---
- **[Atendimento] WhatsApp Business** — Versão profissional do WhatsApp para pequenos negócios.
  **O que faz (cada feature, sem inventar nomes):**
  - **Catálogo** = vitrine de **PRODUTOS** (foto + descrição + preço + link), exibida no
    perfil comercial. NÃO é lista de links, NÃO é "catálogo de links", NÃO é "biblioteca
    de URLs". É um cardápio visual de itens vendáveis.
  - **Respostas Rápidas** = atalhos de TEXTO pré-escrito. Você digita `/boasvindas` no
    chat e o app cola a mensagem inteira (que pode incluir URLs dentro do texto). NÃO
    é um sistema de "atalhos de link" nem "links salvos" — é substituição de digitação.
    **Exclusiva do WhatsApp Business** — o WhatsApp comum/pessoal não tem esse recurso.
  - **Etiquetas** = tags coloridas em conversas (ex.: `novo-aluno`, `aguardando-pagamento`,
    `ativo`). Para organizar conversas, não para "categorizar clientes". (Nota: no app atual
    as etiquetas foram **renomeadas para Listas** — mesmo recurso, novo nome, porém só
    no WhatsApp Business a etiqueta/lista vira segmentação de cliente + mensagem de
    marketing.)
  - **Envio em massa (Lista de Transmissão)** = dispara a mesma mensagem a até 256
    contatos, cada um recebe em conversa privada (sem ver os outros), mas só recebe
    quem salvou o número. **Não é exclusiva do Business**: a lista de transmissão existe
    também no WhatsApp comum — pro caso de "avisar um grupo de alunos por classe"
    (disparo pontual), o comum resolve igual. A etiqueta/lista do Business só soma
    manter a segmentação persistente + envio com intenção de marketing (opt-in e
    políticas comerciais).
  - **Estatísticas** = contagens de mensagens enviadas/entregues/lidas.
  - **Perfil comercial** = nome do negócio, foto, horário de funcionamento, endereço,
    site, descrição — visíveis na busca.
  **Quando usar:** cliente já usa WhatsApp pessoal para atender clientes e precisa
  organizar sem pagar nada. Respostas Rápidas + Etiquetas cobrem 90% dos ganhos.
  Catálogo só faz sentido se houver SKUs vendáveis com foto (ex.: restaurante, loja,
  clínica) — não se aplica a venda de assinatura (que é uma recorrência, não produto).
  **Diferencial:** gratuito, sem configuração técnico. App mobile + versão web.
  **Quando evitar:** múltiplos atendentes simultâneos, automação via API, ou chatbot —
  aí precisa da WhatsApp Business API (plano pago, via integradores como Unnica ou
  Zavu, a partir de R$ 99-199/mês).
  (Web: whatsapp.com/business. Grátis. Catálogo disponível no app mobile.)

---
nome: Canva
tag:
- Design
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa criar conteúdo visual para redes sociais (posts, stories, vídeos curtos) e quer consistência de marca sem precisar de designer."
- Ideal para quem não tem habilidade de design mas quer resultados profissionais.
descricao_curta: Editor de design visual com foco em redes sociais
quando_nao:
- cliente precisa de edição profissional de fotos nível Photoshop (prefira Adobe Firefly ou Photoshop)
- precisa de texto perfeito dentro de imagens (prefira Ideogram)
---
- **[Design] Canva** — Editor de design visual com foco em redes sociais.
  **O que faz:** plataforma de design "tudo-em-um" para criar posts, stories,
  vídeos e materiais gráficos. No plano Pro (US$12-15/mês): Brand Kit (Kit de
  Marca) para até 100 marcas com paletas, fontes e logotipos salvos — toda
  criação usa os padrões da marca automaticamente. Magic Studio com geração
  de imagens por IA (texto→imagem), redimensionamento mágico (Magic Switch
  adapta um design para Instagram, LinkedIn, YouTube de uma vez), Magic Write
  para textos, e Magic Edit para edição com IA. Plano gratuito com acesso
  básico, sem Brand Kit completo.
  **Quando usar:** cliente precisa criar conteúdo visual para redes sociais
  (posts, stories, vídeos curtos) e quer consistência de marca sem precisar
  de designer. Ideal para quem não tem habilidade de design mas quer
  resultados profissionais.
  **Diferencial:** Brand Kit trava cores, fontes e logo em todos os designs
---
nome: Canva
tag: [Design]
nivel: 1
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
  — é a ferramenta mais acessível para consistência de marca por não-
  designers. Magic Switch economiza horas redimensionando um design para
  vários formatos.
  **Quando evitar:** cliente precisa de edição profissional de fotos (nível
  Photoshop) — prefira Adobe Firefly ou Photoshop. Precisa de imagens com
  texto perfeito — considere Ideogram.
  (Planos: Free limitado, Pro ~US$13/mês para 1 pessoa. Web: canva.com.)

---
nome: Microsoft Designer
tag: [Design]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
perfil_minimo: Iniciante
quando_usar:
- cliente já usa ecossistema Microsoft e quer criar conteúdo visual sem sair do ambiente
  Office.
- Ideal para quem precisa de algo mais simples que Canva mas com IA generativa.
quando_nao:
- cliente precisa de Brand Kit completo com consistência de marca
- prefira Canva Pro.
descricao_curta: Criação de designs com IA integrada ao
---
- **[Design] Microsoft Designer** — Criação de designs com IA integrada ao
  ecossistema Microsoft.
  **O que faz:** gera imagens (via DALL-E) e layouts a partir de prompts de
  texto. Focado em criação rápida de posts para redes sociais. Integrado ao
  Microsoft 365 (Word, PowerPoint). Interface limpa e simples.
  **Quando usar:** cliente já usa ecossistema Microsoft e quer criar conteúdo
  visual sem sair do ambiente Office. Ideal para quem precisa de algo mais
  simples que Canva mas com IA generativa.
  **Diferencial:** grátis com conta Microsoft (créditos diários de IA).
  Integração nativa com Word, PowerPoint e Teams.
  **Quando evitar:** cliente precisa de Brand Kit completo com consistência
  de marca — prefira Canva Pro.
  (Planos: Free com créditos de IA, Microsoft 365 com benefícios adicionais.
  Web: designer.microsoft.com.)
---
nome: Adobe Firefly
tag:
- Design
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://firefly.adobe.com"
descricao_curta: Modelos de IA generativa da Adobe integrados ao Photoshop/Illustrator — gera e edita imagens existentes
perfil_minimo: Iniciante
quando_usar:
- "cliente já usa Creative Cloud (Photoshop, Illustrator) e quer IA generativa dentro do fluxo profissional"
- "editar fotos existentes (expandir fundo, adicionar/remover objetos)"
quando_nao:
- cliente não tem familiaridade com Creative Cloud e quer algo simples (prefira Canva)
---
- **[Design] Adobe Firefly** — Família de modelos de IA generativa da Adobe.
  **O que faz:** geração de imagens (texto→imagem), preenchimento generativo
  (expandir/adicionar em fotos existentes), geração de vetores (Illustrator),
  efeitos de texto. Integração profunda com Photoshop, Illustrator e Express.
  **Quando usar:** cliente já usa Creative Cloud (Photoshop, Illustrator) e
  quer IA generativa dentro do fluxo profissional. Ideal para quem precisa
  de edição profissional com IA — não apenas criar posts, mas editar fotos
  existentes com precisão.
  **Diferencial:** ao contrário de Canva/Designer, o Firefly edita imagens
  existentes (expandir fundo, adicionar/remover objetos) — não só gera do
  zero. Integração com Photoshop é o diferencial para profissionais.
  **Quando evitar:** cliente não tem familiaridade com Creative Cloud e quer
  algo simples — prefira Canva.
  (Planos: Free limitado com créditos generativos mensais, Premium incluso
---
nome: Google AI Studio
tag:
- Design
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://aistudio.google.com"
descricao_curta: Interface do Google para o modelo Imagen (texto→imagem); acessível também via Gemini
perfil_minimo: Iniciante
quando_usar:
- cliente já usa ecossistema Google e quer gerar imagens com Imagen sem sair do Gemini
- testes rápidos e prototipagem
quando_nao:
- cliente precisa de Brand Kit ou consistência de marca (prefira Canva)
- precisa de edição profissional de fotos (prefira Adobe Firefly)
---
- **[Design] Google AI Studio (Imagen)** — Interface para testar modelos de
---
nome: Adobe Firefly
tag: [Design]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
  geração de imagem Imagen.
  **O que faz:** plataforma do Google para interagir com o modelo Imagen
  (geração de texto→imagem). Focado em desenvolvedores e experimentadores.
  Também acessível via Gemini ("Gere uma imagem de...").
  **Quando usar:** cliente já usa ecossistema Google e quer gerar imagens
  sem sair do Gemini. Ideal para testes rápidos e prototipagem.
  **Diferencial:** integração nativa com Gemini e Google Workspace. Pode
  gerar imagens dentro do chat do Gemini.
  **Quando evitar:** cliente precisa de Brand Kit ou consistência de marca
  — prefira Canva. Precisa de edição profissional — prefira Adobe Firefly.
  (Acesso via: gemini.google.com. AI Studio: aistudio.google.com.
  Grátis com limites. Sem self-host.)

---
nome: Google AI Studio
---
nome: Google AI Studio
tag: [Design]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
descricao_curta: (descrição não catalogada — atualize frontmatter)
perfil_minimo: Iniciante
---
tag: [Design]
nivel: 1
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
---
nome: Ideogram
tag:
- Design
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://ideogram.ai"
descricao_curta: "Gerador de imagens com texto coerente dentro da imagem (logotipos, pôsteres, cards)"
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa de imagens com texto legível — posts com frases, cards promocionais, logotipos, infográficos"
quando_nao:
- "cliente precisa de edição de fotos existentes ou consistência de marca (Brand Kit) — usar como complemento do Canva, não substituto"
---
- **[Design] Ideogram** — Gerador de imagens com texto coerente dentro da
  imagem.
  **O que faz:** geração de imagens por IA com ênfase em renderização de
  texto legível — logotipos, pôsteres, posts com texto, cards, infográficos.
  Reconhecido como o melhor gerador para texto dentro de imagens.
  **Quando usar:** cliente precisa de imagens com texto que seja realmente
  legível — posts de rede social com frases, cards promocionais, logotipos,
  infográficos. Complementa Canva quando o texto na imagem precisa ser
  perfeito.
  **Diferencial:** qualidade de texto em imagens muito superior a DALL-E,
  Imagen e Firefly. Ideal para criar a imagem base e refinar no Canva.
  **Quando evitar:** cliente precisa de edição de fotos existentes ou
  consistência de marca (Brand Kit) — prefira ferramentas especializadas.
  Ideal como complemento, não como substituto.
---
nome: Ideogram
tag: [Design]
nivel: 1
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
  (Planos: Free (imagens públicas, limite diário), Basic, Plus, Pro.
  Não é self-hostable. Web: ideogram.ai.)



**Regra Skills:** para QUALQUER recomendação deste nível, avalie se uma
**Skill / Custom GPT / Gem** pode tornar o processo mais determinístico.
Skills empacotam instruções, exemplos e workflows num assistente reutilizável.
Criar uma Skill leva de 5 a 15 minutos e não requer código — é o 80% das
soluções de automação com IA. Automacões com n8n/Windmill são para os 20%
restantes (quando a Skill precisaria de integração com sistemas externos).

**Dica de scripts em Skills:** sugira usar **scripts de código nas referências/ações**
da Skill para mais determinismo e economia de tokens. O código faz a lógica repetitiva;
o LLM só entra no que exige linguagem natural. Na `DICA_RAPIDA`, inclua como pedir
para a IA criar esse script: "Peça à IA: 'Crie um script [linguagem] que estrutura a
saída como [formato].'"

### DICA_RAPIDA — Nível 1

Prompt básico para copiar e colar + input necessário + como usar no dia a dia.
Pesquise docs oficiais para confirmar sintaxe.

Ex.: "Prompt: 'Resuma este e-mail em 3 tópicos e sugira resposta.' Cole o e-mail
no ChatGPT. Repetiu 3x na semana? Crie um Custom GPT com essa instrução."

**Assistentes configurados (Custom GPT / Skill / Gem) entram aqui também:**
se a tarefa se repete +3x/semana, um prompt salvo como assistente configurado
resolve na hora — configuração de 5–15 min, zero código. É o prompt que não precisa
ser reescrito toda vez.

**Regra para a LLM:** os links de referência (sureprompts.com, platform.claude.com
etc.) são para a LLM LER e APRENDER boas práticas. A dica para o cliente deve ser
em português, sem links em inglês. Use o padrão:
1. Leia o link de referência
2. Adapte para português
3. Gere instruções específicas para o cliente
4. Inclua o meta-prompt: "Peça ao próprio [ChatGPT/Claude/Gemini] para criar o assistente"

## Assistente configurado: a forma primária de automação com IA

**Regra:** assistentes configurados (Custom GPTs no ChatGPT, Skills no Claude,
Gems no Gemini) são a forma primária de tornar a IA mais determinística e
reutilizável — acima de n8n, Windmill ou outras ferramentas de automação.
Eles empacotam instruções, exemplos e workflows num assistente que o cliente
usa sem repetir contexto.

Para QUALQUER recomendação de IA que apareça mais de 1x/semana, avalie SE um
assistente configurado resolve antes de sugerir automação com workflow:
- **Quando preferir Skill:** cliente já usa a IA base (ChatGPT/Claude/Gemini), a tarefa envolve linguagem/raciocínio, o volume é baixo-médio (<20x/semana).
- **Quando subir para automação (n8n/Windmill):** a tarefa EXIGE integração com sistemas externos (API, webhook), volume alto (+20x/semana), ou a Skill precisaria ser chamada manualmente muitas vezes ao dia.

A Skill é o equivalente funcional de um workflow de automação para tarefas de linguagem — mas com configuração em minutos em vez de horas.

---
nome: Slack
tag: [Atendimento]
nivel: 1
custo_min: 0
custo_max: 8.75
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: 90 dias de histórico, integrações limitadas."
url: "https://slack.com"
descricao_curta: "Chat corporativo com canais e integrações"
perfil_minimo: Iniciante
tags_secundarios: [Dev]
quando_usar:
  - "equipe precisa ver leads e avisos quentes em tempo real (canais + notificações)"
  - "comunicação interna da equipe com integrações de CRM/automação"
quando_nao:
  - "cliente sem equipe (1 pessoa — WhatsApp/Gmail resolvem)"
  - "orçamento apertado (Pro US$ 8.75/usuário; free limita histórico a 90 dias)"
features:
  - "canais"
  - "integrações"
  - "notificações em tempo real"
  - "free 90 dias de histórico"
licenca: "Proprietary"
regiao: [Global]
---
- **[Atendimento] Slack** — Chat corporativo com canais. Free 90 dias. Pro US$ 8.75/usuário.

---
nome: Gmail
tag:
- Atendimento
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://mail.google.com"
descricao_curta: Email gratuito do Google
perfil_minimo: Iniciante
quando_usar:
- cliente precisa de e-mail gratuito com 15 GB e integração nativa com Calendar/Drive/Meet
quando_nao:
- cliente precisa de e-mail com domínio próprio profissional (prefira Google Workspace pago)
- precisa de atendimento multicanal centralizado (prefira Chatwoot/WhatsApp Business)
---
- **[Atendimento] Gmail** — Email Google, 15 GB grátis, integração Calendar/Drive/Meet.

---
nome: Google Sheets
tag:
- Base
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://sheets.google.com"
descricao_curta: Planilha online gratuita do Google; embed no Notion é read-only — sem sync bidirecional nativo (use middleware n8n/Activepieces self-hosted)
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa de planilha online gratuita e compartilhada, com fórmulas e scripts via Apps Script"
- "controle simples de dados (clientes, agenda, estoque leve)"
quando_nao:
- "volume alto de dados ou queries relacionais complexas (prefira Airtable, Baserow ou Postgres)"
---
- **[Base] Google Sheets** — Planilha Google, fórmulas, scripts via Apps Script.

---
nome: GitHub Projects
tag: [Dev, Base]
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://github.com/features/issues"
descricao_curta: "Planejamento e gestão de projetos integrados a repositórios, issues e PRs no GitHub."
perfil_minimo: Iniciante
quando_usar:
- time de desenvolvimento de software ou produto que já utiliza o GitHub para repositórios
  e issues.
- Ideal para centralizar o backlog, sprints e acompanhamento de entregas no mesmo
  ambiente onde o código é produzido, sem duplicar tarefas em SaaS externos.
quando_nao:
- times puramente não-técnicos que não utilizam o GitHub e preferem interfaces mais
  generalistas de wiki/docs (prefira Notion ou Trello), ou para processos de negócios
  que exigem aprovações complexas e formulários encadeados (prefira Pipefy).
---
- **[Dev] GitHub Projects** — Planejamento e gestão de projetos integrados a repositórios, issues e PRs no GitHub.
  **O que faz:** ferramenta nativa de planejamento e acompanhamento de projetos no GitHub. Oferece visões flexíveis em Tabela (estilo planilha), Quadro (Kanban) e Roadmap (Gantt/linha do tempo), com campos personalizados (status, iterações/sprints, datas, prioridade), automações internas de estado e gráficos de progresso (burndown/burnup) vinculados diretamente a issues e pull requests.
  **Quando usar:** time de desenvolvimento de software ou produto que já utiliza o GitHub para repositórios e issues. Ideal para centralizar o backlog, sprints e acompanhamento de entregas no mesmo ambiente onde o código é produzido, sem duplicar tarefas em SaaS externos.
  **Diferencial:** integração nativa com o fluxo Git (PRs, commits, issues). Permite automações nativas como mover cards para "Done" ou fechar issues ao mesclar um PR, sem necessidade de ferramentas de integração de terceiros (Zapier/n8n). Incluso gratuitamente no GitHub (Free, Team e Enterprise).
  **Quando evitar:** times puramente não-técnicos que não utilizam o GitHub e preferem interfaces mais generalistas de wiki/docs (prefira Notion ou Trello), ou para processos de negócios que exigem aprovações complexas e formulários encadeados (prefira Pipefy).

---
nome: Zoom
tag:
- Vídeo
nivel: 1
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Reuniões até 40 min; todos os relatórios (participantes, polling, cloud recording) exigem Pro+"
url: "https://zoom.us"
descricao_curta: "Videochamadas; relatórios (participantes, polling, cloud recording) e API exigem Pro+"
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa de relatório de presença estruturado (participantes, tempo) e topo para pagar Zoom Pro (US$ ~15/mês) ou já paga"
quando_nao:
- cliente usa só o plano free e não pretende pagar — sem relatório de participantes (prefira Google Meet + anotação manual ou Workspace pago)
---
- **[Vídeo] Zoom** — Videochamadas; relatórios de participantes, polling e cloud recording exigem Pro+.
  **O que faz:** videochamadas com até 100 participantes no free (40 min).
  No plano Basic (Free) **não há relatórios** — Daily, Active Hosts,
  Upcoming Events, Meeting (registration + polling), Cloud Recording,
  Remote Support e Contact Center exigem upgrade Pro+. O
  **Participants Usage Report** (CSV em Reports > Usage, Pro+) inclui
  nome, e-mail, join time, leave time e duração total de cada participante.
  API "past meeting participants" e webhooks de presença também exigem
  conta paga. Pro+ também libera: breakout rooms, cloud recording (1 GB
  incluso) e transcription nativa (substitui Tactiq/Otter).
  **Quando usar:** cliente precisa de relatório de presença estruturado
  depois dos encontros e topo para pagar Zoom Pro (US$ ~15/mês) ou já paga.
  **Quando evitar:** cliente usa só o plano free e não pretende pagar —
  sem relatório de participantes; prefira Google Meet + anotação manual ou
  Google Workspace pago (que tem relatório de presença).
  (Web: zoom.us. Relatórios: requer Pro/Business/Enterprise/Education/API.)


---
nome: Carrd
tag:
- Site
nivel: 1
custo_min: 0
custo_max: 49
moeda: USD
periodo: ano
plano_free: true
plano_free_limitacao: "Free até 3 sites (subdomain Carrd, com selo 'Made with Carrd'); Pro Lite US$ 9/ano = sem branding + URL .crd.co (SEM custom domain); Pro Standard US$ 19/ano = custom domain + embeds (HTML/JS/iframe); Pro Plus US$ 49/ano = Custom Forms Advanced (Zapier/Make/n8n/Airtable/JS direto)"
url: "https://carrd.co"
descricao_curta: Site de uma página (landing) sem código; custom domain só no Pro Standard US$ 19/ano (Pro Lite NÃO tem); Carrd não oferece domínio — você conecta um que já registrou (Registro.br/Porkbun)
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa de uma página simples (apresentação, inscrição, link-in-bio) sem manutenção, com domínio próprio barato (Pro Standard US$ 19/ano + domínio registrado à parte ~R$ 40-80/ano)"
- sem blog/área logada
quando_nao:
- "precisa de blog, múltiplas páginas com estrutura, área logada ou painel (prefira Lovable ou Pages CMS)"
- cliente já usa Notion Plus+ — considere Notion Sites + custom domain
---
- **[CMS] Carrd** — Site de uma página (landing) sem código.
  **O que faz:** cria páginas únicas responsivas (landing, link-in-bio,
  página de comunidade) em minutos, sem programação. Free até 3 sites
  (com subdomain `*.carrd.co` e selo "Made with Carrd"). Não é um CMS
  completo — é para sites de poucas seções.
  **Tiers Pro (todos anuais, sem billing mensal):**
  - **Pro Lite US$ 9/ano** — sem branding + URL sem marca `.crd.co` + 3
    sites. ⚠️ **SEM custom domain** (doc oficial: para quem "não usa"
    custom domains).
  - **Pro Standard US$ 19/ano** — **+ custom domain** (conecta domínio
    que você JÁ registrou; o Carrd não oferece domínio, só conecta) +
    embeds de HTML/JS/iframe (Stripe, PayPal, Gumroad, Typeform, Tally,
    Google Forms, etc.) + 10 sites. **Tier mais útil na maioria dos
    casos** — pra forms avançados, embede Tally/Typeform/Google Forms
    em vez de pagar Pro Plus.
  - **Pro Plus US$ 49/ano** — + Custom Forms Advanced com integração
    direta (Zapier, Make, n8n, Airtable, JS custom) + 25 sites. Só
    vale a pena se o cliente precisa de form com submit próprio sem
    depender de embed externo.
  **⚠️ Domínio próprio = registrar à parte + Pro Standard:** o Carrd NÃO
  vende domínio — doc oficial: "The custom domain must be registered
  before you can connect it". O cliente registra o domínio num registrar
  (Registro.br ~R$ 40-60/ano, Porkbun, Namecheap) e conecta no Carrd
  (Pro Standard US$ 19/ano). Custo total real: ~R$ 8/mês Carrd + ~R$ 5/mês
  domínio.
  **Quando usar:** cliente precisa de uma página simples (apresentação,
  inscrição, link-in-bio) sem manutenção, com domínio próprio barato
  (Pro Standard US$ 19/ano + domínio registrado à parte) e sem precisar
  de blog/área logada.
  **Quando evitar:** precisa de blog, múltiplas páginas com estrutura,
  área logada ou painel — prefira Lovable (nível 2) ou Pages CMS. Para
  forms com submit próprio nativo e lógica complexa sem pagar Pro Plus,
  considere embed de Tally (grátis) ou Typeform em Pro Standard.
  **Nota:** se o cliente **já usa Notion (Plus+)**, considere **Notion
  Sites + custom domain add-on (US$ 8/mês = US$ 96/ano)** em vez de
  Carrd Pro Standard. Custa mais (US$ 96 vs US$ 19/ano), mas mantém
  o ecossistema Notion unificado e libera multi-site ilimitado. Vale
  pela consolidação, não pelo preço. Para cliente que **não** tem
  Notion, Carrd Pro Standard a US$ 19/ano é imbatível.
  (Web: carrd.co. Tiers: carrd.co/docs/pro/plans.)

---
nome: HubSpot CRM
tag:
- Sales
tags_secundarios: [Atendimento, Automação]
nivel: 1
custo_min: 0
custo_max: 20
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Grátis até 2 usuários; Starter a partir de US$ 7/seat/mês (anual) ou US$ 20 (mensal)"
url: https://www.hubspot.com/products/crm
perfil_minimo: Iniciante
quando_usar:
- organizar leads num funil e não perder follow-up na planilha
- registrar contatos, negócios e tarefas de follow-up num CRM gratuito
- centralizar formulário, e-mail e WhatsApp com histórico do lead
descricao_curta: CRM gratuito para até 2 usuários, com funil de vendas, tarefas e histórico de contato
quando_nao:
- time grande com sequências complexas e automação avançada (prefira Brevo ou n8n + CRM pago)
- cliente já tem CRM consolidado e não quer migrar
---
- **[Sales] HubSpot CRM** — CRM gratuito para até 2 usuários, com funil de vendas,
  tarefas e histórico de contato.
  **O que faz:** registra contatos, negócios e tarefas num funil visual; cada
  lead carrega histórico de e-mail, formulário e conversa, com lembrete de
  follow-up. O plano Free cobre o essencial para 1–2 pessoas; Starter acrescenta
  automação simples e mais usuários.
  **Quando usar:** a dor é "lead esfria porque ninguém lembra de responder" ou
  "os leads estão numa planilha". É a resposta iniciante para follow-up de
  leads — antes de cogitar automação (n8n) ou CRM pago.
  (Planos: Free até 2 usuários; Starter a partir de US$ 7/seat/mês no anual.)

---
nome: Brevo
tag:
- Sales
tags_secundarios: [Marketing, Automação]
nivel: 1
custo_min: 0
custo_max: 9
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Grátis: 300 e-mails/dia (até 9.000/mês); Starter a partir de US$ 9/mês (5.000 envios)"
url: https://www.brevo.com/
perfil_minimo: Iniciante
quando_usar:
- nutrir leads por e-mail com sequência simples de follow-up
- enviar e-mail marketing e acompanhar abertura/clique sem contratar consultoria
- juntar contatos e automação de e-mail num lugar só, com plano gratuito
descricao_curta: E-mail marketing e automação de follow-up com plano gratuito de até 9.000 envios/mês
quando_nao:
- precisa de funil de vendas completo com negócios e tarefas (prefira HubSpot CRM)
- volume alto de WhatsApp e atendimento em tempo real (prefira Chatwoot)
---
- **[Sales] Brevo** — E-mail marketing e automação de follow-up com plano gratuito
  de até 9.000 envios/mês.
  **O que faz:** guarda contatos, dispara campanhas e sequências automáticas de
  e-mail, e mostra abertura/clique. O Free cobre 300 envios/dia; Starter amplia
  volume e remove a marca.
  **Quando usar:** a dor é "os leads esfriam depois do primeiro contato" e o
  canal é e-mail. Para follow-up por WhatsApp, prefira WhatsApp Business; para
  funil com tarefas, HubSpot CRM.
  (Planos: Free 9.000 e-mails/mês; Starter a partir de US$ 9/mês.)
