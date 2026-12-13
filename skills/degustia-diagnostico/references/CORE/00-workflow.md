# Fluxo de trabalho — Sommelier de IA

6 passos. Siga na ordem. Cada passo referencia arquivos DEEP ou RAW.

---

## Passo 0 · Identificar tipo de saída

- **Input tem transcript de cliente?** → Sutil/Encorpado/Projeto
- **Input é pergunta interna (Cali sobre operação)?** → Interno (NotaInterna)
- **Input é frase curta sem transcript?** → Tente inferir; cliente = confianca baixa, interno = NotaInterna
- **Dúvida?** Pergunte ao operador em 1 frase: "É análise pra um cliente ou pergunta interna?"
- Se cliente: inferir estágio (Descoberta / Adoção travada / Estruturação), confirmar 1 pergunta
- Ler `references/config.yaml` para preços e labels se cliente

## Passo 0.5 · Avaliar qualidade do input

**Novo passo obrigatório.** Antes de extrair dores, classifique o input:

1. **Confiança:**
   - `alta`: transcript completo com dores, frequências, citações
   - `media`: descrição detalhada do cenário (várias frases)
   - `baixa`: frase curta ou pergunta direta sem contexto

2. **Campos inferidos:** marque em `campos_inferidos` o que você inferiu
   (não extraiu do input). Ex.: `['faixa_horas_semana', 'tipo_negocio', 'citacao_literal']`

3. **Se confiança for baixa:** pergunte ao operador (máx 2 perguntas):
   - Só dados internos do negócio (valor hora, frequência semanal, perfil técnico)
   - NUNCA pergunte sobre capacidade de ferramenta (pesquise na web)
   - NUNCA pergunte qual ferramenta o operador prefere (aplique hierarquia)

4. **Se operador não souber responder:** deixe campos como `null` e adicione
   `nota_sobre_input` explicando a limitação.

5. **ROI sem frequência:** não calcule. Omita o valor monetário, mostre só
   economia qualitativa. `confianca_input` baixa + ROI monetário = HTML rejeitado.

## Passo 1 · Analisar input → extrair dados

Extrair do input (transcript ou descrição):
- Dores (com frequência se disponível, quem faz, ferramentas atuais)
- Capacidade técnica (Básica / Intermediária / Avançada — inferir com confiança)
- Citações literais (se houver; pode ser null se não tiver transcript)
- Objetivo maior / JTBD

**Saída:** rascunho das dores + confianca_input + campos_inferidos.

**RAW relevante:** `ferramentas.md` para entender como classificar.

### 1.1 — Mapa de dores EXAUSTIVO (ANTES de qualquer recomendação)

> ⚠️ **Por que existe:** o Passo 2 (oportunidades) só seleciona as 3-6
> priorizadas. Sem um mapa exaustivo ANTES, a LLM tende a esquecer dores —
> prioriza as "óbvias" e perde as outras (ex.: dores citadas no transcript
> que nunca viram oportunidade).

**O que fazer (neste passo, separado do Passo 2):**

1. **Liste TODAS as dores** do transcript em `dores_mapeadas` — mesmo as que
   não virarão oportunidade. Ex.: gestão da jornada, página de vendas,
   acolhida manual, presença nos encontros, grupo cheio, formulário de
   ingresso, controle de saída/renovação.
2. **Princípio MECE:** as dores devem ser **M**utuamente **E**xclusivas
   (sem sobreposição entre itens — cada dor trata de um aspecto distinto) e
   **C**oletivamente **E**xaustivas (juntas cobrem tudo o que o cliente
   mencionou). Exemplo ruim: "gestão da jornada" + "gestão da jornada dos
   alunos" (sobrepõem). Exemplo bom: "gestão da jornada" + "controle de
   saída/renovação" (distintas, complementares).
3. Para CADA dor, pergunte: "o transcript fala disso explicitamente ou é
   inferência?" Só dores com fala no transcript entram no mapa (inferências
   vão para `campos_inferidos`).
4. **Aponte a transição** (Passo 2.2b): o que a dor precisa para existir
   (ex.: presença exige um dado de quem veio; saída exige data de vencimento).
5. Só DEPOIS do mapa completo, vá ao Passo 1.4 (catálogo) e Passo 2
   (selecionar 3-6 oportunidades priorizadas).

