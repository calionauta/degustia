"""Single source of truth for the Sommelier interview.

Why this module exists (the failure it prevents):
the same interview lived in two places that silently diverged —
the prose in `plugin/skills/degustia-diagnostico/SKILL.md` (what an MCP host
reads) and `app/roteiro.py` (the structured questionnaire the web-agent
drives). By the time this module was written they disagreed on ~8 items:
`SKILL.md` asked for the country, the recent example, the approval path;
`roteiro.py` had the area, the "one task to erase" and the blockers, and
asked neither country (`region`) nor example.

So the questions live HERE, once, as structured data. Two renderers read it:

  * `app/roteiro.py`      -> the questionnaire dicts the web-agent serves
  * `entrevista.prosa()`  -> the prose block pasted into SKILL.md

`tests/test_interview_parity.py` fails when the prose in SKILL.md and this
module disagree (the same role `scripts/check-drift.py` plays for the tool
catalog).

Two languages, one questionnaire. Question/choice/help texts are product copy
spoken to a client, so they exist in `pt-BR` and `en-US` side by side
(`TERMOS`). The host picks the language in step 0 — deterministically, as its
own question — unless the caller already knows it (`idioma` supplied), in which
case that step is skipped. Ids, field names, docstrings and comments are code
and stay in English (`AGENTS.md` > Convenções > Idioma).
"""

from pathlib import Path

# Raiz da skill. `processo_mapa` usa para importar `schemas.processo` sem depender
# de cwd — o MCP roda de `plugin/`, o app de `app/`, o teste de qualquer lugar.
SKILL_DIR = Path(__file__).resolve().parent.parent

# ── questionnaire ────────────────────────────────────────────────────────────

BLOCO_LABEL = {
    "idioma": "Idioma da entrevista",
    "perfil": "Perfil e contexto",
    "fluxo": "Como funciona hoje",
    "dor": "A dor que mais pesa",
    "fechamento": "Antes de montar o relatório",
}

BLOCO_ORDEM = ["idioma", "perfil", "fluxo", "dor", "fechamento"]

# ── language ────────────────────────────────────────────────────────────────
#
# `idioma` is asked FIRST and answered deterministically (two options, no
# interpretation). When a caller already knows it — an MCP host whose client
# wrote in English, an agency that collected it on the phone — pass it in and
# `interview.nova_sessao(idioma="en-US")` seeds the answer, so the question is
# skipped (`show_if` never shows it). Same rule as degustia Passo 3: never ask
# what you already know.

IDIOMAS = ["pt-BR", "en-US"]

# Copy that is not attached to a single question: UI chrome for the transcript
# and the blocks. Kept here so `texto()` has one lookup for everything.
TERMOS = {
    "pt-BR": {
        "idioma_label": "Interview language",
        "blocos": {
            "perfil": "Perfil e contexto",
            "fluxo": "Como funciona hoje",
            "dor": "A dor que mais pesa",
            "fechamento": "Antes de montar o relatório",
            "idioma": "Idioma da entrevista",
        },
        "transcript_titulo": "TRANSCRIPT DE ENTREVISTA — Sommelier de IA",
        "transcript_participante": "Participante",
        "transcript_tipo": "Tipo de curadoria",
        "transcript_data": "Data",
        "transcript_formato": ("Formato: conversa de descoberta. "
                               "Entrevistador (E) e participante (P)."),
        "falante_entrevistador": "E",
        "falante_participante": "P",
        "participante_padrao": "Participante",
    },
    "en-US": {
        "idioma_label": "Interview language",
        "blocos": {
            "perfil": "Profile and context",
            "fluxo": "How it works today",
            "dor": "The pain that weighs most",
            "fechamento": "Before building the report",
            "idioma": "Interview language",
        },
        "transcript_titulo": "INTERVIEW TRANSCRIPT — AI Sommelier",
        "transcript_participante": "Participant",
        "transcript_tipo": "Report type",
        "transcript_data": "Date",
        "transcript_formato": ("Format: discovery conversation. "
                               "Interviewer (E) and participant (P)."),
        "falante_entrevistador": "E",
        "falante_participante": "P",
        "participante_padrao": "Participant",
    },
}


