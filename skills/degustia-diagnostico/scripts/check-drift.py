#!/usr/bin/env python3
"""
check-drift.py — Detecta drift entre nivel-X.md (fonte) e index.json (derivado).

Complementa scripts/build-index.py --check com checagens estruturais extras:
  - Drift de schema: campo extra no JSON que não existe no frontmatter
  - Campos obrigatórios faltando em alguma entrada
  - Tags sem nenhuma entrada
  - Ferramentas sem tag
  - URLs duplicadas

Uso:
  python3 scripts/check-drift.py            # roda todas as checagens, exit 1 se drift
  python3 scripts/check-drift.py --strict   # trata warnings como erros

Exit 0 = tudo OK, 1 = drift detectado, 2 = warnings.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"
INDEX_PATH = FERRAMENTAS_DIR / "index.json"

CAMPOS_OBRIGATORIOS = {
    "nome", "tag", "nivel", "custo_min", "custo_max",
    "moeda", "periodo", "plano_free", "url",
}
CAMPOS_OPCIONAIS = {
    "plano_free_limitacao", "descricao_curta", "perfil_minimo",
}
# Campos de qualidade de curadoria: hoje 100% das entries têm; se uma
# regressão remover, o warning sinaliza antes de chegar no ranker/eval.
CAMPOS_QUALIDADE = {"descricao_curta", "quando_usar", "quando_nao"}
PLACEHOLDER_DESC = "(descrição não catalogada — atualize frontmatter)"
# Tags válidas lidas de 00-intro.md (single source of truth via parse_tags.py).
# NÃO duplicar aqui.
import sys
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))
from parse_tags import carregar_tags_conhecidas as TAGS_CONHECIDAS_FN
TAGS_CONHECIDAS = TAGS_CONHECIDAS_FN()


def carregar_indice() -> dict:
    if not INDEX_PATH.exists():
        print(f"❌ {INDEX_PATH} não existe — rode build-index.py primeiro")
        sys.exit(1)
    with open(INDEX_PATH, encoding="utf-8") as f:
        return json.load(f)


def _regex_frontmatters():
    return re.compile(
        r"^---\s*\n(.*?)\n---\s*\n(?=- \*\*\[[^\]]+\])",
        re.MULTILINE | re.DOTALL,
    )


def extrair_ferramentas_dos_md() -> list[dict]:
    """Parsea frontmatters de todos os nivel-X.md.

    Estratégia: usa o mesmo parser do build-index (mais robusto), que gera
    entries básicas para entries sem frontmatter. Garante que o validador
    enxerga TODAS as ferramentas (não só as com frontmatter).
    """
    # Importa dinamicamente (scripts/ tem hífen)
    import importlib.util
    spec = importlib.util.spec_from_file_location("bi", FERRAMENTAS_DIR.parent.parent / "scripts" / "build-index.py")
    bi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bi)
    ferramentas = []
    for path in sorted(FERRAMENTAS_DIR.glob("nivel-*.md")):
        ferramentas.extend(bi.parsear_frontmatters(path))
    return ferramentas


def checar_drift(ferramentas_md: list[dict], indice: dict) -> tuple[list[str], list[str]]:
    """Retorna (erros, warnings)."""
    erros = []
    warns = []

    # 1. Drift básico: quantidade difere
    if len(ferramentas_md) != len(indice.get("ferramentas", [])):
        erros.append(
            f"Quantidade difere: {len(ferramentas_md)} nos .md vs "
            f"{len(indice.get('ferramentas', []))} no JSON"
        )

    # 2. Compara cada entrada
    md_por_nome = {f["nome"]: f for f in ferramentas_md if "nome" in f}
    json_por_nome = {f["nome"]: f for f in indice.get("ferramentas", [])}

    adicionadas = set(json_por_nome) - set(md_por_nome)
    removidas = set(md_por_nome) - set(json_por_nome)
    if adicionadas:
        erros.append(f"No JSON mas não no .md (drift): {sorted(adicionadas)}")
    if removidas:
        erros.append(f"No .md mas não no JSON (drift): {sorted(removidas)}")

    comuns = set(md_por_nome) & set(json_por_nome)
    for nome in sorted(comuns):
        m = md_por_nome[nome]
        j = json_por_nome[nome]
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in m:
                warns.append(f"{nome}: frontmatter sem campo obrigatório '{campo}'")
            elif str(m[campo]) != str(j.get(campo)):
                erros.append(
                    f"{nome}.{campo}: md={m[campo]!r} ≠ json={j.get(campo)!r}"
                )

    # 3. Campos obrigatórios faltando
    for f in ferramentas_md:
        nome = f.get("nome", "<sem nome>")
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in f:
                warns.append(f"{nome}: frontmatter sem campo obrigatório '{campo}'")

    # 3b. Qualidade de curadoria: descricao_curta/quando_usar/quando_nao.
    # Esses campos alimentam o ranker (BM25 sobre campos estruturados) e o
    # eval de precisão; placeholder ou ausência = entry invisível pro ranker.
    for f in ferramentas_md:
        nome = f.get("nome", "<sem nome>")
        desc = f.get("descricao_curta") or ""
        if not desc or PLACEHOLDER_DESC in str(desc):
            warns.append(
                f"{nome}: descricao_curta ausente/placeholder — entry invisível "
                f"pro ranker (rankeia por campos estruturados)"
            )
        for campo in ("quando_usar", "quando_nao"):
            if not f.get(campo):
                warns.append(
                    f"{nome}: sem '{campo}' — compensação não estruturada; "
                    f"o ranker não consegue pontuar essa entry"
                )

    # 4. Tags vazias
    for f in ferramentas_md:
        if not f.get("tag"):
            warns.append(f"{f.get('nome', '?')}: tag vazia")
        for t in f.get("tag", []):
            if t not in TAGS_CONHECIDAS:
                warns.append(f"{f.get('nome', '?')}: tag '{t}' não está em TAGS_CONHECIDAS")

    # 5. Tags sem nenhuma entrada
    # Exclui tags sem entrada conhecidas (Marketing, Sales) — existem na
    # especificação do 00-intro.md mas nenhuma entrada as usa atualmente.
    # Quando uma entrada com essas tags for adicionada, o warning some.
    # Tags presentes incluem tags_secundarios (ex.: ChatGPT tem [Pensamento]
    # como secundária para deep research) — senão a tag existe no ranker mas
    # o aviso nunca some.
    tags_presentes = set()
    for f in ferramentas_md:
        tags_presentes.update(f.get("tag", []) or [])
        tags_presentes.update(f.get("tags_secundarios", []) or [])
    tags_orfas_aceitas = {"Marketing", "Sales"}
    tags_orfas = (TAGS_CONHECIDAS - tags_presentes) - tags_orfas_aceitas
    if tags_orfas:
        warns.append(f"Tags sem nenhuma entrada: {sorted(tags_orfas)}")

    # 6. URLs duplicadas — esperado quando:
    #   (a) Variantes cloud/self-host da mesma ferramenta
    #   (b) Feature da mesma plataforma (mesma URL raiz)
    # Detecta (a) e (b) verificando se algum par compartilha um "base name"
    # (ex.: "Claude" + "Claude Tag" → base "Claude").
    # URLs_curinga: hosts onde é aceitável features compartilharem (mesma
    # plataforma: ex.: chat.openai.com hospeda ChatGPT + Tarefas Agendadas).
    urls = [f.get("url") for f in ferramentas_md if f.get("url")]
    from collections import Counter
    url_counts = Counter(urls)

    URLS_CURINGA = {
        "https://chat.openai.com",     # ChatGPT + Tarefas Agendadas
        "https://claude.com",          # Claude + Claude Tag
        "https://gemini.google.com",   # Gemini + Gems
        "https://mercuryagent.sh",     # Mercury Agent cloud + self-host (mesmo site)
    }

    def _base_name(nome: str) -> str:
        """Extrai base name (parte antes de sufixo de variante/feature)."""
        # Remove sufixos conhecidos (com e sem parênteses)
        for sep in (" (cloud)", " (self-host)", " self-host", " Tag",
                    " Agents", " Managed Agents", " Cowork", " Skill",
                    " Gem", " Workspace Agents", " custom", " Opal"):
            if sep in nome:
                return nome.split(sep)[0]
        return nome

    for u, c in url_counts.items():
        if c <= 1:
            continue
        if u in URLS_CURINGA:
            continue
        nomes = [f["nome"] for f in ferramentas_md if f.get("url") == u]
        bases = [_base_name(n) for n in nomes]
        # Se todos compartilham o mesmo base name, é feature da mesma plataforma
        if len(set(bases)) == 1:
            continue
        # Caso contrário, é duplicação suspeita
        warns.append(f"URL '{u}' usada por {nomes} (bases: {bases})")

    return erros, warns


def checar_frontmatter_fragmentado() -> list[str]:
    """Detecta FM fragmentado/imcompleto antes de um bullet.

    Causa raiz histórica (bug Airtable): o FM imediatamente antes do bullet
    não tinha `nome:`, então o build-index o ignorava e caía no fallback
    básico com placeholder — a entry sumia do ranking silenciosamente.
    Esta checagem varre o texto bruto dos .md e flagra QUALQUER bullet cujo
    bloco `--- ... ---` imediatamente anterior não parseie com `nome`.
    """
    warns = []
    for path in sorted(FERRAMENTAS_DIR.glob("nivel-*.md")):
        lines = path.read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines):
            if not re.match(r"^\- \*\*\[[^\]]+\]", line):
                continue
            if i < 2 or lines[i - 1].strip() != "---":
                continue
            start = i - 2
            while start >= 0 and lines[start].strip() != "---":
                start -= 1
            if start < 0:
                continue
            yaml_text = "\n".join(lines[start + 1 : i - 1])
            try:
                parsed = yaml.safe_load(yaml_text)
            except yaml.YAMLError:
                warns.append(
                    f"{path.name}:{i + 1}: frontmatter antes do bullet com YAML inválido "
                    f"— o build-index ignora e gera fallback básico"
                )
                continue
            if not isinstance(parsed, dict) or "nome" not in (parsed or {}):
                snippet = line[:70]
                warns.append(
                    f"{path.name}:{i + 1}: FM fragmentado SEM 'nome:' antes do bullet "
                    f"({snippet!r}) — entry cai no fallback básico e some do ranking"
                )
    return warns


def main():
    parser = argparse.ArgumentParser(description="Detecta drift entre nivel-X.md e index.json")
    parser.add_argument("--strict", action="store_true", help="Warnings viram erros")
    args = parser.parse_args()

    print("🔍 Verificando drift entre nivel-X.md e index.json...")

    ferramentas_md = extrair_ferramentas_dos_md()
    indice = carregar_indice()

    erros, warns = checar_drift(ferramentas_md, indice)

    # Schema extras
    schema_root = indice.get("$schema")
    if schema_root and schema_root != "degustia/ferramentas-index-v1":
        warns.append(f"$schema inesperado: {schema_root!r}")

    # FM fragmentado (bullet cujo frontmatter imediato não tem nome:)
    warns.extend(checar_frontmatter_fragmentado())

    print(f"  📊 {len(ferramentas_md)} ferramentas nos .md, {len(indice.get('ferramentas', []))} no JSON")

    if erros:
        print(f"\n❌ {len(erros)} erro(s):")
        for e in erros:
            print(f"  • {e}")
    if warns:
        print(f"\n⚠️  {len(warns)} aviso(s):")
        for w in warns:
            print(f"  • {w}")

    if erros:
        sys.exit(1)
    if warns and args.strict:
        print("\n--strict: warnings tratadas como erro")
        sys.exit(1)
    if warns:
        sys.exit(2)
    print("\n✅ Sem drift")
    sys.exit(0)


if __name__ == "__main__":
    main()