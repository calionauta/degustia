"""
Testes do validator `encaixes_devem_ser_sequenciais_e_nao_apontar_para_lacuna`
em schemas/report_encorpado.py.

Cobre 3 cenários:
  1. Encaixe válido (sequencial, ambos lados confirmados) → passa
  2. Encaixe com lado = lacuna → rejeita (regra 2)
  3. Encaixe invertido (antes vem depois de depois no fluxo) → rejeita (regra 1)

Roda: pytest tests/test_encaixe_validator.py -v
"""
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))

from schemas.report_encorpado import (  # noqa: E402
    ReportEncorpado,
    Oportunidade,
    EncaixeFluxo,
    FluxoEtapa,
    FerramentaDetalhe,
    DiaAcao,
    PassoAcao,
    MovimentoMaior,
    ImpactoFinanceiro,
    ValorCuradoria,
    Alternativa,
    BonusProcesso,
    TipoFluxoEtapa,
)


# ── Fixtures mínimas (JSONs válidos exceto pelo que o teste quer quebrar) ─

def _alt(nome: str, desc: str) -> dict:
    """Alternativa mínima válida."""
    return {
        "descricao": desc,
        "custo": "R$ 0",
        "url": f"https://example.com/{nome.lower().replace(' ', '-')}",
        "tool_nome": nome,
    }


def _base_fluxo_confirmado(titulos: list[str]) -> list[dict]:
    """Gera fluxo_atual com N passos confirmados (sem lacunas)."""
    return [{"titulo": t, "tipo": "confirmado"} for t in titulos]


def _detalhamento_minimo(opp_num: int) -> dict:
    """Detalhamento mínimo para satisfazer o schema."""
    return {
        "num": opp_num,
        "nome": "Notion",
        "tipo": "Wiki",
        "conexao_caso": "Conexao caso de teste com pelo menos vinte caracteres para passar o validator.",
        "custo": "R$ 0",
        "economia": "3–6 h/semana",
        "dica_rapida": "Dica rapida de teste com mais de trinta caracteres para passar o validator de comprimento minimo.",
        "rotina_quando": "Quando algo mudar",
        "rotina_passos": ["Abra o card", "Atualize o campo", "Confirme a alteracao"],
        "links": ["https://notion.so"],
    }


def _oportunidade_minima(
    num: int = 1,
    *,
    com_encaixe: dict | None = None,
    ferramenta: str = "Notion",
    dor: str = "Dor especifica desta oportunidade com pelo menos dez caracteres.",
) -> dict:
    """Oportunidade mínima válida. Use com_encaixe para injetar encaixe."""
    opp = {
        "num": num,
        "dor": dor,
        "solucao": "Montar um CRM de alunos com pelo menos dez caracteres.",
        "ferramenta": ferramenta,
        "custo": "R$ 0",
        "economia": "3–6 h/semana",
        "economia_evidencia": (
            "transcript: cliente disse que precisa de gestão automatizada da jornada de alunos"
        ),
        "simples": _alt("Google Sheets", "Planilha simples para registro"),
        "avancada": _alt("Airtable", "Base visual com views"),
        "fronteira": _alt("NocoBase", "Banco auto-hospedado completo"),
    }
    if com_encaixe is not None:
        opp["encaixe_fluxo"] = com_encaixe
    return opp


