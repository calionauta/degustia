# Conceitos fundamentais: Projects, Personas e Skills

> Leia SEMPRE antes do Passo 2. Esses 3 conceitos resolvem ~80% das dores
> de usuários de IA no dia a dia. Eles são a BASE de qualquer recomendação,
> acima de ferramentas específicas.

## Visão geral

| Conceito | Problema que resolve | O que é |
|----------|---------------------|---------|
| **Projects** | Fragmentação — IA responde e esquece | Espaço fechado com contexto cumulativo: regras, arquivos, memória entre chats |
| **Personas** | Inconsistência — toda vez precisa repetir "quem é você" | Assistente independente com instruções fixas, comportamento e conhecimento dedicados |
| **Skills** | Limitação funcional — IA só texto, não age | Micro-automação acionável por comando (`/`, `@`) que executa tarefas padronizadas |

**Regra de ouro:** antes de recomendar QUALQUER ferramenta, pergunte:
1. *"O cliente precisa de um espaço dedicado com contexto persistente?"* → **Projects**
2. *"O cliente precisa de um especialista que sempre se comporte do mesmo jeito?"* → **Personas**
3. *"O cliente precisa de uma ação rápida e repetível sem configurar fluxo?"* → **Skills**

---

## 1. Projects (contexto cumulativo)

Projects são espaços de trabalho onde você define regras, faz upload de arquivos
e abre múltiplos chats que compartilham o mesmo contexto. A IA não esquece o que
foi discutido em conversas vizinhas.

### ChatGPT — Projects
- **Disponível em:** todos os planos (Free, Plus, Pro, Team)
- **Limites (2026):** projetos ilimitados; **Free: 5 arquivos/projeto**; Go/Plus: 25; Edu/Pro/Business/Enterprise: 40 (máx. 10 uploads simultâneos). Fonte: help.openai.com (acessado jul/2026)
- **Regra de curadoria:** para manter tom/estilo de escrita com contexto persistente, o Projects GRATUITO vem antes do Custom GPT (que exige plano pago para criação). Projects é a escolha padrão para usuário free.
- **O que permite:** criar um projeto com instruções personalizadas, arquivos
  (PDFs, planilhas, docs, imagens) e integrar com Deep Research (pesquisa
  profunda na web) e Canvas (edição colaborativa)
- **Memória:** chats dentro do projeto compartilham contexto. O que a IA
  aprendeu numa conversa está disponível nas outras do mesmo projeto
- **Quando usar:** cliente está escrevendo um livro, prestando consultoria
  de meses para um cliente, desenvolvendo um software longo, ou qualquer
  trabalho que exija contexto contínuo entre sessões
- **Casos de uso:** documentação de projeto, pesquisa de mercado contínua,
  desenvolvimento de produto com múltiplos entregáveis

### Claude — Projects
- **Disponível em:** planos Pro e Team
- **O que permite:** projetos com instruções sistêmicas, Knowledge Base
  (upload de PDFs, códigos, docs como referência fixa), e Artifacts
  (janelas que renderizam código, diagramas e documentos em tempo real)
- **Diferencial:** foi o pioneiro no formato projects + artifacts.
  Suporta múltiplos chats paralelos sob a mesma diretriz, ideal para
  projetos de código e documentação técnica densa
- **Quando usar:** cliente precisa analisar documentos longos com contexto
  do negócio (contratos, relatórios, bases de código), ou quer um ambiente
  onde a IA mantenha o contexto do projeto entre sessões
- **Casos de uso:** desenvolvimento de software, análise jurídica, consultoria
  estratégica, pesquisa acadêmica

### Gemini — Notebooks (antigo NotebookLM) + Gems + Drive
- **Notebooks (Gemini Notebook):** é o equivalente funcional a Projects no
  ecossistema Google (antigo NotebookLM — rebatizado para Gemini Notebook em
  jul/2026). Diferentemente do que o nome "Notebook" sugere, hoje os Notebooks
  são criados e gerenciados **dentro do próprio Gemini** — não precisa mais
  sair do chat. No painel lateral do Gemini, há um botão "Novo
  Notebook" que cria um espaço de trabalho completo: instruções personalizadas,
  upload de arquivos (PDFs, sites, vídeos do YouTube), e múltiplos chats
  compartilhando o mesmo contexto.
  **Fluxo unificado (2026):** abra o Gemini, clique em "Novo Notebook"
  na barra lateral, dê instruções e suba arquivos. Pronto — o Notebook funciona
  como um Projects do ChatGPT: você conversa dentro dele, os chats compartilham
  contexto, e a IA lembra do que foi discutido.
  **Rollout (jul/2026):** a novidade "notebooks no Gemini" começou com
  assinantes pagos (Google AI Ultra, Pro e Plus, na web) e expande para o plano
  gratuito nas semanas seguintes (fonte: blog.google, jul/2026). O app
  NotebookLM continua gratuito no plano Standard (100 notebooks, **50
  fontes/notebook**, 50 chats/dia) em **https://notebook.google.com** (novo
  endereço; antigo notebooklm.google.com redireciona). Os notebooks sincronizam
  entre as duas interfaces — crie em qualquer lugar, use no outro.
