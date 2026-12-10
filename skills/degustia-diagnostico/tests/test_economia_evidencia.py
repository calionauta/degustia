"""
Testes do field `economia_evidencia` em schemas/report_encorpado.py:Oportunidade.

Cobre:
  1. Campo obrigatório: rejeita oportunidade sem economia_evidencia
  2. Formato solto (sem prefixo) rejeitado
  3. Formato 'transcript:...' aceito
  4. Formato 'benchmark:...' aceito
  5. Formato 'estimativa_curta:...' curto rejeitado
  6. Formato 'estimativa_curta:...' longo aceito

Roda: pytest tests/test_economia_evidencia.py -v
"""
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))

from schemas.report_encorpado import Oportunidade  # noqa: E402


def _opp_valida(**overrides):
    """Constrói uma oportunidade mínima válida."""
    base = dict(
        num=1,
        dor="Dor teste com pelo menos dez caracteres para passar minimo.",
        solucao="Solucionar o teste com dez caracteres para passar.",
        ferramenta="Notion",
        custo="R$ 0",
        economia="3-6 h/semana",
        economia_evidencia="transcript: a gente vai precisar criar sistema de gestão dos alunos",
        simples=dict(
            descricao="desc simples teste abc",
            custo="R$ 0",
            url="https://example.com/simples",
            tool_nome="A",
        ),
        avancada=dict(
            descricao="desc avancada teste abc",
            custo="R$ 0",
            url="https://example.com/avancada",
            tool_nome="B",
        ),
        fronteira=dict(
            descricao="desc fronteira teste abc",
            custo="R$ 0",
            url="https://example.com/fronteira",
            tool_nome="C",
        ),
    )
    base.update(overrides)
    return base


# ── 1. Campo obrigatório ─────────────────────────────────────────────────

def test_economia_evidencia_obrigatoria():
    """Oportunidade sem economia_evidencia deve ser rejeitada."""
    dados = _opp_valida()
    dados.pop("economia_evidencia", None)
    with pytest.raises(ValidationError) as exc:
        Oportunidade(**dados)
    assert "economia_evidencia" in str(exc.value)


# ── 2. Formato solto rejeitado ───────────────────────────────────────────

def test_formato_solto_rejeitado():
    """String >= 20 chars SEM prefixo válido deve ser rejeitada pelo check de prefixo."""
    with pytest.raises(ValidationError) as exc:
        Oportunidade(**_opp_valida(
            economia_evidencia="3-6 horas por semana economizadas pelo cliente",
        ))
    assert "prefixos" in str(exc.value).lower() or "prefixo" in str(exc.value).lower()


def test_formato_vazio_rejeitado():
    """String vazia deve ser rejeitada (e min_length=20 também bloqueia)."""
    with pytest.raises(ValidationError):
        Oportunidade(**_opp_valida(economia_evidencia=""))


# ── 3. Formato transcript aceito ──────────────────────────────────────────

def test_transcript_aceito():
    """Prefixo 'transcript:' com fala do cliente é aceito."""
    ev = "transcript: a gente vai precisar criar sistema de gestão dos alunos"
    opp = Oportunidade(**_opp_valida(economia_evidencia=ev))
    assert opp.economia_evidencia == ev


# ── 4. Formato benchmark aceito ──────────────────────────────────────────

def test_benchmark_aceito():
    """Prefixo 'benchmark:' com referência web é aceito."""
    ev = (
        "benchmark: clientes similares (fonte: web ago/2026) "
        "economizam 3-5h em manutencao de site"
    )
    opp = Oportunidade(**_opp_valida(economia_evidencia=ev))
    assert opp.economia_evidencia == ev


# ── 5. Estimativa curta rejeitada ────────────────────────────────────────

def test_estimativa_curta_curta_rejeitada():
    """'estimativa_curta: algo vago' (corpo < 60 chars) rejeitado."""
    with pytest.raises(ValidationError) as exc:
        Oportunidade(**_opp_valida(
            economia_evidencia="estimativa_curta: algo vago",
        ))
    assert "60 chars" in str(exc.value) or "60" in str(exc.value)


# ── 6. Estimativa curta longa aceita ─────────────────────────────────────

