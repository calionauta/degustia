from pydantic import BaseModel, Field, model_validator, ValidationInfo
from typing import Optional, Self
from datetime import date


class Compensacao(BaseModel):
    model_config = {"extra": "forbid"}

    risco: str = Field(..., min_length=10, max_length=300)
    mitigacao: str = Field(..., min_length=10, max_length=300)


class FerramentaRecomendada(BaseModel):
    model_config = {"extra": "forbid"}

    nome: str = Field(..., max_length=80)
    porque: str = Field(..., min_length=10, max_length=400)
    custo: str = Field(..., max_length=100)
    setup: str = Field(..., max_length=100)


class NotaInterna(BaseModel):
    """Schema para notas internas de análise — NÃO é relatório de cliente.

    Usado quando a skill é invocada para Caso 2 (operações internas da Cali:
    pipeline, ferramentas, arquitetura, processo) ou quando o input não
    contém transcript completo e o operador confirmou que não há mais dados.

    Diferente dos schemas de cliente:
    - Tom impessoal ou 1ª pessoa ("Cali", "nós", "o operador")
    - Sem validação de 2ª pessoa (não é para o cliente)
    - Sem cálculo de ROI (análise qualitativa, não quantitativa)
    - Permite ferramentas de qualquer nível do catálogo (sem restrição de perfil)
    """
    model_config = {"extra": "forbid"}

    # Identificação
    output_tipo: str = Field(default="interno", max_length=20)
    idioma: Optional[str] = Field(
        None, max_length=35,
        description="Idioma da nota (BCP-47): 'pt-BR' (default) ou 'en-US'.",
    )
    titulo: str = Field(..., min_length=5, max_length=120)
    created_at: str = Field(default_factory=lambda: date.today().isoformat())

    # Qualidade do input
    confianca_input: Optional[str] = Field(
        None,
        max_length=20,
        description="Confiança baseada na qualidade do input: 'alta' (transcript completo), 'media' (descrição detalhada), 'baixa' (frase curta).",
    )
    campos_inferidos: Optional[list[str]] = Field(
        None,
        description="Campos que foram inferidos (não extraídos diretamente). Ex.: ['volume_semanal', 'capacidade_tecnica']",
    )
    nota_sobre_input: Optional[str] = Field(
        None,
        max_length=300,
        description="Nota sobre limitações do input. Exibida no início do output.",
    )

    # Análise
    contexto: str = Field(
        ...,
        min_length=10,
        max_length=3000,
        description="Contexto da pergunta — o que foi solicitado e por quê.",
    )
    pergunta_original: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="A pergunta ou problema original apresentado pelo operador.",
    )
    recomendacao_principal: str = Field(
        ...,
        min_length=20,
        max_length=5000,
        description="Recomendação principal: análise, decisão ou caminho proposto.",
    )
    arquitetura: Optional[str] = Field(
        None,
        max_length=5000,
        description="Descrição textual da arquitetura, pipeline ou diagrama ASCII.",
    )

    # Componentes da recomendação
    ferramentas_recomendadas: Optional[list[FerramentaRecomendada]] = Field(
        None,
        min_length=1,
        max_length=10,
        description="Ferramentas recomendadas, com porquê, custo e configuração.",
    )
    compensacoes: Optional[list[Compensacao]] = Field(
        None,
        min_length=1,
        max_length=10,
        description="Compensações consideradas: cada risco e sua mitigação.",
    )
    setup_estimado: Optional[str] = Field(
        None,
        max_length=500,
        description="Estimativa de tempo/esforço para implementar a recomendação.",
    )
    passos_proximos: Optional[list[str]] = Field(
        None,
        min_length=1,
        max_length=10,
        description="Próximos passos concretos, em ordem.",
    )

    @model_validator(mode="after")
    def prosa_en_limpa(self, info: ValidationInfo) -> Self:
        """Anti-slop EN quando `idioma` != pt-BR (nota interna bilíngue).

        pt-BR não é afetado (gate por contexto)."""
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            from schemas.report_encorpado import _prosa_en_ruim
            for nome, valor in self.__dict__.items():
                if isinstance(valor, str):
                    motivo = _prosa_en_ruim(valor)
                    if motivo:
                        raise ValueError(f"Prosa EN ({nome}): {motivo}")
        return self


# ── Mapas de marcadores para render.py ──

MARKER_MAP_INTERNO = {
    "TITULO": "titulo",
    "CREATED_AT": "created_at",
    "CONTEXTO": "contexto",
    "PERGUNTA_ORIGINAL": "pergunta_original",
    "RECOMENDACAO_PRINCIPAL": "recomendacao_principal",
    "ARQUITETURA": "arquitetura",
    "NOTA_SOBRE_INPUT": "nota_sobre_input",
    "SETUP_ESTIMADO": "setup_estimado",
}

BLOCK_MAP_INTERNO = {
    "tools": ("ferramentas_recomendadas", [
        ("TOOL_NOME_{i}", ".nome"),
        ("TOOL_PORQUE_{i}", ".porque"),
        ("TOOL_CUSTO_{i}", ".custo"),
        ("TOOL_SETUP_{i}", ".setup"),
    ]),
    "risks": ("compensacoes", [
        ("RISCO_{i}", ".risco"),
        ("MITIGACAO_{i}", ".mitigacao"),
    ]),
    "steps": ("passos_proximos", [
        ("PASSO_{i}", ""),
    ]),
}