def _base_valida(fluxo: list[dict], oportunidades: list[dict]) -> dict:
    """Constrói payload mínimo ReportEncorpado. Garante 3 oportunidades/detalhamento
    (mínimo do schema), preenchendo com oportunidades dummy se necessário."""
    # Schema exige min_length=3 em oportunidades e detalhamento
    if len(oportunidades) < 3:
        for i in range(len(oportunidades), 3):
            oportunidades.append(
                _oportunidade_minima(
                    num=i + 1,
                    ferramenta=f"Ferramenta Dummy {i+1}",
                    dor=f"Dor especifica da oportunidade dummy {i+1} com detalhes suficientes.",
                )
            )
    detalhamento = [_detalhamento_minimo(o["num"]) for o in oportunidades]
    return {
        "titulo_curto": "Teste",
        "cliente_nome": "ZZ",  # 2 chars < 3, não vira token de nome proprio
        "data": "agosto de 2026",
        "tipo_negocio": "Educacao",
        "foco_principal": "Foco principal teste",
        "dor_principal": "Dor principal detalhada com pelo menos quarenta caracteres para passar o validator de comprimento minimo do schema.",
        "dores_mapeadas": [
            "acompanhar a jornada de cada aluno sem sistema unico",
            "organizar o atendimento que hoje e manual",
            "saber quem participou dos encontros",
        ],
        "resultado_esperado": "Resultado esperado detalhado com pelo menos quarenta caracteres para passar o validator de comprimento minimo.",
        "faixa_horas_semana": "4–6 h",
        "citacao_dor": "uma frase longa o suficiente para passar o validator de citacao",
        "ganhos_rapidos_matriz": ["Ferramenta X: resumo curto"],
        "oportunidades": oportunidades,
        "detalhamento": detalhamento,
        "plano_lead": "Plano lead com pelo menos vinte caracteres para passar o validator de comprimento minimo do schema.",
        "dias": [
            {"dia": i + 1, "tarefa": f"Tarefa do dia {i+1} com pelo menos vinte caracteres.", "ferramenta": "Notion"}
            for i in range(4)
        ],
        "passos_seguintes": [
            {"titulo": f"Passo {i+1}", "descricao": "Descricao com pelo menos vinte caracteres para passar o validator."}
            for i in range(3)
        ],
        "depois": [
            {
                "titulo": f"Movimento {i+1}",
                "como": "Como detalhado com pelo menos vinte caracteres para passar o validator do schema.",
                "ferramenta_html": "<b>Notion</b>",
            }
            for i in range(2)
        ],
        "impacto": {
            "roi_liquido": "R$ 1.500–3.000/mes",
            "horas_semana": "4–6 h",
            "custo_ferramentas": "R$ 0–100/mes",
            "valor_hora": "R$ 80–120",
            "fonte_valor_hora": "Fonte web verificada",
            "base_calculo": "Calculo base com pelo menos vinte caracteres para passar o validator.",
        },
        "curadoria": {
            "horas_pesquisa": "4–6 h",
            "num_ferramentas": 3,
            "num_oportunidades": len(oportunidades),
            "valor_horas_reais": "R$ 400–600",
            "base_horas_pesquisa": "Base das horas com pelo menos dez caracteres.",
        },
        "fluxo_atual": fluxo,
    }


# ── Cenário 1: encaixe válido (sequencial, ambos confirmados) → PASSA ─────

def test_encaixe_valido_sequencial_entre_confirmados_passa():
    """Cenário feliz: encaixe entre dois passos confirmados em ordem."""
    fluxo = _base_fluxo_confirmado([
        "Aluno compra",
        "Boas-vindas no WhatsApp",
        "Entrada no grupo",
        "Presenca verificada",
    ])
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "Boas-vindas no WhatsApp",
            "depois": "Entrada no grupo",
        },
    )
    payload = _base_valida(fluxo, [opp])
    # Não deve levantar
    ReportEncorpado(**payload)


# ── Cenário 2a: encaixe com `depois` = lacuna → REJEITA (regra 2) ─────────

def test_encaixe_com_depois_lacuna_rejeita():
    """Lacuna como destino do encaixe é semanticamente errado."""
    fluxo = [
        {"titulo": "Aluno compra", "tipo": "confirmado"},
        {"titulo": "Boas-vindas no WhatsApp", "tipo": "confirmado"},
        {"titulo": "Quando falta, ninguem percebe", "tipo": "lacuna",
         "detalhe": "Nao há alerta automático nem relatorio de presença no sistema."},
    ]
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "Boas-vindas no WhatsApp",
            "depois": "Quando falta, ninguem percebe",  # ← LACUNA
        },
    )
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "LACUNA" in str(exc.value) or "lacuna" in str(exc.value)
    assert "depois" in str(exc.value)


