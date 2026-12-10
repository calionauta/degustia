# Schemas dos relatórios — contratos de dados

> **Gerado por `scripts/build-schema-docs.py`** a partir dos schemas
> Pydantic em `schemas/`. NÃO editar manualmente — mudanças aqui são
> sobrescritas na próxima execução do script. Para adicionar campo,
> edite o schema Python e rode o script.

Cada relatório tem um schema Pydantic em `schemas/`. O schema define:
- Campos obrigatórios vs opcionais
- Tipos e restrições (min/max length, enum, faixa)
- Validações customizadas

## Como usar

1. Leia o schema correspondente ao tipo de relatório:
   - Sutil → `schemas/report_sutil.py`
   - Encorpado → `schemas/report_encorpado.py`

2. Gere JSON que corresponda exatamente ao schema.
   Use structured outputs (`output_config.format` com `type: "json_schema"`)
   para garantir conformidade estrutural.

3. O script `scripts/render.py` valida o JSON contra o schema Pydantic
   antes de gerar o HTML. Se falhar, o relatório não é gerado.

## Regras de preenchimento (validadas pelo schema)

| Regra | Exemplo certo | Exemplo errado |
|-------|--------------|----------------|
| Faixas sempre com "–" | "5–10 h" | "5-10 h" ou "7 h" |
| URLs em domínios confiáveis | "minhaconfeitaria.com.br" | "meusitefalso123.xyz" |
| Oportunidades com 3 alternativas | 🌱📈🔬 todas preenchidas | Faltando 🔬 |
| Detalhamento = oportunidades | 4 detalhes para 4 opps | 3 detalhes para 5 opps |
| Passos da rotina: 3–6 | 4 passos numerados | 1 passo genérico |
| Dica rápida: 30–600 chars | "Crie um Custom GPT..." | "Configure" (muito curto) |
| Conexão com caso: 20–400 chars | "Você mencionou que..." | "Ferramenta útil" (genérico) |
| Segunda pessoa (você/seu) | "Você pode usar..." | "O cliente deve usar..." |
| `justificativa_upgrade` ≥ 20 chars | "Cliente precisa de Brand Kit..." | vazio ou < 20 |


## Schema Sutil


### `ReportSutil`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `confianca_input` | `Optional[str]` | — | — |
| `campos_inferidos` | `Optional[list]` | — | — |
| `nota_sobre_input` | `Optional[str]` | — | — |
| `idioma` | `Optional[str]` | — | — |
| `dores_mapeadas` | `list[str]` | ✅ | — |
| `titulo_curto` | `str` | ✅ | — |
| `cliente_nome` | `str` | ✅ | — |
| `data` | `str` | ✅ | — |
| `label_servico` | `str` | — | — |
| `resumo_dor` | `str` | ✅ | — |
| `citacao_literal` | `Optional[str]` | — | — |
| `ganhos` | `list[GanhoRapido]` | ✅ | — |
| `suposicao` | `Optional[str]` | — | — |
| `primeirissimo_passo` | `str` | ✅ | — |

**Validadores:**

- `nome_cliente_nao_pode_aparecer_no_corpo` (model): O nome próprio do cliente (de cliente_nome) nunca pode aparecer no
- `prosa_sem_travessao_e_registro_consistente` (model): Anti-AI-slop (mesma regra do Encorpado): prosa sem travessão (—)

#### `GanhoRapido`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `dor_atual` | `str` | ✅ | — |
| `solucao_simples` | `str` | ✅ | — |
| `ferramenta` | `str` | ✅ | — |
| `contraste_simples` | `str` | ✅ | — |
| `primeiro_passo` | `str` | ✅ | — |
| `justificativa_upgrade` | `Optional[str]` | — | — |

**Validadores:**

- `campos_devem_ser_segunda_pessoa` (model): Todos os campos de texto do ganho rápido devem falar COM o cliente
- `upgrade_precisa_de_justificativa` (model): Replica a regra do schema Encorpado: ferramenta paga com alternativa

## Schema Encorpado


