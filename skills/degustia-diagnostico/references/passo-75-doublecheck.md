## Passo 5.15 · Revisão com subagentes (obrigatório)

> ⚠️ **Passo OBRIGATÓRIO.** Rode ANTES de renderizar o HTML (Passo 5.2).
> O JSON gerado no Passo 5.1 só pode seguir para renderização depois de
> aprovado pelos revisores.

## Estrutura: 2 revisores paralelos

| Revisor | Função | Lê | Ferramentas | Saída |
|---------|--------|-----|-------------|-------|
| **Contextual** | Coerência + Números | Transcript + JSON gerado | LLM (raciocínio puro) | JSON (schema em `CORE/07-reviewer-schema.md`) |
| **Factual** | Preços + Links + Existência | JSON gerado + links das ferramentas | WebSearch + OpenCode CLI (curl) | JSON (schema em `CORE/07-reviewer-schema.md`) |

Ambos rodam **em paralelo** (não dependem um do outro).

> 🔒 **Contexto limpo (obrigatório).** Cada subagente recebe APENAS o que a
> coluna "Lê" indica — nada além:
> - **Contextual:** o transcript + o JSON do relatório. SEM catálogo, SEM
>   config.yaml, SEM o prompt inteiro da skill. O catálogo enviesaria a
>   revisão (o revisor passaria a defender as escolhas em vez de checar
>   coerência com a fala do cliente).
> - **Factual:** o JSON + os links/ferramentas a verificar. SEM transcript —
>   o transcript pode enviesar a checagem factual (o revisor "aceitaria" um
>   preço porque a fala do cliente sugere, em vez de verificar a fonte).
> - Nunca cole o SKILL.md inteiro nem o catálogo completo no prompt de um
>   revisor. Contexto enxuto = foco, menos tokens e revisão mais confiável.

---

## Revisor Contextual (coerência + números)

**Contexto de entrada:** transcript original + JSON gerado no Passo 5.1.
**Sem web search** — usa apenas transcript como referência.

Verifique:

### Coerência
1. Cada recomendação resolve uma dor **específica** mencionada no transcript?
   - Se a recomendação não se conecta a nenhuma fala do cliente → 🔴 `contradicao_transcript`
2. Alguma recomendação contradiz o que o cliente disse?
   - Ex.: cliente disse "odeio Google" e recomendou ferramenta que depende de Google → 🔴
3. O tom está em 2ª pessoa ("você", "seu")? O schema já valida, mas o reviewer
   é a última chance de pegar escorregadas em campos não validados pelo schema.
   - Se encontrar 3ª pessoa → 🟡 (o schema já pega nos campos principais)

### Ortografia (acentuação)
1. A prosa tem acentuação correta? (página, não, gestão, vocês — NUNCA pagina,
   nao, gestao, voce). LLMs em modo JSON perdem acentos — é o erro mais comum.
   - Se um texto longo (>= 40 chars) tem ZERO acentos → 🔴 `ortografia_quebrada`
     (o relatório parece gerado por máquina e destrói a credibilidade)
   - Se há acentos mas alguns erros → 🟡 corrigir
2. Citações literais (evidencia) são exceção: devem ficar EXATAMENTE como no
   transcript (que pode ter erros de transcrição) — não "corrigir" a fala do
   cliente.

### Classificação das alternativas (Simples / Avançada / Experimental)

> **Critérios em `SKILL.md` seção "Alternativas".** O revisor é a ÚLTIMA
> defesa contra classificação forçada — o validator determinístico pega
> mainstream óbvio, mas NÃO consegue julgar nicho/técnico/risco.

Para CADA oportunidade, verifique o slot `fronteira` (Experimental):

1. **A tool fronteira atende pelo menos 1 dos 3 critérios estritos?**
   - (a) Ferramenta nicho/experimental (nova no mercado, sem tração)?
   - (b) Uso requer perfil técnico Avançado (CLI, self-host, código)?
   - (c) Alto risco + alto potencial (foge do mainstream)?
   - Se NENHUM → 🔴 `fronteira_nao_qualifica`
     (sugira: `fronteira: null` ou mova para 🌱/📈 se fizer sentido)

