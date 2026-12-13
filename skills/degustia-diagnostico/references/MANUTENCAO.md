# Manutenção da skill — single source of truth

A skill tem **single source of truth** estrito pra evitar drift:

- **Catálogo de ferramentas**: `references/ferramentas/nivel-X.md` (fonte, com frontmatter YAML em cada entry).
  `references/ferramentas/index.json` é **derivado**, gerado por `scripts/build-index.py`.
- **Documentação de schemas**: `schemas/report_sutil.py` e `schemas/report_encorpado.py` (fonte, Pydantic).
  `references/CORE/01-schemas.md` é **derivado**, gerado por `scripts/build-schema-docs.py`.

NUNCA edite `index.json` ou `01-schemas.md` manualmente — serão sobrescritos.
(Não use `inject-frontmatter.py` para adicionar ferramenta: ele anda no sentido
contrário, do `index.json` para os `.md`, e existe só para uma migração em massa
já feita. Para adicionar, edite o `.md` — ver abaixo.)

## Fluxo de manutenção

| Ação | Comando |
|---|---|
| Adicionar/editar ferramenta no catálogo | Editar `nivel-X.md` (frontmatter YAML + corpo). Rodar `./scripts/check-catalogo.sh --fix`. |
| Adicionar/editar campo no schema | Editar `schemas/report_sutil.py` ou `report_encorpado.py`. Rodar `python3 scripts/build-schema-docs.py`. |
| Validar tudo antes de commitar | **`./scripts/check-catalogo.sh`** |

**`check-catalogo.sh` é o gate.** Ele roda na ordem certa, imprime uma linha
por gate e retorna exit 1 se qualquer um falhar. Não existe motivo para rodar
os quatro comandos na mão — e "rodar 4 comandos na ordem" é exatamente o tipo
de instrução que se pula.

## Pré-commit hook (obrigatório, uma vez por clone)

`.git/hooks/` não é versionado: num clone novo não há gate nenhum até rodar

```bash
./scripts/install-hooks.sh
```

O hook roda `check-catalogo` inteiro, mais a regeneração do `public-mirror`.

## Schema do frontmatter (catálogo)

O schema canônico é `references/ferramentas/SCHEMA.md` — **leia antes de criar
entry**. O resumo:

Obrigatórios: `nome`, `tag`, `nivel`, `custo_min`, `custo_max`, `moeda`,
`periodo`, `plano_free`, `plano_free_limitacao`, `url`, `descricao_curta`,
`perfil_minimo`.

Estruturados (**all-or-none**, ver Regra 34): `tags_secundarios`, `quando_usar`,
`quando_nao`, `complementa`, `substitui`, `substituido_por`, `features`,
`licenca`, `regiao`.

## Quando o drift é OK

`check-drift.py` tem warnings suprimidos por design:
- **Tags sem entrada** (`Marketing`, `Sales`): especificadas em `00-intro.md` mas sem ferramenta atual. Adicionar entrada → warning some.
- **URLs compartilhadas por features da mesma plataforma** (ChatGPT + Tarefas Agendadas, Claude + Claude Tag): allowlist em `check-drift.py` cobre os casos conhecidos.

Se aparecer warning novo, examine manualmente — pode ser bug ou feature legítima.

---

# Como adicionar uma ferramenta ao catálogo

Procedimento completo, na ordem. Vale para LLM e para humano.

## Passo 0 — Antes de escrever: a ferramenta já está aqui?

Catálogo tem teto de 200 (Regra 38, hoje ~105). Duplicata é o erro mais caro
porque o `build-index.py` **não reclama**: ele faz `continue` silencioso ao ver
um `nome` repetido, então a segunda entry some do índice ou (se a primeira já
foi lida) a primeira fica. Por isso a Regra 51 proíbe `nome` repetido.

Procure por **nome, URL e apelido** antes de criar:

```bash
cd skills/degustia-diagnostico
rg -i "nome-ou-vendor" references/ferramentas/nivel-*.md
python3 -c "import json;d=json.load(open('references/ferramentas/index.json'));
print([x['nome'] for x in d['ferramentas'] if 'termo' in (x['nome']+x['url']).lower()])"
```

Três desfechos possíveis:

