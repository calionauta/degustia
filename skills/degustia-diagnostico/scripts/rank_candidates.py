#!/usr/bin/env python3
"""
rank_candidates.py — Retrieval determinístico do catálogo de ferramentas
(análogo a reranking + query expansion + MMR + BM25, sem embeddings e sem
SQLite).

Lê `references/ferramentas/index.json` + `references/ferramentas/tag_taxonomy.json`
em memória e retorna top-K candidatos estruturados com score e justificativa.

Uso programático:
    import sys; sys.path.insert(0, "scripts")
    from rank_candidates import rank
    results = rank(dor="extrair backlinks de domínio", tag="SEO",
                   perfil="Avancado", custo_max=200, k=8)

Uso via CLI (para o LLM / testes):
    python3 scripts/rank_candidates.py \\
        --dor "extrair backlinks de domínio" \\
        --tag SEO --perfil Avancado --custo-max 200 --k 8

Scoring: **BM25 real em Python puro** (sem SQLite). O SQLite FTS5 é apenas
um engine que implementa a fórmula BM25; aqui a mesma fórmula é calculada
diretamente sobre o corpus em memória:

    score(q, d) = Σ_{t∈q} IDF(t) · tf(t,d)·(k1+1) / (tf(t,d) + k1·(1-b+b·dl/avgdl))

com IDF(t) = ln(1 + (N - n_t + 0.5)/(n_t + 0.5)) calculado das frequências
do corpus (index.json) e TF ponderado por campo (nome > descricao > tags >
quando_usar = features). O IDF demove termos comuns ("cliente", "precisa")
e promove named entities ("treg", "camoufox") — o regime onde sparse vence
embeddings. Determinístico: mesma entrada produz sempre a mesma saída.
"""
import argparse
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"
INDEX_PATH = FERRAMENTAS_DIR / "index.json"
TAXONOMY_PATH = FERRAMENTAS_DIR / "tag_taxonomy.json"

# Nível técnico do cliente, do mais baixo ao mais alto. As chaves são
# NORMALIZADAS (sem acento) porque o frontmatter do catálogo é escrito pelos
# dois lados: 66 entradas dizem "Iniciante", mas "Avancado" e "Avançado"
# coexistem (Claude API, v0, Lovable, Framer vs as N4/N5). Sem _fold, o
# .get() abaixo cai no default 0 (= Iniciante) e uma tool de nicho vaza
# para iniciante — o oposto da regra de andaime em 05-rota-decisao.md.
# _fold é definido mais abaixo no arquivo, então o dict é construído depois.
PERFIL_ORD_RAW = {"Iniciante": 0, "Intermediario": 1, "Avancado": 2}

# Pesos por campo: nome > descricao_curta = tags > quando_usar = features.
# descricao_curta=4 (não 2): tunado com 26 queries (14 eval + 12 reais longas) —
# subir o peso da descrição aumenta a margem média (7.76 → 8.99) e a mínima
# (0.14 → 0.40), mantendo 26/26. quando_usar=1: peso maior DILUI (25/26) porque
# é prosa longa. quando_nao NÃO entra no scoring: é o campo de rejeição —
# matched tokens ali indicariam "não usar", não relevância.
FIELD_WEIGHTS = {
    "nome": 3,
    "descricao_curta": 4,
    "tags": 2,
    "quando_usar": 1,
    "features": 1,
}

# Parâmetros BM25: k1=2.0 (não 1.5) também tunado no grid — melhora margem
# média (8.99 → 9.90) e mínima (0.40 → 0.40) sem perder acertos. b=0.75 padrão.
K1 = 2.0
B = 0.75


def _fold(text: str) -> str:
    """Lowercase + remove acentos (extração → extracao)."""
    nfkd = unicodedata.normalize("NFKD", str(text))
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


# Só com _fold disponível. Aceita "Avancado" e "Avançado" como a mesma coisa.
PERFIL_ORD = {_fold(k): v for k, v in PERFIL_ORD_RAW.items()}


def _perfil_ord(valor: str, default: int = 2) -> int:
    """Nível de um perfil, tolerante a acento.

    Default é 2 (Avançado = mais restritivo), NÃO 0. Um perfil fora do enum
    deve ESCONDER a ferramenta, nunca promovê-la: vazar tool de nicho para
    iniciante quebra a regra de andaime (05-rota-decisao.md, Passo 4) e é o
    erro caro; esconder uma tool é o erro barato.

    Os dois call sites passam `default` explícito: o perfil do CLIENTE cai
    em 2 (trata como avançado) e o perfil da TOOL cai em 0 (trata como
   initiante) porque é ela que não deve esconder itens por grafia.
    """
    return PERFIL_ORD.get(_fold(valor), default)


def _tokens(text: str) -> set[str]:
    """Tokens ≥3 chars, alfanuméricos, sem acento."""
    return {t for t in re.split(r"[^a-z0-9]+", _fold(text)) if len(t) >= 3}


def _carregar_index() -> list[dict]:
    if not INDEX_PATH.exists():
        raise FileNotFoundError(
            f"{INDEX_PATH} não existe. Rode: python3 scripts/build-index.py"
        )
    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    return data.get("ferramentas", [])


