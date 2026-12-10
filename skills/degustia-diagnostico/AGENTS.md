# degustia-diagnostico — Agent Guide

## Overview

This skill generates structured HTML diagnostic reports for the Sommelier de IA service.
It follows a **Schema → Render** architecture: the LLM generates validated JSON (not raw HTML),
then `scripts/render.py` converts it deterministically.

## Architecture (read in order)

```
SKILL.md                → Entry point. Loaded by agent system.
references/CORE/        → MUST read: workflow, schemas, prioritization, config.
references/DEEP/        → Read per workflow step (strategy files, ROI, bonus).
schemas/                → Pydantic models. JSON contract for each report type.
scripts/render.py       → Converts validated JSON→HTML. Never edit templates directly.
scripts/validate_report.py → Structural + content validation.
tests/                  → Regression fixture suite (golden + regressao-*).
```

## Before modifying ANY file

Read `references/CORE/03-priorizacao.md` — it defines the official tool prioritization
hierarchy (Level 1a → 1b → 2 → 3) that ALL recommendations must follow.

## Test layers (run ALL before/after changes)

| Command | What it tests | LLM needed? | Time |
|---------|---------------|-------------|------|
| `bash scripts/git-hooks/pre-commit` | Drift + validator + pytest (catálogo, ranker, typos, evidência/fluxo) + precisão do ranker (≥80%) | No | ~15s |
| `bash tests/run-eval.sh` | Structural validation + validator + golden transcripts | No | 5s |
| `bash tests/verify-expected.sh` | Expected HTMLs match validation cards | No | 3s |
| `bash scripts/test/run.sh` | Legacy bash script tests | No | 2s |
| `python3 tests/check-cards.py` | Integridade: toda fixture `regressao-*` tem card | No | <1s |
| `python3 tests/run-golden-reais.py` | Semântica no HTML commitado (schema, render, catálogo, URL alucinada, evidência literal) + anti-stale | No | ~2s |
| `python3 tests/red-proof.py` | Cada card DISCRIMINA (senão é decoração) e aponta regra viva | No | <1s |
| `python3 tests/harness/run-regressao-opencode.py --core` | Verdicto das fixtures de JULGAMENTO via opencode (serial, backoff) | Yes | 1.5-2.5h |
| `python3 -m pytest tests/ -q` | Pytest total (236 testes no diretório `tests/`) | No | ~10s |

**Minimum before commit:**
```bash
bash scripts/git-hooks/pre-commit  # drift + validator + pytest
bash tests/run-eval.sh             # must pass
bash tests/verify-expected.sh      # must pass
bash scripts/test/run.sh           # must pass
```

### Quando rodar as fixtures de julgamento (gatilhos)

A camada LLM NÃO roda em todo commit — custa ~8-20min por fixture encorpada e
depende do modelo free (rate limit). Rode o core set
(`run-regressao-opencode.py --core`, 12 fixtures) SOMENTE nestes gatilhos:

| Gatilho | O que rodar |
|---|---|
| Mudou regra em `references/CORE/03-priorizacao.md` | `--core` (ou `--only <fixture>` afetada) |
| Mudou schema/validator novo (`schemas/*.py`) | pytest cobre deterministicamente; rode `--core` como sanidade |
| Mudou catálogo (`references/ferramentas/nivel-*.md`) | `--only` das fixtures da tag afetada |
| Antes de usar a skill com cliente real / release | `--core` completo |

Regra de ouro: **todo validator novo entra no schema + pytest (determinístico,
segundos).** A camada LLM é só para regras de JULGAMENTO que validator nenhum
expressa (priorização, andaime, carga justa). Se a regra pode ser validator,
não vire fixture de regressão.

> **Nunca mutation testing.** `mutation-*` era o nome antigo destas fixtures
> (renomeado para `regressao-*` em 2026-09) e NUNCA significou mutação de código.
> Não adicione mutmut/cosmic-ray/Stryker/PIT/go-mutate: o gargalo são os
> oráculos, não o executor, e mutar o output não descobre nada que os cards
> humanos já não peguem.

