
**Investimento:** médio. Conecta sistemas com workflows visuais. A pessoa ou
um não-técnico consegue manter.

---
nome: Zapier
tag: [Automação]
nivel: 3
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: 100 tasks/mês (sem multi-step)"
url: "https://zapier.com"
descricao_curta: "Automação no-code entre apps (750+ integrações)"
perfil_minimo: Iniciante
quando_usar:
- cliente quer automatizar integrações simples sem ninguém técnico.
- Setup rápido, mas fica caro em escala.
quando_nao:
- volume alto de execuções
---
- **[Automação] Zapier** — Automatização no-code entre apps.
  **O que faz:** conecta 750+ apps com workflows visuais ("Zaps") sem
  escrever código. Dispara ações baseadas em eventos (e-mail, formulário,
  pagamento etc.).
  **Quando usar:** cliente quer automatizar integrações simples sem
  ninguém técnico. Setup rápido, mas fica caro em escala.
  **Quando evitar:** volume alto de execuções (planos pagos por task),
  ou quando há budget técnico para n8n/Windmill (mais baratos em escala).
  **Zapier vs n8n vs Activepieces (decisão rápida):** Zapier free = 100
  tasks/mês (sem multi-step). n8n cloud = SEM plano gratuito permanente
  (trial de 14 dias; Starter €20/mês anual); n8n self-hosted = grátis
  ilimitado. Activepieces cloud free = 1.000 créditos/mês (fluxos
  ilimitados, até 5 usuários) e self-host MIT ilimitado. Hostinger
  (hostinger.com/br/applications/n8n e
  hostinger.com/br/applications/activepieces) oferece instalação de 1
  clique a partir de R$ 30/mês, sem necessidade de Docker. Regra:
  volume < 100/mês e time não-técnico → Zapier. Volume maior, integrações
  com Zoom/Notion/Gumroad em sequência, ou orçamento sensível → n8n
  (self-host com 1 clique na Hostinger ou instalação automática na HostGator
  se não tiver servidor). KingHost também oferece n8n pré-configurado (a
  partir de R$ 53/mês), mas a configuração inicial é via SSH.
  Cliente sem servidor e sem orçamento para cloud pago → Activepieces
  (é o único dos três com cloud gratuito permanente). O relatório só cita
  Zapier se o volume do cliente for baixo; caso contrário cite n8n ou
  Activepieces como a opção de escala (com Zapier como alternativa simples).
---
nome: n8n
tag: [Automação]
nivel: 3
custo_min: 20
custo_max: 50
moeda: EUR
periodo: mes
plano_free: false
plano_free_limitacao: "Cloud NÃO tem plano gratuito permanente — só trial de 14 dias (1.000 execuções). Starter €20/mês anual (2.500 execuções; ≈R$ 130 com IOF quando o site exibe preço em BRL — cobrança oficial em EUR) até Pro €50/mês. A versão gratuita de verdade é a Community Edition auto-hospedada (N5)."
url: "https://n8n.io"
descricao_curta: "n8n — automação visual low-code com 400+ integrações e o maior ecossistema de templates. Cloud sem plano gratuito permanente (Starter €20/mês anual); a versão grátis é auto-hospedada."
perfil_minimo: Iniciante
tags_secundarios: [Dev]
quando_usar:
  - "automação multi-etapa onde quem configura não é técnico (canvas visual)"
  - "capturar leads de formulários/sites e gravar no CRM sem digitação manual"
  - "volume médio/alto de execuções (prefira sobre Zapier)"
  - "orçamento sensível com servidor disponível (self-host grátis ilimitado)"
  - "precisa do maior catálogo de templates prontos e de comunidade ativa"
quando_nao:
  - "cliente precisa também de painéis internos/dashboards (Windmill tem App Builder)"
  - "volume muito baixo e time não-técnico (Zapier resolve mais simples)"
  - "cliente não tem servidor e não quer pagar plano cloud (Activepieces tem cloud free — N3)"
features:
  - "workflows visuais"
  - "400+ integrações"
  - "nós de código JS/Python"
  - "templates"
  - "assistant IA em linguagem natural (1.600 créditos/mês no Starter)"
  - "self-host grátis (Community Edition)"
