# Priorização de recomendações — hierarquia oficial

Ordem de prioridade para TODA recomendação no relatório.
Sempre desça um nível apenas se o atual não resolver.

## Critérios de desempate dentro de cada nível

Quando múltiplas opções competem no MESMO nível, use estes critérios em ordem:

| # | Critério | O que preferir | Exemplo |
|---|----------|---------------|---------|
| 1 | **Custo** | Gratuito > Plano gratuito suficiente > Pago acessível > Pago caro | Google Agenda (grátis) > Agendiva (R$ 39/mês) |
| 2 | **Esforço de adoção** | Sem configuração > Configuração simples > Exige apoio técnico | Feature que já tem (0 esforço) > Custom GPT/configuração no que tem (simples) > n8n self-host (exige técnico) |
| 3 | **Já usa** | Ferramenta que o cliente já mencionou > Similar > Nova | ChatGPT (já usa) > Gemini (similar) > Claude (novo) |
| 3.5 | **Consolidação** | Quando a ferramenta já faz parte do ecossistema que o cliente usa (ex: já tem Notion → Notion Sites consolida; já tem Google Workspace → Google Forms/Sites/Sheets consolida), esse critério **concorre com peso 2** (desempata contra custo puro) | Já tem Notion (Plus+) → Notion Sites vale apesar de custar $96/ano vs Carrd $19/ano, pela consolidação |
| 4 | **Complexidade** | Sem código > No-code > Low-code > Código | Custom GPT (sem código) > n8n (no-code) > Python script |
| 5 | **Risco** | Sem consequência > Revisão humana > Autônomo com risco | Sugestão de legenda (baixo risco) > Envio automático de e-mail (médio) > Cobrança (alto) |

**Regra:** comece sempre pela opção que ganha em MAIS critérios. Se empatar, prefira a de menor custo.

**Cobertura obrigatória antes de escolher:** depois de mapear a dor para uma ou mais tags,
monte uma matriz interna com todos os candidatos elegíveis do que o cliente já usa e do
catálogo nos níveis compatíveis com seu perfil. Para cada candidato, registre: requisitos
obrigatórios atendidos, custo, esforço de adoção, integração com o ecossistema atual, adequação técnica
e risco. Elimine quem falhar num requisito obrigatório; ranqueie os demais pelos 5 critérios
acima. Não precisa mostrar a matriz nem todos os candidatos no relatório. Familiaridade da
LLM com uma marca não é critério.

### Exceções ao critério de custo

A regra "prefira gratuito/plano free" tem duas exceções importantes:

| Exceção | Quando aplicar | Exemplo |
|---------|---------------|---------|
| **Já usa paga** | Cliente **já mencionou** que usa uma ferramenta paga no transcript. Neste caso, a recomendação deve priorizar **configurar melhor o que ele já tem**, não trocar por uma gratuita — a menos que o custo seja a dor principal. | Cliente disse "uso o ChatGPT Plus todo dia" → recomendar Custom GPT (na mesma ferramenta), não trocar por Claude ou Gemini grátis. |
| **Perfil técnico + open source** | Cliente tem **capacidade técnica Avançada** (programa, usa Docker, GitHub) e a ferramenta open source **pode ser self-hostada**. Neste caso, o custo do self-host (só infraestrutura, sem licença) pode ser menor que o plano pago da versão cloud — e a preferência por open source pode ser uma vantagem estratégica. | Cliente técnico com orçamento apertado prefere **n8n self-host** (Nível 5, só custo de servidor) a **Zapier Premium** (Nível 3, US$ 30/mês).

> ⚠️ Esta exceção só se aplica quando a **capacidade técnica for Avançada** — consistente com a regra **Cloud-first** na seção "Regras transversais" abaixo. Self-host para perfil não-técnico viola o princípio da carga justa.

## Por que esta hierarquia existe (fundamentação)

A hierarquia abaixo não é arbitrária. Ela reflete pesquisas e frameworks consolidados em 2026:

1. **"Configure before you buy"** (build-vs-buy framework, AI Expert 2026): a sequência correta é comprar ferramenta → configurar → estender com automação → construir customizado. Comprar ferramenta nova antes de configurar o que já existe é o erro mais comum e mais caro. Fonte: `aiexpert.ee/en/articles/build-vs-buy-ai-systems`

