#!/usr/bin/env python3
"""
build-schema-docs.py — Regenera references/CORE/01-schemas.md a partir dos
schemas Pydantic em schemas/*.py.

Single source of truth: os schemas Pydantic. O Markdown é derivado.
Detecta automaticamente campos novos, validadores, e constraints.

Uso:
  python3 scripts/build-schema-docs.py              # escreve 01-schemas.md
  python3 scripts/build-schema-docs.py --check      # exit 1 se drift
  python3 scripts/build-schema-docs.py --dry-run    # mostra diff vs atual

Schemas cobertos:
  - schemas/report_sutil.py → ReportSutil (e sub-modelos)
  - schemas/report_encorpado.py → ReportEncorpado (e sub-modelos)
  - schemas/nota_interna.py → NotaInterna (e sub-modelos)
"""
import argparse
import inspect
import re
import sys
from pathlib import Path
from typing import get_args, get_origin

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = SKILL_DIR / "schemas"
DOCS_PATH = SKILL_DIR / "references" / "CORE" / "01-schemas.md"

sys.path.insert(0, str(SKILL_DIR))
from schemas.report_sutil import ReportSutil  # noqa: E402
from schemas.report_encorpado import ReportEncorpado  # noqa: E402
from schemas.nota_interna import NotaInterna  # noqa: E402

SCHEMAS = {
    "Sutil": ReportSutil,
    "Encorpado": ReportEncorpado,
    "Interno": NotaInterna,
}


def _format_tipo(field) -> str:
    """Formata o tipo de um field Pydantic pra Markdown.

    Normaliza para garantir consistência entre Python 3.12/3.14:
    - Union[X, None] → Optional[X]
    """
    annotation = field.annotation
    if annotation is None:
        return "Any"
    origin = get_origin(annotation)
    args = get_args(annotation) if origin is not None else ()
    # Optional[X] = Union[X, None]
    if origin is not None and hasattr(origin, "__name__") and origin.__name__ == "Union":
        non_none_args = [a for a in args if a is not type(None)]
        if non_none_args:
            inner = _format_tipo_simple(non_none_args[0])
            return f"Optional[{inner}]"
    if origin is list:
        inner = _format_tipo_simple(args[0]) if args else "Any"
        return f"list[{inner}]"
    return _format_tipo_simple(annotation)


def _format_tipo_simple(t) -> str:
    """Formata tipo simples.

    Normaliza Union[X, None] → Optional[X] para consistência entre
    Python 3.12 (Union) e Python 3.14 (Optional).
    """
    if hasattr(t, "__name__"):
        return t.__name__
    s = str(t).replace("typing.", "")
    # Normaliza Union[X, None] → Optional[X]
    import re
    m = re.match(r"Union\[(.+), NoneType\]", s)
    if m:
        return f"Optional[{m.group(1)}]"
    return s


def _format_constraint(field) -> str:
    """Extrai constraints do Field (min_length, max_length, ge, le)."""
    parts = []
    for k in ("min_length", "max_length", "ge", "le", "min_items", "max_items"):
        v = field.metadata or {}
        # Pydantic v2: constraints estão em field.metadata ou field.json_schema_extra
        # Tenta via __dict__ do FieldInfo
        meta = getattr(field, k, None)
        if meta is not None and not isinstance(meta, type):
            parts.append(f"{k}={meta}")
    if not parts:
        # Tenta via json_schema_extra
        jse = getattr(field, "json_schema_extra", None) or {}
        if isinstance(jse, dict):
            for k in ("min_length", "max_length", "ge", "le"):
                if k in jse:
                    parts.append(f"{k}={jse[k]}")
    return ", ".join(parts) if parts else "—"


def _is_required(field) -> bool:
    """Verifica se o field é obrigatório (default é Ellipsis)."""
    return field.is_required()


def _collect_validators(model) -> list[dict]:
    """Coleta validadores (@field_validator e @model_validator) de uma classe."""
    validators = []
    for name, method in inspect.getmembers(model, predicate=inspect.isfunction):
        # Heurística: métodos que começam com nome de field ou são decorados
        if name.startswith("_"):
            continue
        src = inspect.getsource(method)
        if "@field_validator" in src or "@model_validator" in src:
            # Pega o docstring
            doc = inspect.getdoc(method) or ""
            # Primeira linha não-vazia
            first_line = next(
                (l.strip() for l in doc.split("\n") if l.strip()),
                "",
            )
            validators.append({
                "nome": name,
                "doc": first_line,
                "tipo": "field" if "@field_validator" in src else "model",
            })
    return validators


