"""
check-cards.py — Lint de INTEGRIDADE: cada fixture de regressão tem um card.

O que este script É:
  Um check de integridade referencial, rápido (ms) e determinístico. Garante que
  toda fixture `tests/golden/regressao-*.txt` tem um card correspondente em
  `tests/golden/expected/regressao-NAME.{json,html}` e que o card é parseável.

O que este script NÃO É:
  Ele NÃO valida que a regra funciona, nem que o card discrimina. Fixture órfã
  (sem card) = teste falso → por isso falha. Mas card presente NÃO prova nada:
  quem prova são `run-golden-reais.py` (semântica, determinístico) e
  `red-proof.py` (o card realmente pega a regressão invertida).

  Nome antigo: `mutation-runner.py`. O nome vinha de um mal-entendido —
  "mutation test" aqui sempre significou *transcript fabricado para exercitar
  UMA regra*, nunca mutação de código (mutmut/cosmic-ray/Stryker). Renomeado em
  2026-09 para não ser confundido com mutation testing de software.

Uso:
  python3 tests/check-cards.py             # exit 0/1
  python3 tests/check-cards.py --verbose   # mostra detalhes

Regras:
  1. Pra cada `tests/golden/regressao-*.txt`:
     - `expected/regressao-NAME.json` OU `.html` deve existir
     - `.json` parseável e com formato A (regras_testadas/deve_conter/
       nao_pode_conter) ou B (relatório: titulo_curto/label_servico/ganhos)
     - `.html` (se existir) deve ter DOCTYPE, `</html>` e >= 1KB
  2. Sem fixture órfã. Sem exceção.
"""

import argparse
import json
import sys
from pathlib import Path

GOLDEN_DIR = Path(__file__).resolve().parent / "golden"
EXPECTED_DIR = GOLDEN_DIR / "expected"
PREFIX = "regressao-"
MIN_HTML_SIZE = 1000


def find_fixtures() -> list[Path]:
    return sorted(GOLDEN_DIR.glob(f"{PREFIX}*.txt"))


def find_card(name: str) -> tuple[Path | None, Path | None]:
    """Busca expected/regressao-NAME.{json,html}."""
    json_path = EXPECTED_DIR / f"{name}.json"
    html_path = EXPECTED_DIR / f"{name}.html"
    return (
        json_path if json_path.exists() else None,
        html_path if html_path.exists() else None,
    )


def validate_card_json(path: Path) -> tuple[bool, str]:
    """Card JSON tem 2 formatos:

    Formato A (metadados do teste — PREFERIDO):
      {"tipo": "sutil|encorpado", "regras_testadas": [...],
       "deve_conter": [...], "nao_pode_conter": [...]}

    Formato B (relatório esperado):
      Tem campos do schema (titulo_curto, label_servico, ganhos, etc.)
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return False, f"JSON inválido: {e}"
    if not isinstance(data, dict):
        return False, "JSON não é objeto"

    is_meta = any(k in data for k in ("regras_testadas", "deve_conter", "nao_pode_conter"))
    is_report = any(k in data for k in ("titulo_curto", "label_servico", "ganhos"))

    if not (is_meta or is_report):
        return False, (
            "JSON não tem formato A (regras_testadas/deve_conter/nao_pode_conter) "
            "nem formato B (titulo_curto/label_servico/ganhos)"
        )

    if "tipo" in data and data["tipo"] not in ("sutil", "encorpado", "projeto"):
        return False, f"tipo inválido: {data['tipo']!r}"
    if "regras_testadas" in data and not isinstance(data["regras_testadas"], list):
        return False, "regras_testadas não é lista"

    return True, ""


def validate_card_html(path: Path) -> tuple[bool, str]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        return False, f"Erro lendo HTML: {e}"
    if "<!DOCTYPE html>" not in text:
        return False, "HTML sem DOCTYPE"
    if len(text) < MIN_HTML_SIZE:
        return False, f"HTML muito pequeno ({len(text)} chars < {MIN_HTML_SIZE})"
    if "</html>" not in text:
        return False, "HTML sem </html>"
    return True, ""


def main() -> None:
    parser = argparse.ArgumentParser(description="Lint de integridade fixture ↔ card")
    parser.add_argument("--verbose", action="store_true", help="Mostra detalhes")
    args = parser.parse_args()

    fixtures = find_fixtures()
    if not fixtures:
        print(f"❌ Nenhuma fixture de regressão em tests/golden/{PREFIX}*.txt")
        sys.exit(1)

    erros: list[str] = []
    com_json = 0
    com_html = 0
    validos = 0

    print(f"🔎 Verificando {len(fixtures)} fixtures de regressão:")
    for fixture in fixtures:
        name = fixture.stem
        json_path, html_path = find_card(name)
        if json_path:
            com_json += 1
        if html_path:
            com_html += 1

        if not json_path and not html_path:
            erros.append(f"{name}: sem card em expected/{name}.{{json,html}}")
            if args.verbose:
                print(f"  ❌ {name}: sem card")
            continue

        msgs: list[str] = []
        ok = False
        if json_path:
            json_ok, json_msg = validate_card_json(json_path)
            msgs.append(f"json: {'ok' if json_ok else json_msg}")
            ok = ok or json_ok
        if html_path:
            html_ok, html_msg = validate_card_html(html_path)
            msgs.append(f"html: {'ok' if html_ok else html_msg}")
            ok = ok or html_ok

        if ok:
            validos += 1
            if args.verbose:
                print(f"  ✅ {name}: {', '.join(msgs)}")
        else:
            erros.append(f"{name}: card inválido — {'; '.join(msgs)}")
            if args.verbose:
                print(f"  ⚠️  {name}: {'; '.join(msgs)}")

    print("\n📊 Integridade:")
    print(f"  Fixtures:          {len(fixtures)}")
    print(f"  Com card JSON:     {com_json}")
    print(f"  Com card HTML:     {com_html}")
    print(f"  Com card válido:   {validos}")

    if erros:
        print(f"\n❌ {len(erros)} fixture(s) órfã(s) ou com card inválido:")
        for e in erros:
            print(f"  • {e}")
        print(
            "\n➡️  Crie o card em expected/ — ver tests/golden/README.md. "
            "Fixture sem card é teste falso."
        )
        sys.exit(1)

    print(f"\n✅ Todas as {len(fixtures)} fixtures têm card válido")
    print("   (integridade ok — semântica é provada por run-golden-reais.py + red-proof.py)")
    sys.exit(0)


if __name__ == "__main__":
    main()
