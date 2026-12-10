#!/usr/bin/env python3
"""run-taxa-regressao.py — Taxa de acerto multi-run das fixtures de JULGAMENTO.

Por que existe (balde 3)
------------------------
Uma fixture de julgamento rodada UMA vez e passando prova pouco: a saída da
LLM é probabilística — o mesmo transcript pode passar hoje e falhar amanhã.
O `run-regressao-opencode.py` mede "passa com retry" (converge); este script
mede "passa de primeira, N vezes seguidas" (taxa). São perguntas diferentes:

  - run-regressao-opencode.py: a regra É SEGUIDA? (1 PASS com retry basta)
  - run-taxa-regressao.py:    a regra é seguida COM QUE FREQUÊNCIA? (taxa)

Taxa < 100% numa regra de julgamento não é "bug" — é o sinal para (a) subir a
regra para validator determinístico, se expressável, ou (b) documentar a
flakiness e acompanhar a série semanal.

Juiz
----
O veredito de cada run é o MESMO juiz do runner serial: `validar_html` do
`regressao-harness.py` (validate_report.py estrutural + termos do card).
Nenhum juiz novo, nenhum critério novo — só repetição e agregação.

Regras de integridade da medição
--------------------------------
  - UMA tentativa por run, sem retry de validação: retry enviesaria a taxa
    para cima (mediria "passa com retry", que o outro runner já mede).
  - Rate limit NÃO conta como FAIL: conta como "bloqueado" (fora do
    denominador), com 1 backoff + 1 re-tentativa da mesma run.
  - NÃO toca em `.regressao-done`: medir taxa não é evidência de PASS.
  - Serial de propósito (mesmo motivo do runner: modelo free satura).

Uso:
  python3 tests/harness/run-taxa-regressao.py --core --runs 3
  python3 tests/harness/run-taxa-regressao.py --only sem-dor --runs 2
  python3 tests/harness/run-taxa-regressao.py --core --runs 5 --gate 0.8

  Série semanal (balde 3): rode 1x/semana e compare os JSONs em
  degustia-output/.taxa-*.json.

Env (mesmos do runner + 1):
  REGRESSAO_OPENCODE_MODEL / REGRESSAO_OPENCODE_TIMEOUT / REGRESSAO_BACKOFF_S
  TAXA_PACING_S   pausa entre runs consecutivos (default 30)

Exit 0 = medição concluída (mesmo com FAILs de julgamento, sem --gate);
com --gate R, exit 1 se alguma fixture com ≥1 run válida ficar abaixo de R.
"""

import argparse
import datetime
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent.parent
GOLDEN_DIR = SKILL_DIR / "tests" / "golden"
DEGUSTIA_OUTPUT = SKILL_DIR / "degustia-output"

HARNESS_DIR = Path(__file__).resolve().parent


def _load(nome: str, arquivo: str):
    spec = importlib.util.spec_from_file_location(nome, HARNESS_DIR / arquivo)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ── Agregação pura (testável sem LLM) ─────────────────────────────────────

VALIDOS = ("pass", "fail")


def resumir(resultados: dict[str, list[str]]) -> dict:
    """Agrega runs por fixture. `resultados`: nome -> lista de
    'pass' | 'fail' | 'bloqueado'. Retorna nome -> {runs, validos, pass, taxa}."""
    resumo = {}
    for nome, runs in resultados.items():
        validos = [r for r in runs if r in VALIDOS]
        passes = sum(1 for r in validos if r == "pass")
        resumo[nome] = {
            "runs": len(runs),
            "validos": len(validos),
            "bloqueados": len(runs) - len(validos),
            "pass": passes,
            "taxa": (passes / len(validos)) if validos else None,
        }
    return resumo


def formatar_tabela(resumo: dict) -> str:
    """Tabela legível do resumo. Pura (sem I/O)."""
    linhas = ["fixture                    runs  pass  taxa"]
    for nome in sorted(resumo):
        r = resumo[nome]
        taxa = f"{r['taxa']:.0%}" if r["taxa"] is not None else "  sem runs válidas"
        linhas.append(
            f"{nome[:26]:26} {r['runs']:>4}  {r['pass']:>4}  {taxa}"
        )
    return "\n".join(linhas)


def abaixo_do_gate(resumo: dict, gate: float) -> list[str]:
    """Fixtures com taxa (sobre runs válidas) abaixo do gate."""
    return sorted(
        n for n, r in resumo.items()
        if r["taxa"] is not None and r["taxa"] < gate
    )


# ── Medição (com LLM) ─────────────────────────────────────────────────────

