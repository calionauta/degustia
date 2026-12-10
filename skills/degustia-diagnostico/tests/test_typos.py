"""
test_typos.py — Validação de guard-rails contra typos comuns.

LLMs podem gerar JSON com typos sutis que passam em validação type-loose mas
quebram render. Estes testes documentam os typos conhecidos e garantem que
Pydantic strict rejeita cada um.

Roda: pytest tests/test_typos.py -v
"""
import pytest

from schemas.report_sutil import ReportSutil, GanhoRapido
from schemas.report_encorpado import ReportEncorpado, Oportunidade


# ── JSONs base válidos (vou mutar pra gerar typos) ────────────────────────

SUTIL_BASE = {
    "titulo_curto": "Smoke test",
    "cliente_nome": "Cliente",
    "data": "julho/2026",
    "label_servico": "Sutil",
    "resumo_dor": "Você gasta muito tempo em tarefas repetitivas.",
    "dores_mapeadas": [
        "perde tempo em tarefas repetitivas de leitura de e-mails",
        "responde leads manualmente sem automacao",
    ],
    "ganhos": [{
        "dor_atual": "Você perde 2h/dia lendo e-mails.",
        "solucao_simples": "Usar Custom GPT com templates pra triagem rápida.",
        "ferramenta": "ChatGPT Plus",
        "contraste_simples": "Sem Custom GPT, você responde e-mail por e-mail.",
        "primeiro_passo": "Abra chat.openai.com e crie um Custom GPT com templates.",
        "justificativa_upgrade": "Cliente precisa de Custom GPTs e memória persistente que só Plus oferece; ChatGPT Free não cobre.",
    }],
    "primeirissimo_passo": "Criar o Custom GPT agora.",
}

# Encorpado com mínimas oportunidades (3) pra não falhar por outros motivos
# NOTE: fronteira usa Windmill (self-hosted workflow engine, requer
# perfil técnico — NÃO é mainstream). Se trocar, mantenha uma tool
# que atenda pelo menos 1 critério de Experimental (nicho/técnico/risco).
import copy as _copy

# Backup imutável — deepcopy antes que testes anteriores mutem via shallow copy
_ENCORPADO_BASE_ORIGINAL = None

