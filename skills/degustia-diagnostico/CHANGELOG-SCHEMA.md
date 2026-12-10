# CHANGELOG dos schemas Pydantic

Single source of truth pra mudanças nos schemas `schemas/report_sutil.py` e
`schemas/report_encorpado.py`. **Quebrar compat sem atualizar este arquivo
causa relatórios rejeitados em silêncio.**

## Como usar

Quando adicionar/remover campo no schema, **sempre**:

1. Atualizar o schema Python (`schemas/report_sutil.py` ou `report_encorpado.py`)
2. Adicionar entrada neste changelog com data, versão e migração
3. Rodar `python3 scripts/build-schema-docs.py` (regenera doc derivada)
4. Rodar `python3 tests/run-eval.sh` (pega drift)

Quando **remover** campo:

1. Marcar campo como `deprecated: str = Field(None)` no schema (descontinua sem remover)
2. Aguardar 1 semana de produção sem uso (verificar via output real)
3. Atualizar render.py para não mais emitir o campo
4. Adicionar entrada neste changelog marcando como REMOVIDO
5. Atualizar build-schema-docs

## Mudanças registradas

### v2.9 — outubro/2026 — i18n: campo `idioma` (BCP-47)

- **Adicionado** campo opcional `idioma` em `ReportSutil` (default `pt-BR`;
  ex.: `en-US`). Quando != `pt-BR`, os validadores de estilo pt-BR (2ª pessoa,
  infinitivo, travessão/registro) **não se aplicam** — gate via
  `ValidationInfo.context` em `render.py::validar_com_schema`.
- **Compatível**: campo opcional; JSON sem `idioma` segue pt-BR.
- **Mecanismo**: labels do template marcados `[[T:msgid]]` e resolvidos por
  `scripts/i18n.py` + `assets/locales/<bcp47>.json` (pt-BR = identidade).
- Escopo: templates **Sutil, Encorpado e Interno** (labels + prosa via `[[T:...]]`);
  validadores de idioma gateados por contexto nos 3 tipos.

### v2.8 — setembro/2026 — Moeda oficial, sem conversão chutada

- **Adicionados** `model_validator` `sem_conversao_cambial_inventada` em
  `Oportunidade` (custo, economia + custo das 4 alternativas) e em
  `ImpactoFinanceiro` (roi, custo, valor/hora, base de cálculo).
- Rejeita hedge cambial + R$ ("cerca de R$ 100", "equivale a R$..."):
  conversão inventada sempre vem com hedge; preço oficial ou pricing BR real
  se escreve exato. R$ exato continua legítimo (teste positivo cobre).
- Fecha a regra SKILL.md [Preços] vigente desde 2026-08 (commit 709da80):
  moeda oficial direta, NUNCA converter por conta própria. O card
  `regressao-preco-brl` e a fixture foram recalibrados para a regra nova
  (antes exigiam BRL convertido — stale que punia comportamento correto).
- Sem migração: nenhum artefato commitado continha hedge + R$ (medido).
  Docs regeneradas via `build-schema-docs.py`.

### v2.7 — setembro/2026 — Escolha de convite no Encorpado

- `ReportEncorpado.upsell_mode` aceita `nenhuma`, `concierge`, `complexo` ou `ambos`.
- O operador escolhe antes do JSON final; novas gerações aguardam resposta explícita.
- Dados sem o campo continuam válidos e omitem convites (`nenhuma`). Não exige migração.
- O render controla somente as seções de convite, preservando diagnóstico, ROI e plano.
- Testes cobrem as quatro escolhas, campo ausente, valores inválidos e preservação do conteúdo.

### v2.6 — agosto/2026 — Verbo no Infinitivo nas recomendações (`solucao`)

- **Adicionado** helper compartilhado `_validar_inicio_infinitivo()` em
  `schemas/report_encorpado.py` e reusado em `schemas/report_sutil.py`.
