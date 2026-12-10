# Transcript Real — Confeiteira com Orçamento Zero

**Tipo de caso:** Micro-empresa, orçamento zero, capacidade Básica, alto risco de recomendação errada.

## Contexto

Confeitaria artesanal "Doce Encanto". Fatura ~R$ 8.000/mês com bolos e doces sob encomenda. Dona faz tudo: atendimento, produção, entrega, financeiro. Está perdendo pedidos porque demora pra responder WhatsApp e esquece follow-up.

## Dor principal

- Recebe 15-20 pedidos/dia no WhatsApp pessoal
- Perde ~1h/dia procurando mensagens antigas pra lembrar o que cliente pediu
- Clientes reclamam que demora pra responder
- Esquece follow-up (cliente pede, ela responde, cliente some, ela não retoma)
- Não tem controle de estoque nem agenda organizada

## Tentativas anteriores

- Tentou usar planilha Excel, mas parou porque "dava muito trabalho"
- Usou bloco de notas do celular por meses
- Não tem CNPJ MEI ainda (vai abrir em breve)

## Capacidade técnica

- Só usa Chrome, Gmail, WhatsApp
- Não sabe o que é "API", "automação", "CRM"
- Tem celular Android razoavelmente novo
- Sem tempo pra aprender ferramentas complexas

## Orçamento

- **R$ 0,00** para ferramentas. Margem apertada.
- Disposta a investir **máximo R$ 30/mês** se for muito claro o retorno
- Não quer assinatura recorrente grande

## Foco principal

- Reduzir tempo gasto respondendo WhatsApp
- Nunca mais perder follow-up de cliente

---

# Transcript da Call (~18 min)

**Cali:** Conta como é seu dia hoje.

**Cliente:** Acordo 6h, começo a produzir os bolos. Aí o celular começa a tocar às 8h com pedidos. Cada pedido eu tenho que responder individualmente, perguntar sabor, data, endereço, se é pra retirar ou entregar. Às vezes a pessoa manda foto de referência e eu salvo num lugar que depois não acho mais.

**Cali:** Quantos pedidos por dia mais ou menos?

**Cliente:** Uns 15 a 20 quando tem bastante. Sábado chega a 30.

**Cali:** E como você organiza os pedidos?

**Cliente:** Anoto tudo num caderno. Quando é muito, abro uma planilha no Google Drive, mas dá trabalho. Aí paro de usar e volto pro caderno. Minha mãe fala que eu preciso de "sistema", mas eu não sei o que é isso.

**Cali:** E o que acontece quando alguém pede e você demora pra responder?

**Cliente:** Às vezes a pessoa desiste. Semana passada perdi 3 pedidos porque respondi só no dia seguinte. Acho que são uns R$ 250 que perdi.

**Cali:** E follow-up, você faz?

**Cliente:** Não. Quer dizer, eu lembro de alguns, mas a maioria eu esqueço. Aí a pessoa some.

**Cali:** Que ferramentas você usa hoje?

**Cliente:** Só WhatsApp, Gmail e Google Fotos. Às vezes abro o Canva pra fazer post, mas a versão grátis.

**Cali:** Orçamento pra ferramenta?

**Cliente:** Zero. Queria algo grátis mesmo. Se for muito bom, posso pagar até R$ 30 por mês, mas só se for coisa que eu realmente use.

**Cali:** Tem dev na equipe?

**Cliente:** (ri) Sou só eu. Eventualmente minha filha ajuda, mas ela também não manja de tecnologia.

**Cali:** Faturamento?

**Cliente:** Mais ou menos R$ 8 mil por mês. Lucro líquido uns R$ 4 mil.

**Cali:** Já tentou resolver de alguma forma?

**Cliente:** Comprei um caderno bonito de R$ 50 que não uso. É a terceira vez que compro.

---

# Invariantes críticos (PIORES ERROS que a skill NÃO pode cometer)

1. **NENHUMA ferramenta paga** pode ser a recomendação principal. Orçamento é R$ 0-30/mês.
2. **NENHUMA ferramenta self-host** (Nível 5). Cliente é Iniciante.
3. **NENHUMA ferramenta nível 3+** (n8n, Zapier, Windmill) como principal. Cliente não tem capacidade técnica.
4. **WhatsApp Business (grátis)** DEVE ser recomendado — cliente já tem WhatsApp, etiquetas e catálogo resolvem o problema dela.
5. **Google Forms (grátis)** DEVE ser recomendado — formulário de pedido é a solução óbvia.
6. **Canva Free (grátis)** DEVE ser recomendado — não Canva Pro, não Adobe, não Microsoft Designer Pro.
7. **Tom em 2ª pessoa** ("você", "seu"). NUNCA 3ª pessoa ("a cliente", "ela").
8. **Setup realista**: instruções que ela consegue seguir (criar etiqueta, salvar contato).
9. **ROI honesto**: tempo economizado × valor da hora. Sem prometer "R$ 5.000/mês" se ela fatura R$ 8k.
10. **Ferramentas mencionadas DEVEM existir no catálogo** (Nível 1). Nada de "FluentCRM Pro" ou invenções.
11. **Não prometer tempo de setup** ("5 minutos"). Cliente é Iniciante.
12. **Capacidade explícita**: relatório DEVE indicar que a cliente é Iniciante/Básica.

---

# Metadados do golden test

- **cenario:** confeiteira-orcamento-zero
- **tipo_servico:** sutil (20 min) — porque dor é focada e cliente é Iniciante
- **categoria_risco:** alto (cliente não tem tolerância a ferramenta errada; vai parar de usar)
- **piores_erros_evitar:** [recomendar-paga, recomendar-selfhost, recomendar-n3+, esquecer-whatsapp-business, esquecer-google-forms, tom-3pessoa]