def test_encaixe_com_antes_lacuna_rejeita():
    """Lacuna como origem do encaixe também é rejeitada."""
    fluxo = [
        {"titulo": "Aluno compra no Hotmart", "tipo": "confirmado"},
        {"titulo": "Quando falta, ninguem percebe", "tipo": "lacuna",
         "detalhe": "Nao há alerta automático nem relatorio de presença no sistema."},
        {"titulo": "Boas-vindas no WhatsApp", "tipo": "confirmado"},
        {"titulo": "Presenca verificada", "tipo": "confirmado"},
    ]
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "Quando falta, ninguem percebe",  # ← LACUNA (no meio)
            "depois": "Presenca verificada",
        },
    )
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "LACUNA" in str(exc.value) or "lacuna" in str(exc.value)
    assert "antes" in str(exc.value)


# ── Cenário 2b: encaixe com `antes` = duvida também REJEITA (regra 2) ─────

def test_encaixe_com_lado_duvida_rejeita():
    """Dúvida é tão incerta quanto lacuna — também rejeitada."""
    fluxo = [
        {"titulo": "Aluno compra", "tipo": "confirmado"},
        {"titulo": "Talvez receba o link", "tipo": "duvida",
         "detalhe": "Nao esta claro se o link chega por email ou WhatsApp no momento atual."},
        {"titulo": "Boas-vindas no WhatsApp", "tipo": "confirmado"},
    ]
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "Talvez receba o link",  # ← DUVIDA
            "depois": "Boas-vindas no WhatsApp",
        },
    )
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "lacuna" in str(exc.value).lower() or "LACUNA" in str(exc.value)


# ── Cenário 3: encaixe invertido (antes idx >= depois idx) → REJEITA ──────

def test_encaixe_invertido_rejeita():
    """Sequência errada: 'antes' vem depois de 'depois' no fluxo."""
    fluxo = _base_fluxo_confirmado([
        "Aluno compra",
        "Boas-vindas no WhatsApp",
        "Entrada no grupo",
        "Presenca verificada",
    ])
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "Entrada no grupo",       # idx=2
            "depois": "Boas-vindas no WhatsApp",  # idx=1 (vem ANTES de idx=2)
        },
    )
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "sequencial" in str(exc.value).lower() or "não é sequencial" in str(exc.value)


def test_encaixe_mesmo_indice_rejeita():
    """Sequência errada: antes e depois apontam para a mesma etapa."""
    fluxo = _base_fluxo_confirmado([
        "Aluno compra",
        "Boas-vindas no WhatsApp",
        "Entrada no grupo",
    ])
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "Boas-vindas no WhatsApp",
            "depois": "Boas-vindas no WhatsApp",  # mesmo idx
        },
    )
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "sequencial" in str(exc.value).lower() or "IGUAL" in str(exc.value)


# ── Cenário 4: encaixe null é OK (regra editorial: é bônus, não obrigação) ─

def test_encaixe_null_em_todas_oportunidades_passa():
    """Quando não há encaixe sequencial claro, todas as oportunidades usam null."""
    fluxo = _base_fluxo_confirmado([
        "Aluno compra",
        "Boas-vindas no WhatsApp",
    ])
    opps = [
        _oportunidade_minima(num=1, dor="Dor especifica da oportunidade um com detalhes."),
        _oportunidade_minima(num=2, ferramenta="Carrd",
                             dor="Dor especifica da oportunidade dois com mais detalhes para validar."),
    ]
    payload = _base_valida(fluxo, opps)
    # Não deve levantar
    ReportEncorpado(**payload)


# ── Cenário 5: encaixe com substring match funciona ────────────────────────