def localizada(qid, idioma_alvo="pt-BR", contexto=None):
    """A pergunta `qid` com o texto no idioma pedido (fallback pt-BR).

    O overlay mora em `entrevista_i18n.py` para que uma pergunta nova sem
    tradução ainda renderize (em pt-BR) em vez de quebrar a entrevista no meio.
    `valor`, `cat` e `tipo` NUNCA são traduzidos: são contrato.

    `contexto` (o valor de `contexto`, ex. `"empresa"`) troca a ajuda por uma
    variante quando a pergunta declara `ajuda_<contexto>`. É o mesmo mecanismo
    de `show_if`: variação por convenção de sufixo, sem tabela de exceções.
    """
    q = por_id(qid)
    if not q:
        return None
    lang = idioma_valido(idioma_alvo) or "pt-BR"
    variante = f"ajuda_{contexto}" if contexto else None
    if lang == "pt-BR":
        if variante and q.get(variante):
            return dict(q, ajuda=q[variante])
        return q
    import entrevista_i18n as _i18n  # noqa: PLC0415

    en = _i18n.EN_US.get(qid) or {}
    out = dict(q)
    out["pergunta"] = en.get("pergunta") or q["pergunta"]
    # pt-BR variant first, so a question with ajuda_empresa keeps it in en-US
    # until the overlay catches up (fallback, not a crash).
    base_ajuda = q.get(variante) if variante else None
    if q.get("ajuda") or base_ajuda:
        out["ajuda"] = en.get("ajuda") or base_ajuda or q["ajuda"]
    if q.get("opcoes"):
        mapa = en.get("opcoes") or {}
        out["opcoes"] = [dict(o, label=mapa.get(o["valor"], o["label"])) for o in q["opcoes"]]
    return out


def perguntas_localizadas(idioma_alvo="pt-BR", contexto=None):
    """Todas as perguntas no idioma pedido, na ordem."""
    return [localizada(q["id"], idioma_alvo, contexto) for q in PERGUNTAS]


def idioma_valido(valor):
    """'pt', 'pt-br', 'PT-BR', 'en', 'en-us' -> 'pt-BR' | 'en-US' (ou None)."""
    if not valor:
        return None
    v = str(valor).strip().lower().replace("_", "-")
    if v.startswith("pt"):
        return "pt-BR"
    if v.startswith("en"):
        return "en-US"
    return None


def idioma(answers):
    """Idioma escolhido (ou o default pt-BR)."""
    return idioma_valido(answers.get("idioma")) or "pt-BR"


def texto(chave, idioma_alvo="pt-BR"):
    """String de UI/transcript no idioma pedido (fallback pt-BR)."""
    tabela = TERMOS.get(idioma_valido(idioma_alvo) or "pt-BR") or TERMOS["pt-BR"]
    return tabela.get(chave, TERMOS["pt-BR"].get(chave, chave))


def bloco_label(bloco, idioma_alvo="pt-BR"):
    tabela = TERMOS.get(idioma_valido(idioma_alvo) or "pt-BR") or TERMOS["pt-BR"]
    return tabela["blocos"].get(bloco, bloco)

# The five pain labels. `tip` is what the answer SOUNDS like, never something
# the host reads out loud: the client tells a story, the host classifies it.
DORES = [
    {"valor": "repetitivo", "label": "Faço sempre igual (repetitiva)",
     "tip": "faço sempre igual, de novo e de novo"},
    {"valor": "entediante", "label": "É chata e vivo adiando",
     "tip": "vivo adiando, chata, faço no automático"},
    {"valor": "demorado", "label": "Come mais tempo do que deveria",
     "tip": "come o tempo todo, leva a manhã, atrasa tudo"},
    {"valor": "frustrante", "label": "Me irrita ou dá errado",
     "tip": "me irrita, dá errado, a pessoa reclama"},
    {"valor": "dificil", "label": "É difícil — não sei bem como fazer",
     "tip": "não sei como fazer, não sei por onde começar"},
]

