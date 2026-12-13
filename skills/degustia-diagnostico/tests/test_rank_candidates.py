"""
Golden tests para scripts/rank_candidates.py (retrieval determinístico).

Cobre:
  - routing por dor/tag (SEO→Treg, Gateway interno→Executor, Browser→camofox)
  - filtro de perfil (Iniciante não recebe tool Avançado)
  - diversidade MMR (max 2 por cluster tag principal + nivel)

Roda: python3 -m pytest tests/test_rank_candidates.py -v
"""
import json
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"


def _sem_acento(texto):
    import unicodedata
    nfkd = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def run_rank(dor, tag, perfil="Avancado", custo_max=1000, k=8, regiao=None):
    cmd = [
        sys.executable, str(SCRIPTS_DIR / "rank_candidates.py"),
        "--dor", dor, "--tag", tag,
        "--perfil", perfil, "--custo-max", str(custo_max), "--k", str(k),
    ]
    if regiao:
        cmd += ["--regiao", regiao]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, f"rank_candidates falhou:\n{result.stderr}"
    return json.loads(result.stdout)


def test_rank_filtra_por_regiao():
    """regiao=Global não devolve ferramenta [BR]; regiao=BR devolve (globais sempre entram)."""
    global_only = {c["nome"] for c in run_rank("receber pagamento online com taxa baixa", "Pagamento", k=8, regiao="Global")}
    assert "Kiwify" not in global_only and "Hotmart" not in global_only
    br = {c["nome"] for c in run_rank("receber pagamento online com taxa baixa", "Pagamento", k=8, regiao="BR")}
    assert "Kiwify" in br


def test_rank_seo_retorna_treg():
    """Dor de SEO/enrichment → Treg no top-3 (tags_secundarios com SEO)."""
    results = run_rank("extrair backlinks de um domínio", "SEO", k=8)
    nomes = [r["nome"] for r in results]
    assert "Treg" in nomes[:3], f"Treg deveria estar no top-3 pra SEO; got {nomes}"


def test_rank_gateway_interno_retorna_executor():
    """Dor de catálogo centralizado de integrações → Executor no top.

    Observação: o MMR limita o cluster Gateway a 2 entradas, então a assertiva
    é 'no top-2' (a lista inteira) — não 'top-3'.
    """
    results = run_rank(
        "centralizar integrações e tools dos agentes num catálogo único",
        "Gateway", k=8,
    )
    nomes = [r["nome"] for r in results]
    assert "Executor" in nomes[:2], f"Executor deveria estar no top-2; got {nomes}"


def test_rank_browser_retorna_camofox():
    """Dor de scraping com anti-bot → camofox-browser no top-3."""
    results = run_rank(
        "site bloqueia Playwright, preciso raspar SERP do Google",
        "Browser", k=8,
    )
    nomes = [r["nome"] for r in results]
    assert "camofox-browser" in nomes[:3], (
        f"camofox-browser deveria estar no top-3 pra Browser; got {nomes}"
    )


def test_rank_iniciante_filtra_avancado():
    """Cliente Iniciante não deve receber tools de perfil Avançado.

    Cobre AS DUAS grafias. O frontmatter do catálogo mistura "Avancado" e
    "Avançado" (Claude API, v0, Lovable, Framer usam a forma acentuada;
    as N4/N5, sem acento). O filtro precisa normalizar, senão a forma
    acentuada cai no default 0 (= Iniciante) e vaza para iniciante.
    """
    results = run_rank("marketing digital básico", "Marketing",
                       perfil="Iniciante", custo_max=50, k=8)
    for r in results:
        assert _sem_acento(r["perfil_minimo"]) != "avancado", (
            f"Tool Avançado (qualquer grafia) vazou pro cliente Iniciante: {r}"
        )


