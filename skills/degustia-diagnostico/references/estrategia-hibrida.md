# Recomendação Principal (antes "Estratégia Híbrida")

> Estratégia híbrida — mescla abordagens (fonte: hybrid-recommendation.md).
> Esta é a metodologia para GERAR a recomendação principal do relatório, combinando
> as 3 estratégias alternativas de forma coerente.
>
> **IMPORTANTE:** o nome "híbrido" NUNCA aparece no relatório para o cliente.
> O cliente vê apenas a recomendação em si, sem rótulo de estratégia.

## Fluxo

### 1. Gere as 3 alternativas primeiro

Para cada dor do cliente, desenhe:

| # | Estratégia | Arquivo de referência | Pergunta-guia |
|---|------------|----------------------|---------------|
| 1 | Simplicidade Radical | `references/estrategia-simplicidade-radical.md` | "Qual o mínimo que resolve sem ferramenta nova?" |
| 2 | Padrão Convencional | `references/estrategia-padrao-convencional.md` | "Qual a versão mais familiar de IA?" |
| 3 | Vanguarda Tecnológica | `references/estrategia-vanguarda-tecnologica.md` | "Qual o máximo que a tecnologia permite?" |

**Importante:** gere as 3 em paralelo conceitual. Não escolha uma antes de ter as 3.

### 2. Avalie forças e fraquezas no contexto real

Para cada alternativa, avalie:

| Critério | O que perguntar |
|----------|----------------|
| **Carga Justa** | A solução pesa mais que o problema? (ver `references/principio-carga-justa.md`) |
| **Simplicidade** | A pessoa consegue manter sozinha depois de implementada? |
| **Time to Value** | Gera valor na primeira semana? |
| **Integração** | Conecta com o que o cliente já tem? |
| **Custo total** | configuração + operação cabem no orçamento? |

### 3. Recomende 1 direção primária

Escolha a estratégia que melhor equilibra os critérios acima. Geralmente será o **Padrão Convencional** ou a **Simplicidade Radical**, mas pode ser a **Fronteira** se o volume e a capacidade técnica justificarem.

### 4. Adicione traços secundários (opcional)

Pegue elementos de OUTRA estratégia desde que sejam **coerentes** com a direção primária:

- Simplicidade Radical + Padrão Convencional: "comece com o prompt, mas se organize com a planilha primeiro"
- Padrão Convencional + Fronteira: "use o Custom GPT agora, e quando o volume crescer, automatizamos o fluxo"
- NÃO combinável: Simplicidade Radical + Fronteira (são polos opostos)

### 5. Explique o que NÃO combinar

Proibido combinar:
- **Simplicidade Radical + Fronteira** na mesma recomendação — são polos opostos. Um diz "não use ferramenta", o outro diz "use a máxima ferramenta".
- **Mais de 3 ferramentas** para a mesma dor — vira sopa de ferramentas.

### 6. Explicite as compensações preservadas

Para cada decisão, deixe claro o que foi sacrificado:

> "Recomendo o Custom GPT porque o volume é baixo (~5x/semana) e você já usa ChatGPT.
> A Simplicidade Radical (planilha modelo) seria mais barata, mas exigiria mais do seu tempo.
> A Fronteira (n8n) seria mais automática, mas o configuração de 4h não se paga neste volume.
> **Compensação:** você ainda vai revisar as respostas antes de enviar — isso não é automático."

### Regra de ouro

A recomendação deve ser **estrategicamente opinada**. A LLM escolhe um lado e justifica com dados do transcript. Não é "tudo funciona" — é "isto é o que faz sentido para VOCÊ agora."

**Evite:**
- Sopa de ferramentas: 3+ ferramentas para a mesma tarefa
- Modelos contraditórios: "use IA, mas faça manual" sem explicar a compensação
- Síntese "best of all worlds": escolhas de design envolvem sacrificar algo — seja honesto sobre o que foi sacrificado

A recomendação híbrida é a **primeira opção na lista** do relatório. As alternativas (🌱 Simples, 📈 Avançada, 🔬 Fronteira) aparecem como linhas de contraste no card, nunca como recomendações concorrentes.

## Layout do contraste na seção "Para provar agora"

**Importante:** as alternativas 🌱📈🔬 NÃO devem aparecer entre a dor e a solução. O layout correto é:

1. **Dor → Solução principal** (a seta conecta diretamente a dor à recomendação)
2. **Abaixo da linha:** as alternativas 🌱📈🔬 como notas explicativas

Isso evita a confusão de o cliente achar que as alternativas fazem parte da dor ou da solução. O contraste é um comentário adicional, não parte do fluxo principal.

Exemplo visual correto:
```
01 | Dor: perco 2h agendando    →    Solução: Google Agenda Booking Page
    🌱 Simples: Combinar dia fixo · 📈 Avançada: Cal.com cloud · 🔬 Fronteira: Cal.com + Stripe + IA
```
