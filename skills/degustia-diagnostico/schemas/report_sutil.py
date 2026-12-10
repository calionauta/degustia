import re
from pydantic import BaseModel, Field, field_validator, model_validator, ValidationInfo
from typing import Optional, Self

# Importa helpers compartilhados (carregam index.json com cache de módulo)
from schemas.report_encorpado import (
    carregar_index_ferramentas,
    _tool_por_nome,
    _tem_alternativa_gratis_nivel1,
    _custo_string_e_pago,
    _tags_para_ferramenta,
    _tokens_nome_proprio,
    _prosa_tem_travessao,
    _prosa_tem_terceira_pessoa,
    _registro_pessoal,
    _validar_inicio_infinitivo,
    _prosa_en_ruim,
)


MARKER_MAP_SUTIL = {
    "LABEL_SERVICO": "label_servico",
    "TITULO_CURTO": "titulo_curto",
    "NOME_DO_CLIENTE_OU_EMPRESA": "cliente_nome",
    "DATA": "data",
    "DOR": "resumo_dor",
    "RESUMO_DA_DOR_EM_2_A_4_FRASES": "resumo_dor",
    "CITACAO": "citacao_literal",
    "SUPOSICAO": "suposicao",
    "PRIMEIRO_PASSO": "primeirissimo_passo",
}

BLOCK_MAP_SUTIL = {
    "win": ("ganhos", [
        ("DOR_ATUAL_{i}", ".dor_atual"),
        ("SOLUCAO_{i}", ".solucao_simples"),
        ("FERRAMENTA_{i}", ".ferramenta"),
        ("CONTRASTE_{i}", ".contraste_simples"),
        ("PRIMEIRO_PASSO_{i}", ".primeiro_passo"),
    ]),
}


class GanhoRapido(BaseModel):
    model_config = {"extra": "forbid"}

    dor_atual: str = Field(..., min_length=10, max_length=200)
    solucao_simples: str = Field(..., min_length=10, max_length=300)
    ferramenta: str = Field(..., max_length=100)
    contraste_simples: str = Field(..., min_length=10, max_length=200)
    primeiro_passo: str = Field(..., min_length=10, max_length=400)
    justificativa_upgrade: Optional[str] = Field(
        None,
        max_length=300,
        description=(
            "Se a ferramenta tem custo pago E existe alternativa nível 1 "
            "gratuita da mesma tag no catálogo, este campo é OBRIGATÓRIO. "
            "Ver validador abaixo e regra em CORE/03-priorizacao.md."
        ),
    )

    @field_validator("solucao_simples")
    @classmethod
    def solucao_simples_comeca_com_infinitivo(cls, v, info: ValidationInfo):
        """Reuso da regra do Encorpado: a solução recomendada começa com
        verbo no Infinitivo (modo infinitivo), nunca no Imperativo.
        Erros típicos: 'Crie' → 'Criar', 'Use' → 'Usar', 'Substitua' →
        'Substituir'. Schema encorpado já tem o mesmo validador em `solucao`;
        aqui aplica em `solucao_simples` (o análogo do Sutil).

        Regra pt-BR: não se aplica quando `idioma` != pt-BR."""
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return v
        _validar_inicio_infinitivo(v, contexto="solucao_simples")
        return v

    @model_validator(mode="after")
    def campos_devem_ser_segunda_pessoa(self, info: ValidationInfo) -> Self:
        """Todos os campos de texto do ganho rápido devem falar COM o cliente
        ('você'), nunca DELE ('o cliente', 'ela', 'dela').

        Cobre o gap do relatório real 2026-08-17: 'o cliente preenche o
        formulário' passou no schema porque só resumo_dor validava 2ª pessoa.

        Usa `_prosa_tem_terceira_pessoa` (helper canônico do Encorpado) em vez
        de uma lista local. Motivo, medido em ago/2026: a lista local era mais
        ESTREITA e não preenchia bordas, então 'A cliente resolve sozinha' e
        'Ela consegue dedicar 20 min' passavam — o padrão ' ela ' não casa no
        começo da string. O helper canônico cobre 'a cliente'/'da cliente'/
        'ela'/'dele'/'delas' e normaliza com espaços nas bordas.
        """
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return self
        for campo, label in [
            (self.dor_atual, "dor_atual"),
            (self.solucao_simples, "solucao_simples"),
            (self.contraste_simples, "contraste_simples"),
            (self.primeiro_passo, "primeiro_passo"),
        ]:
            padrao = _prosa_tem_terceira_pessoa(campo)
            if padrao:
                raise ValueError(
                    f"Texto em terceira pessoa em ganho.{label}: '{padrao}'. "
                    f"Use 'você', 'seu', 'sua'."
                )
        return self

    @model_validator(mode="after")
    def upgrade_precisa_de_justificativa(self) -> Self:
        """Replica a regra do schema Encorpado: ferramenta paga com alternativa
        gratuita nível 1 da mesma tag exige justificativa_upgrade preenchida.

        Considera "paga" se custo_max > 0 (a família tem versão paga),
        mesmo que tenha versão free.

        Implementado como model_validator porque field_validator em Pydantic v2
        NÃO dispara quando o valor é None (justificativa_upgrade é Optional[str]).
        """
        ferramenta = self.ferramenta
        tool = _tool_por_nome(ferramenta)
        if not tool:
            return self
        custo_max = tool.get("custo_max", 0) or 0
        if custo_max <= 0:
            return self
        tags = tool.get("tag", [])
        alternativa = _tem_alternativa_gratis_nivel1(tags, ferramenta)
        if not alternativa:
            return self
        v = self.justificativa_upgrade
        if not v or len(v.strip()) < 20:
            raise ValueError(
                f"Ganho rápido: ferramenta '{ferramenta}' tem versão paga "
                f"(até US${custo_max}/mês) e existe alternativa gratuita nível 1 "
                f"da mesma tag: '{alternativa['nome']}' "
                f"(tags: {', '.join(tags)}; "
                f"url: {alternativa.get('url', '')}). "
                f"Preencha 'justificativa_upgrade' explicando qual limite/requisito "
                f"inviabilizou a opção gratuita. Regra em CORE/03-priorizacao.md: "
                f"'Suba de custo somente quando documentar qual limite ou requisito "
                f"inviabilizou as opções anteriores.'"
            )
        return self


