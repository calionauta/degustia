"""Entrevista -> `processo.json` (modo processo, sem recomendação).

Dois consumidores, dois artefatos, UM questionário:

    respostas ──► transcript.md ──► (host/LLM segue a skill) ──► relatório HTML
              └─► processo.json ─────────────────────────────► fieldbook de execução

O segundo caminho é para quem **executa** a automação (consultoria que usa
`turvez`, agência, time interno). Ele não quer prescrição de ferramenta: quer
o processo mapeado — passos, ferramentas por passo, quem aprova, volume, taxa
de erro — para decidir o que construir. É determinístico de propósito: sai
direto das respostas, sem LLM, então o mesmo insumo sempre gera o mesmo seed.

Mapeamento para o fieldbook (`clients/<cliente>/README.md`):

    §1 Context  ◄── ramo, contexto, time, horas_manuais
    §2 Contacts ◄── quem_faz, aprovacao
    §3 Systems  ◄── ferramentas, ferramentas_ia, ferramentas_pagas, client_tools
    §4 Recipes  ◄── dor_principal, ultima_vez, frequencia, tempo_por_vez, ja_tentou
    §6 Decisions◄── travas, orcamento, greenfield, governanca_limite

Vive na skill (e não em `app/`) porque o `processo.json` é o que o turvez
consome, e quem o produz no caminho publicado é o MCP — que só alcança a skill.
`app/processo.py` reexporta este módulo.
"""

from datetime import datetime
import sys

import entrevista as roteiro


def _rotulo(answers, qid, valor):
    """Rótulo humano no idioma da entrevista (o resto do arquivo só o omite)."""
    return roteiro.rotulo(qid, valor, roteiro.idioma(answers))


def _bloco(answers, bloco):
    """Respostas de um bloco, com rótulo humano, na ordem do questionário."""
    out = {}
    for pergunta in roteiro.PERGUNTAS:
        if pergunta["bloco"] != bloco or pergunta["id"] not in answers:
            continue
        qid = pergunta["id"]
        out[qid] = {
            "valor": answers[qid],
            "label": _rotulo(answers, qid, answers[qid]),
        }
    return out


# Por que cada lacuna muda a decisão de quem vai construir. O `porque` é lido
# pelo humano que recebe o processo, então segue o idioma da entrevista.
LACUNAS = {
    "pt-BR": {
        "ultima_vez": "sem o exemplo concreto o passo a passo é hipótese",
        "aprovacao": "sem saber quem aprova não há automação com efeito colateral",
        "frequencia": "sem frequência não há priorização",
        "tempo_por_vez": "sem tempo por vez não há cálculo de horas devolvidas",
        "ferramentas_pagas": "sem o gasto atual não há ganho de consolidação",
        "governanca_limite": (
            "sem o limite do sistema ninguém sabe o que exige aprovação humana"
        ),
    },
    "en-US": {
        "ultima_vez": "without the concrete example the step list is a hypothesis",
        "aprovacao": "not knowing who approves leaves no automation with side effects",
        "frequencia": "without frequency there is no prioritization",
        "tempo_por_vez": "without time per run there is no hours-returned estimate",
        "ferramentas_pagas": "without today's spend there is no consolidation gain",
        "governanca_limite": (
            "without the system limit nothing tells what needs human approval"
        ),
    },
}


def _perguntas_abertas(answers):
    """O que ficou sem resposta e muda a decisão de quem vai construir."""
    criticas = LACUNAS.get(roteiro.idioma(answers), LACUNAS["pt-BR"])
    return [{"campo": campo, "porque": porque}
            for campo, porque in criticas.items() if campo not in answers]


def construir(session):
    """Monta o `processo.json` determinístico a partir da sessão."""
    answers = session["answers"]
    dor = answers.get("tarefa_tipo")

    return {
        "schema": "degustia.processo/1",
        "gerado_em": datetime.now().strftime("%Y-%m-%d"),
        "cliente": {
            "idioma": roteiro.idioma(answers),
            "nome": answers.get("nome") or "",
            "nome_capa": answers.get("nome_capa") or answers.get("nome") or "",
            "contexto": answers.get("contexto") or "",
            "time": answers.get("time"),
            "ramo": answers.get("ramo") or "",
            "experiencia": answers.get("experiencia") or "",
            "region": roteiro.region(answers),
            "apoio_tecnico": answers.get("apoio_tecnico") or "",
        },
        "sistemas": {
            "atuais": roteiro.client_tools(answers),
            "rotulos": [_rotulo(answers, "ferramentas", v) for v in answers.get("ferramentas") or []]
                       + [_rotulo(answers, "ferramentas_ia", v)
                          for v in answers.get("ferramentas_ia") or []],
            "pagos": roteiro.assinaturas(answers),
            "canais": [_rotulo(answers, "canal", v) for v in answers.get("canal") or []],
        },
        "dor_principal": {
            "tipo": dor,
            "tipo_label": _rotulo(answers, "tarefa_tipo", dor) if dor else "",
            "tarefa_repetitiva": answers.get("tarefa_chata") or "",
            "exemplo_recente": answers.get("ultima_vez") or "",
            "apagar_uma": answers.get("apagar_uma") or "",
            "area": answers.get("area") or "",
            "tag_sugerida": roteiro.area_tag(answers),
            "processo_existe": answers.get("processo_existe") or "",
            "greenfield": roteiro.greenfield(answers),
        },
        "quantificacao": {
            "frequencia": answers.get("frequencia"),
            "tempo_por_vez": answers.get("tempo_por_vez"),
            "quem_faz": answers.get("quem_faz"),
            "aprovacao": answers.get("aprovacao"),
            "taxa_erro": answers.get("taxa_erro"),
            "errar_custa": answers.get("errar_custa"),
            "horas_manuais_dia": answers.get("horas_manuais"),
        },
        "dia_tipico": answers.get("processo") or "",
        "tentativas": {
            "ja_tentou": answers.get("ja_tentou") or "",
            "travas": [_rotulo(answers, "travas", v) for v in answers.get("travas") or []],
        },
        # O limite do sistema ("o que não pode dar errado"). Só existe quando
        # `contexto: empresa`; vazio em self-service, e o campo é opcional.
        "governanca": {
            "limite_do_sistema": answers.get("governanca_limite") or "",
        },
        "orcamento": answers.get("orcamento") or "",
        "respostas": {
            bloco: _bloco(answers, bloco) for bloco in roteiro.BLOCO_ORDEM
        },
        "perguntas_abertas": _perguntas_abertas(answers),
    }


def escrever(session, destino):
    """Grava o processo.json e devolve o caminho.

    O JSON é validado contra o schema Pydantic da skill
    (`schemas/processo.py`) — a mesma fonte que o MCP serve em
    `report_schema(type="processo")`. Schema inválido é bug, não dado ruim: o
    pipeline cai para o dict e escreve o aviso no stderr em vez de perder a sessão.
    """
    import json

    dados = construir(session)
    try:
        raiz = str(roteiro.SKILL_DIR)
        if raiz not in sys.path:
            sys.path.insert(0, raiz)
        from schemas.processo import Processo  # noqa: PLC0415

        dados = Processo.model_validate(dados).para_json()
    except Exception as exc:  # pragma: no cover - schema é gate, não bloqueio
        print(f"aviso: processo.json fora do schema ({exc})", file=sys.stderr)

    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return destino
