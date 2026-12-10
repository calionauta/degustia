# Estado do catálogo — 2026-10-03

Diagnóstico do catálogo de ferramentas para responder "o catálogo deveria
crescer até @150 (o plano de escala)?".

## Resposta: não. 91 é o alvo real.

### 1. O sinal de uso não sustenta crescimento

`scripts/usage_telemetry.py` sobre os relatórios reais versionados:
**2 relatórios, 7 de 91 ferramentas usadas**.

Com n=2 isso **não** significa 84 ferramentas mortas — significa que dois
clientes ainda nãoPediram isso. O heatmap vira instrumento de decisão só
com 10+ relatórios. Até lá, "dead weight" é ruído.

### 2. O teto declarado é 200, não 150

`docs/decisao-ranker-python.md` fixa: reconsiderar embeddings só quando
passar de **200 entradas E** houver queda medida de precisão (duas
condições). Em 91, com o gate `tests/eval-rank-precision.py` em 14/14
(100%), nenhuma das duas condições está perto.

### 3. A composição é coerente com a política de curadoria

| Nível | Qtde | |
|---|---|---|
| N1 | 24 | o que o cliente já tem |
| N2 | 40 | catálogo pré-selecionado |
| N3 | 5 | |
| N4 | 15 | gateways, browser anti-bot |
| N5 | 7 | self-host, fronteira |

- **64 de 91** são N1+N2 — onde a skill mais recomenda (regra "o já-existe
  vem primeiro").
- **86 de 91** com `plano_free: true` — coerente com "grátis > pago".
- **66 de 91** com `perfil_minimo: Iniciante` — andaime baixo.
- 22 das 25 tags da taxonomia têm ao menos uma entrada primária.

## Correção: as 3 tags "vazias" NÃO estão vazias

Uma auditoria inicial marcou `Marketing`, `Pensamento` e `Sales` como tags
**sem nenhuma ferramenta**. **Isso está errado**, e a verificação mostrou
por quê: elas existem como `tags_secundarios`, não como `tag` primária.

| Tag | Entradas (secundária) | Primária |
|---|---|---|
| Pensamento | ChatGPT, Claude, Gemini | IA (N1) |
| Marketing | Treg, Monid, camofox-browser | Gateway / Browser (N4) |
| Sales | Treg, Monid | Gateway (N4) |

E `rank_candidates._tag_match()` já casa primária **e** secundária, então o
ranker as encontra normalmente:

    $ rank_candidates.py --dor "pesquisar e comparar opções" --tag Pensamento ...
      Claude     score=14.73 N1
      ChatGPT    score= 5.94 N1

O mapa em `references/CORE/05-rota-decisao.md` promete essas tags e o
catálogo honra. **Nenhuma mudança de código foi feita aqui** — só o
registro, e um teste de regressão para travar o comportamento (ver
`tests/test_rank_candidates.py::test_tags_do_mapa_tem_ferramenta`).

## O que realmente estava quebrado: perfil com acento

Auditoria achou 7 entradas com `perfil_minimo` acentuado —
`"Avançado"`, `"Intermediário"` (Claude API, v0, Lovable, Framer, Shopify,
Stripe, Mercado Pago) — enquanto `PERFIL_ORD` só aceitava as formas sem
acento. O `.get(..., 0)` do filtro caía no default **0 = Iniciante**, então
ferramenta de nicho passava o filtro para iniciante: exatamente o oposto da
regra de andaime (`05-rota-decisao.md`, Passo 4).

Era **latente** (não aparecia nos top-8 testados), mas é defeito de
integridade. Corrigido com accent-folding + default restritivo.