| Situação | O que fazer |
|---|---|
| Já existe, dados corretos | **Nada.** Não crie entry "nova" com outro nome. |
| Já existe, dado desatualizado | Editar a entry existente; `CHANGELOG-CATALOG.md` se mudou preço/plano. |
| Existe como menção em prosa, sem entry | Criar entry (é exatamente o caso que justificou Activepieces). |
| Não existe | Criar entry nova. |

## Passo 1 — Nível: em qual arquivo a entry mora

O `nivel` no frontmatter **precisa** bater com o arquivo (Regra 51). Escolha
pelo **quanto o cliente investe**, não pela sofisticação da ferramenta:

| Nível | Arquivo | Significa | Exemplo |
|---|---|---|---|
| 1 | `nivel-1.md` | Zero. Já tem ou pega grátis em minutos. | ChatGPT, Cal.com |
| 2 | `nivel-2.md` | Baixo. Configura uma vez, zero código. | Custom GPT, Postiz |
| 3 | `nivel-3.md` | Médio. Conecta sistemas, não-técnico mantém. | n8n, Windmill |
| 4 | `nivel-4.md` | Médio-alto. Agente de time, plano pago. | Bifrost, LobeHub |
| 5 | `nivel-5.md` | Alto. Instala e mantém infra própria. | n8n self-host, Beszel |

Regra prática: **se exige Docker/VPS e alguém para manter, é nível 5** — mesmo
que a licença seja MIT e o software seja ótimo. É o caso das quatro entradas
de monitoramento e gateway adicionadas em 2026-12.

## Passo 2 — Tags: qual problema resolve

A tag classifica **o problema do cliente**, não a tecnologia (tabela completa
em `00-intro.md`). Regras que evitam retrabalho:

- Usar **só** tags que existem na tabela do `00-intro.md`. Tag inventada quebra
  a Regra 39 e o `audit-catalogo.py`.
- **Não criar tag nova para uma ferramenta.** Uma tag nova custa tocar 6
  lugares sincronizados: `00-intro.md` (tabela), `tag_taxonomy.json` (sinônimos),
  `TipoFerramenta` em `schemas/report_encorpado.py`, `TIPO_ROTULO_AMIGAVEL` e
  `_EN` em `scripts/render.py`, `TAGS_VALIDAS` em `scripts/audit-catalogo.py`.
  Se a ferramenta não cabe em nenhuma, escolha a mais próxima e registre o
  incômodo no `CHANGELOG-CATALOG.md` — a tag nova é decisão de curadoria, não
  efeito colateral de adicionar uma tool.
- Primeira tag = a principal; `tags_secundarios` = as de matching fino. Ambas
  contam no ranker BM25 (`rank_candidates.py`).
- `nivel` sugerido por tag em `SUGESTAO_CAMADA_POR_TAG`
  (`scripts/audit-catalogo.py`) é **heurística**, não gate. Ex.: `[Automação]`
  sugere 2/3/5 — uma automação self-host em 5 está coerente.

## Passo 3 — Dados: de onde tirar e o que não inventar

Fonte primária é o **repositório/site oficial** da ferramenta, não blog de
terceiro. Para cada campo:

| Campo | De onde vem |
|---|---|
| `url` | Site canônico ou GitHub oficial |
| `descricao_curta` | 80–200 chars, com número verificável quando houver |
| `licenca` | Arquivo `LICENSE` do repo (não o badge do README) |
| `custo_min` / `custo_max` | Página de preços oficial; self-host grátis = `0` + custo da VPS |
| `plano_free_limitacao` | O que exatamente o grátis **não** faz |
| `features` | 5–10 tokens do README que o cliente reconheceria |
| `quando_usar` / `quando_nao` | Sua análise, em verbo infinitivo |

Não inventar preço, contagem de usuários nem número de provedores. Se não
conseguiu confirmar, escreva `plano_free_limitacao: "confirmar preço na web"` e
diga isso na conversa — número inventado vira afirmação no relatório do cliente.

## Passo 4 — Relações: com quem concorre, com quem complementa

Este é o campo que a LLM precisa para **não recomendar duas ferramentas que
fazem a mesma coisa** e para montar stack. Preencha os três:

- `complementa` — resolve outro pedaço do mesmo fluxo. Ex.: GoModel (gateway)
  complementa n8n (orquestração): o n8n decide o fluxo, o gateway cuida de
  roteamento e credencial.
