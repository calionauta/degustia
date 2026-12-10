# Bônus: Processo e Cultura Organizacional

> **Apenas para a Curadoria Sommelier** (ficha de degustação, `assets/report-completo.html`).
> Não incluir no relatório de Conversa Gratuita.

Nem toda ineficiência se resolve com ferramenta. Quando o problema é
processo, burocracia ou hábito organizacional, um **experimento seguro para falhar** pode
valer mais que qualquer automação. Este bônus materializa a promessa do serviço: *"Sua empresa
não precisa de mais uma ferramenta de IA."*

## Critério de ativação

O bônus é **opcional** — só entra se houver sinal forte ou médio no transcript
(ver abaixo). Se o sinal for fraco (só dor operacional), a LLM pergunta ao usuário
se há contexto de processo que o usuário conheça. Se não houver, a seção não aparece
no relatório. Texto genérico sobre processo enfraquece o relatório — é melhor
omitir do que entregar vaga promessa.

A profundidade varia conforme o sinal no transcript:

| Sinal | O que o transcript mostra | O que entregar |
|-------|--------------------------|----------------|
| **Forte** | Cliente reclama explicitamente de burocracia, "processo confuso", "ninguém segue o fluxo", "sempre foi assim", retrabalho por falta de padrão, "reunião que podia ser e-mail" | Experimento completo com pergunta-guia específica amarrada à fala do cliente + 1 citação literal |
| **Médio** | Cliente menciona processo de passagem, mas não é a dor principal — ex.: "aí a gente faz um relatório que ninguém lê" | Experimento leve, 1 parágrafo, como "algo para testar esta semana" |
| **Fraco** | Só dor operacional; nenhuma menção a processo, burocracia ou cultura | Parágrafo de reflexão: "Parte do ganho pode vir também de simplificar o processo — vale testar esta semana." Mantém a promessa sem forçar. |

## Experimento 1: Começar pela subtração — sob medida

**Pergunta-guia (use textualmente no relatório quando aplicável):**
> "Qual a menor e mais reversível burocracia que podemos suspender por um tempo
> para observar o que acontece?" ou "Quais passos do processo podem ser removidos?"

**Exemplo de aplicação no relatório:**
> Suspender o relatório de status semanal por 15 dias. Se ninguém sentir falta, ele se foi.
> Se o sistema piorar, aprende-se algo valioso e volta-se atrás.
> Resultado esperado: 1–2 h/semana liberadas imediatamente.

**Regra:** o foco é remover o que causa **dano comprovado**, não o que parece ineficiente.

**Quando usar:** cliente reclama de relatórios/reuniões/burocracia que consomem tempo
mas ninguém sabe dizer se faz diferença.

## Experimento 2: Descobrir próximos desdobramentos possíveis

**Perguntas-guia (use a mais adequada ao contexto — escolha UMA):**
1. "Onde já há brechas e menos riscos? — olhando para o contexto atual, onde parece que
   o caminho está mais aberto para tentar algo diferente e com baixo risco?"
2. "O que já funcionou? — você consegue lembrar de um momento ou um dia específico em que
   agiu de um jeito diferente e as coisas fluíram melhor?"
3. "Qual o rumo? — dentre os caminhos abertos, qual deles parece permitir decisões e
   execução de tarefas mais fácil, mais rápido ou menos entediante?"

**Propósito:** mapear possíveis desdobramentos a partir do que o presente já oferece,
não de um objetivo distante.

**Quando usar:** cliente menciona insatisfação difusa, "não sei por onde começar",
ou descreve um ambiente travado sem uma dor clara de processo específico.

## Linguagem: subjuntiva, nunca afirmativa

Quando o bônus for incluído, a linguagem deve ser de **possibilidade, não de diagnóstico**:

| ❌ Não use | ✅ Use |
|------------|-------|
| "O problema não é de ferramenta — é de processo" | "Talvez parte do ganho esteja também em olhar para o processo" |
| "Seu processo é confuso" | "Se existir uma oportunidade de simplificar o fluxo" |
| "Você precisa mudar" | "Vale observar se há passos que podem ser removidos" |
| "O problema que você descreveu..." (afirmando que é processo) | "Pelo que você contou, pode haver também uma oportunidade de processo" |

A LLM NUNCA deve afirmar que o cliente tem um problema de processo como se fosse diagnóstico.
O tom é de sugestão exploratória: "talvez", "pode ser que", "vale testar".

## Como apresentar no relatório

1. **Título da seção:** "Além das ferramentas"
2. **Tom:** acolhedor, subjuntivo ("talvez", "pode ser que", "vale testar"),
   sem jargão de consultoria. Use "Algo para experimentar" ou "Uma observação",
   nunca "você deve" ou "recomendamos".
3. **Posição:** entre a seção "Para provar agora" e a seção "Sua adega".
   A ordem importa: primeiro os ganhos de processo, depois as ferramentas.
4. **Limite:** máximo 1 experimento por relatório. Escolha o mais adequado ao sinal.
5. **Citação:** quando o sinal for forte, inclua um `<blockquote>` com a fala literal
   do cliente que revela a dor de processo.
6. **Tamanho:** sinal forte = 4–8 linhas, médio = 2–4 linhas, fraco = 1–2 linhas.
7. **Regra de ouro:** se o experimento de processo for claramente mais relevante que
   qualquer recomendação de ferramenta, ele pode ser a recomendação PRINCIPAL, com as
   ferramentas como coadjuvantes. Isso raramente acontece, mas quando acontece, respeite.
8. **Regra do conteúdo concreto:** esta seção SÓ existe se a LLM tiver experimentos
    concretos para oferecer, amarrados a falas ou situações específicas do transcript.
    Se só consegue escrever texto genérico ("talvez vale a pena observar seu processo"),
    NÃO inclua a seção. A vaga promessa enfraquece o relatório.
    **Sinal fraco = seção removida, não texto genérico.**
9. **Título do experimento DEVE ser concreto:** o marcador `[[TIPO_EXPERIMENTO]]` nunca
    pode ser algo genérico como "descubra por onde começar". Deve ser específico como
    "Suspender o relatório semanal por 15 dias" ou "Testar um dia sem reuniões internas".
    O título concreto já entrega valor e mostra que a recomendação foi feita sob medida.
    Se a LLM só consegue pensar em título genérico, é sinal de que o experimento não é
    concreto — e a seção deve ser removida.
