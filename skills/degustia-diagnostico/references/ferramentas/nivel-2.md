
**Investimento:** baixo. Configura uma vez (minutos), usa para sempre. Zero código.

---
nome: Claude API
tag:
- IA
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: false
plano_free_limitacao: Paga por uso de tokens (~US$ 3-15 por 1M).
url: "https://anthropic.com"
descricao_curta: API Claude pay-per-use
perfil_minimo: Avançado
quando_usar:
- "desenvolvedor quer integrar a API do Claude em produto ou fluxo próprio (pay-per-use, controle total)"
quando_nao:
- cliente não-técnico (prefira o app Claude/ChatGPT no Nível 1)
- precisa de custo fixo previsível (prefira plano de assinatura)
---
- **[IA] Claude API** — API Claude para integrações customizadas. Requer dev.

---
---
nome: Custom GPT
tag: [IA]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
perfil_minimo: Iniciante
quando_usar:
- 'cliente já usa ChatGPT e precisa de um assistente especializado num tema (ex.:
  suporte, drafting de propostas) sem repetir contexto toda vez.'
- Determinístico, reutilizável.
quando_nao:
- tarefa única ou volume alto (+20x/sem) que exige integração com sistemas externos
- aí prefira n8n/Windmill.
descricao_curta: Assistente sob medida com conhecimento fixo
---
- **[IA] Custom GPT (ChatGPT)** — Assistente sob medida com conhecimento fixo.
  **O que faz:** versão configurada do ChatGPT com instruções, arquivos de
  conhecimento e ações (APIs) que definem comportamento e escopo.
  **Quando usar:** cliente já usa ChatGPT e precisa de um assistente
  especializado num tema (ex.: suporte, drafting de propostas) sem
  repetir contexto toda vez. Determinístico, reutilizável.
  **Diferencial:** configuração em 10 min, não precisa de código. Aceita upload de
  PDFs, planilhas e docs como base de conhecimento. Pode conectar APIs via Actions.
  **Quando evitar:** tarefa única ou volume alto (+20x/sem) que exige integração
  com sistemas externos — aí prefira n8n/Windmill.
  **DICA_RAPIDA:** Crie em chat.openai.com/gpts/editor. Dê um nome claro
  ("Assistente de E-mails", "Analisador de Briefings"). Escreva instruções no
  formato: "Você é um assistente que [função]. Sempre [regra de comportamento].
  Formato de saída: [estrutura]." Suba 2-3 exemplos reais como conhecimento.
