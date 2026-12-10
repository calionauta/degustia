"""
Testes unitários pros scripts de manutenção.

Cobre:
  - parse_tags: leitura de intro.md
  - inject-frontmatter: matching + idempotência
  - build-index: idempotência
  - check-drift: base_name + allowlist
  - check-render-sync: MARKER_MAP ↔ schema

Roda: pytest tests/test_scripts.py
     ou: python3 -m pytest tests/test_scripts.py -v
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"

# Helper pra carregar scripts com hífen no nome (Python não aceita em import).
import importlib.util


def _load(name: str):
    """Carrega script com hífen via importlib."""
    spec = importlib.util.spec_from_file_location(
        name.replace("-", "_"), SCRIPTS_DIR / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Garante que SCRIPTS_DIR está no sys.path pros imports diretos (parse_tags)
sys.path.insert(0, str(SCRIPTS_DIR))


# ── Fixtures ────────────────────────────────────────────────────────────

@pytest.fixture
def sandbox(tmp_path):
    """Cria sandbox isolado com copia de nivel-X.md pra testes destrutivos."""
    sandbox_dir = tmp_path / "sandbox"
    sandbox_dir.mkdir()
    for f in FERRAMENTAS_DIR.glob("nivel-*.md"):
        shutil.copy(f, sandbox_dir / f.name)
    # Copia index.json também
    src_index = FERRAMENTAS_DIR / "index.json"
    if src_index.exists():
        shutil.copy(src_index, sandbox_dir / "index.json")
    return sandbox_dir


# ── parse_tags ──────────────────────────────────────────────────────────

class TestParseTags:
    def test_carrega_tags(self):
        """parse_tags lê 21 tags do intro.md."""
        from parse_tags import carregar_tags
        tags = carregar_tags()
        assert len(tags) >= 20, f"Esperado ≥ 20 tags, obtido {len(tags)}"
        assert "IA" in tags
        assert "Transcrição" in tags
        assert "Design" in tags

    def test_descricoes_nao_vazias(self):
        from parse_tags import carregar_tags
        tags = carregar_tags()
        for tag, desc in tags.items():
            assert len(desc) > 5, f"Tag {tag!r} tem descrição vazia: {desc!r}"

    def test_carregar_tags_conhecidas_subset(self):
        from parse_tags import carregar_tags, carregar_tags_conhecidas
        keys = set(carregar_tags().keys())
        known = carregar_tags_conhecidas()
        assert keys == known, "tags conhecidas deve == keys do dict"


# ── inject-frontmatter ──────────────────────────────────────────────────

class TestInjectFrontmatter:
    @pytest.fixture(autouse=True)
    def _module(self):
        self.mod = _load("inject-frontmatter")

    def test_normalizar_nome_simples(self):
        """Nome sem sufixo retorna só ele mesmo."""
        assert self.mod._normalizar_nome("Canva") == ["Canva"]

    def test_normalizar_nome_com_sufixo_cloud(self):
        """'n8n (cloud)' deve normalizar para variantes ['n8n (cloud)', 'n8n']."""
        result = self.mod._normalizar_nome("n8n (cloud)")
        # Inclui o nome original + variantes normalizadas
        assert "n8n" in result
        assert "n8n (cloud)" in result  # nome original preservado

    def test_normalizar_nome_com_sufixo_self_host(self):
        result = self.mod._normalizar_nome("n8n (self-host)")
        assert "n8n" in result
        assert "n8n self-host" in result

    def test_normalizar_nome_com_descricao(self):
        """'Custom GPT (ChatGPT)' normaliza para Custom GPT — não adiciona 'Custom GPT ChatGPT'."""
        result = self.mod._normalizar_nome("Custom GPT (ChatGPT)")
        assert "Custom GPT" in result
        assert "Custom GPT ChatGPT" not in result

    def test_normalizar_nome_com_dominio(self):
        result = self.mod._normalizar_nome("multica.ai")
        assert "multica" in result
        assert "multica.ai" in result

    def test_extrair_nivel_do_arquivo(self, sandbox):
        assert self.mod._extrair_nivel_do_arquivo(sandbox / "nivel-1.md") == 1
        assert self.mod._extrair_nivel_do_arquivo(sandbox / "nivel-3.md") == 3
        assert self.mod._extrair_nivel_do_arquivo(sandbox / "nivel-5.md") == 5
        assert self.mod._extrair_nivel_do_arquivo(sandbox / "outro.md") is None

    def test_find_tool_match_exato(self):
        por_nome = {"canva": {"nome": "Canva", "nivel": 1}}  # keys lowercase
        result = self.mod._find_tool("Canva", por_nome)
        assert result is not None
        assert result["nome"] == "Canva"

    def test_find_tool_com_nivel_esperado(self):
        """Quando há 2 variantes, prioriza a do nível esperado."""
        por_nome = {
            "n8n": {"nome": "n8n", "nivel": 3},
            "n8n self-host": {"nome": "n8n self-host", "nivel": 5},
        }
        result_3 = self.mod._find_tool("n8n (cloud)", por_nome, nivel_esperado=3)
        assert result_3["nivel"] == 3
        result_5 = self.mod._find_tool("n8n (self-host)", por_nome, nivel_esperado=5)
        assert result_5["nivel"] == 5


# ── build-index ─────────────────────────────────────────────────────────

class TestBuildIndex:
    @pytest.fixture(autouse=True)
    def _module(self):
        self.mod = _load("build-index")

    def test_idempotente(self, sandbox):
        """Rodar build-index 2x produz mesmo JSON (modulo atualizado_em)."""
        from datetime import date as _date
        original_path = self.mod.INDEX_PATH
        # Monkey-patch build_index.date (que é uma referência ao tipo date).
        # Substituímos por uma subclasse que tem today() customizado.
        class FakeDate(_date):
            @classmethod
            def today(cls):
                return _date(2026, 7, 28)
        self.mod.date = FakeDate
        try:
            self.mod.INDEX_PATH = sandbox / "index.json"
            first = self.mod.construir_indice()
            second = self.mod.construir_indice()
            assert self.mod._normalizar_json(first) == self.mod._normalizar_json(second)
        finally:
            self.mod.INDEX_PATH = original_path
            self.mod.date = _date

    def test_contem_55_ferramentas(self, sandbox):
        """Catálogo atual tem pelo menos 50 ferramentas (tolerância a adições)."""
        original_path = self.mod.INDEX_PATH
        self.mod.INDEX_PATH = sandbox / "index.json"
        try:
            data = self.mod.construir_indice()
            assert len(data["ferramentas"]) >= 50, \
                f"Esperado >= 50 ferramentas, obtido {len(data['ferramentas'])}"
        finally:
            self.mod.INDEX_PATH = original_path

    def test_treg_presente_no_indice(self, sandbox):
        """Treg deve estar no índice com tag Gateway, nível 4, perfil Avancado.

        Ancorado em estrutura (não em copy): se alguém remover Treg, mudar
        o nível, ou trocar o perfil, este teste falha antes de chegar no
        relatório final.
        """
        original_path = self.mod.INDEX_PATH
        self.mod.INDEX_PATH = sandbox / "index.json"
        try:
            data = self.mod.construir_indice()
            treg = [t for t in data["ferramentas"] if t["nome"] == "Treg"]
            assert len(treg) == 1, (
                f"Esperado exatamente 1 entry Treg no índice, "
                f"encontrei {len(treg)}. Verifique build-index.py e nivel-4.md."
            )
            t = treg[0]
            assert t["nivel"] == 4, f"Treg deveria estar em N4, está em N{t['nivel']}"
            assert "Gateway" in t["tag"], (
                f"Treg deveria ter tag Gateway, tem {t['tag']}"
            )
            assert t["perfil_minimo"] == "Avancado", (
                f"Treg deveria ter perfil Avancado (não Intermediário/Iniciante), "
                f"tem {t['perfil_minimo']}. "
                f"Razão: Treg exige Claude Code/Cursor/Codex + billing pay-per-call."
            )
            assert t["url"] == "https://treg.to", (
                f"Treg.url deveria ser https://treg.to, é {t['url']!r}"
            )
            assert t["plano_free"] is True, "Treg deveria ter plano_free=True ($1 crédito inicial)"
            assert "1.00" in t["plano_free_limitacao"], (
                "Treg.plano_free_limitacao deveria mencionar o crédito $1.00 inicial"
            )
        finally:
            self.mod.INDEX_PATH = original_path

    def test_treg_descricao_curta_factual(self, sandbox):
        """descricao_curta do Treg precisa ter os números verificáveis.

        Razão: o relatório cita essa descrição. Se alguém regredir pra um
        texto vago ('gateway de ferramentas'), o cliente não entende por que
        Treg é diferente de Executor.sh.
        """
        original_path = self.mod.INDEX_PATH
        self.mod.INDEX_PATH = sandbox / "index.json"
        try:
            data = self.mod.construir_indice()
            treg = [t for t in data["ferramentas"] if t["nome"] == "Treg"][0]
            desc = treg["descricao_curta"]
            # Números verificáveis no treg.to em 2026
            assert "2.617" in desc or "2.600" in desc, (
                f"Treg descricao_curta deveria citar o número de endpoints "
                f"(~2.617), tem: {desc!r}"
            )
            assert "MCP" in desc, (
                f"Treg descricao_curta deveria mencionar MCP, tem: {desc!r}"
            )
        finally:
            self.mod.INDEX_PATH = original_path

    def test_notion_descricao_curta_especifica_o_gratis(self, sandbox):
        """descricao_curta do Notion precisa especificar O QUE é grátis.

        Regressão: "Notion Sites nativo, free 1 domínio" dava a entender que
        domínio próprio é grátis — mas custom domain exige plano pago + add-on
        US$ 8/mês. A descricao_curta alimenta o ranker BM25 e é o que a LLM
        lê primeiro; se for ambígua, o relatório repete o erro.
        """
        original_path = self.mod.INDEX_PATH
        self.mod.INDEX_PATH = sandbox / "index.json"
        try:
            data = self.mod.construir_indice()
            notion = [t for t in data["ferramentas"] if t["nome"] == "Notion"][0]
            desc = notion["descricao_curta"].lower()
            assert "notion.site" in desc, (
                f"Notion descricao_curta deveria citar o subdomínio *.notion.site "
                f"(é o que é grátis), tem: {desc!r}"
            )
            assert "free 1 domínio" not in desc, (
                f"Notion descricao_curta NÃO pode dizer 'free 1 domínio' "
                f"(ambiguidade: sugere que domínio próprio é grátis), tem: {desc!r}"
            )
            assert "8/mês" in desc or "8/mes" in desc, (
                f"Notion descricao_curta deveria citar o custo do custom domain "
                f"(US$ 8/mês), tem: {desc!r}"
            )
        finally:
            self.mod.INDEX_PATH = original_path

    def test_camofox_presente_no_indice(self, sandbox):
        """camofox-browser deve estar no índice com tag Browser, N4, perfil Avancado.

        Ancorado em estrutura: se alguém remover o camofox, mudar o nível ou
        trocar o perfil, este teste falha antes de chegar no relatório.
        """
        original_path = self.mod.INDEX_PATH
        self.mod.INDEX_PATH = sandbox / "index.json"
        try:
            data = self.mod.construir_indice()
            camofox = [t for t in data["ferramentas"] if t["nome"] == "camofox-browser"]
            assert len(camofox) == 1, (
                f"Esperado exatamente 1 entry camofox-browser no índice, "
                f"encontrei {len(camofox)}. Verifique build-index.py e nivel-4.md."
            )
            c = camofox[0]
            assert "Browser" in c["tag"], (
                f"camofox deveria ter tag Browser, tem {c['tag']}"
            )
            assert c["nivel"] == 4, f"camofox deveria estar em N4, está em N{c['nivel']}"
            assert c["perfil_minimo"] == "Avancado", (
                f"camofox deveria ter perfil Avancado (exige Docker/VPS), "
                f"tem {c['perfil_minimo']}"
            )
            assert c["url"] == "https://github.com/jo-inc/camofox-browser", (
                f"camofox.url deveria ser github.com/jo-inc/camofox-browser, é {c['url']!r}"
            )
            assert c["licenca"] == "MIT", f"camofox deveria ser MIT, tem {c['licenca']}"
            assert "Dev" in (c.get("tags_secundarios") or []), (
                "camofox deveria ter tags_secundarios com Dev"
            )
        finally:
            self.mod.INDEX_PATH = original_path

    def test_camofox_tem_risco_etico_documentado(self):
        """nivel-4.md deve conter a nota ético-legal explícita do camofox.

        Razão: bypass de bot detection viola ToS de Google/Cloudflare/LinkedIn;
        se a nota sumir, o catálogo pode recomendar scraping indiscriminado.
        """
        text = (FERRAMENTAS_DIR / "nivel-4.md").read_text(encoding="utf-8")
        assert "Risco ético-legal" in text, (
            "nivel-4.md deveria conter a seção 'Risco ético-legal' na entry camofox"
        )
        assert "viola os Termos de Serviço" in text, (
            "nivel-4.md deveria avisar que o camofox viola ToS de sites-alvo"
        )


# ── check-drift ─────────────────────────────────────────────────────────

class TestCheckDrift:
    @pytest.fixture(autouse=True)
    def _module(self):
        self.mod = _load("check-drift")

    def test_url_compartilhada_curinga_aceita(self):
        """URLs em URLS_CURINGA (constante interna) não geram warning."""
        # Teste via comportamento: ferramentas com URLs compartilhadas em URLs_curinga
        # não devem ser reportadas
        # Lê código fonte e checa
        src = (SCRIPTS_DIR / "check-drift.py").read_text(encoding="utf-8")
        assert "chat.openai.com" in src, "chat.openai.com não está em check-drift"
        assert "claude.com" in src, "claude.com não está em check-drift"
        assert "mercuryagent.sh" in src, "mercuryagent.sh não está em check-drift"

    def test_drift_detecta_ferramenta_duplicada(self):
        """check-drift detecta duas ferramentas com mesmo nome."""
        # Sintetiza duas tools com mesmo nome
        ferramentas = [
            {"nome": "Canva", "tag": ["Design"], "nivel": 1, "custo_min": 0,
             "custo_max": 13, "moeda": "USD", "periodo": "mes",
             "plano_free": True, "url": "https://canva.com"},
            {"nome": "Canva", "tag": ["Design"], "nivel": 2, "custo_min": 0,
             "custo_max": 13, "moeda": "USD", "periodo": "mes",
             "plano_free": True, "url": "https://canva.com"},
        ]
        indice = {"ferramentas": [{"nome": "Canva"}]}
        erros, warns = self.mod.checar_drift(ferramentas, indice)
        # Deve detectar drift de quantidade (2 vs 1)
        assert any("Quantidade" in str(e) or "Canva" in str(e) for e in erros), \
            f"check-drift não detectou duplicata Canva. Erros: {erros}"

    def test_drift_url_compartilhada_curinga_nao_reporta(self):
        """URLs em URLS_CURINGA (chat.openai.com) não geram warning."""
        ferramentas = [
            {"nome": "ChatGPT", "tag": ["IA"], "nivel": 1, "custo_min": 0,
             "custo_max": 20, "moeda": "USD", "periodo": "mes",
             "plano_free": True, "url": "https://chat.openai.com"},
            {"nome": "Tarefas Agendadas", "tag": ["IA"], "nivel": 1,
             "custo_min": 0, "custo_max": 20, "moeda": "USD",
             "periodo": "mes", "plano_free": False, "url": "https://chat.openai.com"},
        ]
        indice = {"ferramentas": ferramentas}
        erros, warns = self.mod.checar_drift(ferramentas, indice)
        # Não deve reportar warning sobre URL compartilhada em chat.openai.com
        url_warns = [w for w in warns if "chat.openai.com" in w]
        assert len(url_warns) == 0, \
            f"chat.openai.com não deveria gerar warning, mas gerou: {url_warns}"

    def test_placeholder_descricao_gera_warning(self):
        """Entry com descricao_curta placeholder é flagrada (invisível pro ranker)."""
        ferramentas = [
            {"nome": "FerramentaX", "tag": ["IA"], "nivel": 1, "custo_min": 0,
             "custo_max": 0, "moeda": "USD", "periodo": "mes",
             "plano_free": True, "url": "https://x.com",
             "descricao_curta": "(descrição não catalogada — atualize frontmatter)"},
        ]
        indice = {"ferramentas": ferramentas}
        erros, warns = self.mod.checar_drift(ferramentas, indice)
        assert any("descricao_curta" in w and "placeholder" in w for w in warns), \
            f"placeholder não flagrado. Warnings: {warns}"

    def test_falta_quando_usar_gera_warning(self):
        """Entry sem quando_usar/quando_nao é flagrada (compensação não estruturada)."""
        ferramentas = [
            {"nome": "FerramentaY", "tag": ["IA"], "nivel": 1, "custo_min": 0,
             "custo_max": 0, "moeda": "USD", "periodo": "mes",
             "plano_free": True, "url": "https://y.com",
             "descricao_curta": "Descrição válida sem placeholder"},
        ]
        indice = {"ferramentas": ferramentas}
        erros, warns = self.mod.checar_drift(ferramentas, indice)
        assert any("quando_usar" in w for w in warns), \
            f"falta quando_usar não flagrado. Warnings: {warns}"
        assert any("quando_nao" in w for w in warns), \
            f"falta quando_nao não flagrado. Warnings: {warns}"

    def test_frontmatter_fragmentado_sem_nome_detectado(self, tmp_path, monkeypatch):
        """Bullet com FM imediato sem 'nome:' é flagrado (bug Airtable).

        Cenário: `custo_max: 0` (fragmento sem nome) antes do bullet — o
        build-index ignora e gera fallback básico com placeholder.
        """
        original = self.mod.FERRAMENTAS_DIR
        fake_dir = tmp_path / "ferramentas"
        fake_dir.mkdir()
        (fake_dir / "nivel-1.md").write_text(
            "---\n"
            "nome: FerramentaZ\n"
            "tag: [IA]\n"
            "nivel: 1\n"
            "custo_min: 0\n"
            "custo_max: 0\n"
            "moeda: USD\n"
            "periodo: mes\n"
            "plano_free: true\n"
            "url: https://z.com\n"
            "descricao_curta: Descrição\n"
            "---\n"
            "custo_max: 0\n"
            "---\n"
            "- **[IA] FerramentaZ** — Descrição.\n",
            encoding="utf-8",
        )
        monkeypatch.setattr(self.mod, "FERRAMENTAS_DIR", fake_dir)
        warns = self.mod.checar_frontmatter_fragmentado()
        assert any("SEM 'nome:'" in w or "fragmentado" in w for w in warns), \
            f"FM fragmentado não detectado. Warnings: {warns}"


# ── evidência por ferramenta + diagrama de fluxo ──────────────────────

class TestEvidenciaEFluxo:
    def test_evidencia_curta_falha_schema(self):
        """Citação literal muito curta (sem contexto) é rejeitada pelo schema."""
        from schemas.report_encorpado import FerramentaDetalhe, TipoFerramenta
        import pytest as _pytest
        with _pytest.raises(Exception):
            FerramentaDetalhe(
                num=1, nome="ChatGPT", tipo=TipoFerramenta.ia,
                conexao_caso="Você escreve respostas toda semana e perde tempo com texto.",
                custo="R$ 0–110/mês", economia="2 h/semana",
                dica_rapida="Crie um prompt salvo com o tom da sua marca e duplique.",
                rotina_quando="Toda segunda-feira",
                rotina_passos=["Abrir o ChatGPT", "Colar o prompt", "Revisar"],
                links=["https://chatgpt.com"],
                evidencia=["oi"],  # muito curta
            )

    def test_evidencia_valida_passa_schema(self):
        """Citação literal razoável passa no schema."""
        from schemas.report_encorpado import FerramentaDetalhe, TipoFerramenta
        det = FerramentaDetalhe(
            num=1, nome="ChatGPT", tipo=TipoFerramenta.ia,
            conexao_caso="Você escreve respostas toda semana e perde tempo com texto.",
            custo="R$ 0–110/mês", economia="2 h/semana",
            dica_rapida="Crie um prompt salvo com o tom da sua marca e duplique.",
            rotina_quando="Toda segunda-feira",
            rotina_passos=["Abrir o ChatGPT", "Colar o prompt", "Revisar"],
            links=["https://chatgpt.com"],
            evidencia=["Eu passo a tarde inteira respondendo cliente, é um saco."],
        )
        assert det.evidencia == ["Eu passo a tarde inteira respondendo cliente, é um saco."]

    def test_lacuna_sem_detalhe_falha_schema(self):
        """Etapa 'lacuna' exige detalhe com hipóteses (nunca assumir passo)."""
        from schemas.report_encorpado import FluxoEtapa, TipoFluxoEtapa
        import pytest as _pytest
        with _pytest.raises(Exception):
            FluxoEtapa(titulo="Entre o pedido e a entrega", tipo=TipoFluxoEtapa.lacuna)

    def test_fluxo_confirmado_sem_detalhe_passa(self):
        """Etapa confirmada (cliente descreveu) não exige detalhe."""
        from schemas.report_encorpado import FluxoEtapa, TipoFluxoEtapa
        etapa = FluxoEtapa(
            titulo="Recebe pedido no WhatsApp",
            tipo=TipoFluxoEtapa.confirmado,
            ferramentas=["WhatsApp"],
        )
        assert etapa.tipo == TipoFluxoEtapa.confirmado

    def test_fluxo_fora_do_limite_falha(self):
        """fluxo_atual com 1 etapa (mín 2) é rejeitado."""
        from schemas.report_encorpado import ReportEncorpado
        import pytest as _pytest
        with _pytest.raises(Exception):
            ReportEncorpado(fluxo_atual=[{"titulo": "Só um passo", "tipo": "confirmado"}])

    def test_render_diagrama_com_classes_e_setas(self):
        """Diagrama CSS puro: classes por tipo + seta entre etapas + nota anti-assunção."""
        from scripts.render import gerar_diagrama_fluxo
        fluxo = [
            {"titulo": "Atende hoje", "tipo": "confirmado", "ferramentas": ["WhatsApp"]},
            {"titulo": "Entre atendimento e controle", "tipo": "lacuna",
             "detalhe": "Não ficou claro — hipótese: caderno."},
            {"titulo": "Cobra", "tipo": "duvida",
             "detalhe": "Não sei se usa planilha."},
        ]
        html = gerar_diagrama_fluxo(fluxo)
        assert "flux-confirmado" in html and "flux-lacuna" in html and "flux-duvida" in html
        assert "flux-arrow" in html
        assert "flux-chip" in html
        # O detalhe aparece SEM prefixo "Não assumimos:" (metalinguagem de processo)
        assert "Não assumimos:" not in html
        assert "Não ficou claro — hipótese: caderno." in html

    def test_render_fluxo_via_schema_normaliza_enum(self):
        """Fluxo passado pelo schema (model_dump → Enum objects) renderiza classes certas.

        Bug real: o model_dump() do Pydantic devolve `TipoFluxoEtapa.confirmado`
        (Enum object), e o diagrama saía com classe `flux-TipoFluxoEtapa.confirmado`
        e badge errado (caía no fallback). O render normaliza com _str_valor().
        """
        from schemas.report_encorpado import FluxoEtapa, TipoFluxoEtapa
        from scripts.render import gerar_diagrama_fluxo
        etapas = [
            FluxoEtapa(titulo="Cliente chama no WhatsApp", tipo=TipoFluxoEtapa.confirmado,
                       ferramentas=["WhatsApp"]),
            FluxoEtapa(titulo="Entre o caderno e a agenda", tipo=TipoFluxoEtapa.lacuna,
                       detalhe="Não ficou claro como o pedido vira horário — hipótese: papel."),
            FluxoEtapa(titulo="Controle de quem pagou", tipo=TipoFluxoEtapa.duvida,
                       detalhe="Não sei se é planilha ou memória."),
        ]
        # model_dump() devolve Enum objects (modo python) — cenário real do render
        dumped = [e.model_dump() for e in etapas]
        assert isinstance(dumped[0]["tipo"], TipoFluxoEtapa), "pré-condição: Enum object"
        html = gerar_diagrama_fluxo(dumped)
        assert 'flux-confirmado' in html and 'flux-lacuna' in html and 'flux-duvida' in html
        assert "TipoFluxoEtapa" not in html, "Enum object vazou pra classe CSS"
        assert "? Algo entre os passos" in html and "! Dúvida" in html
        # Sem prefixo "Não assumimos:" — o trecho da hipótese vem direto
        assert "Não assumimos:" not in html
        assert "hipótese: papel." in html and "Não sei se é planilha ou memória." in html

    def test_render_evidencia_vira_mini_quotes(self):
        """Evidência lista → mini-quotes empilhadas (não parágrafo corrido)."""
        from scripts.render import renderizar
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        transcript = (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
                      / "transcript-iniciante-selfhost.md").read_text(encoding="utf-8")
        frases = [s.strip() for s in re.split(r"[.!?]\s", transcript) if len(s.strip()) > 30]
        for i, det in enumerate(data["detalhamento"]):
            det["evidencia"] = [frases[i % len(frases)]]
        out = renderizar("encorpado", data, "/tmp/test-ev.html")
        html = Path("/tmp/test-ev.html").read_text(encoding="utf-8")
        assert html.count('class="ev-quote"') == len(data["detalhamento"])
        assert "O que foi dito" in html
        assert "[[EVIDENCIA" not in html

    def test_render_sem_evidencia_remove_bloco(self):
        """Sem evidência: bloco .detail-evidence some do HTML (sem ruído)."""
        from scripts.render import renderizar
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        out = renderizar("encorpado", data, "/tmp/test-sem-ev.html")
        html = Path("/tmp/test-sem-ev.html").read_text(encoding="utf-8")
        assert "O que foi dito" not in html
        assert 'class="detail-evidence"' not in html

    def test_render_sem_fluxo_remove_secao(self):
        """Sem fluxo_atual: a seção 'Seu processo atual' some."""
        from scripts.render import renderizar
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        out = renderizar("encorpado", data, "/tmp/test-sem-fluxo.html")
        html = Path("/tmp/test-sem-fluxo.html").read_text(encoding="utf-8")
        assert "sec-fluxo" not in html
        assert "Seu processo atual" not in html

    def test_render_fluxo_preservado_com_bonus_null(self):
        """Fluxo + bônus null: diagrama NÃO pode sumir.

        Bug real: a regex de remoção do bônus ('<section>.*?Além das
        ferramentas') casava com o primeiro <section> sem id — o Sumário,
        que vem ANTES da sec-fluxo — e o .*? comia a sec-fluxo inteira.
        Resultado: qualquer relatório com fluxo_atual E bonus_processo null
        perdia o diagrama. Âncora corrigida para o comentário <!-- BÔNUS -->.
        """
        from scripts.render import renderizar
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        # Cenário do bug: fluxo presente + bônus null (regex comia a sec-fluxo)
        data["bonus_processo"] = None
        data["fluxo_atual"] = [
            {"titulo": "Você anota o pedido num caderno", "tipo": "confirmado"},
            {"titulo": "Você repassa pro fornecedor", "tipo": "confirmado"},
        ]
        out = renderizar("encorpado", data, "/tmp/test-fluxo-bonus-null.html")
        html = Path("/tmp/test-fluxo-bonus-null.html").read_text(encoding="utf-8")
        assert "flux-diagram" in html, "diagrama de fluxo sumiu com bônus null (bug regressivo)"
        assert "Seu processo" in html
        assert "Você anota o pedido num caderno" in html
        # Bônus realmente removido
        assert "Além das ferramentas" not in html

    def _golden_sem_meta(self):
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        return {k: v for k, v in base.items() if not k.startswith("_")}

    def test_encaixe_validacao_cross_model(self):
        """encaixe_fluxo deve referenciar etapas REAIS do fluxo_atual (schema).

        Bug real: o validator ficava na Oportunidade lendo info.data.get("fluxo_atual")
        — que nunca existe nesse contexto (fluxo vive no Report). Qualquer relatório
        com encaixe falhava ou nada era validado. Agora é model_validator no Report.
        """
        from schemas.report_encorpado import ReportEncorpado
        import copy as _copy
        data = self._golden_sem_meta()
        fluxo = [
            {"titulo": "Você anota o pedido num caderno", "tipo": "confirmado"},
            {"titulo": "Você repassa pro fornecedor no fim do dia", "tipo": "lacuna",
             "detalhe": "Hipótese: anota e esquece até o fim do dia."},
            {"titulo": "Você confere a entrega na sexta", "tipo": "confirmado"},
        ]
        data["fluxo_atual"] = fluxo

        # encaixe válido: substring do título ("anota o pedido" ∈ título 1)
        d = _copy.deepcopy(data)
        d["oportunidades"][0]["encaixe_fluxo"] = {
            "antes": "anota o pedido", "depois": "confere a entrega"}
        ReportEncorpado.model_validate(d)

        # título inventado: rejeitado
        d2 = _copy.deepcopy(data)
        d2["oportunidades"][0]["encaixe_fluxo"] = {
            "antes": "Passo que não existe", "depois": "confere a entrega"}
        with pytest.raises(Exception, match="encaixe_fluxo.antes"):
            ReportEncorpado.model_validate(d2)

        # encaixe sem fluxo_atual: rejeitado (dado inconsistente)
        d3 = _copy.deepcopy(data)
        d3.pop("fluxo_atual")
        d3["oportunidades"][0]["encaixe_fluxo"] = {
            "antes": "anota o pedido", "depois": "confere a entrega"}
        with pytest.raises(Exception, match="fluxo_atual"):
            ReportEncorpado.model_validate(d3)

    def test_encaixe_ferramenta_da_mesma_oportunidade(self):
        """Componente 'Onde entra no seu processo' foi descontinuado (ago/2026).

        Nota: o mini-diagrama de encaixe confundia
        mais do que ajudava — leitor pulava etapas, misturava '→ Sugestão:'
        com 'estado atual'. Agora o render sempre substitui o marcador
        por string vazia, independentemente de `encaixe_fluxo` estar ou
        não preenchido no JSON (o schema mantém o campo para registro
        interno). Este teste garante que o componente NUNCA aparece no
        HTML final, mesmo com `encaixe_fluxo` válido em múltiplas
        oportunidades.
        """
        from scripts.render import renderizar
        import copy as _copy
        import json as _json
        data = self._golden_sem_meta()
        fluxo = [
            {"titulo": "Você anota o pedido num caderno", "tipo": "confirmado"},
            {"titulo": "Você repassa pro fornecedor no fim do dia", "tipo": "confirmado"},
            {"titulo": "Você confere a entrega na sexta", "tipo": "confirmado"},
        ]
        data["fluxo_atual"] = fluxo
        for i, o in enumerate(data["oportunidades"]):
            if i == 0:
                o["encaixe_fluxo"] = {
                    "antes": "anota o pedido", "depois": "confere a entrega"}
            elif i == 1:
                o["encaixe_fluxo"] = {
                    "antes": "repassa pro fornecedor", "depois": "confere a entrega"}
            else:
                o["encaixe_fluxo"] = None
        out = renderizar("encorpado", data, "/tmp/test-encaixe.html")
        html = Path("/tmp/test-encaixe.html").read_text(encoding="utf-8")
        # Componente descontinuado: nenhum bloco .encaixe no HTML final.
        assert 'role="list" aria-label="Onde entra no seu processo"' not in html, (
            "Componente 'Onde entra no seu processo' foi descontinuado "
            "(ago/2026) e não deve aparecer no HTML final."
        )
        assert 'class="encaixe"' not in html, (
            "Bloco .encaixe* não deve aparecer no HTML — descontinuado em ago/2026."
        )
        # Marcador residual não pode vazar.
        assert "[[ENCAIXE_BLOCO" not in html

    def test_encaixe_sem_dados_remove_bloco(self):
        """Sem encaixe_fluxo em nenhuma oportunidade: nenhum mini-diagrama no HTML.

        Componente descontinuado — o teste continua válido porque o
        resultado esperado (ausência do bloco) é o mesmo de antes.
        """
        from scripts.render import renderizar
        data = self._golden_sem_meta()
        out = renderizar("encorpado", data, "/tmp/test-sem-encaixe.html")
        html = Path("/tmp/test-sem-encaixe.html").read_text(encoding="utf-8")
        assert 'role="list" aria-label="Onde entra no seu processo"' not in html
        assert 'class="encaixe"' not in html


# ── UX Oportunidades (ago/2026) ─────────────────────────────────────────

class TestOportunidadesUx:
    """Regras de UX das oportunidades implementadas no template/render:

    1. "O que foi dito" (evidência) aparece ANTES da recomendação.
    2. Opção equivalente ⚖️ é item DENTRO de "Alternativas" (antes de Simples),
       com "Como decidir" — sem bloco separado.
    3. Alternativas de slots null somem do HTML (sem "Custo: None").
    4. Mão na massa: detail-meta mostra Custo, sem Economia (decisão ≠ operação).
    """

    def _load(self):
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        return {k: v for k, v in base.items() if not k.startswith("_")}

    def _render(self, data):
        from scripts.render import renderizar
        renderizar("encorpado", data, "/tmp/test-opp-ux.html")
        return Path("/tmp/test-opp-ux.html").read_text(encoding="utf-8")

    def test_vc_disse_antes_da_recomendacao(self):
        """Em CADA oportunidade, "O que foi dito" vem antes de "→ Recomendação"."""
        import re
        data = self._load()
        # evidencia é opcional no schema — injeta pra garantir o bloco no HTML
        for det in data["detalhamento"]:
            det["evidencia"] = [det["conexao_caso"]]
        html = self._render(data)
        blocos = re.split(r'<div class="opp">', html.split("</style>", 1)[1])
        assert len(blocos) - 1 == len(data["oportunidades"])
        for i, b in enumerate(blocos[1:], 1):
            ev = b.find('ev-label">O que foi dito')
            rec = b.find('opp-rec-label">→ Recomendação')
            assert 0 <= ev < rec, (
                f"Oportunidade {i}: 'O que foi dito' (pos {ev}) deve vir antes da "
                f"recomendação (pos {rec}) — evidência ancora a dor antes da solução."
            )

    def _todos_slots_com_equivalente(self, data):
        """Nulla simples/avancada/fronteira e preenche a equivalente em TODAS
        as oportunidades (schema exige >= 1 alternativa por opp)."""
        for o in data["oportunidades"]:
            o["simples"] = None
            o["avancada"] = None
            o["fronteira"] = None
            o["opcao_equivalente"] = {
                "alternativa": {
                    "descricao": "Ferramenta Eq alternativa com fatos proprios de custo e reputacao no mercado",
                    "custo": "R$ 10/mes",
                    "url": "https://exemplo.com",
                    "tool_nome": "Ferramenta Eq",
                },
                "criterio_decisao": (
                    "Escolham a recomendacao principal se custo zero for prioridade; "
                    "escolham Ferramenta Eq se integracoes avancadas pesarem mais no dia a dia."
                ),
            }

    def test_alt_slots_null_nao_renderizam(self):
        """Slots null (simples/avancada/fronteira) somem — sem Custo: None,
        sem desc vazia, sem link de ferramenta vazia."""
        data = self._load()
        self._todos_slots_com_equivalente(data)
        html = self._render(data)
        assert "Custo: None" not in html, "slot null renderizou 'Custo: None'"
        assert '<span class="opp-alt-desc"></span>' not in html, "desc vazia renderizada"
        assert "saber mais sobre </a>" not in html, "link de ferramenta vazia renderizado"
        assert "Como decidir" in html

    def test_alt_null_preserva_wrapper_e_titulo_das_demais(self):
        """Remover alts de uma opp NÃO pode comer o wrapper 'Alternativas' das
        outras (opcao_equivalente null comia o
        título da seção das demais oportunidades)."""
        data = self._load()
        self._todos_slots_com_equivalente(data)
        html = self._render(data)
        n_opps = len(data["oportunidades"])
        assert html.count('opp-alts-title">Alternativas') == n_opps, (
            f"{html.count('opp-alts-title\">Alternativas')} títulos 'Alternativas' "
            f"para {n_opps} oportunidades — wrapper/título engolido pelo render."
        )
        assert html.count('opp-alt-label">Opção equivalente') == n_opps
        assert "Como decidir" in html

    def test_marca_na_massa_sem_financeiro(self):
        """Mão na massa NÃO exibe custo/economia — o dado financeiro do cliente
        vive numa única fonte: a Oportunidade (decisão) + Impacto financeiro.
        Repetir número financeiro em duas seções é verbosidade/overlap."""
        import re
        data = self._load()
        html = self._render(data)
        assert '<div class="detail-meta">' not in html, (
            "detail-meta (Custo) removido do Mão na massa — custo fica só na Oportunidade."
        )
        # Nenhum card de operação pode ter rótulo de dinheiro/horas
        detalhes = re.split(r'<div class="detail">', html.split("</style>", 1)[1])
        for i, d in enumerate(detalhes[1:], 1):
            segmento = d[:d.find("detail-links")] if "detail-links" in d else d
            assert "Custo:" not in segmento, f"Card {i} do Mão na massa exibe Custo:"
            assert "Economia:" not in segmento, f"Card {i} do Mão na massa exibe Economia:"

    def test_impacto_sem_jargao_de_metodologia(self):
        """O Impacto financeiro não usa jargão ('fator de adoção', etc.) —
        a matemática deve ser transparente e fechar, e a explicação do
        conservadorismo em linguagem simples."""
        import json
        import re
        from scripts.render import renderizar
        path = SKILL_DIR / "tests" / "golden" / "fixtures" / "encorpado-exemplo.json"
        if not path.exists():
            pytest.skip(f"Fixture não encontrado em {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        # Re-valida via schema (defesa em profundidade)
        from schemas.report_encorpado import ReportEncorpado
        ReportEncorpado(**data)
        # Renderiza e checa o report inteiro
        out = renderizar("encorpado", data, "/tmp/test-impacto-jargao.html")
        html = Path("/tmp/test-impacto-jargao.html").read_text(encoding="utf-8")
        JAROES = ["fator de adocao", "fator adocao", "fator realista", "taxa de adocao"]
        for j in JAROES:
            assert j not in html.lower(), (
                f"Report renderizado contém jargão '{j}' — a matemática e o "
                f"conservadorismo devem ser apresentados em linguagem simples."
            )
        # A conta fecha: horas × valor × semanas = faixa do ROI
        m = re.search(r"Base do cálculo:</b>(.*?)<br>", html, re.DOTALL)
        assert m, "Seção Base do cálculo não encontrada"
        base = m.group(1)
        assert "curva de aprendizado" in base, "base_calculo não explica a curva de aprendizado em linguagem simples"


# ── check-render-sync ──────────────────────────────────────────────────

class TestCheckRenderSync:
    @pytest.fixture(autouse=True)
    def _module(self):
        self.mod = _load("check-render-sync")

    def test_marker_map_paths_existem_no_schema(self):
        """Cada path em MARKER_MAP_* deve existir no schema correspondente."""
        from schemas.report_sutil import ReportSutil, MARKER_MAP_SUTIL
        from schemas.report_encorpado import ReportEncorpado, MARKER_MAP_ENCORPADO
        for marker, path in MARKER_MAP_SUTIL.items():
            if not path:
                continue
            assert self.mod._field_exists(ReportSutil, path), \
                f"MARKER_MAP_SUTIL.{marker} = '{path}' não existe em ReportSutil"
        for marker, path in MARKER_MAP_ENCORPADO.items():
            if not path:
                continue
            assert self.mod._field_exists(ReportEncorpado, path), \
                f"MARKER_MAP_ENCORPADO.{marker} = '{path}' não existe em ReportEncorpado"

    def test_block_patterns_extraidos_corretamente(self):
        """BLOCK_MAP patterns removem _{i} corretamente."""
        from schemas.report_encorpado import BLOCK_MAP_ENCORPADO
        patterns = self.mod._block_patterns(BLOCK_MAP_ENCORPADO)
        assert "OPP_NUM" in patterns
        assert "SIMPLES_CUSTO" in patterns
        assert "ROTINA_PASSOS" in patterns
        assert "OPP_NUM_{i}" not in patterns

    def test_extract_template_markers_basico(self, tmp_path):
        template = tmp_path / "test.html"
        template.write_text(
            "<html><body>[[DATA]] e [[NOME]] e [[OUTRO]].</body></html>",
            encoding="utf-8",
        )
        markers = self.mod._extract_template_markers(template)
        assert markers == {"DATA", "NOME", "OUTRO"}


# ── config.yaml: fonte única da base salarial ───────────────────────────

class TestConfigBaseSalarial:
    """Base salarial do cálculo de ROI deve vir SÓ do config.yaml.

    Razão histórica: o fallback era salário mínimo hardcoded (R$ 1.518/mês ≈
    R$ 8,60/h) em passo-4-roi.md e CORE/00-workflow.md. Mudou para R$ 5.000/mês
    (≈ R$ 28,40/h, 176h/mês) e passou a viver em references/config.yaml como
    fonte única da verdade. Estes testes impedem: (a) drift do valor em si,
    (b) regressão ao salário mínimo hardcoded, (c) referência que não aponte
    para o config.
    """

    CONFIG = SKILL_DIR / "references" / "config.yaml"

    @pytest.fixture(autouse=True)
    def _config(self):
        with open(self.CONFIG, encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f)

    def test_calculo_roi_presente_no_config(self):
        assert "calculo_roi" in self.cfg, (
            "config.yaml deveria ter a seção 'calculo_roi' — fonte única da "
            "base salarial do fallback de ROI"
        )

    def test_base_salarial_5000(self):
        assert self.cfg["calculo_roi"]["salario_base_mensal"] == 5000, (
            "salario_base_mensal deveria ser 5000 (mudou do salário mínimo)"
        )

    def test_valor_hora_fallback_derivado(self):
        cr = self.cfg["calculo_roi"]
        derivado = cr["salario_base_mensal"] / cr["horas_trabalho_mes"]  # 28,409...
        # Aceita arredondamento para baixo (conservador) ou round() padrão.
        assert cr["valor_hora_fallback"] == pytest.approx(derivado, abs=0.05), (
            f"valor_hora_fallback ({cr['valor_hora_fallback']}) deveria ser ≈ "
            f"salario_base_mensal ÷ horas_trabalho_mes ({derivado:.2f})"
        )

    def test_referencias_nao_hardcodam_salario_minimo(self):
        """passo-4-roi.md e CORE/00-workflow.md não podem voltar a hardcodar 1.518/8,60."""
        for rel in ["references/passo-4-roi.md", "references/CORE/00-workflow.md"]:
            texto = (SKILL_DIR / rel).read_text(encoding="utf-8")
            assert "1.518" not in texto, (
                f"{rel} voltou a hardcodar o salário mínimo (1.518) — "
                "use references/config.yaml → calculo_roi"
            )
            assert "8,60" not in texto, (
                f"{rel} voltou a hardcodar o valor/hora antigo (R$ 8,60) — "
                "use references/config.yaml → calculo_roi"
            )

    def test_referencias_apontam_para_config(self):
        """As referências devem citar config.yaml + calculo_roi (não valor solto)."""
        for rel in ["references/passo-4-roi.md", "references/CORE/00-workflow.md"]:
            texto = (SKILL_DIR / rel).read_text(encoding="utf-8")
            assert "config.yaml" in texto, f"{rel} não referencia config.yaml"
            assert "calculo_roi" in texto, f"{rel} não referencia a chave calculo_roi"


# ── UX round 2: sem setup, alternativas diferenciadas, encaixe anti-dup, payback ──

class TestUxRound2:
    """Regras da rodada 2 de UX implementadas no schema/render:

    1. A skill NUNCA estima tempo de setup (schema não aceita campos setup/rotina_tempo).
    2. Alternativas DEVEM diferenciar da recomendação (validator anti-repetição).
    3. Encaixe não pode se repetir entre oportunidades (validator anti-dup).
    4. Payback calculado do config.yaml (fonte única do preço) ÷ ROI, nunca da LLM.
    5. 'Free' vira 'Grátis' no texto renderizado (pt-br).
    """

    def test_setup_fields_rejeitados(self):
        """Campos setup/rotina_tempo não existem mais no schema (extra=forbid)."""
        from schemas.report_encorpado import (
            Alternativa, FerramentaDetalhe, Oportunidade,
        )
        for model in (Alternativa, FerramentaDetalhe, Oportunidade):
            fields = model.model_fields
            assert "setup" not in fields, f"{model.__name__} ainda tem campo 'setup'"
        assert "rotina_tempo" not in FerramentaDetalhe.model_fields

    def test_alternativa_que_repete_recomendacao_falha(self):
        """Alternativa com mesmo tool e vocabulário da recomendação é rejeitada."""
        from schemas.report_encorpado import Oportunidade
        import pytest as _pytest
        with _pytest.raises(Exception, match="apenas REPETE a recomendação"):
            Oportunidade(
                num=1,
                dor="Você quer organizar clientes sem complicar",
                solucao="Usar Airtable Free com view Kanban e template de CRM para pet shop",
                ferramenta="Airtable", custo="Free", economia="R$ 300/mês",
                economia_evidencia="benchmark: negocios similares (fonte: web 2026) economizam R$ 300/mes com CRM simples",
                simples={"descricao": "Use Google Sheets com colunas coloridas",
                         "custo": "Free", "url": "https://sheets.google.com",
                         "tool_nome": "Google Sheets"},
                avancada={"descricao": "Use Airtable Free com view Kanban e formulários",
                          "custo": "Free", "url": "https://airtable.com", "tool_nome": "Airtable"},
                fronteira={"descricao": "Use Baserow auto-hospedado em VPS",
                           "custo": "R$ 50/mês", "url": "https://baserow.io", "tool_nome": "Baserow"},
            )

    def test_alternativa_diferente_passa(self):
        """Alternativa com tool diferente OU custo diferente (upgrade) é válida."""
        from schemas.report_encorpado import Oportunidade
        opp = Oportunidade(
            num=1,
            dor="Você quer organizar clientes sem complicar",
            solucao="Usar Airtable Free com template de CRM para pet shop",
            ferramenta="Airtable", custo="Free", economia="R$ 300/mês",
            economia_evidencia="benchmark: negocios similares (fonte: web 2026) economizam R$ 300/mes com CRM simples",
            simples={"descricao": "Use Google Sheets com colunas coloridas",
                     "custo": "Free", "url": "https://sheets.google.com",
                     "tool_nome": "Google Sheets"},
            avancada={"descricao": "Use Airtable Pro com automações e múltiplos usuários",
                      "custo": "US$ 20/mês", "url": "https://airtable.com", "tool_nome": "Airtable"},
            fronteira={"descricao": "Use Baserow auto-hospedado em VPS",
                       "custo": "R$ 50/mês", "url": "https://baserow.io", "tool_nome": "Baserow"},
        )
        assert opp.avancada.tool_nome == "Airtable"

    def test_encaixe_duplicado_falha(self):
        """Duas oportunidades com o MESMO encaixe são rejeitadas."""
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        import pytest as _pytest
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["fluxo_atual"] = [
            {"titulo": "Você anota o pedido num caderno", "tipo": "confirmado"},
            {"titulo": "Você repassa pro fornecedor", "tipo": "confirmado"},
            {"titulo": "Você confere a entrega na sexta", "tipo": "confirmado"},
        ]
        for o in data["oportunidades"]:
            o["encaixe_fluxo"] = {"antes": "anota o pedido", "depois": "confere a entrega"}
        with _pytest.raises(Exception, match="encaixe_fluxo duplicado"):
            ReportEncorpado(**data)

    def test_payback_calculado_do_config(self):
        """Payback = preço do config.yaml (fonte única) ÷ ROI, renderizado em meses."""
        import scripts.render as _render
        from scripts.render import gerar_payback
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["impacto"]["roi_liquido"] = "R$ 300–500/mês"
        report = ReportEncorpado(**data)
        # Matemática preservada via config simulado com preço pago:
        # preço 897 ÷ ROI 500 = ~2 meses (mín), ÷ 300 = ~3 meses (máx)
        _orig = _render._carregar_config_yaml
        _render._carregar_config_yaml = lambda: {"servicos": {"estruturado": {"preco": 897}}}
        try:
            pb = gerar_payback("encorpado", report.model_dump())
        finally:
            _render._carregar_config_yaml = _orig
        assert "meses" in pb, f"payback deveria estar em meses: {pb!r}"
        assert "2" in pb and "3" in pb, f"payback deveria ser ~2 a 3 meses: {pb!r}"

    def test_payback_gratuito_sem_secao(self):
        """Encorpado gratuito (preco 0 no config.yaml) → sem seção de payback."""
        from scripts.render import gerar_payback
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["impacto"]["roi_liquido"] = "R$ 300–500/mês"
        report = ReportEncorpado(**data)
        pb = gerar_payback("encorpado", report.model_dump())
        assert pb == "", f"Encorpado gratuito não deveria exibir payback: {pb!r}"

    def test_free_vira_gratis_no_render(self):
        """'Free' como custo renderiza como 'Grátis' (pt-br)."""
        from scripts.render import _custo_pt_br
        assert _custo_pt_br("Free") == "Grátis"
        assert _custo_pt_br("free") == "Grátis"
        assert _custo_pt_br("R$ 50/mês") == "R$ 50/mês"
        assert _custo_pt_br("US$ 20/mês") == "US$ 20/mês"

    def test_tempo_configuracao_em_prosa_falha(self):
        """Prosa com tempo de configuração é rejeitada (nunca estime setup).

        Alvo: 'configura em 1 dia', 'leva 2 horas', 'setup em 30 min'.
        NÃO deve pegar economia de tempo/ROI ('economiza 3h/semana').
        """
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        import pytest as _pytest

        # setup time na descrição de alternativa
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["avancada"]["descricao"] = \
            "Use Baserow — configura em 1 dia e centraliza tudo"
        with _pytest.raises(Exception, match="Tempo de configuração"):
            ReportEncorpado(**data)

        # 'leva X' na conexão com o caso
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["detalhamento"][0]["conexao_caso"] = \
            "Você quer automatizar e-mails. Isso leva 2 horas para montar."
        with _pytest.raises(Exception, match="Tempo de configuração"):
            ReportEncorpado(**data)

    def test_tempo_roi_em_prosa_permitido(self):
        """Economia de tempo (ROI) é legítima e não é barrada pelo guardrail."""
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["solucao"] = \
            "Usar Custom GPT que economiza 3h por semana na triagem de e-mails"
        r = ReportEncorpado(**data)
        assert r.oportunidades[0].solucao

    def test_anglicismo_em_prosa_falha(self):
        """Prosa com anglicismo é rejeitada (self-host → auto-hospedagem, Free → Grátis).

        Cobre deterministicamente a regra do SKILL.md sem precisar de fixture de
        regressão via LLM: o validator prosa_sem_anglicismos rejeita no schema.
        """
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        import pytest as _pytest

        # 'self-host' na prosa (descrição de alternativa)
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["avancada"]["descricao"] = \
            "Rode o Baserow self-host no seu VPS e centralize tudo"
        with _pytest.raises(Exception, match="Anglicismo"):
            ReportEncorpado(**data)

        # 'scheduling' na prosa (deve ser 'agendamento')
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["solucao"] = \
            "Ativar o scheduling automático no Google Agenda"
        with _pytest.raises(Exception, match="Anglicismo"):
            ReportEncorpado(**data)

        # 'database' na prosa (deve ser 'banco de dados')
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["solucao"] = \
            "Criar uma database no Notion com os campos de matrícula"
        with _pytest.raises(Exception, match="Anglicismo"):
            ReportEncorpado(**data)

        # 'open source' é termo de uso corrente no pt-br — PERMITIDO
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["solucao"] = \
            "Usar uma ferramenta open source auto-hospedada no seu VPS"
        r = ReportEncorpado(**data)
        assert r.oportunidades[0].solucao

        # 'relational database' na prosa
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["solucao"] = \
            "Migrar para um relational database completo com controle total"
        with _pytest.raises(Exception, match="Anglicismo"):
            ReportEncorpado(**data)

        # pt-br correto passa: auto-hospedagem (e 'Free' não é anglicismo de
        # prosa — o render converte custo Free→Grátis, testado à parte)
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["solucao"] = \
            "Usar o plano Grátis do Notion; auto-hospedagem fica para depois"
        r = ReportEncorpado(**data)
        assert r.oportunidades[0].solucao

    def test_criterio_autosservico_sem_tempo(self):
        """Critério de web-discovery não usa tempo como proxy.

        'Intuitiva: testa o core em ≤10 min' virou 'Autosserviço' — determina
        a NATUREZA do fluxo (point-and-click, sem código/config), não o tempo.
        """
        priorizacao = (SKILL_DIR / "references" / "CORE" / "03-priorizacao.md").read_text(encoding="utf-8")
        assert "Autosserviço" in priorizacao, "critério #2 deveria ser Autosserviço"
        assert "≤10 min" not in priorizacao, "critério #2 não pode usar tempo"
        workflow = (SKILL_DIR / "references" / "CORE" / "00-workflow.md").read_text(encoding="utf-8")
        assert "autosserviço" in workflow.lower()

    def test_hierarquia_prefere_form_nativo_do_que_ja_usa(self):
        """Fix UX: formulário de ingresso deve priorizar o ecossistema do cliente
        (Notion Forms se já usa Notion) antes de ferramenta nova (Tally).

        Regressão conhecida: um relatório indicou Tally quando o
        cliente já usava Notion para o carômetro — o catálogo já mandava
        'prefira Notion Forms', mas a hierarquia 1a não listava Notion.
        """
        priorizacao = (SKILL_DIR / "references" / "CORE" / "03-priorizacao.md").read_text(encoding="utf-8")
        assert "Notion Forms" in priorizacao, "hierarquia 1a deveria citar Notion Forms"
        assert "antes de tally" in priorizacao.lower(), "Notion Forms deve vir antes de Tally"

    def test_roi_trata_estimativa_como_chute(self):
        """Fix UX: o cálculo de ROI deve tratar a estimativa inicial da LLM como
        chute e pesquisar faixa realista na web (nunca assumir de cabeça)."""
        workflow = (SKILL_DIR / "references" / "CORE" / "00-workflow.md").read_text(encoding="utf-8")
        assert "CHUTE" in workflow, "Passo 4 deveria dizer que a estimativa é chute"
        assert "ponta BAIXA" in workflow or "ponta baixa" in workflow, "usar ponta baixa da faixa"
        roi = (SKILL_DIR / "references" / "calculo-roi.md").read_text(encoding="utf-8")
        assert "chute" in roi.lower(), "calculo-roi deveria marcar a estimativa como chute"

    def test_citacao_descarta_transcricao_ruim(self):
        """Fix UX: citação com erro óbvio de transcrição deve ser DESCARTADA
        (não colar 'essa lei de impede aí' no relatório)."""
        metodo = (SKILL_DIR / "references" / "metodologia.md").read_text(encoding="utf-8")
        assert "DESCARTE fala com erro óbvio de transcrição" in metodo, \
            "metodologia deveria mandar descartar transcrição ruim"
        assert "leia o trecho em voz alta mental" in metodo

    def test_terceira_pessoa_em_campos_novos_falha(self):
        """3ª pessoa é rejeitada pelo schema nos campos que o walker de prosa
        agora cobre (antes só a regex fraca do run-golden-reais pegava, e só
        'ele deve/pode/tem').

        Campos novos no walker: Oportunidade.dor, Alternativa.descricao,
        FerramentaDetalhe.dica_rapida/rotina_passos/toque_humano, DiaAcao.tarefa,
        EncaixeFluxo.antes/depois, fluxo_atual.titulo/detalhe, bonus.tipo_experimento.
        """
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        import pytest as _pytest

        # Oportunidade.dor
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["dor"] = "O cliente demora 2 dias para responder"
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        # Alternativa.descricao (era coberto pela regex, agora pelo schema)
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["simples"]["descricao"] = \
            "Use o Sheets — ele já vem no seu Google"
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        # detalhamento.dica_rapida
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["detalhamento"][0]["dica_rapida"] = \
            "Crie um prompt salvo e duplique para cada cliente — ela usa em 1 toque"
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        # dias[].tarefa
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["dias"][0]["tarefa"] = \
            "Configurar o CRM com o cadastro do cliente dele"
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        # bonus.tipo_experimento
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["bonus_processo"]["tipo_experimento"] = \
            "Processo estruturado de call com o cliente dela"
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

    def test_terceira_pessoa_em_fluxo_e_encaixe_falha(self):
        """fluxo_atual.titulo/detalhe e EncaixeFluxo.antes/depois também são
        validados como 2ª pessoa (renderizam no corpo do relatório)."""
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        import pytest as _pytest

        # fluxo_atual.titulo
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["fluxo_atual"] = [
            {"titulo": "O cliente pede pelo WhatsApp", "tipo": "confirmado"},
            {"titulo": "Você anota no caderno", "tipo": "confirmado"},
        ]
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        # fluxo_atual.detalhe (tipo lacuna exige detalhe; lacuna no MEIO
        # do fluxo — posição 0 é bloqueada pelo validator de lacuna)
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["fluxo_atual"] = [
            {"titulo": "Você recebe o pedido", "tipo": "confirmado"},
            {"titulo": "Você anota no caderno", "tipo": "lacuna",
             "detalhe": "O cliente não disse como organiza os pedidos depois"},
            {"titulo": "Você confere o pedido no fim do dia", "tipo": "confirmado"},
        ]
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        # EncaixeFluxo.antes (referencia etapa real do fluxo; o walker pega o tom)
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["fluxo_atual"] = [
            {"titulo": "O cliente pede pelo WhatsApp", "tipo": "confirmado"},
            {"titulo": "Você anota no caderno", "tipo": "confirmado"},
        ]
        data["oportunidades"][0]["encaixe_fluxo"] = \
            {"antes": "O cliente pede pelo WhatsApp", "depois": "Você anota no caderno"}
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

    def test_terceira_pessoa_em_passos_e_movimentos_falha(self):
        """PassoAcao.descricao e MovimentoMaior.como — DUAS camadas redundantes.

        Camada 1: validator da própria classe (`PassoAcao.descricao`,
        `MovimentoMaior.como`) — exercitada ISOLADA abaixo.
        Camada 2: `ReportEncorpado._campos_prosa()`, que também lista
        `passos_seguintes[].descricao` e `depois[].como`.

        Medido por hand-mutation (não é suposição):
          - desligar só a camada 1 → o teste FALHA (asserts isolados).
          - desligar só a camada 2 → o teste PASSA: a camada 1 já rejeita.
          - desligar as duas → `ReportEncorpado` ACEITA os dois payloads.

        Ou seja: os asserts no nível do relatório caem se QUALQUER uma das
        camadas estiver viva — são redundância deliberada, não duas provas
        independentes. Só os asserts isolados provam a camada 1; a camada 2
        tem red-proof próprio em `test_terceira_pessoa_em_campos_novos_falha`
        (campos como `dias[].tarefa`, que nenhum validator de classe cobre).

        Regra: `regressao-3a-pessoa` (o card declara os dois campos).
        """
        from schemas.report_encorpado import MovimentoMaior, PassoAcao, ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy
        import pytest as _pytest

        # ── Camada 1: validator da classe, isolado ──────────────────────
        with _pytest.raises(Exception, match="terceira pessoa"):
            PassoAcao(
                titulo="Validar leads",
                descricao="Filtre os leads que o cliente manda todo dia no WhatsApp.",
            )
        with _pytest.raises(Exception, match="terceira pessoa"):
            MovimentoMaior(
                titulo="Mover pra HubSpot",
                como="Se o volume crescer, migre o CRM que o cliente já conhece.",
                ferramenta_html="HubSpot",
            )

        # ── Camada 2: walker de prosa do relatório ──────────────────────
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["passos_seguintes"][0] = {
            "titulo": "Validar leads",
            "descricao": "Filtre os leads que o cliente manda todo dia no WhatsApp.",
        }
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

        data = _copy.deepcopy(ENCORPADO_BASE)
        data["depois"][0] = {
            "titulo": "Mover pra HubSpot",
            "como": "Se o volume crescer, migre o CRM que o cliente já conhece.",
            "ferramenta_html": "HubSpot",
        }
        with _pytest.raises(Exception, match="terceira pessoa"):
            ReportEncorpado(**data)

    def test_citacao_literal_pode_ter_terceira_pessoa(self):
        """Citações LITERAIS do transcript (evidencia) podem conter 3ª pessoa
        — são fala do cliente, não prosa do relatório. O walker de prosa NÃO
        as valida (era um falso positivo da regex antiga do run-golden-reais,
        que varria o JSON inteiro).
        """
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy

        data = _copy.deepcopy(ENCORPADO_BASE)
        data["detalhamento"][0]["evidencia"] = [
            "Eu passo a tarde inteira respondendo cliente, o cliente demora 2 dias."
        ]
        r = ReportEncorpado(**data)
        assert r.detalhamento[0].evidencia

    def test_skill_proibe_corrigir_citacoes(self):
        """Anti-regressão do prompt: a SKILL deve proibir CORRIGIR citações —
        corrigir é inventar, e LLM inventa bem. A regra de 'limpar artefatos'
        foi removida porque contradizia o validador de substring literal."""
        sk = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        assert "NUNCA \"limpe\", \"corrija\" ou \"conserte\"" in sk, \
            "regra anti-correção de citações deve existir na SKILL"
        assert "Citações com artefato de transcrição (limpe antes de citar)" not in sk, \
            "regra antiga de 'limpar' citações deve ter sido removida (contradizia o validador)"
        assert "OUTRO trecho limpo do mesmo fio" in sk, \
            "regra de 'escolher outro trecho ou omitir' deve existir"

    def test_rotulo_amigavel_cobre_todo_enum(self):
        """Todo TipoFerramenta do schema tem rótulo amigável EXPLÍCITO no
        render — nunca depende do fallback silencioso (get(tipo, tipo)).
        'Site' caiu em fallback até a auditoria; o fallback mascara tag nova
        não mapeada (ex.: 'E-commerce' ficaria invisível como badge)."""
        from schemas.report_encorpado import TipoFerramenta
        from scripts.render import TIPO_ROTULO_AMIGAVEL
        faltantes = [e.value for e in TipoFerramenta if e.value not in TIPO_ROTULO_AMIGAVEL]
        assert not faltantes, \
            f"TipoFerramenta sem rótulo amigável explícito: {faltantes}. " \
            f"Adicione em TIPO_ROTULO_AMIGAVEL (scripts/render.py)."
        # Valor do mapa deve ser não-vazio (badge nunca vazio)
        vazios = [k for k, v in TIPO_ROTULO_AMIGAVEL.items() if not v]
        assert not vazios, f"rótulo vazio para: {vazios}"

    def test_runner_golden_nao_tem_mais_regex_fraca(self):
        """A regex fraca de 3ª pessoa foi removida do run-golden-cenarios.py — o
        tom agora é validado exclusivamente pelo schema (walker de prosa)."""
        src = (SKILL_DIR / "tests" / "run-golden-cenarios.py").read_text(encoding="utf-8")
        assert "PADROES_3PESSOA" not in src, "regex fraca deve ter sido removida"
        # O runner não pode mais ter a lista de padrões como CÓDIGO executável
        # (a menção no docstring é apenas histórico).
        assert 're.search(pattern' not in src.replace(" ", ""), "runner não pode mais aplicar regex de 3ª pessoa"

    def test_mapa_de_dores_e_obrigatorio_no_schema(self):
        """Anti-regressão: a LLM esquecia dores do transcript
        (ex.: presença nos encontros) porque não havia passo exaustivo. O campo
        `dores_mapeadas` (obrigatório) + Passo 1.1 forçam mapear TODAS as dores
        antes de selecionar oportunidades."""
        from schemas.report_encorpado import ReportEncorpado
        import pytest as _pytest
        # Sem dores_mapeadas → rejeita
        data = {
            "titulo_curto": "Teste", "cliente_nome": "Cliente", "data": "agosto/2026",
            "tipo_negocio": "Consultoria", "foco_principal": "Reduzir overhead",
            "dor_principal": "Você perde tempo em tarefas manuais e não tem controle.",
            "resultado_esperado": "Você quer organizar o processo com menos esforço.",
            "faixa_horas_semana": "4–7 h", "citacao_dor": "Eu perco horas por dia.",
        }
        with _pytest.raises(Exception) as exc:
            ReportEncorpado(**data)
        assert "dores_mapeadas" in str(exc.value)

        # Instrução do Passo 1.1 deve existir no workflow
        wf = (SKILL_DIR / "references" / "CORE" / "00-workflow.md").read_text(encoding="utf-8")
        assert "1.1 — Mapa de dores EXAUSTIVO" in wf, \
            "Passo 1.1 (mapa exaustivo de dores) deve existir no workflow"
        assert "dores_mapeadas" in wf, \
            "workflow deve referenciar o campo dores_mapeadas"

    def test_evidencias_dos_goldens_sao_literal_do_transcript(self):
        """TODA evidência de QUALQUER report de exemplo (tests/golden/)
        deve ser substring LITERAL do transcript correspondente.

        Regra: citação nunca é corrigida/reescrita (corrigir = inventar). Se o
        trecho tem erro de transcrição, a skill deve escolher outro trecho ou
        omitir. Este teste é AGNÓSTICO: roda para qualquer par
        transcript-*.md + expected-*.json nos diretórios de exemplo do repo
        (tests/golden/cenarios/ e tests/golden/fixtures/)."""
        import json as _json
        from pathlib import Path as _P
        golden = _P(__file__).resolve().parent.parent / "tests" / "golden"
        pares = list(golden.glob("reais/transcript-*.md")) + \
                list(golden.glob("fixtures/transcript-*.md"))
        assert pares, "nenhum par transcript-*.md encontrado nos exemplos"
        nao_literais = []
        para_cada = 0
        for tp in pares:
            jf = golden / tp.parent.name / (
                tp.name.replace("transcript-", "expected-").replace(".md", ".json")
            )
            if not jf.exists():
                continue
            corpo = tp.read_text(encoding="utf-8")
            dados = _json.loads(jf.read_text(encoding="utf-8"))
            for det in dados.get("detalhamento", []):
                for ev in (det.get("evidencia") or []):
                    para_cada += 1
                    if ev.strip() not in corpo:
                        nao_literais.append((jf.name, det.get("num"), ev[:60]))
        assert para_cada > 0, "nenhuma evidência encontrada nos reports de exemplo para validar"
        assert not nao_literais, \
            f"evidências NÃO são substring literal do transcript: {nao_literais}"

class TestSolucaoSemDuplicacao:
    """Task #2 — 'com [tool]' após solucao não duplica quando a solução já cita.

    Nota: solucao='Configure o WhatsApp Business com
    Respostas Rapidas...' + template hardcoded ' com <b>[[FERRAMENTA]]</b>' →
    '...com <b>WhatsApp Business</b>' redundante no relatório final.
    """

    def test_solucao_ja_cita_ferramenta_nao_duplica(self):
        """Ferramenta já citada na solução → sem sufixo ' com <b>X</b>'."""
        from scripts.render import _solucao_com_ferramenta
        out = _solucao_com_ferramenta(
            "Configure o WhatsApp Business com Respostas Rapidas",
            "WhatsApp Business",
            "com",
        )
        assert "com <b>WhatsApp Business</b>" not in out
        assert "WhatsApp Business" in out
        assert out.endswith("Respostas Rapidas")

    def test_solucao_sem_ferramenta_adiciona(self):
        """Solução que não cita a ferramenta ganha ' com <b>X</b>'."""
        from scripts.render import _solucao_com_ferramenta
        out = _solucao_com_ferramenta(
            "Automatize o acolhimento de alunos",
            "WhatsApp Business",
            "com",
        )
        assert out == "Automatize o acolhimento de alunos com <b>WhatsApp Business</b>"

    def test_solucao_sem_ferramenta_adiciona_com_link(self):
        """Quando há URL, o nome da ferramenta vira link clicável (requisito UX)."""
        from scripts.render import _solucao_com_ferramenta
        out = _solucao_com_ferramenta(
            "Automatize o acolhimento de alunos",
            "WhatsApp Business",
            "com",
            url="https://whatsapp.com/business",
        )
        assert 'href="https://whatsapp.com/business"' in out
        assert "<b><a" in out
        assert "com <b>WhatsApp Business</b>" not in out

    def test_solucao_sutil_ja_cita_nao_duplica(self):
        """Sutil: ferramenta já citada → sem 'usando <b>X</b>' redundante."""
        from scripts.render import _solucao_com_ferramenta
        out = _solucao_com_ferramenta(
            "Use Catálogo do WhatsApp Business com produtos pré-cadastrados",
            "WhatsApp Business",
            "usando",
        )
        assert "usando <b>WhatsApp Business</b>" not in out
        assert out.endswith("pré-cadastrados.")

    def test_solucao_sutil_sem_ferramenta_adiciona(self):
        """Sutil: solução sem ferramenta ganha 'usando <b>X</b>.' com ponto."""
        from scripts.render import _solucao_com_ferramenta
        out = _solucao_com_ferramenta(
            "Filtros automáticos separam cada tipo de email em caixas",
            "Gmail",
            "usando",
        )
        assert out == "Filtros automáticos separam cada tipo de email em caixas usando <b>Gmail</b>."

    def test_render_encorpado_sem_duplicacao_html(self):
        """Render completo: opp-sol não tem ' com <b>X</b>' duplicado quando
        a solucao do JSON já cita a ferramenta."""
        from scripts.render import renderizar
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        # Solucao cita a ferramenta — template não pode repetir
        data["oportunidades"][0]["solucao"] = \
            "Usar Airtable Free com view Kanban e template de CRM para pet shop"
        out = renderizar("encorpado", data, "/tmp/test-t2-dedup.html")
        html = Path("/tmp/test-t2-dedup.html").read_text(encoding="utf-8")
        assert "pet shop com <b>Airtable</b>" not in html
        assert "Usar Airtable Free com view Kanban" in html

    def test_render_detail_nome_ferramenta_linkado(self):
        """Mão na massa: o nome da ferramenta vira link para o primeiro link
        verificado (requisito UX)."""
        from scripts.render import renderizar
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        data["detalhamento"][0]["nome"] = "Airtable"
        data["detalhamento"][0]["links"] = ["https://airtable.com"]
        out = renderizar("encorpado", data, "/tmp/test-t2-link.html")
        html = Path("/tmp/test-t2-link.html").read_text(encoding="utf-8")
        assert '<a href="https://airtable.com"' in html
        assert 'class="detail-tname">' in html

    def test_render_mes_ano_dinamico(self):
        """O rodapé de verificação usa o mês/ano ATUAL, nunca hardcoded
        ('Preços verificados em julho/2026' fixo era bug real)."""
        from scripts.render import renderizar, _mes_ano_atual_pt_br
        import json as _json
        base = _json.loads(
            (Path(__file__).resolve().parent.parent / "tests" / "golden" / "cenarios"
             / "expected-iniciante-selfhost.json").read_text(encoding="utf-8")
        )
        data = {k: v for k, v in base.items() if not k.startswith("_")}
        # Remove o mês/ano do JSON para testar o fallback dinâmico
        for det in data["detalhamento"]:
            det["mes_ano_verificacao"] = ""
        out = renderizar("encorpado", data, "/tmp/test-t2-mes.html")
        html = Path("/tmp/test-t2-mes.html").read_text(encoding="utf-8")
        atual = _mes_ano_atual_pt_br()
        # Rodapé de verificação usa o mês/ano atual
        assert f"verificados na web em {atual}" in html
        assert "verificados na web em julho/2026" not in html
        assert "[[MES_ANO_ATUAL]]" not in html
        # Detail-links usa o mês/ano atual quando o JSON não informou
        assert f"Links ({atual})" in html


class TestUpsellMode:
    @pytest.fixture(autouse=True)
    def import_path(self, monkeypatch):
        monkeypatch.syspath_prepend(str(SKILL_DIR))

    def _base(self):
        fixture = SKILL_DIR / "tests/golden/fixtures/encorpado-exemplo.json"
        return {key: value for key, value in json.loads(fixture.read_text()).items()
                if key != "upsell_mode"}

    def _render(self, data, out):
        from scripts.render import renderizar
        renderizar("encorpado", data, out)
        return Path(out).read_text(encoding="utf-8")

    @staticmethod
    def _concierge_presente(html):
        return '<section data-upsell="concierge">' in html

    @staticmethod
    def _projeto_presente(html):
        return '<section data-upsell="projeto">' in html

    def test_nenhuma_omite_os_dois_convites(self, tmp_path):
        data = self._base()
        data["upsell_mode"] = "nenhuma"
        html = self._render(data, str(tmp_path / "u1.html"))
        assert not self._concierge_presente(html), "upsell_mode=nenhuma renderizou convite Concierge"
        assert not self._projeto_presente(html), "upsell_mode=nenhuma renderizou convite Projeto"

    def test_concierge_mostra_somente_concierge(self, tmp_path):
        data = self._base()
        data["upsell_mode"] = "concierge"
        html = self._render(data, str(tmp_path / "u2.html"))
        assert self._concierge_presente(html), "upsell_mode=concierge não renderizou convite Concierge"
        assert not self._projeto_presente(html), "upsell_mode=concierge renderizou convite Projeto"

    def test_projeto_mostra_somente_projeto(self, tmp_path):
        data = self._base()
        data["upsell_mode"] = "projeto"
        html = self._render(data, str(tmp_path / "u3.html"))
        assert self._projeto_presente(html), "upsell_mode=projeto não renderizou convite Projeto"
        assert not self._concierge_presente(html), "upsell_mode=projeto renderizou convite Concierge"

    def test_ambos_mostra_os_dois_distintos(self, tmp_path):
        data = self._base()
        data["upsell_mode"] = "ambos"
        html = self._render(data, str(tmp_path / "u4.html"))
        assert self._concierge_presente(html), "upsell_mode=ambos não renderizou convite Concierge"
        assert self._projeto_presente(html), "upsell_mode=ambos não renderizou convite Projeto"

    @pytest.mark.parametrize("mode", [None, "gratis", "", True])
    def test_invalid_mode_rejected(self, mode):
        from pydantic import ValidationError
        from schemas.report_encorpado import ReportEncorpado
        data = self._base()
        data["upsell_mode"] = mode
        with pytest.raises(ValidationError, match="upsell_mode"):
            ReportEncorpado(**data)

    def test_missing_mode_defaults_to_no_offer(self, tmp_path):
        from schemas.report_encorpado import ReportEncorpado
        data = self._base()
        assert ReportEncorpado(**data).model_dump()["upsell_mode"] == "nenhuma"
        html = self._render(data, str(tmp_path / "missing.html"))
        assert not self._concierge_presente(html), "Campo ausente exibiu Concierge"
        assert not self._projeto_presente(html), "Campo ausente exibiu Projeto"

    def test_default_nenhuma_preserva_diagnostico(self, tmp_path):
        data = self._base()
        data["upsell_mode"] = "nenhuma"
        html_sem = self._render(data, str(tmp_path / "u5a.html"))
        data["upsell_mode"] = "ambos"
        html_com = self._render(data, str(tmp_path / "u5b.html"))
        import re as _re
        _strip = lambda h: _re.sub(r'<section data-upsell=.*?</section>', '', h, flags=_re.DOTALL)
        assert _strip(html_sem) == _strip(html_com), \
            "upsell_mode alterou conteúdo além das seções de convite de serviço"

    def test_sutil_nao_tem_secoes_upsell(self):
        template = (Path(__file__).resolve().parent.parent / "assets"
                    / "report-gratuito.html").read_text(encoding="utf-8")
        assert 'data-upsell' not in template, \
            "template Sutil não deve ter seções de upsell condicional"


class TestRunEval:
    def test_uses_default_type_when_transcript_omits_tipo(self):
        """Optional `Tipo:` metadata must not abort the eval suite under pipefail."""
        result = subprocess.run(
            ["bash", "tests/run-eval.sh"],
            cwd=SKILL_DIR,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert "regressao-fronteira-mainstream" in result.stdout
        assert "passaram" in result.stdout


class TestFronteiraNaoMainstream:
    """RED-PROOF determinístico do validator `fronteira_nao_mainstream_em_pagamento`.

    A fixture `tests/golden/regressao-fronteira-mainstream.txt` documenta o
    cenário, mas o card dela não tem como discriminar por termo no HTML: a
    regra é sobre um SLOT (🧪 Fronteira), e o mesmo nome de plataforma pode
    aparecer legitimamente na recomendação principal. Grep não distingue slot.

    Então a prova vive aqui — determinística, sem LLM:
      • veto funciona (mainstream no slot Fronteira → rejeita)
      • aceitação não é cega (candidato genuinamente experimental → passa)
      • `fronteira: null` é permitido (não forçar 3 tiers)

    Remova o validator do schema e o primeiro teste fica verde-indevido: é o
    red-proof exigido pelas skills de teste ("o teste tem de falhar na regra
    invertida").
    """

    @pytest.mark.parametrize("plataforma", ["Mailchimp", "Brevo", "SendGrid", "Hotmart"])
    def test_fronteira_mainstream_rejeitada(self, plataforma):
        """Plataforma mainstream no slot 🧪 Experimental deve ser rejeitada."""
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy

        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["fronteira"]["tool_nome"] = plataforma
        with pytest.raises(Exception, match="mainstream"):
            ReportEncorpado(**data)

    def test_fronteira_experimental_aceita(self):
        """Candidato que atende critério de Experimental NÃO é rejeitado.

        Guarda contra o modo de falha oposto: um veto tão largo que quebra a
        funcionalidade inteira (aceitação cega não é o objetivo).
        """
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy

        data = _copy.deepcopy(ENCORPADO_BASE)
        # ENCORPADO_BASE usa Windmill/Temporal/Baserow — não-mainstream.
        r = ReportEncorpado(**data)
        assert r.oportunidades[0].fronteira.tool_nome == "Windmill"

    def test_fronteira_null_permitida(self):
        """Sem candidato experimental, `fronteira: null` é a resposta correta."""
        from schemas.report_encorpado import ReportEncorpado
        from tests.test_typos import ENCORPADO_BASE
        import copy as _copy

        data = _copy.deepcopy(ENCORPADO_BASE)
        for op in data["oportunidades"]:
            op["fronteira"] = None
        r = ReportEncorpado(**data)
        assert all(op.fronteira is None for op in r.oportunidades)


class TestValidateReportAntiBullshit:
    """`validate_report.py` avisa sobre clichês de IA (lista em validacao.yaml).

    Fecha o ITEM 2 (balde 2) para `regressao-conteudo-generico`: a parte
    determinística da regra "NENHUM clichê de IA" vive aqui, não na LLM.
    O card cita `validacao.yaml [palavras_genericas]` (prova B1); este teste
    prova que a checagem dispara de verdade — se o loop for removido ou a
    lista esvaziada, ele falha.
    """

    def test_cliche_dispara_aviso(self, tmp_path):
        vr = _load("validate_report")
        html = (
            "<!DOCTYPE html><html><body>"
            "Sob medida, Cali. Desbloqueie seu potencial com esta solução inovadora."
            "</body></html>"
        )
        p = tmp_path / "cliche.html"
        p.write_text(html, encoding="utf-8")
        card = vr.validar(str(p))
        genericos = [w for w in card.warnings if w.startswith("Termo genérico:")]
        assert genericos, (
            "HTML com 'desbloqueie'/'solução inovadora' (lista palavras_genericas "
            "de validacao.yaml) deveria gerar aviso de termo genérico"
        )

    def test_prosa_limpa_sem_aviso_generico(self, tmp_path):
        vr = _load("validate_report")
        html = (
            "<!DOCTYPE html><html><body>"
            "Sob medida, Cali. Você configura o catálogo em 5 minutos."
            "</body></html>"
        )
        p = tmp_path / "limpo.html"
        p.write_text(html, encoding="utf-8")
        card = vr.validar(str(p))
        genericos = [w for w in card.warnings if w.startswith("Termo genérico:")]
        assert not genericos, f"falso positivo de clichê: {genericos}"

    def test_rotulo_template_configuracao_passa(self, tmp_path):
        """O template rende `<b>🔧 Configuração:</b>` (label intencional);
        a proibição mira estimativa de tempo na prosa, não o rótulo."""
        vr = _load("validate_report")
        html = (
            "<!DOCTYPE html><html><body>"
            "Sob medida, Cali. <b>🔧 Configuração:</b><ol><li>Abra a agenda</li></ol>"
            "</body></html>"
        )
        p = tmp_path / "rotulo.html"
        p.write_text(html, encoding="utf-8")
        card = vr.validar(str(p))
        proibidos = [e for e in card.erros if "Configuração:" in e]
        assert not proibidos, f"rótulo do template barrado: {proibidos}"

    def test_prosa_configuracao_com_tempo_falha(self, tmp_path):
        """'Configuração: 5 minutos' na prosa continua proibido (setup-time)."""
        vr = _load("validate_report")
        html = (
            "<!DOCTYPE html><html><body>"
            "Sob medida, Cali. Configuração: 5 minutos para ativar."
            "</body></html>"
        )
        p = tmp_path / "tempo.html"
        p.write_text(html, encoding="utf-8")
        card = vr.validar(str(p))
        assert any("Configuração:" in e for e in card.erros), (
            "proibição de estimativa de setup foi esvaziada pela isenção do rótulo"
        )


class TestHarnessVereditoNaoOco:
    """O juiz do harness (`validar_html`) só enxerga HTML VISÍVEL.

    Veredito oco medido em 2026-09: `deve_conter: ["R$"]` casou dentro de
    `<!-- instrução -->` e um relatório sem nenhum preço passou. Comentário
    é nota de operador/template, não conteúdo — mesmo critério do
    verify-expected.sh.
    """

    @staticmethod
    def _mh():
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "mh_veredito",
            SKILL_DIR / "tests" / "harness" / "regressao-harness.py",
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    @staticmethod
    def _html(corpo: str) -> str:
        return (
            '<!DOCTYPE html><html lang="pt-br"><body>'
            "Sob medida, Cali. " + corpo + "</body></html>"
        )

    def test_termo_so_em_comentario_falha(self, tmp_path):
        mh = self._mh()
        p = tmp_path / "coment.html"
        p.write_text(
            self._html("<!-- XyzTermoUnico --> Texto sem o termo."),
            encoding="utf-8",
        )
        vcard = {"deve_conter": ["XyzTermoUnico"], "nao_pode_conter": []}
        assert mh.validar_html(str(p), "sutil", vcard) is False

    def test_termo_visivel_passa(self, tmp_path):
        mh = self._mh()
        p = tmp_path / "vis.html"
        p.write_text(
            self._html("Texto com XyzTermoUnico visível."),
            encoding="utf-8",
        )
        vcard = {"deve_conter": ["XyzTermoUnico"], "nao_pode_conter": []}
        assert mh.validar_html(str(p), "sutil", vcard) is True


class TestTaxaRegressao:
    """Agregação do harness de taxa (run-taxa-regressao.py) — pura, sem LLM.

    O que prova: a matemática da taxa (bloqueado fora do denominador,
    gate, formatação). A medição com LLM roda sob demanda (--core consome
    1.5-2.5h); a agregação roda no gate em ms.
    """

    @staticmethod
    def _taxa():
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "run_taxa_regressao",
            SKILL_DIR / "tests" / "harness" / "run-taxa-regressao.py",
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_bloqueado_fora_do_denominador(self):
        m = self._taxa()
        r = m.resumir({"f": ["pass", "bloqueado", "fail"]})
        assert r["f"]["taxa"] == 0.5
        assert r["f"]["validos"] == 2
        assert r["f"]["bloqueados"] == 1

    def test_sem_runs_validas_taxa_none(self):
        m = self._taxa()
        r = m.resumir({"f": ["bloqueado", "bloqueado"]})
        assert r["f"]["taxa"] is None
        assert m.abaixo_do_gate(r, 0.8) == []

    def test_gate_aponta_so_abaixo(self):
        m = self._taxa()
        r = m.resumir({"ok": ["pass", "pass"], "flaky": ["pass", "fail"]})
        assert m.abaixo_do_gate(r, 0.8) == ["flaky"]
        assert m.abaixo_do_gate(r, 0.5) == []

    def test_tabela_mostra_todas(self):
        m = self._taxa()
        r = m.resumir({"b": ["fail"], "a": ["pass"]})
        t = m.formatar_tabela(r)
        assert "a " in t and "b " in t and "100%" in t and "0%" in t

    def test_runs_invalido_rejeitado(self):
        import subprocess
        r = subprocess.run(
            [sys.executable, "tests/harness/run-taxa-regressao.py",
             "--only", "sem-dor", "--runs", "0"],
            capture_output=True, text=True, cwd=str(SKILL_DIR),
        )
        assert r.returncode == 1 and "--runs" in (r.stdout + r.stderr)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