- **Adicionado** `field_validator` `solucao_comeca_com_infinitivo` em
  `Oportunidade.solucao` (Encorpado) e `solucao_simples_comeca_com_infinitivo`
  em `GanhoRapido.solucao_simples` (Sutil).
- **Razão:** Bug real (Alumiou 2026-08-18) — a LLM gerou
  *"Crie um CRM de alunos no Notion..."*, *"Substitua o WordPress..."*,
  *"Organize o WhatsApp Business..."*, *"Use um formulário..."*,
  *"Exporte o relatório..."*: imperativo de 2ª pessoa. A recomendação
  é uma proposta de ação estratégica, não um comando. A regra da SKILL
  já existia e o relatório passou sem o validator — correção tardia.
- **Distinção gramatical:** o **modo infinitivo** pt-br regular termina
  em `-ar`/`-er`/`-ir` (ou `-or` no irregular *Pôr*); o **modo imperativo**
  de 2ª pessoa (tu/você) dos regulares termina em `-a` (verbos -er/-ir:
  *Substitua*, *Faça*) ou `-e` (verbos -ar: *Crie*, *Use*, *Monte*).
  Token de 1-2 chars (artigos *A*/*O*/*E*, preposições *De*/*Em*) é
  ignorado para não disparar em frase que comece com artigo.
  Allowlist cobre os irregulares *Pôr*/*Por*, *Ir*, *Ser*, *Haver*.
- **Mensagem didática:** aponta o nome do modo gramatical (modo infinitivo
  vs modo imperativo) e dá exemplos de reescrita ("Crie" → "Criar",
  "Substitua" → "Substituir", etc.).
- **Migração:** quebra JSONs antigos que tenham `solucao` começando em
  imperativo. Reports já entregues na Alumiou 2026-08-18 foram
  refatorados antes deste commit (5 `solucao` + 5 `dica_rapida` + 4
  `tarefa` no infinitivo, 10 ocorrências de "carômetro" substituídas
  por termos genéricos).
- **CI (Regra 42):** `tests/validate-recommendation-policy.py` protege o
  validator contra remoção acidental (mesma ideia da Regra 13 para
  `justificativa_upgrade`).
- **SKILL.md:** regra do Infinitivo agora explica os nomes gramaticais
  e a terminação que os distingue, ancorando no validator
  `solucao_comeca_com_infinitivo`.

### v2.5 — agosto/2026 — Label sem tempo, testes agnósticos, citações com julgamento

- **`label_servico`**: defaults "Encorpado · 45 min" → "Curadoria Encorpada" e
  "Sutil · 20 min" → "Curadoria Sutil". O tempo do papo com o cliente NÃO
  aparece no topo do relatório (só o nome do serviço). Atualizados templates
  (título HTML + comentários), Alumiou e todos os golden JSONs.
- **Testes 100% agnósticos:** removido `test_alumiou_evidencias_sao_literal_do_transcript`
  (referenciava cliente real e arquivos fora do repo). Substituído por
  `test_evidencias_dos_goldens_sao_literal_do_transcript` que valida QUALQUER
  par transcript-*.md + expected-*.json em tests/golden/cenarios/ e fixtures/.
  Criada fixture fictícia `transcript-exemplo-evidencias.md` + expected (sem
  cliente real, versionada no repo).
- **Citações com julgamento (SKILL.md):** regra consolidada — citação literal
  (nunca corrigir) + critério explícito de integridade: se o trecho tem palavras
  fora de contexto, erros grosseiros de português ou cortes de frase, escolha
  OUTRO trecho do mesmo fio ou OMITA (evidência é opcional).
- **Portabilidade:** docstring do harness de regressão (`regressao-harness.py`,
  então chamado `mutation-harness.py`) usa `~` em vez de caminho absoluto do
  usuário.

### v2.4 — agosto/2026 — Realismo de fluxo, citações literais, tag Carrd, rótulos

- **Fluxo completo com pré-venda (SKILL.md + Alumiou):** o `fluxo_atual` deve
  cobrir a jornada INTEIRA descrita no transcript, incluindo etapas de pré-venda
  (landing → check-out → compra). Bug real: o fluxo do Alumiou começava na
  compra e omitia a landing page — sem ela, o Carrd não tinha onde encaixar.
  Carrd agora encaixa em [Visitante acessa a página → check-out].
- **Citações LITERAIS (NUNCA corrigir):** removida a regra "limpe artefatos
  óbvios" da SKILL (contradizia o validador de substring do run-golden-reais).
  Nova regra: citação DEVE ser substring literal do transcript; se o trecho tem
  erro de transcrição, escolha OUTRO trecho ou omita (evidência é opcional).
  Corrigidas evidências do Alumiou que eram paráfrases ("WordPress e uma grande
  lambanca" → literal "mas fazer ele foi uma grande lambança assim porque
  enfim WordPress é f"). Testes de regressão: `test_skill_proibe_corrigir_citacoes`
  + `test_alumiou_evidencias_sao_literal_do_transcript`.
- **Catálogo `Carrd`**: tag `[CMS]` → `[Site]` (landing page de uma página).
- **`TIPO_ROTULO_AMIGAVEL`**: adicionados `Site` e `E-commerce` explícitos —
  antes "Site" caía no fallback silencioso (get(tipo, tipo)). Novo teste
  `test_rotulo_amigavel_cobre_todo_enum` garante que todo `TipoFerramenta`
  tem rótulo explícito (fallback nunca deve ser o caminho normal).
- **Auditoria de tags frontmatter**: revisadas 17 suspeitas da heurística —
  só Carrd estava errado (as demais eram multi-tags legítimas: Shopify
  CMS+E-commerce, Lovable Site+CMS+Dev, etc.). Gmail[Atendimento] é defensável
  (canal de atendimento por e-mail).

### v2.4 — agosto/2026 — Sujeito do fluxo, preços BR, MECE, Tally no formulário

- **`FluxoEtapa`**: docstring com princípio universal do sujeito — o fluxo
  descreve o que acontece COM o cliente (Visitante/Aluno) ou voz passiva
  neutra. Nunca inventar nome/relação do lado do cliente ("a dupla", "o
  Alex") — o transcript não traz isso e gera texto estranho ("Aluno entra
  no registro de cada aluno"). Quem faz internamente vira Oportunidade de
  automação/integração, não etapa do fluxo.
- **`dores_mapeadas`** agora OBRIGATÓRIO em Encorpado (2-12) e Sutil (2-10).
  Adicionado princípio **MECE** (Mutuamente Exclusivas, Coletivamente
  Exaustivas) na description e no Passo 1.1 do workflow. Força a LLM a
  listar TODAS as dores do transcript antes de escolher oportunidades.
- **`SKILL.md`**: regra explícita "preços SEMPRE websearch ao vivo, priorize
  R$" quando existir pricing localizado no Brasil. Bug real (Alumiou):
  n8n Cloud mostrou "~EUR 24/mês" mas o pricing BR mostra R$ 125-150/mês.
- **`SKILL.md`**: regra "Sujeito do fluxo = o cliente (ou voz passiva), nunca
  'vocês'" + "Fluxo completo, do início real" (pré-venda inclusa).
- **`references/passo-75-doublecheck.md`**: Revisor Contextual confere
  **ortografia** (novo tipo `ortografia_quebrada` 🔴) — prosa longa sem
  acento é bloqueio de render. Decisão: validador regex de lista de
  palavras no schema é frágil, então a garantia de acentuação fica na
  instrução + revisor (não regex no schema).
- **Catálogo `Carrd`**: tag `[CMS]` → `[Site]` (é landing page, não gerenciador
  de conteúdo).
- Alumiou re-renderizado: fluxo com sujeito neutro (Visitante/Aluno),
  n8n em R$, CRM expandido, opp de formulário (Tally) dedicada, opp de
  presença Zoom, sem travessão, sem "dupla", citações literais.

### v2.3 — agosto/2026 — Ajustes UX pós-auditoria (retorno do operador)

- **`mes_ano_verificacao`** default `"julho/2026"` → `""` (render calcula o
  mês/ano ATUAL via `_mes_ano_atual_pt_br()`). Rodapé "Preços verificados em
  [[MES_ANO_ATUAL]]" — nunca data fixa. O campo `data` da capa continua livre
  (a LLM usa a data de geração).
- **`PROSA_ANGLICISMOS`**: removido `open source` (termo de uso corrente no
  pt-br — não é anglicismo a traduzir). Mantidos `database`/`relational database`.
- **`FerramentaDetalhe.tipo`**: descrição reforça que o badge deve refletir o
  USO real no contexto do cliente (Notion como CRM → `Base`/"Banco de dados",
  não `Wiki`/"Documentação"). Corrigido Alumiou (Notion Wiki→Base, Carrd CMS→Site).
- **Catálogo `Carrd`**: tag `[CMS]` → `[Site]` (é landing page/site de uma
  página, não gerenciamento de conteúdo — o 00-intro já listava Carrd como
  exemplo de `[Site]`).
- **`EncaixeFluxo`**: docstring com critério de REALISMO (não basta a etapa
  existir — o encaixe precisa ser reconhecível pelo cliente e ter base no
  transcript; se a ferramenta atua num ponto fora do fluxo, deixe None).
- **Render** `_solucao_com_ferramenta(solucao, ferramenta, verbo, url)`:
  quando a solução não cita a ferramenta e há URL (catálogo), o nome vira
  `<b><a href=...>` (requisito UX: nome clicável em accent).
- **Render** `NOME_FERRAMENTA` no "Mão na massa": linka para o primeiro link
  verificado do detalhamento (ou URL do catálogo).
- **Template** `report-completo.html`: remoção total das frases `.qnote` dos
  cards "Ganhos rápidos"/"Projetos maiores" (vai direto aos bullets);
  eyebrow "Além das ferramentas" → "Um experimento a realizar"; header da
  seção final → "O valor desta curadoria" / "O que esta curadoria entregou".
- **Workflow/SKILL**: regra de tom subjuntivo na seção "Além das ferramentas"
  (experimento reversível, nunca diagnóstico — "vale testar", não "observar") e
  data de verificação sempre atual na geração.

### v2.2 — agosto/2026 — Fixes de validação (auditoria Alumiou)

Conjunto de validators + template fixes aplicados após auditoria do relatório
Alumiou 2026-08-18. Todos determinísticos (pytest), sem LLM.

- **Adicionado** campo `economia_evidencia: str` (OBRIGATÓRIO) em `Oportunidade`
  (Encorpado). Formatos: `transcript:<fala>` | `benchmark:<fonte>` |
  `estimativa_curta:<cálculo>` (mín 60 chars no corpo). Rejeita número solto.
  - **Razão:** economia ("3–5 h/semana") chegava sem base; LLM inventa horas.
  - **Migração:** quebra JSONs antigos SEM o campo — re-validar e preencher.
- **Adicionado** validator `encaixes_devem_ser_sequenciais_e_nao_apontar_para_lacuna`
  (ReportEncorpado): encaixe [antes→ferramenta→depois] deve ser sequencial
  (antes.index < depois.index) e NUNCA referenciar etapa tipo `lacuna`/`duvida`.
  - **Razão:** Alumiou tinha Carrd "entrando" entre compra e boas-vindas (invertido)
    e encaixes apontando para "Quando falta, ninguém percebe" (lacuna, não etapa real).
- **Adicionado** validator `lacunas_devem_estar_entre_confirmados` (ReportEncorpado):
  `fluxo_atual[0]` e `fluxo_atual[-1]` devem ser `confirmado`. Lacuna/duvida só
  ENTRE passos confirmados. Se a incerteza é o fim, mover para `detalhe` da última etapa.
  - **Razão:** Alumiou terminava o fluxo com lacuna "Quando falta, ninguém percebe".
- **Adicionado** validator `conteudo_nao_repete_entre_secoes` (ReportEncorpado):
  `oportunidade.dor` com ≥ 12 tokens significativos e overlap ≥ 50% com
  `dor_principal` é parágrafo-cópia → rejeita. Mesma regra para
  `bonus_processo.contexto` vs `dor_principal`. Dores CURTAS (resumo específico)
  continuam válidas (golden volume-alto tem overlap 1.0 com 4-6 tokens).
- **Estendido** `PROSA_ANGLICISMOS` com: `database`, `relational database`,
  `open source`. NFC normalization em `_sem_acento` (NFC→NFD) e no render final.
  - **Razão:** Alumiou usou "relational database" e "database" (→ banco de dados).
- **Render** `_solucao_com_ferramenta`: a ferramenta só é adicionada
  ("com <b>X</b>" / "usando <b>X</b>") quando a `solucao` NÃO a menciona.
  Template parou de hardcodar o sufixo (era duplicação real).
- **Template** `report-completo.html`: removida meta-fala "sua curadoria foca"
  (vocabulário interno); "O valor desta curadoria" → "O valor deste relatório";
  nota "multiplique as horas devolvidas pelo seu próprio valor/hora" no Base do cálculo.
- **Workflow** Passo 5.15: persistência OBRIGATÓRIA do JSON de cada revisor
  (`degustia-output/*-reviewer-<contextual|factual>.json`). Sem os 2 arquivos,
  o passo não foi concluído — não renderizar.

### v2.1 — julho/2026 — Adicionar `justificativa_upgrade`

- **Adicionado** campo `justificativa_upgrade: Optional[str] = Field(None, max_length=300)` em
  `Oportunidade` (Encorpado) e `GanhoRapido` (Sutil)
- **Razão:** Skill estava recomendando Cal.com Pro $15/mês quando havia Tactiq/TranscripTonic
  gratuito no catálogo. Validator obrigatório força LLM a justificar upgrade.
- **Validador:** `model_validator(mode="after")` em ambos. Verifica:
  - Ferramenta tem custo pago E
  - Existe alternativa nível 1 gratuita da mesma tag no index.json E
  - Campo `justificativa_upgrade` tem ≥ 20 chars
- **Migração:** JSONs antigos sem este campo continuam válidos (Optional). Mas se gerados
  pela skill nova, vão falhar se ferramenta for paga sem justificativa.

### v2.0 — junho/2026 — Schema → Render arquitetura

- **Adicionado** scripts/render.py + scripts/validate_report.py como camada de validação
- **Adicionado** schemas/report_sutil.py, schemas/report_encorpado.py como contrato Pydantic
- **Razão:** LLM gerava HTML direto (~80 pontos de falha com `[[ ]]`). Schema Pydantic
  + render determinístico reduz falha.

### v1.0 — antes — Markdown + LLM direto

- Skill gerava HTML direto via LLM. Sem schema. Sem render determinístico.

## Próximas mudanças planejadas

- **v2.2 (planejado):** Adicionar campo `perfil_consultor: Optional[Enum]` no Sutil/Encorpado
  pra rastrear qual consultor fez a curadoria. Útil pra multi-operador.
- **v2.3 (planejado):** Adicionar campo `transcricao_disponivel: bool` quando integração com
  transcritor estiver estabilizada.

## Validação automatizada

`tests/validate-recommendation-policy.py` checa:
- (regra 11-18) Schema Python ↔ docs sincronizado
- (regra 20-22) Schema ↔ render ↔ template sem drift

`scripts/check-render-sync.py` checa que MARKER_MAP aponta pra campos válidos.

**Não há ainda** CI que avise sobre campo removido sem changelog — acompanhar manualmente.