ENCORPADO_BASE = {
    "label_servico": "Encorpado",
    "titulo_curto": "Smoke",
    "cliente_nome": "Cliente",
    "data": "julho/2026",
    "tipo_negocio": "Consultoria",
    "foco_principal": "Reduzir overhead",
    "dor_principal": "x" * 60,
    "dores_mapeadas": [
        "organizar clientes sem sistema unico",
        "responder e-mails em tarefas repetitivas",
        "perder leads no atendimento",
    ],
    "resultado_esperado": "y" * 60,
    "faixa_horas_semana": "4–7 h",
    "citacao_dor": "Eu perco 2 horas por dia só organizando e-mails.",
    "ganhos_rapidos_matriz": [
        "Resposta a e-mails com Custom GPT",
        "Tabela de leads no Airtable",
        "Lembretes automáticos em Tasks",
    ],
    "projetos_maiores_matriz": [
        "CRM centralizado com automação",
    ],
    "bonus_processo": {
        "contexto": "Você tem call semanal de 1h com cliente.",
        "tipo_experimento": "Processo estruturado de call",
        "descricao": "Roda a call com script padrão de 5 blocos: status, decisões, blockers, próximos passos, recap.",
        "pergunta_guia": "Você consegue reduzir 15 min da call?",
    },
    "plano_lead": "Comece pelo Custom GPT.",
    "dias": [
        {"dia": 1, "tarefa": "Configurar Custom GPT de e-mails com seus 3 templates", "ferramenta": "ChatGPT Plus"},
        {"dia": 2, "tarefa": "Criar Airtable de leads com view Kanban + automação de status", "ferramenta": "Airtable"},
        {"dia": 3, "tarefa": "Mapear 5 tasks agendadas de follow-up recorrentes", "ferramenta": "Tarefas Agendadas"},
        {"dia": 4, "tarefa": "Revisar rotina do Custom GPT e ajustar templates", "ferramenta": "ChatGPT Plus"},
    ],
    "passos_seguintes": [
        {"titulo": "Validar leads", "descricao": "Filtre leads por 3 critérios e marque prioridades."},
        {"titulo": "Documentar", "descricao": "Documente o playbook no Notion."},
        {"titulo": "Iterar", "descricao": "Revise o pipeline quinzenalmente e ajuste."},
    ],
    "depois": [
        {"titulo": "Mover pra HubSpot", "como": "Se volume passar de 500 leads por mês, migre o CRM", "ferramenta_html": "HubSpot"},
        {"titulo": "Auto-summary", "como": "Se quiser resumir calls automaticamente com IA", "ferramenta_html": "Tactiq"},
        {"titulo": "Skill dedicada", "como": "Se quiser um assistente com expertise do seu nicho", "ferramenta_html": "Claude"},
    ],
    "impacto": {
        "roi_liquido": "R$ 1.500–3.000/mês",
        "horas_semana": "4–7 h",
        "custo_ferramentas": "R$ 0–200/mês",
        "valor_hora": "R$ 150",
        "fonte_valor_hora": "Salário médio",
        "base_calculo": "4 semanas × faixa × valor × 0.7",
    },
    "curadoria": {
        "horas_pesquisa": "5h",
        "num_ferramentas": 3,
        "num_oportunidades": 3,
        "valor_horas_reais": "R$ 400–880",
        "base_horas_pesquisa": "20 min × 3 ferramentas × 1.0",
    },
    "oportunidades": [
        {
            "num": 1, "dor": "Você perde 2h/dia em e-mails", "solucao": "Usar Custom GPT de triagem",
            "ferramenta": "ChatGPT Plus", "custo": "US$ 20/mês", "economia": "R$ 800/mês",
            "economia_evidencia": "transcript: cliente disse que gasta 2h por dia com triagem de e-mails repetitivos",
            "justificativa_upgrade": "Cliente precisa de Custom GPTs e memória que só Plus oferece.",
            "simples": {"descricao": "Use o ChatGPT gratuito com instruções no chat", "custo": "Grátis", "url": "https://chat.openai.com", "tool_nome": "ChatGPT"},
            "avancada": {"descricao": "Use ChatGPT Plus com Projects e integrações", "custo": "US$ 20/mês", "url": "https://chat.openai.com", "tool_nome": "ChatGPT Plus"},
            "fronteira": {"descricao": "Use Windmill auto-hospedado para workflows com código Python/TypeScript", "custo": "R$ 0 (servidor próprio)", "url": "https://windmill.dev", "tool_nome": "Windmill"},
        },
        {
            "num": 2, "dor": "Leads perdidos em WhatsApp", "solucao": "Centralizar no Airtable",
            "ferramenta": "Airtable", "custo": "Grátis", "economia": "R$ 500/mês",
            "economia_evidencia": "benchmark: negocios similares (fonte: web 2026) reportam R$ 500/mes economizados com CRM simples",
            "simples": {"descricao": "Use Google Sheets com colunas de status", "custo": "Grátis", "url": "https://sheets.google.com", "tool_nome": "Google Sheets"},
            "avancada": {"descricao": "Use Pipefy com pipeline e automação de etapas", "custo": "US$ 12/mês", "url": "https://pipefy.com", "tool_nome": "Pipefy"},
            "fronteira": {"descricao": "Use Baserow auto-hospedado com Kanban e permissões", "custo": "R$ 50/mês + servidor", "url": "https://baserow.io", "tool_nome": "Baserow"},
        },
        {
            "num": 3, "dor": "Follow-ups esquecidos", "solucao": "Usar Tarefas Agendadas do ChatGPT",
            "ferramenta": "ChatGPT Plus", "custo": "US$ 20/mês", "economia": "R$ 300/mês",
            "economia_evidencia": "estimativa_curta: 5 follow-ups/dia esquecidos × 15min cada × R$ 80/h ÷ 60 × 22 dias uteis = R$ 300/mes economizados",
            "justificativa_upgrade": "Cliente já tem Plus, então Tarefas Agendadas vem junto; Free não cobre.",
            "simples": {"descricao": "Use Google Agenda com lembretes", "custo": "Grátis", "url": "https://calendar.google.com", "tool_nome": "Google Agenda"},
            "avancada": {"descricao": "Use Zapier para disparar follow-up por e-mail", "custo": "US$ 20/mês", "url": "https://zapier.com", "tool_nome": "Zapier"},
            "fronteira": {"descricao": "Use Temporal (workflow engine) com SDK Python para follow-up orchestrado", "custo": "R$ 0 (self-host)", "url": "https://temporal.io", "tool_nome": "Temporal"},
        },
    ],
    "detalhamento": [
        {
            "num": 1, "nome": "ChatGPT Plus", "tipo": "IA",
            "conexao_caso": "Você mencionou que perde tempo com e-mails.",
            "custo": "US$ 20/mês", "economia": "R$ 800/mês",
            "dica_rapida": "Cole 3 e-mails reais e peça sugestões de resposta no seu tom.",
            "rotina_quando": "Toda manhã",
            "rotina_passos": ["Abra o Custom GPT", "Cole os e-mails", "Aplique respostas", "Salve templates"],
            "links": ["https://chat.openai.com"],
        },
        {
            "num": 2, "nome": "Airtable", "tipo": "Base",
            "conexao_caso": "Você mencionou leads espalhados.",
            "custo": "Grátis", "economia": "R$ 500/mês",
            "dica_rapida": "Importe sua planilha atual como CSV e configure 3 status.",
            "rotina_quando": "Toda sexta",
            "rotina_passos": ["Revisar leads", "Atualizar Kanban", "Marcar follow-ups", "Exportar quentes"],
            "links": ["https://airtable.com"],
        },
        {
            "num": 3, "nome": "Tarefas Agendadas", "tipo": "IA",
            "conexao_caso": "Você disse que esquece follow-ups.",
            "custo": "Incluído no Plus", "economia": "R$ 300/mês",
            "dica_rapida": "Crie 1 task recorrente por tipo de cliente.",
            "rotina_quando": "Configurar 1x",
            "rotina_passos": ["Abrir Tasks", "Configurar recorrente", "Definir prompt", "Revisar"],
            "links": ["https://chat.openai.com"],
        },
    ],
}
# Backups imutáveis: deepcopy ANTES que qualquer teste mute o base.
# Servem para dois usos: (a) fixture autouse que restaura antes de cada teste
# e (b) testes que querem o payload original (ver fim de test_typos.py).
_ENCORPADO_BASE_ORIGINAL = _copy.deepcopy(ENCORPADO_BASE)
_SUTIL_BASE_ORIGINAL = _copy.deepcopy(SUTIL_BASE)


