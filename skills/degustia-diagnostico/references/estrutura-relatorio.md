# Estrutura do Relatório — Mapa seção por seção

Este arquivo mapeia CADA SEÇÃO dos templates HTML para a referência que a governa.
Antes de preencher qualquer seção, leia a referência indicada na coluna "Governado por".

Preços sempre vêm de `references/config.yaml`. Se um preço for `null`, a LLM deve
entrevistar o usuário (ver SKILL.md Passo 3). Se o usuário não responder, o preço não aparece
no relatório — nunca deixe `[[a definir]]` no HTML.

---

## Sutil → `assets/report-gratuito.html`

| # | Seção no template | Marcadores `[[ ]]` | Governado por | Limites |
|---|-------------------|---------------------|---------------|---------|
| 1 | **Capa** | `TITULO_CURTO`, `NOME_DO_CLIENTE_OU_EMPRESA`, `DATA`, `LABEL_SERVICO` | Extraído do transcript (SKILL.md Passo 1) + label/selo do config.yaml | — |
| 2 | **O que eu ouvi** | `RESUMO_DA_DOR_EM_2_A_4_FRASES` | Extraído do transcript (SKILL.md Passo 1). Incluir 1 citação literal se houver boa fala. | 2–4 frases |
| 3 | **Ganho rápido** (REPETÍVEL: win) | `DOR_ATUAL_EM_UMA_FRASE`, `SOLUÇÃO_SIMPLES`, `FERRAMENTA_QUE_ELE_JÁ_TEM_OU_PEGA_GRÁTIS`, `SIMPLES_CONTRASTE_1_LINHA`, `PRIMEIRO_PASSO_CONCRETO_EM_1_2_LINHAS` | `references/ferramentas.md` (árvore de decisão) + `references/estrategia-simplicidade-radical.md` (contraste 🌱). Primeiro passo DEVE ser concreto. | 1–2 itens |
| 4 | **Por onde começar** | `O_PRIMEIRISSIMO_PASSO_EM_1_A_3_LINHAS` | Derivado do ganho rápido de maior impacto + menor atrito. | 1–3 linhas |
| 5 | **Convite aos serviços** (bloco .invite) | (sem preços — link para degustIA.com.br) | SKILL.md Passo 6 + link para degustIA.com.br. Listar os 3 serviços (Encorpado, Concierge, Projeto). Preços consultados no site. | 3 opções, ≤10 linhas |
| 6 | **Assinatura** | — | Fixo: "Sob medida, Cali · Brasil · Sommelier de IA" | Fixo |

### Diagrama de fluxo (Sutil)

```
Transcript → Passo 1 (extrair dores, frequência, quotes)
         → Passo 2.1 (4 alternativas para cada dor - 🌱 Simples, 📋 Convencional, 📈 Avançada, 🧪 Experimental)
         → Passo 2.2 (híbrida → recomendação principal)
         → Passo 5 (montar: capa > ouvi > ganhos com 🌱 > começar > convite)
         → Upsell para 3 serviços pagos
```

---

## Encorpado → `assets/report-completo.html`