### `ReportEncorpado`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `upsell_mode` | `Literal` | — | — |
| `idioma` | `Optional[str]` | — | — |
| `confianca_input` | `Optional[str]` | — | — |
| `campos_inferidos` | `Optional[list]` | — | — |
| `nota_sobre_input` | `Optional[str]` | — | — |
| `dores_mapeadas` | `list[str]` | ✅ | — |
| `titulo_curto` | `str` | ✅ | — |
| `cliente_nome` | `str` | ✅ | — |
| `data` | `str` | ✅ | — |
| `tipo_negocio` | `str` | — | — |
| `foco_principal` | `str` | — | — |
| `label_servico` | `str` | — | — |
| `dor_principal` | `str` | ✅ | — |
| `resultado_esperado` | `str` | ✅ | — |
| `faixa_horas_semana` | `str` | ✅ | — |
| `citacao_dor` | `str` | ✅ | — |
| `ganhos_rapidos_matriz` | `list[str]` | ✅ | — |
| `projetos_maiores_matriz` | `list[str]` | — | — |
| `oportunidades` | `list[Oportunidade]` | ✅ | — |
| `bonus_processo` | `Optional[BonusProcesso]` | — | — |
| `fluxo_atual` | `Optional[list]` | — | — |
| `fluxo_atual_e_processo_desejado` | `Optional[bool]` | — | — |
| `detalhamento` | `list[FerramentaDetalhe]` | ✅ | — |
| `plano_lead` | `str` | ✅ | — |
| `dias` | `list[DiaAcao]` | ✅ | — |
| `passos_seguintes` | `list[PassoAcao]` | ✅ | — |
| `depois` | `list[MovimentoMaior]` | ✅ | — |
| `impacto` | `ImpactoFinanceiro` | ✅ | — |
| `curadoria` | `ValorCuradoria` | ✅ | — |

**Validadores:**

- `conteudo_nao_repete_entre_secoes` (model): Anti-repetição ENTRE seções: dor de oportunidade não pode ser um
- `encaixes_devem_referenciar_fluxo_atual` (model): Anti-alucinação: cada encaixe_fluxo da oportunidade deve referenciar
- `encaixes_devem_ser_sequenciais_e_nao_apontar_para_lacuna` (model): Anti-semantic: encaixe [antes→ferramenta→depois] deve ser sequencial
- `encaixes_nao_devem_se_repetir` (model): Anti-repetição: duas oportunidades NÃO podem ter o mesmo encaixe.
- `lacunas_devem_estar_entre_confirmados` (model): Posição de lacuna/duvida: nunca como primeira nem última etapa do fluxo_atual.
- `matriz_ganhos_deve_listar_apenas_recomendacoes` (model): Anti-bullshit: itens dos 'Ganhos rápidos' da matriz devem mencionar
- `nome_cliente_nao_pode_aparecer_no_corpo` (model): O nome próprio do cliente (extraído de cliente_nome) nunca pode
- `prosa_sem_anglicismos` (model): Anti-anglicismo na PROSA do relatório (pt-br de uso corrente).
- `prosa_sem_travessao_e_registro_consistente` (model): Anti-AI-slop: prosa sem travessão (—) e com registro você/vocês único.
- `toques_humanos_devem_variar` (model): Anti-repetição: toque humano deve variar de construção entre cards.

#### `Oportunidade`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `num` | `int` | ✅ | — |
| `dor` | `str` | ✅ | — |
| `solucao` | `str` | ✅ | — |
| `ferramenta` | `str` | ✅ | — |
| `custo` | `str` | ✅ | — |
| `economia` | `str` | ✅ | — |
| `economia_evidencia` | `str` | ✅ | — |
| `justificativa_upgrade` | `Optional[str]` | — | — |
| `encaixe_fluxo` | `Optional[EncaixeFluxo]` | — | — |
| `simples` | `Optional[Alternativa]` | — | — |
| `avancada` | `Optional[Alternativa]` | — | — |
| `fronteira` | `Optional[Alternativa]` | — | — |
| `opcao_equivalente` | `Optional[OpcaoEquivalente]` | — | — |

**Validadores:**

- `alternativas_devem_diferenciar_da_recomendacao` (model): Anti-repetição: cada alternativa precisa DIFERENCIAR da recomendação.
- `criterio_decisao_nao_duplica_descricao` (model): Opção equivalente: `descricao` = fatos da ferramenta; `criterio_decisao`
- `opcao_equivalente_deve_ser_diferente_das_outras` (model): Se `opcao_equivalente` está preenchida, deve ser diferente da
- `pelo_menos_uma_alternativa` (model): Pelo menos 1 slot alternativo deve estar preenchido.
- `sem_conversao_cambial_inventada` (model): Preço na moeda oficial — nunca conversão chutada para R$.
- `upgrade_precisa_de_justificativa` (model): Se a ferramenta tem custo pago E existe alternativa nível 1 gratuita

#### `FerramentaDetalhe`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `num` | `int` | ✅ | — |
| `nome` | `str` | ✅ | — |
| `tipo` | `TipoFerramenta` | ✅ | — |
| `conexao_caso` | `str` | ✅ | — |
| `custo` | `Optional[str]` | — | — |
| `economia` | `Optional[str]` | — | — |
| `dica_rapida` | `str` | ✅ | — |
| `configuracao_passos` | `Optional[list]` | — | — |
| `toque_humano` | `Optional[str]` | — | — |
| `evidencia` | `Optional[list]` | — | — |
| `rotina_quando` | `str` | ✅ | — |
| `rotina_passos` | `list[str]` | ✅ | — |
| `links` | `list[str]` | ✅ | — |
| `mes_ano_verificacao` | `str` | — | — |