**Não automatize via cron/GitHub Actions:** o teste de julgamento precisa de
LLM + websearch ao vivo + modelo local (opencode CLI). Num runner de CI vira
flakiness (rate limit, resultado probabilístico) e custo — o determinístico
já cobre isso em segundos em todo push.

**Testes novos (plano de escala @150):** `tests/test_rank_candidates.py` cobre
routing determinístico (SEO→Treg, Gateway→Executor, Browser→camofox), filtro
de perfil, diversidade MMR e BM25 (IDF demove termos comuns).
`tests/eval-rank-precision.py` (issue 4t9m) mede precisão@3 do ranker contra
14 casos rotulados (7 golden reais: iniciante, volume-alto, transcricao + 7
curadoria N4/N5 cobrindo as 5 camadas) com gate ≥80% — roda no pre-commit e
no CI. O validator (regras 34–41) cobre schema estruturado, consistência de
nomes, nota ético-legal do camofox, growth gate (≤200 tools), sync da
taxonomia, **tradeoffs estruturados em 100% do catálogo (regra 40)** e
**presença de evidencia/fluxo no schema+template+render (regra 41)**.

**Evidência e fluxo no relatório (propostas de UX):** `FerramentaDetalhe.evidencia`
(citações literais 1–3 por ferramenta, validadas como substring do transcript
no `run-golden-reais.py`) e `fluxo_atual` (diagrama CSS puro 2–8 etapas com
tipos confirmado/lacuna/duvida; lacuna/duvida exigem `detalhe` com hipóteses
— nunca assumir passo não dito). Cobertos por `TestEvidenciaEFluxo` (9 testes)
e regra 41. Diagrama é gerado dos dados validados (nunca HTML livre da LLM).

**Before pushing to main:**
```bash
bash tests/harness/run-regressao-opencode.py --core  # fixtures de julgamento (sob demanda, ver gatilhos acima)
```

## When modifying each component

### SKILL.md (main instructions)
- After changes, ALL expected HTMLs must be regenerated:
  ```bash
  python3 tests/harness/run-regressao-opencode.py --core  # regenerates regression expected HTMLs
  # For golden transcripts: re-run skill with each transcript manually
  ```
- Run `bash tests/run-eval.sh` — the golden transcript validation cards may need updating

### schemas/report_encorpado.py (Pydantic model)
- After adding/removing fields, update `MARKER_MAP_ENCORPADO` and `BLOCK_MAP_ENCORPADO`
- Run `python3 -c "from schemas.report_encorpado import ReportEncorpado; print('OK')"`
- Run `bash tests/run-eval.sh` — golden transcript JSONs must still validate

### scripts/render.py
- After changing rendering logic, regen all expected HTMLs:
  ```bash
  # For each expected HTML
  python3 scripts/render.py encorpado <path/to/json> --output tests/golden/expected/<name>.html
  ```

### tests/golden/ (transcripts + validation cards)
- Adding a new golden transcript: create `transcript-<name>.txt` + `expected/<name>.json`
- Adding a regression fixture: create `regressao-<name>.txt` + `expected/regressao-<name>.json`
- The `regras_testadas` field must reference the exact rule from `03-priorizacao.md`
  (cite the FILE — `red-proof.py` fails on dead references)
- The card must DISCRIMINATE: `deve_conter`/`nao_pode_conter`, or `coberto_por`
  pointing at a deterministic test when the rule is slot-scoped

### references/CORE/03-priorizacao.md (prioritization rules)
- After changing rules, ALL regression validation cards (`regras_testadas` field) must be updated
- Run `python3 tests/red-proof.py` — dead references fail the gate
- Run the LLM suite (`--core`) to verify the new rules are actually followed

## CI pipeline

`.github/workflows/validate.yml` runs on push/PR (tudo determinístico, ~1min):
- Structural validation (`run-eval.sh`) — cards de termo sobre os HTMLs esperados
- Pytest total (`pytest tests/ -q`) — 236 testes
- Ranker precision (gate ≥80%)
- Integridade fixture ↔ card (`check-cards.py`)
- Semântica no HTML commitado + anti-stale (`run-golden-reais.py`)
- Red-proof dos cards (`red-proof.py`)
- Recommendation policy + legacy tests + Python syntax check