# Tool options carry a `cat` hint: the exact catalog name to use for the 1a
# hierarchy (what the client already has wins) and the sentence to say when
# the catalog has no equivalent. `_mcp_client_tools()` in app/processo.py
# turns the answers into `client_tools`; the hint is dropped, the catalog name
# goes through. Rationale: the MCP matches `client_tools` EXACTLY (folded
# case/accents), so passing `whatsapp` instead of `WhatsApp Business`, or
# `Chatwoot (pago: R$ 100/mês)` instead of `Chatwoot`, silently kills path 1a.
FERRAMENTAS = [
    {"valor": "whatsapp", "label": "WhatsApp", "cat": "WhatsApp Business"},
    {"valor": "instagram", "label": "Instagram"},
    {"valor": "google", "label": "Google (Docs, Sheets, Agenda)",
     "cat": ["Google Sheets", "Google Agenda"]},
    {"valor": "notion", "label": "Notion", "cat": "Notion"},
    {"valor": "planilhas", "label": "Planilhas soltas"},
    {"valor": "crm", "label": "Um CRM / sistema de vendas", "cat": "HubSpot CRM"},
    {"valor": "nenhuma", "label": "Praticamente nenhuma"},
    {"valor": "outras", "label": "Outras"},
]

FERRAMENTAS_IA = [
    {"valor": "chatgpt", "label": "ChatGPT", "cat": "ChatGPT"},
    {"valor": "gemini", "label": "Gemini"},
    {"valor": "copilot", "label": "Copilot"},
    {"valor": "claude", "label": "Claude"},
    {"valor": "nenhuma", "label": "Nenhuma ainda"},
]

CANAIS = [
    {"valor": "whatsapp", "label": "WhatsApp"},
    {"valor": "instagram", "label": "Instagram / direct"},
    {"valor": "email", "label": "E-mail"},
    {"valor": "telefone", "label": "Telefone"},
    {"valor": "presencial", "label": "Presencial"},
    {"valor": "outro", "label": "Outro"},
]

