# CORE — Leia SEMPRE (11 arquivos)

Estes 11 arquivos contêm o fluxo essencial e os dados imutáveis.
Leia na ordem abaixo antes de qualquer passo.

## 1. `references/CORE/00-workflow.md`
Fluxo completo da skill em 6 passos + validação.

## 2. `references/CORE/01-schemas.md`
Schemas Pydantic dos relatórios (Sutil, Encorpado).

## 3. `references/CORE/03-priorizacao.md`
Hierarquia oficial de priorização de recomendações.
Leia antes do Passo 2 (desenhar soluções).

## 4. `references/CORE/04-secoes-relatorio.md`
CHECKLIST anti-overlapping para as 3 subseções do Mão na massa.

## 5. `references/config.yaml`
Preços e labels de serviço. Fonte ÚNICA.

## 6. `references/CORE/05-rota-decisao.md`
Rota de Decisão: perfil → nível → tag → ferramenta.
**Leia antes do Passo 2 (desenhar soluções), junto com `03-priorizacao.md`.**

## 7. `references/CORE/06-conceitos-fundamentais.md`
Projects, Personas, Skills — os 3 conceitos que resolvem ~80% das dores.
**Leia SEMPRE antes de QUALQUER recomendação de ferramenta.**

## 8. `references/CORE/07-reviewer-schema.md`
Schema de saída dos revisores (Passo 5.15). Formato JSON único para
Revisor Contextual e Revisor Factual.
**Leia antes do Passo 5.15 (revisão com subagentes).**

## 9. `references/ferramentas.md` (entry point)
Catálogo de ferramentas modularizado em `references/ferramentas/`.
Consulte `ferramentas/_index.md` para navegar. Carregue **apenas o nível
correspondente** ao perfil do cliente, não o catálogo inteiro.
**Índice parseável:** `references/ferramentas/index.json` — usado pelo
Passo 1.4 (varredura catálogo) e por `scripts/validate_report.py`
(warning de upgrade gratuito ignorado). Habilita filtragem determinística
por tag, custo e nível.

## 10. `references/CORE/08-meta-casos.md`
Quando a skill é usada para automatizar a operação da Cali (não é cliente).
Diferenças em tom, escopo e restrições. **Leia quando a pergunta for
interna (ex.: "como automatizo meu pipeline") em vez de "o que cliente X
deveria usar".**

## 11. `references/CORE/09-runbook.md`
**Leia antes de editar a skill.** Guia passo-a-passo das 5 operações
mais comuns: adicionar ferramenta, adicionar campo no schema, remover
campo (deprecation), debuggar drift, troubleshooting checklist.
Inclui exemplos reais de cada operação.

> **Por que arquivos separados?** `ferramentas.md` e seus módulos (~1060+ linhas total)
> são carregados sob demanda. A Rota (~60 linhas) e Conceitos Fundacionais (~100 linhas)
> carregam SEMPRE. Estratégia de cache de LLM: arquivos pequenos por concern.

> ⚠️ A numeração dos arquivos (05-rota, 06-conceitos) reflete a ordem de criação;
> a **ordem de leitura** é a desta lista (Rota → Conceitos → ferramentas → Revisor → Meta → Runbook).