2. **Plataforma mainstream NUNCA é Experimental.**
   Ferramentas como Notion, Google Forms, Tally, Airtable, n8n, Make,
   Google Sheets são mainstream — mesmo que o caso de uso seja atípico.
   Se a tool é mainstream e está no slot fronteira → 🔴

3. **Tag cross-ref:** a tool fronteira pertence à MESMA tag da
   recomendação? (ex.: ambas [Formulário], ambas [Base]). Se sim,
   provavelmente é do mesmo segmento → 🟡 `fronteira_mesma_tag`
   (verificar se realmente agrega como alternativa experimental)

4. **Avançada vs Simples:** a avançada é genuinamente MAIS POTENTE
   em dimensão relevante para o cliente? Não basta ser "mais cara" —
   tem que ser mais potente ONDE o cliente precisa.
   - Se a avançada não agrega nada sobre a simples/recomendação → 🟡

### Consistência da Matriz impacto×esforço

> **Regra em `references/matriz-impacto-esforco.md`:** "os itens dos quadrantes
> DEVEM ser exatamente os mesmos das seções Oportunidades e O Que Vem Depois".
> O revisor é a ÚLTIMA defesa contra inconsistência.

1. **Cada item dos "Ganhos rápidos" é uma RECOMENDAÇÃO (slot principal)?**
   - Compare o texto de cada item da matriz com o campo `ferramenta` de cada
     `oportunidades[].ferramenta`. Se o item da matriz menciona uma ferramenta
     que só aparece como alternativa (Simples/Avançada/Experimental) e NÃO como
     recomendação → 🔴 `matriz_ferramenta_nao_recomendada`
   - Ex.: "Google Sheets: backup do controle" nos Ganhos rápidos, mas Google
     Sheets é apenas alternativa Simples da Opp 1 (Notion é a recomendação) → 🔴
2. **Cada item dos "Projetos maiores" aparece na seção "O Que Pode Vir Depois"?**
   - Se um item da matriz não corresponde a nenhum `depois[].titulo` → 🟡
3. **Nenhum item da matriz é genérico/demais?**
   - Se o texto do item não menciona nenhuma ferramenta concreta nem resultado
     específico → 🟡 `matriz_item_generico`

### Números (ROI)
> Método de cálculo de referência: **`references/calculo-roi.md`** (Passo 4).
> O revisor NÃO calcula do zero — RECONSTRÓI e valida o que a LLM calculou.

1. **Reconstrua cada economia de horas (protocolo bottom-up).** Para cada
   `oportunidades[].economia` que seja tempo (h/semana, h/dia), RECONSTRUA
   o número a partir dos componentes — não aceite o valor de cara:
   - **Tempo por ocorrência** × **frequência por semana** × **fator de
     adoção** (50-60%) = horas/semana.
   - Cada componente precisa de base: fala do transcript (tempo OU
     frequência) ou `estimativa_curta` explícita no `economia_evidencia`.
   - Se NENHUM componente tem base no transcript e o prefixo não é
     `estimativa_curta:` com cálculo → 🔴 `roi_inventado`.
   - Calibração (ver `calculo-roi.md`): autoestimativa de horas sobrestima
     30-50% vs medição real — trate o número da LLM como chute e peça faixa
     mínima conservadora quando não reconstruir.
2. **Cross-check agregado.** `impacto.horas_semana` não pode exceder a soma
   das faixas das oportunidades × fator de adoção. Se o agregado > soma das
   oportunidades, o relatório infla o ROI → 🔴 `roi_inventado` no campo
   `impacto.horas_semana`.
3. Cada faixa de horas/reais tem **base no transcript**?
   - Frequência veio do transcript? Se não, está marcada como suposição?
   - Se número sem base → 🔴 `roi_inventado`