def test_perfil_acentuado_nao_vaza_para_iniciante():
    """Regressão do bug real: 7 entradas com perfil_minimo acentuado.

    Antes: PERFIL_ORD só tinha as chaves sem acento, então .get(p, 0)
    devolvia 0 (= Iniciante) para "Avançado"/"Intermediário" e a tool
    passava o filtro de andaime. Aqui travamos o nível resolvido, não o
    texto: um iniciante não pode receber nível Intermediário nem Avançado.
    """
    sys.path.insert(0, str(SCRIPTS_DIR))
    from rank_candidates import _perfil_ord, _carregar_index

    for rotulo, esperado in (("Avancado", 2), ("Avançado", 2),
                             ("Intermediario", 1), ("Intermediário", 1),
                             ("Iniciante", 0)):
        obtido = _perfil_ord(rotulo)
        assert obtido == esperado, (
            f"perfil {rotulo!r} deveria resolver para {esperado}, veio {obtido}"
        )

    # Nenhuma entrada acentuada pode resolver para 0 (= Iniciante).
    # Compara o nível resolvido contra o que o texto BRUTO declara: se o
    # frontmatter diz "Avançado" mas resolve 0, o filtro está vazando.
    vazando = []
    for f in _carregar_index():
        bruto = f.get("perfil_minimo", "Iniciante")
        if _sem_acento(bruto) in ("avancado", "intermediario") \
                and _perfil_ord(bruto) == 0:
            vazando.append(f["nome"])
    assert not vazando, (
        f"entradas de perfil não-iniciante resolvendo para Iniciante "
        f"(andaime quebrado): {vazando}"
    )


def test_perfil_desconhecido_e_restritivo():
    """Perfil fora do enum deve dar o nível MAIS ALTO, nunca o mais baixo.

    Vazar tool de nicho para iniciante quebra a regra de andaime; esconder
    uma tool do catálogo é o erro barato. Default é 2 (Avançado).
    """
    sys.path.insert(0, str(SCRIPTS_DIR))
    from rank_candidates import _perfil_ord

    assert _perfil_ord("Expert ninja") == 2
    assert _perfil_ord("") == 2


def test_bm25_idf_demove_termos_comuns():
    """BM25 puro em Python: IDF de named entity >> IDF de termo comum.

    Sem SQLite: a fórmula BM25 é calculada direto sobre o corpus em memória
    (idf + tf ponderado por campo + avgdl). Se o IDF deixar de ser calculado
    ou o scoring regredir pra overlap simples, este teste falha.
    """
    import sys
    sys.path.insert(0, str(SCRIPTS_DIR))
    from rank_candidates import _carregar_index, _construir_bm25

    ferramentas = _carregar_index()
    idf, tf, avgdl = _construir_bm25(ferramentas)
    assert avgdl > 0, "avgdl do corpus não pode ser zero"
    # Termo comum (aparece em muitas tools) deve ter IDF baixo
    idf_cliente = idf.get("cliente", 999)
    # Named entity (aparece em 1 tool) deve ter IDF alto
    idf_treg = idf.get("treg", 0)
    assert idf_treg > idf_cliente * 2, (
        f"BM25 IDF quebrado: treg={idf_treg:.2f} deveria ser >> cliente={idf_cliente:.2f}"
    )
    # TF ponderado: nome tem peso 3 — Treg deve ter o token 'treg' no nome
    assert "treg" in tf.get("Treg", {}), "TF de Treg deveria conter o token 'treg'"


