"""Testes da entrevista via MCP (`entrevista` + `requestState` selado).

O ponto desta tool é tirar a máquina de estado do host: antes, conduzir as ~32
perguntas exigia ler a prosa do `guide()` a cada turno e decidir `show_if` por
conta própria. Agora o servidor sabe qual é a próxima pergunta e devolve isso.

O que estes testes protegem, em ordem de gravidade:

  1. o `requestState` atravessa o cliente e é entrada controlada por atacante —
     adulterar, expirar ou trocar de chave tem de ser REJEITADO, não tolerado;
  2. o fluxo não pode perder progresso por um erro de resposta (só recomeça
     quando o estado realmente não verifica);
  3. o mesmo `show_if` vale aqui e no formulário (é o mesmo módulo da skill).
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PLUGIN_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PLUGIN_DIR.parent
SCRIPTS = REPO_ROOT / "skills" / "degustia-diagnostico" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import entrevista_estado as estado  # noqa: E402


def _load_mcp():
    spec = importlib.util.spec_from_file_location("degustia_mcp_estado", PLUGIN_DIR / "degustia-mcp.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def mcp():
    return _load_mcp()


# ───────────────────────── requestState selado ─────────────────────────

def test_selar_e_abrir_ida_e_volta():
    answers = {"idioma": "pt-BR", "nome": "Ana", "contexto": "empresa"}
    token = estado.selar(answers, sid="abc123")
    aberto = estado.abrir(token)
    assert aberto["answers"] == answers
    assert aberto["sid"] == "abc123"


def test_token_sem_sid_tambem_abre():
    aberto = estado.abrir(estado.selar({"nome": "Ana"}))
    assert aberto["answers"] == {"nome": "Ana"}
    assert aberto["sid"] is None


@pytest.mark.parametrize("pos", [0, 5, 20, 40])
def test_payload_adulterado_e_rejeitado(pos):
    token = estado.selar({"nome": "Ana"})
    corpo, mac = token.split(".")
    if pos >= len(corpo):
        pytest.skip("payload curto")
    mexido = list(corpo)
    mexido[pos] = "A" if mexido[pos] != "A" else "B"
    with pytest.raises(estado.EstadoInvalido):
        estado.abrir("".join(mexido) + "." + mac)


def test_mac_adulterado_e_rejeitado():
    token = estado.selar({"nome": "Ana"})
    corpo, mac = token.split(".")
    mexido = list(mac)
    mexido[3] = "A" if mexido[3] != "A" else "B"
    with pytest.raises(estado.EstadoInvalido):
        estado.abrir(corpo + "." + "".join(mexido))


@pytest.mark.parametrize("lixo", ["", "sem-ponto", "a.b.c", "!!!.???", "lixo.lixo"])
def test_formato_invalido_e_rejeitado(lixo):
    with pytest.raises(estado.EstadoInvalido):
        estado.abrir(lixo)


def test_chave_diferente_rejeita(monkeypatch):
    token = estado.selar({"nome": "Ana"})
    monkeypatch.setenv("DEGUSTIA_MCP_STATE_KEY", "outra-chave-qualquer")
    with pytest.raises(estado.EstadoInvalido):
        estado.abrir(token)


def test_expiracao_rejeita(monkeypatch):
    monkeypatch.setattr(estado, "STATE_TTL_S", 0)
    token = estado.selar({"nome": "Ana"})
    registro = json.loads(estado._unb64(token.split(".")[0]))
    registro["t"] -= 10  # no passado
    cru = json.dumps(registro, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    import hashlib
    import hmac
    mac = hmac.new(estado._chave(), cru, hashlib.sha256).digest()[:16]
    antigo = estado._b64(cru) + "." + estado._b64(mac)
    with pytest.raises(estado.EstadoInvalido):
        estado.abrir(antigo)


# ───────────────────────── tool `entrevista` ─────────────────────────

def test_entrevista_publica_no_modo_anon(mcp, monkeypatch):
    monkeypatch.setattr(mcp, "ANON", True)
    nomes = {t["name"] for t in mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]}
    assert "entrevista" in nomes


def test_entrevista_comeca_e_devolve_estado(mcp):
    j = mcp.tool_entrevista(idioma="pt-BR")
    assert j["ok"] is True
    assert j["completa"] is False
    assert j["proxima_pergunta"]["id"] == "nome"
    assert j["request_state"]
    assert j["progresso"]["total"] >= 25


def test_entrevista_avanca_com_o_estado_devolvido(mcp):
    a = mcp.tool_entrevista(idioma="pt-BR")
    b = mcp.tool_entrevista(pergunta_id="nome", resposta="Ana Lima",
                            request_state=a["request_state"])
    assert b["ok"] is True
    assert b["proxima_pergunta"]["id"] != "nome"
    assert b["progresso"]["respondidas"] == a["progresso"]["respondidas"] + 1


def test_entrevista_nao_devolve_answers_a_cada_turno(mcp):
    """`answers` já viajam selados; devolvê-los em todo turno só incha o payload."""
    a = mcp.tool_entrevista(idioma="pt-BR")
    assert "answers" not in a


def test_estado_adulterado_pede_reinicio_sem_derrubar(mcp):
    a = mcp.tool_entrevista(idioma="pt-BR")
    ruins = a["request_state"][:-2] + "AA"
    j = mcp.tool_entrevista(pergunta_id="nome", resposta="Ana", request_state=ruins)
    assert j["ok"] is False
    assert j.get("reiniciar") is True
    assert "hint" in j


def test_resposta_invalida_mantem_a_mesma_pergunta(mcp):
    a = mcp.tool_entrevista(idioma="pt-BR")
    # `contexto` é choice; um valor inventado não pode consumir a pergunta.
    j = mcp.tool_entrevista(pergunta_id="contexto", resposta="inventado",
                            request_state=a["request_state"])
    assert j["ok"] is False
    assert j["esperada"] == "contexto"
    assert "error" in j
    assert j["request_state"]


def test_pergunta_fora_de_contexto_e_recusada(mcp):
    a = mcp.tool_entrevista(idioma="pt-BR")
    j = mcp.tool_entrevista(pergunta_id="governanca_limite", resposta="x",
                            request_state=a["request_state"])
    assert j["ok"] is False
    assert "fora de contexto" in j["error"]


def test_resposta_sem_pergunta_id_e_erro_claro(mcp):
    a = mcp.tool_entrevista(idioma="pt-BR")
    j = mcp.tool_entrevista(resposta="x", request_state=a["request_state"])
    assert j["ok"] is False
    assert "pergunta_id" in j["error"]


def test_entrevista_completa_devolve_answers_no_fim(mcp):
    """O host precisa das respostas soltas para `recommend`/`render_report`."""
    j = mcp.tool_entrevista(idioma="pt-BR")
    guarda = 0
    while j["proxima_pergunta"] and guarda < 60:
        q = j["proxima_pergunta"]
        tipo = q["tipo"]
        valor = (q["opcoes"][0]["valor"] if tipo == "choice"
                 else [q["opcoes"][0]["valor"]] if tipo == "multi"
                 else "Resposta de exemplo suficientemente longa.")
        if q["id"] == "contexto":
            valor = "empresa"
        if q["id"] == "consentimento":
            valor = "sim"
        j = mcp.tool_entrevista(pergunta_id=q["id"], resposta=valor,
                                request_state=j["request_state"])
        assert j["ok"] is True, j.get("error")
        guarda += 1
    assert j["completa"] is True
    assert "answers" in j
    assert j["answers"]["consentimento"] == "sim"
    # `contexto: empresa` tem de revelar a pergunta de governança — é o mesmo
    # `show_if` do formulário, porque é literalmente o mesmo módulo.
    assert "governanca_limite" in j["answers"]


def test_governanca_ausente_no_modo_pessoa(mcp):
    """`contexto: pessoa` não revela a pergunta de governança (é de empresa)."""
    j = mcp.tool_entrevista(idioma="pt-BR")
    for qid, valor in [("nome", "Ana"), ("contexto", "pessoa")]:
        j = mcp.tool_entrevista(pergunta_id=qid, resposta=valor,
                                request_state=j["request_state"])
    guarda = 0
    while j["proxima_pergunta"] and guarda < 60:
        q = j["proxima_pergunta"]
        tipo = q["tipo"]
        valor = (q["opcoes"][0]["valor"] if tipo == "choice"
                 else [q["opcoes"][0]["valor"]] if tipo == "multi"
                 else "Resposta de exemplo suficientemente longa.")
        if q["id"] == "consentimento":
            valor = "sim"
        j = mcp.tool_entrevista(pergunta_id=q["id"], resposta=valor,
                                request_state=j["request_state"])
        assert j["ok"] is True, j.get("error")
        guarda += 1
    assert j["completa"] is True
    assert "governanca_limite" not in j["answers"]


# ───────────────────── teto do estado (payload) ─────────────────────

def test_resposta_gigante_nao_vira_traceback(mcp):
    """Estado grande é erro explicado, não exceção no meio da conversa."""
    j = mcp.tool_entrevista(idioma="pt-BR")
    for qid, valor in [("nome", "Ana"), ("contexto", "empresa")]:
        j = mcp.tool_entrevista(pergunta_id=qid, resposta=valor,
                                request_state=j["request_state"])
    j = mcp.tool_entrevista(pergunta_id="processo", resposta="x" * 40_000,
                            request_state=j["request_state"])
    assert j["ok"] is False
    assert j.get("estado_grande") is True
    assert "24" in j["error"] or "teto" in j["error"]
    assert j.get("hint")


def test_selar_levanta_para_estado_grande():
    with pytest.raises(estado.EstadoGrande):
        estado.selar({"processo": "x" * 40_000})


def test_entrevista_pequena_cabe_no_teto(mcp):
    """O uso normal não chega perto do teto (senão o teto é que está errado)."""
    j = mcp.tool_entrevista(idioma="pt-BR")
    maior = 0
    guarda = 0
    while j["proxima_pergunta"] and guarda < 60:
        q = j["proxima_pergunta"]
        tipo = q["tipo"]
        valor = (q["opcoes"][0]["valor"] if tipo == "choice"
                 else [q["opcoes"][0]["valor"]] if tipo == "multi"
                 else "Resposta de exemplo suficientemente longa.")
        if q["id"] == "contexto":
            valor = "empresa"
        if q["id"] == "consentimento":
            valor = "sim"
        j = mcp.tool_entrevista(pergunta_id=q["id"], resposta=valor,
                                request_state=j["request_state"])
        maior = max(maior, len(j["request_state"]))
        guarda += 1
    assert j["completa"] is True
    assert maior < estado.STATE_MAX_BYTES, f"token chegou a {maior}"


# ─────────────────── processo.json pelo MCP (fecha o loop) ───────────────────

def _completa(mcp, contexto="empresa"):
    j = mcp.tool_entrevista(idioma="pt-BR")
    guarda = 0
    while j["proxima_pergunta"] and guarda < 60:
        q = j["proxima_pergunta"]
        tipo = q["tipo"]
        valor = (q["opcoes"][0]["valor"] if tipo == "choice"
                 else [q["opcoes"][0]["valor"]] if tipo == "multi"
                 else "Resposta de exemplo suficientemente longa.")
        if q["id"] == "contexto":
            valor = contexto
        if q["id"] == "consentimento":
            valor = "sim"
        j = mcp.tool_entrevista(pergunta_id=q["id"], resposta=valor,
                                request_state=j["request_state"])
        assert j["ok"] is True, j.get("error")
        guarda += 1
    assert j["completa"] is True
    return j


def test_processo_mapa_e_publico_no_anon(mcp, monkeypatch):
    monkeypatch.setattr(mcp, "ANON", True)
    nomes = {t["name"] for t in mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]}
    assert "processo_mapa" in nomes


def test_processo_mapa_aceita_answers_do_fim_da_entrevista(mcp):
    j = _completa(mcp)
    m = mcp.tool_processo_mapa(answers=j["answers"])
    assert m["ok"] is True
    assert m["processo"]["schema"] == "degustia.processo/1"


def test_processo_mapa_aceita_request_state(mcp):
    j = _completa(mcp)
    m = mcp.tool_processo_mapa(request_state=j["request_state"])
    assert m["ok"] is True
    assert m["processo"]["governanca"]["limite_do_sistema"]


def test_processo_mapa_le_request_state_adulterado(mcp):
    j = _completa(mcp)
    m = mcp.tool_processo_mapa(request_state=j["request_state"][:-2] + "AA")
    assert m["ok"] is False
    assert "inválido" in m["error"] or "invalid" in m["error"].lower()


def test_processo_mapa_sem_nada_e_erro_claro(mcp):
    m = mcp.tool_processo_mapa()
    assert m["ok"] is False
    assert "answers" in m["error"]


def test_processo_mapa_declara_o_que_ficou_em_aberto(mcp):
    """Mapa incompleto ainda sai — mas o consumidor precisa saber o que falta."""
    j = mcp.tool_entrevista(idioma="pt-BR")
    for qid, valor in [("nome", "Ana"), ("contexto", "empresa")]:
        j = mcp.tool_entrevista(pergunta_id=qid, resposta=valor,
                                request_state=j["request_state"])
    # `answers` só vêm soltas no fim; no meio da entrevista o caminho é o estado.
    assert "answers" not in j
    m = mcp.tool_processo_mapa(request_state=j["request_state"])
    assert m["ok"] is True
    assert m["completo"] is False
    assert m["perguntas_abertas"]


def test_processo_mapa_valida_contra_o_schema_pydantic(mcp):
    """O mesmo schema que `report_schema(type="processo")` serve."""
    import sys as _sys
    skill = REPO_ROOT / "skills" / "degustia-diagnostico"
    if str(skill) not in _sys.path:
        _sys.path.insert(0, str(skill))
    from schemas.processo import Processo

    j = _completa(mcp)
    m = mcp.tool_processo_mapa(answers=j["answers"])
    # Levanta se o mapa divergir do contrato que o turvez valida.
    Processo.model_validate(m["processo"])