- `substitui` — mesma função, escolha excludente. Raro; use quando é uma troca
  direta. Ex.: Bifrost `substitui: [LiteLLM]`.
- `substituido_por` — o inverso. Marca a entry que tem **alternativa padrão**
  no catálogo: quem lê o Bifrost vê `substituido_por: [New API]` e sabe para
  onde ir quando o Bifrost não cabe.

Os dois lados precisam estar preenchidos (Regra 53): quem `substitui` também
precisa aparecer no `substituido_por` do alvo, senão a relação só existe na
entry que o relatório talvez não cite. Alvo de entry legada (sem o bloco de
relações) fica de fora da cobrança. O ranker devolve as três relações no JSON
de `rank_candidates.py` — se você adicionar uma relação e ela não aparecer ali,
o campo é decoração.

**Use o nome canônico exato** do catálogo (Regra 35). Se a ferramenta é
externa ao catálogo (LiteLLM, Playwright), o nome livre é aceito.

A comparação que importa não é "quem é melhor", é **quem ganha em qual
critério**. Escreva isso na prosa da entry (`**Diferencial vs X:**`), como a
entry de Bifrost faz com Executor.sh e n8n.

## Passo 5 — Prosa da entry (o que a LLM lê para escrever o relatório)

O frontmatter é para o ranker; o corpo do bullet é para a redação. Formato:

```
- **[Tag] Nome** — uma linha de resumo.
  **O que faz:** o que é, concretamente.
  **Quando usar:** o cenário que decide a recomendação.
  **Diferencial vs X:** quando há alternativa direta no catálogo.
  **Quando evitar:** armadilha conhecida (preço, licença, limitação, região).
  (Preço/instalação: comando ou faixa. Verificar na web.)
```

Sem menção a cliente, empresa ou caso específico — a skill é
client-agnóstica (regra do `AGENTS.md`).

## Passo 6 — Fechar: gates e registro

```bash
skills/degustia-diagnostico/scripts/check-catalogo.sh --fix
```

Esse comando regenera `index.json`, roda as Regras 16–52, a suíte e a precisão
do ranker, e **retorna exit 1** se algo falhar. Se ele não passa, a entry não
está pronta — não existe "depois eu arrumo".

O que ele rejeita em entry nova (Regra 52), e que não é negociável:

| Campo | Limite |
|---|---|
| `descricao_curta` | ≥ 40 chars |
| cada item de `quando_usar` / `quando_nao` | ≥ 20 chars |
| `features` | ≥ 3 itens |
| `moeda` | USD, BRL ou EUR |
| `periodo` | mes ou ano |
| `url` | começa com http(s); obrigatória em entry estruturada |
| `complementa` / `substitui` / `substituido_por` | nome do catálogo, ou nome em `_EXTERNOS_OK` |

Depois:

- **`CHANGELOG-CATALOG.md`** — obrigatório ao **remover** ou **mergear**, e ao
  corrigir preço/plano de entry existente. Adicionar tool sozinha não exige,
  mas a entrada de 2026-11-14 mostra o padrão útil: dizer **por que** entrou e
  que lacuna preenchia.
- **Fixture de regressão** — se a ferramenta tem tradeoff sutil (licença
  copyleft, pegadinha de plano, só faz sentido em stack), ver
  `tests/golden/regressao-*.txt`.
- **`00-intro.md`** — só se a ferramenta vira exemplo da tabela de tags.

## Anti-padrões medidos

- **Duplicar com nome diferente** ("Beszel" + "Beszel self-host") quando o
  produto é o mesmo. Se a diferença é cloud vs self-host, são duas entries
  legítimas **com nomes canônicos distintos** (como `n8n` e `n8n self-host`).
- **Classificar por tecnologia** (`[Dev]` porque "é técnica") em vez de por
  problema. `[Dev]` é para ferramentas *do time de desenvolvimento*; um painel
  de monitoramento de servidor serve a quem opera infra.
- **Copiar preço do README sem checar a página de preços** — o README
  frequentemente lista um plano que já não existe (foi o caso do n8n Cloud).
- **Editar `index.json`** para "corrigir rapidinho": o próximo
  `build-index.py` sobrescreve e a correção desaparece sem aviso.
