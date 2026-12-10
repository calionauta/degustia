# Caveats de ferramentas — notas estáveis (não mudam com frequência)

> Este arquivo contém observações duradouras sobre ferramentas que a LLM deve conhecer
> ao recomendar. Itens aqui são verificados manualmente pela Cali e mudam com pouca
> frequência. Para preços, planos e disponibilidade atual, SEMPRE use WebSearch.

## Geral

- Nenhuma ferramenta aqui é exclusiva ou obrigatória. A escolha depende do ecossistema
  do cliente, capacidade técnica e orçamento.
- Clientes brasileiros: muitos recursos "Enterprise" ou "US-only" não estão disponíveis
  no Brasil. Sempre confirme na web antes de recomendar.

## Google Gemini

- **Gemini Spark:** US-only, disponível apenas para "Google AI Ultra subscribers over
  18 in the United States". Não recomendar para clientes brasileiros. Usar **Gemini
  Chat + Gems** como alternativa.
- **Google Opal:** Produto do Google Labs (estável, mas Labs — projetos podem ser
  descontinuados como qualquer produto Google). Atualmente gratuito, mas projetos
  Labs podem mudar de preço ou modelo. **Não confundir com ferramentas de
  automação tradicionais (n8n, Zapier)** — Opal não tem integrações externas
  via API, não recebe webhooks, não escala para produção. Serve para fluxos
  internos do ecossistema Google. Sempre confirmar disponibilidade e plano
  atualizados na web.

## Claude (Anthropic)

- **Claude Tag:** Disponível em beta desde junho/2026. Requer Claude Team ou Enterprise.
  Funciona dentro do Slack. Alternativa aos ChatGPT Workspace Agents e Gemini
  Managed Agents.
- **Claude Cowork:** Funciona no plano Claude Pro (individual) e Team/Enterprise.
  Disponível no Brasil.
- **Claude Code:** Não listado nas camadas atuais — é ferramenta de desenvolvimento,
  não de diagnóstico de IA para negócios.

## ChatGPT (OpenAI)

- **ChatGPT Workspace Agents:** Disponível desde abril/2026 em research preview para
  ChatGPT Business, Enterprise, Edu. Evolução dos Custom GPTs. OpenAI planeja
  depreciar Custom GPTs para organizações. Alternativa ao Claude Tag e Gemini
  Managed Agents.
- **ChatGPT Work:** Plano Team (US$ 25/mês) e Enterprise (preço sob consulta).
  Disponível no Brasil via web.

## Google Workspace

- **Gemini Managed Agents:** Categoria apresentada no Google I/O 2026. Requer
  Google Workspace Enterprise (preço sob consulta). Uso free não disponível.
  Integração nativa com Gmail, Drive, Calendar e Docs. Alternativa Google a
  Claude Tag e ChatGPT Workspace Agents. Funciona via Google Chat (@menção
  em espaços e canais). Verificar disponibilidade no Brasil — recursos
  Enterprise às vezes chegam depois no país.

## Zoom (relatório de participantes e webhooks)

- **Relatório de participantes (CSV) exige plano PAGO (Pro+).** O "Meeting and
  webinar history report" (quem entrou, e-mail, hora de entrada/saída) só está
  disponível em contas Pro, Business, Enterprise, Education ou API. No plano
  free, o Zoom NÃO disponibiliza relatório de presença.
- **API "past meeting participants" exige conta paga (Pro+).** Webhooks de
  eventos básicos (meeting.started/ended) funcionam, mas dados de participantes
  e relatórios via API exigem plano pago. Nunca prometa "exportar CSV do Zoom"
  ou "API do Zoom" para cliente em plano free.
- **Quando sugerir Zoom:** cliente já paga Zoom Pro (US$ ~15/mês) ou topo para
  pagar. Se não, prefira Google Meet + anotação manual ou Google Workspace pago.

## Google Meet (relatório de presença)

- **Relatório de presença exige Google Workspace pago** (Business Standard+,
  Business Plus ou Education), ativado por admin (organizador recebe após a
  reunião). No plano pessoal gratuito (gmail.com), não há relatório de
  participantes.
- **Transcrição e gravação** também exigem planos premium (Business Standard+,
  Workspace Individual, Google One 2TB+). No free, use Tactiq/TranscripTonic.

## Google Forms → Notion (integração)