def _render_model(name: str, model, depth: int = 3) -> str:
    """Renderiza um Pydantic model em Markdown."""
    lines = [f"\n{'#' * depth} `{name}`\n"]
    # Usa __doc__ direto (não inspect.getdoc) pra evitar herdar docstring
    # do BaseModel Pydantic. inspect.getdoc() retorna doc do BaseModel
    # quando a classe não tem docstring própria, poluindo a saída.
    doc = model.__doc__ or ""
    # Se docstring parece ser do BaseModel (heurística: começa com "A base class"),
    # descarta.
    if doc.startswith("A base class"):
        doc = ""
    if doc:
        # Python >= 3.13 dedenta __doc__ no compile; 3.11/3.12 preservam a
        # indentação do source. cleandoc normaliza (ignora a 1ª linha no
        # cálculo do margin, PEP 257) → saída idêntica em qualquer versão
        # (CI roda 3.11, dev pode rodar 3.13+).
        doc = inspect.cleandoc(doc).strip()
        lines.append(f"{doc}\n")

    # Campos
    lines.append("**Campos:**\n")
    lines.append("| Campo | Tipo | Obrigatório | Constraints |")
    lines.append("|-------|------|:-----------:|-------------|")
    for fname, field in model.model_fields.items():
        tipo = _format_tipo(field)
        req = "✅" if _is_required(field) else "—"
        constraints = _format_constraint(field)
        lines.append(f"| `{fname}` | `{tipo}` | {req} | {constraints} |")

    # Validadores
    validators = _collect_validators(model)
    if validators:
        lines.append("\n**Validadores:**\n")
        for v in validators:
            lines.append(f"- `{v['nome']}` ({v['tipo']}): {v['doc']}")

    return "\n".join(lines)


def _render_submodels(model, depth: int = 3) -> str:
    """Encontra sub-modelos (classes referenciadas em fields) e renderiza."""
    out = []
    seen = set()
    # Itera fields pra encontrar tipos que são classes Pydantic
    from pydantic import BaseModel
    candidates = []
    for fname, field in model.model_fields.items():
        ann = field.annotation
        if ann is None:
            continue
        # Unwrap Optional, list, etc
        t = ann
        if get_origin(t) is list:
            t = get_args(t)[0] if get_args(t) else None
        if t is None:
            continue
        if isinstance(t, type) and issubclass(t, BaseModel) and t not in seen:
            candidates.append(t)
            seen.add(t)
    for cls in candidates:
        # nome legível
        nome = cls.__name__
        out.append(_render_model(nome, cls, depth=depth))
        # Recursivo: sub-modelos do sub-modelo
        sub = _render_submodels(cls, depth=depth)
        if sub:
            out.append(sub)
    return "\n".join(out)


