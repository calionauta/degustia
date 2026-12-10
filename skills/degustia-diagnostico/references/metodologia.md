# Metodologia — como raciocinar sobre o transcript

Base: método de produto + Jobs to be Done (JTBD) da Cali, e o modelo do "AI Tools Assessment"
(prescrever 3–7 ferramentas prontas para devolver horas por semana, focando em ganhos de
alto impacto e baixo esforço). O objetivo não é impressionar com tecnologia — é devolver tempo.

## 1. Do transcript aos casos de uso

Para cada dor mencionada, escreva um "caso de uso" no formato:

> **Tarefa hoje** (como é feito, com o quê, quantas vezes) → **Atrito** (o que dói) →
> **Resultado desejado** (o que a pessoa queria que acontecesse sozinho).

Agrupe casos parecidos. Priorize os que aparecem com **frequência alta** e **esforço de
solução baixo** — são os "ganhos rápidos". Deixe o que é raro ou complexo para "o que vem
depois".

## 2. Pensar em ângulos (não pare na primeira ideia)

Para cada caso, gere pelo menos 2 caminhos antes de escolher:
- **Caminho preguiçoso do cliente:** o que exige o mínimo de mudança de hábito? (geralmente
  um prompt salvo, um Custom GPT/Gem, uma Skill, ou uma tarefa agendada).
- **Caminho robusto:** e se o volume crescer? o que escala? (aí talvez automação/self-host).
Escolha o mais simples que resolve *de verdade* o caso atual, e cite o robusto em "o que vem
depois" quando fizer sentido.

## 3. Integrar com o que já existe

Sempre ancore a recomendação nas ferramentas e fluxos que a pessoa **já citou** (planilha,
WhatsApp, e-mail, CRM, Notion, Drive…). "Encaixar" numa ferramenta existente reduz atrito de
adoção e é mais honesto do que propor trocar tudo. Ver `ferramentas.md` para a árvore de
decisão simples-primeiro.

## 4. Suposições explícitas

Quando faltar dado (ver Passo 3 do SKILL.md), marque claramente no relatório:
- Fatos do transcript → texto normal.
- Hipóteses → prefixe com "Assumindo que…" e proponha alternativa.

Isso protege a confiança do cliente e evita prometer o que não se sabe.

## 5. Upsell honesto — o próximo passo do JTBD

O princípio: o relatório entrega valor real e **completo para o seu escopo**; o upsell é
apenas o *próximo passo natural* de quem quer ir além — nunca uma peça faltando de propósito.

- **Gratuito → serviços pagos + link para o site.** A conversa de 20 min resolve o primeiro passo (1–2
  ganhos). O convite lista os próximos caminhos com link para **degustIA.com.br**:
  Curadoria Sommelier (ficha de degustação), Concierge (acompanhamento mensal),
  Projeto (projetos e fluxos coletivos). Enquadre como "o próximo passo depende do que fizer sentido
  agora", não como "isto aqui está incompleto". Valores e planos são consultados no site.
- **Degustação → Concierge e Projeto.** Metade dos clientes quer ajuda
  para *implementar*. O concierge é acompanhamento contínuo (retainer mensal): construir
  as ferramentas, ensinar, tirar dúvidas ao longo do mês. O Projeto
  atende projetos ou fluxos que precisam de mais horas dedicadas.
  (Preços e condições consultados em degustIA.com.br)

Tom sempre de convite e cuidado, nunca de pressão ou escassez artificial.

## 6. Citações literais do transcript

Extraia falas literais do transcript e distribua no relatório. Elas provam que você ouviu
de verdade e criam identificação imediata com o cliente.

Regras:
- Extraia **2–4 falas** que capturem dor, frustração, desejo ou surpresa do cliente.
- Preserve o texto EXATO do transcript: "né", "tipo", pausas, repetições.
- **DESCARTE fala com erro óbvio de transcrição.** A transcrição automática (Zoom/Meet/
  Tactiq) erra: palavras cortadas, frases sem sentido, "essa lei de impede aí que faça
  esse trâmite aí". Se um trecho SOA estranho (sintaxe quebrada, palavras inventadas,
  repetições atrás de repetições), NÃO o use como citação — escolha outro trecho limpo,
  ou pare de citar e descreva a fala com suas palavras. Citação com erro de transcrição
  faz o relatório parecer descuidado. Regra prática: leia o trecho em voz alta mental;
  se você não consegue entender o que a pessoa quis dizer, o leitor também não vai.