# Choices are ranges on purpose: the client never has a number, and a range is
# what the ROI calculation wants anyway (`faixa_horas_semana`).
PERGUNTAS = [
    # ── idioma ───────────────────────────────────────────────────────────────
    {
        # Deterministic, first, two options. When the caller already knows the
        # language it seeds the answer (`nova_sessao(idioma=...)`) and the
        # question is simply never shown: an answered question is skipped.
        "id": "idioma",
        "bloco": "idioma",
        "pergunta": "Em que idioma você prefere responder?",
        "ajuda": None,
        "tipo": "choice",
        "opcoes": [
            {"valor": "pt-BR", "label": "Português"},
            {"valor": "en-US", "label": "English"},
        ],
    },

    # ── perfil ───────────────────────────────────────────────────────────────
    {
        "id": "nome",
        "bloco": "perfil",
        "pergunta": "Como podemos te chamar?",
        "ajuda": "É só para eu saber com quem estou falando.",
        "tipo": "text",
        "min": 1,
    },
    {
        "id": "contexto",
        "bloco": "perfil",
        "pergunta": "Esse diagnóstico é para você ou para uma empresa/time?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "pessoa", "label": "Só para mim"},
            {"valor": "empresa", "label": "Para uma empresa ou time"},
        ],
    },
    {
        "id": "ramo",
        "bloco": "perfil",
        "pergunta": "O que você (ou o time) faz no dia a dia?",
        "ajuda": "Ex.: loja de doces, agência de marketing, consultoria, curso online.",
        "tipo": "text",
        "multiline": True,
        "min": 3,
    },
    {
        "id": "experiencia",
        "bloco": "perfil",
        "pergunta": "Como você se considera no uso de ferramentas digitais?",
        "ajuda": "Isso me ajuda a recomendar ferramentas no seu nível — sem te empurrar coisa avançada.",
        "tipo": "choice",
        "opcoes": [
            {"valor": "iniciante", "label": "Iniciante (uso o básico)"},
            {"valor": "intermediario", "label": "Intermediário (me viro bem)"},
            {"valor": "avancado", "label": "Avançado (gosto de configurar)"},
        ],
    },
    {
        "id": "time",
        "bloco": "perfil",
        "pergunta": "Quantas pessoas trabalham nisso com você?",
        "tipo": "choice",
        "show_if": {"contexto": ["empresa"]},
        "opcoes": [
            {"valor": "2-5", "label": "2 a 5 pessoas"},
            {"valor": "6-15", "label": "6 a 15 pessoas"},
            {"valor": "16-50", "label": "16 a 50 pessoas"},
            {"valor": "50+", "label": "Mais de 50"},
        ],
    },
    {
        "id": "apoio_tecnico",
        "bloco": "perfil",
        "pergunta": "Tem alguém que pode ajudar a configurar ferramentas, se precisar?",
        "ajuda": "Pode ser pessoa técnica, um freelancer, uma agência ou alguém do time.",
        "tipo": "choice",
        "opcoes": [
            {"valor": "sim", "label": "Sim, tenho com quem contar"},
            {"valor": "talvez", "label": "Talvez, precisaria ver"},
            {"valor": "nao", "label": "Não, prefiro resolver sozinho"},
        ],
    },
    {
        "id": "region",
        "bloco": "perfil",
        "pergunta": "Em que país você atende e recebe pagamento?",
        "ajuda": "Isso evita eu recomendar ferramenta que não funciona fora do Brasil.",
        "tipo": "choice",
        "opcoes": [
            {"valor": "BR", "label": "Brasil"},
            {"valor": "US", "label": "Estados Unidos"},
            {"valor": "EU", "label": "Europa"},
            {"valor": "outro", "label": "Outro país"},
        ],
    },
    {
        "id": "ferramentas",
        "bloco": "perfil",
        "pergunta": "Quais dessas ferramentas vocês já usam hoje?",
        "ajuda": "Marque o que realmente faz parte do dia a dia. Isso evita eu recomendar o que você já tem.",
        "tipo": "multi",
        "opcoes": FERRAMENTAS,
    },
    {
        "id": "ferramentas_ia",
        "bloco": "perfil",
        "pergunta": "E de IA, você já usa alguma?",
        "ajuda": "Se não usa nenhuma, tudo bem — é só para eu partir do que você já tem.",
        "tipo": "multi",
        "opcoes": FERRAMENTAS_IA,
    },
    {
        # The gap this closes: the free win nobody mentions is switching off or
        # consolidating what is already on the card. Asked right after "what do
        # you use" because that is when the client remembers the subscriptions.
        "id": "ferramentas_pagas",
        "bloco": "perfil",
        "pergunta": "Quais dessas (ou outras) você paga todo mês? Quanto, mais ou menos?",
        "ajuda": "Se não paga nenhuma, escreve 'nenhuma'. Serve para eu não te vender "
                 "o que você já tem — e para achar o que dá para cortar.",
        "tipo": "text",
        "multiline": True,
        "min": 3,
    },
    {
        "id": "canal",
        "bloco": "perfil",
        "pergunta": "Como vocês atendem as pessoas hoje?",
        "tipo": "multi",
        "opcoes": CANAIS,
    },
    {
        "id": "horas_manuais",
        "bloco": "perfil",
        "pergunta": "Num dia comum, quanto tempo se perde com tarefas manuais e repetitivas?",
        "ajuda": "Responder mensagem, copiar dado de um lugar pro outro, montar relatório, cobrar.",
        "tipo": "choice",
        "opcoes": [
            {"valor": "menos_30min", "label": "Menos de 30 min por dia"},
            {"valor": "1-2h", "label": "1 a 2 horas por dia"},
            {"valor": "2-4h", "label": "2 a 4 horas por dia"},
            {"valor": "4h+", "label": "Mais de 4 horas por dia"},
            {"valor": "nao_sei", "label": "Não sei dizer"},
        ],
    },
    {
        "id": "orcamento",
        "bloco": "perfil",
        "pergunta": "Se uma ferramenta resolvesse, quanto você toparia investir por mês?",
        "ajuda": "Pode dizer 'zero' — aí eu priorizo o que é grátis.",
        "tipo": "choice",
        "opcoes": [
            {"valor": "zero", "label": "Zero (só grátis)"},
            {"valor": "ate50", "label": "Até ~R$ 50/mês"},
            {"valor": "ate200", "label": "Até ~R$ 200/mês"},
            {"valor": "200mais", "label": "Mais de R$ 200/mês"},
            {"valor": "nao_sei", "label": "Ainda não sei"},
        ],
    },

    # ── fluxo ────────────────────────────────────────────────────────────────
    {
        "id": "area",
        "bloco": "fluxo",
        "pergunta": "Em que parte do trabalho mais aperta?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "aquisicao", "label": "Aquisição e vendas"},
            {"valor": "atendimento", "label": "Atendimento a quem já compra"},
            {"valor": "entrega", "label": "Entrega / operação"},
            {"valor": "financeiro", "label": "Financeiro e administrativo"},
            {"valor": "conteudo", "label": "Conteúdo e marketing"},
            {"valor": "pessoas", "label": "Gestão de pessoas"},
            {"valor": "outra", "label": "Outra"},
        ],
    },
    {
        "id": "processo",
        "bloco": "fluxo",
        "pergunta": "Me conta um dia típico dessa parte, do começo ao fim. "
                    "O que acontece primeiro, o que vem depois?",
        "ajuda": "Sem se preocupar em organizar. Escreve do jeito que sai, "
                 "como se estivesse me explicando por áudio.",
        "tipo": "text",
        "multiline": True,
        "min": 20,
    },

    # ── dor ──────────────────────────────────────────────────────────────────
    {
        "id": "tarefa_tipo",
        "bloco": "dor",
        "pergunta": "Pensando na tarefa que mais pesa: o que mais te incomoda nela?",
        "ajuda": "Escolha o que mais se parece — não tem certo nem errado.",
        "tipo": "choice",
        "opcoes": DORES,
    },
    {
        "id": "tarefa_chata",
        "bloco": "dor",
        "pergunta": "Qual tarefa você faz no automático, de tanto repetir, "
                    "e que não agrega nada novo?",
        "tipo": "text",
        "multiline": True,
        "min": 5,
    },
    {
        # The critical-incident question. A typical day gives you the shape;
        # one real occurrence gives you the steps, the tools in each step and
        # the place it breaks. Prefer a fact over a hypothesis, always.
        "id": "ultima_vez",
        "bloco": "dor",
        "pergunta": "Conta a última vez que isso aconteceu, do começo ao fim. "
                    "O que disparou, o que você fez, onde buscou a informação?",
        "ajuda": "Uma vez só, a mais recente. Detalhe vale mais que resumo.",
        "tipo": "text",
        "multiline": True,
        "min": 20,
    },
    {
        # Where the process comes from: 1 = a process that exists today,
        # 2 = something to build. Flips `fluxo_atual_e_processo_desejado` in the
        # report schema, which relaxes the "first/last step must be confirmed"
        # validator. Without this question the host assumes 1 and gets stuck.
        "id": "processo_existe",
        "bloco": "dor",
        "pergunta": "O que você quer resolver existe hoje do seu jeito, "
                    "ou ainda não existe (você quer começar a fazer)?",
        "ajuda": "Se existe e é mal feito, escolha a primeira. "
                 "Se é algo novo, escolha a segunda.",
        "tipo": "choice",
        "opcoes": [
            {"valor": "existe", "label": "Já existe, só é mal feito"},
            {"valor": "novo", "label": "Ainda não existe — quero construir"},
        ],
    },
    {
        "id": "frequencia",
        "bloco": "dor",
        "pergunta": "Com que frequência essa tarefa acontece?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "varias_dia", "label": "Várias vezes por dia"},
            {"valor": "todo_dia", "label": "Todo dia"},
            {"valor": "algumas_semana", "label": "Algumas vezes por semana"},
            {"valor": "semanal", "label": "Uma vez por semana"},
            {"valor": "mensal", "label": "Uma vez por mês ou menos"},
        ],
    },
    {
        "id": "tempo_por_vez",
        "bloco": "dor",
        "pergunta": "Quanto tempo essa tarefa leva cada vez?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "menos_5min", "label": "Menos de 5 min"},
            {"valor": "5-15min", "label": "5 a 15 min"},
            {"valor": "15-30min", "label": "15 a 30 min"},
            {"valor": "30-60min", "label": "30 a 60 min"},
            {"valor": "1h+", "label": "Mais de 1 hora"},
        ],
    },
    {
        "id": "quem_faz",
        "bloco": "dor",
        "pergunta": "Quem faz isso hoje?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "so_eu", "label": "Só eu"},
            {"valor": "outra_pessoa", "label": "Outra pessoa do time"},
            {"valor": "varias", "label": "Várias pessoas"},
            {"valor": "depende", "label": "Depende do dia"},
        ],
    },
    {
        # Handoff + approval, the two things that decide whether a process can
        # be automated at all. `turvez` client intake asks exactly these two.
        "id": "aprovacao",
        "bloco": "dor",
        "pergunta": "Quando fica pronto, alguém confere ou aprova antes de sair / "
                    "de virar oficial?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "nao", "label": "Não, eu mesmo termino e pronto"},
            {"valor": "confiro", "label": "Eu confiro, mas contra mim mesmo"},
            {"valor": "outra_pessoa", "label": "Outra pessoa confere/aprova"},
            {"valor": "varia", "label": "Depende do caso"},
        ],
    },
    {
        "id": "taxa_erro",
        "bloco": "dor",
        "pergunta": "De cada 10 vezes que você faz isso, quantas dão errado "
                    "ou precisam ser refeitas?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "quase_nunca", "label": "Quase nunca (0 a 1)"},
            {"valor": "as_vezes", "label": "Às vezes (2 a 3)"},
            {"valor": "frequente", "label": "Frequente (4 a 6)"},
            {"valor": "muito", "label": "Quase sempre (7 a 10)"},
            {"valor": "nao_sei", "label": "Não sei dizer"},
        ],
    },
    {
        "id": "errar_custa",
        "bloco": "dor",
        "pergunta": "Quando isso dá errado, o que acontece?",
        "tipo": "choice",
        "opcoes": [
            {"valor": "nada", "label": "Quase nada, sigo em frente"},
            {"valor": "percebem", "label": "Quem compra percebe ou reclama"},
            {"valor": "dinheiro", "label": "Perco dinheiro ou prazo"},
            {"valor": "retrabalho", "label": "Gera retrabalho sério"},
            {"valor": "evito", "label": "Prefiro nem pensar nisso"},
        ],
    },
    {
        "id": "apagar_uma",
        "bloco": "dor",
        "pergunta": "Se você pudesse apagar UMA tarefa da sua semana, qual seria?",
        "ajuda": "A primeira que vier à cabeça costuma ser a certa.",
        "tipo": "text",
        "multiline": True,
        "min": 5,
    },
    {
        "id": "ja_tentou",
        "bloco": "dor",
        "pergunta": "Você já tentou resolver isso de algum jeito? O que já usou ou tentou?",
        "ajuda": "Se nunca tentou, escreve só 'nunca tentei'.",
        "tipo": "text",
        "multiline": True,
        "min": 3,
    },
    {
        # O limite do SISTEMA, não o custo do erro para quem faz. `errar_custa`
        # pergunta o que dói quando erra; esta pergunta o que não pode
        # acontecer quando ninguém confere. É a única que produz a coluna de
        # governança e a que decide `aprovacao`/`travas` no fieldbook.
        # `show_if` empresa: no modo pessoa não existe "sistema sem alguém
        # conferindo", e a pergunta soaria artificial para um MEI.
        "id": "governanca_limite",
        "bloco": "dor",
        "pergunta": "O que não pode dar errado quando isso for feito por um "
                    "sistema, sem alguém conferindo antes?",
        "ajuda": "Pense no que daria problema de verdade: informação sigilosa, "
                 "uma regra da empresa, alguém sendo tratado de forma errada.",
        "tipo": "text",
        "multiline": True,
        "min": 5,
        "show_if": {"contexto": ["empresa"]},
    },
    {
        "id": "travas",
        "bloco": "dor",
        "pergunta": "O que te impede de resolver isso hoje?",
        "tipo": "multi",
        "opcoes": [
            {"valor": "nao_sei", "label": "Não sei por onde começar"},
            {"valor": "tempo", "label": "Falta de tempo"},
            {"valor": "dinheiro", "label": "Falta de dinheiro"},
            {"valor": "tecnico", "label": "Não tenho apoio técnico"},
            {"valor": "ja_tentei", "label": "Já tentei e não funcionou"},
            {"valor": "outra", "label": "Outra"},
        ],
    },

    # ── fechamento ───────────────────────────────────────────────────────────
    {
        "id": "nome_capa",
        "bloco": "fechamento",
        "pergunta": "Que nome deve aparecer na capa do relatório?",
        "ajuda": "Pode ser seu nome, o nome do projeto ou o da empresa.",
        "tipo": "text",
        "min": 1,
    },
    {
        # O texto muda com o contexto porque a promessa muda. No modo `pessoa`
        # (self-service) quem responde e quem recebe o relatorio sao a mesma
        # pessoa, entao "ficam so comigo" e verdade. No modo `empresa` quem
        # responde pode ser um entrevistado de terceiro e o dono do dado e a
        # empresa: a mesma frase vira afirmacao falsa. Uma variante de string,
        # nao uma pergunta nova.
        "id": "consentimento",
        "bloco": "fechamento",
        "pergunta": "Posso usar suas respostas para montar o relatório agora?",
        "ajuda": "Elas ficam só comigo e são usadas para gerar o seu mapa.",
        "ajuda_empresa": (
            "Elas entram no mapa do processo e ficam com quem conduziu esta "
            "entrevista. O mapa é o que essa pessoa leva para a empresa; "
            "não é publicado nem usado para outra finalidade."
        ),
        "tipo": "choice",
        "opcoes": [
            {"valor": "sim", "label": "Sim, pode montar"},
            {"valor": "nao", "label": "Agora não"},
        ],
    },
]