| # | Seção no template | Marcadores `[[ ]]` | Governado por | Limites |
|---|-------------------|--------------------|---------------|---------|
| 1 | **Capa** | `TITULO_CURTO_DO_DIAGNOSTICO`, `NOME_DO_CLIENTE_OU_EMPRESA`, `DATA`, `LABEL_SERVICO` | Extraído do transcript (SKILL.md Passo 1) + label/selo do config.yaml | — |
| 2 | **Resumo Executivo** | `DOR_PRINCIPAL_EM_2_A_4_FRASES`, `RESULTADO_ESPERADO_EM_2_A_4_FRASES`, `FAIXA_HORAS_ex_4–7 h`, `CITACAO_DOR_CENTRAL` | Extraído do transcript (Passo 1). Horas: `references/calculo-roi.md`. A citação da dor central fica DENTRO do card "A dor" com cite "o que você disse na conversa". Layout: 2 colunas lado a lado (A dor | O resultado). | — |
| 2b | **Seu processo atual** (opcional) | `FLUXO_ATUAL` (diagrama CSS gerado do schema `fluxo_atual`) | `references/metodologia.md` §6b. Etapas confirmado/lacuna/duvida; lacuna/duvida exigem detalhe com hipóteses — o detalhe renderiza DIRETO (sem prefixo "Não assumimos:"; badge "? Algo entre os passos"/"! Dúvida" + borda tracejada já comunicam). Sem passos claros → null (seção some). | 2–8 etapas |
| 3 | **Matriz Impacto × Esforço** | (2 quadrantes: Ganhos rápidos + Projetos maiores) | `references/matriz-impacto-esforco.md`. | 3–6 itens (Ganhos) · 0–3 (Projetos) |
| 4 | **Oportunidades** (REPETÍVEL: opp) — merge de "Para provar agora" + resumo de "Sua adega" | Callout 💡 + `OPP_NUM`, `DOR_ATUAL`, `SOLUCAO_RECOMENDADA`, `FERRAMENTA_RECOMENDADA`, `CUSTO_REC`, `ECONOMIA_REC`, `ENCAIXE_BLOCO` (mini-diagrama opcional `[antes] → FERRAMENTA → [depois]`), `CONEXAO_CASO_OPP` (por que esta ferramenta, vem do detalhamento), `EVIDENCIA_OPP` (citações literais), `SIMPLES_DESC`, `SIMPLES_CUSTO`, `SIMPLES_URL`, `SIMPLES_TOOL`, `AVANCADA_DESC`, `AVANCADA_CUSTO`, `AVANCADA_URL`, `AVANCADA_TOOL`, `FRONTEIRA_DESC`, `FRONTEIRA_CUSTO`, `FRONTEIRA_URL`, `FRONTEIRA_TOOL` | `references/ferramentas.md` + `references/estrategia-hibrida.md`. Callout antes. **Layout Proposta A**: RECOMENDAÇÃO em card destacado (Custo + Economia rotulados), depois encaixe (se distinto), depois "Por que esta ferramenta" + "O que foi dito" (evidência), e as alternativas sob o título explícito **"Alternativas"**. **NUNCA escreva tempo de configuração ou estimativas** (LLMs erram). Alternativas DEVEM diferenciar da recomendação: ferramenta diferente, ou configuração/estratégia/integração claramente distinta — nunca repetir a recomendação. Itens = "Ganhos rápidos" da matriz. Mini-diagrama de encaixe: `metodologia.md` §6c — antes/depois são trechos de títulos EXATOS do `fluxo_atual` (validado no schema); **só preencha quando o ponto for DISTINTO** (nunca duplicar encaixe entre oportunidades). | 3–6 itens |
| 5 | **Bônus: Processo e Cultura** | `CONTEXTO`, `TIPO_EXPERIMENTO`, `DESCRICAO_DO_EXPERIMENTO`, `PERGUNTA_GUIA` | `references/bonus-processo.md`. Opcional — só se houver sinal forte/médio no transcript ou o usuário confirmar. | Máx. 1 bloco |
| 6 | **Mão na massa / Detalhamento** (REPETÍVEL: detail) — deep-dive de cada ferramenta, MESMA ORDEM das oportunidades | `OPP_NUM`, `NOME_FERRAMENTA`, `TIPO`, `CUSTO`, `ECONOMIA`, `DICA_RAPIDA`, `TOQUE_HUMANO`, `ROTINA_QUANDO`, `ROTINA_PASSOS`, `MES_ANO_VERIFICACAO`, `LINKS_VERIFICADOS` | `references/ferramentas.md` + `references/calculo-roi.md` (economia) + WebSearch (links). **Execução pura** — o card NÃO repete dor, citação nem "por que" (tudo isso já está na Oportunidade). Ordem do card: nome/tag → meta rotulado (Custo/Economia) → Dica rápida → Toque humano (remover se vazio) → Rotina → Links. Evidência/conexão vivem na seção 4 (cross-array). NUNCA inclua tempo de configuração. | 3–7 cards |
| 7 | **Plano de Ação** (merge de 4 dias + próximos passos) | `PLANO_LEAD`, `DIA_1_TAREFA`, `DIA_1_FERRAMENTA`, `DIA_2_*`, `DIA_3_*`, `DIA_4_*`, `PASSO_PLANO_1_T`, `PASSO_PLANO_1_D`, `PASSO_PLANO_2_T`, `PASSO_PLANO_2_D`, `PASSO_PLANO_3_T`, `PASSO_PLANO_3_D` | Cada dia mapeia UMA ferramenta do Detalhamento. Ordem: da mais rápida para configurar à mais demorada. Depois da semana 1: passos de consolidação. | 4 dias + 3 passos |
| 8 | **O Que Pode Vir Depois** | `MOVIMENTO_MAIOR`, `MOVIMENTO_MAIOR_COMO`, `MOVIMENTO_MAIOR_2`, `MOVIMENTO_MAIOR_COMO_2`, `MOVIMENTO_MAIOR_3`, `MOVIMENTO_MAIOR_COMO_3`, `FERRAMENTA_OU_ABORDAGEM` | `references/matriz-impacto-esforco.md` (quadrante "Projetos maiores"). Incluir em `MOVIMENTO_MAIOR_COMO` uma explicação de como as ferramentas se conectam (ex.: "o n8n escuta a agenda e dispara o lembrete via WhatsApp API"). **Cada `FERRAMENTA_OU_ABORDAGEM` DEVE conter links clicáveis para os sites oficiais de cada ferramenta (ex.: `<a href="https://n8n.io">n8n</a>`).** Benefício esperado. Sem passo a passo. | 2–3 itens |
| 9 | **Impacto Financeiro** (logo após Oportunidades) | `FAIXA_ROI_ex_R$ 1.500–3.000`, `FAIXA_HORAS_ex_4–7 h`, `FAIXA_CUSTO_ex_R$ 0–200` | `references/calculo-roi.md`. Apenas métricas financeiras — NÃO incluir horas de pesquisa ou curadoria aqui. Mostra o ROI líquido mensal, tempo semanal devolvido e custo de ferramentas. | 3 cards |
| 10 | **Valor da Curadoria** (NÃO repete Impacto Financeiro. Eyebrow: "O valor desta curadoria". Título: "O que este relatório entregou".) | `ESTIMATIVA_HORAS_PESQUISA`, `NUM_FERRAMENTAS_CURADAS`, `NUM_OPORTUNIDADES`, `VALOR_HORAS_PESQUISA_EM_REAIS` | Foco no valor do relatório em si: horas de pesquisa economizadas, ferramentas analisadas, oportunidades priorizadas. `VALOR_HORAS_PESQUISA_EM_REAIS` deve converter as horas de pesquisa em valor monetário usando o mesmo valor/hora do Impacto Financeiro (ex.: "Valor das horas economizadas: R$ 400–880 (5-8 h × R$ 80-110/h)"). NÃO repetir ROI ou horas/semana (já estão no Impacto Financeiro). | 3 cards + 1 linha de valor |
| 11 | **Concierge** (standalone) | (sem preços — link para degustIA.com.br) | SKILL.md Passo 6 + link para degustIA.com.br. Bullets atualizados. | 1 bloco |
| 12 | **Assinatura** | — | Fixo: "Sob medida, Cali · Brasil · Sommelier de IA" | Fixo |

