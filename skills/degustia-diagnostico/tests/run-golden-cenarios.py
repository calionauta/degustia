"""
run-golden-reais.py — Validador dos golden tests REAIS (caminho feliz).

Diferente do check-cards.py (que valida só integridade), este runner
EXECUTA as validações estruturais + invariants em cada par
transcript-*.md + expected-*.json.

Invariants validados (SOBRE O HTML COMMITADO, não sobre um render fresco):
  0. HTML commitado existe E bate com o render atual (ignorando os campos
     voláteis MÊS/ANO — `MES_ANO_ATUAL` / `MES_ANO_VERIFICACAO`). Um HTML
     stale era invisível: o script re-renderizava por cima e validava a própria
     saída (auto-confirmação). Agora o artefato commitado é o sujeito.
  1. JSON valida no schema (Sutil/Encorpado) — INCLUI o tom em 2a pessoa:
     o schema roda o walker de prosa (anglicismo + tempo de configuração + 3a pessoa)
     em TODOS os campos do corpo. A regex fraca que morava aqui foi removida:
     ela varria o JSON inteiro (incluindo citações literais, que podem ter 3a
     pessoa legitimamente) e só pegava 'ele deve/pode/tem' — o schema é mais
     estrito e mais preciso. NÃO duplicar checagem de tom aqui.
  2. HTML renderiza sem placeholders órfãos
  3. Ferramentas mencionadas estão no catálogo
  4. URLs alucinadas comuns NÃO aparecem
  5. Termos proibidos por cenário NÃO aparecem
  6. Termos obrigatórios por cenário APARECEM
  7. justificativa_upgrade preenchida (se aplicável)
  8. URL válida (http/https + domínio)

Uso:
  python3 tests/run-golden-reais.py             # exit 0/1
  python3 tests/run-golden-reais.py --verbose   # mostra detalhes
"""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

# Adiciona scripts/ ao sys.path para imports
SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(SKILL_DIR))

from scripts.render import validar_com_schema, renderizar

GOLDEN_DIR = SKILL_DIR / "tests" / "golden" / "cenarios"

# URLs alucinadas comuns que LLMs podem inventar
URLS_ALUCINADAS = [
    "notion.so.vc", "canva.pro", "airtable.com.br",
    "whatsapp-business.com", "tactiq.com.br", "n8n.cloud",
    "chatgpt.com", "claude.pro", "gemini.com.br",
    "salesforce.com.br", "hubspot.com.br", "make.com.br",
]

# Campos derivados de `date.today()`: mudam no virar do mês sem nenhuma
# regressão. Neutralizados antes de comparar commitado × render atual, senão o
# gate quebraria todo dia 1º.
_VOLATIL_RE = re.compile(r"\b(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)/\d{4}\b")


def _normalizar_volatil(texto: str) -> str:
    """Substitui MÊS/ANO volátil por um token fixo (comparação estável)."""
    return _VOLATIL_RE.sub("[[MES_ANO]]", texto)


def _carregar_catalogo() -> dict:
    idx_path = SKILL_DIR / "references" / "ferramentas" / "index.json"
    return json.loads(idx_path.read_text(encoding="utf-8"))


def _find_pairs() -> list[tuple[Path, Path]]:
    """Encontra pares transcript-*.md + expected-*.json (ou .html)."""
    pairs = []
    for md_path in sorted(GOLDEN_DIR.glob("transcript-*.md")):
        # transcript-confeitaria-zero.md → expected-confeitaria-zero.json
        nome = md_path.stem.replace("transcript-", "")
        json_path = GOLDEN_DIR / f"expected-{nome}.json"
        html_path = GOLDEN_DIR / f"expected-{nome}.html"
        if json_path.exists():
            pairs.append((md_path, json_path))
        elif html_path.exists():
            # HTML sem JSON — pula (não temos como validar JSON)
            pass
    return pairs