def test_tags_do_mapa_tem_ferramenta():
    """Toda tag prometida em 05-rota-decisao.md precisa devolver resultado.

    Regressão de uma leitura errada: uma auditoria marcou Marketing,
    Pensamento e Sales como tags "sem nenhuma ferramenta". Elas existem —
    como tags_secundarias (ChatGPT/Claude/Gemini em Pensamento, Treg/Monid
    em Sales e Marketing). _tag_match casa primaria E secundaria, então o
    mapa da rota de decisao é honrado.

    Se esta tag voltar a devolver vazio, é porque a ferramenta saiu do
    catálogo — e aí o mapa precisa ser corrigido junto.
    """
    sys.path.insert(0, str(SCRIPTS_DIR))
    from rank_candidates import _carregar_index

    idx = _carregar_index()
    for tag in ("Pensamento", "Marketing", "Sales"):
        hits = [f for f in idx
                if tag in list(f.get("tag", [])) + list(f.get("tags_secundarios", []) or [])]
        assert hits, (
            f"tag {tag!r} está no mapa de 05-rota-decisao.md mas não casa "
            f"nenhuma entrada (primária nem secundária)"
        )

    # E o ranker precisa devolver algo de fato, não só ter a entrada.
    resultados = run_rank("pesquisar e comparar opções antes de decidir",
                          "Pensamento", perfil="Iniciante", custo_max=50, k=3)
    assert resultados, "ranker devolveu vazio para a tag Pensamento"


def test_taxonomia_nao_promete_tag_inexistente():
    """Toda tag da taxonomia deve existir no catálogo (primária ou secundária).

    Se alguém adicionar tag nova à taxonomia sem nenhuma ferramenta, este
    teste falha — é o aviso cedo de "a rota promete o que não existe".
    """
    sys.path.insert(0, str(SCRIPTS_DIR))
    from rank_candidates import _carregar_index

    tax = json.loads(
        (SKILL_DIR / "references" / "ferramentas" / "tag_taxonomy.json"
         ).read_text(encoding="utf-8"))["tags"]
    idx = _carregar_index()
    cobertas = set()
    for f in idx:
        cobertas |= set(f.get("tag", []) or [])
        cobertas |= set(f.get("tags_secundarios", []) or [])
    sem_cobrir = sorted(set(tax) - cobertas)
    assert not sem_cobrir, (
        f"tags na taxonomia sem nenhuma ferramenta: {sem_cobrir} — "
        f"remova da taxonomia ou adicione entrada de catálogo"
    )


def test_bm25_deterministico():
    """Mesma entrada → mesma saída (retrieval reproduzível)."""
    r1 = run_rank("extrair backlinks de um domínio", "SEO", k=4)
    r2 = run_rank("extrair backlinks de um domínio", "SEO", k=4)
    assert r1 == r2, "BM25 deve ser determinístico"


# ── Tuning (issue bn6y): queries reais longas dos transcripts + pesos ──
# Ancoram o grid search: 12 dores reais (frases completas, não resumidas)
# precisam continuar no top-3 com os pesos atuais (descricao_curta=4, k1=2.0).
QUERIES_REAIS = [
    # (dor completa do transcript, tag, perfil, custo_max, esperada)
    ("tô perdendo muito tempo anotando cliente num caderno, queria uma planilha ou algo pra organizar os contatos", "Base", "Iniciante", 0, "Airtable"),
    ("as pessoas marcam banho e tosa pelo whatsapp e depois não aparecem, quero um link de agendamento", "Agenda", "Iniciante", 0, "Google Agenda"),
    # custo_max=50 = custo real da recomendação de n8n pra esta dor
    # (n8n cloud €20/mês ou self-host R$ 50/mês). Antes era 0 porque o
    # catálogo afirmava que o n8n cloud tinha plano gratuito permanente —
    # plano que não existe (só trial de 14 dias). Com 0 o n8n cloud é
    # corretamente filtrado por orçamento e o teste mediria a tool errada.
    ("perdemos 7 horas por dia digitando lead que vem do whatsapp dentro do sistema", "Automação", "Iniciante", 50, "n8n"),
    ("preciso que vários atendentes respondam e que as mensagens entrem automaticamente num sistema", "Atendimento", "Avancado", 200, "WhatsApp Business API"),
    ("toda call eu anoto no caderno depois, queria transcrever automático e resumir com IA", "Transcrição", "Intermediario", 50, "Tactiq"),
    ("quero ver quais sites apontam pro meu domínio e monitorar minha posição no google", "SEO", "Avancado", 200, "Treg"),
    ("quero um lugar só pros agentes acessarem as integrações da empresa sem espalhar chave", "Gateway", "Intermediario", 0, "Executor"),
    ("o site bloqueia o playwright, preciso de um browser que não seja detectado pra raspar a serp", "Browser", "Avancado", 0, "camofox-browser"),
    ("automação pesada, já tenho servidor e não quero pagar nuvem", "Automação", "Avancado", 0, "n8n self-host"),
    ("queremos agendamento com nosso próprio domínio e controle dos dados", "Agenda", "Avancado", 0, "Cal.com self-host"),
    ("agentes rodando direto em issues com runtime e config", "Orquestrador", "Avancado", 0, "multica.ai"),
    ("base de conhecimento em markdown que os agentes consultam", "Wiki", "Intermediario", 0, "OpenKnowledge"),
]


