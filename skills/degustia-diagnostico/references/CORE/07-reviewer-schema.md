# Reviewer Schema — formato de saída dos revisores

> Os revisores (Passo 5.15) produzem um JSON estruturado que a LLM principal
> processa antes de renderizar o HTML. Este schema define o formato ÚNICO
> de saída — tanto o Revisor Contextual quanto o Factual usam MESMO schema.

## Formato do JSON de saída

```json
{
  "reviewer": "contextual | factual",
  "status": "approved | warnings | blocked",
  "summary": "Resumo em 1 linha do que foi verificado e o resultado",
  "warnings": [
    {
      "severity": "🔴",
      "type": "contradicao_transcript | ferramenta_inexistente | preco_desatualizado | url_invalida | roi_inventado | recomendacao_generica | ferramenta_fora_catalogo | ortografia_quebrada",
      "field": "caminho.no.JSON.ex.: oportunidades[0].solucao",
      "issue": "Descrição clara do problema em 1-2 frases",
      "transcript_evidence": "Fala exata do transcript que contradiz ou suporta",
      "recommendation": "O que fazer para corrigir — específico e acionável"
    }
  ],
  "tools_checked": [
    {
      "name": "Nome da ferramenta",
      "url": "https://...",
      "http_status": 200,
      "free_plan_available": true,
      "price_note": "Grátis / US$ 8/mês / sob consulta",
      "issues": []
    }
  ]
}
```

## Campos

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|-----------|
| `reviewer` | string | ✅ | `"contextual"` ou `"factual"` |
| `status` | string | ✅ | `"approved"` = tudo ok; `"warnings"` = tem 🟡 mas não bloqueia; `"blocked"` = tem 🔴 que impede render |
| `summary` | string | ✅ | 1 linha com o resultado geral, para a LLM principal ler rápido |
| `warnings` | array | ❌ | Lista de problemas encontrados. Vazio se `status == "approved"` |
| `warnings[].severity` | string | ✅ | `"🔴"` = bloqueia render (deve corrigir antes); `"🟡"` = aviso (pode seguir, mas revisar) |
| `warnings[].type` | string | ✅ | Tipo do problema (ver enum abaixo) |
| `warnings[].field` | string | ❌ | Caminho no JSON do relatório (ex.: `impacto_financeiro.faixa_horas`). Ajuda a LLM a localizar rápido |
| `warnings[].issue` | string | ✅ | Descrição do problema em 1-2 frases |
| `warnings[].transcript_evidence` | string | ❌ | Fala exata do transcript que fundamenta o aviso. Obrigatório para `contradicao_transcript` |
| `warnings[].recommendation` | string | ✅ | Ação corretiva específica |
| `tools_checked` | array | ❌ | Só preenchido pelo Revisor Factual. Lista de ferramentas verificadas |
| `tools_checked[].http_status` | number | ❌ | Código HTTP do link. Se 0, não foi possível verificar |
| `tools_checked[].free_plan_available` | boolean | ❌ | Se o plano gratuito mencionado ainda existe |
| `tools_checked[].price_note` | string | ❌ | Preço encontrado na web (sempre pesquisado ao vivo) |

## Tipos de warning (enum `type`)

| Tipo | Severidade típica | Disparado por | 
|------|:-----------------:|---------------|
| `contradicao_transcript` | 🔴 | Revisor Contextual — recomendação contradiz fala do cliente |
| `roi_inventado` | 🔴 | Revisor Contextual — número sem base no transcript |
| `ortografia_quebrada` | 🔴 | Revisor Contextual — prosa longa sem acentuação (LLM perde acentos em JSON) |
| `recomendacao_generica` | 🟡 | Revisor Contextual — dica serviria para qualquer cliente |
| `ferramenta_inexistente` | 🔴 | Revisor Factual — ferramenta do relatório não encontrada na web |
| `ferramenta_fora_catalogo` | 🟡 | Revisor Factual — ferramenta não está no catálogo pré-selecionado |
| `preco_desatualizado` | 🟡 | Revisor Factual — preço no relatório difere do encontrado |
| `url_invalida` | 🟡 | Revisor Factual — link da ferramenta retorna erro |

## Como a LLM principal processa o output

```
Se status == "blocked":
    → CORRIGIR cada warning 🔴 antes de renderizar
    → Re-rodar revisão contextual se alterou recomendações
    
Se status == "warnings":
    → AVALIAR cada warning 🟡
    → Se fizer sentido: corrigir
    → Se falso-positivo: ignorar com justificativa
    
Se status == "approved":
    → Seguir para Passo 5.2 (renderizar HTML)
```

## Regras de execução

1. **Revisor Contextual** roda SEMPRE, não importa o tipo de relatório (Sutil ou Encorpado)
2. **Revisor Factual** roda SEMPRE para Encorpado. Para Sutil, só se houver ferramentas com links no JSON
3. Ambos rodam em paralelo (não dependem um do outro)
4. O output de cada revisor é um JSON válido. Se falhar (LLM não produzir JSON), considere como `blocked` com warning `"Revisor não produziu saída válida"`