- **Não existe integração nativa** entre Google Forms e Notion. O Forms salva
  respostas nativamente no Google Sheets (destino de respostas). Para o Notion:
  - **Caminho A (preferencial, cliente já usa Notion):** **Notion Forms** —
    grátis em todos os planos, gravam direto em databases, link público
    "Anyone on the web", sem dependência externa.
  - **Caminho B (precisa de conditional logic ou payments, cliente usa
    Notion):** **Tally** — grátis, partner oficial Notion com integração
    nativa e sync em tempo real. Tally entrega conditional logic e
    payments grátis (o que Notion Forms só tem em plano Business+). Ver
    Princípio 18.
  - **Caminho C (cliente não usa Notion, ou workflow complexo):**
    middleware open-source self-hosted (n8n, Activepieces) criando
    registro no Notion a partir de nova linha no Google Sheets. Sem SaaS
    pago, sem mensalidade.
- **Notion × Google Sheets:** o Notion pode EMBUTIR a planilha do Google
  (embed via conexão Google Drive) e exibi-la, mas não sincroniza como banco
  de dados nativo. Para sync bidirecional genuíno sem SaaS pago, use
  middleware (n8n/Activepieces) self-hosted.
- **Conectores one-feature pagos (evitar):** serviços SaaS que cobram por
  uma única feature que pode ser resolvida nativamente (Notion Forms,
  Tally) ou com middleware open-source. Detecte pelo padrão (Princípio 18),
  não por lista de marcas. Só indique se o cliente pedir explicitamente
  e estiver ciente do custo recorrente.
- **Regra de ouro:** nunca afirme "Google Forms conecta direto no Notion" nem
  "No Notion, digite /google sheets para criar tabela automática". Pesquise a
  integração no momento e descreva o caminho real (Forms → Sheets → embed/
  middleware, ou Notion Forms nativo, ou Tally).

## Automação low-code

- **n8n:** Cloud SEM plano gratuito permanente — só trial de 14 dias; Starter
  €20/mês anual (2.500 execuções), Pro €50/mês. O que é gratuito é a
  Community Edition auto-hospedada. Bem estabelecido no Brasil, comunidade
  ativa.
- **Activepieces:** Open-source (MIT). Cloud Free US$ 0 permanente (1.000
  créditos/mês, fluxos ilimitados, até 5 usuários) + self-host ilimitado.
  Único dos orquestradores open-source aqui com cloud grátis permanente.
  Passo de IA consome de 2 a 20 créditos por run; sem BYO AI keys (feature
  Plus+). 775 integrações.
- **Zapier:** Plans starting at US$ 19.99/mês. Sem versão self-host. Mais caro em
  escala que n8n, mas zero configuração técnica.
- **Windmill:** Open-source. Self-host ou cloud. Requer mais conhecimento técnico
  que n8n.
- **Chatwoot:** Open-source (MIT). Versão cloud gratuita limitada, self-host grátis.
  Alternativa a Intercom/Zendesk. Útil quando o problema é desorganização de canais
  de atendimento, não automação de tarefas. Tem AI assistant (Captain) integrado.

## Self-host (open-source)

- **NocoDB:** Self-host é grátis (AGPL-3.0) via Docker, sem limites arbitrários de registros. Cloud gratuita: 50k records, 100k API calls/mês. Requer banco SQL (MySQL/PostgreSQL) existente — ao contrário de Airtable/Baserow que criam a base do zero. Verificar preços da cloud paga na web.

### Agentes open-source

- **Mercury Agent:** MIT license. Instalação via npm ou binary. Roda local ou em
  servidor. Alternativa open-source a Claude Code / OpenAI Codex.
  **Cloud vs self-host:** versão cloud disponível (Nível 4) e self-host (Nível 5).
  A cloud é paga e mais simples; o self-host é grátis mas exige conhecimento
  técnico (npm/node, Docker, configuração de bots nos canais).
  **Canais:** Slack (bot por canal com @menção e DM), Discord (comandos via bot),
  Telegram (mensagens diretas), Signal, CLI.
  **Limitação:** não tem UI visual — toda configuração é via CLI.
  Documentação nem sempre atualizada (projeto open-source).
  **Quando evitar:** cliente não-técnico que não usa terminal — prefira Mercury
  Agent cloud ou um SaaS com UI.
- **heypi:** MIT license. Framework TypeScript para agente de chat multi-usuário.
  **O que faz:** um agente que todo o time vê e usa no mesmo canal do Slack,
  Discord ou Telegram — com aprovações para ações sensíveis e trilha de
  auditoria.
  **Canais:** Slack, Discord e Telegram — o mesmo agente compartilhado no canal
  da equipe.
  **Diferencial:** multi-usuário por design (diferente de assistentes
  single-player como ChatGPT/Claude). Inclui aprovações, auditoria e painel
  admin.
  **Limitação:** auto-hospedado (não tem versão cloud). Requer Node.js + SQLite.
  **Quando evitar:** profissional individual (sem equipe) — prefira assistentes
  single-player. Cliente sem capacidade técnica para Node.js/Docker.

### 🔬 Experimental