**Regra de cobertura:** o campo `dores_mapeadas` é OBRIGATÓRIO no schema
(Encorpado: 2-12 itens; Sutil: 2-10). Isso força a exaustividade. O Revisor
Contextual (Passo 5.15) confere se há dor do transcript sem oportunidade
correspondente. Se uma dor ficou de fora de propósito, declare em
`nota_sobre_input` por que (ex.: "não é prioridade neste momento").

**Saída do 1.1:** `dores_mapeadas` completo (2-12 itens) + `dor_principal`
(resumo) + `resultado_esperado`.

## Passo 1.4 · Varredura catálogo pré-selecionado (ANTES de websearch)

> ⚠️ **Por que este passo existe:** a falha mais cara da skill é pular
> direto para websearch (Passo 1.5) sem varrer o catálogo pré-selecionado.
> Em ~90% dos casos o catálogo nível 1 já contém candidato gratuito que
> resolve a dor. Pular este passo desperdiça consultas de websearch e
> arrisca recomendar ferramentas pagas quando existe alternativa gratuita
> pré-selecionada. **Regra explícita em 03-priorizacao.md:** "em qualquer
> categoria, priorize nesta ordem: recurso já contratado e suficiente >
> opção gratuita do catálogo que cobre requisitos e volume > opção paga.
> Suba de custo somente quando documentar qual limite ou requisito
> inviabilizou as opções anteriores."

**O que fazer:**

1. Liste as dores extraídas no Passo 1.
2. Para cada dor, identifique a tag correspondente (ver `05-rota-decisao.md`,
   tabela "Mapeie a dor para uma tag"). Ex.: "transcrever reuniões" → tag
   `[Transcrição]`.
3. **Consulte o índice parseável** `references/ferramentas/index.json`.
   Filtre por tag e por `plano_free: true`. Liste TODAS as ferramentas
   nível 1 com custo zero / plano gratuito que cubram essa tag.
4. **Avalie requisitos obrigatórios** do caso (volume, plataforma, idioma,
   jurisdição, integrações) — descarte quem não atende.
5. **Anote lacunas concretas:** se nenhum candidato do catálogo atender
   todos os requisitos obrigatórios, documente QUAL requisito faltou.
   Esta justificativa é o que autoriza o Passo 1.5 a gastar consulta de
   websearch — e é o que o relatório deve mostrar como `justificativa_upgrade`
   (ver schema, Passo 5.1).
6. **Saída:** lista de "candidatos viáveis nível 1" antes de qualquer
   websearch. Apenas estes são candidatos ao Passo 2 (recomendação
   principal). Ferramentas pagas só entram aqui se o catálogo nível 1
   tiver lacuna documentada.

**Por que JSON e não markdown:** o catálogo em `nivel-*.md` é rico em
contexto mas não é parseável. LLMs têm custo cognitivo alto para fazer
grep mental por tag + custo. O `index.json` habilita filtragem determinística
por tag, custo e nível — e habilita o `scripts/validate_report.py` a
emitir warning automático quando ferramenta paga coexiste com gratuita
equivalente.

**Saída do passo:** candidatos viáveis nível 1 (gratuitos) + lacunas
documentadas (se houver).

**RAW relevante:** `ferramentas/index.json` (índice parseável),
`ferramentas/nivel-1.md` (descrições ricas).

**Ferramenta nova (Fase 3+ — ranker determinístico):** com catálogo ≥ 100
entries, o LLM PODE invocar `scripts/rank_candidates.py` como tool para
obter top-K estruturados (score + justificativa + tokens que casaram):

```bash
python3 scripts/rank_candidates.py \
  --dor "<descrição da dor do transcript>" \
  --tag <Tag do mapeamento em 05-rota-decisao.md> \
  --perfil <Iniciante|Intermediario|Avancado> \
  --custo-max <máximo que o cliente aceita> \
  --k 8
```

Use o resultado como entrada enriquecida do fluxo normal (filtra por tag,
perfil e custo; MMR limita a 2 por cluster para diversidade). Se o ranker
retornar vazio, siga o fluxo padrão (index.json → lacunas → websearch).
O ranker é determinístico e sem dependências — serve também como
verificação cruzada do grep mental por tag/custo.

Quando um candidato trouxer relação, ela decide a escolha:

- `substituido_por` — existe **alternativa padrão** no catálogo para essa
  ferramenta. Se a recomendação for o candidato A e a alternativa B resolver
  sem as desvantagens de A, recomende B e diga por quê.
- `substitui` — o inverso, visto do lado de quem entra no lugar.
- `complementa` — resolvem partes **diferentes** do problema; não são
  concorrentes e podem ser recomendados juntos (é o caso típico
  orquestrador + gateway + monitor).