- Distribua contextualmente: 1 no card "A dor" (resumo executivo, cite "o que você
  disse na conversa"), 1 em ganhos rápidos (se houver boa fala para a respectiva dor),
  1 no bônus de processo (se sinal forte).
- **Evidência por ferramenta (Encorpado):** o campo `evidencia` (1–3 trechos) no
  card "Mão na massa" embasa AQUELA recomendação. Use falas que apontem para a
  respectiva dor que a ferramenta resolve. Se várias falas curtas, use o agrupamento
  (mini-quotes empilhadas) — o template renderiza cada trecho com aspas próprias.
  NUNCA invente: cada trecho precisa existir como substring do transcript (o
  `run-golden-reais.py` valida isso mecanicamente). Sem boa fala → deixe `evidencia`
  como null; não force. **Mesma regra de transcrição:** trecho com erro óbvio de
  transcrição (sintaxe quebrada, palavra inventada) NÃO vale como evidência — escolha
  outro trecho ou deixe null. Qualidade > quantidade de citações.
- Use `<blockquote>` no HTML com o estilo definido no template.
- Nunca edite a fala para soar "melhor". A fala original é mais poderosa.
- Máximo 1 citação por seção (exceto evidencia por ferramenta, que é a seção dela).
  Se uma seção não tiver boa fala, não force — pule.

## 6b. Diagrama "Seu processo atual" (Encorpado, opcional)

O campo `fluxo_atual` (2–8 etapas) mostra ao cliente COMO as coisas funcionam hoje,
antes de qualquer mudança — contexto que ele mesmo muitas vezes não enxerga.

Regras (anti-alucinação):
- **NUNCA assuma passo que o cliente não descreveu.** Cada etapa tem um tipo:
  - `confirmado` — o cliente DESCREVEU este passo no transcript. Não precisa detalhe.
  - `lacuna` — há indício de que algo existe entre os passos, mas não foi explicado.
    O campo `detalhe` é OBRIGATÓRIO e deve dizer: o que não ficou claro + hipóteses
    prováveis (ex.: "não ficou claro como o pedido vira cobrança — hipótese: anota
    no caderno, talvez só de memória"). O template renderiza o detalhe DIRETO
    (sem prefixo "Não assumimos:" — o badge "? Algo entre os passos" + borda
    tracejada já comunicam a natureza; prefixo soa como explicação de IA).
  - `duvida` — o próprio passo é incerto. `detalhe` obrigatório com hipóteses
    (mesma regra: renderiza o trecho direto, sem prefixo).
- `ferramentas` (opcional): só ferramentas que o cliente MENCIONOU no transcript.
- O diagrama é CSS puro (flex + setas →), gerado dos dados validados pelo template —
  a LLM nunca escreve HTML do diagrama. Em mobile ele colapsa para coluna.
- Sem passos suficientes (menos de 2) ou sem clareza, deixe `fluxo_atual` null —
  a seção some.

### 6c. Encaixe por oportunidade (opcional)

Cada oportunidade pode mostrar ONDE a ferramenta entra no processo atual, com um
mini-diagrama de 3 nós: `[etapa antes] → FERRAMENTA → [etapa depois]`. Isso torna
visual o "como cada coisa se encaixa" sem repetir o fluxo inteiro em cada card
(ruído).

Regras (anti-alucinação — validadas no schema, não por instrução):
- `encaixe_fluxo.antes` e `.depois` devem ser trechos de TÍTULOS EXATOS de etapas
  do `fluxo_atual` (match por substring). O schema REJEITA título inventado e
  rejeita encaixe quando `fluxo_atual` é null (dado inconsistente).
- Preencha só quando o encaixe é claro no transcript. Sem fluxo_atual ou sem
  encaixe claro → deixe `encaixe_fluxo` null (o mini-diagrama some).
- A ferramenta exibida no mini-diagrama é a da MESMA oportunidade (automático no
  render) — não repita o nome no JSON.

## 7. Bônus: processo e cultura (só Curadoria Sommelier)

Quando a dor não é falta de ferramenta, e sim burocracia, processo mal desenhado,
ou hábitos estabelecidos, o bônus de processo (SKILL.md Passo 2.5) oferece um experimento
seguro para falhar.

Critérios de ativação no transcript:
- Cliente menciona "processo", "burocracia", "jeito antigo", "sempre foi assim".
- Cliente descreve retrabalho que não é por falta de automação, mas por falta de clareza.
- Cliente diz "todo mundo sabe, mas ninguém segue".

A profundidade varia com o sinal (ver `references/bonus-processo.md`). Mesmo sem sinal
forte, o bônus entra como parágrafo de reflexão — a landing page o promete em todo
Diagnóstico.

## 8. Checagem final antes de entregar

- Toda economia tem base (transcript ou web)? Está em faixa? Usou o valor MÍNIMO da faixa
  de hora quando o transcript não informou?
- As ferramentas propostas existem e estão disponíveis hoje (checou na web o que muda)?
- O relatório respeita os limites do tipo de serviço (`diferencas-planos.md`)?
- Preços vieram de `config.yaml`? Nenhum hardcode?
- Citações literais incluídas? São falas EXATAS do transcript, sem edição?
- (Completo) Bônus de processo está presente mesmo que em versão leve?
- Nenhum marcador `[[ ]]` sobrou? A assinatura da Cali está lá?
- O relatório entrega valor real, não enche linguiça? Cada seção tem conteúdo extraído do
  transcript, não texto genérico?