No API key needed. Runs in seconds.

## Key design decisions

1. **Schema → Render**, not fill-html-directly: JSON validated by Pydantic catches structural
   errors before they reach HTML. ~80 `[[ ]]` markers eliminated.

2. **3-level prioritization** (03-priorizacao.md): client's existing tools → Skills →
   pre-selected catalog → web-discovered (exception). Grounded in 4 independent 2026 studies.

3. **Tiered testing**: fast structural checks in CI (5s), full LLM tests pre-commit (5-15min).

4. **Golden transcripts as regression fixtures**: each transcript + validation card documents
   expected behavior. When rules change, cards update.

## Regenerating expected HTMLs after skill changes

```bash
# 1. Run the skill with each regression fixture
# 2. Copy generated HTMLs
cp degustia-output/regressao-*.html tests/golden/expected/

# 3. Verify
bash tests/verify-expected.sh
bash tests/run-eval.sh
```

## Maintenance — tool catalog audit

Two layers: **mechanical** (fast, 100% coverage) + **semantic** (LLM + web search, only candidates).

### Layer 1: Mechanical audit

```bash
# Full: parses all tools + HTTP checks on URLs
python3 scripts/audit-catalogo.py

# Quick (skip HTTP)
python3 scripts/audit-catalogo.py --quick

# JSON output
python3 scripts/audit-catalogo.py --json
```

Exit code 1 if any dead URLs found (excluding WAF-protected) — **blocker** for any catalog commit.

| Check | What it detects |
|---|---|
| **URLs** | Dead (404/DNS), WAF-protected, relevant redirects (rebrand/repo rename) vs trivial (www/sign-in) |
| **Tags** | Unknown tags, missing tags |
| **Campos obrigatórios** | `O que faz` or `Quando usar` missing |
| **Campos opcionais** | `Diferencial` or `Quando evitar` missing (⚠️) |
| **Camada×Tag** | Tag unexpected for tool's level |
| **Preços** | Entries not modified in 90+ days |

### Layer 2: Semantic audit (LLM + web search)

Generates a prioritized candidate list. Then load the skill instruction to
process each candidate with web search + LLM re-evaluation.

```bash
# Generate candidates (P0→P3 priority), budget=10 default
python3 scripts/audit-catalogo.py --deep --budget=10

# Then process candidates with the semantic audit skill:
# → Carregar references/DEEP/auditoria-semantica.md
# → Abrir audit-candidatos.json
# → Para cada candidato: web search + LLM critique
# → Produzir relatório com veredito (✅/⚠️/🔀/❌)
```

| Priority | Trigger | Action |
|---|---|---|
| **P0** | Dead URL or actionable redirect | Always audited |
| **P1** | Missing required field OR 90+ days stale | Audited up to budget |
| **P2** | Missing optional field | Audited if budget remains |
| **P3** | Low priority | Sampled (20% chance) |

### State tracking

The script saves audit dates to `.audit-state.json`. When loading the skill,
check this file:

```bash
cat .audit-state.json
```

If `ultimo_audit_semantico` is >90 days ago, the script prints a warning
automatically. Before modifying the catalog, suggest running a full cycle:

```bash
python3 scripts/audit-catalogo.py                # mechanical + staleness check
python3 scripts/audit-catalogo.py --deep         # semantic candidates
# → process candidates with references/DEEP/auditoria-semantica.md
```

### Cycle

```bash
# Every ~3 months:
python3 scripts/audit-catalogo.py                # mechanical check
python3 scripts/audit-catalogo.py --deep         # semantic candidate list
# → process candidates with auditoria-semantica.md (LLM + web search)
# → fix issues found
# → re-run audit to confirm clean

# Before any catalog change:
python3 scripts/audit-catalogo.py --quick        # must exit 0
```

## Emergency: if something breaks

1. `git stash` your changes
2. `bash tests/run-eval.sh` — verify baseline passes
3. Apply changes incrementally, running tests after each step
4. If tests fail, the change broke something — revert or fix
