---
tags: [IA, Automação, Design, Social, Analytics, Base, Wiki, Agenda, Formulário, Vídeo, Transcrição]
andaime: 0
---

# Catálogo de ferramentas — classificação por nível de investimento

> Preços, planos gratuitos e disponibilidade de recursos **mudam com frequência**. Sempre
> confirme na web (WebSearch/WebFetch) o que for citar como preço ou como "tem plano grátis"
> no mês/ano atual. Este catálogo é um guia de *quando usar o quê*, não uma tabela de preços.
>
> Leia também `references/tool-caveats.md` para notas estáveis sobre restrições geográficas
> e planos necessários.

## Padrão de entradas do catálogo

### Tags por tipo de problema

Cada ferramenta tem uma tag `[Tipo]` que classifica *qual problema resolve*,
não qual tecnologia usa. Isso ajuda a LLM a recomendar pela necessidade do
cliente (ex.: "precisa coletar dados" → `[Formulário]`).

| Tag | Resolve | Exemplos |
|-----|---------|----------|
| `[IA]` | Tarefas de linguagem, raciocínio, análise | ChatGPT, Claude, Gemini, Custom GPT, Claude Skill, Cowork, Tag, Workspace Agents, Gemini Managed Agents, Google Opal |
| `[Pensamento]` | Análise crítica, pesquisa, comparação, descoberta de gaps, segunda opinião | Claude Projects, ChatGPT Deep Research, Perplexity, Gemini Notebook (antigo NotebookLM) |
| `[Automação]` | Fluxos determinísticos, integração entre sistemas | Zapier, n8n, Windmill |
| `[Agente]` | Agentes de IA autônomos que atuam em múltiplos canais | Mercury Agent, heypi, PicoClaw |
| `[Orquestrador]` | Plataformas que orquestram agentes e/ou combinam IA com automação | multica.ai 🔬, eigent.ai 🔬, Type 🔬, OpenHands |
| `[Dev]` | Ferramentas para times de desenvolvimento de software | GitHub Projects, RunFusion |
| `[Base]` | Dados estruturados compartilhados | Airtable, Baserow, NocoDB, Pipefy |
| `[Wiki]` | Documentação viva, conhecimento | Notion, OpenKnowledge |
| `[Formulário]` | Coleta de dados de clientes/público | Tally |
| `[Agenda]` | Agendamento de reuniões | Google Agenda Booking Page, Cal.com |
| `[Vídeo]` | Videochamadas e gravação | Google Meet, Cal Video |
| `[Transcrição]` | Registro textual de reuniões | Tactiq, TranscripTonic, transcrição nativa já contratada |
| `[Atendimento]` | Centralização de mensagens de clientes | Chatwoot |
| `[CMS]` | Gerenciamento de conteúdo para sites estáticos | Pages CMS |
| `[Site]` | Publicação de sites/páginas web | Notion (Notion Sites), Carrd, Wix, Lovable, v0, Shopify |
| `[E-commerce]` | Loja online com pagamento, inventory e logística | Shopify, Wix, Hostinger, Nuvemshop, Loja Integrada, Yampi, Cartpanda |
| `[Pagamento]` | Recebimento de pagamentos (checkout, PIX, cartão, boleto, infoproduto) | Kiwify, Hotmart, Stripe |
| `[Gateway]` | Proxy, roteamento e governança entre agentes e sistemas | Executor, Bifrost, OpenTag |
| `[Browser]` | Navegação web automatizada e anti-detecção para agentes (scraping, QA com WAF, SERPs) | camofox-browser |
| `[SEO]` | Pesquisa e análise de SEO, palavras-chave, backlinks | OpenSEO |
| `[Design]` | Criação de imagens, vídeos e conteúdo visual para redes sociais e marca | Canva, Microsoft Designer, Adobe Firefly, Ideogram |
| `[Social]` | Agendamento e gestão de postagens em redes sociais | Buffer, Metricool, Later, Postiz, Postmill, Fedica, Typefully |
| `[Analytics]` | Análise de produto, métricas de usuário, gravação de tela, experimentos | PostHog |
| `[Marketing]` | Automação de marketing, SEO em IA (GEO), engajamento em comunidades | CrowdReply, Hermoso |
| `[Sales]` | Automação de vendas B2B, prospecção, outreach | Explee (AutoGTM) |

### Campos de cada entrada

| Campo | Obrigatório | Para quê |
|-------|-------------|----------|
| `**O que faz**` | Sim | Propósito central em 1–2 linhas |
| `**Quando usar**` | Sim | Cenário ideal — é o que decide a recomendação |
| `**Diferencial**` | Não | Só quando há alternativa direta no mesmo nível |
| `**Quando evitar**` | Não | Só quando há armadilhas conhecidas (preço, limitação técnica, região) |

## Disciplina de seleção

1. Mapeie a dor para uma ou mais tags.
2. Reúna **todos** os candidatos elegíveis: o que o cliente já usa (Nível 1a) + skills/assistentes da mesma ferramenta (Nível 1b) + entradas do catálogo nos níveis compatíveis com perfil, orçamento e capacidade técnica.
3. Aplique requisitos obrigatórios do caso (volume, plataforma, integrações, compliance, idioma, jurisdição) como filtros duros — descarte quem não atende.
4. Compare os sobreviventes por custo, configuração, integração, complexidade e risco. Prefira o que ganha em mais critérios; empate → menor custo.
5. Só pesquise ferramentas novas na web se os candidatos do catálogo não cobrirem todos os requisitos obrigatórios. Documente qual lacuna concreta justificou a busca.
6. Mostre apenas as melhores opções no relatório (máximo 3–7 ferramentas), mas não confunda relatório enxuto com curadoria incompleta.

## Antes da árvore: é ferramenta ou processo?