def _carregar_taxonomia() -> dict:
    if not TAXONOMY_PATH.exists():
        return {"tags": {}}
    return json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))


def expand_query(dor: str, tag: str | None, taxonomia: dict) -> set[str]:
    """
    Query expansion (análogo HyDE sem LLM): tokens da dor + tag + sinônimos
    + related_tags da taxonomia.
    """
    tokens = set()
    for w in re.split(r"\s+", _fold(dor)):
        t = re.sub(r"[^a-z0-9]+", "", w)
        if len(t) >= 3:
            tokens.add(t)
    # tag=None => ranking global: NÃO injetar sinônimos de tag (era o que dava
    # score falso — a ferramenta dona dos sinônimos vencia qualquer dor).
    if not tag:
        return tokens
    tokens.add(_fold(tag))
    entry = taxonomia.get("tags", {}).get(tag, {})
    for s in entry.get("synonyms", []):
        tokens.update(_tokens(s))
    for r in entry.get("related_tags", []):
        tokens.update(_tokens(r))
    return tokens


def _tag_match(tool: dict, tag: str | None) -> bool:
    if tag is None:
        return True
    primarias = tool.get("tag", [])
    if isinstance(primarias, str):
        primarias = [primarias]
    secundarias = tool.get("tags_secundarios", []) or []
    return tag in list(primarias) + list(secundarias)


def _campo_token_counts(tool: dict, field: str) -> dict[str, int]:
    """Contagens de tokens de um campo (para TF ponderado do BM25)."""
    if field == "tags":
        primarias = tool.get("tag", [])
        if isinstance(primarias, str):
            primarias = [primarias]
        texto = " ".join(primarias + (tool.get("tags_secundarios", []) or []))
    elif field == "nome":
        texto = tool.get("nome", "")
    elif field == "quando_usar":
        texto = " ".join(tool.get("quando_usar", []) or [])
    elif field == "features":
        texto = " ".join(tool.get("features", []) or [])
    else:
        texto = tool.get(field, "")
    toks = [t for t in re.split(r"[^a-z0-9]+", _fold(texto)) if len(t) >= 3]
    return Counter(toks)


def _texto_documento(tool: dict) -> str:
    """Texto completo da tool (todos os campos), para o corpus do IDF."""
    partes = [tool.get("nome", ""), tool.get("descricao_curta", "")]
    primarias = tool.get("tag", [])
    if isinstance(primarias, str):
        primarias = [primarias]
    partes += list(primarias) + (tool.get("tags_secundarios", []) or [])
    partes += tool.get("quando_usar", []) or []
    partes += tool.get("quando_nao", []) or []
    partes += tool.get("features", []) or []
    return " ".join(str(p) for p in partes if p)


def _construir_bm25(ferramentas: list[dict]) -> tuple[dict, dict, float]:
    """Pré-computa (idf, tf_ponderado_por_tool, avgdl) do corpus.

    Retorno:
      idf: dict[token → idf]
      tf:  dict[nome_tool → {token → tf_ponderado}]
      avgdl: float (média de tokens ponderados por doc)
    """
    N = len(ferramentas)
    df: Counter = Counter()
    tf: dict[str, dict[str, float]] = {}
    docs: list[float] = []

    for tool in ferramentas:
        counts: dict[str, float] = {}
        for field, weight in FIELD_WEIGHTS.items():
            for tok, c in _campo_token_counts(tool, field).items():
                counts[tok] = counts.get(tok, 0.0) + weight * c
        dl = sum(counts.values())
        tf[tool["nome"]] = counts
        docs.append(dl)
        for tok in counts:
            df[tok] += 1

    avgdl = sum(docs) / N if N else 0.0
    idf = {
        tok: math.log(1.0 + (N - n + 0.5) / (n + 0.5))
        for tok, n in df.items()
    }
    return idf, tf, avgdl


def _score_bm25(counts: dict[str, float], dl: float, idf: dict, avgdl: float,
                query_tokens: set[str]) -> tuple[float, list[str]]:
    """BM25: Σ idf(t) · tf·(k1+1) / (tf + k1·(1-b+b·dl/avgdl))."""
    score = 0.0
    matched: list[str] = []
    denom_const = K1 * (1 - B + B * (dl / avgdl)) if avgdl > 0 else K1
    for tok in query_tokens:
        tf = counts.get(tok, 0.0)
        if tf <= 0:
            continue
        idf_t = idf.get(tok, 0.0)
        score += idf_t * (tf * (K1 + 1.0)) / (tf + denom_const)
        matched.append(tok)
    return score, sorted(set(matched))


def mmr_diversify(ranked: list[dict], k: int) -> list[dict]:
    """MMR analog: max 2 por cluster (tag principal, nivel)."""
    clusters: dict[tuple[str, int], int] = {}
    selected: list[dict] = []
    for c in ranked:
        primarias = c.get("tag", [])
        if isinstance(primarias, str):
            primarias = [primarias]
        primary = primarias[0] if primarias else "Other"
        cluster = (primary, c.get("nivel", 0))
        if clusters.get(cluster, 0) >= 2:
            continue
        clusters[cluster] = clusters.get(cluster, 0) + 1
        selected.append(c)
        if len(selected) >= k:
            break
    return selected