## Passo 1.5 · Pesquisar alternativas (orçamento rígido)

**REGRAS DE OURO (da Melhoria 3):**
- Máximo **4 consultas** de websearch no total
- Máximo **2 consultas** por dor
- Preços, planos, custos → SEMPRE websearch ao vivo, NUNCA cache
- Dúvida sobre recurso, limite, integração ou plano de uma ferramenta → pesquisar documentação oficial **na hora**; NUNCA perguntar ao usuário algo verificável na web
- Se esgotar orçamento: use APENAS fatos documentados no catálogo, sem preços nem capacidades incertas; omita a afirmação em vez de transferir a pesquisa ao usuário
- **Pré-filtro obrigatório do Passo 1.4:** só pesquise na web se o catálogo
  pré-selecionado tiver lacuna documentada. Não justifique websearch por
  "vou conferir preço" — o catálogo tem plano_free declarado.

Antes de pesquisar:
1. Identifique a dor principal que vai guiar a pesquisa
2. Liste preços, integrações e capacidades factuais ainda incertos; agrupe-os na mesma consulta quando possível
3. Verifique orçamento (mental: já pesquisou 3+ vezes? Reserve a última consulta para a dúvida factual que muda a recomendação.)
4. Confirme que a lacuna é REAL (não foi coberta pelo Passo 1.4)

**Após pesquisar:** decida se ferramenta encontrada merece entrar.
Critérios (todos obrigatórios): (1) atual ≤3 meses, (2) autosserviço, (3) custo acessível,
(4) integrável ao contexto, (5) disponível no Brasil.

**DEEP relevante:** `estrategia-simplicidade-radical.md` para o mindset "menos é mais".

## Passo 2 · Gerar alternativas + Recomendação Principal

### 2.1 — Três alternativas para cada dor

| Alternativa | Arquivo DEEP | Quando usar |
|-------------|-------------|-------------|
| 🌱 Simplicidade Radical | `DEEP/estrategia-simplicidade-radical.md` | Volume baixo, orçamento zero, cliente sobrecarregado |
| 📋 Padrão Convencional | `DEEP/estrategia-padrao-convencional.md` | Cliente já tem ferramenta base (ChatGPT, Google) |
| 🔬 Vanguarda/Experimental | `DEEP/estrategia-vanguarda-tecnologica.md` | Volume alto, apetite tech, dor grande |

> **Labels no relatório (o que o cliente vê):** 🌱 Simples · 📈 Avançada · 🧪 Experimental.
> Os nomes acima (Simplicidade Radical, Padrão Convencional, Vanguarda) são as ESTRATÉGIAS
> internas para DESENHAR cada alternativa — nunca aparecem no HTML. A alternativa 📈 Avançada
> costuma ser desenhada pela estratégia 📋 Padrão Convencional quando o cliente já tem a
> ferramenta base, e pela estratégia de Avançada quando entra ferramenta nova. Não troque os
> ícones: 📋 é conceito de design, 📈 é o label público.

### 2.2 — Recomendação Principal (híbrida)

Combinar traços coerentes de 2 alternativas, justificando compensações.
NUNCA use o nome "híbrido" no relatório.
NUNCA combine Simplicidade Radical + Experimental (são opostos).

### 2.2b — Encadeamento de dores (ANTES de ordenar)

Antes de ordenar, verifique se as dores do cliente formam um fluxo contínuo
(ex.: pagamento → registro → acolhida → presença → renovação; ou venda →
entrega → suporte → recompra). Se encadeiam:

1. Identifique as TRANSIÇÕES entre etapas (o momento em que um dado nasce ou
   muda de mão: confirmação de pagamento, fim de encontro, vencimento).
2. Para cada transição, pergunte: existe automação que conecta? (webhook da
   plataforma de pagamento cria o registro no CRM; relatório do Zoom atualiza
   presença; trigger dispara o aviso de renovação).
3. Se sim, a oportunidade deve descrever o FLUXO (ferramenta A + automação →
   B), não só a peça isolada. Ferramentas que só fazem sentido em conjunto
   devem aparecer como uma oportunidade única com as integrações explícitas.
4. Só depois desta verificação, ordene por ganho (Passo 2.3).

Dores individuais sem fluxo permanecem independentes — não force conexão
onde não existe.

### 2.3 — Ordenar oportunidades por ganho (do maior para o menor)