def medir_fixture(runner, mh, fixture: Path, runs: int, pacing: int) -> list[str]:
    """Roda a fixture N vezes (1 tentativa por run). Retorna vereditos."""
    nome = fixture.stem
    transcript = mh.carregar_transcript(fixture)
    prompt = mh.montar_prompt_subagente(transcript)
    html = DEGUSTIA_OUTPUT / f"{nome}.html"
    vereditos: list[str] = []

    for i in range(1, runs + 1):
        print(f"  → run {i}/{runs}...", flush=True)
        mtime_previo = html.stat().st_mtime if html.exists() else 0.0
        tentativas = 0
        while True:
            tentativas += 1
            sucesso, saida = runner.rodar_opencode(prompt, nome)
            gerou = html.exists() and html.stat().st_mtime > mtime_previo
            if gerou:
                ok = mh.validar_html(str(html), transcript["tipo"], transcript["vcard"])
                vereditos.append("pass" if ok else "fail")
                print(f"    {'✅ PASS' if ok else '❌ FAIL'} (juiz: validar_html)")
                break
            if runner.RATE_LIMIT_RE.search(saida) and tentativas == 1:
                espera = runner.BACKOFF_S
                print(f"    ⏳ rate limit — 1 backoff {espera}s e re-tenta a run")
                time.sleep(espera)
                continue
            if runner.RATE_LIMIT_RE.search(saida):
                vereditos.append("bloqueado")
                print("    ⛔ bloqueado (rate limit persistente — fora da taxa)")
                break
            motivo = (saida.strip().splitlines()[-1][:100]
                      if saida.strip() else "sem saída")
            vereditos.append("fail")
            print(f"    ❌ FAIL (sem HTML novo; opencode ok={sucesso}: {motivo})")
            break
        if i < runs:
            time.sleep(pacing)
    return vereditos


def main() -> int:
    ap = argparse.ArgumentParser(description="Taxa multi-run das fixtures de julgamento")
    ap.add_argument("--only", default="", help="prefixo para filtrar testes")
    ap.add_argument("--core", action="store_true",
                    help="só o subconjunto de julgamento crítico (default se sem --only)")
    ap.add_argument("--runs", type=int, default=3, help="runs por fixture (default 3)")
    ap.add_argument("--gate", type=float, default=None,
                    help="ex.: 0.8 — exit 1 se alguma taxa ficar abaixo")
    ap.add_argument("--pacing", type=int,
                    default=int(os.environ.get("TAXA_PACING_S", "30")),
                    help="pausa entre runs (s)")
    args = ap.parse_args()

    runner = _load("runner_taxa", "run-regressao-opencode.py")
    mh = _load("mh_taxa", "regressao-harness.py")

    fixtures = sorted(GOLDEN_DIR.glob("regressao-*.txt"))
    if args.only:
        fixtures = [t for t in fixtures if args.only in t.stem]
    else:
        # default: core (julgamento crítico). --only acima tem precedência.
        fixtures = [t for t in fixtures
                    if t.stem.replace("regressao-", "") in runner.CORE_REGRESSAO]

    if not fixtures:
        print("❌ Nenhuma fixture no escopo")
        return 1
    if args.runs < 1:
        print("❌ --runs precisa ser ≥ 1")
        return 1

    print(f"📊 Taxa multi-run via opencode ({runner.MODEL}) — "
          f"{len(fixtures)} fixtures × {args.runs} runs, 1 tentativa/run")
    print(f"   timeout={runner.TIMEOUT_S}s | pacing={args.pacing}s "
          f"| .regressao-done NÃO é tocado\n")

    resultados: dict[str, list[str]] = {}
    for t in fixtures:
        print(f"=== {t.stem} ===")
        resultados[t.stem] = medir_fixture(runner, mh, t, args.runs, args.pacing)

    resumo = resumir(resultados)
    print("\n=== TAXA ===")
    print(formatar_tabela(resumo))

    stamp = datetime.datetime.now().strftime("%Y-%m-%dT%H-%M")
    out = DEGUSTIA_OUTPUT / f".taxa-{stamp}.json"
    out.write_text(json.dumps(
        {"quando": stamp, "runs_por_fixture": args.runs,
         "resultados": resultados, "resumo": resumo},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n💾 Série semanal: {out} (compare com .taxa-*.json anteriores)")

    if args.gate is not None:
        ruins = abaixo_do_gate(resumo, args.gate)
        if ruins:
            print(f"\n❌ Abaixo do gate {args.gate:.0%}: {', '.join(ruins)}")
            return 1
        print(f"\n✅ Todas acima do gate {args.gate:.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