Pergunte: a origem dessa dor é falta de ferramenta ou pode ser processo/burocracia?
Se o transcript indicar processo confuso, burocracia, retrabalho por falta de clareza
ou "jeito que sempre foi feito", considere o **Bônus de Processo e Cultura**
(ver SKILL.md Passo 2.5 e `references/bonus-processo.md`) como complemento — ele pode
ser apresentado antes, depois, ou no lugar de uma recomendação de ferramenta quando a
natureza do problema for claramente de processo.

**Regra:** se a dor for de processo, o experimento seguro para falhar é a recomendação
principal; a ferramenta é coadjuvante. Se a dor for de ferramenta, siga a árvore abaixo
normalmente.

## Avaliação: execução ou pensamento? estocástico ou determinístico?

Antes de escolher ferramentas, duas perguntas em sequência:

**Pergunta 1: A tarefa é de EXECUÇÃO (fazer algo acontecer) ou de PENSAMENTO (analisar/decidir)?**
- **Execução** → segue para a pergunta 2 (estocástico vs. determinístico)
- **Pensamento** → modelos de IA com capacidade crítica + ferramentas de pesquisa. O valor está no questionamento, não na velocidade. Nestes casos, o "toque humano" (validação humana) é especialmente importante — a IA amplia o repertório, mas a decisão final é da pessoa.

**Pergunta 2: A tarefa precisa de julgamento/nuance (estocástico) ou de regras fixas/previsibilidade (determinístico)?**

| A tarefa… | Então prefira… | Categoria |
|---|---|---|
| Varia a cada execução, precisa de contexto, tom, julgamento | **IA** (modelo de linguagem) — flexível, mas mais cara por execução | Estocástico |
| Mesma estrutura, regras bem definidas, passos fixos | **Automação** (workflow/script) — mais barata, previsível, zero alucinação | Determinístico |
| Parte análise, parte ação | **IA + automação** combinados — IA decide/analisa, automação executa | Híbrido |

**Regra de token:** automação custa quase zero por execução depois de configurada.
IA custa token a cada chamada. Para tarefas de alto volume, automação SEMPRE vence.
Para tarefas de baixo volume que exigem nuance, IA é a escolha certa.

**Custo real: configuração + operação.** A escolha não é só técnica — é econômica:

| | IA (prompt) | Automação (workflow/API) |
|---|---|---|
| configuração | Minutos (escrever um prompt) | Horas/dias (configurar integrações) |
| Custo por execução | Médio-alto (cada chamada gasta token) | Quase zero (API calls são baratas) |
| Velocidade de entrega | Imediata | Depende do configuração |
| Melhor para | Volume baixo-médio, tarefas que mudam | Volume alto, tarefas estáveis |

**Ponto de virada:** se a tarefa se repete +20x/semana, a automação se paga em semanas
de economia de token. Se é <5x/semana, a IA via prompt é mais barata no custo total
(configuração + operação).

**Para clientes que já têm ChatGPT ou Claude:** a IA é ainda mais vantagem porque o
custo de configuração é ZERO (já tem a ferramenta e sabe usar). Só considere automação se
o volume for alto OU se a tarefa exigir integração com sistemas que o chat não alcança.
A automação pode ser mais barata por execução, mas NÃO é mais rápida de aplicar para
quem já está dentro do ecossistema de IA de chat.

**Exemplos de classificação:**
- "Responder e-mail de reclamação" → estocástico (precisa de tom, contexto, julgamento)
- "Extrair dados de nota fiscal e lançar na planilha" → determinístico (regras fixas)
- "Classificar lead como quente/frio/morno" → determinístico se regras claras,
  estocástico se precisa interpretar texto livre
- "Resumir reunião e enviar para o time" → híbrido (IA resume, automação dispara o e-mail)
- **"Pesquisar concorrentes e comparar suas ofertas com a minha" → Pensamento (IA crítica — o valor está em encontrar o que eu não sabia que existia)**
- **"Revisar um relatório de diagnóstico apontando inconsistências e lacunas" → Pensamento (IA como segundo par de olhos crítico)**
- **"Listar alternativas que ainda não considerei para um problema do cliente" → Pensamento (IA como ampliadora de repertório, não executora)**

## Árvore de decisão

Cada ferramenta está listada no seu **nível de investimento mais comum** — quanto tempo,
dinheiro e aprendizado o cliente precisa comprometer.

```
PASSO 1: A dor é de ferramenta ou de processo/burocracia?
  → Processo → Bônus de Processo e Cultura (SKILL.md Passo 2.5)
  → Ferramenta ↓

PASSO 1.5: A tarefa é de EXECUÇÃO (fazer algo acontecer) ou de PENSAMENTO
           (analisar, questionar, decidir)?
  → Pensamento → IA com capacidade crítica (Nível 1-2) + TOQUE HUMANO
    (validação, decisão final). A IA amplia o repertório, a pessoa decide.
  → Execução → ↓

PASSO 2: A tarefa é estocástica (precisa de IA) ou determinística (dá pra automatizar)?
  → Estocástica → comece pelos Níveis 1-2. Só suba para Nível 4 se precisar
    de agente de time.
  → Determinística → vá para Nível 3 (fluxos). Só suba para Nível 5 se precisar
    de self-host.
  → Híbrida → IA no nível adequado + automação no nível adequado.

PASSO 3: A tarefa de execução tem consequência significativa se errar?
  (envio de e-mail para cliente errado, alteração em dado financeiro,
  resposta pública em canal oficial)
  → Sim → inclua TOQUE HUMANO (revisão antes da execução)
  → Não → pode rodar autônomo

PASSO 4: Qual o nível de investimento que o cliente está disposto a fazer?
  Comece pelo nível mais baixo que resolve o problema. Só suba se não for suficiente.
```