- **multica.ai:** 🔬 Experimental. Posicionamento e planos mudam com frequência — sempre confirmar na web. Exige capacidade técnica Avançada. Listada em `ferramentas/experimental.md`.
- **eigent.ai:** 🔬 Experimental. Posicionamento e planos mudam com frequência — sempre confirmar na web. Exige capacidade técnica Avançada. Listada em `ferramentas/experimental.md`.

## Design e criação visual

- **Canva:** O Brand Kit completo (até 100 marcas) é exclusivo do Canva Pro (~US$13/mês).
  O plano gratuito não permite salvar fontes customizadas nem gerar imagens com IA
  (Magic Media). Sempre mencionar a limitação do plano gratuito.
- **Microsoft Designer:** Gratuito com créditos diários de IA. A qualidade das imagens
  geradas e dos templates melhora com o tempo — sempre confirmar capacidade atual
  na web.
- **Adobe Firefly:** O plano gratuito tem créditos generativos mensais limitados. O
  plano Premium (~US$5/mês) aumenta os créditos. Incluso em planos Creative Cloud.
  O Firefly é melhor como ferramenta de edição (expandir fundo, adicionar objetos)
  do que como gerador standalone de posts — prefira Canva para criação do zero.
- **Ideogram:** Imagens geradas no plano gratuito são PÚBLICAS (aparecem na galeria
  da comunidade). Planos pagos (Basic ~US$7/mês, Plus ~US$20/mês) oferecem imagens
  privadas. Não é self-hostable. Disponível no Brasil via web.

## Agendamento de redes sociais (Schedulers)

- **Buffer:** Modelo pague-por-canal (US$ 5-6/canal/mês). Para quem gerencia 1
  Instagram + 1 LinkedIn, sai ~US$ 10-12/mês no plano pago. Plano free: 3 canais,
  10 posts/canal.
- **Metricool:** Cobra por marca/perfil, não por canal. Starter ~US$ 20/mês para
  1 marca com até 10 perfis de redes. Plano gratuito muito generoso (1 marca,
  50 posts/mês, analytics básico).
- **Later:** Planos por "Social Sets" (conjuntos de perfis). Starter ~US$ 18-25/mês
  para 1 perfil de cada rede. Focado em Instagram.
- **Postiz:** Self-host é grátis (AGPL-3.0) via Docker. Cloud a partir de
  ~US$ 29/mês. Requer conhecimento técnico para self-host (Docker, banco de dados,
  chaves de API).
- **Fedica:** Plano free generoso (10 contas, posts ilimitados, 10 posts agendados).
  Suporta redes federadas (Mastodon, Bluesky, Pixelfed). Analytics incluso no free.
  Sem self-host. Verificar precos e disponibilidade no Brasil na web.
- **Disponibilidade no Brasil:** todas funcionam no Brasil. Metricool tem melhor
  suporte a português na interface. Buffer e Later são em inglês.
- **Regra:** para cliente não-técnico no Brasil, prefira Metricool (analytics +
  português) ou Buffer (simplicidade). Postiz self-host só para capacidade
  técnica Avançada.

## Analytics e dados

- **PostHog:** Self-host é possível (open-source, MIT) mas o fabricante NÃO recomenda para
  produção devido à complexidade de infraestrutura (requer Kafka, ClickHouse, Redis,
  PostgreSQL). Para a maioria dos casos, prefira a cloud gratuita (1M eventos/mês).
  O AI Assistant (PostHog AI) está disponível no plano free com 500 créditos/mês.
  Planos pagos são usage-based (sem custo por assento).

## Marketing e vendas

- **CrowdReply:** Focado em GEO (Generative Engine Optimization) — otimizar para aparecer
  em respostas de IA como ChatGPT, Perplexity e Google AI Overviews. Disponível no Brasil
  via web. Planos a partir de US$ 99/mês — não é ferramenta de teste gratuito.
- **Explee (AutoGTM):** A ferramenta original de vídeos animados (Explee) foi descontinuada/
  pivotada para AutoGTM (automação de outbound B2B). Sem plano gratuito — apenas trial
  de US$ 30 em créditos. Modelo pay-per-lead (~US$ 1-15/lead). Disponível no Brasil via web.

## Bases de dados e gestão visual

- **Airtable:** Webhook incoming (receber dados de ferramentas como Cal.com) requer
  plano Pro ou Enterprise (~US$20/mês por membro+). Para receber webhooks no free,
  use n8n como intermediário.
- **Pipefy:** Plano free tem limite baixo de automações (~15 jobs/mês). Para quem
  precisa de automações frequentes, o plano Team é necessário.
- **Baserow:** View Kanban não está disponível no plano cloud gratuito — apenas nos
  planos Premium/Advanced e no self-host. Verificar se o Kanban está incluso na versão
  self-host gratuita ou só nos planos pagos.
