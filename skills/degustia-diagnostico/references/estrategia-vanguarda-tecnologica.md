# Estratégia: Fronteira (antes "Vanguarda Tecnológica")

> Arquétipo C (Technological Vanguard) — voltado para recomendações de ferramentas.

## Filosofia

Use o que há de mais novo e experimental na tecnologia. A pergunta-guia é: **"e se a gente tentasse algo que ainda está sendo descoberto?"**

## O que é a alternativa 🔬 Fronteira

A **Fronteira** é a alternativa experimental, de alto risco e alto potencial. Diferente da alternativa **📈 Avançada** (que é mais potente, mas mercado testado), a Fronteira:
- Usa tecnologia ainda em validação rápida
- Pode mudar, sumir ou ficar cara
- Exige mais adaptação do cliente
- Mas pode gerar ganhos muito maiores se acertar

**Quando usar como alternativa 🔬:**
- Cliente tem apetite para testar o novo
- A dor é grande o suficiente para justificar o risco
- Existe oportunidade de ganho muito acima da média
- O cliente (ou time) tem capacidade de absorver mudança rápida

## Processo

1. Mapeie o fluxo completo da tarefa (entrada → processamento → saída)
2. Identifique os gargalos de decisão (onde precisa de IA) vs. passos mecânicos (automação)
3. Desenhe: **automação faz a espinha dorsal, IA entra nos pontos de julgamento**
4. Considere: agente multi-canal, workflow com n8n/Windmill, self-host se dados sensíveis
5. Inclua TOQUE_HUMANO em toda etapa com consequência significativa

## Exemplos (sempre cloud primeiro; self-host só quando justificado)

| Dor | Vanguarda Tecnológica |
|-----|----------------------|
| "Perco 2h/dia respondendo orçamento no WhatsApp" | (Cloud) n8n cloud escuta WhatsApp Business API → IA classifica intento → Custom GPT responde → humano só revisa se for lead quente. Setup sem servidor. |
| "Relatório semanal leva 3h para montar" | (Cloud) Windmill cloud: busca dados de 3 APIs → IA resume → sobe no Notion → dispara e-mail. Zero toque humano. Plano gratuito suficiente para testar. |
| Agendamento é vai e volta | (Cloud) Cal.com cloud + Stripe + Zoom, cliente agenda, paga e recebe link sem intervenção. Plano free ilimitado para uso individual. |
| "Suporte espalhado em 4 canais" | (Cloud) Chatwoot cloud centraliza tudo → IA classifica e sugere resposta → humano só envia. Plano gratuito disponível. |
| "Preciso de CRM sob medida self-host" | (Self-host) NocoBase via Docker: plataforma no-code + IA, dados no seu servidor, sem custo de licença. Para quem tem capacidade técnica. |

## O que é uma boa alternativa ⚡

A Vanguarda Tecnológica deve representar o que há de **mais novo e tecnologicamente avançado** para resolver aquela dor. Não pode ser algo óbvio que já está na recomendação principal. Exemplos:

| Se a recomendação principal é… | A ⚡ vanguarda PODERIA ser… |
|-------------------------------|---------------------------|
| Um Custom GPT para e-mails | Um agente multi-canal (Mercury Agent) que lê, classifica e responde automaticamente, com revisão humana só em caso de dúvida |
| Google Agenda Booking Page | Cal.com cloud com Stripe e Zoom, onde o cliente agenda, paga e recebe o link sem intervenção |
| Planilha de CRM no Sheets | Pipefy com AI Agents de Lead Scoring e Proposta Comercial que automatizam o funil inteiro |
| ChatGPT para rascunhar textos | n8n + WhatsApp Business API + IA: lead manda mensagem, IA classifica, automação cria lead no CRM |

**Regra de ouro:** a ⚡ deve fazer o cliente pensar "uau, isso existe?". Não pode ser algo que a recomendação principal já entrega.

## Como apresentar no relatório

Sempre como **🔬 Alternativa Fronteira**, no bloco de alternativas da oportunidade. Não como seção separada.

**Regra de ouro:** ferramentas com versão cloud e self-host: apresente PRIMEIRO a cloud (gratuita se possível). Self-host só se o cliente tiver capacidade técnica ou necessidade explícita de controle de dados.

Formato:
> 🔬 Fronteira: [descrição]. Custo: [R$]. Setup: [tempo]. [url]

## Limitações

- Tecnologia pode mudar ou sumir
- Setup mais caro e demorado (horas a dias)
- Requer manutenção (diferente de um prompt que não quebra)
- Exige adaptação do cliente — pode gerar atrito
- Pode ser desproporcional para volume baixo

## Relação com as outras alternativas

- **🌱 Simples** resolve sem ferramenta — é o ponto de partida
- **📈 Avançada** é o upgrade seguro (mais potente, mercado testado)
- **🔬 Fronteira** é o salto experimental — alto risco, alto potencial
- A **Recomendação Principal** (híbrida) equilibra o que faz sentido AGORA
