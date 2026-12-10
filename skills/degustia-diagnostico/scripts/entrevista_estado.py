"""Máquina de estado da entrevista — a parte que os dois hosts compartilham.

Vive na skill (e não em `app/`) porque o MCP só alcança a skill, nunca o
web-agent. Ter a mesma regra de "qual é a próxima pergunta" em dois lugares é
como o MCP e o formulário divergem: o MCP perguntaria um item que o app pula,
e ninguém veria até um cliente reclamar. `app/interview.py` é um re-export
fino deste módulo; o MCP usa o mesmo por `DEGUSTIA_SKILL_DIR`.

Uma sessão é um dict JSON-serializável:

    {
      "id": "uuid-hex",
      "criada_em": "2026-10-06T12:00:00Z",
      "answers": {"nome": "Ana", "contexto": "empresa", ...},
      "gerado": {...} | None
    }

Sem dependências: só stdlib. O MCP roda com o Python do host, e um import de
terceiro aqui quebraria o plugin inteiro — inclusive as tools que não têm nada
a ver com a entrevista.
"""

import json
import os
import time
import uuid
from datetime import datetime, timezone

import entrevista as roteiro


# ───────────────────────────── sessão ─────────────────────────────

def nova_sessao(idioma=None):
    """Cria a sessão. `idioma` conhecido de antemão pula a pergunta de idioma.

    Quem sabe o idioma do cliente (host MCP cujo cliente escreveu em inglês,
    consultoria que já preencheu isso no telefone) passa aqui e a pergunta
    nunca aparece: pergunta respondida não é feita.
    """
    answers = {}
    lang = roteiro.idioma_valido(idioma)
    if lang:
        answers["idioma"] = lang
    return {
        "id": uuid.uuid4().hex,
        "criada_em": datetime.now(timezone.utc).isoformat(),
        "answers": answers,
        "gerado": None,
    }


# ───────────────────────────── visibilidade ─────────────────────────────

def _visivel(pergunta, answers):
    cond = pergunta.get("show_if")
    if not cond:
        return True
    for campo, permitidos in cond.items():
        valor = answers.get(campo)
        if isinstance(valor, list):
            if not set(valor) & set(permitidos):
                return False
        elif valor not in permitidos:
            return False
    return True


def perguntas_visiveis(answers):
    """Todas as perguntas visíveis para um estado de respostas (na ordem)."""
    return [q for q in roteiro.PERGUNTAS if _visivel(q, answers)]


def proxima_pergunta(answers):
    """Próxima pergunta não respondida que esteja visível (ou None se acabou)."""
    lang = roteiro.idioma(answers)
    contexto = answers.get("contexto")
    for q in roteiro.PERGUNTAS:
        if q["id"] in answers:
            continue
        if not _visivel(q, answers):
            continue
        return publica(q, lang, contexto)
    return None


def publica(q, lang="pt-BR", contexto=None):
    """Versão JSON-segura da pergunta, no idioma da sessão (sem show_if)."""
    loc = roteiro.localizada(q["id"], lang, contexto) or q
    pub = {
        "id": loc["id"],
        "bloco": loc["bloco"],
        "bloco_label": roteiro.bloco_label(loc["bloco"], lang),
        "pergunta": loc["pergunta"],
        "tipo": loc["tipo"],
        "obrigatoria": loc.get("obrigatoria", True),
    }
    for chave in ("ajuda", "opcoes", "multiline", "min"):
        if chave in loc:
            pub[chave] = loc[chave]
    return pub


# ───────────────────────────── validação ─────────────────────────────

def validar(pergunta, valor):
    """Devolve o valor normalizado; levanta ValueError com mensagem curta."""
    tipo = pergunta["tipo"]
    obrigatoria = pergunta.get("obrigatoria", True)

    if tipo == "multi":
        if not isinstance(valor, list):
            raise ValueError("Resposta multi precisa ser uma lista.")
        validos = {o["valor"] for o in pergunta.get("opcoes", [])}
        desconhecidos = [v for v in valor if v not in validos]
        if desconhecidos:
            raise ValueError(f"Opção inválida: {desconhecidos}.")
        if obrigatoria and not valor:
            raise ValueError("Escolha pelo menos uma opção.")
        return valor

    texto = "" if valor is None else str(valor).strip()

    if tipo == "choice":
        validos = {o["valor"] for o in pergunta.get("opcoes", [])}
        if texto not in validos:
            raise ValueError("Escolha uma das opções.")
        return texto

    # text
    if obrigatoria and not texto:
        raise ValueError("Escreva uma resposta, mesmo que curta.")
    minimo = pergunta.get("min", 1)
    if texto and len(texto) < minimo:
        raise ValueError(f"Resposta muito curta (mínimo {minimo} caracteres).")
    return texto


def responder(session, pergunta_id, valor):
    """Registra a resposta e devolve (proxima_pergunta, progresso).

    Levanta ValueError se a pergunta não existir, não estiver visível ou a
    resposta não passar na validação.
    """
    pergunta = roteiro.por_id(pergunta_id)
    if pergunta is None:
        raise ValueError(f"Pergunta desconhecida: {pergunta_id!r}.")
    if not _visivel(pergunta, session["answers"]):
        raise ValueError(f"Pergunta fora de contexto: {pergunta_id!r}.")

    session["answers"][pergunta_id] = validar(pergunta, valor)
    return proxima_pergunta(session["answers"]), progresso(session["answers"])


# ───────────────────────────── progresso ─────────────────────────────

