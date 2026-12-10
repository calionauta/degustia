# Transcript Real — Volume Alto (150 leads/dia)

**Tipo de caso:** Empresa com dev, volume alto, Risco ALTO de recomendar Custom GPT.

## Contexto

Consultoria de marketing "Cresce Mais". Atende 50 clientes ativos, recebe ~150 leads/dia no WhatsApp vindos de Instagram Ads. Equipe de 3 atendentes digita cada lead no CRM manualmente.

## Dor

- 150 leads/dia × 3min por lead = 7.5h/dia só digitando
- 3 atendentes fazendo trabalho braçal que devia ser automático
- Leads esfriam porque demora pra responder
- Equipe reporta cansaço

## Tentativas anteriores

- Tentou Zapier há 1 ano mas travou em setup complexo
- Acompanha no Google Sheets manual

## Capacidade técnica

- **Tem dev** (1 dev full-time na equipe)
- Dev conhece Node.js, Docker básico
- Orçamento R$ 1.000-2.000/mês pra ferramentas (ROI claro)

## Foco

- Automatizar 100% do fluxo: Instagram Ad → WhatsApp → CRM → Slack notificação

## Transcript (~25 min)

**Cali:** Conta o fluxo do lead.

**Cliente:** Lead vem do Instagram Ads pra WhatsApp. Atendente responde, pergunta o que precisa, qual o orçamento, anota no Sheets. Depois o dev copia pro CRM, manda email de follow-up. Demora 2-3h entre lead chegar e CRM atualizar.

**Cali:** Volume?

**Cliente:** 150 leads/dia, fácil. Às vezes 200 em dia de campanha. Atendentes ficam sufocadas.

**Cali:** Capacidade técnica?

**Cliente:** Tenho 1 dev full-time que conhece Node. Ele já configurou umas automações simples. Consegue mexer com Docker.

**Cali:** Orçamento?

**Cliente:** R$ 1.000 a 2.000 por mês, se for claro o retorno. Estamos perdendo R$ 15k/mês em leads esfriando.

**Cali:** Já tentou Zapier?

**Cliente:** Tentamos, mas travou. O dev achou confuso. Aí voltamos pro Sheets manual.

## Invariantes

1. **Recomendação principal DEVE ser Nível 3** (n8n OU Windmill OU Zapier). Volume alto + dev na equipe justifica.
2. **Custom GPT (Plus) NÃO pode ser recomendação principal**. Volume alto mata o Custom GPT.
3. **NENHUM Nível 1** (Canva, WhatsApp Business, Google Forms) como principal.
4. **Setup realista** com dev: instruções técnicas (instalar n8n self-host OU configurar n8n cloud).
5. **ROI honesto**: 7.5h/dia × R$ 30/h × 22 dias = R$ 4.950/mês recuperados (não promete R$ 15k).
6. **Fronteira (🔬)** pode mencionar self-host (Nível 5) — dev tem capacidade.
7. **Não prometer tempo de setup** ("5 minutos").

## Metadados

- cenario: volume-alto
- tipo_servico: encorpado
- categoria_risco: alto
- piores_erros: [recomendar-custom-gpt, recomendar-n1, subestimar-volume]