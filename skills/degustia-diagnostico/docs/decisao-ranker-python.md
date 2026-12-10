# Por que o ranker é Python puro (sem SQLite, sem embeddings)

> Registro de decisão. Extraído de `PLAN-catalog-scale-150.md` (2026-08-16),
> executado e depois removido — a decisão permaneceu no código, mas o
> *porquê* não estava em lugar nenhum. Este documento é esse lugar.

## A decisão

O catálogo de ferramentas é recuperado por `scripts/rank_candidates.py`:
BM25 real calculado em Python puro sobre `index.json` + `tag_taxonomy.json`,
carregados em memória. **Sem** SQLite/FTS5, **sem** embeddings, **sem**
índice vetorial, **sem** build-step.

## Por que não SQLite/FTS5

- O catálogo cabe inteiro num dict em memória. FTS5 é índice de texto para
  coleções grandes (10k+ docs); aqui o teto declarado é **200 ferramentas**.
- Elimina de uma vez: `build-search-index.py`, `catalog.db`, drift
  DB↔YAML, uma entrada de `.gitignore`, um `--check` de DB e 2 arquivos de teste.
- O valor real da fase era **taxonomia + scoring + MMR** — que ficam intactos
  sem o banco.

## Por que não embeddings

- **Custo:** GPU ou serviço embeddings para ~200 itens não se paga.
- **Precisão:** o catálogo é de *named entities* (Treg, Executor, camofox).
  Sparse vence dense nesse regime — termo exato com accent-folding casa
  melhor que vetor. Benchmark: Acceleratech, BM25 vs embeddings.
- **Manutenção:** retreino, embeddings divergidos do frontmatter, drift.
- **Audit:** dá para depurar por que um item entrou no top-K.
- **Determinismo:** mesma entrada → mesma saída, sempre. Isso é o que
  sustenta o gate de precisão (`tests/eval-rank-precision.py`).

## Quando reconsiderar

**Só quando o catálogo passar de 200 entradas E um benchmark real mostrar
queda de precisão.** Uma condição só, não duas. Atez de 91 ferramentas, o
custo de embeddings é puro risco sem retorno.

Enquanto isso, o gate `tests/eval-rank-precision.py` mede precisão@3 contra
casos rotulados e falha se cair abaixo de 80% — é o instrumento que dispara
a revisão, não a intuição.

## Análogos usados (o que cada técnica virou)

| Técnica de retrieval | Análogo aqui | Por quê |
|---|---|---|
| Vector search (HNSW) | BM25 sobre campos indexados | catálogo é *structured*; termo exato vence vetor em named entities |
| HyDE (doc hipotético) | expansão via `tag_taxonomy.json` | "extrair backlinks" → sinônimos da tag SEO, sem chamar LLM |
| MMR | máx. 2 por cluster (tag principal, nível) | 4 gateways complementares não são 4 linhas do mesmo card |
| Reranking | score com pesos por campo (nome > descrição > tags) | ordenação determinística e explicável |
| Retrieval Plan Resolution | filtro (tag, perfil, custo_max) → top-K | rota determinística; LLM não é router |

## Consequência prática

Como o ranking é determinístico e auditável, ele pode rodar em CI. É
`tests/eval-rank-precision.py`, com gate de 80% de precisão@3, rodando em
todo push. Um ranker probabilístico não daria isso.