def test_encaixe_com_substring_match_passa():
    """Validator antigo usa _fold_substring; este também deve aceitar match parcial."""
    fluxo = _base_fluxo_confirmado([
        "Aluno compra no Hotmart ou Kiwify",
        "A equipe manda mensagem de boas-vindas no WhatsApp",
        "Aluno preenche formulário manual",
    ])
    opp = _oportunidade_minima(
        num=1,
        com_encaixe={
            "antes": "compra no Hotmart",  # substring real de "Aluno compra no Hotmart ou Kiwify"
            "depois": "preenche formulário",
        },
    )
    payload = _base_valida(fluxo, [opp])
    ReportEncorpado(**payload)


# ── Cenário 6: report de exemplo greenfield (deve passar) ───────────────

def test_alumiou_json_corrigido_passa_no_validator():
    """O fixture de exemplo (encorpado-exemplo.json) valida no schema com as
    regras atuais: fluxo greenfield (fluxo_atual_e_processo_desejado True,
    todas as etapas 'lacuna' com detalhe), base_calculo em linguagem simples,
    economia_evidencia em todas as oportunidades, sem anglicismos nem
    repetição entre seções.
    """
    import json
    path = SKILL_DIR / "tests" / "golden" / "fixtures" / "encorpado-exemplo.json"
    if not path.exists():
        pytest.skip(f"Fixture não encontrado em {path}")
    with open(path) as f:
        dados = json.load(f)
    r = ReportEncorpado(**dados)
    assert r.fluxo_atual_e_processo_desejado is True
    assert r.fluxo_atual[0].tipo == TipoFluxoEtapa.lacuna
    assert r.fluxo_atual[-1].tipo == TipoFluxoEtapa.lacuna
    for e in r.fluxo_atual:
        assert e.detalhe, f"etapa lacuna sem detalhe: {e.titulo}"


# ── Cenário 7: posição da lacuna (Task #4) ────────────────────────────────

def test_lacuna_como_primeira_etapa_rejeita():
    """Lacuna na posição 0 do fluxo é rejeitada (deve ser confirmado)."""
    fluxo = [
        {"titulo": "Buraco no inicio", "tipo": "lacuna",
         "detalhe": "Nao se sabe como o cliente chegou até aqui no inicio."},
        {"titulo": "Aluno compra", "tipo": "confirmado"},
    ]
    opp = _oportunidade_minima(num=1)
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    msg = str(exc.value).lower()
    assert "primeira" in msg
    assert "lacuna" in msg


def test_lacuna_como_ultima_etapa_rejeita():
    """Lacuna na última posição do fluxo é rejeitada (deve haver passos
    confirmados ao redor)."""
    fluxo = [
        {"titulo": "Aluno compra", "tipo": "confirmado"},
        {"titulo": "Boas-vindas", "tipo": "confirmado"},
        {"titulo": "Quando falta, ninguem percebe", "tipo": "lacuna",
         "detalhe": "Nao há alerta automático nem relatorio de presença no sistema."},
    ]
    opp = _oportunidade_minima(num=1)
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    msg = str(exc.value).lower()
    assert "última" in msg or "ultima" in msg
    assert "lacuna" in msg


def test_duvida_como_primeira_rejeita():
    """Dúvida também não pode ser primeira etapa."""
    fluxo = [
        {"titulo": "Talvez chegue", "tipo": "duvida",
         "detalhe": "Nao esta claro se o link chega ao cliente novo."},
        {"titulo": "Aluno compra", "tipo": "confirmado"},
    ]
    opp = _oportunidade_minima(num=1)
    payload = _base_valida(fluxo, [opp])
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "primeira" in str(exc.value).lower()


def test_lacuna_no_meio_passa():
    """Lacuna entre dois confirmados é aceita."""
    fluxo = [
        {"titulo": "Aluno compra", "tipo": "confirmado"},
        {"titulo": "Buraco aqui", "tipo": "lacuna",
         "detalhe": "Nao esta claro o que acontece entre o passo anterior e o proximo."},
        {"titulo": "Boas-vindas", "tipo": "confirmado"},
    ]
    opp = _oportunidade_minima(num=1)
    payload = _base_valida(fluxo, [opp])
    # Não deve levantar
    ReportEncorpado(**payload)


# ── Cenário 8: repetição entre seções (Task #9) ───────────────────────────