---
nome: Custom GPT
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
  Teste com um caso real antes de usar.
  
  **Como usar depois de criado:** o Custom GPT aparece no menu lateral esquerdo
  do ChatGPT, em "Meus GPTs". Clique nele para abrir uma conversa dedicada —
  ele já carrega as instruções e conhecimento automaticamente. Use como um chat
  normal, mas sem precisar repetir contexto toda vez. Para usar no celular, o
  GPT aparece na lista de conversas após criado pelo computador.
  
  **Meta-dica (para a LLM usar):** o link sureprompts.com/blog/chatgpt-custom-gpts-guide
  tem 10 templates de instrução em inglês — leia e adapte para o português,
  gerando instruções específicas para o cliente em português. Não passe o link
  para o cliente.
  
  **Para o cliente (instrução em português):** "Peça ao próprio ChatGPT:
  'Crie um Custom GPT para [sua tarefa]. Me dê o nome, as instruções completas
  (papel, regras, formato de saída) e sugestões de arquivos para colocar como
  conhecimento.' Ele gera tudo em português."
  
  (Status out/2026: criação de GPT novo já indisponível em contas pessoais
  Free/Go/Plus/Pro; corte Enterprise ~26/out/2026. Aposentadoria geral em
  11/dez/2026 — GPTs existentes seguem usáveis/editáveis até lá. Migração:
  My GPTs → Migrate to plugin (instruções viram skill, knowledge vira
  reference files, connected apps acompanham; custom actions, modelo,
  conversas e sharing NÃO migram — action exige rebuild via MCP/app.
  Plugin novo nasce privado. Para assistente novo, prefira criar direto
  como plugin/skill no workspace.)
---
nome: Claude Skill
tag: [IA]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
perfil_minimo: Iniciante
quando_usar:
- cliente já usa Claude e quer um processo repetível sem risco de alucinação de formato.
- Útil para extração estruturada, classificação, geração de relatórios no mesmo formato
  sempre.
quando_nao:
- tarefa que exige integração com APIs externas (prefira n8n/Windmill).
descricao_curta: Processo empacotado com instrução e formato
---
- **[IA] Claude Skill** — Processo empacotado com instrução e formato.
  **O que faz:** assistente configurado no Claude com instruções fixas,
  formato de saída definido e (opcional) scripts de código nas actions
  para lógica determinística.
  **Quando usar:** cliente já usa Claude e quer um processo repetível
  sem risco de alucinação de formato. Útil para extração estruturada,
  classificação, geração de relatórios no mesmo formato sempre.
  **Diferencial:** suporta scripts de código nas actions para validação
  e transformação — o LLM só entra no que exige linguagem natural.
  **Quando evitar:** tarefa que exige integração com APIs externas
  (prefira n8n/Windmill).
  **DICA_RAPIDA:** No Claude, diga em português: "Crie uma Skill para [tarefa].
  Inclua instruções passo a passo e formato de saída." O Claude entende o
  formato Skill nativamente e gera o SKILL.md completo com frontmatter.
---
nome: Claude Skill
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

  **Como usar depois de criado:** a Skill é carregada automaticamente pelo
  Claude quando a conversa se alinha com a descrição da Skill. Você não precisa
  ativar nada — é só começar a conversa normalmente. O Claude detecta quando
  a Skill é relevante e aplica as instruções. Também pode invocar manualmente
  pelo nome da Skill no chat.

  **Meta-dica (para a LLM usar):** platform.claude.com/docs/en/agents-and-tools/
  agent-skills/best-practices contém as diretrizes oficiais da Anthropic para
  criar Skills. Leia e adapte para o português. Não passe o link para o cliente.
  Também: claude.com/blog/complete-guide-to-building-skills-for-claude.

  **Para o cliente (instrução em português):** "Peça ao Claude: 'Crie uma Skill
  que [descreva a tarefa]. Me dê as instruções completas e o formato de saída.'
  Ele gera tudo em português e você só precisa salvar."
---
nome: Gem
tag: [IA]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
perfil_minimo: Iniciante
quando_usar:
- cliente vive no Google Workspace e quer um assistente persistente que entenda seu
  contexto de negócio.
- Determinístico, reutilizável.
quando_nao:
- cliente não usa Google Workspace como ferramenta principal
- prefira Custom GPT ou Claude Skill.
descricao_curta: Assistente salvo no ecossistema Google
---
- **[IA] Gem (Gemini)** — Assistente salvo no ecossistema Google.
  **O que faz:** versão configurada do Gemini com instruções fixas
  e arquivos de conhecimento. Integrado ao Google Workspace.
  **Quando usar:** cliente vive no Google Workspace e quer um assistente
  persistente que entenda seu contexto de negócio. Determinístico,
  reutilizável.
  **Diferencial:** integração nativa com Gmail, Drive, Docs — pode
  resumir e-mails e analisar arquivos sem upload manual.
  **Quando evitar:** cliente não usa Google Workspace como ferramenta
  principal — prefira Custom GPT ou Claude Skill.
  **DICA_RAPIDA:** Em gemini.google.com, clique em "Gems" → "Criar".
  Instrução em português: "Você é um assistente que [função]. Use o
  conhecimento anexado para responder. Formato: [estrutura]." Anexe
  arquivos do Drive com informações do negócio.
---
nome: Gem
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

  **Como usar depois de criado:** a Gem aparece no menu lateral esquerdo
  do Gemini, em "Gems". Clique nela para abrir uma conversa dedicada.
  Você também pode fixar a Gem no topo para acesso rápido.

  **Para o cliente (instrução em português):** "Peça ao Gemini: 'Crie
  uma Gem para [tarefa] com instruções e conhecimento.' Ele sugere a
  configuração em português."
---
nome: Google Opal
tag:
- IA
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
descricao_curta: Construtor visual de mini-apps dentro do Gemini
quando_usar:
- "cliente quer criar ferramentas funcionais (calculadoras, dashboards, geradores de relatório) sem escrever código e sem sair do ecossistema Google"
- "fluxos multi-etapa descritos em linguagem natural, integrados aos Gems do Gemini"
quando_nao:
- fluxos que exigem integrações com sistemas externos ou orquestração avançada (prefira n8n ou Windmill)
---
- **[IA] Google Opal** — Construtor visual de mini-apps dentro do Gemini.
  **O que faz:** ferramenta do Google Labs que transforma descrições em
  linguagem natural em aplicativos interativos e fluxos multi-etapa — sem
  código. Integra-se diretamente no gerenciador de Gems do Gemini,
  permitindo criar "Super Gems" que combinam o comportamento de uma Gem
  (instruções, persona) com a lógica de um mini-app Opal (passos, entradas,
  saídas, conexões).
  **Diferencial:** ao contrário de Custom GPTs (que só conversam) ou n8n
  (que precisa de configuração técnico), o Opal permite descrever em português
  o que você quer que o app faça e ele monta o fluxo — desde análises
  de dados até encadeamento de prompts e automações.
  **Quando usar:** cliente quer criar ferramentas funcionais (calculadoras,
  dashboards, geradores de relatório) sem escrever código e sem sair do
  ecossistema Google. Ideal para iniciantes que se beneficiariam de
---
nome: Google Opal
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
  automação mas não têm capacidade técnica para n8n/Zapier.
  **Quando evitar:** cliente precisa de integração com APIs externas ou
  sistemas corporativos — prefira n8n ou Workspace Agents. Cliente não
  usa Gemini/Gmail/Drive como ecossistema principal.
  (Disponível em mais de 160 países. Grátis. Integrado ao Gemini.
  Web: developers.google.com/opal.)
---
nome: Claude Cowork
tag:
- IA
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa de uma análise aprofundada de documentos longos com contexto do negócio, sem intervenção humana guiando o chat."
descricao_curta: Agente autônomo com contexto da empresa
quando_nao:
- cliente só precisa de análise simples de texto (prefira ChatGPT/Claude no Nível 1)
- precisa de acesso a ferramentas externas/sistemas (prefira agentes com gateway de tools)
---
- **[IA] Claude Cowork** — Agente autônomo com contexto da empresa.
  **O que faz:** agente que usa a knowledge base do Project como contexto
  (PDFs da empresa, docs, base de conhecimento). Autônomo para análise
  individual de contratos, pesquisas e documentos internos.
  **Quando usar:** cliente precisa de uma análise aprofundada de documentos
  longos com contexto do negócio, sem intervenção humana guiando o chat.
---
nome: Tarefas Agendadas (planos pagos)
tag: [IA]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Requer plano pago (ChatGPT Plus/Pro/Enterprise)."
url: "https://chat.openai.com"
descricao_curta: "Mesmo conceito das Tarefas Agendadas do N1 em planos pagos: maior frequência e scripts/actions nas Skills (ChatGPT Plus até 15 tarefas; Claude Code cron com scripts)."
perfil_minimo: Iniciante

tags_secundarios: [Automação, Dev]
quando_usar:
  - "recorrência mais frequente que o N1 suporta"
  - "scripts/actions nas Skills (ex.: Claude Code cron com scripts)"
quando_nao:
  - "cliente não tem plano pago"
  - "tarefas simples 1x/dia (o N1 resolve)"
complementa: []
substitui: []
substituido_por: []
features:
  - "maior frequência"
  - "scripts nas actions"
  - "Claude Code cron"
  - "ChatGPT Plus até 15 tarefas"
licenca: "Proprietary"
regiao: [Global]
---
- **[IA] Tarefas Agendadas (planos pagos)** — Mesmo conceito do Nível 1, disponível
  nos planos pagos. A diferença é que aqui pode ser configurada com maior
  frequência e com scripts/actions nas Skills. No ChatGPT Plus, até 15 tarefas
  simultâneas. No Claude Code, tarefas cron com scripts nas actions.
---
nome: Buffer
tag:
- Social
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- cliente quer simplicidade máxima
- "interface limpa, curva de aprendizado zero."
- "Ideal para freelancers e pequenos negócios que só precisam agendar, sem analytics complexos."
descricao_curta: Agendador de posts simples e intuitivo
quando_nao:
- "cliente precisa de analytics profundos, relatórios ou análise de concorrentes (prefira Metricool)"
- cliente precisa de preview visual do feed do Instagram (prefira Later)
---
- **[Social] Buffer** — Agendador de posts simples e intuitivo.
  **O que faz:** agendamento de posts para Instagram, LinkedIn, Facebook,
  TikTok, X/Twitter. Modelo pague-por-canal: US$ 5-6/canal/mês. Plano
  gratuito: 3 canais, 10 posts/canal.
  **Quando usar:** cliente quer simplicidade máxima — interface limpa,
  curva de aprendizado zero. Ideal para freelancers e pequenos negócios
  que só precisam agendar, sem analytics complexos.
  **Diferencial:** simplicidade. É o mais fácil de começar.
  **Quando evitar:** cliente precisa de analytics profundos, relatórios,
  análise de concorrentes — prefira Metricool.
  (Planos: Free (3 canais, 10 posts/canal/mês), pague-por-canal ~US$5-6/mês.
  Web: buffer.com.)
---
nome: Metricool
tag:
- Social
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://metricool.com"
descricao_curta: "Agendador com analytics avançado (concorrência, hashtags, horários ideais) e relatórios exportáveis"
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa entender o que funciona — analisar concorrência, descobrir melhor horário de postagem, gerar relatórios profissionais"
- agências que precisam de relatórios para clientes
quando_nao:
- cliente só quer agendar sem pensar em dados (Buffer é mais simples e barato)
---
- **[Social] Metricool** — Agendador com analytics e relatórios avançados.
  **O que faz:** agendamento para Instagram, LinkedIn, Facebook, X/Twitter,
  TikTok, YouTube, Pinterest. Analytics de perfil, concorrência, hashtags,
  horários ideais. Relatórios exportáveis. Plano gratuito generoso (1 marca,
  até 50 posts/mês, analytics básico).
  **Quando usar:** cliente precisa entender o que funciona — análisar
  concorrência, descobrir melhor horário de postagem, gerar relatórios
  profissionais. Ideal para pequenos negócios que querem crescer com
  dados e agências que precisam de relatórios para clientes.
  **Diferencial:** analytics é o melhor da categoria (comparável a
  ferramentas 3x mais caras). Plano gratuito muito generoso.
  **Quando evitar:** cliente só quer agendar sem pensar em dados —
  Buffer é mais simples e barato.
  (Planos: Free (1 marca, 20 posts/mês, analytics 30 dias; LinkedIn/Twitter exigem
  plano pago — verificado jul/2026), Starter ~€16/mês. Web: metricool.com.)
---
nome: Later
tag:
- Social
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: https://later.com
perfil_minimo: Iniciante
quando_usar:
- "cliente é criador de conteúdo visual (moda, lifestyle, fotografia, design) onde a estética do feed importa."
- O preview visual do grid do Instagram é o melhor do mercado.
descricao_curta: Agendador focado em conteúdo visual
quando_nao:
- cliente precisa de analytics profundos ou relatórios (prefira Metricool)
- cliente precisa de agendamento multi-rede com automação (prefira Buffer ou Postiz)
---
- **[Social] Later** — Agendador focado em conteúdo visual.
  **O que faz:** agendamento com preview visual do grid do Instagram,
  planejamento de feed, stories, Reels, TikTok, Pinterest, LinkedIn.
  Destaque para o planejamento visual do feed.
  **Quando usar:** cliente é criador de conteúdo visual (moda, lifestyle,
  fotografia, design) onde a estética do feed importa. O preview visual
  do grid do Instagram é o melhor do mercado.
  **Diferencial:** visual-first — único que mostra como o feed vai ficar
  antes de publicar.
  **Quando evitar:** cliente precisa de analytics profundos ou relatórios
  — prefira Metricool.
  (Planos: Starter ~US$18-25/mês (1 perfil de cada rede). Web: later.com.)
---
nome: Postiz
tag:
- Social
nivel: 2
custo_min: 0
custo_max: 99
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: https://postiz.com
perfil_minimo: Iniciante
descricao_curta: Agendador open-source com automação e IA
licenca: "AGPL-3.0"
quando_usar:
- "cliente tem capacidade técnica (ou contratou) e quer controle total — automações avançadas, dados no próprio servidor, sem custo de licença"
- agências que gerenciam múltiplos clientes e querem automação por API
quando_nao:
- cliente não tem capacidade técnica nem orçamento para manter servidor (prefira Buffer ou Metricool SaaS)
---
- **[Social] Postiz** — Agendador open-source com automação e IA.
  **O que faz:** agendamento com agentes de IA, automação RSS (importar
  posts automaticamente), webhooks, API completa. Self-host via Docker
  (grátis, AGPL-3.0) ou cloud paga.
  **Quando usar:** cliente tem capacidade técnica (ou contratou quem tem)
  e quer controle total — automações avançadas, dados no próprio servidor,
  sem custo de licença. Ideal para agências que gerenciam múltiplos
  clientes e querem automação por API.
  **Diferencial:** open-source (AGPL), self-host grátis, automação RSS,
  agentes de IA embutidos e servidor MCP + CLI + API em **todos** os planos
  (qualquer agente — Claude, ChatGPT — agenda por ele).
  **Quando evitar:** cliente não tem capacidade técnica nem orçamento
  para manter servidor — prefira Buffer ou Metricool (SaaS mais simples).
  (Cloud: postiz.com — Standard US$29/mês (5 canais), Team US$39 (10),
  Pro US$49 (30), Ultimate US$99 (100), posts ilimitados e 7 dias de teste.
  Self-host via Docker: github.com/gitroomhq/postiz-app. Grátis (AGPL-3.0).
  Verificar preços atuais na web.)
  Se a dor incluir **design** ou **inbox de comentários**, veja Postmill
  (N5) — é um fork do Postiz que cresceu para plataforma própria.
---
nome: Fedica
tag:
- Social
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: https://fedica.com
perfil_minimo: Iniciante
quando_usar:
- cliente quer agendar em múltiplas redes (incluindo federadas como Mastodon e Bluesky) com analytics de audiência integrado.
- "Ideal para quem precisa de dados sobre seguidores (quem são, onde estão, afinidades) além de agendamento."
descricao_curta: Agendador com analytics de audiência e redes federadas
quando_nao:
- cliente só precisa agendar nas redes principais sem analytics de audiência (prefira Buffer ou Typefully)
- precisa de analytics de concorrência (prefira Metricool)
---
- **[Social] Fedica** — Agendador com analytics de audiência e redes federadas.
  **O que faz:** plataforma de gerenciamento de redes sociais com
  publicação cross-platform (postar o mesmo conteúdo em várias redes
  ao mesmo tempo), agendamento inteligente com suporte a threads
  (Twitter/X e Bluesky), enquetes, biblioteca de mídia, e análise
  de audiência (mapas de seguidores, demografia, afinidade de marca,
  identificação de seguidores falsos). Suporta também Mastodon,
  Pixelfed, Threads, TikTok, LinkedIn e Pinterest.
  **Quando usar:** cliente quer agendar em múltiplas redes (incluindo
  federadas como Mastodon e Bluesky) com analytics de audiência
  integrado. Ideal para quem precisa de dados sobre seguidores (quem
  são, onde estão, afinidades) além de agendamento.
  **Diferencial:** plano gratuito bem generoso (até 10 contas, posts
  ilimitados, 10 posts agendados simultaneamente) sem cartão de crédito.
  Suporte nativo a redes federadas (Mastodon, Bluesky, Pixelfed) —
  diferencial em relação a Buffer e Metricool.
  Inclui analytics de audiência que só ferramentas mais caras oferecem.
  **Quando evitar:** cliente só quer agendar sem analytics — Buffer
  é mais simples e barato (pague-por-canal). Cliente precisa de
  self-host — prefira Postiz.
  (Planos: Free (10 contas, posts ilimitados), Publish ~US$10-15/mês,
  Grow ~US$19-29/mês, Research ~US$79-129/mês. Verificar preços
  atuais na web. Web: fedica.com.)
---
nome: Typefully
tag:
- Social
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: 1 conta conectada (múltiplas contas exigem plano pago)
url: https://typefully.com
perfil_minimo: Iniciante
quando_usar:
- "cliente quer publicar em X, LinkedIn, Threads e Bluesky com foco em escrita de qualidade e agendamento inteligente"
- sem precisar de muitas redes nem de analytics de audiência avançado.
descricao_curta: "Agendador de posts para X, LinkedIn, Threads, Bluesky e Mastodon"
quando_nao:
- "cliente precisa de muitas redes (TikTok, YouTube, Pinterest) ou analytics de concorrência (prefira Metricool)"
- cliente precisa de redes federadas e analytics de audiência (prefira Fedica)
---
- **[Social] Typefully** — Agendador de posts para X, LinkedIn, Threads, Bluesky e Mastodon.
  **O que faz:** editor de escrita limpo com assistente de IA treinado para
  conteúdo social, editor de threads, agendamento com sugestão dos melhores
  horários (best-time scheduling), calendário, analytics (impressões,
  engajamento, crescimento de seguidores, performance por post) e automações
  de engajamento (Auto-RT, Auto-DM, Auto-Plugs). API, Zapier e servidor MCP
  para agentes de IA.
  **Quando usar:** cliente quer publicar em X, LinkedIn, Threads e Bluesky
  com foco em escrita de qualidade e agendamento inteligente — sem precisar
  de muitas redes nem de analytics de audiência avançado.
  **Diferencial:** melhor experiência de escrita/threads da categoria, IA
  especializada em social, agendamento no melhor horário e free plan para
  começar.
  **Limitação free:** plano gratuito permite escrever e agendar com **1 conta
  conectada** — múltiplas contas exigem plano pago.
  **Quando evitar:** cliente precisa de muitas redes (Facebook, Instagram,
  TikTok, Pinterest) — Buffer, Metricool ou Fedica cobrem mais canais.
  Cliente precisa de analytics de audiência (mapas de seguidores,
  demografia) — Fedica é mais forte. Self-host — Postiz.
  (Planos: Free (1 conta conectada), Starter ~US$12.50/mês (anual) com
  múltiplas contas, agendamento ilimitado, IA e analytics avançado.
  Verificar preços atuais na web. Web: typefully.com.)
---
nome: PostHog
tag: [Analytics]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: 
perfil_minimo: Iniciante
quando_usar:
- cliente tem site ou app e quer entender como as pessoas usam
- não apenas quantas visitam.
- O session recording substitui "teste com usuário" para problemas óbvios de UX.
quando_nao:
- cliente só precisa de contador de visitas
- Google Analytics é mais simples e grátis.
descricao_curta: Plataforma all-in-one de analytics de produto com IA
---
- **[Analytics] PostHog** — Plataforma all-in-one de analytics de produto com IA.
  **O que faz:** product analytics (eventos, funis, retenção), session recording
  (gravação de tela de usuários reais), feature flags, A/B testing, surveys
  (enquetes nativas), e AI Assistant que analisa dados e sugere insights.
  Suporta autocapture (coleta automática de eventos sem código).
  **Quando usar:** cliente tem site ou app e quer entender como as pessoas usam
  — não apenas quantas visitam. O session recording substitui "teste com usuário"
  para problemas óbvios de UX. Surveys captam feedback sem ferramenta separada.
  **Diferencial:** free tier muito generoso (1M eventos, 5K session recordings,
  1.5K survey responses, 500 AI credits/mês). Open-source (MIT), self-host via
  Docker (não recomendado pelo fabricante para produção). Ideal tanto para sites
  pequenos (cloud free) quanto para times de produto (planos usage-based).
  **Quando evitar:** cliente só precisa de contador de visitas — Google Analytics
  é mais simples e grátis.
---
nome: OpenSEO
tag:
- SEO
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://openseo.so"
descricao_curta: "Plataforma de SEO open-source (alternativa a Ahrefs/Semrush): keywords, backlinks, rank tracking, visibilidade em IA"
perfil_minimo: Iniciante
quando_usar:
- "cliente tem site próprio e quer melhorar o SEO sem pagar assinaturas caras (Ahrefs: R$ 129+/mês)"
- cloud US$ 10/mês ou self-host Docker grátis (só paga a API de dados)
quando_nao:
- cliente não tem site ou não trabalha com SEO — não é ferramenta de produtividade geral
---
- **[SEO] OpenSEO** — Plataforma de SEO open-source (alternativa a Ahrefs/Semrush).
  **O que faz:** pesquisa de palavras-chave, análise de backlinks, rank tracking,
  auditoria de site, visibilidade em IA. Conecta-se com agentes de IA via MCP
  (Claude Code, Cursor, ChatGPT) para pesquisa automatizada de SEO.
  **Quando usar:** cliente tem site próprio e quer melhorar o SEO sem pagar
  assinaturas caras (Ahrefs: R$ 129+/mês). O plano cloud é US$ 10/mês com
  modelo pay-as-you-go. A versão self-host (Docker) é grátis — você só paga
  a API de dados (DataForSEO).
  **Diferencial:** open-source (6K+ stars, TypeScript), ativo (último push jul/2026),
  MCP nativo para agentes de IA, self-host via Docker ou Cloudflare.
  **Quando evitar:** cliente não tem site ou não trabalha com SEO — não é uma
  ferramenta de produtividade geral.
  (Cloud: openseo.so · US$ 10/mês. Self-host via Docker: github.com/every-app/open-seo.
  Requer chave DataForSEO para dados.)
---
nome: OpenSEO
tag: [SEO]
---
nome: OpenSEO
tag: [SEO]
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
nome: Airtable
tag: [Base]
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: "https://airtable.com"
descricao_curta: "Planilha-relacional como serviço (SaaS): base compartilhada com formulários, views (kanban, calendário, grid), automações e API REST. Ideal para CRM leve e dados estruturados."
perfil_minimo: Iniciante
tags_secundarios: [Dev]
quando_usar:
  - "organizar clientes sem complicar (CRM leve com view kanban, grid ou calendário)"
  - "base compartilhada com formulários e automações simples sem escrever código"
  - "dados estruturados que não cabem em planilha mas não justificam um banco de verdade"
quando_nao:
  - "volume acima de 100k registros (limitante do free/SaaS)"
  - "dados sensíveis que não podem sair do país (SaaS americano) — prefira NocoDB/Baserow self-host"
  - "orçamento apertado (planos pagos por membro)"
features:
  - "base relacional"
  - "views kanban/calendário/grid"
  - "formulários"
  - "automações"
  - "API REST"
  - "templates"
licenca: "Proprietary"
regiao: [Global]
---
- **[Base] Airtable** — Planilha-relacional como serviço (SaaS). Interface de
  planilha com banco de dados relacional por baixo. Ideal para CRM leve,
  gestão de projetos, inventário e dados estruturados que não cabem em planilha
  comum mas não justificam um banco de verdade.
  **Quando usar:** cliente precisa de base compartilhada com formulários,
  views (kanban, calendário, grid) e automações simples sem escrever código.
  **Automação:** builder visual robusto com condicionais, scripts JavaScript
  e integração com LLMs. Plano free: 100 execuções/mês. Planos pagos escalam
  o limite + lógica complexa e scripting.
  **Webhooks:** outgoing (enviar dados para sistemas externos) nativo.
  Incoming (receber dados de outras ferramentas como Cal.com): requer
  plano Pro/Enterprise ou usar n8n/Zapier como intermediário.
  **API REST:** completa e madura, disponível em todos os planos (limites
  de taxa variam).
---
  **Quando evitar:** volume acima de 100k registros (limitante), dados
  sensíveis que não podem sair do país (SaaS americano), orçamento apertado
  (planos pagos por membro). Alternativa: NocoDB (self-host, sem limites de
  registros) se cliente tem dados em banco SQL e capacidade técnica.
    (Planos: Free com 1k registros/base, Team ~US$20/mês por membro.)

---
nome: Pipefy
tag:
- Base
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa organizar pipeline de clientes e prospecção com automação embutida, mas sem depender de TI."
- "O configuração é rápido (minutos), a interface é visual, e os AI Agents já vêm prontos."
- Ideal para PMEs que querem sair de planilha para um CRM com IA sem complexidade.
descricao_curta: CRM e automação de processos no-code com IA nativa
quando_nao:
- cliente só precisa de lista simples de clientes em planilha (Google Sheets/Notion resolvem)
- CRM enterprise com automação de marketing (prefira HubSpot)
---
- **[Base] Pipefy** — CRM e automação de processos no-code com IA nativa.
  **O que faz:** plataforma de gestão de processos e CRM com pipelines visuais,
  automações no-code e AI Agents integrados (Lead Scoring, Copiloto de Vendas,
  Proposta Comercial, Coaching, Atividades). Centraliza vendas, atendimento e
  onboarding num fluxo só, com canais omnichannel (WhatsApp, e-mail, voz).
  **Quando usar:** cliente precisa organizar pipeline de clientes e prospecção
  com automação embutida, mas sem depender de TI. O configuração é rápido (minutos),
  a interface é visual, e os AI Agents já vêm prontos. Ideal para PMEs que
  querem sair de planilha para um CRM com IA sem complexidade.
  **Diferencial:** ao contrário de CRMs tradicionais (Salesforce, HubSpot), o
  Pipefy é no-code e os AI Agents são nativos — não precisa configurar
  integrações complexas para ter IA no funil. Tem iPaaS nativo para conectar
  com ERPs, BI e outras ferramentas.
  **Automação:** builder visual focado em mover cards entre etapas com lógica
---
nome: Pipefy
tag: [Base]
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
  condicional, SLAs e campos obrigatórios. Plano free: ~15 jobs de automação/
  mês. Planos Business/Enterprise escalam para milhares de jobs.
  **Webhooks:** incoming (receber dados de sistemas externos para criar cards)
  e outgoing (enviar dados quando card muda de fase). Suporta receber
  webhooks direto de ferramentas como Cal.com sem intermediário.
  **API:** GraphQL pública e poderosa para clientes.
  **Quando evitar:** cliente precisa de self-host obrigatório (dados sensíveis)
  ou tem requisitos muito específicos que um CRM de propósito geral não cobre.
  (Planos: Free com limites, Team pago. Sem self-host — SaaS apenas. Web: pipefy.com.
  Verificar plano gratuito atual na web.)

---
nome: Baserow
tag:
- Base
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
descricao_curta: "Base de dados open-source (MIT), PostgreSQL nativo,"
quando_usar:
- "cliente precisa de base de dados estruturada com múltiplas visualizações (grid, kanban, calendário) e controle total de dados (self-host MIT)"
- importar dados de Airtable/CSV/Excel sem lock-in
quando_nao:
- cliente não tem capacidade de operar servidor e prefere SaaS pronto (prefira Airtable)
- precisa só de planilha simples (Google Sheets resolve)
---
- **[Base] Baserow** — Base de dados open-source (MIT), PostgreSQL nativo,
  alternativa self-host ao Airtable. Interface de planilha com banco relacional,
  views (grid, kanban, calendário, timeline), formulários, pesquisas, construtor
  de aplicativos e automações visuais.
  **O que faz:** organiza dados estruturados em bases compartilhadas com múltiplas
  visualizações, permissões granulares, API REST completa e webhooks. Suporta
  importação de Airtable, CSV, Excel, JSON e XML.
  **Diferencial:** ao contrário de Airtable, é open-source (MIT) e pode ser
  self-hostado via Docker para controle total de dados — sem limites de linhas
  ou armazenamento na versão self-host. Tem construtor de aplicativos próprio
  (não apenas base de dados) e assistente de IA (Kuma) que monta a estrutura
  do zero por descrição em linguagem natural.
  **Automação:** builder visual próprio com nós de gatilho/ação. Plano free:
  2k créditos de automação/mês. Planos pagos (Premium, Advanced) escalam para
---
nome: Baserow
tag: [Base]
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
  milhões de créditos e adicionam scripts e conexões com modelos de IA.
  **Webhooks:** outgoing (enviar dados para ferramentas externas) disponível
  em todos os planos. Para receber webhooks de terceiros (ex.: Cal.com), usa
  n8n/Make como intermediário — Baserow não recebe webhooks diretamente.
  **API REST:** completa, gerada automaticamente para cada base. Disponível
  em todos os planos.
  **Kanban:** disponível nos planos Premium/Advanced e no self-host. O plano
  cloud gratuito inclui apenas views grid, form e gallery.
  **Casos de uso:** base de dados compartilhada, CRM leve, gestão de projetos,
  inventário, formulários de coleta — especialmente quando o cliente não quer
  depender de SaaS americano ou precisa de dados sensíveis sob controle.
  **Quando usar:** cliente precisa de base de dados visual tipo Airtable mas
  quer opção de self-host, ou tem dados sensíveis que não podem sair do país,
  ou quer evitar custo por usuário do Airtable.
  **Quando evitar:** cliente não tem capacidade técnica para self-host e o
  plano cloud gratuito (3k linhas/workspace) for insuficiente — prefira NocoDB
  (50k records no cloud free, self-host sem limites) se cliente tem banco SQL
  ou precisa de mais records sem pagar.
  (Cloud gratuita em baserow.io: 3k linhas, 2GB de armazenamento, 2k créditos
  de automação, 500 usuários externos, views grid/form/gallery. Premium
  ~US$10/user/mês. Kanban é Premium. Self-host via Docker: github.com/baserow/baserow.)

---
nome: NocoBase
tag:
- Base
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- "cliente precisa de CRM ou sistema de gestão self-host com flexibilidade total, tem capacidade técnica para Docker, ou quer dados sensíveis sob controle sem depender de SaaS."
- Ideal para quem quer o poder de um sistema customizado sem pagar por usuário.
descricao_curta: Plataforma no-code + IA open-source para construir sistemas de negócio sob medida
quando_nao:
- cliente não tem capacidade de operar Docker/self-host (prefira Airtable ou Pipefy SaaS)
- precisa só de base simples tipo planilha (Baserow é mais leve)
---
- **[Base] NocoBase** — Plataforma no-code + IA open-source para construir sistemas de negócio sob medida.
  **O que faz:** construtor visual de sistemas (CRM, ERP, gestão de projetos) com modelos de dados relacionais, workflows, permissões e AI Employees nativos. Auto-hospedável (Docker), sem lock-in, dados no seu servidor.
  **Diferencial:** ao contrário de Airtable/Pipefy (SaaS), é self-host e open-source (22k+ stars no GitHub, 110+ contribuidores, atualização mensal). Inclui 5 AI Employees pré-configurados (Lexi para relatórios, Orin para tarefas, etc.) que agem dentro do sistema. Suporta MCP, webhooks, API REST. Modular: use só Customer + Opportunity (CRM leve) ou o pacote completo com 7 módulos.
  **Automação:** Workflow Plugin próprio com construtor visual de automações. Suporta gatilhos (eventos), condicionais, loops e ações HTTP Request para falar com serviços externos. Extensível via plugins.
  **Webhooks:** incoming (Webhook Trigger - criar endpoints personalizados para receber dados de terceiros como Cal.com) e outgoing (HTTP Request nodes). Um dos melhores suportes a webhook entre as ferramentas [Base].
  **API:** robusta, baseada em plugins.
  **Quando usar:** cliente precisa de CRM ou sistema de gestão self-host com flexibilidade total, tem capacidade técnica para Docker, ou quer dados sensíveis sob controle sem depender de SaaS. Ideal para quem quer o poder de um sistema customizado sem pagar por usuário.
  **Quando evitar:** cliente não tem capacidade técnica nem orçamento para manter um servidor; prefira Pipefy ou planilha.
  (Self-host via Docker, grátis (AGPL-3.0). Cloud em nocobase.com. GitHub: github.com/nocobase/nocobase. Verificar plano cloud gratuito na web.)

---
nome: NocoDB
tag:
- Base
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
descricao_curta: Interface tipo Airtable para bancos SQL existentes
quando_usar:
- "cliente já tem banco SQL (MySQL, PostgreSQL, SQLite) e quer uma interface visual tipo planilha em cima sem migrar"
quando_nao:
- não tem banco existente e quer começar do zero (prefira Airtable ou Baserow)
- precisa de plataforma completa com IA e workflows (prefira NocoBase)
---
- **[Base] NocoDB** — Interface tipo Airtable para bancos SQL existentes.
  **O que faz:** conecta a qualquer banco MySQL, PostgreSQL ou SQLite e cria
  automaticamente uma interface visual tipo planilha (grid, kanban, formulários,
  galeria). Open-source (AGPL-3.0), self-host via Docker ou cloud gerenciada.
---
nome: NocoBase
tag: [Base]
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
  **Diferencial:** se o cliente JÁ TEM dados em banco SQL, o NocoDB transforma
  em interface visual sem migração — diferencial único frente a Airtable/Baserow
  que exigem criar a base do zero. Plano cloud gratuito: 50k records, 100k
  API calls/mês. Self-host sem limites arbitrários de registros (depende só
  do servidor).
  **Automação:** NÃO possui builder visual de automações. O foco do NocoDB é
  transformar banco SQL em API REST com interface visual. Para automações
  multi-etapa, a recomendação oficial é usar n8n, Zapier ou Make como
  orquestrador externo.
  **Webhooks:** outgoing (enviar notificações para sistemas externos quando
---
nome: NocoDB
tag: [Base]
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
  dados mudam) nativo e flexível na configuração do payload. Não recebe
  webhooks incoming — usa n8n como intermediário.
  **API:** REST + GraphQL geradas automaticamente para cada base. Disponível
  em todos os planos (open source).
  **Quando usar:** cliente tem dados em banco SQL e quer interface visual sem
  construir do zero, ou quer self-host com limite generoso de records mesmo
  na cloud.
  **Quando evitar:** cliente não-técnico sem banco SQL — prefira Airtable mais
  simples ou Baserow cloud (não precisa de banco prévio). Se precisa de
  automações visuais nativas, prefira Airtable ou Baserow.
  (Cloud: nocodb.com. Self-host: github.com/nocodb/nocodb. Grátis AGPL-3.0.)

---
nome: Pages CMS
tag:
- CMS
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: null
perfil_minimo: Iniciante
quando_usar:
- cliente tem site estático no GitHub e precisa que pessoas não-técnicas editem conteúdo sem aprender Git.
- A versão cloud (app.pagescms.org) é gratuita.
- Self-host via Docker para controle total.
descricao_curta: CMS open-source para sites estáticos no GitHub
quando_nao:
- cliente não usa GitHub ou não tem site estático (prefira Notion ou documento compartilhado)
---
- **[CMS] Pages CMS** — CMS open-source para sites estáticos no GitHub.
  **O que faz:** interface web para editar conteúdo e mídia diretamente no repositório
  GitHub. Sem banco de dados, sem API, sem backend extra. Configura-se com um único
  arquivo `.pages.yml` no repositório. Ideal para sites Jekyll, Hugo, Astro, Next.js, VuePress.
  **Quando usar:** cliente tem site estático no GitHub e precisa que pessoas não-técnicas
  editem conteúdo sem aprender Git. A versão cloud (app.pagescms.org) é gratuita.
  Self-host via Docker para controle total.
  **Diferencial:** 100% gratuito (MIT), 3.6K+ stars, configuração em 1 arquivo YAML.
  Ao contrário de Strapi/Contentful, não requer banco de dados — os arquivos vão direto
  para o GitHub.
  **Quando evitar:** cliente não usa GitHub ou não tem site estático — prefira Notion
  ou ferramentas de documento compartilhado.
  (Cloud: app.pagescms.org · Grátis. Self-host via Docker: github.com/pages-cms/pages-cms.)

---
nome: OpenKnowledge
tag:
- Wiki
nivel: 2
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: null
url: https://openknowledge.ai
perfil_minimo: Iniciante
quando_usar:
- cliente precisa de uma base de conhecimento compartilhada que agentes de IA possam consultar e atualizar
- "wiki viva, specs de engenharia ao lado do código, memória persistente entre sessões de IA."
- "Ideal quando o time já usa markdown ou quer sair de ferramentas proprietárias (Notion, Confluence) mantendo a experiência de wiki."
descricao_curta: Editor Markdown AI-native e base de conhecimento para humanos e agentes
quando_nao:
- time não-técnico que quer ferramenta visual pronta (prefira Notion)
- precisa de permissões corporativas complexas e aprovações (prefira Confluence)
---
- **[Wiki] OpenKnowledge** — Editor Markdown AI-native e base de conhecimento para humanos e agentes.
  Open source e local-first: roda na sua máquina, arquivos `.md` puros que
  você (e seus agentes) possuem. Notion-like na experiência, markdown por baixo.
  **O que faz:** editor rico (tabelas, imagens, código, diagramas, HTML
  embutível, templates) + base de conhecimento viva: docs, notas e skills em
  markdown mantidas em sincronia automática. Busca agêntica (embeddings +
  RAG hierárquico) para agentes acharem o conteúdo certo. Sync via git —
  histórico e ownership seus.
  **Quando usar:** cliente precisa de uma base de conhecimento compartilhada
  que agentes de IA possam consultar e atualizar — wiki viva, specs de
  engenharia ao lado do código, memória persistente entre sessões de IA.
  Ideal quando o time já usa markdown ou quer sair de ferramentas
  proprietárias (Notion, Confluence) mantendo a experiência de wiki.
  **Diferencial:** nativo para agentes — MCP embutido (Claude, Cursor,
  Codex) e Agent Skills: agentes sabem navegar, editar e crescer a base
  sem configuração. Diferente de Notion/Confluence, agentes co-escrevem
  nativamente. Local-first, open source e self-hostable.
  **Quando evitar:** cliente quer SaaS gerenciado sem tocar em infra —
  prefira Notion. Colaboração multi-usuário em tempo real ainda está
  em roadmap.
  (Open source, self-host. Web: openknowledge.ai.)

### DICA_RAPIDA — Nível 2

Instrução/configuração básica para criar a Skill + input que o cliente precisa
fornecer (texto, arquivos, exemplos). Pesquise docs oficiais.

Ex.: "Crie um Custom GPT com as instruções: 'Você é um assistente de vendas que
responde no tom da empresa.' Suba 3 e-mails de exemplo como referência. Teste
com um e-mail real."

---
nome: Wix
tag: [CMS, E-commerce]
nivel: 2
custo_min: 0
custo_max: 340
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Free com ads Wix no site + subdomain wixsite.com + 500 MB; sem e-commerce; planos pagos removem ads e liberam domínio + storage. BR: Matriz (Studio Basic) R$ 22/mês (cobrança anual) — 10 GB, 3 colaboradores, 1.500 itens CMS, domínio grátis 1º ano, SEM pagamentos"
url: https://www.wix.com
descricao_curta: "Site multi-página SMB completo com AI generator e e-commerce; BR a partir de R$ 22/mês (plano Matriz/Studio Basic, cobrança anual); lock-in total"
perfil_minimo: Iniciante
quando_usar:
- cliente SMB precisa de site institucional completo (multi-página), loja online,
  agenda/booking, ou múltiplos colaboradores.
- Quando cliente não é técnico e quer DIY com templates prontos.
quando_nao:
- landing simples de 1 página (Carrd é mais barato); precisa de código próprio ou
  app com lógica (Lovable/Pluma); não pode aceitar lock-in total (export Wix é impossível
- se o cliente pode precisar migrar, prefira Carrd ou Lovable).
---
- **[CMS] Wix** — construtor de sites SMB completo (multi-página, e-commerce,
  AI generator, team).
  **O que faz:** plataforma all-in-one de site building com editor visual drag-
  and-drop, AI generator de sites a partir de prompt, templates para SMB
  (restaurantes, portfólios, lojas, serviços), e-commerce integrado (pagamentos,
  inventory, multi-moeda no Business+), agenda/booking, marketing suite,
  email Wix, multi-colaborador (até 100 no Business Elite).
  **Preços NO BRASIL (localizados, página pt.wix.com):**
  - **Free** — site com ads Wix visíveis + subdomain `*.wixsite.com` + 500 MB.
    Honesto pra testar/prototipar.
  - **Matriz R$ 22/mês** (cobrança anual ≈ R$ 264/ano) — plano básico
    (Wix Studio Basic localizado): 10 GB de mídia, 3 colaboradores, 1.500
    itens de CMS, domínio grátis 1º ano. ⚠️ **NÃO aceita pagamentos**
    (Sites on this plan cannot accept payments) — pra vender, o checkout
    precisa ser externo (Kiwify/Stripe) ou subir de plano.
  - **Padrão/Standard ~R$ 32-37/mês** — aceita pagamentos, 50 GB, 5
    colaboradores, 4.000 itens CMS. **Mínimo pra e-commerce integrado.**
  **E-commerce (qual plano e quando faz sentido):** loja pequena/média
  (até ~100 SKUs, sem logística complexa) entra no **Padrão/Standard
  ~R$ 32-37/mês** (o Matriz NÃO processa pagamento; checkout externo
  Kiwify/Stripe só para link de compra). Faz sentido quando o cliente já
  quer o site institucional no Wix e adiciona a loja sem migrar. Para
  loja séria/escalável ou logística complexa, prefira Nuvemshop/Shopify.
  - **Elite R$ ~340/mês** — storage ilimitado, 10M itens CMS, 100
    colaboradores.
  **Internacional (para referência):** Light US$ 17/mês (sem e-commerce),
  Core US$ 29/mês (e-commerce básico), Business Elite US$ 159/mês.
  **Compensações vs alternativas:**
  - vs **Carrd Pro Standard ($19/ano ≈ R$ 8/mês)**: Carrd é muito mais
    barato e sem lock-in, mas Wix ganha em multi-página, e-commerce, team,
    templates prontos. Pra landing simples de 1 página, Carrd basta. Pra
    site institucional ou loja, Wix.
  - vs **Hostinger Criador de Sites (R$ 5,99/mês promo)**: Hostinger é
    mais barato na promoção, mas o Wix (R$ 22/mês) tem plano free,
    template muito mais rico e CMS real; na renovação os dois empatam
    (Wix R$ 22 vs Hostinger R$ 23,99).
  - vs **Lovable Pro ($25/mês)**: Lovable é AI-first e gera código
    exportável; Wix é mais templates + drag-and-drop. Pra MVP que vira
    app com lógica, Lovable. Pra site de negócio tradicional, Wix.
  - vs **Notion-as-website (free)**: Notion é free, mas Wix ganha em
    SEO, custom domain real, e-commerce, performance.
  - vs **Shopify ($29+/mês)**: Shopify é e-commerce puro (escala,
    logística, multi-canal); Wix cobre e-commerce básico pra SMB
    pequena. Pra loja com <100 SKUs e sem logística complexa, Wix
    Business basta. Pra loja séria (>100 SKUs, fulfillment), Shopify.
  - vs **Hostinger Criador de Sites (R$ 5,99/mês promo)**: Hostinger é
    significativamente mais barato (R$ 5,99/mês promo vs US$ 17/mês
    Light) e mais simples pra iniciante (AI builder, menos opções). Wix
    ganha em templates (2.000+ vs 300+), app market (800+ apps),
    e-commerce escalável (50k vs 1k produtos) e tem plano free (com
    ads). Hostinger não tem free permanente (trial 14 dias) e o preço
    promocional é com 48 meses adiantados (renovação ~4x maior).
    Reviews 2026 divergem: HostAdvice prefere Hostinger (custo +
    performance 4.3s vs 4.8s); Tech.co prefere Wix no geral (4.8 vs 4.1,
    features). Para SMB sem orçamento, Hostinger; para quem quer
    features/templates/apps, Wix. (Nota: o Hostinger Horizons — IA que
    gera código — é concorrente de Lovable/v0, não do Wix.)
  **Quando usar:** cliente SMB precisa de site institucional completo
  (multi-página), loja online, agenda/booking, ou múltiplos colaboradores.
  Quando cliente não é técnico e quer DIY com templates prontos.
  **Quando evitar:** landing simples de 1 página (Carrd é mais barato);
  precisa de código próprio ou app com lógica (Lovable/Pluma); não pode
  aceitar lock-in total (export Wix é impossível — se o cliente pode
  precisar migrar, prefira Carrd ou Lovable); orçamento apertado que
  não comporta US$ 17/mês (prefira Hostinger).
  **Diferencial:** AI generator funcional (Wix AI), templates para todo
  tipo de SMB, app market extenso (booking, marketing, chat).
  (Web: wix.com. Pricing: wix.com/plans. Lock-in: site não é exportável.)

---
nome: Hostinger (Criador de Sites)
tag: [CMS, E-commerce]
nivel: 2
custo_min: 6
custo_max: 65
moeda: BRL
periodo: mes
plano_free: false
plano_free_limitacao: "Sem plano free permanente (trial 14 dias). Promoção: 48 meses adiantados — Single R$ 5,99/mês (renova R$ 23,99), Premium R$ 10,99/mês (renova R$ 38,99), Business R$ 13,99/mês (renova R$ 64,99)"
url: "https://www.hostinger.com/br/criador-de-sites"
descricao_curta: "Criador de sites drag-and-drop com IA; NÃO é CMS (sem plugins); mais barato que Wix (R$ 5,99/mês promo 48 meses, renova ~4x mais); sem free; e-commerce até 1k produtos; irmão: Horizons (IA que gera código)"
perfil_minimo: Iniciante
quando_usar:
- cliente SMB brasileiro com orçamento apertado quer site institucional
  multi-página (ou loja pequena) sem código, mais barato que Wix.
- cliente iniciante que quer AI builder + drag-and-drop simples.
quando_nao:
- precisa de plano free permanente (Wix Free com ads existe; Hostinger só trial 14 dias)
- e-commerce sério/escalável (>1k produtos, fulfillment) — prefira Wix Business ou Shopify
- landing simples de 1 página (Carrd é muito mais barato, US$ 19/ano)
- precisa de app market extenso (Wix App Market, 800+ apps)
- precisa de CMS de verdade (plugins, flexibilidade de conteúdo — WordPress) ou app com
  lógica/código (Hostinger Horizons ou Lovable/v0, não este Website Builder)
---
- **[CMS] Hostinger (Criador de Sites / Website Builder)** — criador de
  sites drag-and-drop com IA da Hostinger (hospedagem + domínio + site
  num pacote). ⚠️ **NÃO é CMS:** a própria Hostinger recomenda WordPress
  para quem precisa de CMS flexível com plugins. Este é um site builder
  visual (lock-in do editor, sem plugins).
  **O que faz:** site builder all-in-one: AI builder (descreve o negócio e
  gera o site em ~1 min), editor drag-and-drop, 300+ templates, domínio
  grátis 1º ano (Premium+), SEO básico + assistente IA, e-mail marketing,
  e e-commerce (Business: até 1.000 produtos, 0% taxas de transação,
  100+ métodos de pagamento, Printful). Painel simples, hospedagem
  incluída (não é só o builder — você não paga hospedagem à parte).
  **⚠️ São DOIS produtos separados (não confundir):**
  - **Hostinger Website Builder** (ESTE) — editor **visual drag-and-drop,
    100% no-code**. Para portfólio, blog, site empresarial, landing,
    loja. A IA ajuda (gera o site a partir de descrição), mas o fluxo é
    visual/manual. Incluído com a maioria dos planos de hospedagem.
  - **Hostinger Horizons** (produto irmão, NÃO este) — **prompt-based:
    a IA gera CÓDIGO** para apps web (dashboards, CRMs, ferramentas
    interativas, portais). Editor = chat + editor de código. Concorrente
    direto de Lovable/v0. Planos próprios baseados em créditos de
    mensagens: Explorer US$ 6,99/mês, Starter US$ 13,99, Hobbyist
    US$ 39,99, Hustler US$ 79,99 (anual; + plano de hospedagem ativo
    para publicar). Se o cliente quer app com lógica, é Horizons — não
    este Website Builder.
  **Tiers (todos pagos, sem free permanente):**
  - **Single R$ 5,99/mês** (48 meses = R$ 287,52; renova R$ 23,99/mês) —
    1 site, 10 GB, 1 e-mail grátis 1 ano. Sem drag-and-drop completo
    (o drag-and-drop chega no Premium).
  - **Premium R$ 10,99/mês** (48 meses = R$ 527,52; renova R$ 38,99) —
    + drag-and-drop, domínio grátis 1 ano, 20 GB, SEO e marketing.
    **Tier mais popular para site institucional.**
  - **Business R$ 13,99/mês** (48 meses = R$ 671,52; renova R$ 64,99) —
    + 50 sites, 50 GB, e-commerce (1k produtos, 0% taxas, 100+ meios de
    pagamento), IA completa (texto, imagem, logo, SEO, blog).
  **E-commerce (qual plano e quando faz sentido):** loja pequena (até
  1.000 produtos, sem logística complexa) entra no **Business
  R$ 13,99/mês** (promo 48 meses; renova R$ 64,99). Faz sentido para
  orçamento mínimo com 0% de taxas de transação num pacote único
  (hospedagem + domínio + site + loja). Para loja séria/escalável,
  Wix Padrão, Nuvemshop ou Shopify.
  **⚠️ PEGADINHA — preço promocional 48 meses:** "R$ 5,99/mês" é com
  pagamento integral adiantado de 48 meses (~R$ 288 à vista/parcelado).
  A **renovação** depois é ~4x mais cara (Single R$ 23,99/mês ≈ US$ 4,80;
  Business R$ 64,99 ≈ US$ 13). Ainda assim, mesmo na renovação, o Single
  (R$ 23,99 ≈ US$ 4,80/mês) fica abaixo do Wix Light (US$ 17/mês).
  **⚠️ Sem free permanente:** só trial de 14 dias. Se o cliente precisa de
  R$ 0 agora, Notion Sites (grátis) ou Carrd Free são o caminho.
  **Compensações vs alternativas:**
  - vs **Wix (US$ 17/mês Light)**: Hostinger é ~14x mais barato na promoção
    (R$ 5,99 vs ~R$ 85/mês) e mais simples pra iniciante; Wix ganha em
    templates (2.000+ vs 300+), app market (800+ apps), e-commerce
    escalável (50k vs 1k produtos) e plano free com ads. Reviews 2026
    divergem (HostAdvice prefere Hostinger; Tech.co prefere Wix) — para
    SMB sem orçamento, Hostinger; para features, Wix.
  - vs **Carrd (US$ 19/ano)**: Carrd é muito mais barato para landing de 1
    página; Hostinger é para site multi-página + e-commerce.
  - vs **Notion Sites (free)**: Notion é grátis mas sem e-commerce real e
    com menos controle de SEO/design; Hostinger é mais completo.
  **Quando usar:** cliente SMB brasileiro com orçamento apertado quer site
  institucional multi-página (ou loja pequena) sem código, mais barato que
  Wix. Cliente iniciante que quer AI builder + drag-and-drop simples.
  **Quando evitar:** precisa de plano free permanente (só trial 14 dias);
  e-commerce sério/escalável (>1k produtos, fulfillment — Wix Business ou
  Shopify); landing de 1 página (Carrd); app market extenso (Wix).
  **Diferencial:** preço agressivo em BRL (foco Brasil), hospedagem
  incluída, AI builder rápido, 0% taxas de transação no e-commerce.
  (Web: hostinger.com/br/criador-de-sites. Pricing: hostinger.com/br/criador-de-sites#pricing
  — verificado ago/2026.)

---
nome: Shopify
tag: [CMS, E-commerce]
nivel: 2
custo_min: 1
custo_max: 2300
moeda: USD
periodo: mes
plano_free: false
plano_free_limitacao: "Sem free permanente; trial: 3 dias grátis depois US$ 1/mês por 3 meses; planos pagos Starter US$ 5, Basic US$ 29, Grow US$ 79, Advanced US$ 299, Plus US$ 2.300+"
url: https://www.shopify.com
descricao_curta: "E-commerce líder de mercado; trial barato (US$ 1/mês × 3 meses); Basic US$ 29/mês; sem free permanente"
perfil_minimo: Intermediário
quando_usar:
- cliente quer abrir/operar uma loja online séria (>50 SKUs, logística, multi-canal,
  abandono de carrinho).
- Quando e-commerce é o core do negócio.
- Quando o cliente precisa do ecossistema Shopify (apps, pagamentos integrados, fulfillment).
quando_nao:
- landing de 1 produto (Carrd + Tally/Stripe); site institucional com loja pequena
  (Wix); catálogo < 10 produtos sem logística complexa (Wix ou Notion-as-website bastam).
- loja BR SMB sem operação internacional (Nuvemshop entrega o mesmo por menos no BR)
- Cliente pode não querer pagar $29+/mês perpétuo
- e-commerce Shopify é investimento sério.
---
- **[CMS] Shopify** — plataforma líder de e-commerce para lojas online
  sérias (>50 SKUs, logística, multi-canal).
  **O que faz:** e-commerce completo com gestão de produtos, pagamentos
  (Shopify Payments), inventory, envio/logística (Shopify Shipping,
  integra com carriers), temas, multi-canal (online + Instagram + TikTok
  + ponto de venda físico), abandoned cart recovery, relatórios,
  multi-moeda (Advanced+). Ecossistema enorme de apps e integrações.
  **Tiers (todos mensais; anual tem desconto ~25%):**
  - **Starter US$ 5/mês** — só social selling (vender pelo Instagram/
    TikTok/messenger). Não é loja completa.
  - **Basic US$ 29/mês (anual)** — loja completa solo entrepreneur;
    até 2 contas de staff; card rates 2.9% + 30¢ USD; sem relatórios
    avançados.
  - **Grow US$ 79/mês (anual)** — + 5 staff + relatórios + shipping
    com desconto; tier com melhor custo-benefício para SMB crescendo.
  - **Advanced US$ 299/mês (anual)** — + 15 staff + relatórios
    avançados + calculated shipping rates + third-party calculated
    shipping.
  - **Plus US$ 2.300/mês+** — enterprise (B2B, alta volumetria,
    SLA dedicado).
  - **Trial:** 3 dias grátis, depois **US$ 1/mês por 3 meses** (trial
    barato, não free permanente).
  ⚠️ **BRASIL (ago/2026) — PEGADINHA de pagamento:** **Shopify Payments
  NÃO está disponível no Brasil** (blog oficial shopify.com/br). Ou
  seja: gateway de terceiros obrigatório (Mercado Pago, Pagar.me,
  EBANX) **+ taxa de transação da Shopify por cima**: 2% no Basic, 1%
  no Grow, 0,5% no Advanced. Custo real no BR: US$ 29/mês (≈ R$ 150)
  + taxas do gateway + 0,5-2%. Para loja BR SMB, **Nuvemshop** normalmente
  entrega o mesmo com menos custo e PIX/boleto/parcelamento nativos.
  **Compensações vs alternativas:**
  - vs **Wix Business ($39+/mês):** Wix é mais barato pra SMB com
    e-commerce básico (até ~100 SKUs), mais templates, multi-página
    genérica (não só e-commerce). Shopify ganha em escala, logística,
    multi-canal, apps de e-commerce, abandono de carrinho, taxas
    menores em volume alto.
  - vs **Nuvemshop (R$ 0-449/mês)**: Nuvemshop é a líder BR para SMB:
    preço em R$, PIX/boleto/parcelamento nativos, isenção com Nuvem
    Pago; Shopify cobra em US$ + gateway terceiro + taxa de transação
    (sem Shopify Payments no BR). Shopify ganha em ecossistema de apps
    e escala internacional.
  - vs **Yampi (grátis + 2,5%/pedido)**: Yampi é a escolha de quem roda
    tráfego pago (checkout que converte); Shopify é mais completo em
    logística/multi-canal.
  - vs **Carrd + Tally/Stripe:** Carrd+Tally cobre landing de 1
    produto com checkout (mas não é e-commerce real — sem inventory,
    sem logística). Shopify é overkill pra landing de 1 produto.
  **Quando usar:** cliente quer abrir/operar uma loja online séria
  (>50 SKUs, logística, multi-canal, abandono de carrinho). Quando
  e-commerce é o core do negócio. Quando o cliente precisa do
  ecossistema Shopify (apps, pagamentos integrados, fulfillment).
  **Quando evitar:** landing de 1 produto (Carrd + Tally/Stripe);
  site institucional com loja pequena (Wix); catálogo < 10 produtos
  sem logística complexa (Wix ou Notion-as-website bastam). Cliente
  pode não querer pagar $29+/mês perpétuo — e-commerce Shopify é
  investimento sério.
  **Diferencial:** ecossistema mais maduro do mercado; logística
  integrada; confiabilidade comprovada; comunidade enorme de devs
  Shopify (temas, apps, integrações).
  (Web: shopify.com. Pricing: shopify.com/pricing. Trial: 3 dias
  grátis depois US$ 1/mês × 3 meses.)

---
nome: Nuvemshop
tag: [E-commerce]
nivel: 2
custo_min: 0
custo_max: 449
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Começo (gratis) com Nuvem Pago isento de taxa; Essencial R$ 69/mes + 2% se o meio de pagamento nao for Nuvem Pago; planos ate R$ 449/mes"
url: https://www.nuvemshop.com.br
descricao_curta: "Lider BR de e-commerce SMB (180k lojas, 3x melhor ABComm): Comeco gratis, Essencial R$ 69/mes, isento com Nuvem Pago; PIX/boleto/parcelamento nativos"
perfil_minimo: Iniciante
quando_usar:
- cliente BR querendo loja virtual de verdade (catalogo, checkout, frete, nota fiscal) sem codigo; padrao-ouro nacional SMB
- quem quer preco em R$, PIX/boleto/parcelamento nativos e suporte humano em pt-br
quando_nao:
- 1 produto so (Carrd + Kiwify resolve)
- operacao internacional (Shopify); escala enterprise (VTEX)
- trafego pago pesado com checkout de performance (Yampi)
regiao: [BR]
---
- **[E-commerce] Nuvemshop** — líder brasileira de e-commerce para SMB
  (180 mil lojas ativas, eleita 3x melhor pela ABComm; líder da América
  Latina).
  **O que faz:** loja virtual completa sem código: catálogo, checkout com
  PIX/boleto/parcelamento nativos, frete, nota fiscal, cupons, integração
  com marketplaces e redes sociais. Pagamento próprio (Nuvem Pago) com
  isenção de taxa de transação.
  **Planos (ago/2026):** **Começo (grátis)** com Nuvem Pago isento de
  taxa; **Essencial R$ 69/mês** + 2% se o meio de pagamento não for o
  Nuvem Pago; planos até R$ 449/mês. Teste de 7 dias nos pagos.
  **Compensações vs alternativas:**
  - vs **Shopify (US$ 29+/mês)**: Nuvemshop cobra em R$, tem PIX/
    parcelamento nativos e isenção com Nuvem Pago; Shopify no BR paga
    gateway terceiro + taxa de transação por cima (sem Shopify
    Payments). Shopify ganha em apps e escala internacional.
  - vs **Yampi (grátis + 2,5%/pedido)**: Yampi é para quem roda tráfego
    pago (checkout que converte, mais flexível); Nuvemshop é mais
    completa e direta para loja de negócio tradicional.
  - vs **Cartpanda (R$ 4,99/mês + 2,5%)**: Cartpanda é mais barata e
    integra RD Station; Nuvemshop tem ecossistema maior, mais
    templates/apps e liderança de mercado.
  - vs **Loja Integrada (grátis)**: Loja Integrada tem plano gratuito
    real; Nuvemshop é mais polida e completa (frete, NF, apps).
  **Quando usar:** cliente BR querendo loja virtual de verdade sem
  código; padrão-ouro nacional para o perfil SMB da skill.
  **Quando evitar:** 1 produto (Carrd + Kiwify); operação internacional
  (Shopify); escala enterprise (VTEX); tráfego pago pesado (Yampi).
  (Web: nuvemshop.com.br/planos-e-precos. Preços verificados ago/2026 —
  confirmar ao vivo a cada relatório.)

---
nome: Loja Integrada
tag: [E-commerce]
nivel: 2
custo_min: 0
custo_max: 1999
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Plano gratuito real (paga so as taxas do meio de pagamento); pagos ate ~R$ 1.999/mes conforme visitas/recursos"
url: https://lojaintegrada.com.br
descricao_curta: "Plataforma BR do grupo Enjoei: plano gratuito real para comecar (R$ 0); pagos ate ~R$ 1.999/mes; menos polida que Nuvemshop mas confiavel e conhecida"
perfil_minimo: Iniciante
quando_usar:
- cliente quer comecar com R$ 0 real (plano gratuito) e testar antes de pagar
- orcamento apertado; porta de entrada classica do e-commerce BR
quando_nao:
- design/UX importa muito (Nuvemshop e mais polida)
- trafego pago e performance (Yampi)
- precisa de ecossistema grande de apps/templates (Nuvemshop)
regiao: [BR]
---
- **[E-commerce] Loja Integrada** — plataforma BR do grupo Enjoei,
  conhecida como porta de entrada clássica do e-commerce nacional.
  **O que faz:** loja virtual com catálogo, checkout, frete e cupons,
  em plano gratuito real. Planos pagos sobem conforme visitas/recursos
  (até ~R$ 1.999/mês).
  **Planos (ago/2026):** **gratuito real** (R$ 0; paga só as taxas do
  meio de pagamento) até ~R$ 1.999/mês. Ideal para validar antes de
  pagar.
  **Compensações vs alternativas:**
  - vs **Nuvemshop (R$ 0-449/mês)**: Nuvemshop é mais polida (frete, NF,
    apps) e tem o melhor plano gratuito do mercado segundo a própria
    Nuvemshop; Loja Integrada é uma alternativa confiável de entrada.
  - vs **Cartpanda (R$ 4,99/mês + 2,5%)**: Cartpanda cobra pouco mas
    não tem gratuito; Loja Integrada permite começar em R$ 0.
  **Quando usar:** começar com R$ 0 real e testar antes de pagar;
  orçamento apertado.
  **Quando evitar:** design/UX importa muito (Nuvemshop); tráfego pago
  (Yampi); ecossistema grande de apps (Nuvemshop).
  (Web: lojaintegrada.com.br/planos. Preços verificados ago/2026 —
  confirmar ao vivo a cada relatório.)

---
nome: Yampi
tag: [E-commerce]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Basic gratis + 2,5% por pedido (so paga quando vende); Essential/Starter/Pro pagos sob consulta; planos sobem conforme volume"
url: https://www.yampi.com.br
descricao_curta: "Plataforma BR com checkout de alta conversao (+R$ 23 bi processados): Basic gratis + 2,5% por pedido; queridinha de marcas D2C com trafego pago"
perfil_minimo: Iniciante
quando_usar:
- marca D2C que roda trafego pago (Meta/Google) e quer checkout que converte
- quem quer flexibilidade/headless no futuro sem migrar de ecossistema
quando_nao:
- loja simples sem investimento em trafego (Nuvemshop e mais direta)
- 1 produto (Carrd + Kiwify)
- quem nao quer aprender performance/otimizacao de checkout
regiao: [BR]
---
- **[E-commerce] Yampi** — plataforma BR de e-commerce conhecida pelo
  checkout de alta conversão (+R$ 23 bilhões processados com recursos
  nativos). Queridinha de marcas D2C que investem em tráfego pago.
  **O que faz:** loja virtual + checkout otimizado para conversão,
  integrações de tráfego (Meta/Google/TikTok), recursos de performance
  e flexibilidade headless para quem quer evoluir.
  **Planos (ago/2026):** **Basic grátis + 2,5% por pedido** ("só paga
  quando vende"); Essential/Starter/Pro pagos sob consulta conforme
  volume.
  **Compensações vs alternativas:**
  - vs **Nuvemshop (R$ 69/mês + 2%)**: Yampi cobra por venda no plano
    grátis e converte mais em tráfego pago; Nuvemshop é mais completa
    para loja de negócio tradicional (frete, NF, apps).
  - vs **Shopify (US$ 29+/mês)**: Yampi é BR (PIX, preço em R$) e
    mais barata para quem está começando com anúncios; Shopify ganha
    em ecossistema de apps e internacional.
  **Quando usar:** marca D2C que roda tráfego pago e quer checkout que
  converte; flexibilidade/headless no futuro.
  **Quando evitar:** loja simples sem investimento em tráfego
  (Nuvemshop); 1 produto (Carrd + Kiwify); quem não quer aprender
  performance.
  (Web: yampi.com.br. Preços verificados ago/2026 — confirmar ao vivo a
  cada relatório.)

---
nome: Cartpanda
tag: [E-commerce]
nivel: 2
custo_min: 5
custo_max: 1649
moeda: BRL
periodo: mes
plano_free: false
plano_free_limitacao: "Sem plano gratuito; Basico R$ 4,99/mes + 2,5% checkout; planos ate Advanced ~R$ 1.649/mes"
url: https://cartpanda.com.br
descricao_curta: "E-commerce do grupo RD Station: Basico R$ 4,99/mes + 2,5% checkout; integracao nativa com RD Station Marketing; porta de entrada barata"
perfil_minimo: Iniciante
quando_usar:
- cliente que ja usa (ou quer usar) RD Station Marketing; integracao nativa
- orcamento minimo para comecar (R$ 4,99/mes)
quando_nao:
- precisa de checkout de performance (Yampi)
- ecossistema maior de apps/templates/lideranca (Nuvemshop)
- plano gratuito obrigatorio (Loja Integrada ou Nuvemshop Comeco)
regiao: [BR]
---
- **[E-commerce] Cartpanda** — plataforma de e-commerce do grupo RD
  Station (Resultados Digitais), com integração nativa com RD Station
  Marketing.
  **O que faz:** loja virtual completa (catálogo, checkout, frete,
  cupons) com foco em conversão e funil de marketing; integra com o
  RD Station para automação de marketing e CRM.
  **Planos (ago/2026):** **Básico R$ 4,99/mês + 2,5% de checkout**;
  planos sobem até Advanced ~R$ 1.649/mês. Sem plano gratuito.
  **Compensações vs alternativas:**
  - vs **Nuvemshop (R$ 0-449/mês)**: Nuvemshop tem plano grátis,
    ecossistema maior e liderança; Cartpanda entra mais barato e
    integra RD Station Marketing de forma nativa.
  - vs **Yampi (grátis + 2,5%/pedido)**: Yampi é a escolha de
    performance/tráfego; Cartpanda é a escolha de quem vive no
    ecossistema RD.
  **Quando usar:** cliente que já usa (ou quer usar) RD Station
  Marketing; orçamento mínimo para começar.
  **Quando evitar:** performance de checkout (Yampi); ecossistema maior
  (Nuvemshop); plano gratuito obrigatório (Loja Integrada/Nuvemshop).
  (Web: cartpanda.com.br/precos. Preços verificados ago/2026 — confirmar
  ao vivo a cada relatório.)

---
nome: Kiwify
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; cobra **8,99% + R$ 2,49 por venda** (~11-14% com gateway). Saque PIX R$ 3,67. EXCLUSIVA para infoprodutos — NÃO aceita produto físico. Mais barata que Hotmart no PIX (~50%) mas mais cara que Eduzz (4,9%) e Monetizze (7,9%)."
url: https://kiwify.com.br
descricao_curta: "Plataforma BR exclusiva de infoprodutos (NÃO aceita físico). **8,99% + R$ 2,49 por venda**, sem mensalidade. PIX na hora, boleto 2 dias, cartão até 14 dias. Mais barata que Hotmart no PIX (~0,9pp + R$ 1,49 por venda), mas mais cara que Eduzz (4,9%) e Monetizze (7,9%). A mais popular entre cursos e comunidades BR — opção recorrente para venda sem código (link/botão no Carrd/Wix)."
perfil_minimo: Iniciante
quando_usar:
- cliente BR vendendo infoproduto/curso/assinatura digital; quer PIX + boleto + cartao sem mensalidade e sem codigo (link/botao de checkout no Carrd/Wix)
- infoproduto puro com PIX na hora e simplicidade; a mais popular das plataformas BR (nao e a mais barata em %, Eduzz 4,9% e Monetizze 7,9% cobram menos)
quando_nao:
- loja de produto fisico com logistica (Shopify/Wix e-commerce)
- publico majoritariamente internacional (MoR ou Stripe)
- quem precisa de rede grande de afiliados (Hotmart tem ecossistema maior)
regiao: [BR]
---
- **[Pagamento] Kiwify** — plataforma BR de venda de infoprodutos (cursos,
  e-books, assinaturas) sem mensalidade.
  **O que faz:** cria checkout com link ou botão (embute no Carrd/Wix ou
  página própria), área de membros, cupons, afiliados básicos e
  recorrência. Recebimento: **PIX na hora, boleto em 2 dias, cartão em até
  14 dias** (antecipação paga disponível).
  **Produtos (ago/2026):** **EXCLUSIVAMENTE infoprodutos** (cursos, e-books,
  assinaturas, membros) — **NÃO aceita produto físico** (fonte: tactus e
  bit4learn 2026). Se o cliente vende físico, prefira Hotmart/Eduzz/
  Monetizze/Braip.
  **Custo (ago/2026):** sem mensalidade; **8,99% + R$ 2,49 por venda**.
  Na prática, com o gateway, o custo total fica ~11-14%. Saque R$ 3,67 via
  PIX. No PIX, é ~50% mais barata que a Hotmart em taxas.
  ⚠️ **NÃO é a mais barata em %:** Eduzz (4,9% + R$ 2,49) e Monetizze
  (7,9% + R$ 1,50) cobram menos por venda. Kiwify ganha em PIX na hora e
  simplicidade, não em taxa.
  **Reputação (Reclame Aqui, ago/2026):** nota **8,1/10**, 3.270
  reclamações, reputação Ótimo (sem selo RA1000 — selo máximo não
  atingido). Para contexto: Eduzz tem nota 8,3 com selo RA1000;
  Monetizze tem nota 9,0 com selo RA1000.
  **Programa de afiliados (ago/2026):** SIM — marketplace ativo onde
  produtores convidam afiliados ou são descobertos via marketplace
  público. Ambos Kiwify e Hotmart têm programa; o diferencial é o
  tamanho da rede já cadastrada no marketplace (Hotmart > Kiwify
  > Eduzz).
  **Compensações vs alternativas:**
  - vs **Hotmart (9,9% + R$ 1,00)**: Kiwify cobra menos no PIX e tem
    mensalidade zero; Hotmart tem ecossistema de afiliados muito maior e
    mais reconhecimento de marca.
  - vs **Stripe**: Kiwify não exige CNPJ complexo nem integração técnica
    (conta + link de checkout em minutos); Stripe é para checkout no
    próprio domínio com controle fino (e tem CNPJ).
  **Quando usar:** cliente BR vendendo infoproduto/curso/assinatura; quer
  PIX + boleto + cartão sem mensalidade e sem código (link/botão no
  Carrd/Wix). Escolha recorrente para o perfil SMB da skill pela
  combinação de simplicidade + popularidade entre cursos e comunidades.
  **Quando evitar:** loja de produto físico com logística (Shopify/Wix
  e-commerce); público majoritariamente internacional (MoR ou Stripe);
  quem precisa de rede grande de afiliados já estabelecida (Hotmart
  tem rede maior).
  (Web: kiwify.com.br. Preços verificados ago/2026 — confirmar ao vivo a
  cada relatório.)

---
nome: Hotmart
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; cobra taxa por venda (9,9% + R$ 1,00 em vendas > R$ 20; player Hotmart +R$ 2,49). PIX na hora; maior rede de afiliados do Brasil. Aceita digital + produto FISICO + assinaturas"
url: https://hotmart.com/pt-br
descricao_curta: "Maior plataforma BR de infoproduto e afiliados: 9,9% + R$ 1,00 por venda; aceita digital + fisico (livros, canecas, camisetas) + assinaturas; mais cara que Eduzz/Monetizze/Kiwify no PIX, mas com maior rede de afiliados"
perfil_minimo: Iniciante
quando_usar:
- cliente BR de infoproduto que quer lanca com rede de afiliados ou prioriza marca/reconhecimento
- assinatura com recorrência madura (ecossistema de afiliados é o maior do Brasil)
quando_nao:
- orcamento onde a diferenca de ~0,9pp no PIX pesa (Kiwify e mais barata no PIX)
- loja de produto fisico (Shopify); publico internacional (MoR/Stripe)
regiao: [BR]
---
- **[Pagamento] Hotmart** — a maior plataforma BR de infoprodutos, com o
  maior ecossistema de afiliados do país.
  **O que faz:** checkout + área de membros + assinaturas/recorrência +
  marketplace de afiliados (o maior do Brasil). Recebimento: PIX na hora,
  boleto e cartão conforme prazo.
  **Produtos (ago/2026):** digital (cursos, e-books, software, templates,
  planilhas, prompts) + **produto físico** (livros, apostilas, camisetas,
  canecas, cadernos — help.hotmart.com) + assinaturas/recorrência.
  **Reputação (Reclame Aqui, ago/2026):** nota **8,5/10**, 5.766
  reclamações, responde 99,9% das reclamações (Ótimo).
  **Custo (ago/2026):** sem mensalidade; **9,9% + R$ 1,00 por venda**
  (vendas > R$ 20). Player Hotmart: +R$ 2,49 por venda. Mais cara que a
  Kiwify no PIX (~0,9pp + R$ 1,49 por venda), mas com ecossistema de
  afiliados e reconhecimento de marca.
  **Compensações vs alternativas:**
  - vs **Kiwify (8,99% + R$ 2,49)**: Hotmart cobra mais no PIX; Kiwify é
    mais barata para quem vende majoritariamente via PIX. Hotmart ganha em
    afiliados (rede enorme), marca e recorrência madura.
  - vs **Stripe**: mesma lógica da Kiwify — sem CNPJ técnico nem
    integração; Stripe é para checkout próprio com CNPJ.
  **Quando usar:** cliente BR de infoproduto que quer lançar com rede de
  afiliados, ou prioriza marca/reconhecimento; assinatura com recorrência.
  **Quando evitar:** orçamento onde a diferença de ~0,9pp no PIX pesa
  (Kiwify); loja física (Shopify); público internacional (MoR/Stripe).
  (Web: hotmart.com/pt-br. Preços verificados ago/2026 — confirmar ao
  vivo a cada relatório.)

---
nome: Eduzz
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; taxa por venda 4,9% + R$ 2,49; produtos ate R$ 30 com taxa de venda ZERO (so R$ 2,49 de transacao); selo RA1000 no ReclameAqui com nota 8,3/10 (1.284 reclamacoes)"
url: https://www.eduzz.com
descricao_curta: "Plataforma BR (digital + fisico + eventos): taxa por venda 4,9% + R$ 2,49 — a mais barata entre as grandes; zero % para produtos ate R$ 30 (low ticket); selo RA1000 (nota 8,3/10)"
perfil_minimo: Iniciante
quando_usar:
- low ticket (produtos ate R$ 30) e quem quer a menor taxa percentual entre as grandes (4,9%)
- vende digital + fisico + eventos numa plataforma so
- quer selo RA1000 no ReclameAqui (reputacao maxima) com a menor taxa
quando_nao:
- precisa do maior ecossistema de afiliados (Hotmart)
- prioriza nota maxima (Monetizze 9,0 > Eduzz 8,3; ambos tem selo RA1000)
regiao: [BR]
---
- **[Pagamento] Eduzz** — plataforma BR de venda de produtos digitais,
  físicos e eventos, com a **menor taxa percentual entre as grandes**.
  **O que faz:** checkout com link/botão, área de membros, cupons,
  afiliados e eventos. Recebimento: PIX, boleto e cartão.
  **Produtos (ago/2026):** infoprodutos + **produtos físicos** + eventos
  (fonte: bit4learn 2026).
  **Custo (ago/2026):** sem mensalidade; **4,9% + R$ 2,49 por venda**;
  **taxa de venda ZERO para produtos até R$ 30** (só R$ 2,49 de
  transação) — a melhor escolha para low ticket.
  **Reputação (Reclame Aqui, ago/2026):** nota **8,3/10**, 1.284
  reclamações (Ótimo; selo RA1000).
  **Compensações vs alternativas:**
  - vs **Kiwify (8,99% + R$ 2,49)**: Eduzz cobra quase metade em % e
    aceita físico/eventos; Kiwify tem PIX na hora e é exclusiva digital.
  - vs **Monetizze (7,9% + R$ 1,50)**: Eduzz tem % menor; Monetizze tem
    RA maior (9,0 vs 8,3) e saque grátis.
  - vs **Hotmart (9,9% + R$ 1,00)**: Eduzz é bem mais barata em %;
    Hotmart tem ecossistema de afiliados muito maior.
  **Quando usar:** low ticket (até R$ 30) e menor taxa percentual;
  digital + físico + eventos juntos.
  **Quando evitar:** reputação importa acima de tudo (Monetizze/Braip RA
  9,0); rede grande de afiliados (Hotmart); exclusividade digital com
  PIX na hora (Kiwify).
  (Web: eduzz.com. Preços verificados ago/2026 — confirmar ao vivo a cada
  relatório.)

---
nome: Monetizze
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; 7,9% + R$ 1,50 por venda direta (+2% via afiliado); saque gratis; RA1000 nota 9,0 (232 reclamacoes, 94,5% resolvidas)"
url: https://www.monetizze.com.br
descricao_curta: "Plataforma BR (fisico + digital, forte em afiliados): 7,9% + R$ 1,50 — 2a mais barata entre as grandes; RA1000 9,0; saque gratis"
perfil_minimo: Iniciante
quando_usar:
- quem vende fisico E digital com afiliados e quer taxa menor que Kiwify/Hotmart + reputacao RA1000
- saque gratis e confiabilidade acima da media
quando_nao:
- menor taxa absoluta (Eduzz 4,9%)
- infoproduto puro com PIX na hora e simplicidade (Kiwify)
regiao: [BR]
---
- **[Pagamento] Monetizze** — plataforma BR de intermediação de
  pagamento para produtos físicos e digitais, com forte programa de
  afiliados.
  **O que faz:** checkout, loja virtual, gestão de afiliados, saque
  grátis. Recebimento: cartão de crédito/débito, boleto e **PIX**
  (termos oficiais).
  **Produtos (ago/2026):** **físicos OU digitais** (oficial: "venda de
  produtos físicos ou digitais").
  **Custo (ago/2026):** sem mensalidade; **7,9% + R$ 1,50 por venda
  direta** (+2% via afiliado); saque grátis.
  **Reputação (Reclame Aqui, ago/2026):** **RA1000, nota 9,0/10**, 232
  reclamações, 94,5% resolvidas — a melhor reputação do grupo junto
  com a Braip.
  **Compensações vs alternativas:**
  - vs **Kiwify (8,99% + R$ 2,49)**: Monetizze tem % menor (7,9%) e
    aceita físico; Kiwify tem PIX na hora e é exclusiva digital.
  - vs **Eduzz (4,9% + R$ 2,49)**: Monetizze cobra mais em %, mas tem
    RA maior (9,0 vs 8,3) e saque grátis.
  - vs **Hotmart (9,9% + R$ 1,00)**: Monetizze é mais barata; Hotmart
    tem rede de afiliados muito maior e mais reconhecimento.
  **Quando usar:** físico + digital com afiliados; reputação RA1000 e
  taxa menor que Kiwify/Hotmart.
  **Quando evitar:** menor taxa absoluta (Eduzz); infoproduto puro com
  PIX na hora (Kiwify); rede máxima de afiliados (Hotmart).
  (Web: monetizze.com.br. Preços verificados ago/2026 — confirmar ao
  vivo a cada relatório.)

---
nome: Braip
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; 9,9% + R$ 1,00 por transacao; RA1000 nota 9,0 (652 reclamacoes); saque 24h"
url: https://braip.com
descricao_curta: "Plataforma BR lider em produtos FISICOS (encapsulados/suplementos) + digital; 9,9% + R$ 1,00 (empata com Hotmart em %, fixo maior); RA1000 9,0; 2M afiliados"
perfil_minimo: Iniciante
quando_usar:
- venda de produtos fisicos (especialmente encapsulados/suplementos) e marketing de afiliados de alta conversao (checkout de CRO)
- saque 24h e plataforma feita para conversao
quando_nao:
- fluxo de afiliados sensivel (ha reclamacoes no RA de comissoes nao pagas; politica bloqueia payout com chargeback > 1,5%) — prefira Hotmart/Monetizze
- infoproduto puro (Kiwify/Eduzz cobram menos)
regiao: [BR]
---
- **[Pagamento] Braip** — plataforma BR conhecida como **líder na venda
  de produtos físicos** (especialmente encapsulados/suplementos) e por
  seu checkout de alta conversão (CRO).
  **O que faz:** checkout otimizado para conversão, marketplace de
  afiliados (2M+ afiliados), saque 24h. Recebimento: PIX, boleto e
  cartão.
  **Produtos (ago/2026):** **produtos físicos (destaque para
  encapsulados)** + digitais.
  **Custo (ago/2026):** sem mensalidade; **9,9% + R$ 1,00 por
  transação** — empata com a Hotmart em % e o fixo decide (na prática
  sai um pouco mais cara que a Hotmart no mesmo ticket).
  **Reputação (Reclame Aqui, ago/2026):** **RA1000, nota 9,0/10**, 652
  reclamações (Ótimo). ⚠️ Ver nota sobre comissões de afiliado abaixo.
  ⚠️ **ATENÇÃO — comissões de afiliado:** há reclamações no Reclame
  Aqui de comissões de afiliado não pagas (a política bloqueia payout
  quando o chargeback da conta passa de 1,5%). Para fluxos sensíveis de
  afiliados, prefira Hotmart/Monetizze.
  **Compensações vs alternativas:**
  - vs **Hotmart (9,9% + R$ 1,00)**: mesma % e fixo maior na prática;
    Braip é mais forte em físicos/encapsulados; Hotmart tem rede maior
    e mais reconhecimento.
  - vs **Kiwify (8,99% + R$ 2,49)**: Braip aceita físico (Kiwify não) e
    converte mais; Kiwify é mais barata e exclusiva digital.
  - vs **Monetizze (7,9% + R$ 1,50)**: Monetizze é mais barata e com
    menos risco relatado de comissão; Braip é mais forte em físicos e
    CRO.
  **Quando usar:** venda de produtos físicos (encapsulados/suplementos)
  e afiliados de alta conversão.
  **Quando evitar:** fluxo sensível de afiliados (risco de comissão
  retida por chargeback); infoproduto puro (Kiwify/Eduzz); custo por
  venda como critério nº 1 (Monetizze/Eduzz).
  (Web: braip.com. Preços verificados ago/2026 — confirmar ao vivo a cada
  relatório.)

---
nome: Stripe
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; taxa por transacao (cartao ~2,99% + R$ 0,50 padrao Brasil; boleto/PIX taxa fixa). Requer CNPJ ativo + 60 dias processando para habilitar PIX"
url: https://stripe.com/br
descricao_curta: "Processadora global de pagamentos; no Brasil aceita cartao nacional/internacional, boleto e PIX (via EBANX); exige CNPJ ativo; PIX so depois de 60 dias processando; RA 6,0/10 (Regular) no Reclame Aqui"
perfil_minimo: Intermediário
quando_usar:
- cliente com CNPJ e apoio tecnico quer checkout no proprio dominio (Stripe Checkout/Payment Links/botao no Carrd)
- precisa aceitar cartao internacional ou boleto/PIX com controle fino
quando_nao:
- cliente Iniciante sem CNPJ (Kiwify/Hotmart resolvem sem codigo)
- publico 100% BR simples (Kiwify mais barata no PIX)
- venda global sem estrutura para impostos (MoR — Lemon Squeezy/Gumroad — resolve)
---
- **[Pagamento] Stripe** — processadora global de pagamentos; no Brasil
  aceita cartão (nacional e internacional), boleto e PIX (via EBANX).
  **O que faz:** checkout embutido no próprio domínio (Stripe Checkout,
  Payment Links, botão de compra no Carrd), assinaturas, faturas e
  dashboard financeiro. Ideal para vender no próprio site com controle
  fino e aceitar cartão internacional.
  ⚠️ **Requisitos no Brasil (ago/2026):** **CNPJ ativo e em situação
  regular** (verificação obrigatória na Receita Federal) + **processar
  pagamentos com a Stripe há pelo menos 60 dias para habilitar o PIX**
  (liberação gradual; usuários BR ainda relatam espera). PIX Automático
  anunciado para mar/2026.
  **Custo:** sem mensalidade; cartão ~2,99% + R$ 0,50 por transação
  (padrão Brasil; cartão internacional mais caro), boleto/PIX com taxa
  fixa por transação. Confirmar taxa exata ao vivo a cada relatório.
  ⚠️ **Reputação (Reclame Aqui, ago/2026):** nota **6,0/10** —
  **REGULAR**, 404 reclamações. É a pior reputação entre as plataformas
  de pagamento do catálogo; suporte BR limitado (reembolsos fora do
  escopo da Stripe Brasil).
  **Compensações vs alternativas:**
  - vs **Kiwify/Hotmart (8,99-9,9% + taxa)**: Stripe cobra menos por
    transação em cartão, mas exige CNPJ, integração e 60 dias para PIX;
    Kiwify/Hotmart são self-serve sem código.
  - vs **MoR (Lemon Squeezy/Gumroad)**: Stripe exige que VOCÊ cuide de
    impostos (problema para venda internacional); MoR resolve imposto
    global, mas cobra mais (5-10% + 50¢) e não aceita PIX.
  **Quando usar:** cliente com CNPJ e apoio técnico (ou embutindo botão
  no Carrd) que quer checkout no próprio domínio, cartão internacional,
  ou boleto/PIX com controle fino.
  **Quando evitar:** cliente Iniciante sem CNPJ (Kiwify/Hotmart); público
  100% BR simples (Kiwify mais barata no PIX); venda global sem estrutura
  (MoR resolve imposto).
  (Web: stripe.com/br. PIX: stripe.com/br/payment-method/pix — verificado
  ago/2026; confirmar taxas ao vivo a cada relatório.)

---
nome: Mercado Pago
tag: [Pagamento]
nivel: 2
custo_min: 0
custo_max: 0
moeda: BRL
periodo: mes
plano_free: true
plano_free_limitacao: "Sem mensalidade; taxa por venda varia conforme bandeira, meio de pagamento e prazo de recebimento (cartao ~2,99% + R$ 0,50 padrao; PIX/débito menor). 55.199 reclamacoes no Reclame Aqui (ago/2026, volume alto reflete tamanho do ecossistema); nota 8,0/10 últimos 6 meses, reputação Ótimo, 81,4% resolveu. Sem mensalidade fixa, mas as taxas são são MAIS altas que Kiwify/Hotmart/Eduzz/Monetizze para venda de infoproduto puro"
url: https://www.mercadopago.com.br
descricao_curta: "Gateway BR do Mercado Livre: Checkout Pro (link/botão) + Checkout Transparente (integrado). Aceita PIX + cartão + boleto + débito + carteira digital (Mercado Pago). Maior ecossistema de pagamento da América Latina; taxas variam por bandeira/método/prazo"
perfil_minimo: Intermediário
quando_usar:
- cliente quer aceitar DÉBITO ou CARTEIRA DIGITAL Mercado Pago (Kiwify/Hotmart/Eduzz não aceitam débito)
- cliente quer integração técnica mais profunda (Checkout Transparente, SDK, API) com Mercado Pago
- cliente já recebe via Mercado Pago (freelancers, vendas no ML) e quer consolidar recebimentos
- quer checkout com split de pagamento (marketplace multi-vendedor) nativo
quando_nao:
- infoproduto puro PIX/cartão simples (Kiwify/Eduzz mais baratas e mais simples)
- configuração sem código (Mercado Pago Checkout Pro exige conta verificada + 1 dia habilitação; Kiwify é mais rápido)
- prioriza menor taxa por venda (Eduzz 4,9% < Mercado Pago 2,99% + R$ 0,50 na maioria dos cenários PIX)
regiao: [BR]
---
- **[Pagamento] Mercado Pago** — gateway BR do Mercado Livre; maior
  ecossistema de pagamento da América Latina.
  **O que faz:** aceita PIX, cartão de crédito/débito, boleto e carteira
  digital (Mercado Pago) num único checkout. Dois modos: **Checkout Pro**
  (hosted, link ou botão — similar à Kiwify) e **Checkout Transparente**
  (integrado ao seu site via SDK/API, mais personalizável).
  **Pagamentos suportados (ago/2026):** PIX na hora, cartão de crédito
  (parcelado ou à vista), cartão de débito (vantagem sobre Kiwify/Hotmart/
  Eduzz, que não aceitam débito), boleto bancário, carteira digital
  Mercado Pago (clientes que já têm conta ML/Mercado Pago).
  **Custo (ago/2026):** sem mensalidade; taxas variam conforme **bandeira
  do cartão**, **meio de pagamento** e **prazo de recebimento** (imedi-
  ato, 14 dias, 30 dias). Cartão de crédito padrão Brasil ~2,99% + R$ 0,50;
  PIX e débito tipicamente menores. **Sempre verificar taxa específica
  para o cenário (bandeira + prazo) na página oficial antes de fechar.**
  https://www.mercadopago.com.br/costs
  **Reputação (Reclame Aqui, ago/2026):** nota **8,0/10**, 55.199
  reclamações (volume alto reflete tamanho — Mercado Pago é a maior
  plataforma de pagamento da América Latina), reputação **Ótimo**, 81,4%
  das reclamações resolvidas. Não tem selo RA1000 (diferente de Eduzz
  e Monetizze); a reputação é excelente, mas o selo não foi atingido.
  **Compensações vs alternativas:**
  - vs **Kiwify (8,99% + R$ 2,49)**: Mercado Pago pode ter taxa menor
    em PIX/débito (depende do cenário) e mais meios de pagamento;
    Kiwify é mais simples de configurar e exclusiva para infoproduto.
  - vs **Hotmart (9,9% + R$ 1,00)**: Mercado Pago aceita débito + wallet
    que Hotmart não aceita; Hotmart tem maior ecossistema de
    afiliados.
  - vs **Eduzz (4,9% + R$ 2,49)**: Eduzz é mais barata em infoproduto
    puro e tem selo RA1000 (Mercado Pago não tem); Mercado Pago tem
    mais meios de pagamento.
  - vs **Stripe**: Stripe é para CNPJ com operação global e checkout no
    próprio domínio; Mercado Pago é para qualquer CPF/CNPJ BR.
  **Quando usar:** cliente quer aceitar **débito** ou **carteira digital
  Mercado Pago** (Kiwify/Hotmart/Eduzz não aceitam débito); quer
  **split de pagamento** nativo (marketplace multi-vendedor); já recebe
  via Mercado Pago e quer consolidar; precisa de **integração técnica**
  mais profunda (Checkout Transparente, SDK, webhooks robustos).
  **Quando evitar:** infoproduto puro com PIX/cartão simples (Kiwify/
  Eduzz mais baratas e mais simples de configurar); configuração totalmente
  sem código (Mercado Pago exige conta verificada + 1 dia útil para
  liberação); prioridade absoluta de menor taxa por venda (Eduzz 4,9%
  geralmente vence em PIX simples).
  (Web: mercadopago.com.br. Reclame Aqui: reclameaqui.com.br/empresa/
  mercado-pago. Custos: mercadopago.com.br/costs — verificar ao vivo
  a cada relatório; taxas variam por bandeira, método e prazo.)

---
nome: v0
tag: [Site, Dev]
nivel: 2
custo_min: 0
custo_max: 30
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: US$ 5 créditos/mês + 7 messages/dia + deploy Vercel (Hobby) + GitHub sync; ATENÇÃO: deploy na Vercel Hobby (free) NÃO permite uso comercial pelos Termos da Vercel — site que vende/procesa pagamento exige Vercel Pro US$ 20/mês OU exportar código e hospedar em Cloudflare Pages/Netlify (comercial permitido no free). v0 em si (gerar código) PERMITE comercial; restrição é do hosting."
url: https://v0.app
descricao_curta: "AI builder da Vercel (Next.js/React/Tailwind); free tier com GitHub sync. ⚠️ deploy na Vercel Hobby (free) NÃO permite comercial — exige Vercel Pro US$ 20/mês OU exportar para Cloudflare Pages/Netlify"
perfil_minimo: Avançado
quando_usar:
- cliente quer site/app com código próprio (Next.js/React), custom domain grátis,
  GitHub sync, deploy production-grade.
- Quando time tem familiaridade com React/Next.
- Quando quer evitar mensalidade alta de Wix/Lovable mas aceita configuração técnico.
quando_nao:
- landing estática simples (Carrd/Notion Sites); SMB que quer templates prontos sem
  código (Wix); e-commerce sério (Shopify); cliente não técnico (Wix/Notion).
---
- **[Site/Dev] v0 (Vercel)** — AI builder da Vercel que gera código
  Next.js/React/Tailwind production-ready a partir de prompt.
  **O que faz:** descreve em linguagem natural e a IA gera a página/app
  com código real (Next.js + React + Tailwind), exportável e deployável
  direto na Vercel com 1-click. Inclui Design Mode (edição visual),
  GitHub sync (2-way), e integração nativa com Vercel (custom domains,
  analytics, edge).
  **Design Mode = edição manual (sem IA):** além de gerar por prompt, o
  v0 permite editar manualmente o que a IA criou — selecionar um elemento
  e alterar texto, mudar propriedades (tipografia, espaçamento, cores) e
  deletar elementos. As mudanças atualizam o código na hora, sem gastar
  créditos de IA. Verificado: v0.app/docs/design-mode.
  **⚠️ IMPORTANTE — v0 (ferramenta) PERMITE uso comercial; Vercel Hobby
  (hosting) NÃO.** Dois posts oficiais da Vercel confirmam: "You can use
  your v0 generated websites for commercial purposes without any issues"
  e "Vercel has no ownership of what v0 outputs for you, so we do not
  restrict you" (community.vercel.com/t/commercial-use/27402 e
  .../use-of-v0-dev-for-commercial-purposes/14999). Ou seja: **gerar um
  site de vendas com o v0 não tem problema nenhum** — o código é seu.
  **Custom domain e ONDE o site é hospedado:** o v0 é produto da Vercel —
  o botão **Deploy do v0 faz deploy na VERCEL** (URL vercel.app, ~30s), e
  anexar domínio próprio PELO v0 (Publish → "Add own custom domain" →
  "Inspect on Vercel" → DNS no console) aponta o domínio para a **Vercel**.
  Ou seja: **domínio anexado dentro do v0 = hospedado na Vercel**.
  ⚠️ **PEGADINHA (é do HOSTING, não da ferramenta):** o v0 em si PERMITE
  uso comercial (posts oficiais: "You can use your v0 generated websites
  for commercial purposes without any issues"; "Vercel has no ownership
  of what v0 outputs"). Mas o deploy NA VERCEL com o plano Hobby (free)
  é **uso NÃO-comercial** — commercial usage (fair-use-guidelines)
  inclui **processar pagamento de visitantes** e **anunciar venda de
  produto/serviço** — site de curso que vende exige **Pro (US$ 20/mês)**
  SE ficar na Vercel. **Saída grátis + comercial + domínio próprio:**
  NÃO usar o deploy nativo — exportar o código (botão ••• → Download ZIP
  ou GitHub sync) e publicar em host free que permite comercial
  (**Cloudflare Pages** — comercial permitido nos termos 2026, 100 custom
  domains, sites ilimitados; **Netlify** free; Render/Railway/Fly para
  full-stack). O domínio continua sendo seu — só é configurado lá, não na
  Vercel. Só se paga à Vercel se COMPRAR o domínio pela Vercel
  (~US$ 12/ano).
  **Tiers:**
  - **Free** — US$ 5 créditos/mês + 7 messages/dia + deploy Vercel +
    GitHub sync + Design Mode. Para protótipos e iterações.
  - **Premium US$ 20/mês** — mais créditos, todos os modelos.
  - **Team US$ 30/user/mês** — SAML SSO, RBAC, priority access,
    customer support SLA.
  **Vantagens únicas:**
  - **Custom domain grátis:** Vercel conecta domínio próprio sem add-on no
    Hobby (free) — e o **v0 em si permite uso comercial** (oficial). ⚠️ Se
    o deploy ficar na Vercel e o site vender/cobrar, o Hobby não cobre
    (uso não-comercial) — ou Pro US$ 20/mês, ou publique o site gerado em
    host free com comercial permitido (Cloudflare Pages/Netlify). Carrd
    Pro Standard (US$ 19/ANO) continua mais barato que v0+Pro (US$ 20/mês)
    para landing de vendas de cliente não-técnico.
  - **GitHub sync 2-way:** importa repos existentes do GitHub ou
    exporta projetos do v0. CI/CD automático via Vercel.
  - **Código production-ready:** Next.js + React + Tailwind, mesmo
    stack da Vercel. Performance excelente (CDN global, edge
    functions).
  **Compensações vs alternativas:**
  - vs **Lovable Pro (US$ 25/mês)**: Lovable tem 100 créditos/mês
    (mais generoso); v0 free tem só US$ 5. Lovable tem editor
    visual mais polido. v0 **ganha** em custom domain grátis
    (Lovable custom domain = Pro US$ 25/mês) e GitHub sync mais
    maduro. Para quem quer custom domain + GitHub sync sem pagar
    Pro Lovable, v0 + Vercel free é mais barato.
  - vs **Wix (US$ 17+/mês)**: Wix é SMB multi-página + e-commerce.
    v0 é código próprio, ideal para sites/apps com lógica. Pra
    landing pura sem lógica, Wix pode ser mais rápido.
  - vs **Notion Sites (free)**: Notion é mais simples, sem código.
    v0 é código real customizável.
  **Quando usar:** cliente quer site/app com código próprio
  (Next.js/React), custom domain grátis, GitHub sync, deploy
  production-grade. Quando time tem familiaridade com React/Next.
  Quando quer evitar mensalidade alta de Wix/Lovable mas aceita
  configuração técnico.
  **Design Mode reduz a barreira, mas o produto é código:** o Design
  Mode permite editar texto/propriedades/deletar elementos sem escrever
  código — porém o resultado é React/Next.js real, e manutenção mais
  profunda (layout quebrado, deploy, troubleshoot) exige dev. Cliente
  sem familiaridade com React/Next deve preferir Carrd/Notion Sites.
  **Quando evitar:** landing estática simples (Carrd/Notion Sites);
  SMB que quer templates prontos sem código (Wix); e-commerce sério
  (Shopify); cliente não técnico (Wix/Notion).
  **Diferencial:** custom domain grátis via Vercel + GitHub sync
  2-way + código production-grade. Melhor custo-benefício quando
  cliente tem capacidade técnica para React/Next.
  (Web: v0.app. Pricing: v0.app/pricing. Vercel: vercel.com.)

---
nome: Lovable
tag: [CMS, Dev, Site]
nivel: 2
custo_min: 0
custo_max: 50
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: 5 créditos/dia (até 30/mês) + 20 Cloud credits/mês + 4 AI credits/mês; Pro US$ 25/mês libera 100 créditos + custom domain + GitHub sync; Business US$ 50/mês/+ libera SSO e team"
url: https://lovable.dev
descricao_curta: "AI builder que gera código (React/TS) a partir de prompt; Pro US$ 25/mês libera custom domain + GitHub sync; ideal para MVP que vira app"
perfil_minimo: Avançado
quando_usar:
- cliente quer um site COM funcionalidade além de landing (formulário de inscrição
  com lógica, área logada, painel admin, integração com banco de dados) sem escrever
  código.
- Quando a landing vai evoluir para um app interativo.
- Quando o cliente quer ter o código (exportável via GitHub).
quando_nao:
- landing estática simples (Carrd); site institucional tradicional de SMB (Wix tem
  templates prontos); cliente não técnico que prefere drag-and-drop visual.
- Créditos são finitos
- projetos grandes podem esgotar antes de terminar.
---
- **[CMS/Dev/Site] Lovable** — AI builder que gera código (React/TS) a
  partir de prompt; exportável e com deploy incluso.
  **O que faz:** descreve em linguagem natural e a IA gera a página/app
  (landing, portfólio, MVP, painel com lógica) com código React/TS
  exportável, hospedagem opcional inclusa (Lovable Cloud) e edição visual
  depois. Integra com GitHub para deploy próprio (Vercel, Netlify).
  **Tiers (todos mensais; créditos resetam a cada ciclo):**
  - **Free** — 5 créditos/dia (até 30 créditos/mês) + 20 Cloud credits/mês
    + 4 AI credits/mês. Para protótipos e iterações curtas.
  - **Pro US$ 25/mês** — 100 créditos/mês + US$ 25 Cloud grant + 1 AI
    credit/mês. Para projetos médios.
  - **Business US$ 50/mês/+** — mais créditos + SSO + team collaboration.
  - **Enterprise** — custom; data residency, SLA.
  **Compensações vs alternativas:**
  - vs **Carrd Pro Standard ($19/ano)**: Carrd é landing estática simples;
    Lovable ganha quando precisa de lógica, painel, formulário complexo,
    ou app que evolui. Pra landing pura, Carrd é mais barato.
  - vs **Wix ($17-159/mês)**: Wix é multi-página + e-commerce + templates;
    Lovable é código próprio + AI. Pra SMB tradicional (restaurante,
    portfólio), Wix. Pra MVP que vira app SaaS interno, Lovable.
  - vs **Shopify ($29+/mês)**: Shopify é só e-commerce (escala).
    Lovable é app/site com lógica. Pra loja online séria, Shopify.
    Pra landing que vira app, Lovable. Não competem diretamente.
  **Quando usar:** cliente quer um site COM funcionalidade além de landing
  (formulário de inscrição com lógica, área logada, painel admin, integração
  com banco de dados) sem escrever código. Quando a landing vai evoluir
  para um app interativo. Quando o cliente quer ter o código (exportável
  via GitHub).
  **Quando evitar:** landing estática simples (Carrd); site institucional
  tradicional de SMB (Wix tem templates prontos); cliente não técnico que
  prefere drag-and-drop visual. Créditos são finitos — projetos grandes
  podem esgotar antes de terminar.
  **Diferencial:** AI gera código real (não é só wireframe); exportável
  via GitHub; integra com stack moderna (Supabase, Stripe, n8n via MCP).
  (Web: lovable.dev. Pricing: lovable.dev/pricing.)
  free tier real (5 créditos/dia ≈ ~30 builds/mês) para validar.
  **Quando evitar:** site simples de 1 página que não vai evoluir — Carrd
  resolve em 30 min grátis sem curva de IA; e orçamento apertado que não
  aceita plano pago (~US$ 25/mês) com volume alto de iteração.
  (Cloud: lovable.dev · Free com créditos; pago a partir de US$ 25/mês.)

---
nome: Framer
tag: [Site]
nivel: 2
custo_min: 0
custo_max: 30
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: sem custom domain + uso NAO-comercial (500 creditos AI, 1 GB bandwidth, dominio framer.website); Basic US$ 10/mes = custom domain (.com gratis no anual) + 2 CMS collections; Pro US$ 30/mes = 10 CMS collections + staging/branching"
url: https://www.framer.com
descricao_curta: "AI design agent (gera site por prompt, edicao visual de design com efeitos e interacoes); Basic US$ 10/mes = custom domain; Free sem custom domain e nao-comercial"
perfil_minimo: Intermediário
tags_secundarios: [Design]
quando_usar:
- cliente/equipe com alguem de design (ou apetite visual) quer site com interacoes e efeitos premium + CMS, sem escrever codigo
- freelancer/agencia mantendo o proprio site (publico-alvo oficial do Basic)
- cliente quer template premium do marketplace + SEO solido + CMS simples e aceita ~US$ 10-30/mes
quando_nao:
- landing simples de 1 pagina (Carrd Pro Standard US$ 19/ano resolve)
- SMB sem designer no time (Wix R$ 22/mes tem templates mais diretos)
- orcamento apertado ou cliente Iniciante sem apetite visual
- precisa de e-commerce real (Shopify) ou app com logica (Lovable/v0)
---
- **[Site/Design] Framer** — AI design agent que gera sites por prompt e permite
  edição de design (efeitos, interações, CMS) sem código.
  **O que faz:** descreve a ideia e a IA gera o site (framer.com/ai); o editor
  é um canvas de design com efeitos customizados, interações e micro-animações
  — o posicionamento oficial é "from simple custom effects to complex
  interactions". Tem CMS (coleções), SEO embutido, marketplace de templates
  premium, hosting global (CDN). Ferramenta de DESIGN: editar seções e
  interações exige senso de design, não código.
  **Tiers (US$/mês, cobrança anual ou mensal):**
  - **Free US$ 0** — 500 créditos AI, 1 GB bandwidth, domínio `*.framer.website`.
    ⚠️ **Sem custom domain** (doc oficial: "to connect a custom domain, you'll
    need to upgrade to a paid plan") + **uso NÃO-comercial** (doc: "ideal for
    non-commercial use") — mesma pegadinha da Vercel Hobby: site que vende
    não pode ficar no Free.
  - **Basic US$ 10/mês** — **custom domain** (com `.com` grátis incluído na
    cobrança anual), 2 CMS collections, 50 GB, 30 páginas, SEO embutido,
    1.000 créditos AI/mês. Público-alvo oficial: estudantes, freelancers e
    pequenos estúdios.
  - **Pro US$ 30/mês** — 10 CMS collections, 100 GB, 150 páginas, staging,
    branching, redirects. Para agências/startups com marketing stack.
  - **Enterprise** — custom (SSO, SCIM, uptime guarantee).
  ⚠️ **PEGADINHAS:**
  - **AI consome créditos:** Agents e features de IA gastam créditos
    (1.000/mês no Basic); a edição manual de design não gasta, mas gerar e
    iterar com IA sim.
  - **Editor extra custa US$ 20/editor/mês** (viewers são grátis). Time com
    vários editores encarece rápido.
  - **Add-ons pagos:** localização (US$ 20/locale) e A/B testing
    (Convert, US$ 50/500k eventos).
  **Compensações vs alternativas:**
  - vs **Carrd Pro Standard (US$ 19/ano)**: Carrd é ~7x mais barato e edição
    por cliques; Framer ganha em design premium (efeitos/interações), CMS e
    templates — mas só vale para quem tem apetite de design.
  - vs **Wix Matriz (R$ 22/mês)**: Wix é mais barato e mais direto para SMB
    sem designer (templates prontos); Framer tem design superior e CMS mais
    fino, mas exige curva de aprendizado de design.
  - vs **v0/Lovable (US$ 0-25/mês)**: v0/Lovable geram CÓDIGO (React/Next,
    perfil Avançado); Framer é no-code de design (perfil Intermediário com
    designer no time). Para cliente que não programa nem tem designer,
    nenhum dos três — Carrd/Wix.
  **Quando usar:** cliente/equipe com alguém de design (ou apetite visual
  forte) que quer site com interações e efeitos premium + CMS, sem escrever
  código; freelancer/agência; orçamento já aceita US$ 10-30/mês.
  **Quando evitar:** landing simples (Carrd); SMB sem designer (Wix);
  e-commerce real (Shopify); app com lógica (Lovable/v0); cliente Iniciante.
  **Diferencial:** qualidade visual de agência (efeitos/interações) no-code +
  CMS + hosting CDN. É ferramenta de design: o Framer AI gera a base, mas a
  manutenção exige senso de design.
  (Web: framer.com. Pricing: framer.com/pricing — verificado ago/2026.)

---
nome: WhatsApp Business API
tag: [Atendimento, Automação]
nivel: 2
custo_min: 99
custo_max: 199
moeda: BRL
periodo: mes
plano_free: false
plano_free_limitacao: "Paga via integrador (R$ 99-199/mês). Requer aprovação Meta."
url: "https://developers.facebook.com/docs/whatsapp"
descricao_curta: "API oficial WhatsApp Business para chatbots e mensagens em massa"
perfil_minimo: Avancado
tags_secundarios: [Dev]
quando_usar:
  - "responder leads em escala (mensagens em massa, chatbots, fila de atendimento)"
  - "múltiplos atendentes simultâneos com resposta rápida automática"
  - "enviar notificações/confirmações automáticas por WhatsApp"
quando_nao:
  - "atendimento simples de 1 pessoa (WhatsApp Business grátis resolve)"
  - "sem dev nem orçamento (requer integrador + aprovação Meta)"
features:
  - "chatbot"
  - "mensagens em massa"
  - "fila de atendimento"
  - "integradores (Zavu, Unnica)"
  - "requer aprovação Meta"
licenca: "Proprietary"
regiao: [BR, Global]
---
- **[Atendimento] WhatsApp Business API** — API oficial Meta. Paga (R$ 99-199/mês). Requer dev.
---
nome: ChatGPT Sites
tag: [Site]
nivel: 2
custo_min: 20
custo_max: 100
moeda: USD
periodo: mes
plano_free: false
plano_free_limitacao: "Sem free: exige Plus (~US$20/mês), Pro, Business, Enterprise ou Edu. Fora Free/Go."
url: "https://learn.chatgpt.com/docs/sites"
descricao_curta: "Builder+hosting no ChatGPT: site/app/jogo por prompt, com banco (D1), arquivos (R2), login por usuário e dados do próprio visitante."
perfil_minimo: Iniciante
tags_secundarios: [IA]
quando_usar:
  - "protótipo, landing simples, microsite ou ferramenta interna sem sair do ChatGPT"
  - "cliente já paga Plus/Pro/Business (custo marginal zero)"
  - "página que mostra dado diferente por pessoa logada (Sign in + plugins)"
quando_nao:
  - "cliente no Free/Go (sem acesso)"
  - "público externo sem conta ChatGPT (login e convite exigem conta ChatGPT)"
  - "e-commerce/checkout, SEO agressivo ou dados de saúde/cartão (proibidos na plataforma)"
  - "site institucional multi-página sério (prefira Wix/Hostinger)"
  - "landing de 1 página barata com domínio próprio (prefira Carrd)"
complementa: []
substitui: []
substituido_por: []
features:
  - "builder por prompt"
  - "hosting incluso"
  - "D1 database"
  - "R2 storage"
  - "Sign in with ChatGPT"
  - "dados por visitante"
  - "custom domain"
  - "convite externo nomeado"
licenca: "Proprietary"
regiao: [Global]
---
- **[Site] ChatGPT Sites** — Site/app hospedado criado por prompt dentro do ChatGPT.
  **O que faz:** transforma descrição (ou `@Sites`) em site, web app leve ou
  jogo publicado numa URL — sem deploy separado. Banco relacional (D1, 10 GB)
  para registros, storage (R2) para arquivos, analytics nativo (visitantes/
  pageviews), domínio próprio (menos Enterprise) e convite externo nomeado
  sem tornar público.
  **Dado diferente por pessoa logada: sim, de 2 formas.** (1) Sign in with
  ChatGPT: o visitante entra com a conta ChatGPT e o servidor recebe a
  identidade (e-mail/nome) — o app decide no server-side o que cada um vê
  (ex.: meus pedidos, meu progresso). (2) Plugins no Site: a página carrega
  dados dos apps conectados **do próprio visitante** com as permissões dele
  (ex.: dashboard mostra minhas issues para mim e as do colega para ele;
  compartilhar o link NÃO compartilha sua conta). Escrita exige consentimento
  + ação explícita do visitante. Recurso de plugins exige workspace com a
  função habilitada e Site privado do workspace.
  **Quando usar:** protótipo/MVP em horas, landing simples, microsite por
  projeto, ferramenta interna (solicitações, onboarding, biblioteca, pesquisas)
  — ideal quando o cliente já paga Plus/Pro/Business.
  **Diferencial:** único builder do catálogo que já nasce com login por
  usuário + leitura dos apps do visitante sem configurar auth, OAuth ou
  integração — dentro do ChatGPT que o cliente já paga.
  **Quando evitar:** Free/Go (sem acesso); público externo sem conta ChatGPT
  (o login é só via ChatGPT — sem conta, só página pública aberta); e-commerce, checkout, transações
  financeiras, saúde (PHI), cartão, público <13 (proibidos); SEO agressivo ou
  institucional sério (prefira Wix/Hostinger); 1 landing barata (prefira Carrd).
  Todo deploy vai direto a produção (sem staging); limites do beta aparecem
  no produto. Enterprise: publicação pública off por default; sem custom
  domain e sem analytics no lançamento; sem data residency.
  **DICA_RAPIDA:** "Crie um dashboard de solicitações do time com login,
  filtros por responsável e dados salvos entre visitas. Depois: mude o acesso
  para todo o workspace."
