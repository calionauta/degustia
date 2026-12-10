## Passo 5 · Montar o relatório

Leia **`references/estrutura-relatorio.md`** — ele mapeia cada seção do template para a
referência que a governa. Use como checklist seção por seção.

Depois escolha o template correto e preencha-o:

- Sutil → **`assets/report-gratuito.html`**
- Encorpado → **`assets/report-completo.html`**

Como preencher (determinístico):

1. Copie o template para `relatorios/YYYY-MM-dd-cliente-tipo.html` **no diretório
   de onde a skill está sendo executada** (use `pwd` para descobrir o caminho absoluto).
   Exemplo: se `pwd` retorna `/home/usuario/projetos`, o arquivo final deve ser
   `/home/usuario/projetos/relatorios/2026-07-22-joana-estruturado.html`.
   Crie a pasta `relatorios/` dentro do diretório de execução se não existir.
   **Não** crie o arquivo dentro do diretório da skill (`~/skills/degustia-diagnostico/`).
2. Substitua **todos** os marcadores `[[ ... ]]`. Não deixe nenhum `[[` no arquivo final.
3. Blocos repetíveis (ganhos rápidos, ferramentas, dias do roteiro) estão marcados com
   comentários `<!-- REPETÍVEL: ... -->`. Duplique ou remova conforme a quantidade real —
   respeitando os limites de `references/estrutura-relatorio.md` e `references/diferencas-planos.md`.
4. **Preços de serviço:** nenhum preço de serviço (Encorpado, Concierge, Projeto) aparece
   no HTML. Os templates já não têm marcadores `[[PRECO_*]]`. O convite final aponta para
   **degustIA.com.br** onde a pessoa consulta valores atualizados. Preços de ferramentas
   de terceiros (ex.: planos ChatGPT) podem aparecer nos cards — isso é custo operacional.
5. **Citações literais:** distribua as 2–4 falas extraídas no Passo 1. Use `<blockquote>`.
   No Encorpado: 1 no Resumo Executivo (blockquote), 1 nas Oportunidades (se houver boa fala),
   1 no Bônus (se sinal forte).
6. **Seção Oportunidades (merged "Para provar agora" + "Sua adega"):**
   - Callout "💡 Como ler esta seção" ANTES da lista.
   - **Layout Proposta A:** dor → card "→ Recomendação" (solução + ferramenta +
     meta rotulada Custo/Economia) → encaixe (se distinto) → "Por que esta
     ferramenta" (conexao_caso, 1 linha) → "O que foi dito" (evidência literal, se
     houver) → título explícito **"Alternativas"** com as 3 opções.
   - Cada alternativa: 🌱 Simples / 📈 Avançada / 🔬 Fronteira (descrição, custo,
     URL da ferramenta). **NUNCA** escreva tempo de configuração/estimativas.
   - **Cada alternativa DEVE diferenciar da recomendação** (ferramenta diferente
     ou configuração/estratégia/integração distinta). Nunca repetir a recomendação.
   - **Encaixe:** só quando o ponto no processo for DISTINTO (nunca duplicar entre
     oportunidades). Se o fluxo é curto e várias ferramentas caem no mesmo trecho,
     deixe encaixe null nas demais.
   - **Realismo do encaixe (crítico):** o mini-diagrama [antes → FERRAMENTA →
     depois] é uma AFIRMAÇÃO sobre o processo do cliente. Só preencha quando o
     encaixe for verdadeiro e reconhecível pelo cliente, com base no transcript:
     * a ferramenta tem RELAÇÃO com a dor da oportunidade E com as etapas;
     * a ordem antes→depois segue a sequência REAL do fluxo;
     * se a ferramenta atua numa etapa que NÃO está no fluxo (ex.: landing page
       que vem antes da compra, quando o fluxo começa na compra), deixe None —
       nunca force um encaixe só para preencher o diagrama.
     Auto-check: "se eu contar para o cliente 'entre X e Y entra a ferramenta',
     ele reconheceria? Ou estou inventando um ponto de inserção?" Em dúvida → None.
   - A Fronteira (🔬) deve representar o que há de MAIS NOVO e EXPERIMENTAL:
     agentes de IA, automações inteligentes, ferramentas de ponta ainda em validação.
     Não pode ser algo óbvio como "Custom GPT" se a recomendação principal já é um
     assistente de IA — nesse caso, a Fronteira seria um workflow integrado com n8n
     ou um agente multi-canal.
   - URLs das alternativas: pesquisadas na web e verificadas, com domínio correto.
   - Para ferramentas com versão cloud e self-host: 🔬 SEMPRE usa cloud primeiro.
     Self-host só se capacidade técnica "Avançada".
7. **Rotina diária (📅):** no Encorpado, cada card da seção "Mão na massa" inclui:
   - Quando usar (diário / semanal / sob demanda)
   - Passo a passo da rotina
   - Links verificados na web (datados com mês/ano)
   - **NUNCA** tempo de configuração/estimativas de configuração.
8. **Dica rápida de implementação:** para **toda ferramenta** recomendada no Encorpado,
   inclua o campo `DICA_RAPIDA` no card. O formato varia por camada:
   - C1 (IA genérica): prompt básico + input + uso diário
   - C2 (automação): template pronto / workflow de exemplo
   - C3 (humano-agente): prompt + contexto + interação
   - C4 (open-source): link para demo / trial / comando Docker
   Ver `references/ferramentas.md` seção "Como apresentar". Pesquise na web.
   Isso permite a pessoa testar em 5 minutos — e ver o valor de me contratar para
   implementar de verdade.
9. Mantenha o CSS e a estrutura visual intactos — a marca (creme/terracota, DM Serif +
   Inter, assinatura "Sob medida, Cali") é parte da entrega.