licenca: "Sustainable Use License"
regiao: [Global]
---
- **[Automação] n8n (cloud)** — Workflows visuais, fácil para não-técnicos.
  **O que faz:** editor visual de fluxos com 400+ integrações e nós de
  código (JS/Python). Canvas intuitivo com mapeamento visual de dados
  (arrastar inputs para outputs). Maior comunidade e ecossistema:
  milhares de templates prontos, vídeos no YouTube e tutoriais para
  quase qualquer SaaS popular. O Assistant (preview) monta e corrige o
  fluxo por linguagem natural, com créditos de IA inclusos por plano
  (1.600/mês no Starter, 9.600/mês no Pro; no self-host usa sua própria
  chave e não tem limite).
  **Planos:** o Cloud NÃO tem plano gratuito permanente — só trial de 14
  dias (1.000 execuções). O Starter sai €20/mês anual (2.500 execuções,
  ≈R$ 130 com IOF em IP BR) e o Pro €50/mês. O que é gratuito de
  verdade é a Community Edition auto-hospedada (Nível 5) — mesma
  interface, execuções ilimitadas.
---
  **Quando usar:** cliente precisa de automação multi-etapa e quem vai
  configurar não é técnico. A interface visual é a mais amigável
  para quem vem de Zapier ou Make. Prefira sobre Zapier quando o
  volume de execuções for médio/alto.
  **Diferencial:** muito mais templates e conteúdo educativo que
  Windmill e Activepieces. Canvas visual mais intuitivo. Comunidade maior.
  **Quando evitar:** cliente precisa não só de automação mas também de
  painéis internos (dashboards, admin panels) — Windmill tem App Builder
  nativo. Cliente não tem servidor e não quer pagar nada: Activepieces
  tem cloud gratuito de verdade (Nível 3).
---
nome: Activepieces
tag: [Automação]
nivel: 3
custo_min: 0
custo_max: 20
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Cloud Free US$ 0 para sempre, sem cartão: 1.000 créditos/mês (1 run = 1 crédito; passo de IA custa de 2 a 20 créditos), fluxos ilimitados, até 5 usuários, Chat to automation e MCP incluídos. Ao estourar a cota os fluxos seguem ligados e as execuções esperam a próxima reposição de créditos. Self-host Community Edition (MIT) ilimitado. Plus US$ 20/mês flat (10.000 créditos + BYO AI keys), Team US$ 200/mês."
url: "https://www.activepieces.com"
descricao_curta: "Activepieces — automação visual open-source (MIT) com 775 integrações, chat-to-automation e cloud grátis de 1.000 créditos/mês, com self-host ilimitado."
perfil_minimo: Iniciante
tags_secundarios: [Dev]
quando_usar:
  - "quer automação no-code com plano cloud gratuito permanente (a maioria dos concorrentes só oferece trial)"
  - "precisa do catálogo de integrações mais largo (775 peças)"
  - "quer montar o fluxo descrevendo em linguagem natural em vez de clicar nó por nó"
  - "quer poder migrar da cloud para o self-host sem trocar de ferramenta"
quando_nao:
  - "o n8n serve melhor (maior ecossistema de templates e comunidade) e o cliente aceita o Starter €20/mês"
  - "precisa de governança corporativa (SSO/SCIM, projetos, audit log) sem pagar plano Team/Ultimate"
  - "volume alto de execuções com IA pesada (a cota de créditos do plano free estoura rápido)"
  - "importar template pronto da comunidade é o critério principal (o n8n tem o maior ecossistema)"
complementa: []
substitui: []
substituido_por: []
features:
  - "775 integrações (6.759 ações)"
  - "chat-to-automation (linguagem natural)"
  - "cloud free 1.000 créditos/mês"
  - "self-host MIT ilimitado"
  - "1 clique via Hostinger"
  - "construtor de agentes de IA"
  - "MCP server com todas as peças"
  - "steps de código JS/Python"
