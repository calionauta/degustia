# Auditoria Semântica do Catálogo

## Quando usar

Após gerar `audit-candidatos.json` com `python3 scripts/audit-catalogo.py --deep`.

O JSON contém uma lista de ferramentas candidatas a revisão, ordenadas por
prioridade (P0 = urgente, P3 = baixa). Cada candidato inclui seus dados
atuais do catálogo e os motivos pelos quais foi selecionado.

## Processo

Para cada candidato, nesta ordem (prioridade decrescente):

### 1. Web search
Faça 1-2 buscas por ferramenta para levantar o estado atual:

- **Busca 1 (obrigatória):** `[nome da ferramenta] 2026 preço funcionalidades`
  — para confirmar se existe, o que faz, planos
- **Busca 2 (se necessário):** `[nome da ferramenta] review 2026`
  — para ver mudanças recentes, reputação, aquisições
- **Se for open-source:** verificar GitHub (estrelas, último commit, forks)
- **Se for SaaS:** verificar pricing page oficial

### 2. Avaliar cada campo da entrada atual

Para cada campo, compare o que está no catálogo com o que a web search mostrou:

| Campo | O que verificar |
|---|---|
| **Nome + tags** | A tag ainda reflete a categoria? A ferramenta foi renomeada/adquirida? |
| **Descrição (`—`)** | Ainda é precisa? Still the same product? |
| **O que faz** | Ainda descreve corretamente? Novas funcionalidades importantes? |
| **Quando usar** | Os casos de uso ainda são válidos? Surgiram alternativas melhores? |
| **Diferencial** | Ainda é verdade? Concorrentes já copiaram? |
| **Quando evitar** | Ainda faz sentido? Novas limitações? |
| **Preços** | Plano gratuito ainda existe? Preços mudaram? |
| **Nível (camada)** | Ainda está no nível certo? (ver critérios em `03-priorizacao.md`) |
| **URLs** | As URLs no catálogo batem com as da web search? |

### 2b. Ciclo de vida — transição de estágio

Toda ferramenta tem um ciclo de vida. A auditoria semântica deve detectar
se uma ferramenta mudou de estágio:

| Estágio atual | Sinal de transição | Novo estágio | Ação |
|---|---|---|---|
| 🔬 **Fronteira** | 1+ ano no catálogo, self-host documentado, comunidade ativa, versão estável | 📈 **Avançada** | Mover de `experimental.md` para `nivel-4.md`. Atualizar tag e alternativa |
| 📈 **Avançada** | Concorrentes equivalentes, diferencial já não existe mais | 📋 **Convencional** | Rebaixar alternativa de 📈 para 📋 |
| 📋 **Convencional** | Funcionalidade virou nativa em ferramenta que o cliente já tem (ex: transcrição do Google Meet) | 🌱 **Simples** | Trocar para a alternativa 🌱. A descrição agora é "o que você já tem, só configurar" |
| 🌱 **Simples** | Ferramenta descontinuada, adquirida e fechada, URL morreu | 🗑️ **Remover** | Remover entrada |
| Qualquer | Ferramenta foi adquirida por concorrente e integrada | 📋 **Convencional** ou 🗑️ **Remover** | Atualizar ou remover |

**Pergunta guia para cada candidato:**
> "Esta ferramenta mudou de estágio no ciclo de vida desde que foi catalogada?"

### 3. Veredito

Para cada ferramenta, produza UM destes vereditos:

| Veredito | Quando | Ação |
|---|---|---|
| **✅ OK** | Nada mudou ou mudanças triviais | Nenhuma |
| **⚠️ Atualizar campos** | Descrição, preço, URL ou caso de uso mudou | Editar entry no .md |
| **🔀 Recategorizar** | Tag, nível ou ciclo de vida mudou | Mover para outro nível/arquivo + atualizar tag |
| **❌ Remover** | Ferramenta morreu, foi adquirida e descontinuada, ou não faz mais sentido | Remover entry |

### 4. Saída

Produza um relatório em texto no final com:

```
## Resultado da auditoria semântica — [data]

### ✅ OK (N ferramentas)
- [nenhuma ação necessária]

### ⚠️ Atualizar campos (N)
- [Ferramenta]: [quais campos, novo conteúdo sugerido]

### 🔀 Recategorizar (N)
- [Ferramenta]: [nível atual] → [nível sugerido], motivo

### ❌ Remover (N)
- [Ferramenta]: motivo

### ⚠️ URLs para corrigir
- [URL antiga] → [URL nova] (em [Ferramenta])
```

### 5. Regras

- **Não invente.** Se a web search não encontrar informação suficiente, marque
  como "não foi possível confirmar" em vez de chutar.
- **Priorize P0 > P1 > P2.** Se o budget acabar (muitas ferramentas), pare nos
  P0s e P1s.
- **Links das fontes.** Inclua a URL da web search que embasa cada conclusão.
- **Tom factual.** "O preço mudou de US$8 para US$10/mês" — não
  "Acho que o preço pode ter mudado".

## Exemplo

Candidato: `Bifrost` (redirect `getbifrost.ai → getmaxim.ai/bifrost`)

Web search 1: "bifrost ai gateway 2026"
→ A Bifrost foi adquirida pela Maxim. O produto agora chama Maxim Bifrost.
Web search 2: "getmaxim.ai bifrost pricing"
→ Preço mudou, plano gratuito tem 10k requisições/mês.

Veredito:
- ⚠️ Atualizar URL: `getbifrost.ai` → `getmaxim.ai/bifrost`
- ⚠️ Atualizar nome: "Bifrost" → "Maxim Bifrost"
- ⚠️ Atualizar preço: confirmar na web