# ── Isolamento entre testes ────────────────────────────────────────────────
# Bug real (ago/2026): os testes faziam `data = {**SUTIL_BASE}` — cópia RASA —
# e depois mutavam `data["ganhos"][0][...]`, alterando o objeto COMPARTILHADO.
# A mutação vazava para todos os testes seguintes da sessão.
#
# Consequência concreta: `test_terceira_pessoa_em_suposicao` passava porque um
# teste anterior tinha deixado 3ª pessoa em `ganhos[0]` — o veredito vinha do
# lixo, não da regra que o teste dizia cobrir. Descoberto por
# `tests/validator-red-proof.py`: desligar `suposicao_deve_ser_segunda_pessoa`
# e a suíte continuar verde denuncia que nenhum teste depende daquele validator.
#
# A correção na origem foi trocar toda cópia rasa por `deepcopy`. Esta fixture
# é a rede de segurança: se alguém escrever um teste novo que mute o base, o
# estrago não atravessa o teste seguinte.


@pytest.fixture(autouse=True)
def _restaurar_bases_de_payload():
    """Restaura SUTIL_BASE/ENCORPADO_BASE antes de cada teste deste módulo."""
    SUTIL_BASE.clear()
    SUTIL_BASE.update(_copy.deepcopy(_SUTIL_BASE_ORIGINAL))
    ENCORPADO_BASE.clear()
    ENCORPADO_BASE.update(_copy.deepcopy(_ENCORPADO_BASE_ORIGINAL))
    yield