- **Integração com NotebookLM:** os Notebooks criados no Gemini aparecem
  automaticamente no NotebookLM e vice-versa. A diferença é que o NotebookLM
  tem ferramentas de saída mais ricas (podcast, vídeo, slides), enquanto o
  Gemini foca na conversação e contexto entre chats.
- **Gems + Google Drive:** você pode criar uma Gem com instruções fixas e
  referenciar pastas inteiras do Drive como contexto. Não é um "Project"
  com vários chats, mas um espaço de trabalho integrado ao Workspace
- **Disponível em:** Google One AI Premium (Gemini Notebook + Gemini Advanced) — e o **plano Standard gratuito** também cria notebooks no app NotebookLM: 100 notebooks, **50 fontes/notebook**, 50 chats/dia (fonte: support.google.com/gemininotebook, jul/2026). A URL atual é **https://notebook.google.com** (antigo notebooklm.google.com). A novidade "notebooks dentro do chat do Gemini" está em rollout (jul/2026): começou com planos pagos (Ultra/Pro/Plus) e expande para o gratuito. Para manter tom de escrita com grounding nas fontes, é alternativa gratuita ao Projects do ChatGPT — especialmente para clientes que já vivem no ecossistema Google.
- **Quando usar:** cliente vive dentro do ecossistema Google (Drive, Docs,
  Gmail) e quer contexto persistente sem sair do ambiente, ou quer analisar
  documentos profundamente com citações verificáveis
- **Casos de uso:** pesquisa de documentos do Drive, preparação de relatórios
  com fontes verificáveis, análise de materiais de clientes com citações
  literais das fontes

### Tabela comparativa — Projects

| Característica | ChatGPT Projects | Claude Projects | Gemini (Notebooks/Gems) |
|---------------|:----------------:|:---------------:|:------------------------:|
| Contexto entre chats | ✅ Sim | ✅ Sim | ✅ Sim (Notebooks) |
| Upload de arquivos | ✅ PDFs, imagens, docs | ✅ PDFs, código, docs | ✅ PDFs, sites, YouTube |
| Deep Research | ✅ Nativo | ❌ Não | ✅ Nativo (Gemini) |
| Artifacts (código/docs) | ✅ Canvas | ✅ Artifacts | ❌ Não |
| Preço mínimo | Free | Pro ~US$20/mês | One AI ~US$20/mês (Notebooks: Standard grátis) |

---

## 2. Personas Customizadas (agentes independentes)

Personas são assistentes especializados com instruções fixas, comportamento
definido e (em alguns casos) acesso a APIs externas. Cada conversa com uma
persona começa do zero (contexto reseta), mas o comportamento é sempre o mesmo.

### ChatGPT — Custom GPTs + AgentKit + Workspace Agents
- **Disponível em:** Plus, Pro, Team (criação) / Free (uso dos publicados)
- **Estratégia "1 mês e cancela" (válida):** criar o GPT exige 1 mês pago; após o cancelamento/downgrade o GPT continua utilizável, mas **não editável** e sem criar novos (fonte: help.openai.com, jul/2026). Documente essa limitação se sugerir o caminho.
- **Custom GPTs:** versão configurada do ChatGPT com instruções, arquivos de
  conhecimento e **Actions** (conexão com APIs externas — e-mail, CRM,
  sistemas da empresa, bancos de dados)
- **OpenAI AgentKit (evolução para times):** framework de desenvolvimento
  da OpenAI para criar agentes profissionais com workflows, ferramentas
  e conexão com canais (Slack, Discord via conectores). Inclui o **Agent
  Builder**, interface visual para montar workflows sem código. Para times
  e empresas que precisam de agentes multi-canal com orquestração complexa.
  Requer planos Team/Enterprise.
- **ChatGPT Workspace Agents:** agentes que rodam workflows em segundo plano
  no ecossistema ChatGPT Business/Enterprise — atuam em canais (Slack,
  ChatGPT) e acessam knowledge base corporativa. OpenAI planeja depreciar
  Custom GPTs para organizações em favor dos Workspace Agents.