#### `DiaAcao`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `dia` | `int` | ✅ | — |
| `tarefa` | `str` | ✅ | — |
| `ferramenta` | `str` | ✅ | — |

#### `PassoAcao`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `titulo` | `str` | ✅ | — |
| `descricao` | `str` | ✅ | — |

#### `MovimentoMaior`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `titulo` | `str` | ✅ | — |
| `como` | `str` | ✅ | — |
| `ferramenta_html` | `str` | ✅ | — |

#### `ImpactoFinanceiro`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `roi_liquido` | `str` | ✅ | — |
| `horas_semana` | `str` | ✅ | — |
| `custo_ferramentas` | `str` | ✅ | — |
| `valor_hora` | `str` | ✅ | — |
| `fonte_valor_hora` | `str` | ✅ | — |
| `base_calculo` | `str` | ✅ | — |

**Validadores:**

- `sem_conversao_cambial_inventada` (model): Preço na moeda oficial — nunca conversão chutada para R$.

#### `ValorCuradoria`

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `horas_pesquisa` | `str` | ✅ | — |
| `num_ferramentas` | `int` | ✅ | — |
| `num_oportunidades` | `int` | ✅ | — |
| `valor_horas_reais` | `str` | ✅ | — |
| `base_horas_pesquisa` | `str` | ✅ | — |

## Schema Interno


### `NotaInterna`

Schema para notas internas de análise — NÃO é relatório de cliente.

Usado quando a skill é invocada para Caso 2 (operações internas da Cali:
pipeline, ferramentas, arquitetura, processo) ou quando o input não
contém transcript completo e o operador confirmou que não há mais dados.

Diferente dos schemas de cliente:
- Tom impessoal ou 1ª pessoa ("Cali", "nós", "o operador")
- Sem validação de 2ª pessoa (não é para o cliente)
- Sem cálculo de ROI (análise qualitativa, não quantitativa)
- Permite ferramentas de qualquer nível do catálogo (sem restrição de perfil)

**Campos:**

| Campo | Tipo | Obrigatório | Constraints |
|-------|------|:-----------:|-------------|
| `output_tipo` | `str` | — | — |
| `idioma` | `Optional[str]` | — | — |
| `titulo` | `str` | ✅ | — |
| `created_at` | `str` | — | — |
| `confianca_input` | `Optional[str]` | — | — |
| `campos_inferidos` | `Optional[list]` | — | — |
| `nota_sobre_input` | `Optional[str]` | — | — |
| `contexto` | `str` | ✅ | — |
| `pergunta_original` | `str` | ✅ | — |
| `recomendacao_principal` | `str` | ✅ | — |
| `arquitetura` | `Optional[str]` | — | — |
| `ferramentas_recomendadas` | `Optional[list]` | — | — |
| `compensacoes` | `Optional[list]` | — | — |
| `setup_estimado` | `Optional[str]` | — | — |
| `passos_proximos` | `Optional[list]` | — | — |

**Validadores:**

- `prosa_en_limpa` (model): Anti-slop EN quando `idioma` != pt-BR (nota interna bilíngue).


## Campo `justificativa_upgrade` — por que existe

Esta é a defesa contra a falha **#1** da skill: recomendar ferramenta paga quando existe alternativa gratuita pré-selecionada no catálogo. O validator carrega `references/ferramentas/index.json` (índice parseável do catálogo) e, para cada Oportunidade/GanhoRapido:

1. Identifica as tags da ferramenta via lookup no índice
2. Verifica se `custo_max > 0` (a família tem versão paga)
3. Verifica se existe alternativa nível 1 com `plano_free=True` e mesma tag
4. Se ambas condições forem verdadeiras, exige `justificativa_upgrade` preenchido com ≥ 20 caracteres explicando qual limite/requisito inviabilizou a opção gratuita

**Exceções consideradas:**
- Ferramenta não está no índice → não bloqueia (índice é a fonte da verdade, mas pode estar incompleto)
- Ferramenta tem versão paga mas não existe alternativa gratuita nível 1 da mesma tag → não exige (a categoria realmente exige pago)
- Ferramenta é totalmente gratuita (custo_max = 0) → não exige

**Para a LLM:** ao gerar o JSON, se o validator reclamar, preencha o campo com explicação concreta do limite/requisito. Se o cliente já usa a ferramenta paga (ex.: "uso ChatGPT Plus"), mencione isso — a exceção "já usa paga" em `03-priorizacao.md` justifica.

