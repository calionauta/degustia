"""
test_validators_red_proof.py — um teste por validator que ainda não tinha.

Por que existe
--------------
`tests/validator-red-proof.py` muta cada validator de `schemas/*.py` e roda a
suíte: se nada falha, aquele validator não é exercitado por teste nenhum. O
sweep inicial acusou 25 validators nessa situação.

Este módulo fecha o buraco. Contrato de cada teste:

  **ele tem de FALHAR quando o validator que cobre é desligado.**

Duas regras decorrem disso:

  1. Validator de CLASSE (Alternativa, FerramentaDetalhe, Oportunidade,
     BonusProcesso, GanhoRapido) é exercitado construindo a CLASSE direto — não
     o relatório. Motivo medido: o walker de prosa do `ReportEncorpado` cobre os
     MESMOS campos, então um teste via relatório prova o walker, não o
     validator. Foi exatamente o que aconteceu com `PassoAcao.descricao`: o
     teste via `ReportEncorpado` continuava verde com o validator da classe
     desligado.
  2. A mensagem é sempre checada (`match=`) para o teste não passar por outro
     validator que dispare antes.

Validators removidos em vez de testados
---------------------------------------
Quatro não podiam ser red-provados de jeito nenhum e saíram (ver a NOTA em
`schemas/report_encorpado.py`): `deve_ser_faixa` (cópia idêntica de
`faixa_horas_deve_conter_em_dash`) e os três de 2ª pessoa em campos próprios do
relatório, cuja lista de padrões era um subconjunto da do walker.

Rodar: pytest tests/test_validators_red_proof.py -v
"""
import copy as _copy

import pytest

from schemas.report_encorpado import (
    Alternativa,
    BonusProcesso,
    FerramentaDetalhe,
    ImpactoFinanceiro,
    Oportunidade,
    ReportEncorpado,
)
from schemas.report_sutil import GanhoRapido, ReportSutil
from tests.test_typos import ENCORPADO_BASE, SUTIL_BASE


def _encorpado() -> dict:
    return _copy.deepcopy(ENCORPADO_BASE)


def _sutil() -> dict:
    return _copy.deepcopy(SUTIL_BASE)


def _detalhamento() -> dict:
    return _copy.deepcopy(ENCORPADO_BASE["detalhamento"][0])


def _oportunidade() -> dict:
    return _copy.deepcopy(ENCORPADO_BASE["oportunidades"][0])


def _ganho() -> dict:
    return _copy.deepcopy(SUTIL_BASE["ganhos"][0])


# ── Alternativa ───────────────────────────────────────────────────────────


class TestAlternativa:
    """`url_formato_valido` — link quebrado é a reclamação nº 1 sobre relatório
    gerado por LLM; o validator existia sem um único teste."""

    def test_url_sem_scheme_falha(self):
        alt = _copy.deepcopy(ENCORPADO_BASE["oportunidades"][0]["simples"])
        alt["url"] = "chat.openai.com"
        with pytest.raises(Exception, match="começar com http"):
            Alternativa(**alt)

    def test_url_sem_dominio_falha(self):
        alt = _copy.deepcopy(ENCORPADO_BASE["oportunidades"][0]["simples"])
        alt["url"] = "https://semdominio"
        with pytest.raises(Exception, match="domínio inválido"):
            Alternativa(**alt)


# ── FerramentaDetalhe ─────────────────────────────────────────────────────


class TestFerramentaDetalhe:
    def test_conexao_em_terceira_pessoa_falha(self):
        """Exercita a CLASSE, não o relatório (ver cabeçalho do módulo)."""
        det = _detalhamento()
        det["conexao_caso"] = "O cliente mencionou que perde tempo com e-mails."
        with pytest.raises(Exception, match="terceira pessoa"):
            FerramentaDetalhe(**det)

    def test_configuracao_passo_vazio_falha(self):
        det = _detalhamento()
        det["configuracao_passos"] = ["", "Configurar a ferramenta passo a passo"]
        with pytest.raises(Exception, match="está vazio"):
            FerramentaDetalhe(**det)

    def test_configuracao_passo_curto_falha(self):
        det = _detalhamento()
        det["configuracao_passos"] = ["curto", "Configurar a ferramenta passo a passo"]
        with pytest.raises(Exception, match="muito curto"):
            FerramentaDetalhe(**det)

    def test_rotina_passo_vazio_falha(self):
        det = _detalhamento()
        det["rotina_passos"][1] = "   "
        with pytest.raises(Exception, match="está vazio"):
            FerramentaDetalhe(**det)