10. **Valor da Curadoria NÃO repete Impacto Financeiro.** As seções 9 e 10 têm propósitos
   diferentes e NÃO DEVEM compartilhar métricas:
    - **Impacto Financeiro** (seção 9): apenas ROI líquido, horas recuperadas/semana, custo ferramentas.
    - **Valor da Curadoria** (seção 10): apenas horas de pesquisa economizadas, número de ferramentas
      curadas, número de oportunidades identificadas. Zero sobreposição com a seção 9.
    Se a LLM perceber que vai repetir o mesmo número, deve ajustar o conteúdo da seção 10
    para ser exclusivo sobre o valor da curadoria em si.
10. **Ordem das seções:** siga exatamente a ordem do template. Não antecipe ou remova
   seções. Se uma seção não tiver conteúdo (ex.: sem itens para "Projetos maiores" na matriz,
   ou bônus sem sinal forte), **remova** os elementos vazios do HTML:
   - Quadrantes vazios da matriz → remova todo o `<div class="quad">` (não deixe label padrão)
   - Bônus sem conteúdo → remova a seção `<section>` inteira
   - Toque humano vazio → remova o `<div class="detail-touch">`
 11. **Coerência do roteiro de 4 dias:** os 4 dias DEVEM usar EXATAMENTE as ferramentas
   listadas na seção "Mão na massa" (Detalhamento). Cada dia mapeia uma ferramenta
   diferente, na ordem da mais simples de adotar para a de maior esforço de adoção
   (sem estimar tempo — só grau de esforço relativo: configurar o que já tem é mais
   simples que aprender uma ferramenta nova, que é mais simples que integrar sistemas).
   - Dia 1: ferramenta mais simples de adotar (ex.: configurar uma feature que já tem)
   - Dia 2: segunda mais simples
   - Dia 3: terceira
   - Dia 4: a de maior esforço de adoção
   O `DIA_X_FERRAMENTA` DEVE ser o mesmo `NOME_FERRAMENTA` de um card do Detalhamento.
   **Nunca** invente uma ferramenta para o roteiro que não esteja no Detalhamento.
12. **Estrutura HTML:** não adicione divs, classes, estilos ou scripts fora do que já
   existe no template. Não troque tags por equivalentes visuais. A estrutura HTML é
   parte do padrão visual.
13. Ao terminar, confira que abre no navegador e que imprime bem (a paginação A4 já está no CSS).
14. **Leia `references/diferencas-planos.md`** antes de preencher — ele define os limites
    numéricos e seções permitidas para cada tipo de relatório (Sutil vs Encorpado). Use como
    checklist de capacidades: o que um tipo pode ter, o outro não pode.
15. **Especificidade em cada seção:** cada parágrafo, dica e recomendação deve ser tão
    específica que o cliente se reconheça. Se a LLM escrever algo que serviria para
    qualquer outro cliente com o mesmo problema genérico, está errado. Use os dados
    extraídos do transcript (frequência, volume, ferramentas, quotes) para amarrar
    cada recomendação ao caso real. Uma dica que não menciona a situação do cliente
    é bullshit — remova ou reformule.
15. **Mostre o caminho absoluto no chat:** após gerar o arquivo, exiba no chat a mensagem:
    > "✅ Relatório salvo em:
    > `[caminho absoluto]/relatorios/2026-07-22-cliente-estruturado.html`"
    Use `pwd` para montar o caminho absoluto. Não deixe de mostrar.

**Atenção — relatório do Sutil:**
- Deve entregar **valor real e acionável**: cada ganho rápido precisa terminar com um
  "Primeiro passo" que a pessoa possa EXECUTAR hoje ou nesta semana. Nada genérico.
  Aplica-se a regra anti-genérico abaixo (se a dica servir para qualquer cliente, pergunte antes).
- Incluir 1 linha de contraste 🌱 em cada ganho rápido ("🌱 Simples: ...").
  O contraste 🌱 deve ser concreto e específico para o caso — nunca genérico.
- Deve ser **conciso**: 1–2 ganhos, sem seções extras (sem matriz, sem primeiros resultados em 4 dias,
  sem ROI detalhado, sem bônus de processo, sem rotina diária).
- Deve **deixar a pessoa curiosa**: o tom é de "isto é só o começo — o Encorpado
  mostra o mapa inteiro". O convite ao final lista os 3 serviços pagos (ver Passo 6).

Não recrie o HTML do zero nem troque a paleta: os templates já refletem o site
`calionauta.github.io/degustia`.

**Regra anti-genérico:** se em qualquer seção do relatório a LLM só consegue escrever
texto que serviria para QUALQUER cliente (dicas genéricas, observações vagas), ela DEVE
interromper e perguntar ao usuário por mais informações — antes de escrever o relatório.
Exemplo:
> "Percebi que a dica para [ferramenta] está genérica — serviria para qualquer pessoa.
> Você tem mais contexto sobre como [cliente] usa [situação específica]? Assim consigo
> tornar a recomendação mais personalizada."
Regra: é melhor perguntar e gerar um relatório mais específico do que entregar texto
genérico que quebra a promesa "sob medida".

**Regra de cloud-first e auto-hospedagem:** nunca recomende self-host (Nível 5) para
clientes com capacidade técnica "Básica" ou "Intermediária". Para ferramentas que têm
versão cloud (ex.: Cal.com, n8n, Windmill, NocoBase), SEMPRE recomendem a versão cloud
primeiro. Self-host só entra em jogo se:
- O cliente tem capacidade técnica "Avançada"
- O cliente explicitamente pediu controle de dados
- O volume ou requisito de segurança justifica o configuração adicional

