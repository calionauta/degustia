#!/usr/bin/env python3
"""
check-render-sync.py — Detecta drift entre schema Python, render.py MARKER_MAP
e templates HTML.

Três checagens (R1, R2, R3 da Ação 1):

  R1) Drift schema ↔ render.py MARKER_MAP: cada valor de MARKER_MAP_* aponta
      para um campo que existe no schema correspondente.

  R2) Drift template ↔ MARKER_MAP/BLOCK_MAP: cada placeholder [[MARKER]] em
      assets/report-{gratuito,completo}.html existe em algum MARKER_MAP_*
      ou casa com algum pattern de BLOCK_MAP_* (que tem `_{i}` e vira
      `_{0}`, `_{1}`, etc. em runtime).

  R3) Campos derivados consistentes: roda um smoke test com JSON real existente
      no relatorios/ e checa que o schema aceita. Se aceita, invariantes
      derivados (num_oportunidades == len(oportunidades), etc.) já foram
      validados pelos field_validators do schema.

Uso:
  python3 scripts/check-render-sync.py          # exit 1 se drift
  python3 scripts/check-render-sync.py --strict # warnings viram erro

Exit 0 = OK, 1 = drift, 2 = warnings.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_DIR / "assets"
OUTPUT_DIR = SKILL_DIR.parent.parent / "relatorios"  # /Users/cali/Development/degustia/relatorios

sys.path.insert(0, str(SKILL_DIR))
from schemas.report_sutil import ReportSutil, MARKER_MAP_SUTIL, BLOCK_MAP_SUTIL  # noqa: E402
from schemas.report_encorpado import (  # noqa: E402
    ReportEncorpado, MARKER_MAP_ENCORPADO, BLOCK_MAP_ENCORPADO,
)


# ── Helpers ─────────────────────────────────────────────────────────────

def _field_exists(model_class, path: str) -> bool:
    """Verifica se um path existe como field no model (ou sub-modelo)."""
    from pydantic import BaseModel
    parts = path.split(".")
    cur = model_class
    for i, part in enumerate(parts):
        if part.isdigit():
            # Índice de list — só verifica que o parent existe
            return True
        if cur is None:
            return False
        if hasattr(cur, "model_fields") and part in cur.model_fields:
            field = cur.model_fields[part]
            if i < len(parts) - 1:
                ft = field.annotation
                # Unwrap Optional[X] e List[X]
                args = getattr(ft, "__args__", ())
                if args:
                    ft = args[0]
                    args2 = getattr(ft, "__args__", ())
                    if args2:
                        ft = args2[0]
                if isinstance(ft, type) and issubclass(ft, BaseModel):
                    cur = ft
                    continue
            return True
        return False
    return False


def _extract_template_markers(template_path: Path) -> set[str]:
    """Extrai todos os placeholders [[MARKER]] de um template (sem _{i})."""
    if not template_path.exists():
        return set()
    text = template_path.read_text(encoding="utf-8")
    return set(re.findall(r"\[\[([A-Z0-9_]+)\]\]", text))


def _block_patterns(block_map: dict) -> set[str]:
    """Converte BLOCK_MAP em set de marcadores-base (sem _{i}).

    Ex: ('OPP_NUM_{i}', '.num') → 'OPP_NUM'
    """
    patterns = set()
    for bloco, (caminho, mapeamentos) in block_map.items():
        for tmpl, suffix in mapeamentos:
            base = tmpl.replace("_{i}", "").rstrip("_")
            patterns.add(base)
    return patterns


# ── Checagens ───────────────────────────────────────────────────────────

def check_marker_map_to_schema(marker_map: dict, model_class, tipo: str) -> list[str]:
    """R1: cada path em MARKER_MAP existe no schema."""
    erros = []
    for marker, path in marker_map.items():
        if not path:  # placeholder que vira string vazia (TOQUE_HUMANO etc.)
            continue
        if not _field_exists(model_class, path):
            erros.append(
                f"[{tipo}] MARKER_MAP.{marker} = '{path}' aponta pra campo "
                f"que NÃO existe no schema. Remova do MARKER_MAP ou adicione "
                f"o campo em schemas/report_{tipo}.py."
            )
    return erros


def check_template_to_render(
    template_path: Path,
    marker_maps: dict,  # tipo → MARKER_MAP
    block_maps: dict,   # tipo → BLOCK_MAP
    template_label: str,
) -> list[str]:
    """R2: cada [[MARKER]] no template existe em algum MARKER_MAP ou BLOCK_MAP."""
    erros = []
    found = _extract_template_markers(template_path)
    all_markers = set()
    for m in marker_maps.values():
        all_markers |= set(m)
    all_block_patterns = set()
    for b in block_maps.values():
        all_block_patterns |= _block_patterns(b)
    # Marcadores dinâmicos: NÃO vêm do schema (campo), são renderizados em
    # pós-processamento a partir do contexto (ex.: pronome de tratamento
    # derivado de `cliente_nome`). Precisam estar num allowlist aqui pra o
    # check não flagar como drift — o render (render.py) faz a substituição
    # em html.replace("[[MARKER]]", ...) na seção de pós-processamento.
    DYNAMIC_MARKERS = {"PRONOME_PROCESSO", "CITE_CITACAO", "PRONOME_CITE"}
    all_markers |= DYNAMIC_MARKERS
    for marker in sorted(found):
        if marker in all_markers:
            continue
        if marker in all_block_patterns:
            continue
        erros.append(
            f"[{template_label}] template usa [[{marker}]] que NÃO está em "
            f"nenhum MARKER_MAP_* nem casa com BLOCK_MAP_*. Adicione em "
            f"schemas/*.py (campo) ou em scripts/check-render-sync.py "
            f"(DYNAMIC_MARKERS, se for marcador dinâmico de pós-processamento)."
        )
    return erros


def check_campos_derivados() -> list[str]:
    """R3 + G3: roda smoke test com fixtures controladas.

    Prioridade de fixtures:
      1. tests/golden/expected/*.json — controlado, versionado
      2. relatorios/*.json — real, gerado por último relatório

    Para cada fixture que valida no schema, tenta renderizar pra HTML e valida:
      - HTML tem tamanho mínimo (>1KB)
      - Não tem placeholders [[ ]] órfãos
      - Tem DOCTYPE e </html>
    """
    erros = []
    fixtures = _collect_render_fixtures()
    if not fixtures:
        return [f"[R3] Nenhuma fixture JSON em tests/golden/expected/ ou {OUTPUT_DIR}"]
    # Tenta cada fixture até uma passar no schema
    for path, origem in fixtures:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        # Sutil
        try:
            ReportSutil.model_validate(data)
            erros += _smoke_render("sutil", data)
            return erros
        except Exception:
            pass
        # Encorpado
        try:
            ReportEncorpado.model_validate(data)
            erros += _smoke_render("encorpado", data)
            return erros
        except Exception:
            continue
    # Nenhuma fixture validou — sinal de drift
    erros.append(
        f"[R3] Nenhuma fixture JSON em golden/expected/ ou {OUTPUT_DIR} valida "
        f"como Sutil/Encorpado. Schema pode ter quebrado compat com outputs antigos. "
        f"Verifique CHANGELOG-SCHEMA.md (G-R5)."
    )
    return erros


def _collect_render_fixtures() -> list[tuple[Path, str]]:
    """Coleta fixtures de render em ordem de prioridade.

    1. tests/golden/fixtures/*.json — fixtures controladas mínimas (Sutil/Encorpado)
    2. tests/golden/expected/*.json — JSONs das fixtures de regressão (se forem relatórios válidos)
    3. relatorios/*.json — saída real do último relatório
    """
    fixtures = []
    # 1. Fixtures controladas mínimas
    fixtures_dir = SKILL_DIR / "tests" / "golden" / "fixtures"
    if fixtures_dir.exists():
        for path in sorted(fixtures_dir.glob("*.json")):
            fixtures.append((path, "fixture"))
    # 2. Expected das fixtures de regressão (pode ter relatórios válidos)
    expected_dir = SKILL_DIR / "tests" / "golden" / "expected"
    if expected_dir.exists():
        for path in sorted(expected_dir.glob("*.json")):
            fixtures.append((path, "expected"))
    # 3. Output real
    if OUTPUT_DIR.exists():
        for path in sorted(OUTPUT_DIR.glob("*.json")):
            fixtures.append((path, "output"))
    return fixtures


def _smoke_render(tipo: str, data: dict) -> list[str]:
    """G3: renderiza JSON e valida HTML resultante."""
    erros = []
    try:
        from scripts.render import renderizar
    except ImportError:
        # Fallback: tenta sem namespace
        try:
            from render import renderizar
        except ImportError:
            erros.append("[G3] scripts/render.py não importável")
            return erros
    # Encontra template correto
    template_path = (
        SKILL_DIR / "assets" / ("report-gratuito.html" if tipo == "sutil" else "report-completo.html")
    )
    if not template_path.exists():
        erros.append(f"[G3] template {template_path.name} não existe")
        return erros
    # Renderiza
    html_path = template_path.with_suffix(".test.html")
    try:
        renderizar(tipo, data, str(html_path))
    except Exception as e:
        erros.append(f"[G3] render falhou para {tipo}: {e}")
        return erros
    if not html_path.exists():
        erros.append(f"[G3] render não produziu HTML em {html_path}")
        return erros
    html = html_path.read_text(encoding="utf-8")
    # Limpa arquivo temporário
    html_path.unlink(missing_ok=True)
    # Valida tamanho mínimo
    if len(html) < 1000:
        erros.append(f"[G3] HTML {tipo} renderizado muito pequeno ({len(html)} chars)")
        return erros
    # Valida ausência de placeholders órfãos
    orfaos = re.findall(r"\[\[[A-Z0-9_]+\]\]", html)
    if orfaos:
        erros.append(f"[G3] HTML {tipo} tem placeholders órfãos: {sorted(set(orfãos))[:5]}")
        return erros
    # Valida que DOCTYPE e tags básicas estão lá
    if "<!DOCTYPE html>" not in html:
        erros.append(f"[G3] HTML {tipo} sem DOCTYPE")
    if "</html>" not in html:
        erros.append(f"[G3] HTML {tipo} sem </html>")
    return erros


def check_css_classes_in_templates() -> list[str]:
    """G2: cada classe CSS em assets/css-classes.yaml existe em pelo menos um template.

    Detecta drift silencioso onde validate_report.py deixa de detectar ferramentas
    no HTML porque template mudou classe sem atualizar yaml.
    """
    import yaml
    erros = []
    yaml_path = ASSETS_DIR / "css-classes.yaml"
    if not yaml_path.exists():
        return erros  # sem yaml, skip
    try:
        with open(yaml_path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except Exception as e:
        return [f"[G2] {yaml_path} YAML inválido: {e}"]
    classes_config = data.get("classes", {})
    # Itera templates
    templates = list(ASSETS_DIR.glob("report-*.html"))
    templates_text = "".join(t.read_text(encoding="utf-8") for t in templates if t.exists())
    for categoria, info in classes_config.items():
        if not isinstance(info, dict):
            continue
        for tipo in ("sutil", "encorpado"):
            for cls in info.get(tipo, []) or []:
                # Se cls é tag HTML (h4, h3 etc.), procurar como tag
                if cls.startswith("h") and len(cls) <= 3 and cls[1:].isdigit():
                    pattern = rf"<{cls}[^>]*>"
                else:
                    # Classe CSS — buscar em class="..."
                    pattern = rf'class="[^"]*\b{re.escape(cls)}\b'
                if not re.search(pattern, templates_text):
                    erros.append(
                        f"[G2] classe '{cls}' em css-classes.yaml ({categoria}.{tipo}) "
                        f"não existe em nenhum template. validate_report.py não vai "
                        f"detectar ferramentas nessa classe."
                    )
    return erros


# ── Main ────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Drift schema ↔ render ↔ template")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    erros = []
    warns = []

    # R1: MARKER_MAP → schema
    erros += check_marker_map_to_schema(MARKER_MAP_SUTIL, ReportSutil, "sutil")
    erros += check_marker_map_to_schema(MARKER_MAP_ENCORPADO, ReportEncorpado, "encorpado")

    # R2: template → MARKER_MAP/BLOCK_MAP
    marker_maps = {"sutil": MARKER_MAP_SUTIL, "encorpado": MARKER_MAP_ENCORPADO}
    block_maps = {"sutil": BLOCK_MAP_SUTIL, "encorpado": BLOCK_MAP_ENCORPADO}
    erros += check_template_to_render(
        ASSETS_DIR / "report-gratuito.html", marker_maps, block_maps, "Sutil template"
    )
    erros += check_template_to_render(
        ASSETS_DIR / "report-completo.html", marker_maps, block_maps, "Encorpado template"
    )

    # R3: smoke tests
    erros += check_campos_derivados()

    # G2: CSS classes em css-classes.yaml existem nos templates
    erros += check_css_classes_in_templates()

    # Print
    print("🔍 Drift schema ↔ render ↔ template:")
    print(f"  • MARKER_MAP_SUTIL: {len(MARKER_MAP_SUTIL)} marcadores")
    print(f"  • MARKER_MAP_ENCORPADO: {len(MARKER_MAP_ENCORPADO)} marcadores")
    print(f"  • BLOCK_MAP_SUTIL: {len(BLOCK_MAP_SUTIL)} blocos")
    print(f"  • BLOCK_MAP_ENCORPADO: {len(BLOCK_MAP_ENCORPADO)} blocos")
    print(f"  • Templates: report-gratuito.html, report-completo.html")

    if erros:
        print(f"\n❌ {len(erros)} erro(s):")
        for e in erros:
            print(f"  • {e}")
        sys.exit(1)
    if warns:
        print(f"\n⚠️  {len(warns)} aviso(s):")
        for w in warns:
            print(f"  • {w}")
        if args.strict:
            sys.exit(1)
        sys.exit(2)
    print("\n✅ Sem drift")
    sys.exit(0)


if __name__ == "__main__":
    main()