- **NocoDB:** Não possui builder de automações visuais. O propósito é ser camada de
  dados + API — automações multi-etapa exigem ferramenta externa (n8n, Zapier).
- **NocoBase:** É self-host obrigatório (Docker). A versão cloud (nocobase.com) existe
  mas o produto foi desenhado para auto-hospedagem. Verificar disponibilidade de plano
  cloud gratuito na web.

## Ferramentas experimentais (🔬 Fronteira)

- Ferramentas na seção "Alternativas técnicas experimentais" são de alto risco e alto
  potencial. Só recomendar para perfis com capacidade técnica Avançada ou times de
  tecnologia. NUNCA incluir no relatório Sutil.

## Hosting e IA-builder — plano free vs uso comercial

- **Vercel Hobby (free) NÃO cobre uso comercial.** ToS: "You shall only use the Services under a Hobby plan for your personal or non-commercial use" — site que vende produto/serviço ou processa pagamento NÃO se enquadra. IA-builders que fazem deploy na Vercel (v0, Lovable, Bolt) herdam essa restrição no plano free.
- **Lista de verificação de host** (atualizar a cada relatório com websearch ao vivo):
  - Vercel Hobby — não comercial
  - Cloudflare Pages — comercial permitido no free
  - Netlify free — comercial permitido no free
  - Render free — comercial permitido com cold start
  - GitHub Pages — comercial permitido
- **Regra:** se a alternativa usa host com restrição comercial, SEMPRE citar a restrição no `descricao`; se o free permite comercial, isso é diferencial a citar.

## Reputação ReclameAqui — selo vs score

O ReclameAqui tem dois conceitos distintos: o **score de reputação** (nota média 0–10 dos últimos 6 meses) e o **selo RA1000** (badge de excelência, conferido a no máx. 1.000 empresas/ano em alguns segmentos). Ao comparar plataformas, cite AMBOS e nunca assuma hierarquia sem checar.

- **Eduzz** — tem AMBOS: nota 8,3 + selo RA1000 (reputação máxima).
- **Kiwify** — nota 8,1 e reputação Ótimo, mas NÃO tem selo RA1000.
- Nunca chame a reputação de uma plataforma de "inferior" por causa do score sem mencionar o selo da outra.

## Preço com geo-localização (n8n, Notion, Stripe...)

Algumas ferramentas globais ajustam o preço exibido em BRL quando o site é acessado de IP BR, mas a **cobrança oficial** continua na moeda original (EUR/USD). Ex.: n8n Cloud mostra ≈R$ 130/mês por IP BR, mas o preço oficial é €20/mês; Notion Sites mostra US$ 10/mês para domínio próprio.

**Contexto interno (a LLM precisa saber, o cliente NÃO):** o site pode exibir R$ por geo-localização, mas a cobrança é na moeda original. Por isso a LLM confunde se vir "R$" e assume pagamento em BRL — não assuma; o preço é o oficial.

**No report, mostre apenas:** o preço OFICIAL + uma nota curta de **conversão simples** (sem explicar o mecanismo do IP). Ex.: `€20/mês (≈R$ 130/mês pelo câmbio de hoje)`. A explicação "o site exibe R$ aproximado quando acessado de IP BR" é **comportamento do vendor, não informação útil pra decisão** — confundiria o cliente (e ele quer saber quanto vai pagar, não como o site detecta país).

- **NÃO** hardcode o R$ convertido no JSON (cotação oscila). Use a conversão como nota curta e mencione que é pelo câmbio de hoje.
- **Airtable** mostra "US$ 20/mês (Team)" — sem inventar conversão.

## ChatGPT — Projects antes de Custom GPT

Se o cliente NÃO paga ChatGPT e a tarefa é manter tom/estilo de escrita com contexto persistente: o **Projects do ChatGPT** (gratuito, todos os planos; até 5 arquivos; memória entre chats) vem ANTES do **Custom GPT** (criação exige Plus ~US$ 20/mês). Custom GPT só quando: cliente já paga Plus, precisa de >5 arquivos de conhecimento, Actions/API ou publicação na loja. Estratégia "pagar 1 mês para criar e cancelar" é válida — o GPT continua funcionando, mas SEM edição posterior; documente essa limitação se sugerir o caminho.

## Planos que não incluem o que parecem incluir

- **Wix Matriz (R$ 22/mês):** tem landing page + domínio, mas NÃO tem checkout/pagamentos — exige plano Business (R$ 100+/mês) ou Wix Payments à parte. Substitui só a landing page; a plataforma de pagamento continua separada.
- **Notion Sites:** grátis com subdomínio *.notion.site; domínio próprio exige plano pago (US$ 10/mês mensal ou US$ 96/ano) + add-on. Controle limitado de layout — pouco adequado para landing de vendas otimizada para conversão.