# ── Oportunidade ──────────────────────────────────────────────────────────


class TestOportunidade:
    def test_solucao_com_feature_inexistente_falha(self):
        """WhatsApp Business não tem 'catálogo de links' — só Catálogo de
        PRODUTOS. Recomendar recurso que a ferramenta não tem é o pior tipo de
        erro: o cliente descobre depois de decidir."""
        op = _oportunidade()
        op["ferramenta"] = "WhatsApp Business"
        op["solucao"] = (
            "Usar o WhatsApp Business com catálogo de links para organizar os pedidos"
        )
        with pytest.raises(Exception, match="feature inexistente"):
            Oportunidade(**op)

    def test_solucao_em_terceira_pessoa_falha(self):
        """Exercita a CLASSE (o walker do relatório também cobre `solucao`)."""
        op = _oportunidade()
        op["solucao"] = "Usar o Custom GPT que o cliente já conhece para triagem"
        with pytest.raises(Exception, match="terceira pessoa"):
            Oportunidade(**op)

    def test_solucao_no_imperativo_falha(self):
        """Regra transversal da SKILL.md: recomendação começa no Infinitivo,
        nunca no Imperativo. Nenhum teste exercia este validator."""
        op = _oportunidade()
        op["solucao"] = "Configure o Custom GPT de triagem dos e-mails do time"
        with pytest.raises(Exception, match="Infinitivo"):
            Oportunidade(**op)


# ── Conversão cambial inventada ──────────────────────────────────────────


class TestConversaoCambialInventada:
    """SKILL.md [Preços]: preço na moeda oficial, nunca conversão chutada.

    Conversão inventada sempre vem com hedge ("cerca de R$ 100") — é esse
    o sinal barrado. R$ exato continua legítimo (pricing BR real, orçamento
    do cliente), e um teste positivo garante que o validator não barra além.
    """

    def test_custo_com_hedge_falha(self):
        op = _oportunidade()
        op["custo"] = "cerca de R$ 100/mês (US$ 20 convertido)"
        with pytest.raises(Exception, match="conversão cambial"):
            Oportunidade(**op)

    def test_alternativa_aninhada_com_hedge_falha(self):
        op = _oportunidade()
        op["simples"]["custo"] = "aproximadamente R$ 50/mês"
        with pytest.raises(Exception, match="conversão cambial"):
            Oportunidade(**op)

    def test_impacto_com_hedge_falha(self):
        impacto = _copy.deepcopy(ENCORPADO_BASE["impacto"])
        impacto["custo_ferramentas"] = "equivale a R$ 200/mês"
        with pytest.raises(Exception, match="conversão cambial"):
            ImpactoFinanceiro(**impacto)

    def test_real_exato_passa(self):
        """R$ exato (pricing BR, orçamento) NÃO é conversão — não barra."""
        op = _oportunidade()
        op["custo"] = "R$ 97/mês"
        Oportunidade(**op)  # não levanta
        impacto = _copy.deepcopy(ENCORPADO_BASE["impacto"])
        impacto["custo_ferramentas"] = "R$ 0–200/mês"
        ImpactoFinanceiro(**impacto)  # não levanta


# ── BonusProcesso ─────────────────────────────────────────────────────────