Antes de finalizar o JSON, ordene as `oportunidades` pelo retorno que o cliente sente primeiro:

1. **Economia de horas × valor/hora** (campo `economia`) — a oportunidade que devolve mais horas por semana vem primeiro (num 1).
2. **Setup** — entre economias parecidas, a de configuração mais rápida ganha.
3. **Custo** — empate técnico, a mais barata (grátis > free > paga).
4. **Risco** — a de menor consequência se errar (sugestão > envio automático > cobrança).

A numeração (1, 2, 3...) do relatório DEVE refletir essa ordem: o cliente lê a primeira oportunidade como a mais valiosa. Se a curadoria deliberadamente colocar outra na frente (ex.: provar valor rápido), registre o motivo em `nota_sobre_input` ou nos comentários do JSON.

### ⚠️ HIERARQUIA DE PRIORIZAÇÃO (consulte o arquivo oficial)

A ordem obrigatória para TODA recomendação está em `references/CORE/03-priorizacao.md`:
1. **O que o cliente já tem (1a)** — configurar, integrar, feature não usada
2. **Skills / assistentes na ferramenta existente (1b)** — Custom GPT, Gems, Claude Skills, Scheduled Tasks
3. **Catálogo pré-selecionado** (`references/ferramentas.md`)
4. **Web** (exceção — apenas se níveis 1a, 1b e 2 não resolverem)

Leia o arquivo completo antes de desenhar as soluções. Ele contém os critérios de cada nível, as regras transversais e o mapa visual da hierarquia.

### ⚠️ VERIFICAÇÃO DE INTEGRAÇÃO (também em 03-priorizacao.md)

Sempre que recomendar integração entre duas ou mais ferramentas, pesquise na web se a integração é nativa. Se não for, mencione que requer middleware (n8n, Zapier, Windmill) — ou implementação pela consultoria (upsell Projeto, runtime dagnats), quando o cliente prefere terceirizar em vez de operar ferramenta DIY. Nunca afirme "Ferramenta X tem recurso Y" sem verificar.

### 2.5 — Bônus: Processo e Cultura (só Encorpado)

Se o sinal no transcript indicar processo/burocracia e não falta de ferramenta:
- Sinal forte → experimento completo com citação literal
- Sinal médio → experimento leve
- Sinal fraco → NÃO incluir (remover seção)

**DEEP:** `bonus-processo.md`

## Passo 3 · Entrevistar o usuário (máx 2 perguntas)

Perguntar APENAS o que faltou no transcript:
1. Valor da hora (se não estiver no transcript)
2. Frequência exata (se transcript foi vago)

**Checklist de contexto técnico** (perguntar ANTES de gerar se o transcript não deixar claro; perguntas factuais sobre o negócio, não sobre ferramentas):
- **Domínio próprio:** vocês já têm domínio próprio (ex.: alumiô.com.br)? Vão comprar ou usar subdomínio grátis da plataforma?
- **Pagamento:** vocês já têm conta aberta em alguma plataforma de pagamento (Kiwify/Hotmart/Eduzz)? Se sim, qual e por que pretendem trocar?
- **Identidade visual:** a marca tem logo/identidade visual ou vocês usam só texto?
- **Time técnico:** alguma pessoa na equipe configura integração/integra API, ou tudo é manual/operacional?
- **Público-alvo:** a venda é para pessoa física ou tem B2B/empresas no radar?

Omitir pergunta já respondida no transcript. Se o operador não souber: assuma com suposição explícita e marque em `nota_sobre_input`. Não recomende pagamento de domínio próprio sem confirmar se o cliente já tem um (pergunta da checklist) — suposição não paga boletos do cliente.

**Limite rígido da entrevista:** perguntas servem para fatos internos do negócio que só o usuário conhece. NUNCA pergunte:
- se uma ferramenta tem determinado recurso, plano ou integração — faça websearch;
- qual ferramenta o usuário prefere entre opções que a skill ainda não avaliou — aplique a hierarquia e recomende;
- se Cal.com, Tactiq, Airtable ou qualquer outro produto “faz X” — isso é pesquisa factual da skill.

Regras:
- 1 pergunta por rodada
- Se não responder em 2 rodadas: assuma com suposições explícitas
- NUNCA "consulte o consultor" no relatório

**RAW:** `passo-3-entrevista.md`

## Passo 4 · Calcular ROI + websearch de checagem