2. **Three-Level AI Agent Hierarchy** (Cavanagh 2026): negócios que pulam direto para ferramentas autônomas sem dominar o nível assistente (Skills/Custom GPTs) têm 3x mais taxa de falha. O nível assistente (nível 1 aqui) é obrigatório. Fonte: `ybaws.com/p/three-level-ai-agent-hierarchy-440`

3. **"Start with tools rather than problems" é o erro #1** (Manyforce 2026): a maioria das adoções de IA falha porque começa pela ferramenta em vez de pelo processo. A sequência correta é: documentar processo atual → identificar pontos de atrito → configurar IA no que já existe → medir. Fonte: `manyforce.com/small-business-ai-implementation-guide-2026/`

4. **Microsoft Waza** (2026): framework da Microsoft para avaliar qualidade de skills de IA agentes. Reforça que a qualidade da skill (Custom GPT, Claude Skill) é mensurável e deve ser tratada como parte do processo de configuração, não como ferramenta separada. Fonte: `github.com/microsoft/waza`

Estas fontes justificam por que Skills estão dentro do nível 1 (configuração do que já existe) e não em nível separado.

## Nível 1 · O QUE O CLIENTE JÁ TEM + SKILLS (sempre primeiro)

**Este nível inclui dois subníveis que a LLM deve explorar em sequência, ANTES de
considerar qualquer ferramenta nova:**

### 1a · Configuração básica e features não usadas

Antes de recomendar qualquer ferramenta nova, verifique se o problema pode ser resolvido
com o que o cliente já possui — seja com uma configuração, uma feature não usada,
uma integração nativa, ou um processo interno.

**Exemplos:**
- Já usa Google Workspace? → Google Agenda (Agendamento de horários), Formulários Google,
  Google Sheets + Apps Script, Gemini
- Já usa Notion? → Notion Forms (formulários nativos gravam direto no banco), Notion Sites,
  views/filtros do database que já tem. **Formulário de ingresso/cadastro: se o cliente já
  usa Notion, Notion Forms vem ANTES de Tally/Typeform** — é configurar o que ele já tem.
- Já usa ChatGPT? → configuração de instruções no chat, Scheduled Tasks
- Já usa WhatsApp Business? → Catálogo, Respostas Rápidas, Etiquetas (hoje chamadas de Listas), horário comercial
- Já tem CRM/ERP? → Automação interna do sistema, API disponível, relatórios prontos
- Já tem Instagram? → Agendamento nativo, banco de fotos existente, stories

### 1b · Skills / assistentes configurados (extensão da 1a — mesmo nível)

Depois de explorar configurações básicas, avalie se a ferramenta existente se beneficiaria
de uma Skill / assistente configurado: Custom GPT no ChatGPT, Skills no Claude,
Gems no Gemini. Skills empacotam instruções, exemplos e workflows num assistente
reutilizável — configuração simples, zero código, zero custo novo.

**Por que Skills estão neste nível e não em um separado:** Skills são apenas um passo
a mais na configuração do que o cliente já tem. Não exigem nova ferramenta, nova conta,
novo aprendizado. É o 80% das soluções de automação com IA. Pesquisas de 2026
confirmam que "configure antes de comprar" é a abordagem que mais gera ROI.
A três-level hierarchy de agentes de IA mostra que começar por ferramentas novas
(pular para nível 3) em vez de configurar melhor o que já existe (nível 1) é o erro
mais comum — e triplica a taxa de falha.

**Pergunta-guia completa para nível 1:**
1. "O que o cliente já tem que pode resolver isso só com configuração?"
2. "E se eu criar um Custom GPT / Skill / Gem para tornar essa configuração reutilizável?"
3. "A Skill dá conta ou precisa de integração com sistemas externos?"

**Dica para a LLM:** explore CADA ferramenta que o cliente mencionou no transcript.
Se ele disse "uso ChatGPT", a primeira resposta não é "compre X" — é "primeiro, configure
um Custom GPT no ChatGPT que você já tem". Se ele disse "tenho WhatsApp Business",
ative Catálogo e Respostas Rápidas antes de qualquer recomendação de outro sistema.

**Só suba para o nível 2 se:** a Skill/Custom GPT precisaria de integração com sistemas
externos que ela não alcança, OU o volume é muito alto (+20x/semana), OU a tarefa
é determinística pura (não precisa de IA).

