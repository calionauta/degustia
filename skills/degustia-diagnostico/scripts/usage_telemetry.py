#!/usr/bin/env python3
"""
usage_telemetry.py — Heatmap de uso do catálogo a partir dos relatórios reais.

Varre `relatorios/*.json` (raiz do repo; NÃO a pasta degustia-output da
skill, que contém fixtures de regressão) e detecta:
  - Ferramentas recomendadas 0 vezes no período (dead weight candidates)
  - Ferramentas sempre juntas (co-ocorrência → cluster candidato a merge)
  - Top recomendações

Normalização de nomes (obrigatória — relatórios usam nomes livres):
  1. remove prefixos "[Tag] " / "[Tag] [Tag2] "
  2. separa combos "A + B"
  3. match por contração de tokens contra os nomes canônicos do catálogo
     (ex.: "[Automação] n8n cloud" → n8n)

Saída:
  docs/usage-heatmap.md  (legível)
  docs/usage-heatmap.json (machine-readable)

Uso:
  python3 scripts/usage_telemetry.py                # últimos 90 dias
  python3 scripts/usage_telemetry.py --since 30d
  python3 scripts/usage_telemetry.py --output-dir /path/relatorios
"""
import argparse
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = SKILL_DIR.parent.parent.parent / "relatorios"
INDEX_PATH = SKILL_DIR / "references" / "ferramentas" / "index.json"
DOCS_DIR = SKILL_DIR / "docs"
HEATMAP_MD = DOCS_DIR / "usage-heatmap.md"
HEATMAP_JSON = DOCS_DIR / "usage-heatmap.json"

TAG_PREFIX_RE = re.compile(r"^(\[[^\]]+\]\s*)+")
COMBO_SPLIT_RE = re.compile(r"\s*\+\s*")


def _fold(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(text))
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def _tokens(text: str, min_len: int = 4) -> set[str]:
    return {t for t in re.split(r"[^a-z0-9]+", _fold(text)) if len(t) >= min_len}


def _normalizar_nome(nome: str, catalogo: list[dict]) -> list[str]:
    """Retorna lista de tools canônicas que o nome do relatório referencia."""
    limpo = TAG_PREFIX_RE.sub("", nome.strip())
    partes = [p.strip() for p in COMBO_SPLIT_RE.split(limpo) if p.strip()]
    partes = partes or [limpo]
    matched: list[str] = []
    for parte in partes:
        parte_tokens = _tokens(parte)
        if not parte_tokens:
            continue
        for tool in catalogo:
            nome_tool = tool.get("nome", "")
            tool_tokens = _tokens(nome_tool)
            if not tool_tokens:
                continue
            if tool_tokens <= parte_tokens or parte_tokens <= tool_tokens:
                if nome_tool not in matched:
                    matched.append(nome_tool)
    return matched


def extract_tool_names(report_path: Path, catalogo: list[dict]) -> set[str]:
    """Extrai e normaliza os nomes de ferramentas referenciados no relatório."""
    try:
        data = json.loads(report_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return set()

    raw_names: set[str] = set()

    def walk(obj) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("ferramenta", "nome") and isinstance(v, str) and v:
                    raw_names.add(v)
                else:
                    walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(data)
    matched: set[str] = set()
    for nome in raw_names:
        matched.update(_normalizar_nome(nome, catalogo))
    return matched


def parse_since(since_str: str) -> datetime:
    if re.match(r"^\d+d$", since_str):
        return datetime.now() - timedelta(days=int(since_str[:-1]))
    return datetime.fromisoformat(since_str)


def build_heatmap(output_dir: Path, since: datetime, catalogo: list[dict]):
    usage = Counter()
    pairs = Counter()
    report_count = 0
    for report_path in sorted(output_dir.glob("*.json")):
        if datetime.fromtimestamp(report_path.stat().st_mtime) < since:
            continue
        tools = extract_tool_names(report_path, catalogo)
        report_count += 1
        for t in tools:
            usage[t] += 1
        for t1 in tools:
            for t2 in tools:
                if t1 < t2:
                    pairs[(t1, t2)] += 1
    return usage, pairs, report_count


def render_markdown(usage, pairs, report_count, catalogo_tools) -> str:
    never_used = sorted({t for t in catalogo_tools if usage.get(t, 0) == 0})
    lines = [
        "# Heatmap de uso do catálogo",
        "",
        f"**Gerado em:** {datetime.now().isoformat()}",
        f"**Relatórios analisados:** {report_count}",
        f"**Ferramentas no catálogo:** {len(catalogo_tools)}",
        f"**Usadas no período:** {len(usage)}",
        "",
        "## Ferramentas nunca recomendadas (dead weight candidates)",
        "",
    ]
    if never_used:
        for t in sorted(never_used):
            lines.append(f"- `{t}`")
    else:
        lines.append("_Nenhuma._")
    lines += ["", "## Ferramentas mais usadas (top 10)", ""]
    for tool, count in usage.most_common(10):
        lines.append(f"- `{tool}`: {count} relatórios")
    lines += [
        "",
        "## Co-ocorrências suspeitas (ratio > 0.5 = sempre juntas)",
        "",
    ]
    # Suporte mínimo: pares com count >= 2 (ratio 1.0 em 1 relatório é ruído).
    suspicious = 0
    for (t1, t2), count in pairs.most_common():
        u1, u2 = usage.get(t1, 0), usage.get(t2, 0)
        if count >= 2 and min(u1, u2) > 0 and count / min(u1, u2) > 0.5:
            lines.append(f"- `{t1}` + `{t2}`: {count}x (ratio={count / min(u1, u2):.2f})")
            suspicious += 1
    if suspicious == 0:
        lines.append("_Nenhuma co-ocorrência acima do threshold (suporte >= 2)._")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", default="90d")
    parser.add_argument("--output-dir", default=None)
    args = parser.parse_args()

    output_dir = Path(args.output_dir) if args.output_dir else OUTPUT_DIR
    if not output_dir.exists():
        print(f"❌ {output_dir} não existe", file=__import__("sys").stderr)
        raise SystemExit(1)

    catalogo = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    catalogo_tools = [t for t in catalogo["ferramentas"]]

    usage, pairs, report_count = build_heatmap(
        output_dir, parse_since(args.since), catalogo_tools
    )

    DOCS_DIR.mkdir(exist_ok=True)
    HEATMAP_MD.write_text(
        render_markdown(usage, pairs, report_count,
                        [t["nome"] for t in catalogo_tools]),
        encoding="utf-8",
    )
    HEATMAP_JSON.write_text(
        json.dumps(
            {
                "gerado_em": datetime.now().isoformat(),
                "relatorios": report_count,
                "usage": dict(usage),
                "pairs": {f"{a}+{b}": c for (a, b), c in pairs.items()},
                "dead_weight": sorted({
                    t["nome"] for t in catalogo_tools if usage.get(t["nome"], 0) == 0
                }),
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"✅ Heatmap gerado: {HEATMAP_MD}")
    print(
        f"   {report_count} relatórios, {len(usage)} tools usadas, "
        f"{len({t['nome'] for t in catalogo_tools if usage.get(t['nome'], 0) == 0})} dead weight"
    )


if __name__ == "__main__":
    main()
