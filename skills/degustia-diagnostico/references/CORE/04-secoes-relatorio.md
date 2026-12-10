# Seções do Relatório — Propósitos Distintos

Cada subseção tem um propósito ÚNICO. Conteúdo repetido entre seções
é o erro mais comum e o mais grave. Leia antes de gerar o JSON.

## Mão na massa — 3 subseções por card

### ⚡ Um gostinho (DICA_RAPIDA)

**Propósito:** Provar valor AGORA. Um convite para experimentar.

**Deve conter:**
- UMA ação concreta para testar imediatamente
- Tom de convite: "Pegue um e-mail que você respondeu hoje..."
- Foco em ver a ferramenta funcionando, não em configurar

**NÃO deve conter:**
- ❌ Passos de configuração ("crie", "configure", "instale", "vá em")
- ❌ Promessa de tempo ("em 5 minutos", "leva 10 min")
- ❌ Lista numerada (é uma ação só)
- ❌ Tutorial completo

### 📋 Rotina dia a dia (ROTINA_PASSOS)

**Propósito:** Como usar a ferramenta DEPOIS de configurada.

**Deve conter:**
- Passos numerados (3-6) da rotina de uso diário
- Começar com "Toda manhã", "Diariamente", "Todos os dias"
- Foco em usar, não em instalar

**NÃO deve conter:**
- ❌ "crie", "configure", "instale" (isso é configuração)
- ❌ Passos que deveriam estar no Plano de Ação
- ❌ Menos de 3 passos

### ⚠️ Toque humano (TOQUE_HUMANO)

**Propósito:** Alertar que a ação precisa de revisão humana.

**Deve conter:** ⚠️ + explicação do risco + instrução de revisão.

**NÃO deve conter:** Nada se não aplicável (deixe vazio — CSS oculta).

---

## Plano de Ação

### Primeira semana (4 dias)

**Propósito:** Sequência de CONFIGURAÇÃO — do mais rápido ao mais demorado.

**Deve conter:** Cada dia configura UMA ferramenta. Dia 1 = mais simples de adotar.

**NÃO deve conter:** Como usar no dia a dia. O "⚡ Um gostinho" da ferramenta.

### Depois da primeira semana (3 passos)

**Propósito:** Consolidação e próximos passos.

**Deve conter:** O que fazer após tudo configurado. Avaliação, ajustes.

**NÃO deve conter:** Re-configurar o que já foi configurado.

---

## Checklist anti-overlapping (verifique antes de finalizar)

- [ ] "⚡ Um gostinho" é UMA ação, não uma lista
- [ ] "⚡ Um gostinho" NÃO contém "crie", "configure", "instale"
- [ ] "⚡ Um gostinho" NÃO promete tempo
- [ ] "📋 Rotina dia a dia" NÃO contém verbos de configuração
- [ ] "📋 Rotina dia a dia" começa com "Toda manhã", "Diariamente" ou similar
- [ ] Plano de Ação não repete texto de "⚡ Um gostinho" ou "📋 Rotina dia a dia"

---

## Pós-plano: dois blocos com propósitos DIFERENTES

O relatório tem dois blocos que parecem similares mas NÃO se repetem:

| Bloco | Propósito | Conteúdo típico |
|-------|-----------|-----------------|
| **Depois da primeira semana** (passos_seguintes) | Consolidação — o que fazer com o que JÁ FOI configurado | Avaliar resultados, ajustar rotina, medir horas recuperadas, evoluir o uso |
| **O que pode vir depois** (depois) | Expansão — movimentos MAIORES que exigem ferramenta/capacidade NOVA | Automação avançada, repurposing em escala, analytics, integrações |

**Regras anti-overlap:**
- `passos_seguintes` usa APENAS as ferramentas já recomendadas no detalhamento (avaliar/ajustar/medir). Nada de ferramenta nova.
- `depois` apresenta 2–3 movimentos futuros, cada um com `ferramenta_html` indicando o que seria preciso a mais.
- Checklist: um item de `passos_seguintes` cita ferramenta fora do detalhamento? → move para `depois`. Um item de `depois` só avalia o que já existe? → move para `passos_seguintes`.
