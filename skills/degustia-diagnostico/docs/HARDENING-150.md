# Hardening @ 150 — checklist

Objetivo: garantir que o catálogo escale até 150 (teto duro: **200**) sem
degradação. Rodar os itens de benchmark quando o catálogo passar de 100 tools.

## Estrutura de dados
- [ ] 100% das entries N4–N5 com schema completo (SCHEMA.md) — hoje 5/19
      (camofox + 4 gateways); meta: 19/19 em 3 meses
- [ ] `tag_taxonomy.json` sincronizado com a tabela de tags de `00-intro.md`
      (Regra 39 no validator)
- [ ] `CHANGELOG-CATALOG.md` registrando remoções/consolidações

## Growth gate (teto de 6 meses)
- [ ] Regra 38 ativa: warning ≥160 tools, falha >200 tools
- [ ] Revisar tags com >30% das entries (indica tag mal-definida → subdividir)
      quando chegar em 150

## Performance (FUTURO — medir ao passar de 100 tools)
- [ ] `rank_candidates.py` < 100ms p95 com 150 entries (esperado: <20ms)
- [ ] `build-index.py` < 2s com 150 entries (esperado: <1s)
- [ ] Precisão ≥ 80% nos golden reais (6 cenários de `run-golden-reais.py`)
- [ ] **Embeddings/FTS5 NÃO são prioridade:** só ativar se catálogo > 200 OU
      `rank()` > 500ms OU precisão < 80% — com BM25/overlap como fallback

## Cobertura de testes
- [ ] `test_scripts.py` (23) + `test_typos.py` (19) + `test_rank_candidates.py`
      (5) = 47 pytest, todos no pre-commit e no CI
- [ ] `validate-recommendation-policy.py` com 39 regras, no pre-commit e no CI
- [ ] Golden reais: 6 cenários end-to-end (estender quando o ranker entrar em
      produção)

## Telemetria
- [ ] `usage_telemetry.py` rodando mensalmente (Cali revisa o heatmap 1x/mês)
- [ ] Dead weight flagado (não removido) — candidates a merge/poda
- [ ] Co-ocorrências > 0.5 revisadas (cluster candidato a merge)

## Documentação
- [ ] `SCHEMA.md` atualizado a cada mudança de schema
- [ ] `references/CORE/00-workflow.md` Passo 1.4 cita `rank_candidates.py`
- [ ] `docs/watchlist.md` revisado trimestralmente
