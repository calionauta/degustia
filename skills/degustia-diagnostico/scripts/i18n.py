"""i18n — resolução de labels por locale (gettext-style, DRY).

No template, um trecho de texto que o usuário vê é marcado como
`[[T:<msgid>]]`, onde `<msgid>` é o próprio texto pt-BR (a chave, como no
gettext). `resolver_labels` troca por `pack[msgid]` (ou o próprio msgid se não
houver tradução). pt-BR é identidade — não precisa de pack.

Packs em `assets/locales/<bcp47>.json` (ex.: `en-US.json`).
"""

import json
import re
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parent.parent / "assets" / "locales"
DEFAULT = "pt-BR"

# Aliases comuns que a LLM pode emitir → locale canônico.
_ALIASES = {"en": "en-US", "en-us": "en-US", "pt": "pt-BR", "pt-br": "pt-BR"}

_RE_LABEL = re.compile(r"\[\[T:(.*?)\]\]", re.DOTALL)
_RE_LANG = re.compile(r'(<html\b[^>]*\blang=")[^"]*(")', re.IGNORECASE)


def normalizar(idioma: str | None) -> str:
    return (idioma or DEFAULT).strip() or DEFAULT


def canonical(idioma: str | None) -> str:
    """Locale canônico: normaliza caixa e aliases curtos ('en' → 'en-US')."""
    loc = normalizar(idioma)
    return _ALIASES.get(loc.lower(), loc)


def locales_disponiveis() -> list[str]:
    """Locales com pack próprio (ex.: ['en-US']). pt-BR é a base (sem arquivo)."""
    return sorted(f.stem for f in LOCALES_DIR.glob("*.json"))


def carregar_pack(idioma: str | None) -> dict:
    """Pack de tradução do locale (vazio para pt-BR ou locale ausente).

    Canônico + match **case-insensitive**: `en`, `en-us` e `EN-US` acham
    `en-US.json` — evita o bug silencioso de cair no pt-BR por caixa/alias.
    """
    loc = canonical(idioma)
    if loc.lower() == DEFAULT.lower():
        return {}
    for f in LOCALES_DIR.glob("*.json"):
        if f.stem.lower() == loc.lower():
            return json.loads(f.read_text(encoding="utf-8"))
    return {}


def aplicar_lang(html: str, idioma: str | None = None) -> str:
    """Ajusta `<html lang="...">` ao locale do relatório (acessibilidade/SEO).

    pt-BR fica **inalterado** (o template já traz `lang="pt-br"`), preservando
    o golden byte-a-byte. Outros locales recebem o valor canônico (ex.: en-US).
    """
    loc = canonical(idioma)
    if loc.lower() == DEFAULT.lower():
        return html
    return _RE_LANG.sub(lambda m: m.group(1) + loc + m.group(2), html, count=1)


def resolver_labels(html: str, idioma: str | None = None) -> str:
    """Substitui `[[T:msgid]]` pelo texto traduzido do locale (identidade em pt-BR)."""
    pack = carregar_pack(idioma)

    def _sub(m):
        msgid = m.group(1)
        return pack.get(msgid, msgid)

    return _RE_LABEL.sub(_sub, html)


def msgids_no_template(html: str) -> set[str]:
    return {m.group(1) for m in _RE_LABEL.finditer(html)}