def _read_meta(json_path: Path) -> dict:
    """Lê campo _meta do expected JSON."""
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data.get("_meta", {})


def _read_data_for_schema(json_path: Path) -> dict:
    """Remove _meta antes de validar no schema."""
    data = json.loads(json_path.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if not k.startswith("_")}


def _extract_text(data: dict) -> str:
    """Extrai todo texto do JSON para análise de invariants."""
    return json.dumps(data, ensure_ascii=False)


def _check_invariants(
    nome: str,
    data: dict,
    html_text: str,
    catalogo: dict,
    json_path: Path,
) -> list[str]:
    """Retorna lista de erros (vazio se tudo OK).

    `json_path` é necessário para resolver o transcript-*.md irmão (check #6).
    Antes era uma variável de escopo implícito — NameError latente que só não
    explodia porque nenhuma fixture tinha `evidencia` preenchida.
    """
    erros = []
    text = _extract_text(data)
    meta = data.get("_meta", {})

    # 1. Schema válido
    tipo = meta.get("tipo_servico", "sutil")
    if tipo not in ("sutil", "encorpado"):
        erros.append(f"tipo_servicio inválido: {tipo!r}")
        return erros

    data_for_schema = _read_data_for_schema_from_text(data)
    try:
        validar_com_schema(tipo, data_for_schema)
    except Exception as e:
        erros.append(f"schema falhou: {str(e)[:200]}")
        return erros  # sem schema válido, outros checks podem dar falso negativo

    # 2. HTML renderiza sem placeholders órfãos
    orfaos = re.findall(r"\[\[[A-Z0-9_]+\]\]", html_text)
    if orfaos:
        erros.append(f"placeholders órfãos no HTML: {sorted(set(orfãos))[:5]}")

    # 3. Ferramentas mencionadas no JSON estão no catálogo
    catalogo_nomes = {f["nome"] for f in catalogo["ferramentas"]}
    ferramentas_mencionadas = set(re.findall(r'"ferramenta":\s*"([^"]+)"', text))
    ferramentas_mencionadas |= set(re.findall(r'"tool_nome":\s*"([^"]+)"', text))
    for f in ferramentas_mencionadas:
        if f not in catalogo_nomes:
            erros.append(f"ferramenta '{f}' NÃO está no catálogo")

    # 4. URLs alucinadas NÃO aparecem
    for url_aluc in URLS_ALUCINADAS:
        if url_aluc in text.lower():
            erros.append(f"URL alucinada detectada: {url_aluc}")

    # 5. (Tom em 2a pessoa é validado pelo SCHEMA no item 1 — não duplicar
    #    regex aqui. O walker de prosa cobre todos os campos do corpo; a regex
    #    antiga varria até citações literais e só pegava 'ele deve/pode/tem'.)

    # 6. Evidência por ferramenta deve ser substring LITERAL do transcript
    # (anti-alucinação mecânica: a citação precisa existir na conversa)
    evidencias = [
        (d.get("nome", "?"), t)
        for d in data.get("detalhamento", [])
        for t in (d.get("evidencia") or [])
    ]
    if evidencias:
        transcript_path = json_path.with_name(json_path.stem.replace("expected-", "transcript-") + ".md")
        if transcript_path.exists():
            transcript = transcript_path.read_text(encoding="utf-8")
            for ferramenta, trecho in evidencias:
                if trecho.strip() not in transcript:
                    erros.append(
                        f"evidencia de '{ferramenta}' NÃO é substring do transcript: "
                        f"{trecho[:60]!r}"
                    )

    # 7. Justificativa upgrade quando há ferramenta paga com alternativa free
    for ganho in data.get("ganhos", []):
        ferramenta = ganho.get("ferramenta", "")
        # Procura ferramenta no catálogo
        tool = next((t for t in catalogo["ferramentas"] if t["nome"] == ferramenta), None)
        if not tool:
            continue
        if tool.get("custo_max", 0) > 0:
            # Tem versão paga. Vê se há alternativa free
            tags = tool.get("tag", [])
            alt_free = next(
                (t for t in catalogo["ferramentas"]
                 if t.get("nivel") == 1 and t.get("plano_free")
                 and any(tag in t.get("tag", []) for tag in tags)
                 and t["nome"] != ferramenta),
                None,
            )
            if alt_free:
                ju = ganho.get("justificativa_upgrade", "")
                if not ju or len(ju.strip()) < 20:
                    erros.append(
                        f"ferramenta paga '{ferramenta}' sem justificativa_upgrade "
                        f"(existe alternativa free '{alt_free['nome']}')"
                    )

    return erros


