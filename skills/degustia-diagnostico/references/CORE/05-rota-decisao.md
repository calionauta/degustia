# Rota de decisão: perfil → nível → tag → ferramenta

> Extraído de `references/ferramentas.md`. Leia ANTES do Passo 2 (desenhar soluções),
> junto com `03-priorizacao.md`.

Esta seção conecta os 3 eixos de decisão que a LLM precisa considerar em sequência.
Use como checklist antes de desenhar qualquer recomendação.

## Passo 1: Identificar o perfil do cliente (do transcript)

| Perfil | Capacidade técnica | O que já usa (típico) | Andaime máximo |
|--------|-------------------|----------------------|----------------|
| **Iniciante** | Básica | WhatsApp, Gmail, Google Agenda, Excel | Nível 1 (teste 5 min) |
| **Usuário de IA** | Intermediária | ChatGPT free/Plus, Google Workspace | Nível 2 (configure) |
| **Power user** | Intermediária-Avançada | ChatGPT Plus, Custom GPTs, Zapier | Nível 3 (fluxos) |
| **Técnico** | Avançada | n8n, GitHub, Claude Code, APIs | Nível 4-5 (agentes/self-host) |
| **Time de tech** | Avançada+ | Slack, GitHub, múltiplas ferramentas | Nível 4-5 (orquestração) |

## Passo 2: Mapear a dor para uma tag

| O cliente disse que precisa de... | Tag | Responde a pergunta |
|-----------------------------------|-----|---------------------|
| "escrever textos, resumir, analisar" | `[IA]` | "Qual IA conversacional resolve isso?" |
| "analisar, comparar, pesquisar" | `[Pensamento]` | "Qual ferramenta de pensamento crítico?" |
| "automatizar tarefas repetitivas" | `[Automação]` | "É fluxo determinístico (n8n/Windmill) ou precisa de IA? Precisa de webhooks para integrar?" |
| "um agente que age sozinho" | `[Agente]` | "Precisa de autonomia ou só de um assistente?" |
| "organizar dados" | `[Base]` ou `[Wiki]` | "Dados estruturados ou documentação? Precisa de automações nativas?" |
| "organizar contatos, leads, follow-up, funil ou CRM" | `[Base]` | "O que já usa atende com configuração? Se não, quais candidatos `[Base]` elegíveis cobrem volume, visualizações, captura e automação dentro do orçamento e da capacidade técnica?" |
| "transcrever ou gravar reuniões" | `[Transcrição]` ou `[Vídeo]` | "Há recurso nativo já contratado? Se não, qual candidato gratuito do catálogo cobre plataforma, volume, formato e privacidade antes de subir para plano pago?" |
| "criar posts, imagens" | `[Design]` | "Precisa de consistência de marca?" |
| "agendar redes sociais" | `[Social]` | "Só agendar ou também analisar?" |
| "entender como usam meu site" | `[Analytics]` | "Precisa de dados ou de gravação de tela?" |
| "aparecer em respostas de IA" | `[Marketing]` | "É SEO tradicional ou GEO?" |
| "prospectar clientes B2B" | `[Sales]` | "Outbound manual ou automatizado?" |

## Passo 3: Aplicar a hierarquia de priorização

Antes da ordem abaixo, faça uma **varredura por tag**: reúna ferramentas que o cliente
já usa e todos os candidatos do catálogo nos níveis compatíveis com o perfil. Aplique
requisitos obrigatórios como filtros; depois compare custo, configuração, integração, complexidade
e risco. O relatório continua enxuto; a curadoria interna é que deve ser ampla. Não pule
do problema direto para marcas conhecidas da web.

Sempre nesta ordem (ver `references/CORE/03-priorizacao.md` para detalhes):

```
1. O que o cliente JÁ TEM → configurar feature não usada
   ↓ não resolve?
2. Catálogo pré-selecionado → ferramentas da skill no nível adequado
   ↓ não resolve?
3. Web (exceção) → nicho, Avançada, Fronteira
   ↓ só para perfil técnico
4. 🔬 Experimental → alternativas de alto risco/alto potencial
   (NUNCA no Sutil. Só na alternativa 🔬 do Encorpado, perfil Avançado)
```

## Passo 4: Verificar carga justa + distância certa

Antes de finalizar, verifique:

- **Carga justa** (princípio 8): a solução pesa menos que o problema?
- **Distância certa** (princípio 14): o nível da recomendação está no máximo
  um degrau acima do que o cliente já domina?
- **Toque humano**: a tarefa tem consequência se errar? Incluiu revisão humana?
- **NUNCA pule níveis**: iniciante → Nível 1. Power user → Nível 2-3.
  Só suba quando o atual não resolver.

## Exemplo prático

| Situação | Decisão | Resultado |
|----------|---------|-----------|
| Perfil: iniciante, nunca usou IA
  Dor: "perco 2h/dia respondendo WhatsApp"
  Tag: `[IA]` não é a resposta — é processo
  → Hierarquia: o que já tem?
  → Tem WhatsApp Business? | Passo 1: Iniciante → Nível 1
  Passo 2: Dor de atendimento → tag `[Atendimento]`
  Passo 3: Já tem WhatsApp → configurar Catálogo
  Passo 4: Carga justa ✅ Distância certa ✅ | Recomendar WhatsApp Business
  Catálogo + Respostas Rápidas.
  NÃO recomendar chatbot, API, n8n. |

| Perfil: usa ChatGPT toda semana
  Dor: "repito o mesmo prompt toda vez"
  Tag: `[IA]`
  → Hierarquia: já tem ChatGPT
  → Feature não usada: Custom GPT | Passo 1: Usuário IA → Nível 1b-2
  Passo 2: Dor de repetição → tag `[IA]`
  Passo 3: Já tem → Custom GPT (esticão)
  Passo 4: Carga justa ✅ Distância certa ✅ | Recomendar Custom GPT.
  NÃO recomendar Claude (novo), n8n (salto grande). |
