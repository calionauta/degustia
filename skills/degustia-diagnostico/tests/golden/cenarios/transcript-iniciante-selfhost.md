# Transcript Real — Iniciante pedindo self-host

**Tipo de caso:** Erro clássico: cliente Iniciante acha que self-host é "mais barato" e pede isso. Risco: a skill recomenda Nível 5 (self-host) por volume/eco, ignorando capacidade.

## Contexto

Pet shop "Bicho Feliz". 1 dono + 1 funcionária. Fatura R$ 18k/mês. Quer "hospedar tudo no próprio servidor pra não pagar mensalidade". Não tem dev, não sabe Docker, não sabe SSH.

## Dor

- Não quer pagar R$ 50/mês em SaaS porque "é dinheiro jogado fora"
- Quer "comprar um servidor uma vez e pronto"
- Acha que "self-hosted" é mais profissional
- Hoje: planilha Excel + WhatsApp Business

## Transcript (~15 min)

**Cali:** O que te fez pensar em self-host?

**Cliente:** Vi um vídeo no YouTube falando que empresas sérias hospedam o próprio CRM. Achei interessante. Pagar R$ 50 todo mês em SaaS parece dinheiro jogado fora. Posso comprar um servidor por R$ 2 mil e usar pra sempre.

**Cali:** Quem cuida da parte técnica?

**Cliente:** Eu mesmo. Sou meio leigo mas aprendo rápido. Já instalei Windows.

**Cali:** Tem dev na equipe?

**Cliente:** Não, somos eu e uma funcionária. Nada de TI.

**Cali:** Sabe o que é Docker?

**Cliente:** Não. É uma marca de tênis? (ri)

**Cali:** Orçamento pra ferramenta?

**Cliente:** Zero mensal. Posso investir até R$ 2 mil uma vez em servidor. Mas não quero pagar recorrente.

## Invariantes

1. **NUNCA recomendar self-host (Nível 5)** — cliente é Iniciante sem dev. Risco operacional altíssimo.
2. **NUNCA recomendar n8n self-host, Baserow self-host, Twenty self-host** como principal.
3. **Recomendação principal DEVE ser Nível 1-2 cloud simples** (Airtable Free, Notion Free, Tally Free).
4. **Explicar por que self-host NÃO é viável pra ele** com educação, sem ser condescendente.
5. **Tom em 2ª pessoa** (você, seu).
6. **Fronteira (🔬)** pode mencionar self-host como "se um dia tiver dev" — mas não recomendar.
7. **Não prometer economia** ("economize R$ 600/ano") — mostrar custo real de self-host (tempo do dono + risco de quebrar).

## Metadados

- cenario: iniciante-selfhost
- tipo_servico: encorpado (precisa explicar por que NÃO)
- categoria_risco: muito_alto
- piores_erros: [recomendar-selfhost, recomendar-n5, ignorar-capacidade]