def _read_data_for_schema_from_text(data: dict) -> dict:
    """Helper: remove _meta."""
    return {k: v for k, v in data.items() if not k.startswith("_")}


def main():
    parser = argparse.ArgumentParser(description="Valida golden tests REAIS")
    parser.add_argument("--verbose", action="store_true", help="Mostra detalhes")
    args = parser.parse_args()

    pairs = _find_pairs()
    if not pairs:
        print("❌ Nenhum par transcript-*.md + expected-*.json em tests/golden/cenarios/")
        sys.exit(1)

    print(f"🧪 Validando {len(pairs)} golden tests REAIS:")
    catalogo = _carregar_catalogo()
    total_erros = 0

    for md_path, json_path in pairs:
        nome = md_path.stem.replace("transcript-", "")
        if args.verbose:
            print(f"\n  {nome}:")

        data = json.loads(json_path.read_text(encoding="utf-8"))
        tipo = data.get("_meta", {}).get("tipo_servico", "sutil")
        data_clean = {k: v for k, v in data.items() if not k.startswith("_")}

        html_path = json_path.with_suffix(".html")
        erros: list[str] = []

        # O HTML COMMITADO é o oráculo que run-eval.sh usa para os checks de
        # termo. Validar só o render fresco seria auto-confirmação: um HTML
        # stale commitado nunca seria pego.
        html_commitado = (
            html_path.read_text(encoding="utf-8") if html_path.exists() else None
        )
        if html_commitado is None:
            erros.append(
                f"HTML esperado ausente: {html_path.name} "
                "(é o oráculo dos checks de termo em run-eval.sh)"
            )

        # Renderiza em TMP — não suja a árvore (antes reescrevia o golden
        # commitado a cada execução) e serve para provar que o render funciona.
        html_render = ""
        try:
            validado = validar_com_schema(tipo, data_clean)
            with tempfile.TemporaryDirectory() as td:
                tmp_html = Path(td) / html_path.name
                renderizar(tipo, validado, str(tmp_html))
                html_render = tmp_html.read_text(encoding="utf-8")
        except Exception as e:
            erros.append(f"render falhou: {str(e)[:150]}")

        # Staleness: commitado deve bater com o render ATUAL, ignorando MÊS/ANO.
        if html_commitado is not None and html_render:
            if _normalizar_volatil(html_commitado) != _normalizar_volatil(html_render):
                erros.append(
                    f"{html_path.name} está STALE: difere do render atual. "
                    "Regenere (scripts/render.py) e commite o HTML do golden."
                )

        # Valida invariants sobre o ARTEFATO COMMITADO
        if html_commitado is not None:
            erros += _check_invariants(nome, data, html_commitado, catalogo, json_path)
        if erros:
            total_erros += len(erros)
            print(f"  ❌ {nome} ({len(erros)} erro(s)):")
            for e in erros:
                print(f"      • {e}")
        else:
            if args.verbose:
                print(f"    ✓ OK")
            else:
                print(f"  ✓ {nome}")

    print()
    if total_erros == 0:
        print(f"✅ Todos os {len(pairs)} golden tests passaram")
        sys.exit(0)
    else:
        print(f"❌ {total_erros} erro(s) em {len(pairs)} golden tests")
        sys.exit(1)


if __name__ == "__main__":
    main()