def build_doc() -> str:
    """Constrói o markdown completo."""
    lines = [
        "# Schemas dos relatórios — contratos de dados",
        "",
        "> **Gerado por `scripts/build-schema-docs.py`** a partir dos schemas",
        "> Pydantic em `schemas/`. NÃO editar manualmente — mudanças aqui são",
        "> sobrescritas na próxima execução do script. Para adicionar campo,",
        "> edite o schema Python e rode o script.",
        "",
        "Cada relatório tem um schema Pydantic em `schemas/`. O schema define:",
        "- Campos obrigatórios vs opcionais",
        "- Tipos e restrições (min/max length, enum, faixa)",
        "- Validações customizadas",
        "",
        "## Como usar",
        "",
        "1. Leia o schema correspondente ao tipo de relatório:",
        "   - Sutil → `schemas/report_sutil.py`",
        "   - Encorpado → `schemas/report_encorpado.py`",
        "",
        "2. Gere JSON que corresponda exatamente ao schema.",
        "   Use structured outputs (`output_config.format` com `type: \"json_schema\"`)",
        "   para garantir conformidade estrutural.",
        "",
        "3. O script `scripts/render.py` valida o JSON contra o schema Pydantic",
        "   antes de gerar o HTML. Se falhar, o relatório não é gerado.",
        "",
        "## Regras de preenchimento (validadas pelo schema)",
        "",
        "| Regra | Exemplo certo | Exemplo errado |",
        "|-------|--------------|----------------|",
        "| Faixas sempre com \"–\" | \"5–10 h\" | \"5-10 h\" ou \"7 h\" |",
        "| URLs em domínios confiáveis | \"minhaconfeitaria.com.br\" | \"meusitefalso123.xyz\" |",
        "| Oportunidades com 3 alternativas | 🌱📈🔬 todas preenchidas | Faltando 🔬 |",
        "| Detalhamento = oportunidades | 4 detalhes para 4 opps | 3 detalhes para 5 opps |",
        "| Passos da rotina: 3–6 | 4 passos numerados | 1 passo genérico |",
        "| Dica rápida: 30–600 chars | \"Crie um Custom GPT...\" | \"Configure\" (muito curto) |",
        "| Conexão com caso: 20–400 chars | \"Você mencionou que...\" | \"Ferramenta útil\" (genérico) |",
        "| Segunda pessoa (você/seu) | \"Você pode usar...\" | \"O cliente deve usar...\" |",
        "| `justificativa_upgrade` ≥ 20 chars | \"Cliente precisa de Brand Kit...\" | vazio ou < 20 |",
        "",
    ]

    for tipo, model in SCHEMAS.items():
        lines.append(f"\n## Schema {tipo}\n")
        lines.append(_render_model(model.__name__, model, depth=3))
        lines.append(_render_submodels(model, depth=4))

    # Adiciona nota sobre justificativa_upgrade (que apareceu em task anterior)
    lines.append("\n## Campo `justificativa_upgrade` — por que existe\n")
    lines.append(
        "Esta é a defesa contra a falha **#1** da skill: recomendar ferramenta "
        "paga quando existe alternativa gratuita pré-selecionada no catálogo. "
        "O validator carrega `references/ferramentas/index.json` (índice "
        "parseável do catálogo) e, para cada Oportunidade/GanhoRapido:\n\n"
        "1. Identifica as tags da ferramenta via lookup no índice\n"
        "2. Verifica se `custo_max > 0` (a família tem versão paga)\n"
        "3. Verifica se existe alternativa nível 1 com `plano_free=True` e "
        "mesma tag\n"
        "4. Se ambas condições forem verdadeiras, exige `justificativa_upgrade` "
        "preenchido com ≥ 20 caracteres explicando qual limite/requisito "
        "inviabilizou a opção gratuita\n\n"
        "**Exceções consideradas:**\n"
        "- Ferramenta não está no índice → não bloqueia (índice é a fonte da "
        "verdade, mas pode estar incompleto)\n"
        "- Ferramenta tem versão paga mas não existe alternativa gratuita nível 1 "
        "da mesma tag → não exige (a categoria realmente exige pago)\n"
        "- Ferramenta é totalmente gratuita (custo_max = 0) → não exige\n\n"
        "**Para a LLM:** ao gerar o JSON, se o validator reclamar, preencha o "
        "campo com explicação concreta do limite/requisito. Se o cliente já usa "
        "a ferramenta paga (ex.: \"uso ChatGPT Plus\"), mencione isso — a "
        "exceção \"já usa paga\" em `03-priorizacao.md` justifica.\n"
    )

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Regenera 01-schemas.md a partir dos Pydantic schemas")
    parser.add_argument("--check", action="store_true", help="Exit 1 se drift")
    parser.add_argument("--dry-run", action="store_true", help="Mostra diff sem escrever")
    args = parser.parse_args()

    novo = build_doc()

    if args.check:
        if not DOCS_PATH.exists():
            print(f"❌ {DOCS_PATH} não existe")
            sys.exit(1)
        atual = DOCS_PATH.read_text(encoding="utf-8")
        if atual == novo:
            print(f"✅ 01-schemas.md em sincronia")
            sys.exit(0)
        else:
            print(f"❌ Drift detectado em 01-schemas.md")
            import difflib
            diff = difflib.unified_diff(
                atual.splitlines(keepends=True),
                novo.splitlines(keepends=True),
                fromfile="atual", tofile="novo", n=3,
            )
            sys.stdout.writelines(diff)
            print("\nRode `python3 scripts/build-schema-docs.py` para sincronizar")
            sys.exit(1)

    if args.dry_run:
        atual = DOCS_PATH.read_text(encoding="utf-8") if DOCS_PATH.exists() else ""
        if atual == novo:
            print(f"✅ Sem mudanças")
        else:
            import difflib
            diff = difflib.unified_diff(
                atual.splitlines(keepends=True),
                novo.splitlines(keepends=True),
                fromfile="atual", tofile="novo", n=3,
            )
            sys.stdout.writelines(diff)
        return

    DOCS_PATH.write_text(novo, encoding="utf-8")
    print(f"✅ 01-schemas.md atualizado ({len(novo)} chars, {novo.count(chr(10))} linhas)")


if __name__ == "__main__":
    main()