- Pesquisar preços atuais na web (gasta do orçamento)
- Valor da hora: usar o que o cliente disse OU mínimo da faixa pesquisada
- Horas e reais SEMPRE em faixa (ex.: "4–7 h/semana")
- Realismo/adoação (conceito interno): reflita o conservadorismo NO VALOR da faixa de horas
  (de preferência já na faixa; ex.: 60–85% do teórico vira "6–10 h/semana" conservadora).
  No RELATÓRIO use linguagem simples — nunca o termo "fator de adoção" nem um multiplicador separado.
- **Trate sua estimativa inicial como CHUTE (regra de ouro).** LLMs são péssimas em
  prever horas — a primeira estimativa que vier à cabeça ("economiza 15h/semana",
  "R$ 150/h") quase sempre está errada, geralmente para CIMA. Antes de assumir
  qualquer número de impacto: (1) derive horas de FATOS do transcript (frequência ×
  tempo por ocorrência que o cliente DISSE), (2) pesquise na web a faixa realista de
  remuneração/valor-hora do papel do cliente no Brasil, (3) use a ponta BAIXA da faixa
  pesquisada e aplique o fator de adoção. Nunca coloque no relatório um número que
  você não consegue justificar com transcript ou fonte web.
- **Custo real de implementação (regra):** `impacto.custo_ferramentas` deve incluir TODOS os custos para a recomendação funcionar — inclusive custos pontuais de configuração (ex.: 1 mês de ChatGPT Plus ~US$ 20 para criar um Custom GPT), não apenas mensalidades. Nunca escreva "R$ 0" se a recomendação exige um mês pago para montar. Se o custo for pontual (não mensal), o rótulo fixo "por mês" do template fica errado: use faixa com texto que deixe claro (ex.: "R$ 0–110 (uma vez; planos gratuitos)"). Prefira sempre recomendações que eliminem o custo (ex.: Projects gratuito em vez de Custom GPT pago) — a hierarquia de priorização manda.
- Se websearch falhar: base salarial de `references/config.yaml` → `calculo_roi` (hoje: R$ 5.000/mês ≈ R$ 28,40/h). NUNCA hardcode — config.yaml é a fonte única.
- Se nem isso: omitir ROI monetário, mostrar só horas

**DEEP:** `calculo-roi.md`

## Passo 4.5 · Escolher convite de serviço (só Encorpado)

Antes do JSON final e da revisão, obtenha uma escolha explícita do operador:
`nenhuma`, `concierge`, `projeto` ou `ambos`. Use a ferramenta de pergunta com
seleção única; sem ferramenta, pergunte em texto. Reutilize uma escolha explícita
já dada para este relatório, sem perguntar novamente.

Persista a escolha em `upsell_mode` no JSON final. Sem resposta ou com resposta
ambígua, pause: não infira a oferta e não gere o JSON final. O default `nenhuma`
permite renderizar dados sem o campo, mas não substitui a resposta do operador
em novas gerações. Este gate não conta nas duas perguntas factuais do Passo 3;
a regra de assumir após duas rodadas não se aplica aqui.

Sutil e notas internas não passam pelo gate. A escolha controla apenas os
convites, sem alterar recomendações, ROI, plano de ação ou “O que pode vir depois”.
Não mapear projetos, elaborar orçamento, incluir preços ou prometer entregas.

**RAW:** `passo-6-upsell.md`

## Passo 5 · Gerar JSON + renderizar HTML

### 5.1 — Gerar JSON validado pelo schema

Use `structured outputs`:
```json
{
  "type": "json_schema",
  "schema": { ... }  // do schema Pydantic
}
```

O schema está em `schemas/report_encorpado.py` ou `schemas/report_sutil.py`.
A LLM NUNCA preenche HTML — gera APENAS JSON.

**Validação Pydantic:** todos os campos são verificados automaticamente:
- Strings têm min/max length
- URLs só em domínios confiáveis
- Faixas têm "–"
- Oportunidades têm exatamente 3 alternativas cada
- Detalhamento tem mesmo número que oportunidades

### 5.15 — Revisão com subagentes (OBRIGATÓRIO)

> ⚠️ **Não pule esta etapa.** Rode ANTES de renderizar.

Disparar **2 subagentes em paralelo** que verificam o JSON gerado:

| Revisor | O que verifica | Saída |
|---------|----------------|-------|
| **Contextual** | Recomendações batem com o transcript? ROI tem base? | JSON (schema: `CORE/07-reviewer-schema.md`) |
| **Factual** | Ferramentas existem? Preços atuais? Links funcionam? | JSON (schema: `CORE/07-reviewer-schema.md`) |