licenca: "MIT"
regiao: [Global]
---
- **[Automação] Activepieces** — Automação visual open-source com cloud grátis.
  **O que faz:** plataforma de automação no-code open-source (MIT) com 775
  peças (6.759 ações) — mais integrações que o n8n — onde você arrasta
  gatilhos e ações no canvas, ou escreve passos em JS/Python quando o
  no-code não dá conta. Tem construtor de agentes de IA, Tables, um único
  MCP server que expõe todas as peças para Claude, Cursor ou qualquer
  cliente MCP, e steps de código.
  **Planos:** Cloud Free US$ 0 para sempre, sem cartão — 1.000 créditos/mês,
  fluxos ilimitados, até 5 usuários, com Chat to automation (você descreve
  o fluxo em linguagem natural e ele monta). Um run = 1 crédito, mas passo
  de IA custa de 2 (modelo rápido) a 20 (modelo frontier); ao estourar a
  cota os fluxos continuam ligados e as execuções esperam a próxima
  reposição de créditos. Plus US$ 20/mês flat (10.000 créditos + BYO AI
  keys), Team US$ 200/mês. Self-host Community Edition (MIT) é gratuito e
  ilimitado.
  **Quando usar:** cliente quer automação com plano cloud gratuito de
  verdade (o n8n cloud não tem), precisa do catálogo de integrações mais
  largo, ou quer montar o fluxo descrevendo em português em vez de clicar.
  **Diferencial:** único dos três com cloud grátis permanente + self-host
  no mesmo produto, 775 integrações (n8n tem 400+) e chat-to-automation já
  no plano gratuito. MIT, então o self-host não é "edição limitada".
  **Quando evitar:** governança corporativa (SSO/SCIM, projetos, audit log)
  é feature paga — precisa do plano Team/Ultimate. Volume alto com IA pesada
  estoura os 1.000 créditos do free. E se o critério for importar template
  pronto da comunidade, o n8n tem o maior ecossistema.
---
nome: Windmill
tag: [Automação]
nivel: 3
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Cloud com plano gratuito generoso."
url: "https://windmill.dev"
descricao_curta: "Automação com scripts (TS/Python/Go/Bash), workflows visuais e App Builder para painéis internos — cloud gratuita generosa."
perfil_minimo: Iniciante

tags_secundarios: [Dev, Base]
quando_usar:
  - "cliente precisa de automação E painéis internos (dashboards, admin panels)"
  - "time de engenharia que prefere GitOps e workflow as code"
  - "segurança de chaves é prioridade (secrets management nativo)"
quando_nao:
  - "quem configura não é técnico (n8n/Zapier são mais amigáveis)"
  - "volume alto sem orçamento de cloud — considere self-host (N5)"
complementa: []
substitui: []
substituido_por: []
features:
  - "scripts TS/Python/Go/Bash"
  - "workflow visual"
  - "workflow as code"
  - "App Builder"
  - "secrets"
  - "assistente de IA"
licenca: "Apache-2.0"
regiao: [Global]
---
- **[Automação] Windmill (cloud)** — Scripts + fluxos + UIs + segurança.
  **O que faz:** plataforma de automação com scripts (TS/Python/Go/Bash),
  workflows visuais (arrastar e soltar + opção "workflow as code" com
  versionamento Git completo), App Builder para criar painéis
  administrativos e dashboards internos — tudo nativo. Assistente de IA
  embutido que ajuda a criar scripts e workflows por descrição em
  linguagem natural. Gerenciamento de segredos como primitiva de
  primeira classe, com integração a Vault e AWS Secrets Manager.
  Versão cloud gratuita generosa.
  **Quando usar:** cliente precisa **também** de UIs internas (painéis,
  dashboards) além da automação — o App Builder do Windmill elimina
  a necessidade de ferramenta separada. Cliente tem time de engenharia
  que prefere GitOps e workflow as code. Segurança de chaves é
  prioridade. Prefira sobre n8n quando o perfil for mais técnico
---
nome: Windmill
tag: [Automação]
---
nome: Windmill
tag: [Automação]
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
  e a demanda incluir UI.
  **Diferencial:** App Builder nativo + IA assistente + secrets management
  avançado. Mais flexível que n8n, porém requer mais conhecimento.
  **Quando evitar:** quem vai configurar é não-técnico — n8n tem
  interface mais intuitiva e mais templates. Cliente precisa de
  automação rápida sem dashboards — n8n ou Zapier resolvem mais
  simples.
  **Alternativa self-host:** Nível 5.