def _regiao_ok(tool: dict, regiao: str | None) -> bool:
    """Filtro de região do catálogo.

    `regiao` = a região do cliente (ex.: "BR"). Sempre entram as ferramentas
    globais; entram também as da região do cliente. `regiao=None` desliga o
    filtro. Campo ausente equivale a ["Global"]. Ver references/ferramentas/SCHEMA.md.
    """
    if not regiao:
        return True
    alvo = str(regiao).strip().upper()
    regs = tool.get("regiao") or ["Global"]
    if isinstance(regs, str):
        regs = [regs]
    regs = {str(r).strip().upper() for r in regs}
    return "GLOBAL" in regs or alvo in regs


def rank(dor: str, tag: str | None, perfil: str = "Avancado",
         custo_max: int = 1000, k: int = 8, regiao: str | None = None) -> list[dict]:
    """
    Pipeline: expand_query → filtros duros → scoring → MMR → top-K.

    Filtros duros:
      - tag ∈ (tag principal ∪ tags_secundarios)
      - perfil_minimo da tool ≤ perfil do cliente
      - plano_free OU custo_min ≤ custo_max
    """
    ferramentas = _carregar_index()
    taxonomia = _carregar_taxonomia()
    perfil_cliente = _perfil_ord(perfil, default=2)

    query_tokens = expand_query(dor, tag, taxonomia)
    if not query_tokens:
        query_tokens = {_fold(tag)}

    # BM25 pré-computado do corpus (IDF + TF ponderado + avgdl)
    idf, tf_corpus, avgdl = _construir_bm25(ferramentas)

    candidatos = []
    for tool in ferramentas:
        if not _tag_match(tool, tag):
            continue
        tool_perfil = _perfil_ord(tool.get("perfil_minimo", "Iniciante"), default=0)
        if tool_perfil > perfil_cliente:
            continue
        if not tool.get("plano_free") and int(tool.get("custo_min", 0)) > custo_max:
            continue
        if not _regiao_ok(tool, regiao):
            continue

        counts = tf_corpus.get(tool["nome"], {})
        dl = sum(counts.values())
        score, matched = _score_bm25(counts, dl, idf, avgdl, query_tokens)
        custo_label = "free" if tool.get("plano_free") else (
            f"${tool.get('custo_min', 0)}-{tool.get('custo_max', 0)}/mo"
        )
        candidato = {
            "nome": tool.get("nome", ""),
            "score": round(score, 2),
            "perfil_minimo": tool.get("perfil_minimo", "Iniciante"),
            "nivel": tool.get("nivel", 1),
            "tag": tool.get("tag", []),
            "tags_secundarios": tool.get("tags_secundarios") or [],
            "custo_min": tool.get("custo_min", 0),
            "custo_max": tool.get("custo_max", 0),
            "plano_free": bool(tool.get("plano_free")),
            "regiao": tool.get("regiao") or ["Global"],
            "matched_tokens": matched,
            "justificativa": (
                f"{custo_label} + perfil {tool.get('perfil_minimo')} + "
                f"match: {', '.join(matched[:8]) or 'tag'} "
                f"(score {score:.2f})"
            ),
        }
        # Relações só aparecem quando existem: `substituido_por` é o que diz
        # "há alternativa padrão no catálogo" — sem isso aqui, o campo existe
        # no index e nunca chega a quem escolhe a ferramenta.
        for _rel in ("substitui", "substituido_por", "complementa"):
            if tool.get(_rel):
                candidato[_rel] = tool[_rel]
        candidatos.append(candidato)

    candidatos.sort(key=lambda c: (-c["score"], c["nome"]))
    return mmr_diversify(candidatos, k)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ranker determinístico do catálogo")
    parser.add_argument("--dor", required=True, help="Descrição da dor do cliente")
    parser.add_argument("--tag", default=None,
                        help="tag do catálogo; omitida = ranking global (sem injeção de tag)")
    parser.add_argument("--perfil", default="Avancado",
                        choices=["Iniciante", "Intermediario", "Avancado"])
    parser.add_argument("--custo-max", type=int, default=1000)
    parser.add_argument("--k", type=int, default=8)
    parser.add_argument("--regiao", default=None,
                        help="Região do cliente (BR, Global, US, …). Sempre inclui globais.")
    args = parser.parse_args()

    try:
        results = rank(args.dor, args.tag, args.perfil, args.custo_max, args.k)
        results = rank(args.dor, args.tag, args.perfil, args.custo_max, args.k, regiao=args.regiao)
        print(json.dumps(results, indent=2, ensure_ascii=False))
        if not results:
            print(
                "⚠️  Nenhum candidato passou nos filtros (tag/perfil/custo). "
                "Siga o fluxo padrão do Passo 1.4.",
                file=sys.stderr,
            )
    except FileNotFoundError as e:
        print(f"❌ {e}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