**RAW:** `passo-75-doublecheck.md` (passo detalhado), `CORE/07-reviewer-schema.md` (schema de saída)

**Regra de bloqueio:**
- Se QUALQUER revisor retornar `status: "blocked"` → CORRIGIR antes de renderizar
- Se ambos retornarem `status: "approved"` → seguir para 5.2
- Warnings 🟡 não bloqueiam, mas devem ser avaliados

**Persistência OBRIGATÓRIA (requisito de auditoria):**
- Salve o JSON de CADA revisor em `degustia-output/<slug>-<tipo>-reviewer-<contextual|factual>.json`
  (mesmo diretório do relatório). NUNCA descarte o output dos revisores.
- Sem os dois arquivos `*-reviewer-*.json` no diretório de saída, o Passo 5.15
  NÃO foi concluído — não renderize. O arquivo é a prova de que a revisão
  aconteceu e o único jeito de auditar decisões depois (ex.: por que uma
  recomendação foi trocada por falha factual).
- Convenção de nome: `2026-08-18-slug-encorpado-reviewer-contextual.json` e
  `...-factual.json` (mesmo slug/prefixo do relatório).

### 5.2 — Renderizar

```bash
python3 scripts/render.py <tipo> <input.json> [output.html]
```

O script:
1. Valida JSON contra schema
2. Carrega template HTML
3. Substitui marcadores
4. Escreve HTML

### 5.3 — Validar

```bash
# Validacao basica
python3 scripts/validate_report.py <output.html> --tipo <tipo>
bash scripts/check-faixas.sh <output.html>

# Validacao com revisor factual (se disponivel)
python3 scripts/validate_report.py <output.html> --tipo <tipo> --reviewer-json <reviewer_output.json>
```

O `--reviewer-json` cruza o output do Revisor Factual (Passo 5.15) com o HTML:
- Verifica se cada link de ferramenta está acessível
- Reporta preços desatualizados ou planos gratuitos que não existem mais
- Se o revisor marcou `status: "blocked"`, o script retorna exit 1 (erro)

Corrigir QUALQUER erro antes de entregar.

**RAW:** `passo-5-montagem.md`, `estrutura-relatorio.md`, `CORE/07-reviewer-schema.md`

## Passo 6 · Conferir os convites

- **Sutil:** manter o convite para Encorpado, Concierge e Projeto do template.
- **Encorpado:** conferir o HTML contra `upsell_mode` escolhido no Passo 4.5:
  `nenhuma` sem convites; `concierge` só acompanhamento; `projeto` só conversa
  sobre escopo; `ambos` com os dois convites separados.

NENHUM preço de serviço no HTML. Links para degustIA.com.br apenas nos convites
selecionados. Framing de crédito, não desconto; não acrescentar oferta sem escolha.

**RAW:** `passo-6-upsell.md`

## Passo 7 · Pré-voo automático

Rodar em ordem:
```bash
python3 scripts/validate_report.py relatorios/...html --tipo encorpado
```

Se exit 1 → corrigir. Se exit 2 → revisar warnings.

Depois (opcional, aviso — nunca bloqueia):
```bash
python3 scripts/check_especificidade.py relatorios/...html
```

> **O que faz:** pergunta a um classificador se cada recomendação ancora em
> detalhe do cliente, ou se serviria a qualquer empresa. Sai **sempre 0** —
> é sinal para o operador olhar, não erro. Se apontar algo, reescreva citando
> volume, ferramenta ou limitação concreta. Sem rede → silêncio.
> `DEGUSTIA_SKIP_ESPECIFICIDADE=1` desliga.

Exibir caminho absoluto do relatório para o usuário.

**RAW:** `passo-7-checklist.md`

---

## Regras transversais

| Regra | Detalhe |
|-------|---------|
| NUNCA invente evidência | Toda economia tem base no transcript ou web |
| NUNCA use hype | Sem "revolucione", "transforme", "mergulhe" |
| NUNCA coloque preço de serviço no HTML | Só link degustIA.com.br |
| SEMPRE em faixas | Horas e reais como "4–7 h/sem", nunca "5,2 h" |
| SEMPRE específico | Se a dica servir para qualquer cliente, está errada |
| O já-existe vem primeiro | Configure o que o cliente tem antes de adicionar |
| Carga justa | Solução não pode pesar mais que o problema |
| Cloud-first | Self-host só se capacidade técnica avançada |
