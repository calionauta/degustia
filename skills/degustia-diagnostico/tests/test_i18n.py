"""Critérios de aceite do i18n (léxico pt-BR ↔ en-US) — ver plugin/I18N.md.

Red-first: estes testes fixam o comportamento do mecanismo `[[T:msgid]]` e do
gate de validadores por idioma. O pt-BR tem de permanecer idêntico.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL))
sys.path.insert(0, str(SKILL / "scripts"))
from i18n import carregar_pack, msgids_no_template  # noqa: E402


def _payload(idioma=None):
    d = {
        "confianca_input": "alta", "campos_inferidos": [], "nota_sobre_input": None,
        "dores_mapeadas": ["Pedidos espalhados", "Repetição manual"],
        "titulo_curto": "Atendimento sem retrabalho", "cliente_nome": "Ana",
        "data": "outubro/2026", "label_servico": "Curadoria Sutil",
        "resumo_dor": ("Você recebe pedidos em canais diferentes e anota parte das conversas à mão, "
                       "então algumas ficam sem retorno e você não sabe o combinado."),
        "citacao_literal": None,
        "ganhos": [{"dor_atual": "Cada pedido chega e você responde um por um anotando à mão.",
                    "solucao_simples": "Separar o atendimento em um canal só.",
                    "ferramenta": "WhatsApp Business",
                    "contraste_simples": "Um toque mostra os pendentes.",
                    "primeiro_passo": "Instale o WhatsApp Business e crie as etiquetas."}],
        "suposicao": "Você tem um tempo curto para organizar.",
        "primeirissimo_passo": "Comece pelo WhatsApp Business e marque os pedidos.",
    }
    if idioma:
        d["idioma"] = idioma
    return d


def _render(idioma=None):
    d = _payload(idioma)
    with tempfile.TemporaryDirectory() as t:
        j = Path(t) / "r.json"
        h = Path(t) / "r.html"
        j.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "render.py"), "sutil", str(j), str(h)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-500:]
        return h.read_text(encoding="utf-8")


# AC4 — paridade de packs: toda [[T:...]] dos templates tem tradução
def test_ac4_paridade_do_pack():
    pack = set(carregar_pack("en-US"))
    for tpl in ("report-gratuito", "report-completo", "report-interno"):
        html = (SKILL / "assets" / f"{tpl}.html").read_text(encoding="utf-8")
        faltando = msgids_no_template(html) - pack
        assert not faltando, f"{tpl}: msgids sem tradução en-US: {faltando}"


def test_ac4_resolucao_sem_orfao():
    from i18n import resolver_labels
    for tpl in ("report-gratuito", "report-completo", "report-interno"):
        html = (SKILL / "assets" / f"{tpl}.html").read_text(encoding="utf-8")
        assert "[[T:" not in resolver_labels(html, "en-US"), f"{tpl}: órfão en-US"
        assert "[[T:" not in resolver_labels(html, "pt-BR"), f"{tpl}: órfão pt-BR"


# AC1/AC3 — pt-BR (explícito e default) idêntico, sem marcador órfão
def test_ac1_pt_br_sem_orfao():
    html = _render("pt-BR")
    assert "[[T:" not in html
    assert "O que eu ouvi" in html and "What I heard" not in html


def test_ac3_default_e_pt_br():
    assert _render(None) == _render("pt-BR")


# AC2 — en-US traduzido
def test_ac2_en_us():
    html = _render("en-US")
    assert "[[T:" not in html
    for en in ("What I heard", "Your quick win", "Where to start this week",
               "Three ways to continue", "One idea to explore:", "Start here"):
        assert en in html, f"falta EN: {en}"
    for pt in ("O que eu ouvi", "Seu ganho rápido", "Por onde começar esta semana",
               "Três caminhos para continuar", "Uma ideia para explorar:", "Comece por aqui"):
        assert pt not in html, f"vazou pt-BR: {pt}"


# AC5 — gate dos validadores pt-BR por idioma (contexto)
def test_ac5_validadores_por_idioma():
    from schemas.report_sutil import ReportSutil

    # EN limpo passa
    ReportSutil.model_validate(_payload("en-US"), context={"idioma": "en-US"})

    # PT com 3ª pessoa é rejeitado sob idioma=pt-BR
    pt = _payload("pt-BR")
    pt["ganhos"][0]["dor_atual"] = "O cliente preenche o formulário à mão todo dia."
    with pytest.raises(Exception):
        ReportSutil.model_validate(pt, context={"idioma": "pt-BR"})


# AC6 — anti-slop próprio em inglês (não é só "desligar" o pt-BR)
def test_ac6_validadores_en_proprios():
    from schemas.report_sutil import ReportSutil

    limpo = _payload("en-US")
    ReportSutil.model_validate(limpo, context={"idioma": "en-US"})  # passa

    buzz = _payload("en-US")
    buzz["resumo_dor"] = ("You get orders and can leverage a seamless flow to elevate the work "
                          "every single day, unlocking a robust new routine for the whole team.")
    with pytest.raises(Exception):
        ReportSutil.model_validate(buzz, context={"idioma": "en-US"})

    dash = _payload("en-US")
    dash["resumo_dor"] = "You get orders and jot them down by hand — a real problem every single day now."
    with pytest.raises(Exception):
        ReportSutil.model_validate(dash, context={"idioma": "en-US"})

    terceira = _payload("en-US")
    terceira["resumo_dor"] = "The client gets orders and jots them down by hand every single day, losing track."
    with pytest.raises(Exception):
        ReportSutil.model_validate(terceira, context={"idioma": "en-US"})

    # travessão continua sendo rejeitado em pt-BR (regressão do universal)
    pt_dash = _payload("pt-BR")
    pt_dash["resumo_dor"] = "Você recebe pedidos e anota à mão — isso atrapalha o dia todo, sem exceção."
    with pytest.raises(Exception):
        ReportSutil.model_validate(pt_dash, context={"idioma": "pt-BR"})


# AC7 — robustez de locale: casing e fallback (não quebra em silêncio)
def test_ac7_locale_casing_e_fallback():
    from i18n import carregar_pack, locales_disponiveis, resolver_labels

    assert locales_disponiveis() == ["en-US"]
    assert carregar_pack("en-us") == carregar_pack("EN-US") != {}  # casing ok

    html = (SKILL / "assets" / "report-gratuito.html").read_text(encoding="utf-8")
    out = resolver_labels(html, "es-ES")  # locale não suportado → identidade pt-BR
    assert "[[T:" not in out and "O que eu ouvi" in out


# AC8 — <html lang> acompanha o locale (acessibilidade); pt-BR inalterado
def test_ac8_lang_do_html():
    assert '<html lang="pt-br">' in _render(None)
    assert '<html lang="en-US">' in _render("en-US")


# AC9 — alias de locale ('en' → 'en-US')
def test_ac9_alias_de_locale():
    from i18n import carregar_pack
    assert carregar_pack("en") == carregar_pack("en-US") != {}


# AC10 — guardrail idioma×região: EN + ferramenta BR → validate_report avisa
def test_ac10_guardrail_regiao():
    d = _payload("en-US")
    d["ganhos"][0]["ferramenta"] = "Kiwify"
    with tempfile.TemporaryDirectory() as t:
        j = Path(t) / "r.json"
        h = Path(t) / "r.html"
        j.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "render.py"), "sutil", str(j), str(h)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-300:]
        v = subprocess.run([sys.executable, str(SKILL / "scripts" / "validate_report.py"), str(h), "--tipo", "sutil"],
                           capture_output=True, text=True)
        assert "ferramenta BR" in (v.stdout + v.stderr)


# AC11 — Interno: anti-slop EN gated (pt-BR não afetado)
def test_ac11_interno_antislopp_en():
    from schemas.nota_interna import NotaInterna
    base = {
        "titulo": "Análise",
        "contexto": "Contexto suficientemente longo para validar o schema interno.",
        "pergunta_original": "Pergunta original suficientemente longa para o schema.",
        "recomendacao_principal": "Recomendação principal suficientemente longa para o schema.",
    }
    NotaInterna.model_validate({**base, "idioma": "en-US"}, context={"idioma": "en-US"})
    ruim = {**base, "idioma": "en-US",
            "contexto": "We can leverage a seamless flow to elevate the whole routine."}
    with pytest.raises(Exception):
        NotaInterna.model_validate(ruim, context={"idioma": "en-US"})


# AC12 — localização no render: mês, custo, rótulos de tag (PT vs EN)
def test_ac12_localizacao_no_render():
    import render

    assert render._mes_ano_atual_pt_br("pt-BR") != render._mes_ano_atual_pt_br("en-US")
    assert render._custo_pt_br("Free", "pt-BR") == "Grátis"
    assert render._custo_pt_br("Free", "en-US") == "Free"
    assert render.rotulo_amigavel_tipo("Base", "pt-BR") == "Banco de dados"
    assert render.rotulo_amigavel_tipo("Base", "en-US") == "Database"
    # paridade: mesma cobertura de tags nos dois idiomas
    assert set(render.TIPO_ROTULO_AMIGAVEL_EN) == set(render.TIPO_ROTULO_AMIGAVEL)


# AC13 — invariante: não existe relatório Complexo (só upsell de Projeto)
def test_nao_existe_relatorio_complexo():
    import render
    assert "complexo" not in render.TEMPLATES
    assert not (SKILL / "schemas" / "report_complexo.py").exists()