def test_estimativa_curta_longa_aceita():
    """'estimativa_curta:' com cálculo explícito >=60 chars é aceito."""
    ev = (
        "estimativa_curta: 10 min por aluno novo x 30 alunos novos/semana "
        "= 5h bruto; com fator de adocao 70% = 3.5h/semana liquido"
    )
    opp = Oportunidade(**_opp_valida(economia_evidencia=ev))
    assert opp.economia_evidencia == ev


# ── 7. Report de exemplo completo deve PASSAR (regressão invertida) ──────────

def test_report_exemplo_corrigido_passa_no_validator():
    """Regressão: o fixture de exemplo (encorpado-exemplo.json) representa um
    report completo e válido — economia_evidencia em todas as oportunidades,
    base_calculo em linguagem simples, fluxo greenfield. Deve validar."""
    import json
    path = SKILL_DIR / "tests" / "golden" / "fixtures" / "encorpado-exemplo.json"
    if not path.exists():
        pytest.skip(f"Fixture não encontrado em {path}")
    with open(path) as f:
        dados = json.load(f)
    from schemas.report_encorpado import ReportEncorpado
    r = ReportEncorpado(**dados)
    for opp in r.oportunidades:
        assert opp.economia_evidencia, f"opp {opp.num} sem economia_evidencia"

# ── 8. Economia de TEMPO (h/semana) deve ser FAIXA (ago/2026) ──────────────

def test_horas_semana_numero_unico_rejeitado():
    """'4 h/semana' (número único) é rejeitado — LLM inventa hora solta."""
    with pytest.raises(ValidationError, match="FAIXA"):
        Oportunidade(**_opp_valida(economia="4 h/semana"))


def test_horas_semana_faixa_aceita():
    """'3–5 h/semana' (faixa com en dash) é aceito."""
    opp = Oportunidade(**_opp_valida(economia="3–5 h/semana"))
    assert opp.economia == "3–5 h/semana"


def test_horas_semana_faixa_com_hifen_aceita():
    """'2-4 h/semana' (hífen) também é faixa — aceito."""
    opp = Oportunidade(**_opp_valida(economia="2-4 h/semana"))
    assert opp.economia == "2-4 h/semana"


def test_economia_monetaria_nao_afetada():
    """Economia em R$ não dispara o guardrail de faixa de horas."""
    opp = Oportunidade(**_opp_valida(economia="R$ 0 + taxa menor que Hotmart"))
    assert opp.economia.startswith("R$")


# ── 9. Criterio_decisao não duplica a descricao da equivalente (ago/2026) ──

def _opp_com_equivalente(descricao, criterio, **overrides):
    base = _opp_valida(
        simples=None,
        avancada=None,
        fronteira=None,
        opcao_equivalente=dict(
            alternativa=dict(
                descricao=descricao,
                custo="R$ 10/mes",
                url="https://exemplo.com",
                tool_nome="Ferramenta Eq",
            ),
            criterio_decisao=criterio,
        ),
    )
    base.update(overrides)
    return base


def test_criterio_repetindo_descricao_rejeitado():
    """Criterio que só repete os fatos da descricao (overlap >= 0.7) é rejeitado."""
    desc = "Ferramenta Eq tem menor taxa de quatro por cento e selo RA1000 de reputacao maxima para quem vende"
    criterio = "Escolham Ferramenta Eq porque tem menor taxa de quatro por cento e selo RA1000 de reputacao maxima e escolham a principal se custo zero importar"
    with pytest.raises(ValidationError, match="repete a descricao"):
        Oportunidade(**_opp_com_equivalente(desc, criterio))


def test_criterio_decision_reference_aceito():
    """Criterio complementar (quando escolher cada uma) passa mesmo citando a ferramenta."""
    desc = "Ferramenta Eq tem custo de 10 reais por mes e integracao nativa com Notion para registro automatico"
    criterio = "Escolham a recomendacao principal se custo zero for prioridade absoluta; escolham Ferramenta Eq se integracoes avancadas pesarem mais no dia a dia de voces"
    opp = Oportunidade(**_opp_com_equivalente(desc, criterio))
    assert opp.opcao_equivalente.criterio_decisao == criterio


# ── 10. Solução não menciona alternativas (ago/2026) ───────────────────────