- **GPT Store:** é possível publicar o GPT na loja pública da OpenAI ou
  compartilhar privadamente com a equipe.
- **Quando usar:** Custom GPT para assistente individual. AgentKit/Agent
  Builder para times que precisam de agentes multi-canal com automação
  complexa. Workspace Agents para IA integrada ao fluxo do time.
- **Diferencial:** Actions (APIs), AgentKit (framework dev) e GPT Store
  (loja pública) são exclusivos do ecossistema OpenAI.

### Gemini — Gems + Google Opal (Super Gems)
- **Disponível em:** plano gratuito do Gemini (limites menores) e Google One AI Premium (mais capacidade). Opal: grátis (Google Labs).
  (Fonte: support.google.com/gemini — tabela de limites mostra Gems disponível sem plano pago, jul/2026.)
- **Gem (Gems):** assistentes salvos com instruções fixas e (futuramente)
  conhecimento do Google Drive. Integração nativa com Gmail, Docs, Drive
  e Calendar — aparecem na barra lateral do Workspace
- **Google Opal (construtor de mini-apps):** ferramenta do Google Labs que
  se integra diretamente ao gerenciador de Gems. Enquanto as Gems definem
  "quem" o assistente é (persona, instruções, tom), o Opal define "o que"
  ele faz (lógica, passos, conexões). Juntos formam as **Super Gems**:
  Gems que não só conversam, mas executam fluxos multi-etapa — como
  analisar dados, gerar relatórios ou encadear prompts — tudo descrito
  em linguagem natural, sem código.
  **Diferencial do Opal:** tradutor de linguagem natural em lógica
  funcional. Cliente pode descrever "quero uma ferramenta que receba
  um texto de proposta, extraia os dados principais e monte um resumo
  com formatação" — o Opal monta o fluxo automaticamente.
  **Quando usar:** cliente quer criar ferramentas funcionais sem código
  e sem sair do ecossistema Google. Ideal para iniciantes que querem
  automação mas não têm capacidade técnica para n8n/Zapier.
- **Limitações das Gems:** não conectam APIs externas (sem Actions),
  não têm loja pública. Opal não substitui n8n para integrações complexas
  com APIs externas ou sistemas corporativos.
- **Gemini Managed Agents:** categoria de agentes gerenciados (Google
  API, pós Google I/O 2026) que simplificam implantação de agentes em
  produção. Integração nativa com Google Workspace (Gmail, Drive, Calendar)
  para RAG e ações — com segurança gerenciada. Para empresas que precisam
  de agentes em escala com governança.
- **Quando usar:** cliente vive no Google Workspace e quer assistentes
  especialistas que ajam dentro dos apps Google — ex.: "Assistente de
  E-mails" que analisa o Gmail, "Revisor de Documentos" que age no Docs.

### Claude — Projects privados + Artifacts + Claude Tag (simula Personas)
- **Disponível em:** planos Pro e Team (Tag requer Team/Enterprise)
- **Como funciona:** Claude não tem um conceito de "bot público" equivalente
  a Custom GPTs ou Gems. Para simular uma persona, cria-se um **Project
  privado** com instruções sistêmicas e arquivos de conhecimento.
  Para uso em equipe, o **Claude Tag** permite que o Claude aja como
  membro do time no Slack — pode ser @mencionado em canais, receber DMs
  e aprender com o histórico do canal. Funciona como alternativa aos
  ChatGPT Workspace Agents para quem usa Slack.