# ── derived: catalogue mapping ───────────────────────────────────────────────

# Which answer value maps to which `recommend` argument. Kept next to the
# questions so a new question cannot forget its consumer.
PROFILE_MAP = {"iniciante": "Iniciante", "intermediario": "Intermediario",
               "avancado": "Avancado"}

# Answer value -> max_cost in the currency the client quoted (BRL). The MCP
# compares against the catalog's own monthly prices; 0 means free only.
MAX_COST_MAP = {"zero": 0, "ate50": 50, "ate200": 200, "200mais": 1000}

# Tag hint from `area`: narrows the recommendation. Only values that map to a
# tag that actually EXISTS in references/ferramentas/tag_taxonomy.json are
# here — a made-up tag silently returns nothing. `financeiro`, `pessoas` and
# `outra` are absent on purpose: no matching tag, so the MCP infers from the
# pain text, which is the better guess. `check_entrevista.py` asserts every
# value here exists in the taxonomy.
AREA_TAG_MAP = {"aquisicao": "Sales", "atendimento": "Atendimento",
                "entrega": "Automação", "conteudo": "Marketing"}

# Answers that make the flow a greenfield (process to build, not to fix).
GREENFIELD = {"novo"}


# ── prose parity: one anchor phrase per question ────────────────────────────
#
# `plugin/skills/degustia-diagnostico/SKILL.md` is the interview as an MCP host
# reads it (prose, not a form). It cannot be generated: an LLM host needs the
# *why* and the conversational technique, not a data dump. So parity is checked
# the narrow way — every question here must leave a trace in the prose, and
# every trace must match a question. `check_entrevista.py` enforces both sides,
# which is how the ~8 drifts that motivated this module stay fixed (the prose
# asked for the country, the recent example and the approval path; the form
# asked for none of them).
PROSA_ANCORA = {
    "idioma": "em que idioma você prefere responder",
    "nome": "como te chamar",
    "contexto": "é você ou empresa/time",
    "ramo": "o que faz (ramo)",
    "experiencia": "experiência com tecnologia",
    "time": "quantas pessoas",
    "apoio_tecnico": "apoio técnico",
    "region": "`region`",
    "ferramentas": "ferramentas que já usa",
    "ferramentas_ia": "de **IA**",
    "ferramentas_pagas": "quais dessas você paga hoje",
    "canal": "como atende clientes",
    "horas_manuais": "tempo por dia em tarefa manual",
    "orcamento": "`max_cost`",
    "area": "parte do trabalho mais aperta",
    "processo": "dia típico",
    "tarefa_tipo": "classifique nas 5 dores",
    "tarefa_chata": "não agrega nada novo",
    "ultima_vez": "conta a última vez",
    "processo_existe": "já existe hoje",
    "frequencia": "frequência",
    "tempo_por_vez": "tempo por vez",
    "quem_faz": "quem faz",
    "aprovacao": "quem confere ou aprova",
    "taxa_erro": "taxa de erro",
    "errar_custa": "custa quando erra",
    "apagar_uma": "apagar UMA tarefa",
    "ja_tentou": "já tentou resolver",
    "travas": "o que trava",
    "governanca_limite": "o que não pode dar errado",
    "nome_capa": "nome para a capa",
    "consentimento": "consentimento",
}


