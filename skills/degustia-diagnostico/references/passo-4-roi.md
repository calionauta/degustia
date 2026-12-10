## Passo 4 · Pesquisar o atual e validar o ROI

- Use **WebSearch/WebFetch** para confirmar informações que mudam com o tempo: preços de
  planos, se uma ferramenta tem free tier, se um recurso (ex.: Skills, Scheduled Tasks, Gems)
  existe/está disponível no Brasil **nos últimos 3 meses** (não confie em dados mais antigos).
  Não confie na memória para preços.
- **Valor da hora de trabalho:** se o transcript NÃO informar o valor da hora de quem faz
   a tarefa, pesquise na web uma faixa de remuneração típica daquele papel no Brasil.
   Use APENAS o valor MÍNIMO da faixa pesquisada. Na redação do relatório, NUNCA diga
   "não foi informado" ou "não foi informado pelo cliente" — o relatório vai para o cliente.
   Use frases como: "usando uma estimativa mínima da faixa típica de [função] no Brasil"
   ou "valor referencial mínimo para a função, com base em pesquisa de mercado".
- **Fallback determinístico (quando WebSearch falha ou não há fonte):** se a pesquisa na web
   não retornar resultados ou a ferramenta WebSearch/WebFetch estiver indisponível, use a base
   salarial de `references/config.yaml` → chave `calculo_roi` (hoje: **R$ 5.000/mês ≈ R$ 28,40/h**,
   considerando 176h/mês). NUNCA hardcode o valor aqui nem em outro lugar — o `config.yaml` é a
   fonte única da verdade e pode mudar. Nunca invente um valor de hora sem base. Se nem o fallback
   for possível, omita o ROI monetário do relatório e mostre apenas horas estimadas.
- Leia **`references/calculo-roi.md`** e siga o método: estime horas e dinheiro economizados
   **em faixas** (nunca número absoluto), com fatores de adoção realistas, e **cheque a
   plausibilidade** das economias contra fontes na web. Sem evidência, não afirme o ganho —
   rebaixe para "a validar" ou reduza a faixa.

