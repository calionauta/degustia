## Passo 6 · Upsell honesto (próximo passo do JTBD + link para o site)

**Regra central:** nenhum preço de serviço aparece no relatório. Todo o conteúdo
de upsell convida a pessoa a conhecer os serviços em **degustIA.com.br**.

### Tom

O relatório entrega valor real e completo para seu escopo. O upsell é apenas o
próximo passo natural de quem quer ir além — nunca uma peça faltando de propósito.
Tom sempre de convite e cuidado, nunca de pressão ou escassez artificial.

### Conteúdo por tipo de relatório

- **Sutil:** convite que lista os 3 serviços (Encorpado, Concierge, Projeto) sem
  preços. O texto do template já aponta para degustIA.com.br.
- **Encorpado:** usar somente os convites escolhidos pelo operador no Passo 4.5,
  antes do JSON final e da revisão. Persistir a resposta em `upsell_mode`:

| `upsell_mode` | Convites no HTML |
|---------------|-----------------|
| `nenhuma` | Nenhum convite |
| `concierge` | Apenas Concierge, com acompanhamento e garantia |
| `projeto` | Apenas convite curto para conversar sobre escopo do Projeto |
| `ambos` | Concierge e Projeto em seções separadas |

Pergunte com seleção única usando a ferramenta de pergunta disponível ou texto.
Se já houver escolha explícita para este relatório, reutilize-a. Sem resposta ou
com resposta ambígua, pause; não infira pela complexidade do diagnóstico e não
gere o JSON final. O default `nenhuma` atende dados sem o campo, não substitui a
escolha explícita em novas gerações. Sutil e notas internas não passam pelo gate.

A oferta não altera recomendações, ROI, plano de ação nem “O que pode vir depois”.
Não mapear projetos, elaborar orçamento, incluir preços, prometer entregas ou
criar projetos para justificar um convite. O Projeto recebe apenas o convite
para conversar e o link para degustIA.com.br.

### Sem abatimento (Encorpado gratuito)

O Encorpado é gratuito — não há crédito nem abatimento nos serviços seguintes.
Nunca mencione "crédito do Encorpado", "desconto" ou "primeiro mês por".

### Garantia (Encorpado, no convite ao Concierge)

> Cancele quando quiser, sem multa, sem fidelidade. E se em 60 dias
> você participou das sessões e não recuperou o investimento em horas
> economizadas, devolvo 100% do valor pago.

### Progressão explícita

Quando houver convite, indique um próximo passo sem pressão. Com `nenhuma`,
não acrescente chamada comercial. Exemplo para um convite selecionado:
> "**Próximo passo:** quando a degustação mostrar que você quer ir além,
> conheça os serviços em [degustIA.com.br](https://degustia.com.br)."