def test_solucao_nao_menciona_alternativa():
    """Solução que aponta para alternativa é rejeitada — metalinguagem verbosa."""
    with pytest.raises(ValidationError, match="menciona alternativa"):
        Oportunidade(**_opp_valida(
            solucao="Adotar Kiwify como plataforma padrão. Existe uma opcao equivalente (Eduzz) nas alternativas abaixo."
        ))


def test_solucao_nao_menciona_ver_abaixo():
    """'ver abaixo' na solução também é metalinguagem → rejeitado."""
    with pytest.raises(ValidationError, match="menciona alternativa"):
        Oportunidade(**_opp_valida(
            solucao="Adotar Kiwify como plataforma padrão com taxa menor. Ver alternativas abaixo."
        ))


def test_solucao_pura_recomendacao_aceita():
    """Solução pura (só a recomendação) passa."""
    opp = Oportunidade(**_opp_valida(
        solucao="Adotar Kiwify como plataforma padrão com taxa menor por venda e PIX na hora."
    ))
    assert opp.solucao.startswith("Adotar")


# ── 11. Descrição da opção equivalente NOMEIA a ferramenta (ago/2026) ───────

def test_equiv_descricao_sem_nome_da_ferramenta_rejeitada():
    """Descrição que não diz de qual ferramenta se trata é rejeitada."""
    desc = "Menor taxa entre as grandes plataformas e selo de reputacao maxima no mercado"
    criterio = "Escolham a principal se popularidade importar; escolham a equivalente se taxa menor e selo pesarem mais para voces"
    with pytest.raises(ValidationError, match="não menciona a ferramenta"):
        Oportunidade(**_opp_com_equivalente(desc, criterio))


def test_equiv_descricao_com_nome_aceita():
    """Descrição que nomeia a ferramenta (e criterio complementar) passa."""
    desc = "Ferramenta Eq tem a menor taxa entre as grandes plataformas BR e selo de reputacao maxima"
    criterio = "Escolham a recomendacao principal se popularidade e marketplace ativo importarem; escolham Ferramenta Eq se taxa menor e selo pesarem mais para voces"
    opp = Oportunidade(**_opp_com_equivalente(desc, criterio))
    assert opp.opcao_equivalente.alternativa.descricao.startswith("Ferramenta Eq")



# ── 12. base_calculo sem jargão de metodologia (ago/2026) ─────────────────────

def _impacto_financeiro_minimo(base_calculo: str) -> dict:
    """ImpactoFinanceiro mínimo válido."""
    return {
        "roi_liquido": "R$ 1.500–3.000/mês",
        "horas_semana": "4–7 h",
        "custo_ferramentas": "R$ 8–18/mês",
        "valor_hora": "R$ 100–150",
        "fonte_valor_hora": "Pesquisa web ago/2026",
        "base_calculo": base_calculo,
    }


def test_base_calculo_com_fator_adocao_rejeitado():
    """'fator de adoção' no base_calculo é jargão de metodologia — rejeitado."""
    from schemas.report_encorpado import ImpactoFinanceiro
    bc = "Calculo: 6 a 10 h/semana × R$ 100 a 150/h = R$ 2.400 a 6.000, com fator de adocao realista de 50%."
    with pytest.raises(ValidationError, match="jargão de metodologia"):
        ImpactoFinanceiro(**_impacto_financeiro_minimo(bc))


def test_base_calculo_com_taxa_adocao_rejeitado():
    """'taxa de adoção' também é jargão — rejeitado."""
    from schemas.report_encorpado import ImpactoFinanceiro
    bc = "Calculo: taxa de adocao 50% aplicada ao ganho teórico de 6 a 10 h."
    with pytest.raises(ValidationError, match="jargão de metodologia"):
        ImpactoFinanceiro(**_impacto_financeiro_minimo(bc))


def test_base_calculo_com_multiplicador_adocao_rejeitado():
    """'multiplicador de adoção' — rejeitado."""
    from schemas.report_encorpado import ImpactoFinanceiro
    bc = "Bruto 2.400 a 6.000 com multiplicador de adocao 0.5."
    with pytest.raises(ValidationError, match="jargão de metodologia"):
        ImpactoFinanceiro(**_impacto_financeiro_minimo(bc))


