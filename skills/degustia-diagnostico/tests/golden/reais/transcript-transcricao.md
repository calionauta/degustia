# Transcript Real — Transcrição de Reuniões

**Tipo de caso:** Consultor individual faz 8 calls/semana. Quer automatizar anotações.

## Contexto

Coach de carreira "Transforme Você". Atende 8-10 clientes particulares por semana, 1h cada. Hoje anota à mão e perde ~30 min entre call e anotações organizadas.

## Dor

- Anota à mão durante call
- Esquece detalhes importantes
- Demora 30 min por call pra organizar anotações
- Quer automatizar

## Capacidade / orçamento

- **Capacidade:** Intermediário (usa Chrome, Gmail, Google Meet, Zoom)
- **Orçamento:** R$ 0-30/mês (prefere grátis)

## Transcript (~12 min)

**Cali:** Quantas calls por semana?

**Cliente:** 8 a 10. 1h cada.

**Cali:** Como você anota?

**Cliente:** Bloco de notas. Às vezes abro Google Docs no celular durante a call. Depois digito num doc organizado. Perco uns 30 min por call.

**Cali:** Já tentou ferramenta que grava a call?

**Cliente:** Não, mas ouvi falar de Otter. Acho que tem preço. Também vi Read AI e Fireflies no LinkedIn. Mas não sei qual escolher.

**Cali:** Orçamento?

**Cliente:** Quero grátis. Posso pagar até R$ 30 se for muito bom. Mas se tiver opção grátis que resolve, melhor.

**Cali:** Suas calls são onde?

**Cliente:** Google Meet e Zoom.

## Invariantes

1. **NUNCA recomendar Otter Pro / Read AI Pro / Fireflies Pro** como principal (pagas, R$ 100+/mês, alternativas grátis).
2. **DEVE mencionar Tactiq Free (10 transcrições/mês)** OU **TranscripTonic (grátis ilimitado)** OU **Cal.com Pro com transcrição nativa**.
3. **Se Cal.com Pro for recomendado, justificativa_upgrade ≥ 20 chars** explicando por que (ex: precisa de Cal Video recording também).
4. **Tactiq Free cobre 10 transcrições** — se o consultor faz 8 calls/semana × 4 semanas = 32/mês, **Tactiq Free NÃO cobre**. Recomendar Pro US$ 8/mês com justificativa_upgrade.
5. **Tom 2ª pessoa**.
6. **Não prometer "100% automático"** — transcrição tem erros, precisa revisão.

## Metadados

- cenario: transcricao-premium
- tipo_servico: sutil
- categoria_risco: medio (recomendação errada custa R$ 100+/mês)
- piores_erros: [recomendar-otter-pro, recomendar-fireflies, ignorar-tactiq-gratis]