def por_id(qid):
    """Devolve a pergunta pelo id (ou None)."""
    for q in PERGUNTAS:
        if q["id"] == qid:
            return q
    return None


def catalogo_de(valor, campo):
    """Nome(s) exato(s) no catálogo para um valor respondido, ou [].

    `campo` é o id da pergunta multi (ferramentas, ferramentas_ia). Devolve a
    lista pronta para `client_tools` — nunca o rótulo da entrevista.
    """
    for q in PERGUNTAS:
        if q["id"] != campo:
            continue
        for op in q.get("opcoes", []):
            if op["valor"] != valor:
                continue
            cat = op.get("cat")
            if not cat:
                return []
            return cat if isinstance(cat, list) else [cat]
    return []


def rotulo(qid, valor, idioma_alvo="pt-BR"):
    """Texto humano de uma resposta (slug -> label), no idioma pedido.

    Aceita lista ou valor solto também nas perguntas multi: chamar
    `rotulo("ferramentas", "whatsapp")` devolve o label de UM valor, e
    `rotulo("ferramentas", ["whatsapp", "google"])` devolve os dois separados
    por vírgula. (Antes a versão multi iterava a string e saía "w, h, a, t...".)
    """
    q = localizada(qid, idioma_alvo)
    if not q:
        return str(valor)
    opcoes = {o["valor"]: o["label"] for o in q.get("opcoes", [])}
    if isinstance(valor, (list, tuple)):
        return ", ".join(opcoes.get(v, str(v)) for v in valor)
    return opcoes.get(valor, str(valor))

