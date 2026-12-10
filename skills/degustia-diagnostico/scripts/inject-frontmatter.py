#!/usr/bin/env python3
"""
inject-frontmatter.py — Injeta frontmatter YAML em cada entrada de nivel-X.md.

Lê references/ferramentas/index.json (fonte de verdade dos dados estruturados)
e adiciona bloco frontmatter YAML antes de cada entrada `- **[Tag] Nome** ...`
nos arquivos nivel-*.md.

Idempotente: se a entrada já tem frontmatter, substitui pelo novo (não duplica).

Matching robusto:
  - Aceita parênteses no .md: "Custom GPT (ChatGPT)" → casa com "Custom GPT"
  - Aceita "(cloud)" / "(self-host)" / "(Fusion)" no .md → variantes do JSON
  - Aceita tags compostas: "[Orquestrador] [Dev] LobeHub" → tags=["Orquestrador","Dev"]

Uso:
  python3 scripts/inject-frontmatter.py                # processa todos nivel-*.md
  python3 scripts/inject-frontmatter.py --dry-run     # mostra o que faria
  python3 scripts/inject-frontmatter.py --only nivel-1.md   # só um arquivo

Saída:
  Escreve nos .md in-place. Cria .bak antes de sobrescrever.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"
INDEX_PATH = FERRAMENTAS_DIR / "index.json"


def carregar_indice() -> list[dict]:
    """Carrega lista de ferramentas do index.json."""
    with open(INDEX_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("ferramentas", [])


def _formatar_frontmatter(f: dict) -> str:
    """Formata bloco frontmatter YAML.

    Campos com valor None são emitidos como `null` (não omitidos) pra
    preservar compatibilidade com consumers que checam `obj.get('campo') is None`.
    """
    lines = ["---"]
    for key in (
        "nome", "tag", "nivel", "custo_min", "custo_max", "moeda",
        "periodo", "plano_free", "plano_free_limitacao", "url",
        "descricao_curta", "perfil_minimo",
    ):
        if key not in f:
            continue
        val = f[key]
        if isinstance(val, list):
            rendered = "[" + ", ".join(str(x) for x in val) + "]"
            lines.append(f"{key}: {rendered}")
        elif isinstance(val, bool):
            lines.append(f"{key}: {'true' if val else 'false'}")
        elif val is None:
            lines.append(f"{key}: null")
        else:
            s = str(val)
            if any(c in s for c in [":", "#", "&", "*", "!", "|", ">", "<", "%", "@", "`"]) or "\n" in s:
                s_escaped = s.replace("\\", "\\\\").replace('"', '\\"')
                lines.append(f'{key}: "{s_escaped}"')
            else:
                lines.append(f"{key}: {s}")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


# Regex pra entradas: aceita uma ou mais tags no início.
# "[Orquestrador] [Dev] LobeHub — ..." ou "[Transcrição] Tactiq — ..."
ENTRY_RE = re.compile(r"^\- \*\*((?:\[[^\]]+\]\s*)+)([^*]+)\*\*", re.MULTILINE)


def _normalizar_nome(nome: str) -> list[str]:
    """Gera variantes de normalização do nome pra matching.

    - Remove parênteses descritivos: 'Custom GPT (ChatGPT)' → 'Custom GPT'
    - '(cloud)' / '(self-host)' / '(Fusion)' → expande
    - Sufixo '.ai' / '.com' → variações
    """
    nome = nome.split("—", 1)[0].strip()
    variantes = [nome]

    m = re.match(r"^(.+?)\s*\(([^)]+)\)\s*$", nome)
    if m:
        base = m.group(1).strip()
        inside = m.group(2).strip()
        variantes.append(base)
        if inside.lower() == "cloud":
            variantes.append(base)
        elif inside.lower() == "self-host":
            variantes.append(f"{base} self-host")
        elif inside.lower() == "fusion":
            variantes.append(base)
        else:
            # Ex: "Custom GPT (ChatGPT)" → base="Custom GPT"
            pass

    # Sufixo de domínio comum: "multica.ai" → "multica"
    for suf in (".ai", ".com", ".io", ".dev"):
        if nome.lower().endswith(suf):
            base = nome[: -len(suf)]
            variantes.append(base)
            break

    return variantes


def _find_tool(nome: str, por_nome_lower: dict, nivel_esperado: int | None = None) -> dict | None:
    """Busca ferramenta por nome com múltiplas estratégias.

    Se nivel_esperado for passado, prioriza entradas com esse nível.
    Útil quando o JSON tem múltiplas variantes (ex.: n8n nivel 3 cloud +
    n8n self-host nivel 5) e o arquivo (nivel-3.md ou nivel-5.md) indica
    qual é a variante correta.
    """
    variantes = _normalizar_nome(nome)
    # Primeiro tenta match exato priorizando nível esperado
    if nivel_esperado is not None:
        for v in variantes:
            tool = por_nome_lower.get(v.lower())
            if tool and tool.get("nivel") == nivel_esperado:
                return tool
    # Depois match exato sem restrição de nível
    for v in variantes:
        if v.lower() in por_nome_lower:
            return por_nome_lower[v.lower()]
    # Fuzzy: remove espaços, pontos, hífens, underscores
    nome_limpo = re.sub(r"[\s.\-_]", "", nome.lower())
    if nivel_esperado is not None:
        for k, v in por_nome_lower.items():
            k_limpo = re.sub(r"[\s.\-_]", "", k)
            if k_limpo == nome_limpo and v.get("nivel") == nivel_esperado:
                return v
    for k, v in por_nome_lower.items():
        k_limpo = re.sub(r"[\s.\-_]", "", k)
        if k_limpo == nome_limpo:
            return v
    return None


def _extrair_nivel_do_arquivo(path: Path) -> int | None:
    """Extrai número do nível do nome do arquivo (nivel-3.md → 3)."""
    m = re.search(r"nivel-(\d+)\.md$", path.name)
    return int(m.group(1)) if m else None


def processar_arquivo(path: Path, ferramentas: list[dict], dry_run: bool = False) -> dict:
    """Injeta frontmatter em cada entrada de um nivel-X.md. Idempotente."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)

    por_nome = {f["nome"].lower().strip(): f for f in ferramentas}
    nivel_esperado = _extrair_nivel_do_arquivo(path)

    entries = []
    for i, line in enumerate(lines):
        m = ENTRY_RE.match(line.rstrip("\n"))
        if m:
            tags_raw = m.group(1).strip()
            tags = re.findall(r"\[([^\]]+)\]", tags_raw)
            nome_full = m.group(2).strip()
            entries.append((i, tags, nome_full))

    if not entries:
        return {"injected": 0, "skipped": 0, "errors": [f"{path.name}: nenhuma entrada encontrada"]}

    new_lines = lines[:]
    injected = 0
    skipped = 0
    errors = []
    seen_names = set()

    # Reverso pra preservar índices
    for idx in range(len(entries) - 1, -1, -1):
        line_idx, tags, nome = entries[idx]
        nome_norm = nome.lower().strip()

        if nome_norm in seen_names:
            continue
        seen_names.add(nome_norm)

        # Se já tem frontmatter antes, remove
        for j in range(line_idx - 1, max(0, line_idx - 20), -1):
            if new_lines[j].rstrip() == "---":
                chunk = "".join(new_lines[j+1:line_idx])
                if "nome:" in chunk:
                    del new_lines[j:line_idx]
                    break

        f = _find_tool(nome, por_nome, nivel_esperado)
        if not f:
            skipped += 1
            errors.append(f"{path.name}: '{nome}' (linha {line_idx+1}) não encontrado no index.json")
            continue

        # Merge de tags preservando ordem
        if tags:
            existing = list(f.get("tag", []))
            for t in tags:
                if t not in existing:
                    existing.append(t)
            f["tag"] = existing

        fm = _formatar_frontmatter(f)
        fm_lines = [l + "\n" for l in fm.splitlines()]
        new_lines[line_idx:line_idx] = fm_lines
        injected += 1

    if not dry_run and injected > 0:
        backup = path.with_suffix(path.suffix + ".bak")
        backup.write_text(text, encoding="utf-8")
        path.write_text("".join(new_lines), encoding="utf-8")

    return {"injected": injected, "skipped": skipped, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description="Injeta frontmatter YAML em nivel-X.md")
    parser.add_argument("--dry-run", action="store_true", help="Não escreve, só mostra")
    parser.add_argument("--only", help="Processa só este arquivo (ex: nivel-1.md)")
    args = parser.parse_args()

    ferramentas = carregar_indice()
    print(f"📚 {len(ferramentas)} ferramentas no index.json")

    targets = sorted(FERRAMENTAS_DIR.glob("nivel-*.md"))
    if args.only:
        targets = [FERRAMENTAS_DIR / args.only]

    total_injected = 0
    total_skipped = 0
    all_errors = []

    for path in targets:
        result = processar_arquivo(path, ferramentas, dry_run=args.dry_run)
        status = "🔍" if args.dry_run else "✅"
        print(f"  {status} {path.name}: injetadas={result['injected']}, skipped={result['skipped']}")
        total_injected += result["injected"]
        total_skipped += result["skipped"]
        all_errors.extend(result["errors"])

    print(f"\n📊 Total: injetadas={total_injected}, skipped={total_skipped}")
    if all_errors:
        print("\n⚠️  Avisos:")
        for e in all_errors:
            print(f"  • {e}")
        if total_skipped > 0:
            sys.exit(1)


if __name__ == "__main__":
    main()