def test_base_calculo_puro_curva_aprendizado_aceito():
    """Linguagem simples com curva de aprendizado (sem jargão) — aceito."""
    from schemas.report_encorpado import ImpactoFinanceiro
    bc = "6 a 10 h/semana devolvidas (estimativa que já considera a curva de aprendizado) × R$ 100 a 150/h × 4 semanas = R$ 2.400 a 6.000/mês."
    i = ImpactoFinanceiro(**_impacto_financeiro_minimo(bc))
    assert "curva de aprendizado" in i.base_calculo


# ── 13. Hedge linguístico: passado/futuro do cliente (ago/2026) ─────────────

def test_dor_com_categorico_passado_sem_hedge_rejeitada():
    """'Vocês já fizeram' sem hedge ('pelo que entendi', 'acho', 'parece', 'pode',
    'vale', 'provavelmente') é rejeitado — a LLM infere o passado, reporta como interpretação."""
    with pytest.raises(ValidationError, match="INTERPRETAÇÃO"):
        Oportunidade(**_opp_valida(
            dor="Vocês já fizeram isso em um projeto anterior e querem retomar. No novo projeto, esse fluxo ainda não está construído."
        ))


def test_dor_com_categorico_futuro_sem_hedge_rejeitada():
    """'Vocês vão precisar' sem hedge é rejeitado."""
    with pytest.raises(ValidationError, match="INTERPRETAÇÃO"):
        Oportunidade(**_opp_valida(
            dor="Vocês vão precisar montar o fluxo de pagamento na plataforma."
        ))


def test_dor_com_ainda_nao_esta_construido_sem_hedge_rejeitada():
    """'ainda não está construído' sem hedge é rejeitado."""
    with pytest.raises(ValidationError, match="INTERPRETAÇÃO"):
        Oportunidade(**_opp_valida(
            dor="No novo projeto, esse fluxo ainda não está construído."
        ))


def test_dor_com_hedge_pelo_que_entendi_aceita():
    """Com 'pelo que entendi' + 'acho que' + 'vale' — passa (interpretivo)."""
    opp = Oportunidade(**_opp_valida(
        dor="Pelo que entendi, acho que vocês já fizeram isso em um projeto anterior e vale configurar no novo projeto."
    ))
    assert "Pelo que entendi" in opp.dor


def test_dor_presente_factual_direto_aceita():
    """Presente factual do transcript (sem passado/futuro categórico) pode
    ficar direto — não exige hedge."""
    opp = Oportunidade(**_opp_valida(
        dor="O site em WordPress é pesado, sujeito a bugs e complexo demais para uma página de vendas direta."
    ))
    assert opp.dor.startswith("O site")


# ── 14. Rule-behavior: o validator de hedge aceita o "bom" e rejeita o "ruim" ─

def test_hedge_regra_exemplo_ruim_rejeitado():
    """A regra de hedge (validator no schema) rejeita o exemplo RUIM do
    SKILL.md: 'Vocês já fizeram... e querem retomar. No novo projeto, esse fluxo
    ainda não está construído.' (categórico sem hedge)."""
    dor_ruim = "Vocês já fizeram isso em um projeto anterior (o 'carômetro') e querem retomar. No novo projeto, esse fluxo ainda não está construído."
    with pytest.raises(ValidationError, match="INTERPRETAÇÃO"):
        Oportunidade(**_opp_valida(dor=dor_ruim))


def test_hedge_regra_exemplo_bom_aceito():
    """A regra aceita o exemplo BOM do SKILL.md: hedged + dor concreta
    ('pelo que entendi' + o que era em um projeto anterior + o que falta no novo + 'vale
    configurar')."""
    dor_bom = "Pelo que entendi, o 'carômetro' de um projeto anterior integrava o formulário de ingresso com o Notion automaticamente; no novo projeto, isso ainda não está feito. Vale configurar a integração."
    opp = Oportunidade(**_opp_valida(dor=dor_bom))
    assert "Pelo que entendi" in opp.dor and "ainda não está feito" in opp.dor


def test_hedge_regra_hedge_curto_aceito():
    """Um dor curto com apenas 'pelo que entendi' + descrição concreta
    (sem padrões categóricos) passa — o hedge é necessário, não a extensão."""
    dor = "Pelo que entendi, a integração com o Notion não está pronta."
    opp = Oportunidade(**_opp_valida(dor=dor))
    assert "Pelo que entendi" in opp.dor