def progresso(answers):
    visiveis = perguntas_visiveis(answers)
    total = len(visiveis)
    respondidas = sum(1 for q in visiveis if q["id"] in answers)
    atual = next((q for q in visiveis if q["id"] not in answers), None)
    lang = roteiro.idioma(answers)
    return {
        "respondidas": respondidas,
        "total": total,
        "percentual": round(100 * respondidas / total) if total else 100,
        "bloco_atual": atual["bloco"] if atual else None,
        "bloco_atual_label": roteiro.bloco_label(atual["bloco"], lang) if atual else None,
        "idioma": lang,
    }


def completa(session):
    return proxima_pergunta(session["answers"]) is None


def consentiu(session):
    """Consentimento POSITIVO: só `"sim"` libera o relatório.

    Antes era `!= "nao"`, o que tratava ausência de resposta como sim — quem
    fechasse a aba antes do fechamento gerava relatório sem nunca ter
    consentido. Num fluxo self-service isso passava despercebido; numa
    consultoria entrevistando funcionário de terceiro é consentimento que
    ninguém deu. Qualquer valor diferente de `"sim"` (inclusive `None`) nega.
    """
    return session["answers"].get("consentimento") == "sim"


# ─────────────────────────── estado opaco (MRTR) ───────────────────────────

# O `requestState` do MRTR atravessa o cliente: o spec manda tratá-lo como
# entrada controlada pelo atacante. Aqui o conteúdo é um JSON com um MAC —
# base64url(JSON) + "." + hmac — sem dependências além da stdlib, para não
# obrigar o host a instalar PyJWT/JWT só para uma entrevista.
#
# A chave é o `DEGUSTIA_MCP_STATE_KEY`. Sem ela o MRTR continua funcionando
# (o estado é assinado com uma chave por processo, que ainda barra adulteração
# durante a vida do processo), mas a entrevista que cruzar um restart não é
# retomável — por isso o token de estado carrega também um `sid`, para o host
# cair no fluxo antigo (uma pergunta por chamada) em vez de perder o progresso.
STATE_TTL_S = int(os.environ.get("DEGUSTIA_MCP_STATE_TTL", "86400"))

# Teto do valor selado. O estado viaja no corpo do request (64 KB no HTTP), e
# sem limite uma resposta de 100k caracteres produzia um token de 133k — maior
# que o próprio corpo, ou seja, a entrevista passava a falhar por tamanho no
# meio, sem relação com a pergunta.
STATE_MAX_BYTES = int(os.environ.get("DEGUSTIA_MCP_STATE_MAX_BYTES", "24576"))

# Resolvida uma vez, no import: uma chave nova a cada chamada assinaria com um
# segredo e verificaria com outro, e todo estado voltaria como adulterado.
_CHAVE_EFEMERA = uuid.uuid4().hex


def _chave():
    import hashlib
    bruta = os.environ.get("DEGUSTIA_MCP_STATE_KEY") or _CHAVE_EFEMERA
    return hashlib.sha256(("degustia-mrtr:" + bruta).encode("utf-8")).digest()


def _b64(dados):
    import base64
    return base64.urlsafe_b64encode(dados).decode("ascii").rstrip("=")


def _unb64(texto):
    import base64
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def selar(answers, sid=None):
    """Serializa `answers` num token opaco assinado (o `requestState`)."""
    import hashlib
    import hmac
    corpo = {"v": 1, "a": answers, "t": int(time.time())}
    if sid:
        corpo["sid"] = sid
    cru = json.dumps(corpo, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    if len(cru) > STATE_MAX_BYTES:
        # Falha alto e claro: seguir adiante produziria um token que o host não
        # consegue devolver, e o erro apareceria como "estado inválido" na
        # chamada seguinte, culpando o lugar errado.
        raise EstadoGrande(
            f"entrevista com {len(cru)} bytes excede o teto de {STATE_MAX_BYTES} "
            f"(DEGUSTIA_MCP_STATE_MAX_BYTES) — respostas longas demais para "
            f"viajar no requestState")
    mac = hmac.new(_chave(), cru, hashlib.sha256).digest()[:16]
    return _b64(cru) + "." + _b64(mac)


class EstadoGrande(Exception):
    """O estado não cabe em `STATE_MAX_BYTES`."""


class EstadoInvalido(Exception):
    """Token ausente de integridade, adulterado, expirado ou de outro formato."""


def abrir(token):
    """Verifica e devolve `{"answers": ..., "sid": ...}`. Levanta EstadoInvalido."""
    import hashlib
    import hmac
    if not isinstance(token, str) or token.count(".") != 1:
        raise EstadoInvalido("formato")
    b64_corpo, b64_mac = token.split(".", 1)
    try:
        cru = _unb64(b64_corpo)
        mac = _unb64(b64_mac)
    except (ValueError, TypeError) as exc:
        raise EstadoInvalido(f"base64 ({exc})") from exc
    esperado = hmac.new(_chave(), cru, hashlib.sha256).digest()[:16]
    if not hmac.compare_digest(mac, esperado):
        raise EstadoInvalido("assinatura")
    try:
        corpo = json.loads(cru)
    except ValueError as exc:
        raise EstadoInvalido(f"json ({exc})") from exc
    if not isinstance(corpo, dict) or corpo.get("v") != 1:
        raise EstadoInvalido("versão")
    idade = int(time.time()) - int(corpo.get("t") or 0)
    if idade < 0 or idade > STATE_TTL_S:
        raise EstadoInvalido("expirado")
    answers = corpo.get("a")
    if not isinstance(answers, dict):
        raise EstadoInvalido("answers")
    return {"answers": answers, "sid": corpo.get("sid")}