def test_dor_long_repetindo_principal_rejeita():
    """Oportunidade.dor LONGA que copia a dor_principal é rejeitada (regressão
    parágrafo duplicado entre seções)."""
    fluxo = _base_fluxo_confirmado(["Aluno compra", "Boas-vindas"])
    dor_dup = (
        "Acompanhar a jornada de cada aluno em meses a anos sem um sistema "
        "único: planilha manual, dados fragmentados, ninguem sabe o status "
        "atual de cada aluno e a equipe gasta horas procurando informacao"
    )
    opp = _oportunidade_minima(num=1, dor=dor_dup)
    payload = _base_valida(fluxo, [opp])
    payload["dor_principal"] = (
        "Acompanhar a jornada de cada aluno da escola em ciclos de meses a anos, "
        "sem sistema construido, com planilha manual que não escala e dados "
        "fragmentados entre varios lugares diferentes"
    )
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "repete a dor_principal" in str(exc.value)


def test_dor_curta_na_principal_passa():
    """Dor CURTA específica mesmo com overlap alto na principal é legítima
    (golden volume-alto tem overlap 1.0 com 4-6 tokens)."""
    fluxo = _base_fluxo_confirmado(["Aluno compra", "Boas-vindas"])
    opp = _oportunidade_minima(
        num=1,
        dor="Voces perdem 7,5h/dia digitando leads manualmente",
    )
    payload = _base_valida(fluxo, [opp])
    payload["dor_principal"] = (
        "Voces perdem cerca de 7,5 horas por dia com atendentes digitando leads "
        "manualmente no CRM e perdem receita porque leads esfriam esperando resposta"
    )
    # Não deve levantar
    ReportEncorpado(**payload)


def test_bonus_contexto_repetindo_principal_rejeita():
    """bonus.contexto LONGO que repete a dor_principal é rejeitado."""
    fluxo = _base_fluxo_confirmado(["Aluno compra", "Boas-vindas"])
    opp = _oportunidade_minima(num=1)
    payload = _base_valida(fluxo, [opp])
    payload["dor_principal"] = (
        "O grupo de WhatsApp fica cheio demais com mensagem demais e a equipe "
        "não consegue acompanhar quem precisa de atenção individual em meio "
        "a tanta informacao perdida entre as conversas"
    )
    payload["bonus_processo"] = {
        "contexto": (
            "O grupo de WhatsApp ta cheio demais e a gente não da conta de "
            "acompanhar, as mensagens se perdem e ninguem sabe quem precisa "
            "de atenção individual, tudo se mistura com informacao perdida"
        ),
        "tipo_experimento": "Teste A/B de rotina",
        "descricao": "Descricao do experimento com pelo menos vinte caracteres para validar.",
        "pergunta_guia": "Voce consegue reduzir a sobrecarga do grupo mantendo o acolhimento?",
    }
    with pytest.raises(Exception) as exc:
        ReportEncorpado(**payload)
    assert "repete a dor_principal" in str(exc.value)


def test_bonus_contexto_diferente_passa():
    """bonus.contexto com ângulo NOVO (equipe/cultura) passa."""
    fluxo = _base_fluxo_confirmado(["Aluno compra", "Boas-vindas"])
    opp = _oportunidade_minima(num=1)
    payload = _base_valida(fluxo, [opp])
    payload["dor_principal"] = (
        "O grupo de WhatsApp fica cheio demais e a equipe não consegue "
        "acompanhar quem precisa de atenção individual entre as mensagens"
    )
    payload["bonus_processo"] = {
        "contexto": (
            "A dupla divide o atendimento sem rotina definida de quem responde "
            "primeiro, e cada um guarda o historico do proprio jeito na memoria"
        ),
        "tipo_experimento": "Teste A/B de rotina",
        "descricao": "Descricao do experimento com pelo menos vinte caracteres para validar.",
        "pergunta_guia": "Voce consegue padronizar o atendimento entre os dois?",
    }
    # Não deve levantar
    ReportEncorpado(**payload)