### Diagrama de fluxo (Encorpado)

```
Transcript → Passo 1 (extrair dores, frequência, quotes, capacidade técnica)
         → Passo 1.5 (pesquisar alternativas em pt + en)
         → Passo 2.1 (gerar 4 alternativas: 🌱 Simples, 📋 Convencional,
                       📈 Avançada, 🧪 Experimental)
         → Passo 2.2 (gerar recomendação principal — NUNCA use o nome "híbrido")
         → Passo 2.5 (avaliar sinal de processo/cultura → bônus)
         → Passo 3 (entrevistar o usuário para preencher lacunas)
         → Passo 4 (pesquisar preços, validar ROI, links na web)
         → Passo 5 (montar: capa > sumário > matriz > callout 💡 +
                     oportunidades (com 🌱📈🔬 + preços + URLs) >
                     bônus > detalhamento (📅🔬 links) >
                     plano de ação (ferramentas + próximos passos) >
                     depois > impacto financeiro >
                     valor da curadoria (NÃO repete finanças) >
                     concierge > assinatura)
         → Passo 6 (upsell honesto)
         → Passo 7 (pré-voo: checklist expandido)
```

---

## Regras de preenchimento (ambos os tipos)

0. **Nome das ferramentas em pt-br que o cliente conhece.** Use o nome do
   produto como o cliente brasileiro o encontra no Brasil — ex.: "Formulários
   Google" (não "Google Forms"), "Agendamento de horários" (não "Booking
   Page"), "Reuniões online". O catálogo lista o nome oficial em pt-br entre
   parênteses quando existe (ex.: "Google Forms (Formulários Google)" → use
   "Formulários Google" no relatório). NUNCA use o nome técnico/vendor quando
   há um nome pt-br de produto.

