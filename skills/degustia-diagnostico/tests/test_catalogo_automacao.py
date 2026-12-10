"""
Testes do catálogo de automação: n8n vs Activepieces.

Por que existe (nov/2026):
  O entry do n8n afirmava "Cloud free: 2.000 execuções/mês". Esse plano
  não existe mais — o n8n Cloud só oferece trial de 14 dias; o Starter
  sai €20/mês anual. A versão gratuita real é a Community Edition
  auto-hospedada. Um relatório que promete "n8n cloud grátis" quebra a
  confiança do cliente no segundo mês de cobrança.

  Na mesma-gap, o catálogo não tinha NENHUMA entry para Activepieces — só
  menções em prosa — mesmo sendo o único orquestrador com cloud gratuito
  permanente + self-host no mesmo produto. Sem entry própria, a skill
  não tinha alternativa free para recomendar.

Ancoragem: estrutura (index.json / frontmatter), não copy. Os números
verificáveis (775 integrações, 1.000 créditos, €20 Starter) aparecem
como âncora de dados, não como texto exato do marketing.

Roda: python3 -m pytest tests/test_catalogo_automacao.py -v
"""
import json
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"
INDEX_PATH = FERRAMENTAS_DIR / "index.json"


@pytest.fixture(scope="module")
def catalogo():
    """Índice derivado do catálogo (source of truth = nivel-*.md)."""
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))["ferramentas"]


def _por_nome(catalogo, nome):
    achados = [t for t in catalogo if t["nome"] == nome]
    assert len(achados) == 1, (
        f"Esperado exatamente 1 entry {nome!r} no catálogo, encontrei "
        f"{len(achados)}. Se foi renomeada ou removida, atualize também "
        f"as regras de policy correspondentes."
    )
    return achados[0]


class TestN8nSemFreeCloud:
    """n8n Cloud não tem plano gratuito permanente (só trial de 14 dias)."""

    def test_plano_free_do_n8n_cloud_e_false(self, catalogo):
        n8n = _por_nome(catalogo, "n8n")
        assert n8n["plano_free"] is False, (
            "n8n (N3) voltou a se anunciar como gratuito. O Cloud do n8n "
            "não tem plano free permanente — só trial de 14 dias. A versão "
            "grátis é a Community Edition auto-hospedada (entry 'n8n "
            "self-host', N5). Se o n8n voltar a ter free cloud, atualize "
            "aqui E em references/tool-caveats.md."
        )

    def test_custo_min_reflete_o_starter(self, catalogo):
        n8n = _por_nome(catalogo, "n8n")
        assert int(n8n["custo_min"]) >= 20, (
            f"n8n (N3).custo_min deveria ser >= 20 (Starter €20/mês anual), "
            f"é {n8n['custo_min']!r}. Se o preço mudou, atualize o valor e "
            f"a nota de IOF no plano_free_limitacao."
        )
        assert int(n8n["custo_max"]) >= int(n8n["custo_min"]), (
            f"n8n (N3).custo_max ({n8n['custo_max']}) não pode ser menor "
            f"que custo_min ({n8n['custo_min']})."
        )

    def test_limitacao_explica_o_que_e_gratis_de_verdade(self, catalogo):
        n8n = _por_nome(catalogo, "n8n")
        limitacao = str(n8n.get("plano_free_limitacao") or "").lower()
        assert "trial" in limitacao, (
            "n8n (N3).plano_free_limitacao deveria explicar que o Cloud só "
            f"oferece trial. Texto atual: {n8n.get('plano_free_limitacao')!r}"
        )
        assert "community edition" in limitacao, (
            "n8n (N3).plano_free_limitacao deveria apontar a Community "
            "Edition auto-hospedada como a versão gratuita real — senão a "
            "skill fica sem nenhuma alternativa free para o n8n."
        )

    def test_nada_anuncia_n8n_cloud_free(self):
        """Nenhum arquivo de curadoria pode voltar a dizer 'n8n cloud free'."""
        alvos = [
            FERRAMENTAS_DIR / "nivel-3.md",
            FERRAMENTAS_DIR / "nivel-5.md",
            SKILL_DIR / "references" / "tool-caveats.md",
        ]
        proibidos = [
            "cloud free: 2.000",
            "cloud free 2.000",
            "n8n cloud free",
            "n8n cloud 2.000",
            "free da cloud",
        ]
        for arquivo in alvos:
            texto = arquivo.read_text(encoding="utf-8").lower()
            for termo in proibidos:
                assert termo not in texto, (
                    f"{arquivo.name}: contém {termo!r} — o n8n Cloud não tem "
                    "plano gratuito permanente. Se a frase era sobre outra "
                    "tool (Windmill tem cloud Community gratuito), "
                    "reescreva com o nome da tool."
                )