4. As faixas são **conservadoras**?
   - Cliente vago sobre tempo → use o valor MÍNIMO da faixa
   - Fator de adoção está entre 50-60%?

### Genericidade
1. Alguma dica serviria para QUALQUER cliente?
   - Se o texto não menciona a situação específica do cliente → 🟡 `recomendacao_generica`

**Saída esperada:** JSON no formato de `CORE/07-reviewer-schema.md`.

---

## Revisor Factual (preços + links + existência)

**Contexto de entrada:** JSON gerado no Passo 5.1.
**Usa WebSearch + OpenCode CLI** para verificar cada ferramenta.

Verifique:

### Existência
1. Cada ferramenta recomendada **existe** com esse nome?
   - Pesquise na web: "[nome da ferramenta]" + "site oficial"
   - Se não encontrar → 🔴 `ferramenta_inexistente`
2. A ferramenta está no **catálogo pré-selecionado**?
   - Se não está em `references/ferramentas/` → 🟡 `ferramenta_fora_catalogo`
   - Pode ser legítima (veio de web search no Passo 1.5), mas merece atenção

### Preços
1. O preço mencionado no relatório **bate com o atual**?
   - Se preço diferente → 🟡 `preco_desatualizado` (atualizar)
2. O plano gratuito mencionado **ainda existe**?
   - Se não existe mais → 🔴 `preco_desatualizado` (corrigir ou trocar ferramenta)

### Links
1. O link da ferramenta **está acessível**?
   - Use `curl -s -o /dev/null -w "%{http_code}" <url>` para verificar
   - Se 4xx ou 5xx → 🟡 `url_invalida`
   - Se domínio não existe (curl erro) → 🔴 `url_invalida`

**Saída esperada:** JSON no formato de `CORE/07-reviewer-schema.md`.

---

## Como processar os resultados

> 📁 **Persistência obrigatória (auditoria).** Antes de seguir para renderizar,
> salve o JSON de saída de CADA revisor em `degustia-output/`:
>   - `degustia-output/<data>-<slug>-<tipo>-reviewer-contextual.json`
>   - `degustia-output/<data>-<slug>-<tipo>-reviewer-factual.json`
>
> Sem os dois arquivos no diretório, o Passo 5.15 não foi concluído. O arquivo
> é a prova da revisão e a base de auditoria (por que uma recomendação foi
> trocada? o revisor factual marcou o quê?). NUNCA descarte nem renderize sem eles.

```
Se AMBOS os revisores retornarem status == "approved":
    → Persistir os dois JSONs (convenção acima)
    → Seguir para Passo 5.2 (renderizar HTML)

Se QUALQUER revisor retornar status == "blocked":
    → CORRIGIR cada warning 🔴 antes de renderizar
    → Re-rodar Revisor Contextual se alterou recomendações
    → Re-rodar Revisor Factual se alterou ferramentas ou preços
    → Persistir os dois JSONs ATUALIZADOS
    → Só então renderizar

Se QUALQUER revisor retornar status == "warnings" (sem 🔴):
    → AVALIAR cada warning 🟡
    → Corrigir se fizer sentido
    → Se falso-positivo, ignorar com justificativa
    → Persistir os dois JSONs (com status 'warnings' e justificativas)
    → Renderizar (warnings não bloqueiam)
```

## Economia de tokens

- O Revisor Contextual NÃO precisa do catálogo de ferramentas — só do transcript + JSON
- O Revisor Factual NÃO precisa do transcript — só do JSON + links
- Ambos compartilham o **mesmo schema de saída** (DRY)
- Orçamento de websearch do Factual: até 3 consultas (fora do orçamento de 4 do Passo 1.5)
- Regra geral: subagente recebe o contexto MÍNIMO para a tarefa. Mais contexto não
  é "mais confiável" — é mais ruído e mais chance de o revisor validar com base
  em informação que ele não deveria ter visto.