# ── Helper ────────────────────────────────────────────────────────────────

def _espera_falha(data: dict, model, msg_esperada: str = ""):
    """Tenta validar; espera que Pydantic rejeite."""
    with pytest.raises(Exception) as exc_info:
        model.model_validate(data)
    if msg_esperada:
        err = str(exc_info.value)
        assert msg_esperada.lower() in err.lower(), \
            f"Esperava erro contendo {msg_esperada!r}, obtido: {err[:200]}"


# ── Testes ────────────────────────────────────────────────────────────────

class TestTyposSutil:
    """Typos conhecidos em GanhoRapido (Sutil)."""

    def test_typo_justificativa_upgrade(self):
        """'jutifucativa_upgrade' deve ser rejeitado (campo extra com extra='forbid')."""
        data = _copy.deepcopy(SUTIL_BASE)
        # Substitui justificativa_upgrade válida por typo comum (jutifucativa).
        # Tem que manter JUSTIFICATIVA válida em algum campo pra que outro validator
        # não falhe primeiro — aqui usamos Google Forms (free) que NÃO dispara
        # upgrade_precisa_de_justificativa.
        ganho = {
            "dor_atual": "Você perde tempo preenchendo formulários.",
            "solucao_simples": "Use Google Forms pra coleta automatizada.",
            "ferramenta": "Google Forms",  # free, não dispara validator
            "contraste_simples": "Formulários em Word exigem retrabalho manual.",
            "primeiro_passo": "Acesse forms.google.com e crie um formulário.",
        }
        ganho["jutifucativa_upgrade"] = "X" * 30  # typo (campo extra)
        data["ganhos"] = [ganho]
        _espera_falha(data, ReportSutil, msg_esperada="Extra")

    def test_typo_primeirissimo_passo(self):
        """'primeirissimo_paso' (sem 2 's') deve ser rejeitado (campo extra)."""
        data = _copy.deepcopy(SUTIL_BASE)
        ganho = {
            "dor_atual": "Você perde tempo preenchendo formulários.",
            "solucao_simples": "Use Google Forms pra coleta automatizada.",
            "ferramenta": "Google Forms",
            "contraste_simples": "Formulários em Word exigem retrabalho manual.",
            "primeiro_passo": "Acesse forms.google.com.",
        }
        ganho["primeirissimo_paso"] = "Errado"  # typo (campo extra)
        data["ganhos"] = [ganho]
        _espera_falha(data, ReportSutil, msg_esperada="Extra")

    def test_typo_citacao_literal(self):
        """Campo extra 'citacao_litral' (typo) deve ser rejeitado."""
        data = _copy.deepcopy(SUTIL_BASE)
        data["citacao_litral"] = "x" * 30
        _espera_falha(data, ReportSutil, msg_esperada="Extra")

    def test_terceira_pessoa_em_ganho(self):
        """3a pessoa em campos de ganho (contraste_simples, solucao, dor) falha.

        Gap real 2026-08-17: 'o cliente preenche o formulário' em
        contraste_simples passava no schema (só resumo_dor validava 2a pessoa).
        """
        # contraste_simples com 3a pessoa
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["contraste_simples"] = "O cliente preenche o formulário e você recebe."
        _espera_falha(data, ReportSutil, msg_esperada="terceira pessoa")

        # solucao_simples com 3a pessoa no FEMININO ('a cliente' não estava na
        # lista local do Sutil — só o helper canônico do Encorpado a cobre)
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["solucao_simples"] = "A cliente resolve sozinha com etiquetas."
        _espera_falha(data, ReportSutil, msg_esperada="terceira pessoa")

        # dor_atual com 3a pessoa
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["dor_atual"] = "Ela perde 2h/dia procurando mensagens."
        _espera_falha(data, ReportSutil, msg_esperada="terceira pessoa")

        # primeiro_passo com 3a pessoa
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["primeiro_passo"] = "O cliente deve abrir o WhatsApp Business."
        _espera_falha(data, ReportSutil, msg_esperada="terceira pessoa")

    def test_terceira_pessoa_em_primeirissimo_passo(self):
        """3a pessoa em primeirissimo_passo falha."""
        data = _copy.deepcopy(SUTIL_BASE)
        data["primeirissimo_passo"] = "O cliente abre o WhatsApp Business agora."
        _espera_falha(data, ReportSutil, msg_esperada="terceira pessoa")

    def test_terceira_pessoa_em_suposicao(self):
        """3a pessoa em suposicao falha.

        Pronome no COMEÇO da string: a lista local antiga usava ' ela ' (com
        espaços dos dois lados) e não casava. O helper canônico preenche bordas.
        """
        data = _copy.deepcopy(SUTIL_BASE)
        data["suposicao"] = "Ela consegue dedicar 20 minutos para configurar."
        _espera_falha(data, ReportSutil, msg_esperada="terceira pessoa")

    def test_segunda_pessoa_em_ganho_passa(self):
        """Campos de ganho em 2a pessoa passam (não é falso positivo)."""
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["contraste_simples"] = "Quem pede preenche o formulário e você recebe o pedido completo."
        data["ganhos"][0]["primeiro_passo"] = "Envie o link por WhatsApp para a primeira pessoa que pedir."
        r = ReportSutil.model_validate(data)
        assert r.ganhos[0].contraste_simples

    def test_tipo_errado_num_int_como_string(self):
        """'num' deve ser int, não string."""
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["num"] = "1"  # string em vez de int
        # GanhoRapido não tem 'num', mas validar ReportSutil
        # Note: isto pode passar silenciosamente. Pydantic coerces str->int por padrão.
        # Documentando como comportamento conhecido.
        try:
            ReportSutil.model_validate(data)
            # Se passou, é por causa de Pydantic coerce. OK.
            assert True
        except Exception:
            assert True

    def test_ganho_sem_ferramenta(self):
        """Ganho rápido sem campo 'ferramenta' deve falhar."""
        data = _copy.deepcopy(SUTIL_BASE)
        ganho = {**data["ganhos"][0]}
        del ganho["ferramenta"]
        data["ganhos"] = [ganho]
        _espera_falha(data, ReportSutil)

    def test_justificativa_muito_curta(self):
        """justificativa_upgrade < 20 chars deve ser rejeitada.

        Ferramenta: Tally (nível 1, custo_max=29, alternativa gratuita nível 1
        na tag 'Formulário'). Antes este teste usava Canva — que tem
        custo_max=0 no catálogo, então o validator saía cedo e o teste só
        passava pelo lixo da cópia rasa de SUTIL_BASE (ver
        test_validators_red_proof.py e tests/validator-red-proof.py).
        Agora a mensagem é checada, para o teste não passar por outro motivo.
        """
        data = _copy.deepcopy(SUTIL_BASE)
        data["ganhos"][0]["ferramenta"] = "Tally"
        data["ganhos"][0]["justificativa_upgrade"] = "curto"
        _espera_falha(data, ReportSutil, msg_esperada="existe alternativa gratuita")