class ReportSutil(BaseModel):
    model_config = {"extra": "forbid"}

    """Schema para o relatório Sutil (20 min, R$ 0).

    Deliberadamente enxuto: 1–2 ganhos rápidos + convite.
    """
    model_config = {"extra": "forbid"}

    # Qualidade do input (preenchido pela LLM no Passo 1)
    confianca_input: Optional[str] = Field(
        None,
        max_length=20,
        description="'alta' se transcript completo, 'media' se descrição detalhada, 'baixa' se frase curta.",
    )
    campos_inferidos: Optional[list[str]] = Field(
        None,
        description="Campos inferidos (não extraídos do input). Ex.: ['resumo_dor', 'citacao_literal']",
    )
    nota_sobre_input: Optional[str] = Field(
        None,
        max_length=300,
        description="Nota exibida no relatório sobre limitações do input.",
    )
    idioma: Optional[str] = Field(
        None,
        max_length=35,
        description=("Idioma do relatório (BCP-47): 'pt-BR' (default) ou 'en-US'. "
                     "Quando != pt-BR, as regras de estilo pt-BR não se aplicam."),
    )
    dores_mapeadas: list[str] = Field(
        ...,
        min_length=2,
        max_length=10,
        description=(
            "Mapa EXAUSTIVO das dores do transcript (Passo 1.1). Liste TODAS "
            "as dores mencionadas, mesmo as que não viraram ganho rápido — "
            "ajuda a LLM a garantir cobertura na escolha das 1–2 dores que "
            "viram oportunidades. MECE: mutuamente exclusivas (sem sobreposição) "
            "e coletivamente exaustivas (cobrem o transcript)."
        ),
    )

    # Capa
    titulo_curto: str = Field(..., max_length=80)
    cliente_nome: str = Field(..., max_length=100)
    data: str = Field(..., max_length=30)
    label_servico: str = Field(default="Curadoria Sutil", max_length=30)

    # O que eu ouvi
    resumo_dor: str = Field(..., min_length=30, max_length=500)
    citacao_literal: Optional[str] = Field(None, max_length=300)

    # Ganhos rápidos (1–2)
    # max_length=2 é o gate REAL do limite de ganhos rápidos do Sutil.
    # Havia um field_validator `limite_ganhos` com a mesma regra: era
    # INALCANÇÁVEL (Pydantic barra a lista antes de rodar o validator), logo
    # não falseável e removido em ago/2026 — descoberto por
    # tests/validator-red-proof.py. O teste do limite vive em
    # test_validators_red_proof.py::TestSutil.
    ganhos: list[GanhoRapido] = Field(..., min_length=1, max_length=2)

    # Suposição opcional
    suposicao: Optional[str] = Field(None, max_length=200)

    # Por onde começar
    primeirissimo_passo: str = Field(..., min_length=10, max_length=400)

    @model_validator(mode="after")
    def nome_cliente_nao_pode_aparecer_no_corpo(self) -> Self:
        """O nome próprio do cliente (de cliente_nome) nunca pode aparecer no
        corpo do relatório sutil — só na capa ('Preparado para').
        """
        if not self.cliente_nome:
            return self
        tokens = _tokens_nome_proprio(self.cliente_nome)
        if not tokens:
            return self
        campos = [self.resumo_dor, self.primeirissimo_passo]
        if self.citacao_literal:
            campos.append(self.citacao_literal)
        if self.suposicao:
            campos.append(self.suposicao)
        for g in self.ganhos:
            campos += [g.dor_atual, g.solucao_simples, g.contraste_simples, g.primeiro_passo]
            if g.justificativa_upgrade:
                campos.append(g.justificativa_upgrade)
        for campo in campos:
            if not campo:
                continue
            lower = campo.lower()
            for token in tokens:
                if re.search(rf"\b{re.escape(token.lower())}\b", lower):
                    raise ValueError(
                        f"Nome próprio do cliente ('{token}') apareceu no corpo "
                        f"do relatório sutil. Nomes próprios só na capa "
                        f"('Preparado para'); no corpo use 'você' (1 pessoa) ou "
                        f"'vocês' (2+ pessoas ou empresa)."
                    )
        return self

    # Os 3 validators de 2ª pessoa abaixo usam `_prosa_tem_terceira_pessoa`
    # (helper canônico do Encorpado). A lista local anterior era mais estreita
    # e não preenchia bordas — 'Ela consegue dedicar 20 min' no começo da
    # string escapava do padrão ' ela '.

    @field_validator("resumo_dor")
    @classmethod
    def dor_deve_ser_segunda_pessoa(cls, v, info: ValidationInfo):
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return v
        padrao = _prosa_tem_terceira_pessoa(v)
        if padrao:
            raise ValueError(
                f"Texto em terceira pessoa em resumo_dor: '{padrao}'. "
                f"Use 'você', 'seu', 'sua'."
            )
        return v

    @field_validator("primeirissimo_passo")
    @classmethod
    def primeirissimo_passo_deve_ser_segunda_pessoa(cls, v, info: ValidationInfo):
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return v
        padrao = _prosa_tem_terceira_pessoa(v)
        if padrao:
            raise ValueError(
                f"Texto em terceira pessoa em primeirissimo_passo: '{padrao}'. "
                f"Use 'você', 'seu', 'sua'."
            )
        return v

    @field_validator("suposicao")
    @classmethod
    def suposicao_deve_ser_segunda_pessoa(cls, v, info: ValidationInfo):
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return v
        padrao = _prosa_tem_terceira_pessoa(v)
        if padrao:
            raise ValueError(
                f"Texto em terceira pessoa em suposicao: '{padrao}'. "
                f"Use 'você', 'seu', 'sua'."
            )
        return v

    @model_validator(mode="after")
    def prosa_sem_travessao_e_registro_consistente(self, info: ValidationInfo) -> Self:
        """Anti-AI-slop (mesma regra do Encorpado): prosa sem travessão (—)
        e registro você/vocês único. Citações literais (citacao_literal)
        ficam de fora — são fala do cliente.

        Travessão é universal (marca de IA nos dois idiomas); o registro
        você/vocês é pt-BR. Para `idioma` != pt-BR, roda o anti-slop em inglês."""
        campos = [(self.resumo_dor, "resumo_dor"),
                  (self.primeirissimo_passo, "primeirissimo_passo")]
        if self.suposicao:
            campos.append((self.suposicao, "suposicao"))
        for g in self.ganhos:
            campos += [(g.dor_atual, "ganho.dor_atual"),
                       (g.solucao_simples, "ganho.solucao_simples"),
                       (g.contraste_simples, "ganho.contraste_simples"),
                       (g.primeiro_passo, "ganho.primeiro_passo")]
        for texto, label in campos:
            trecho = _prosa_tem_travessao(texto)
            if trecho:
                raise ValueError(
                    f"Travessão (—) em {label}: '...{trecho}...'. "
                    f"Use ponto final ou vírgula; travessão é marca de texto "
                    f"gerado por IA. Faixa numérica usa – (en dash), permitida."
                )
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            for texto, label in campos:
                motivo = _prosa_en_ruim(texto)
                if motivo:
                    raise ValueError(f"Prosa ({label}): {motivo}.")
            return self
        total_voce = sum(_registro_pessoal(t)[0] for t, _ in campos)
        total_voces = sum(_registro_pessoal(t)[1] for t, _ in campos)
        if total_voce >= 1 and total_voces >= 1:
            raise ValueError(
                f"Registro misturado: 'você' ({total_voce}x) e 'vocês' "
                f"({total_voces}x) no mesmo relatório. Escolha UM: 'você' por "
                f"padrão (1 pessoa); 'vocês' apenas se o transcript tiver 2+ "
                f"pessoas do cliente na conversa OU o diagnóstico for para "
                f"uma empresa (mesmo com só um representante no papo)."
            )
        return self