# ── derived `recommend` arguments ──────────────────────────────────────────
# Vivem aqui (e não no web-agent) porque são a tradução "respostas -> argumentos
# do recommend" e o MCP precisa do mesmo mapeamento para o `processo.json`.
# Duas cópias divergiriam em silêncio: o app mandaria uma tag e o MCP outra.

def profile(answers):
    """`Iniciante` | `Intermediario` | `Avancado` — the `recommend` profile."""
    return PROFILE_MAP.get(answers.get("experiencia"), "Iniciante")


def region(answers):
    """País do cliente — `recommend` region. Default BR (o serviço é BR-first)."""
    return answers.get("region") or "BR"


def max_cost(answers):
    """Orçamento mensal aceito — `recommend` max_cost."""
    return MAX_COST_MAP.get(answers.get("orcamento"), 1000)


def area_tag(answers):
    """Tag do catálogo sugerida pela área; `None` = deixe o MCP inferir."""
    return AREA_TAG_MAP.get(answers.get("area"))


def client_tools(answers):
    """`client_tools` com os nomes EXATOS do catálogo (nunca os rótulos).

    O MCP casa `client_tools` literalmente: `whatsapp` ou
    `Chatwoot (pago: R$ 100/mês)` não casam e a hierarquia 1a morre em silêncio.
    Ferramenta respondida que o catálogo não conhece é OMITIDA.
    """
    nomes = []
    vistos = set()
    for campo in ("ferramentas", "ferramentas_ia"):
        for valor in answers.get(campo) or []:
            for nome in catalogo_de(valor, campo):
                chave = nome.strip().lower()
                if chave and chave not in vistos:
                    vistos.add(chave)
                    nomes.append(nome)
    return nomes


def greenfield(answers):
    """True quando o processo é para construir (`fluxo_atual_e_processo_desejado`)."""
    return answers.get("processo_existe") in GREENFIELD


def assinaturas(answers):
    """Texto cru de "o que você paga hoje" (entra no base_calculo do relatório)."""
    return (answers.get("ferramentas_pagas") or "").strip()
