"""
parse_tags.py — Parser único de tags do catálogo.

Lê references/ferramentas/00-intro.md (tabela "Tags por tipo de problema") e
retorna:
  - carregar_tags() → dict {tag: descrição}
  - carregar_tags_conhecidas() → set de tags

Single source of truth: intro.md. Não hardcodar tags em scripts.

Usado por:
  - build-index.py (TAG_DESCRIPTIONS)
  - check-drift.py (TAGS_CONHECIDAS)
"""
import re
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
INTRO_PATH = SKILL_DIR / "references" / "ferramentas" / "00-intro.md"

# Cache de módulo (mesma estratégia de carregar_index_ferramentas)
_CACHE: dict | None = None
_TAGS_CACHE: set | None = None


def _parse_intro() -> dict[str, str]:
    """Parseia a tabela "| `[Tag]` | Resolve | Exemplos |" do intro.md."""
    if not INTRO_PATH.exists():
        return {}
    text = INTRO_PATH.read_text(encoding="utf-8")
    # Tabela markdown: | `[Tag]` | Descrição | Exemplos |
    pattern = re.compile(
        r"\|\s*`\[([^\]]+)\]`\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|",
        re.MULTILINE,
    )
    out: dict[str, str] = {}
    for m in pattern.finditer(text):
        tag = m.group(1).strip()
        desc = m.group(2).strip()
        # Limpa artifacts (vírgulas finais, espaços duplicados)
        desc = re.sub(r"\s+", " ", desc).rstrip(",").strip()
        out[tag] = desc
    return out


def carregar_tags() -> dict[str, str]:
    """Dict {tag: descrição} lido de 00-intro.md."""
    global _CACHE
    if _CACHE is None:
        _CACHE = _parse_intro()
    return _CACHE


def carregar_tags_conhecidas() -> set[str]:
    """Set de tags válidas. Mesmo source de carregar_tags()."""
    global _TAGS_CACHE
    if _TAGS_CACHE is None:
        _TAGS_CACHE = set(carregar_tags().keys())
    return _TAGS_CACHE