- **Claude-Powered Artifacts (alternativa ao Opal/Agent Builder):** enquanto
  Opal constrói fluxos visuais e Agent Builder monta workflows multi-canal,
  o Claude gera mini-aplicativos funcionais **diretamente no chat** via
  Artifacts. O cliente descreve em linguagem natural o que quer (ex.: "cria
  um dashboard de métricas de vendas", "uma calculadora de ROI", "um gerador
  de propostas") e o Claude escreve o código em tempo real numa janela
  lateral — o app já nasce funcional, interativo e pode ser usado imediatamente.
  **Diferencial:** não requer interface visual de builder — a conversa É o
  builder. O cliente ajusta e refina por texto, sem arrastar blocos ou
  configurar triggers. O resultado é um aplicativo real (HTML/JS/CSS,
  React, SVG, diagramas Mermaid) que roda dentro do chat ou pode ser
  exportado.
  **Quando usar:** cliente quer criar uma ferramenta rápida (dashboard,
  calculadora, organizador de dados) e prefere descrever em vez de
  configurar visualmente. Ideal para quem já usa Claude e quer o caminho
  mais curto entre ideia e app funcional.
- **Limitação:** não há Actions (APIs externas) nem loja — a persona só
  existe dentro do Project e não é compartilhável como um "bot". Artifacts
  são single-use por conversa (não persistem entre sessões como um Opal
  ou Agent Builder).

### Tabela comparativa — Personas

| Característica | Custom GPTs (ChatGPT) | Gems (Gemini) | Projects (Claude) |
|---------------|:---------------------:|:-------------:|:-----------------:|
| Instruções fixas | ✅ Sim | ✅ Sim | ✅ Sim (via Project) |
| Conhecimento (arquivos) | ✅ Upload | ✅ Google Drive | ✅ Upload (Knowledge Base) |
| Actions (APIs externas) | ✅ Sim | ❌ Não | ❌ Não |
| Loja pública | ✅ GPT Store | ❌ Não | ❌ Não |
| Preço mínimo | Plus ~US$20/mês | Grátis (limites) / One AI ~US$20/mês | Pro ~US$20/mês |

### Mini-apps: Opal vs Agent Builder vs Claude Artifacts

Três abordagens para criar ferramentas funcionais sem código:

| Abordagem | Ecossistema | Como funciona | Exemplo | Plano mínimo |
|-----------|-------------|--------------|---------|:-----------:|
| **Google Opal** | Gemini/Gems | Descreve em linguagem natural → Opal monta fluxo visual dentro da Gem | "Cria uma ferramenta que extrai dados de propostas" | Grátis |
| **OpenAI Agent Builder** | ChatGPT/AgentKit | Interface visual + conectores Slack/Discord para workflows multi-canal | "Um agente que tria tickets no Slack e responde no e-mail" | Team ~US$25/mês |
| **Claude Artifacts** | Claude/Projects | Descreve no chat → Claude gera código em tempo real no Artifact | "Cria um dashboard de métricas de vendas" | Pro ~US$20/mês |

---

## 3. Skills (micro-automação por comandos)

Skills são instruções empacotadas que se acionam no meio de uma conversa por
comando (`@` ou `/`). Diferente de Personas (que são chats separados), Skills
agem dentro do chat atual — é uma "função" que a IA executa sob demanda.

### ChatGPT — Skills (via @)
- **O que faz:** arquivos de instruções salvos que são acionados digitando
  `@` no meio de qualquer chat. A Skill ensina o ChatGPT a executar uma
  tarefa padronizada sem reescrever o prompt do zero
- **Casos de uso:** formatar texto num estilo específico, auditar um código
  rapidamente, gerar um relatório padronizado, traduzir mantendo tom de voz
- **Quando usar:** cliente está numa conversa longa e quer que a IA aplique
  uma formatação, análise ou transformação específica sem sair do chat

### Claude — Skills (SKILL.md, via /)
- **O que faz:** o formato SKILL.md (padrão Agent Skills da Anthropic) cria
  skills que rodam no chat do Claude, no **Claude Code** (terminal) e no
  **Claude Cowork** (agente desktop)
- **Ativação:** comandos de barra (`/`) no chat ou no terminal. A skill pode
  incluir scripts de código nas actions para lógica determinística
- **Diferencial:** é o formato mais avançado — suporta código executável,
  automação de terminal, e múltiplos runtimes (chat, code, desktop)
- **Casos de uso:** desenvolvimento (build, test, deploy), automação de
  DevOps, processamento de dados, análise de código, geração de relatórios

### Gemini — Skills (Enterprise, via /)
- **O que faz:** disponível principalmente em planos Gemini Enterprise.
  Permite criar fluxos de automação padronizados para equipes, acionados
  por atalhos de barra (`/`) no navegador e nas ferramentas Workspace
- **Diferencial:** integração nativa com Google Workspace — as skills podem
  agir no Gmail, Docs, Calendar e Drive
- **Quando usar:** cliente é empresa com Gemini Enterprise e quer automações
  internas que a equipe toda use — ex.: "/relatorio-vendas" que busca dados
  do Sheets e monta um documento no Docs

### Skills no Chrome (Google)
- **Anunciado por:** Google (blog.google, 2026)
- **O que faz:** transforma prompts repetitivos do Gemini em "ferramentas de
  um clique" no navegador Chrome. Em vez de digitar a mesma instrução toda
  vez, você salva como uma Skill e aciona por comando `/` ou botão `+`
- **Casos de uso:**
  - *Saúde:* calcular nutrientes de receitas em páginas web
  - *Compras:* comparar especificações de produtos em várias abas abertas
  - *Produtividade:* escanear documentos longos em busca de informações
    específicas
- **Disponibilidade:** integrado ao Gemini no Chrome. Funciona em múltiplas
  abas simultaneamente

### Tabela comparativa — Skills

| Característica | ChatGPT (@skills) | Claude (SKILL.md) | Gemini Skills | Chrome Skills |
|---------------|:-----------------:|:-----------------:|:-------------:|:-------------:|
| Ativação | `@` no chat | `/` no chat/code/desktop | `/` no navegador e Workspace | `/` no Chrome |
| Código executável | ❌ | ✅ Sim (scripts) | ❌ | ❌ |
| Runtime | Chat apenas | Chat, terminal, desktop | Navegador, Workspace | Navegador |
| Automação multi-aba | ❌ | ❌ | ❌ | ✅ Sim |
| Preço mínimo | Plus ~US$20/mês | Pro ~US$20/mês | Enterprise | Grátis (c/ Gemini) |

---

## 4. 🔬 Plataformas experimentais: multica.ai e eigent.ai

> **Posicionamento: vanguarda tecnológica.** Estas plataformas são
> **experimentais (🔬 Fronteira)**, não recomendações principais.
> Exigem capacidade técnica Avançada ou time de tecnologia.
> Apenas para o relatório Encorpado, na alternativa 🔬.
> NUNCA no Sutil.

Para clientes com capacidade técnica Avançada que já dominam Projects,
Personas e Skills básicos, estas plataformas orquestram agentes em nível
superior:

### multica.ai — Agentes como membros da equipe 🔬
- **Posicionamento:** gestão de projetos para **equipes híbridas** (humanos + agentes de IA)
- **Projects:** essenciais na plataforma — gerenciam tarefas que agentes executam
- **Agents (Personas):** tratados como "membros da equipe". O usuário cria
  agentes atribuindo nome e escolhendo ferramentas de codificação
  (Claude Code, Gemini CLI, etc.)
- **Skills:** "compounding skills" — composição de habilidades para tarefas
  complexas. Agentes podem evoluir combinando capacidades
- **Integração com Slack:** cada agente pode ser conectado a um bot do Slack
  próprio. Membros do time podem enviar DM para o bot, @mencioná-lo em
  canais e digitar `/issue` para criar uma nova tarefa no Multica.
- **Quando usar:** time que já usa agentes de IA e quer gerenciá-los como
  força de trabalho formal — com projetos, métricas e delegação via Slack

### eigent.ai — Cowork Desktop multiagente 🔬
- **Posicionamento:** "Cowork Desktop" — força de trabalho multiagente que
  roda localmente no computador do usuário
- **Context (Projects):** o que o agente sabe sobre o contexto de trabalho
- **Agents (Personas):** multi-agente colaborando no desktop do usuário.
  Cada agente pode ter toolkits diferentes
- **Skills:** toolkits especializados (File Toolkit, Terminal Toolkit,
  Browser Toolkit) que dão aos agentes capacidade de agir diretamente
  no sistema operacional
- **Diferencial:** privacidade total (local), autonomia multi-etapas,
  opera abrindo apps, movendo arquivos, fazendo screenshots
- **Integrações com canais:** integração com Slack, Discord e Telegram
  está no roadmap da plataforma, ainda não disponível. Atualmente,
  a interação é via interface desktop e CLI.
- **Quando usar:** cliente quer automação de desktop com privacidade total
  — fluxos multi-etapa que envolvem navegador, arquivos e apps locais.
  Para integração com canais hoje, prefira Mercury Agent.

---

## Regra prática para a LLM

Antes de recomendar QUALQUER ferramenta específica (n8n, Zapier, PostHog,
etc.), avalie se os 3 conceitos fundamentais já foram considerados:

```
1. Cliente precisa de contexto persistente? 
   → Projects (ChatGPT, Claude, Notebooks)
   
2. Cliente precisa de comportamento especializado fixo? 
   → Personas (Custom GPT, Gem, Project privado)
   
3. Cliente precisa de ações rápidas sem sair do chat? 
   → Skills (@, SKILL.md, /comandos)
   
Se os 3 já foram considerados e ainda falta, aí sim desça para
ferramentas específicas no catálogo.
```

**Esses 3 conceitos, especialmente Skills, resolvem a maioria das dores
de automação do dia a dia** — repetição de prompts, inconsistência de tom,
falta de contexto entre sessões. Ferramentas externas (n8n, Zapier, CRMs)
são para os casos em que esses 3 não são suficientes.
