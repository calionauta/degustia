# AGENTS.md — degustia

Sommelier de IA: an interview, then a curated short list. The judgement is
deterministic (catalogue + ranking + prices); the prose skill only conducts the
conversation. Never let the prose decide *what* is recommended — that is the
product.

## Architecture / Layout

| Path | What it is |
|---|---|
| `skills/degustia-diagnostico/` | Engine: catalogue (`references/ferramentas/nivel-X.md`), interviewer, schemas, renderer, tests |
| `skills/degustia/` | The prose skill hosts install (interview script only, no catalogue) |
| `plugin/` | MCP server, manifests, `skills/degustia/SKILL.md` bundle, `deploy/` |
| `tests/` | Repo-level gates (`test_no_client_data.py`) |

## Commands

Python 3.12 (3.12.3 measured); the engine and the MCP server are stdlib-only. The
schemas need `pydantic` 2.14 and the suites need `pytest` 9.2.

```bash
skills/degustia-diagnostico/scripts/check-catalogo.sh   # the gate: catalogue, suite, ranker precision
skills/degustia-diagnostico/scripts/check-catalogo.sh --fix
python3 -m pytest skills/degustia-diagnostico/tests/ -q
python3 -m pytest plugin/tests/ tests/ -q
```

`check-catalogo.sh` exits non-zero means do not commit. Run it after touching
anything under `skills/degustia-diagnostico/`.

## Rules that bite

- **Catalogue editing**: `nivel-X.md` is the single source. `index.json` is
  generated (`scripts/build-index.py`); never hand-edit it.
- **Relations**: `substitui` ⇔ `substituido_por` must be on both entries (Rule 53
  in `tests/validate-recommendation-policy.py`). `rank_candidates.py` is the only
  consumer — it emits the three relation fields, so a relation nobody reads is a
  bug, not documentation.
- **Version**: `VERSAO` in `plugin/degustia-mcp.py` is the source; both manifests
  must match (`plugin/tests/test_manifests.py`).
- **No client data**: no report, transcript or client name, ever.
  `tests/test_no_client_data.py` and the `.gitignore` are the two lines of
  defence; a `.gitignore` entry does not untrack a file already committed.
- **Deploy = release**: the server's timer deploys the newest `v*` tag within 15
  minutes. A commit on `main` does not go live. Runbook:
  `plugin/deploy/README.md`.

## Don'ts

- Don't put catalogue, prices or ranking into `skills/degustia/SKILL.md` — that
  prose is the interview, and it ships to every host that installs the skill.
- Don't hand-edit `index.json`, and don't add a tool without running the gate;
  an entry is invisible to the ranker unless `quando_usar` / `quando_nao` exist.
- Don't rename `degustia` to `degustia-diagnostico` (or vice versa): two skills
  answering one name made a host load the engine on the wrong request.
- Don't commit a report, transcript, client name or `degustia-output/` — no
  exceptions, not even in fixtures that look fabricated.
- Don't add a dependency to the engine: it must keep running offline.
