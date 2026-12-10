#!/usr/bin/env python3
"""
build-index.py — Regenera references/ferramentas/index.json a partir dos frontmatters
em nivel-X.md.

Single source of truth: os arquivos nivel-X.md (com frontmatter YAML em cada entry).
Saída: index.json estruturado, equivalente ao JSON atual.

Uso:
  python3 scripts/build-index.py                # escreve index.json
  python3 scripts/build-index.py --dry-run      # mostra diff vs JSON atual
  python3 scripts/build-index.py --check        # exit 1 se drift (CI)

Schema de saída (mantém compatibilidade com consumers existentes):
  {
    "$schema": "degustia/ferramentas-index-v1",
    "version": "1.0",
    "atualizado_em": "YYYY-MM",
    "moeda_padrao": "USD",
    "fonte": "...",
    "uso": "...",
    "ferramentas": [ {...}, ... ],
    "tags": { "Tag": "Descrição", ... }
  }

Tags são extraídas automaticamente das entradas + mapa canônico hardcoded
(00-intro.md mantém a lista oficial de tags + descrições; aqui só derivamos
as tags presentes nas entries).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"
INDEX_PATH = FERRAMENTAS_DIR / "index.json"

# Descrições canônicas das tags. Lidas de references/ferramentas/00-intro.md
# (single source of truth) via scripts/parse_tags.py. NÃO duplicar aqui.
from parse_tags import carregar_tags as _carregar_tags_intro

TAG_DESCRIPTIONS = _carregar_tags_intro()  # type: ignore[assignment]


def parsear_frontmatters(path: Path) -> list[dict]:
    """Lê um nivel-X.md e retorna lista de dicts (um por frontmatter).

    Estratégia: para cada entry `- **[Tag] Nome**`, olha as linhas IMEDIATAMENTE
    anteriores. Se houver um bloco `--- ... ---`, parseia como YAML.
    Se NÃO houver frontmatter, gera entry básica a partir do nome parseado.
    """
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    results = []
    seen_names = set()

    for i, line in enumerate(lines):
        if not re.match(r"^\- \*\*\[[^\]]+\]", line):
            continue
        # Parseia nome da entry: `- **[Tag] Nome** — descrição`
        m = re.match(r"^\- \*\*\[([^\]]+)\]\s+([^*]+)\*\*", line)
        if not m:
            continue
        tag = m.group(1).strip()
        nome_full = m.group(2).strip()
        # Remove " (parentese)" descritivo
        nome = re.sub(r"\s*\([^)]+\)\s*$", "", nome_full).strip()

        # Procura frontmatter imediatamente antes
        data = None
        if i >= 2 and lines[i - 1].strip() == "---":
            start = i - 2
            while start >= 0 and lines[start].strip() != "---":
                start -= 1
            if start >= 0:
                yaml_text = "\n".join(lines[start + 1 : i - 1])
                try:
                    parsed = yaml.safe_load(yaml_text)
                    if isinstance(parsed, dict) and "nome" in parsed:
                        data = parsed
                except yaml.YAMLError:
                    pass

        # Se não tem frontmatter, gera entry básica
        if not data:
            data = {
                "nome": nome,
                "tag": [tag],
                "nivel": int(re.search(r"nivel-(\d+)", path.name).group(1)) if re.search(r"nivel-(\d+)", path.name) else 1,
                "custo_min": 0,
                "custo_max": 0,
                "moeda": "USD",
                "periodo": "mes",
                "plano_free": True,
                "plano_free_limitacao": None,
                "url": "",
                "descricao_curta": "(descrição não catalogada — atualize frontmatter)",
                "perfil_minimo": "Iniciante",
            }

        if data["nome"] in seen_names:
            continue
        seen_names.add(data["nome"])
        results.append(data)
    return results


def _garantir_campos(f: dict) -> dict:
    """Normaliza campos opcionais pra evitar inconsistências.

    Preserva a ORDEM das tags como aparecem no frontmatter (não reordena).
    """
    if "custo_min" not in f:
        f["custo_min"] = 0
    if "custo_max" not in f:
        f["custo_max"] = f.get("custo_min", 0)
    if "moeda" not in f:
        f["moeda"] = "USD"
    if "periodo" not in f:
        f["periodo"] = "mes"
    if "plano_free" not in f:
        f["plano_free"] = f.get("custo_min", 0) == 0
    if isinstance(f.get("tag"), str):
        f["tag"] = [f["tag"]]
    return f


def construir_indice() -> dict:
    """Lê todos os nivel-X.md e retorna dict do índice."""
    arquivos = sorted(FERRAMENTAS_DIR.glob("nivel-*.md"))
    ferramentas = []
    tags_presentes = set()

    for path in arquivos:
        entries = parsear_frontmatters(path)
        for f in entries:
            f = _garantir_campos(f)
            ferramentas.append(f)
            for t in f.get("tag", []):
                tags_presentes.add(t)

    # Tags dict só com tags presentes
    tags_dict = {t: TAG_DESCRIPTIONS.get(t, "") for t in sorted(tags_presentes)}

    return {
        "$schema": "degustia/ferramentas-index-v1",
        "version": "1.0",
        "atualizado_em": date.today().strftime("%Y-%m"),
        "moeda_padrao": "USD",
        "fonte": (
            "references/ferramentas/nivel-{1,2,3,4,5}.md (frontmatter YAML) "
            "+ tool-caveats.md. Gerado por scripts/build-index.py a partir "
            "dos frontmatters — NÃO editar manualmente."
        ),
        "uso": (
            "Carregado no Passo 1.4 do workflow para filtrar candidatos por tag, "
            "custo e nível. Habilita o warning automático em "
            "scripts/validate_report.py."
        ),
        "ferramentas": ferramentas,
        "tags": tags_dict,
    }


def _normalizar_json(obj) -> str:
    """JSON com chaves ordenadas pra diffs estáveis."""
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True)


def main():
    parser = argparse.ArgumentParser(description="Regenera index.json a partir dos frontmatters")
    parser.add_argument("--dry-run", action="store_true", help="Não escreve, só mostra diff")
    parser.add_argument("--check", action="store_true", help="Exit 1 se drift detectado")
    args = parser.parse_args()

    novo = construir_indice()

    if args.check:
        if not INDEX_PATH.exists():
            print(f"❌ {INDEX_PATH} não existe — rode build-index.py primeiro")
            sys.exit(1)
        atual = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        novo_norm = _normalizar_json(novo)
        atual_norm = _normalizar_json(atual)
        if novo_norm == atual_norm:
            print(f"✅ index.json em sincronia ({len(novo['ferramentas'])} ferramentas)")
            sys.exit(0)
        else:
            print(f"❌ Drift detectado em index.json")
            # Mostra resumo das diferenças
            novas = {f["nome"] for f in novo["ferramentas"]}
            atuais = {f["nome"] for f in atual.get("ferramentas", [])}
            if novas - atuais:
                print(f"  Adicionadas: {sorted(novas - atuais)}")
            if atuais - novas:
                print(f"  Removidas: {sorted(atuais - novas)}")
            comuns = novas & atuais
            diffs_campo = []
            for n in novo["ferramentas"]:
                if n["nome"] not in comuns:
                    continue
                a = next(x for x in atual["ferramentas"] if x["nome"] == n["nome"])
                for k in ("custo_min", "custo_max", "plano_free", "nivel", "tag"):
                    if n.get(k) != a.get(k):
                        diffs_campo.append(f"{n['nome']}.{k}: {a.get(k)!r} → {n.get(k)!r}")
            if diffs_campo:
                print(f"  Campos alterados:")
                for d in diffs_campo[:10]:
                    print(f"    • {d}")
                if len(diffs_campo) > 10:
                    print(f"    ... +{len(diffs_campo) - 10} mais")
            print("\nRode `python3 scripts/build-index.py` para sincronizar")
            sys.exit(1)

    if args.dry_run:
        if INDEX_PATH.exists():
            atual = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            novo_norm = _normalizar_json(novo)
            atual_norm = _normalizar_json(atual)
            if novo_norm == atual_norm:
                print(f"✅ Sem mudanças ({len(novo['ferramentas'])} ferramentas)")
                return
            else:
                print("🔍 Drift detectado. Diff:")
                import difflib
                diff = difflib.unified_diff(
                    atual_norm.splitlines(keepends=True),
                    novo_norm.splitlines(keepends=True),
                    fromfile="atual",
                    tofile="novo",
                    n=3,
                )
                sys.stdout.writelines(diff)
        else:
            print(f"🔍 index.json não existe. Seria criado com {len(novo['ferramentas'])} ferramentas")
        return

    # Escreve
    novo_texto = _normalizar_json(novo) + "\n"
    if INDEX_PATH.exists():
        backup = INDEX_PATH.with_suffix(".json.bak")
        backup.write_text(INDEX_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    INDEX_PATH.write_text(novo_texto, encoding="utf-8")
    print(f"✅ index.json atualizado: {len(novo['ferramentas'])} ferramentas, {len(novo['tags'])} tags")


if __name__ == "__main__":
    main()