class TestActivepiecesNoCatalogo:
    """Activepieces é o concorrente direto do n8n — precisa de entry própria."""

    def test_entry_n3_existe_com_cloud_gratuito(self, catalogo):
        ap = _por_nome(catalogo, "Activepieces")
        assert ap["nivel"] == 3, (
            f"Activepieces deveria estar em N3 (cloud free), está em N{ap['nivel']}."
        )
        assert ap["plano_free"] is True, (
            "Activepieces tem Cloud Free US$ 0 permanente (1.000 créditos/mês) "
            f"— plano_free deveria ser True. Atual: {ap['plano_free']!r}"
        )
        assert "Automação" in ap["tag"], (
            f"Activepieces deveria ter a tag Automação (é o concorrente do "
            f"n8n na mesma categoria), tem {ap['tag']}"
        )
        assert ap["licenca"] == "MIT", (
            f"O core do Activepieces é MIT (o diretório ee/ é separado), "
            f"licença registrada: {ap['licenca']!r}"
        )

    def test_entry_n5_self_host_existe(self, catalogo):
        ap = _por_nome(catalogo, "Activepieces self-host")
        assert ap["nivel"] == 5, (
            f"Activepieces self-host deveria estar em N5, está em N{ap['nivel']}."
        )
        assert ap["plano_free"] is True, (
            "A Community Edition do Activepieces é MIT e ilimitada — "
            f"plano_free deveria ser True. Atual: {ap['plano_free']!r}"
        )
        assert "github.com/activepieces/activepieces" in ap["url"], (
            f"A entry self-host deveria apontar para o repo GitHub, "
            f"é {ap['url']!r}"
        )
        features = " ".join(ap.get("features") or [])
        assert "1 clique" in features.lower(), (
            "Activepieces self-host.features deveria mencionar a instalação "
            "de 1 clique na Hostinger — é o diferencial que vende a entrada "
            f"para cliente BR. Features: {ap.get('features')}"
        )

    def test_numeros_verificaveis_estao_ancorados(self, catalogo):
        """775 integrações e 1.000 créditos são o que diferencia do n8n (400+)."""
        for nome in ("Activepieces", "Activepieces self-host"):
            ap = _por_nome(catalogo, nome)
            assert "775" in ap["descricao_curta"], (
                f"{nome}.descricao_curta deveria citar '775' integrações "
                f"(activepieces.com/pieces). Atual: {ap['descricao_curta']!r}"
            )
        ap = _por_nome(catalogo, "Activepieces")
        limitacao = str(ap.get("plano_free_limitacao") or "")
        assert "1.000 créditos" in limitacao, (
            f"Activepieces.plano_free_limitacao deveria citar '1.000 créditos/mês' "
            f"— é a cota do plano Free. Atual: {limitacao!r}"
        )
        features = " ".join(ap.get("features") or [])
        assert "chat-to-automation" in features, (
            "Activepieces.features deveria incluir 'chat-to-automation' — a "
            "construção de fluxo por linguagem natural é o diferencial que o "
            "usuário pediu para registrar. Features: "
            f"{ap.get('features')}"
        )

    def test_creditos_de_ia_sao_explicitos(self, catalogo):
        """Passo de IA custa 2–20 créditos: gotcha que decide a recomendação."""
        ap = _por_nome(catalogo, "Activepieces")
        limitacao = str(ap.get("plano_free_limitacao") or "")
        assert "IA" in limitacao and "crédito" in limitacao.lower(), (
            "Activepieces.plano_free_limitacao deveria explicar que passo de "
            "IA custa múltiplos créditos (2–20) e não 1 — sem isso a skill "
            "recomenda o Free para automação com IA pesada e o cliente "
            f"estoura a cota. Atual: {limitacao!r}"
        )

    def test_concorre_com_n8n_na_mesma_tag(self, catalogo):
        """n8n e Activepieces são concorrentes: mesma tag,/cloud e self-host."""
        n8n = _por_nome(catalogo, "n8n")
        ap = _por_nome(catalogo, "Activepieces")
        assert n8n["tag"] == ap["tag"], (
            f"n8n ({n8n['tag']}) e Activepieces ({ap['tag']}) deveriam "
            "concorrer na mesma tag — é o que permite à skill decidir entre "
            "eles por preço/lock-in."
        )
        assert _por_nome(catalogo, "n8n self-host")["tag"][0] == (
            _por_nome(catalogo, "Activepieces self-host")["tag"][0]
        ), "As duas entradas self-host deveriam usar a mesma tag primária."


