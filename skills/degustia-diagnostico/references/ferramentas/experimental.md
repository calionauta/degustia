
Para perfis com capacidade técnica Avançada, as ferramentas abaixo podem ser
oferecidas como alternativa 🔬 Fronteira em oportunidades específicas —
experimentais, de alto risco e alto potencial. Não são recomendadas como
opção principal.

> **Regra:** NUNCA incluir no relatório Sutil. Apenas em Encorpado, na
> alternativa 🔬 de oportunidades específicas para perfil técnico
> (capacidade Avançada ou time de tecnologia).

- **[Marketing] CrowdReply** — Ver entrada acima. Como 🔬 Fronteira: para
  times de marketing que já dominam SEO/ads e querem experimentar GEO
  (aparecer em respostas de IA).

- **[Sales] Explee (AutoGTM)** — Ver entrada acima. Como 🔬 Fronteira: para
  times de vendas B2B que já têm processo de prospecção maduro e querem
  testar automação completa com IA.

- **[SEO] OpenSEO** — Ver Nível 2 acima. Como 🔬 Fronteira: o self-host
  via Docker (grátis, só paga DataForSEO API) permite dados sob controle
  sem custo de licença. Para times de tecnologia que querem SEO sem
  assinatura de Ahrefs/Semrush.

- **[Agente] [Orquestrador] Raft** — Plataforma de colaboração multiagente
  em canais persistentes.
  **O que faz:** workspace onde humanos e agentes de IA colaboram como colegas
  de time em canais e DMs. Cada agente tem identidade, memória persistente
  (acumula contexto entre sessões) e executa no hardware do usuário via
  daemon leve. Suporta Claude Code, Codex, Gemini CLI, OpenCode, Kimi e
  outros como runtime.
  **Quando usar:** time que quer agentes como colegas persistentes — não
  sessões descartáveis. Ideal para equipes de engenharia (PM/engenheiro/
  reviewer), pesquisa ou growth, onde agentes acumulam contexto ao longo
  de dias.
  **🔬 Fronteira:** produto muito recente (lançado maio/2026, renomeado de
  Slock). Categoria emergente, ecossistema em formação. Risco de pivot.
  (Web: raft.build. Roda localmente via daemon.)

- **[Orquestrador] eigent.ai** — "Cowork Desktop" multiagente local.
  **O que faz:** força de trabalho multiagente que roda localmente no
  desktop do usuário. Agents colaboram entre si para executar automações
  multi-etapa: abrir apps, mover arquivos, fazer capturas de tela,
  interagir com o navegador. Toolkit especializado: File Toolkit,
  Terminal Toolkit, Browser Toolkit.
  **Integrações com canais:** integração com Slack, Discord e Telegram
  está no roadmap da plataforma, ainda não disponível. Atualmente,
  a interação é via interface desktop e CLI.
  **Quando usar:** cliente quer automação de desktop com privacidade total
  — fluxos que envolvem múltiplos apps (navegador, arquivos, terminal)
  sem depender de nuvem. Para integração com canais, prefira Mercury Agent.
  **🔬 Fronteira:** plataforma recente, ecossistema em formação. Posicionamento
  e planos mudam com frequência — sempre confirmar na web.
  (Web: eigent.ai. Roda localmente, sem nuvem obrigatória.)

- **[Orquestrador] Type** — Workspace colaborativo humano+IA para times
  de Marketing, Sales, Support e Ops.
  **O que faz:** Spaces compartilhados onde o time colabora com agentes:
  prompts/skills reutilizáveis, 1000+ integrações nativas (OAuth e
  API keys, revogáveis), integração Slack de primeira linha (mencionar
  agentes, rotear por canal), documentos colaborativos, dashboards HTML
  e deploy de apps internos. CLI importa skills/docs/sessões de Claude
  Code ou Codex. BYO AI subscription (usa as assinaturas que o time já
  tem).
  **Quando usar:** time não-técnico (marketing, vendas, suporte, ops)
  que quer centralizar o trabalho de IA do time num lugar compartilhado
  e visível — em vez de cada pessoa usar ferramentas avulsas. Trial
  de 14 dias; depois $50/mo por time.
  **🔬 Fronteira:** produto em private beta, categoria emergente
  (workspace humano+IA — mesma família do Raft). Risco de pivot;
  posicionamento e planos podem mudar. Sempre confirmar disponibilidade
  e preço na web antes de recomendar.
  (Web: type.com. Não confundir com type.ai — são produtos diferentes.)

- **[Orquestrador] Buzz** — Workspace open-source (Apache 2.0) onde
  humanos e agentes de IA trabalham juntos nos mesmos espaços.
  **O que faz:** canais, threads, DMs, voz, mídia, repositórios git e
  workflows automatizados num só lugar, sobre o protocolo Nostr (cada
  mensagem/evento é assinado — identidade e auditoria portáveis).
  Agentes entram como membros com identidade criptográfica própria via
  Agent Client Protocol (Claude Code, Codex, goose — model-agnostic).
  Conversa vira plano, código, review e PR sem trocar de ferramenta.
  Posicionado publicamente (Block/Dorsey) como alternativa open-source
  ao Slack e ao GitHub — não como concorrente direto do Microsoft
  Teams, embora esteja na mesma categoria (comunicação de time).
  **Quando usar:** time de engenharia/tecnologia que quer humanos e
  coding agents no mesmo espaço, com dados sob controle próprio e
  workflow de git integrado à conversa.
  **Quando evitar:** time não-técnico (configuração exige dev) ou que precisa
  de produto maduro com suporte comercial. Produto recente (lançado
  julho/2026), developer preview — espere mudanças e instabilidade.
  **O que considerar antes de escolher:**
  - Funciona em cloud (buzz.xyz hospeda relays, grátis) OU self-hosted
    (relay próprio, desktop macOS/Windows/Linux) — decisão de infra.
  - Custo: software e cloud gratuitos hoje (Apache 2.0); agentes usam
    as chaves/assinaturas que o time já tem (model-agnostic).
  - Categoria emergente (workspace humano+IA): concorre com Raft e
    Type; risco de pivot e roadmap em formação.
  (Web: buzz.xyz. GitHub: github.com/block/buzz. Apache 2.0.)


> **Rota de Decisão:** veja `references/CORE/05-rota-decisao.md` — lido SEMPRE,
> conecta perfil → nível → tag → ferramenta em 4 passos.