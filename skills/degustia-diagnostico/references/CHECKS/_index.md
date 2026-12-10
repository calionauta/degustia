# CHECKS — Rode os scripts (não leia)

Estes scripts validam o relatório automaticamente.
NÃO leia o conteúdo — apenas RODE na ordem abaixo.

## Ordem de execução (Passo 7 automatizado)

```bash
# 1. Validação estrutural + conteúdo
python3 scripts/validate_report.py relatorios/2026-XX-XX-cliente-encorpado.html

# 2. Verificação de faixas (script legado)
bash scripts/check-faixas.sh relatorios/2026-XX-XX-cliente-encorpado.html

# 3. Verificação de marcadores (script legado)
bash scripts/validate-markers.sh relatorios/2026-XX-XX-cliente-encorpado.html

# 4. Especificidade (AVISO — sempre sai 0, nunca bloqueia)
python3 scripts/check_especificidade.py relatorios/2026-XX-XX-cliente-encorpado.html
```

Se qualquer script falhar (exit != 0), CORRIJA antes de entregar.

O passo 4 é diferente: sai 0 sempre, mesmo achando Recommendations
genéricas. Ele lista na tela o que parece servir a qualquer empresa — você
julga. Sem internet, ele fica em silêncio. Use
`DEGUSTIA_SKIP_ESPECIFICIDADE=1` para pular.