0b. **Terminologia pt-br sem anglicismos.** No relatório, escreva "Grátis" (não
   "Free"), "auto-hospedagem" (não "self-host"/"self-hosted"). Siglas técnicas
   (VPS, SSH, API, CRM, Kanban) ganham uma nota curta em pt-br na PRIMEIRA
   ocorrência (ex.: "VPS — servidor virtual, um computador alugado só seu").
   Não escreva "dev" como substantivo do cliente: use "apoio de pessoa técnica"
   (ex.: "se um dia você tiver apoio de uma pessoa técnica...").

 1. **Preços de serviço NUNCA no relatório.** Nenhum valor de `config.yaml`
   (Encorpado, Concierge, Projeto) aparece no HTML. O convite final aponta para
   **degustIA.com.br** para consulta de valores atualizados. Exceção: custos de
   ferramentas de terceiros (ex.: "ChatGPT Plus ~US$20/mês") podem aparecer nos
   cards de detalhamento — isso é custo operacional, não preço de serviço.

2. **Cada seção deve ter conteúdo EXTRAÍDO do transcript.** Se a matriz "Projetos maiores"
   não tiver itens, o quadrante é removido do HTML (o render.py faz isso automaticamente).
   Se o bônus de processo não tiver sinal forte, a seção é removida. Nunca invente
   conteúdo para preencher espaço vazio.

3. **Quotes (citações literais):** extraia 2–4 falas literais do transcript. Distribua:
   - "A dor" (Resumo Executivo): 1 citação da dor central (cite "o que você disse na conversa").
   - "Para provar agora" / Oportunidades: 1 citação se houver boa fala.
   - "Bônus": 1 citação se sinal forte.
   - **Evidência por ferramenta** (Encorpado): `evidencia` no card "Mão na massa" — falas que embasam AQUELA recomendação. Opcional; o bloco some se vazia.
   - Nunca edite a fala. Preserve "né", "tipo", pausas. Use `<blockquote>`.

4. **Alternativas 🌱📈🔬:** no Encorpado, cada oportunidade (seção 4) mostra a recomendação
   principal + 3 alternativas com URLs:
   - **🌱 Simples** = o mínimo que resolve o JTBD, sem ferramenta nova se possível
   - **📈 Avançada** = mais potente que a recomendação, mas mercado testado e seguro
   - **🧪 Experimental** = nas bordas, alto risco e alta oportunidade; substitui o rótulo anterior "Fronteira" (ago/2026)
   No Sutil, só 🌱 (1 linha).

4b. **Cada alternativa DEVE diferenciar da recomendação** (validador no schema).
   Ferramenta diferente, OU configuração/estratégia/integração claramente
   distinta. NUNCA repita a recomendação com outra redação (ex.: recomendação
   "Airtable + Kanban" e avançada "Airtable + Kanban + formulários" é repetição).

4c. **NUNCA escreva tempo de configuração ou estimativas de configuração** (ex.: "1 dia",
   "2 horas", "30 min", "1 semana"). LLMs erram estimativas — omita. Não há campo
   de tempo de configuração no schema.

5. **Valor da Curadoria (seção 10) NÃO repete o Impacto Financeiro (seção 9).**
   - Seção 9: apenas ROI, horas/semana, custo ferramentas.
   - Seção 10: apenas horas de pesquisa economizadas, número de ferramentas curadas,
     número de oportunidades. Zero sobreposição.

5. **Links verificados:** no Encorpado, cada card de ferramenta tem links pesquisados
   na web. Incluir mês/ano da verificação. Nunca inventar URLs.

6. **Consistência visual:** mantenha a paleta (`--bg`, `--accent`, `--serif`, `--sans`)
   e a estrutura do template. Nunca recrie o HTML do zero.

7. **Sem `[[` no final:** varra o HTML gerado. Se qualquer `[[` sobrou, é erro.
   Também: nenhuma instrução "consulte o consultor" ou "pergunte ao especialista" no texto final.

8. **Suposições:** se usou suposições (Passo 3), liste-as no chat para o usuário validar.
   Não coloque no relatório.
