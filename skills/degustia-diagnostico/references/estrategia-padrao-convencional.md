# Estratégia: Padrão Convencional

> Arquétipo A (Conventional Standard) — voltado para recomendações de ferramentas.

## Filosofia

Use o caminho mais familiar e estabelecido. A IA no modo mais previsível: prompt, Custom GPT, Skill, Gem. A pergunta-guia é: **"qual a versão mais familiar de IA para este problema?"**

## Quando usar como alternativa

- O cliente já usa a ferramenta base (ChatGPT, Claude, Gemini)
- A tarefa exige cognição (interpretação, resumo, geração)
- O volume é baixo a médio (<20x/semana)
- O configuração precisa ser rápido (minutos, não horas)
- A tarefa precisa de julgamento/nuance, não de regras fixas

## Regra: Skills são a forma primária de automação com IA

Skills (Custom GPT, Claude Skill, Gem) são a principal recomendação desta estratégia — acima de n8n, Zapier ou Windmill. Uma Skill empacota instruções, tom de voz e conhecimento num assistente que o cliente usa sem repetir contexto. configuração em minutos, custo zero (se já tem a ferramenta base).

**Quando uma Skill é a resposta certa:**
- A tarefa envolve linguagem, tom, raciocínio ou conhecimento do negócio
- O cliente já usa a IA base (ChatGPT/Claude/Gemini)
- A tarefa se repete e se beneficiaria de contexto fixo
- configuração precisa ser rápido

**Quando subir para automação (workflow):**
- A tarefa exige integração com APIs/sistemas externos
- Volume alto (+20x/semana) — o custo por execução da IA fica alto
- A tarefa é determinística pura (não precisa de IA)

## Processo

1. Identifique qual ferramenta de IA o cliente já tem ou conhece
2. **Sempre avalie primeiro se uma Skill (Custom GPT / Claude Skill / Gem) resolve** — é mais simples e mais barato que qualquer automação
3. Determine se a tarefa cabe em um prompt salvo (Skill)
4. Se repetir em horário fixo: Scheduled Task
5. Se precisar de contexto longo: Claude Project / ChatGPT Workspace
6. Sempre inclua TOQUE_HUMANO em tarefas com consequência significativa

## Exemplos

| Dor | Padrão Convencional |
|-----|---------------------|
| "Perco 2h/dia respondendo orçamento" | Custom GPT com catálogo de preços e tom de resposta. Cola a pergunta, ele responde, confere e envia. |
| "Relatório semanal leva 3h" | Scheduled Task no ChatGPT — toda sexta às 17h ele gera o resumo dos dados da semana. |
| "Esqueço tom da marca em e-mails" | Skill no Claude com exemplos de e-mails anteriores. Ativa com um atalho. |
| "Análise de contrato demora" | Claude Project com knowledge base de contratos anteriores. Pede análise em linguagem natural. |
| "Preciso manter tom de voz consistente com clientes" | Custom GPT com exemplos de comunicações anteriores, lista de serviços e regras de tom. O cliente copia o contexto, a IA responde no tom certo. |

## Como apresentar no relatório

A LLM usa esta estratégia como base para gerar a **Recomendação Principal (híbrida)**. Ela não aparece como label separado no relatório — seus traços são incorporados na recomendação.

Efeito esperado: a recomendação principal usa ferramentas que o cliente já conhece, com configuração em minutos.

## Limitações

- Depende de a pessoa lembrar de usar (não é automático)
- Custo por execução (cada chamada gasta token)
- Não escala bem para volume alto sem Scheduled Tasks
- A IA pode alucinar — requer confirmação humana

## Relação com as outras estratégias

- **Simplicidade Radical** resolve sem IA nenhuma
- **Padrão Convencional** adiciona IA no nível mais acessível
- **Fronteira** automatiza o fluxo inteiro com tecnologia ainda experimental, removendo a dependência de lembrança
- A **Recomendação Principal** (híbrida) pega o melhor de cada uma sem contradizer