> **Regra Projects free vs Custom GPT (2026):** o **Projects** do ChatGPT está disponível em
> TODOS os planos (inclusive gratuito — até 5 arquivos/projeto, memória persistente entre
> chats do projeto). Para manter tom/estilo de escrita com contexto contínuo, o Projects
> gratuito vem ANTES do Custom GPT, cuja **criação exige plano pago** (Plus ~US$ 20/mês).
> Custom GPT só quando: cliente já paga Plus, precisa de >5 arquivos de conhecimento,
> Actions/API ou publicação na GPT Store. Se sugerir "pagar 1 mês para criar", documente
> que após o cancelamento o GPT continua utilizável mas **não editável** (fonte: help.openai.com,
> jul/2026).

> **Esta regra NÃO é opcional.** Configurar o que já existe (incluindo Skills) vem antes
> de qualquer recomendação de ferramenta nova, incluindo o catálogo.

## Nível 2 · CATÁLOGO PRÉ-SELECIONADO (ferramentas da skill)

Quando o nível 1 não resolve, use as ferramentas do catálogo curado da skill em
`references/ferramentas.md`. São ferramentas verificadas pela Cali, com casos de uso,
diferenciais e limitações documentados.

**Regras:**
- Essas ferramentas EXIGEM adoção: nova conta, novo aprendizado, possível novo custo
- NUNCA recomende self-host (Nível 5 no catálogo) para clientes com capacidade técnica
  Básica ou Intermediária
- Cloud primeiro, self-host só para capacidade Avançada
- Se uma ferramenta do catálogo não se encaixar perfeitamente, considere combiná-la
  com uma Skill do nível 1b (ex.: n8n + Custom GPT)
- Antes de partir para a web, compare todos os candidatos das tags relevantes nos níveis compatíveis com o perfil. Só abra descoberta web quando nenhum candidato elegível atender todos os requisitos obrigatórios; registre qual lacuna concreta justificou a busca.

## Nível 3 · FERRAMENTAS DESCOBERTAS NA WEB (exceção — incluindo nicho)

A pesquisa web (Passo 1.5) continua sendo essencial para descobrir ferramentas de nicho
específicas para o segmento do cliente (ex.: sistema para confeitaria, CRM para estética,
agenda para clínicas). Elas são válidas e importantes — mas vão neste nível.

Se os níveis 1 e 2 juntos não resolverem o problema do cliente, a LLM PODE
recomendar como principal uma ferramenta descoberta via websearch — desde que
passe **todos** os critérios de confiança abaixo:

| # | Critério | Pergunta-guia |
|---|----------|---------------|
| 1 | **Atual** | Evidência de uso nos últimos 3 meses em fontes confiáveis |
| 2 | **Autosserviço** | O fluxo principal (criar/editar/usar o core) é point-and-click no navegador, sem exigir código, instalação, API key, ou tutorial — como um formulário ou painel. Se o core exige CLI, deploy, integração com código ou configuração técnica antes do primeiro uso, reprova. |
| 3 | **Custo acessível** | Plano gratuito ou cabe no orçamento do cliente |
| 4 | **Integrável** | Conecta-se com o que o cliente já usa |
| 5 | **Disponível no Brasil** | Funciona em português, sem bloqueio regional |

Se falhar em 2+ critérios, não recomende.

**Onde colocar ferramentas web no relatório:**
- **Alternativa 📈 Avançada** — se for mais potente que a recomendação principal
- **Alternativa 🔬 Fronteira** — se for experimental, de nicho, ou para perfil técnico
- **Seção "O Que Pode Vir Depois"** — se for um movimento maior
- **Excepcionalmente como principal** — só se níveis 1-3 não resolverem

> ⚠️ Na prática, mais de 99% dos casos se resolvem nos níveis 1 e 2.

## Mapa visual da hierarquia

```
                      ┌───────────────────────────────────┐
                      │  1. O que o cliente já tem        │ ← SEMPRE primeiro
                      │  ├─ 1a. Configurar feature não    │
                      │  │     usada, processo, integração│
                      │  └─ 1b. Skill/assistente para     │ ← extensão grátis
                      │         empacotar a configuração  │    da 1a (mesmo nível)
                      └───────────────┬───────────────────┘
                                      │ não resolve?
                                      ▼
                      ┌───────────────────────────────────┐
                      │  2. Catálogo pré-selecionado       │ ← novas ferramentas
                      │  (ferramentas.md)                  │    (requer adoção)
                      └───────────────┬───────────────────┘
                                      │ não resolve?
                                      ▼
                      ┌───────────────────────────────────┐
                      │  3. Web (exceção)                  │ ← nicho, Avançada/
                      │  (inclui nicho, Avançada,          │    Fronteira
                      │   Fronteira; passar 5 critérios)   │
                      └───────────────────────────────────┘
```