class TestBonusProcesso:
    def test_bonus_em_terceira_pessoa_falha(self):
        """Exercita a CLASSE (o walker do relatório também cobre `bonus.*`)."""
        bonus = _copy.deepcopy(ENCORPADO_BASE["bonus_processo"])
        bonus["contexto"] = "O cliente tem call semanal de 1h com o time."
        with pytest.raises(Exception, match="terceira pessoa"):
            BonusProcesso(**bonus)

    def test_experimento_ja_feito_falha(self):
        """O bônus precisa ser hipótese NOVA — reativar/retomar algo que já deu
        certo não é experimento."""
        bonus = _copy.deepcopy(ENCORPADO_BASE["bonus_processo"])
        bonus["tipo_experimento"] = "Retomar o processo de call que já deu certo antes"
        with pytest.raises(Exception, match="já feito"):
            BonusProcesso(**bonus)


# ── ReportEncorpado ───────────────────────────────────────────────────────


class TestReportEncorpadoEstrutural:
    def test_impacto_fora_de_faixa_falha(self):
        """Número exato de ROI é promessa que a LLM não pode cumprir."""
        d = _encorpado()
        d["impacto"]["roi_liquido"] = "R$ 1500 por mês"
        with pytest.raises(Exception, match="ROI deve ser faixa"):
            ReportEncorpado(**d)

    def test_impacto_sem_valor_hora_falha(self):
        """Transparência financeira: sem valor_hora o ROI não é auditável."""
        d = _encorpado()
        d["impacto"]["valor_hora"] = ""
        with pytest.raises(Exception, match="valor_hora é obrigat"):
            ReportEncorpado(**d)

    def test_numeros_de_oportunidade_duplicados_falham(self):
        d = _encorpado()
        d["oportunidades"][1]["num"] = d["oportunidades"][0]["num"]
        with pytest.raises(Exception, match="duplicados"):
            ReportEncorpado(**d)

    def test_detalhamento_com_tamanho_diferente_falha(self):
        d = _encorpado()
        extra = _copy.deepcopy(d["detalhamento"][0])
        extra["num"] = len(d["detalhamento"]) + 1
        d["detalhamento"].append(extra)
        with pytest.raises(Exception, match="mesmo número"):
            ReportEncorpado(**d)

    def test_dia_com_ferramenta_fora_do_detalhamento_falha(self):
        """Plano de 4 dias citando ferramenta que não está no detalhamento é
        instrução órfã — o cliente não sabe onde configurá-la."""
        d = _encorpado()
        d["dias"][0]["ferramenta"] = "FerramentaQueNaoExiste"
        with pytest.raises(Exception, match="não encontrado no detalhamento"):
            ReportEncorpado(**d)

    def test_curadoria_inconsistente_falha(self):
        """Valor DENTRO do limite do Field (le=10) mas diferente do
        len(detalhamento) — senão o Field barra antes e o validator não roda.
        """
        d = _encorpado()
        d["curadoria"]["num_ferramentas"] = 2  # detalhamento tem 3
        with pytest.raises(Exception, match="deve ser"):
            ReportEncorpado(**d)

    def test_faixa_horas_com_hifen_ascii_falha(self):
        """Faixa numérica usa – (en dash); hífen ASCII é erro de digitação."""
        d = _encorpado()
        d["faixa_horas_semana"] = "4-7 h"
        with pytest.raises(Exception, match="em dash"):
            ReportEncorpado(**d)


class TestReportEncorpadoInterpretacao:
    """Afirmação categórica sobre passado/futuro do cliente exige hedge: a LLM
    INFERE isso do transcript, então reporte como interpretação, não como fato."""

    def test_dor_principal_categorica_sem_hedge_falha(self):
        d = _encorpado()
        d["dor_principal"] = (
            "Você já fizeram a triagem manualmente todos os dias e o volume "
            "cresceu muito no último trimestre, então a rotina atual virou "
            "retrabalho constante para organizar os pedidos"
        )
        with pytest.raises(Exception, match="categórica"):
            ReportEncorpado(**d)

    def test_resultado_esperado_categorico_sem_hedge_falha(self):
        d = _encorpado()
        d["resultado_esperado"] = (
            "Você vão precisar montar um fluxo novo para centralizar os "
            "pedidos e reduzir o retrabalho diário do atendimento com os "
            "clientes da clínica"
        )
        with pytest.raises(Exception, match="categórica"):
            ReportEncorpado(**d)