class TestTokenDeMarcaNaoEhRoubado:
    """O token 'n8n' é INJETADO em toda query da tag Automação.

    Por que isso importa: `expand_query` adiciona os sinônimos da tag aos
    tokens da query, e 'n8n' é sinônimo de Automação. Ou seja, toda dor de
    automação pontua o token 'n8n' — e qualquer tool que mencione "n8n" em
    campo indexado (descricao_curta/quando_usar/features) lucra com esse
    token. Se o Activepieces mencionasse "n8n" mais vezes que o próprio
    n8n, ele roubava a query — foi o que aconteceu na 1ª versão desta
    entry (n8n caía do top-3 por MMR).

    Regra editorial: comparação com concorrente fica em `quando_nao` (não é
    indexado) e na narrativa (não é indexada) — nunca em descricao_curta,
    quando_usar ou features.
    """

    @pytest.fixture(scope="class")
    def _ranker(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "rank_candidates_cat", SKILL_DIR / "scripts" / "rank_candidates.py"
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_n8n_ganha_o_proprio_token_da_marca(self, _ranker):
        _, tf, _ = _ranker._construir_bm25(_ranker._carregar_index())
        dono = tf["n8n"].get("n8n", 0.0)
        assert dono > 0, (
            "A tool 'n8n' deveria ter TF>0 no token 'n8n' (nome + "
            "descricao_curta). TF=0 significa que a marca não compete nem "
            "pela própria query."
        )
        concorrentes = {
            nome: counts.get("n8n", 0.0)
            for nome, counts in tf.items()
            if nome != "n8n" and counts.get("n8n", 0.0) > 0
        }
        for nome, valor in concorrentes.items():
            assert valor <= dono, (
                f"{nome!r} menciona 'n8n' em campo indexado com TF={valor}, "
                f"acima do dono da marca (n8n, TF={dono}). Como o token é "
                "injetado em toda query [Automação], isso faz o "
                f"{nome!r} roubar a query do n8n. Mova a comparação para "
                "`quando_nao` (não indexado) ou para a narrativa."
            )

    def test_n8n_e_activepieces_vencem_a_sua_propria_marca(self, _ranker):
        _, tf, _ = _ranker._construir_bm25(_ranker._carregar_index())
        assert tf["Activepieces"].get("activepieces", 0.0) > 0, (
            "Activepieces deveria ter TF>0 no próprio token 'activepieces'."
        )

    # — Comportamento observável (o contrato que realmente quebrou) —

    def test_n8n_continua_no_top3_para_dor_de_volume(self, _ranker):
        """Dor real de volume alto → n8n no top-3 (com orçamento para cloud)."""
        dor = "perdemos 7 horas por dia digitando lead que vem do whatsapp dentro do sistema"
        nomes = [r["nome"] for r in _ranker.rank(dor, "Automação", "Iniciante", 50, 3)]
        assert "n8n" in nomes, (
            f"n8n deveria estar no top-3 para dor de automação com "
            f"orçamento de cloud. Top-3: {nomes}. Se o n8n sumiu, alguém "
            "aumentou o peso da marca competidora no catálogo."
        )

    def test_n8n_ganha_do_concorrente_na_dor_do_golden(self, _ranker):
        """O golden real (volume-alto) recomendou n8n — ele tem de ganhar.

        Duas dores de verdade do transcript volume-alto. Se o Activepieces
        mencionasse "n8n" em campo indexado, ele herdaria o token da marca
        e passaria à frente do n8n — sem ser a escolha do golden.
        """
        for dor in (
            "Vocês perdem 7,5h/dia digitando leads manualmente no CRM",
            "perdemos 7 horas por dia digitando lead que vem do whatsapp dentro do sistema",
        ):
            resultados = _ranker.rank(dor, "Automação", "Iniciante", 50, 5)
            nomes = [r["nome"] for r in resultados]
            assert "n8n" in nomes, (
                f"n8n sumiu do top-5 para {dor[:40]!r}: {nomes}"
            )
            if "Activepieces" in nomes:
                assert nomes.index("n8n") < nomes.index("Activepieces"), (
                    f"O Activepieces passou à frente do n8n em {dor[:40]!r}: "
                    f"{nomes}. O token 'n8n' é injetado em toda query "
                    "[Automação] — mencioná-lo em descricao_curta/"
                    "quando_usar/features dá pontos emprestados. Mova a "
                    "comparação para `quando_nao` (não indexado)."
                )

    def test_alternativa_gratuita_aparece_sem_orcamento(self, _ranker):
        """Sem orçamento de cloud → a alternativa gratuita permanente aparece."""
        dor = "perdemos 7 horas por dia digitando lead que vem do whatsapp dentro do sistema"
        nomes = [r["nome"] for r in _ranker.rank(dor, "Automação", "Iniciante", 0, 3)]
        assert "n8n" not in nomes, (
            f"Com orçamento zero o n8n cloud (€20/mês) não pode ser "
            f"recomendado. Top-3: {nomes}"
        )
        assert "Activepieces" in nomes, (
            "Sem orçamento de cloud, o Activepieces (cloud Free permanente) "
            f"deve aparecer no top-3. Top-3: {nomes}"
        )