## Regras transversais (aplicam-se a todos os níveis)

| Regra | Detalhe |
|-------|---------|
| **Carga justa** | A solução não pode pesar mais que o problema (ver `references/principio-carga-justa.md`) |
| **Cloud-first** | Self-host só se capacidade técnica Avançada |
| **Verifique fatos antes de perguntar** | Se houver dúvida sobre recurso, plano, limite, gravação, transcrição ou integração, pesquise a documentação oficial neste turno. NUNCA pergunte ao usuário algo verificável na web. |
| **Capacidade suficiente antes de upgrade** | Em qualquer categoria, priorize nesta ordem: recurso já contratado e suficiente > opção gratuita do catálogo que cobre requisitos e volume > opção paga. Suba de custo somente quando documentar qual limite ou requisito inviabilizou as opções anteriores. |
| **Verifique integrações** | Nunca afirme que duas ferramentas se integram sem pesquisar na web. Se não houver integração nativa, mencione que requer middleware (n8n, Zapier, Windmill) — ou implementação pela consultoria (upsell Projeto, runtime dagnats), quando o cliente prefere terceirizar em vez de operar ferramenta DIY |
| **Menos é mais** | Máximo 3-7 ferramentas por relatório. Não vire "sopa de ferramentas" |
| **Primeiro passo em minutos** | Toda recomendação deve ter uma **ação de prova imediata** (Dica Rápida): UMA coisa concreta para testar agora, sem prometer tempo ("5 min", "10 min") — LLMs erram estimativas. |
| **Nomes oficiais PT-BR** | Use o nome oficial brasileiro quando existir (ex.: "Agendamento de horários", "Formulários Google") |
| **Ferramentas de desenvolvimento** | Codex, Claude Code, Cursor, OpenCode são para perfil técnico avançado. Só recomende em 🔬 Fronteira ou "O Que Pode Vir Depois", com aviso explícito |
| **Pesquisa web de nicho** | A pesquisa web (Passo 1.5) continua válida para descobrir ferramentas de nicho do segmento do cliente. Elas entram no nível 4 (Avançada/Fronteira), ou no catálogo se você (Cali) decidir adicioná-las após verificação manual |
| **Paridade de alternativas** | Antes de fechar UMA ferramenta, compare com as alternativas diretas da MESMA tag/categoria (catálogo + web). Se escolheu um CMS, cite e compare com os outros CMSs viáveis do catálogo (ex.: Carrd vs Lovable vs Pages CMS). NUNCA recomende a primeira que apareceu sem verificar se existe alternativa comparável que ganhe em custo, esforço ou integração. A alternativa escolhida deve vencer a comparação, não apenas existir. |
| **Visibilidade da alternativa por consolidação** | Quando a recomendação principal NÃO é uma ferramenta que o cliente já usa, MAS existe uma alternativa viável na MESMA tag onde o cliente já vive (ex: cliente tem Notion → Notion Sites é alternativa ao Carrd), mencione em **1 linha curta** na seção Mão na massa: `Alternativa se você já usa [X]: [Y] — [custo], [compensação principal].` Limite: máximo 1 alternativa "consolidação" por recomendação principal (evita sopa). Propósito: empoderar o cliente a preferir consolidação em vez de seguir só o ranking de custo, sem expandir a estrutura do card. |
| **Encadeamento de dores** | Depois de mapear as dores individuais, pergunte: estas dores formam um FLUXO? Se o cliente tem (pagamento → registro de aluno → acolhida → presença em encontros → renovação), verifique se uma automação conecta etapas (webhook de pagamento cria o registro no CRM; relatório do Zoom atualiza a presença; dados acumulados geram padrões de re-engajamento). Dores que se encadeiam NÃO devem virar ferramentas isoladas — recomende o fluxo, não só as peças. |
| **Verificação de extração de dados** | Antes de prometer "importar/extrair dados de X", confirme que X exporta de forma estruturada ou tem API. Ferramentas com dados travados (ex.: WhatsApp tem criptografia ponta a ponta e NÃO exporta conversa programaticamente; o export manual por e-mail é limitado) NÃO podem alimentar automação. Se a extração não existir, diga honestamente e recomende o caminho manual ou a API paga — nunca invente capacidade. |