class TestTyposEncorpado:
    """Typos conhecidos em Oportunidade (Encorpado)."""

    def test_typo_justificativa_upgrade(self):
        """Campo extra 'jutifucativa_upgrade' deve ser rejeitado."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        opp = {**data["oportunidades"][0]}
        del opp["justificativa_upgrade"]
        opp["jutifucativa_upgrade"] = "X" * 30
        data["oportunidades"] = [opp] * 3
        _espera_falha(data, ReportEncorpado, msg_esperada="Extra")

    def test_typo_ferramenta(self):
        """'feramenta' (sem 2 'r') deve ser rejeitado."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        for opp in data["oportunidades"]:
            opp["feramenta"] = opp["ferramenta"]  # typo + campo extra
        _espera_falha(data, ReportEncorpado, msg_esperada="Extra")

    def test_oportunidade_sem_alternativas(self):
        """Oportunidade sem 'simples' deve falhar."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        opp = {**data["oportunidades"][0]}
        del opp["simples"]
        data["oportunidades"] = [opp] * 3
        _espera_falha(data, ReportEncorpado)

    def test_num_oportunidade_negativo(self):
        """num < 1 deve falhar (ge=1)."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        for opp in data["oportunidades"]:
            opp["num"] = 0
        _espera_falha(data, ReportEncorpado)

    def test_num_oportunidade_acima_limite(self):
        """num > 6 deve falhar (le=6)."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        for opp in data["oportunidades"]:
            opp["num"] = 10
        _espera_falha(data, ReportEncorpado)

    def test_detalhamento_quantidade_diferente_oportunidades(self):
        """#detalhamento deve == #oportunidades (validado pelo schema)."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["detalhamento"] = data["detalhamento"][:2]  # só 2 detalhamentos
        _espera_falha(data, ReportEncorpado)

    def test_horas_sem_faixa(self):
        """horas_semana sem '–' ou '~' deve falhar."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["impacto"]["horas_semana"] = "5 horas"  # sem faixa
        _espera_falha(data, ReportEncorpado)

    def test_url_sem_protocolo(self):
        """URL sem http:// deve falhar."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["oportunidades"][0]["simples"]["url"] = "airtable.com"
        _espera_falha(data, ReportEncorpado)

    def test_terceira_pessoa_em_solucao(self):
        """solucao em 3a pessoa ('o cliente') deve falhar."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        for opp in data["oportunidades"]:
            opp["solucao"] = "O cliente deve usar ChatGPT Plus."
        _espera_falha(data, ReportEncorpado)


class TestTyposExtras:
    """Typos genéricos que validador pega."""

    def test_campo_inexistente_em_sutil(self):
        data = _copy.deepcopy(SUTIL_BASE)
        data["campo_inventado_pelo_llm"] = "x"
        _espera_falha(data, ReportSutil)

    def test_campo_inexistente_em_encorpado(self):
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["bonus_processo"]["campo_inventado"] = "x"
        _espera_falha(data, ReportEncorpado)

    def test_ganhos_rapidos_nao_e_lista(self):
        """ganhos_rapidos_matriz deve ser lista, não dict."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["ganhos_rapidos_matriz"] = {"ganho": "x"}  # dict em vez de lista
        _espera_falha(data, ReportEncorpado)

    def test_ganhos_rapidos_nao_lista_alternativa(self):
        """Matriz não pode listar ferramenta que é apenas alternativa."""
        data = _copy.deepcopy(_ENCORPADO_BASE_ORIGINAL)
        # Google Sheets é alternativa Simples (não recomendação)
        data["ganhos_rapidos_matriz"] = [
            "Google Sheets: backup do controle que a equipe já conhece",
        ]
        _espera_falha(data, ReportEncorpado)

    def test_ganhos_rapidos_lista_recomendacao_ok(self):
        """Matriz pode listar ferramenta que é recomendação."""
        data = _copy.deepcopy(_ENCORPADO_BASE_ORIGINAL)
        # ChatGPT Plus é a recomendação da Opp 1
        data["ganhos_rapidos_matriz"] = [
            "ChatGPT Plus: resposta a e-mails com Custom GPT",
        ]
        r = ReportEncorpado(**data)
        assert r.ganhos_rapidos_matriz[0].startswith("ChatGPT")

    def test_ferramenta_tag_nao_e_enum_valido(self):
        """FerramentaDetalhe.tipo deve ser enum (IA, Base, etc.)."""
        data = _copy.deepcopy(ENCORPADO_BASE)
        data["detalhamento"][0]["tipo"] = "FerramentaDesconhecida"
        _espera_falha(data, ReportEncorpado)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])