def test_tuning_queries_reais_top3():
    """12 dores reais (frases completas dos transcripts) no top-3.

    Ancorado no grid search da issue bn6y: pesos descricao_curta=4, k1=2.0
    mantêm estes 12 acertos com margem média maior (9.9 vs 7.8) e mínima
    maior (0.40 vs 0.14) que o baseline. Se alguém mexer nos pesos e
    regredir, este teste falha.
    """
    for dor, tag, perfil, cmax, esperada in QUERIES_REAIS:
        results = run_rank(dor, tag, perfil=perfil, custo_max=cmax, k=3)
        nomes = [r["nome"] for r in results]
        assert esperada in nomes, (
            f"Query real regrediu: dor={dor[:50]!r} tag={tag} "
            f"esperava '{esperada}' no top-3, got {nomes}"
        )


def test_mmr_max_2_por_cluster():
    """Top-K não deve ter mais que 2 tools do mesmo (tag principal, nivel)."""
    results = run_rank("gateway de ferramentas pra agentes", "Gateway", k=8)
    clusters: dict[tuple, int] = {}
    for r in results:
        primary = (r["tag"] or ["Other"])[0]
        key = (primary, r["nivel"])
        clusters[key] = clusters.get(key, 0) + 1
    for key, count in clusters.items():
        assert count <= 2, f"Cluster {key} tem {count} entries (>2) — MMR quebrado"
    # Sanidade: os gateways primários (Gateway, 4) continuam limitados a 2
    # pelo MMR mesmo com entries vizinhas que carregam Gateway como tag
    # secundária (ex.: ChatGPT Plugins (diretório), cluster IA/4).
    gw = [r for r in results if (r["tag"] or ["Other"])[0] == "Gateway" and r["nivel"] == 4]
    assert len(gw) <= 2, (
        f"O MMR deveria limitar o cluster (Gateway, 4) a 2; "
        f"got {len(gw)}: {[r['nome'] for r in gw]}"
    )


def test_rank_expoe_relacoes():
    """`substituido_por`/`substitui`/`complementa` chegam ao consumidor.

    Regressão: os campos existiam só no index.json — o ranker os descartava, e
    a informação "há alternativa padrão no catálogo" morria antes da escolha.
    """
    results = run_rank("gateway de LLM com governança e observabilidade", "Gateway", k=8)
    por_nome = {r["nome"]: r for r in results}

    bifrost = por_nome.get("Bifrost")
    assert bifrost is not None, f"Bifrost fora do top-8: {sorted(por_nome)}"
    assert bifrost.get("substituido_por") == ["New API"], (
        "Bifrost.substituido_por não chegou ao ranker: "
        f"{bifrost.get('substituido_por')!r}"
    )

    for r in results:
        assert ("substitui" in r) == bool(r.get("substitui")), (
            f"{r['nome']}: campo 'substitui' emitido vazio — ruído no JSON"
        )
