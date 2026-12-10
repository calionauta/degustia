## Passo 3 · Entrevistar o usuário para preencher lacunas

**Antes de gerar o relatório**, entreviste o usuário (quem está executando a skill)
sobre o que faltou no transcript. O usuário conhece o cliente da conversa e pode
ter informações que não estão escritas.

Pergunte (máximo 2 rodadas de 1 pergunta cada — não paralisar):
1. O valor da hora de quem faz a tarefa (se não estiver no transcript)
2. A frequência exata de uma tarefa (se o transcript foi vago)
3. O preço atual do Concierge (se `config.yaml` tiver `null`)
4. Qual serviço foi contratado (Sutil, Encorpado, Projeto) — se não estiver claro

### O que NUNCA perguntar

- Se uma ferramenta grava, transcreve, integra, tem plano gratuito ou inclui certo recurso. Isso é fato externo: pesquise a documentação oficial neste turno.
- Qual opção de ferramenta o usuário escolhe entre alternativas ainda não curadas. A skill deve comparar catálogo, custo, configuração, contexto, complexidade e risco, então recomendar.
- Perguntas cujas respostas estão na documentação oficial do produto. Descubra via websearch; só pergunte volume, plataforma atual ou restrição do negócio quando isso não estiver no transcript.

**Teste simples:** se um mecanismo de busca ou documentação oficial pode responder,
não pergunte ao usuário. Pergunte apenas o que depende do contexto interno do cliente.

**Regra de timeout:** faça 1 pergunta por rodada. Se o usuário não responder
em 2 rodadas consecutivas, assuma com suposições explícitas imediatamente.
Nunca faça uma terceira pergunta — o silêncio é resposta.

Se o usuário **responder**: use os dados.

Se o usuário **não responder em 2 perguntas**:
1. **Assuma** com suposições explícitas ("assumindo ~X atendimentos/dia…")
2. **No relatório**: não aparecem placeholders, não aparece "consulte o consultor"
3. **No chat** (para o usuário): ao final, liste as suposições que usou:
   > "Usei estas suposições porque você não confirmou:
   > • Valor da hora: R$ XX (mínimo da faixa pesquisada na web)
   > • Preço do Concierge: não informado — não incluí no relatório
   > Confere se está ok?"

**Nunca** escreva "consulte o consultor", "pergunte ao especialista" ou equivalentes
dentro do relatório. O relatório deve ser completo e autossuficiente para o cliente
final.

