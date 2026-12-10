# SCHEMA — Entradas do catálogo de ferramentas

Fonte única para o frontmatter YAML de cada entry em `nivel-1.md` … `nivel-5.md`.
O `index.json` é **derivado** (`scripts/build-index.py`) — nunca editar à mão.

## Campos obrigatórios (todas as entries)

| Campo | Tipo | Notas |
|---|---|---|
| `nome` | string | Único. Use o nome canônico (ex.: `Executor`, `n8n`, `camofox-browser`). |
| `tag` | [string] | 1+ tags do enum da tabela "Tags por tipo de problema" de `00-intro.md`. |
| `nivel` | int | 1 (Teste em 5 min) … 5 (Host próprio). |
| `custo_min` / `custo_max` | int | Na moeda de `moeda`. `0`/`0` para free. |
| `moeda` | string | `USD` \| `BRL` \| `EUR`. |
| `periodo` | string | `mes` \| `ano` \| `unico`. |
| `plano_free` | bool | `true` se existe plano gratuito suficiente. |
| `plano_free_limitacao` | string\|null | `null` se free sem limitação relevante. |
| `url` | string | URL canônica (site ou GitHub). |
| `descricao_curta` | string | 80–200 chars, com números verificáveis. |
| `perfil_minimo` | string | `Iniciante` \| `Intermediario` \| `Avancado`. |

## Campos estruturados (recomendados N4+; **all-or-none**)

> **Regra de consistência:** se uma entry tem QUALQUER campo abaixo, deve ter
> TODOS — o validator (Regra 34) falha em caso de preenchimento parcial.
> Entries legadas (nenhum campo) passam; entry nova nasce completa.

| Campo | Tipo | Notas |
|---|---|---|
| `tags_secundarios` | [string] | Tags adicionais do enum para matching fino. **⊆ tags conhecidas** (Regra 39). |
| `quando_usar` | [string] | Bullets curtos, verbo no infinitivo. É o que decide a recomendação. |
| `quando_nao` | [string] | Condições negativas: quando NÃO recomendar. |
| `complementa` | [string] | Nomes de outras tools que esta entry complementa. |
| `substitui` | [string] | Tools que esta entry substitui (relação rara). |
| `substituido_por` | [string] | Tools que substituem esta entry. |
| `features` | [string] | Tokens para matching (BM25/overlap). 5–10 itens. |
| `licenca` | string | `MIT` \| `Apache-2.0` \| `Apache-2.0+termos` \| `GPL-3.0` \| `Proprietary`. |
| `regiao` | [string] | `Global` \| `BR` \| `US` \| `EU` \| … |

**Nomes em relações:** quando `complementa`/`substitui` referenciam uma tool
que EXISTE no catálogo, usar o nome canônico exato (Regra 35). Referências a
ferramentas externas (n8n, gws CLI, LiteLLM, Playwright…) são permitidas.

## Gates de curadoria

> **Procedimento passo a passo:** `references/MANUTENCAO.md#como-adicionar-uma-ferramenta-ao-catálogo`.
> Inclui os casos que este schema não cobre: checar duplicata antes de criar,
> escolher o nível, por que não inventar tag, e como preencher as relações.

- **Adicionar tool nova:** frontmatter **completo** (obrigatórios + estruturados) — §7.3 do plano.
- **Editar entry existente:** preencher os campos estruturados se a entry já tinha ≥1.
- **Remover entry:** registrar em `CHANGELOG-CATALOG.md`.
- **Teto de crescimento:** catálogo **≤ 200 tools** (Regra 38: warning ≥160, falha >200).

## Exemplo mínimo (entry nova completa)

```yaml
---
nome: camofox-browser
tag: [Browser]
nivel: 4
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "MIT. Self-host. Requer Docker ou VPS."
url: "https://github.com/jo-inc/camofox-browser"
descricao_curta: "Browser anti-detect (Camoufox = Firefox com fingerprint spoofing em C++) exposto via REST + MCP."
perfil_minimo: Avancado
tags_secundarios: [Dev, Marketing]
quando_usar:
  - "site bloqueia Playwright/Chrome headless"
quando_nao:
  - "site não tem anti-bot (Playwright resolve)"
complementa: [Playwright MCP]
substitui: []
substituido_por: []
features:
  - "Camoufox engine"
  - "MCP server"
licenca: "MIT"
regiao: [Global]
---
```