# ── Sutil ─────────────────────────────────────────────────────────────────


class TestSutil:
    def test_resumo_dor_em_terceira_pessoa_falha(self):
        """`resumo_dor` é o campo mais visível do relatório Sutil e é o único
        guard de 2ª pessoa dele: o walker do Sutil valida travessão e registro
        você/vocês, não 3ª pessoa. Nenhum teste cobria este validator.
        """
        d = _sutil()
        d["resumo_dor"] = (
            "O cliente gasta muito tempo em tarefas repetitivas de leitura "
            "de e-mails todos os dias"
        )
        with pytest.raises(Exception, match="terceira pessoa"):
            ReportSutil(**d)

    def test_solucao_simples_no_imperativo_falha(self):
        """Regra transversal da SKILL.md: recomendação começa no Infinitivo,
        nunca no Imperativo. Exercita a CLASSE GanhoRapido."""
        g = _ganho()
        g["solucao_simples"] = "Crie um Custom GPT com seus três templates"
        with pytest.raises(Exception, match="Infinitivo"):
            GanhoRapido(**g)

    def test_sutil_com_tres_ganhos_falha(self):
        """Sutil tem no MÁXIMO 2 ganhos rápidos — plano é curto por definição.

        O gate é o `max_length=2` do Field (`limite_ganhos`, o field_validator
        com a mesma regra, era inalcançável — removido). A mensagem vem do
        Pydantic, por isso o match é no tipo do erro.
        """
        d = _sutil()
        base = d["ganhos"][0]
        d["ganhos"] = [_copy.deepcopy(base) for _ in range(3)]
        with pytest.raises(Exception, match="at most 2 items"):
            ReportSutil(**d)


# ── Regex de hedge: cada alternativa, isolada ─────────────────────────────


class TestPadroesCategoricosIsolados:
    """Cada alternativa de `_PADROES_CATEGORICOS_CLIENTE` testada SOZINHA.

    Motivo (bug real ago/2026): a alternativa de 'já fizeram' usava `ja` SEM
    acento enquanto a função não normaliza acentos — estava MORTA. O teste de
    alto nível que a cobria passava por outra alternativa do mesmo texto
    ('ainda não está construído'), então o furo ficou invisível. Testar as
    alternativas uma a uma impede que uma alternativa morta se esconda atrás
    de outra viva.
    """

    @pytest.mark.parametrize("texto,esperado", [
        ("Vocês já fizeram isso antes", "vocês já fizeram"),
        ("Você já tinha pronto o processo", "você já tinha pronto"),
        ("Você já usavam planilha", "você já usavam"),
        ("Vocês já construíram o fluxo", "vocês já construíram"),
        ("Você já tinha pronto", "você já tinha pronto"),
        ("Vocês fizeram isso antes", "vocês fizeram"),
        ("Você usaram aquela ferramenta", "você usaram"),
        ("Vocês vão precisar montar", "vocês vão precisar"),
        ("Você irão precisar montar", "você irão precisar"),
        ("Você vai ser obrigado a migrar", "vai ser"),
        ("Esse fluxo ainda não está construído", "ainda não está"),
        ("Esse fluxo não foi construído", "não foi construído"),
    ])
    def test_cada_alternativa_casa(self, texto, esperado):
        from schemas.report_encorpado import (
            _prosa_tem_assertion_categorica_de_cliente_sem_hedge,
        )

        assert _prosa_tem_assertion_categorica_de_cliente_sem_hedge(texto) == esperado

    @pytest.mark.parametrize("texto", [
        "Pelo que entendi, vocês já fizeram isso",
        "Acho que vocês vão precisar montar",
        "Parece que você já usavam planilha",
        "Provavelmente esse fluxo ainda não está construído",
    ])
    def test_com_hedge_nao_dispara(self, texto):
        from schemas.report_encorpado import (
            _prosa_tem_assertion_categorica_de_cliente_sem_hedge,
        )

        assert _prosa_tem_assertion_categorica_de_cliente_sem_hedge(texto) is None