---
nome: Chatwoot
tag:
- Atendimento
nivel: 3
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://chatwoot.com"
descricao_curta: "Central de atendimento multicanal open-source (e-mail, chat, WhatsApp, Instagram, Telegram, Messenger). Hostinger oferece template VPS com Chatwoot pré-instalado (1 clique)."
perfil_minimo: Iniciante
quando_usar:
- "cliente tem mensagens de cliente espalhadas em vários canais (e-mail, chat, WhatsApp, Instagram, Telegram, Messenger) e precisa organizar antes de automatizar"
- alternativa open-source a Intercom/Zendesk
quando_nao:
- cliente atende só pelo WhatsApp pessoal (WhatsApp Business grátis resolve)
- precisa de IA/chatbot automatizado (é camada posterior à organização de fluxo)
---
- **[Atendimento] Chatwoot** — Central de atendimento multicanal open-source.
  **O que faz:** unifica atendimento de e-mail, chat, WhatsApp, Instagram,
  Telegram e Facebook Messenger numa só interface. Open-source, cloud ou
  self-host. Hostinger oferece template VPS Ubuntu 24.04 com Chatwoot
  pré-instalado (acessa o hostname, preenche dados e usa — sem Docker manual).
  **Quando usar:** cliente tem mensagens de cliente espalhadas em vários
  canais e precisa organizar antes de automatizar. Alternativa open-source
  a Intercom/Zendesk. Não é IA — é organização de fluxo pré-automação.
  (Verificar plano cloud gratuito em chatwoot.com.)
---
nome: Google Workspace CLI (gws)
tag:
- Dev
nivel: 3
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: Gratuito. Requer OAuth2 com conta Google.
url: https://github.com/googleworkspace/cli
descricao_curta: CLI unificada para Drive, Gmail, Calendar, Sheets, Docs, Chat. 40+ agent skills inclusas.
perfil_minimo: Intermediario
quando_usar:
- time técnico que usa só Google Workspace e quer acesso direto via terminal ou agente — 40+ agent skills prontas, MCP nativo, sem servidor
quando_nao:
- precisa integrar APIs não-Google (prefira Executor.sh, único catálogo para Google + outros)
---
- **[Dev] Google Workspace CLI (gws)** — CLI oficial (não-Google) para todas as APIs do Workspace.
  **O que faz:** expõe Drive, Gmail, Calendar, Sheets, Docs, Chat e Admin
  como comandos de terminal. Comandos descobertos dinamicamente da
  Google Discovery Service — qualquer API nova aparece automaticamente.
  Saída JSON estruturada. 40+ agent skills inclusas (Claude Code,
  ChatGPT, Gemini, Cursor). MCP integrado.
  **Camada:** CLI/Agent Tool — expõe APIs do Google como comandos.
  **Instalação:** `npm install -g @googleworkspace/cli` (30k+ estrelas,
  Rust).
  **Quando usar:** só Google Workspace e quer acesso direto via
  terminal ou agente. 40+ skills prontas, MCP nativo, sem servidor.
  **Diferencial:** CLI nativa Google, 40+ skills, MCP integrado.
  Não requer Docker.
  **Relação com Executor.sh:** gws é só Google; Executor.sh é
  multi-provedor. Executor.sh pode chamar gws como uma tool dentro
  do catálogo dele. Se for Google-only, gws basta. Se for
  Google + outras APIs, Executor.sh centraliza.
  **Quando evitar:** precisa integrar APIs não-Google — prefira
  Executor.sh (único catálogo para Google + outros).

### DICA_RAPIDA — Nível 3

Template pronto / workflow de exemplo / configuração inicial em 2 passos.
Pesquise na web se há template oficial ou community workflow.

---
nome: Chatwoot
tag: [Atendimento]
nivel: 3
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
Ex.: "No n8n, importe este workflow: [link da web]. Conecte Gmail + Planilhas
e clique em 'Execute'."
