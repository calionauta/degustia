"""Contrato do `processo.json` — a entrevista no modo processo.

Dois consumidores, um artefato:

  * quem **executa** a automação (consultoria `turvez`, agência, time interno)
    recebe o processo mapeado para decidir o que construir;
  * o `app/processo.py` monta a partir das respostas; a validação acontece
    aqui, então o web-agent e o MCP falam do mesmo objeto.

Por que existe: o relatório de curadoria responde "qual ferramenta comprar".
Quem vai executar precisa de outra coisa — passos, ferramentas por passo,
quem aprova, volume, taxa de erro, o que já tentou. É o mesmo insumo da
entrevista, projetado para outro leitor.

Determinístico de propósito: sai direto das respostas, sem LLM.
"""

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class Cliente(BaseModel):
    model_config = {"extra": "forbid"}

    idioma: Literal["pt-BR", "en-US"] = Field(
        default="pt-BR",
        description="Idioma da entrevista. Sai da pergunta 0; o relatório e o "
                    "transcript seguem o mesmo idioma.",
    )
    nome: str = Field(..., max_length=200)
    nome_capa: str = Field(default="", max_length=200)
    contexto: Literal["pessoa", "empresa", ""] = ""
    time: Optional[str] = Field(default=None, max_length=30, description="Faixa de pessoas (2-5, 6-15, ...)")
    ramo: str = Field(default="", max_length=500)
    experiencia: Literal["iniciante", "intermediario", "avancado", ""] = ""
    region: str = Field(default="BR", max_length=10)
    apoio_tecnico: Literal["sim", "talvez", "nao", ""] = ""


class Sistemas(BaseModel):
    model_config = {"extra": "forbid"}

    atuais: list[str] = Field(
        default_factory=list,
        description="Nomes EXATOS do catálogo (o que a pessoa já usa). "
                    "Nunca rótulos da entrevista: o `recommend` casa literalmente.",
    )
    rotulos: list[str] = Field(default_factory=list,
                               description="Como a pessoa chamou (para o texto do relatório).")
    pagos: str = Field(default="", max_length=1000,
                       description="O que ela paga hoje e quanto. Vira gasto atual "
                                   "no base_calculo — nunca um campo de preço novo.")
    canais: list[str] = Field(default_factory=list)


class DorPrincipal(BaseModel):
    model_config = {"extra": "forbid"}

    tipo: Optional[Literal["repetitivo", "entediante", "demorado", "frustrante", "dificil"]] = None
    tipo_label: str = Field(default="", max_length=100)
    tarefa_repetitiva: str = Field(default="", max_length=2000)
    exemplo_recente: str = Field(
        default="", max_length=4000,
        description="A última ocorrência real, do começo ao fim. Vazio = o passo "
                    "a passo é hipótese, e `perguntas_abertas` diz isso.",
    )
    apagar_uma: str = Field(default="", max_length=1000)
    area: str = Field(default="", max_length=40)
    tag_sugerida: Optional[str] = Field(default=None, max_length=40)
    processo_existe: Literal["existe", "novo", ""] = ""
    greenfield: bool = Field(
        default=False,
        description="True quando o processo é para construir. No relatório vira "
                    "`fluxo_atual_e_processo_desejado`.",
    )


class Quantificacao(BaseModel):
    model_config = {"extra": "forbid"}

    frequencia: Optional[str] = Field(default=None, max_length=30)
    tempo_por_vez: Optional[str] = Field(default=None, max_length=30)
    quem_faz: Optional[str] = Field(default=None, max_length=30)
    aprovacao: Optional[str] = Field(default=None, max_length=30,
                                     description="Quem confere/aprova antes de sair. "
                                                 "Sem isso não há automação, só rascunho.")
    taxa_erro: Optional[str] = Field(default=None, max_length=30)
    errar_custa: Optional[str] = Field(default=None, max_length=30)
    horas_manuais_dia: Optional[str] = Field(default=None, max_length=30)


class Tentativas(BaseModel):
    model_config = {"extra": "forbid"}

    ja_tentou: str = Field(default="", max_length=2000)
    travas: list[str] = Field(default_factory=list)


class Governanca(BaseModel):
    """O limite do sistema: o que não pode dar errado sem alguém conferindo.

    Só é coletado quando `contexto: empresa` — em self-service a pergunta não
    existe e o campo fica vazio. É o que decide se um passo precisa de
    aprovação humana no fieldbook (§6), por isso não é campo solto.
    """

    model_config = {"extra": "forbid"}

    limite_do_sistema: str = Field(default="", max_length=2000)


class PerguntaAberta(BaseModel):
    model_config = {"extra": "forbid"}

    campo: str = Field(..., max_length=60)
    porque: str = Field(..., max_length=200)


class Processo(BaseModel):
    """Raiz do processo.json. `extra="forbid"` em todo lugar: campo novo
    entra aqui primeiro, nunca no JSON solto."""

    model_config = {"extra": "forbid"}

    schema_: Literal["degustia.processo/1"] = Field(..., alias="schema")
    gerado_em: str = Field(..., max_length=30)
    cliente: Cliente
    sistemas: Sistemas
    dor_principal: DorPrincipal
    quantificacao: Quantificacao
    dia_tipico: str = Field(default="", max_length=4000)
    tentativas: Tentativas = Field(default_factory=Tentativas)
    governanca: Governanca = Field(default_factory=Governanca)
    orcamento: str = Field(default="", max_length=30)
    respostas: dict[str, dict[str, Any]] = Field(
        default_factory=dict,
        description="Respostas cruas por bloco (auditoria: o que foi perguntado e respondido).",
    )
    perguntas_abertas: list[PerguntaAberta] = Field(default_factory=list)

    @field_validator("respostas")
    @classmethod
    def blocos_conhecidos(cls, v):
        """Só os blocos do questionário — evita bloco fantasma (typo silencioso)."""
        permitidos = {"idioma", "perfil", "fluxo", "dor", "fechamento"}
        extras = set(v) - permitidos
        if extras:
            raise ValueError(f"blocos desconhecidos em `respostas`: {sorted(extras)}")
        return v

    def para_json(self) -> dict:
        """Dict com a chave `schema` (não `schema_`) — o nome que o arquivo usa."""
        return self.model_dump(by_alias=True)
