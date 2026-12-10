# Cálculo de ROI — realista, em faixas, sempre com base

O objetivo é ganhar confiança, não impressionar. Números inflados destroem a credibilidade do
serviço. Portanto: **faixas, não absolutos**; **base sempre** (transcript ou web); **conservador
quando incerto**.

## Método (passo a passo)

### 1. Tempo economizado por tarefa
Para cada ganho rápido:
```
horas_semana = frequência_por_semana × tempo_por_ocorrência × % que a IA realmente elimina
```
- **frequência** e **tempo por ocorrência**: tire do transcript. Se não houver, é suposição
  explícita (pergunte ao usuário via Passo 3; senão assuma e marque como hipótese).
- **A estimativa inicial da LLM é um CHUTE, não um dado.** Ao montar este cálculo, o
  primeiro número que vier à cabeça ("deve economizar umas 15h/semana") quase sempre
  superestima. Assuma que ele está errado e derive de cima para baixo: quantas vezes por
  semana a tarefa aparece no transcript × quanto tempo o próprio cliente disse que leva ×
  % real que a ferramenta elimina (raro >80%). Se o cliente não deu números, use a ponta
  BAIXA e diga no relatório que é hipótese a validar.
- **% eliminado**: quase nunca é 100%. A IA acelera/rascunha, mas há revisão humana. Use uma
  faixa honesta (ex.: 50–80% do tempo da tarefa). Websearch serve para BENCHMARK de input
  ("quanto tempo uma tarefa desse tipo normalmente leva", "um agente/automação desse tipo
  costuma reduzir quanto?") — nunca para "verificar o número final de horas". Figura de
  "horas economizadas" publicada por vendors é marketing e sobrestima 30-60% (ver calibração
  abaixo); o número final vem do transcript do cliente, não da web.
- **O schema exige FAIXA** para economia de tempo (`h/semana`): número único é rejeitado
  (validator `economia_horas_deve_ser_faixa`). "4 h/semana" nunca passa; "3–5 h/semana" passa.

**Calibração (pesquisa 2026).** Estimativas de tempo por autorrelato/estimativa verbal
sobrestimam 30–60% versus medição real (time-study ou activity-log). Regras de bolso:
- Trate a primeira estimativa como autoestimativa → aplique fator de calibração **~1.4×**
  para baixo ou use a ponta mínima da faixa.
- Se o ganho parece "muito bom", quase sempre está inflado: reduza.
- Efeito real típico de IA em tarefas adequadas: 20–50% de redução (média ~30%), não 80%.

Some por tarefa → **faixa total de horas/semana** (ex.: 4–7 h/semana). Sempre intervalo.

### 2. Realismo (conceito interno — nunca "fator de adoção" no relatório)
Nem todo ganho teórico vira ganho real: curva de aprendizado, dias que a pessoa esquece de usar,
processos que começam manuais. O conceito interno é "fator de adoção" (~50–60%); mas no **relatório**,
NÃO use esse termo nem mostre um multiplicador separado (ex.: "bruto × 50%"). Em vez disso:
- Reflita o conservadorismo NO VALOR da faixa — de preferência já dentro da faixa de horas
  (ex.: "6–10 h/semana devolvidas" já é a faixa conservadora) ou aplique uma faixa de horas
  resultante menor.
- Explique em uma frase em linguagem simples por que a faixa é conservadora (curva de
  aprendizado, início em parte manual, uso gradual das ferramentas).
- Garanta que o leitor consegue re-derivar o ROI do texto (horas × valor × semanas,
  abates, valor final).
Se o ganho teórico precisa de desconto para chegar ao número final, a conta no relatório
mostra APENAS o resultado final e a explicação — não a operação intermediária.

### 3. Converter em dinheiro (faixa)
```
economia_mensal ≈ horas_semana × 4,33 × custo_da_hora
```
- **custo_da_hora**: baseie em quem faz a tarefa. Se o transcript disser salário/valor da hora,
  use. Se não, **pesquise na web** uma faixa de remuneração típica daquele papel no Brasil
  (ex.: "quanto ganha consultor de marketing por hora Brasil 2026"). A faixa que vier à
  cabeça da LLM sem pesquisa é chute — pesquise ANTES de assumir. Use APENAS o valor MÍNIMO
  da faixa pesquisada. No relatório, em vez de "não foi informado",
   use uma redação que não aponte para o cliente: "usando uma estimativa mínima da faixa típica
   de [cargo/função] no Brasil" ou "valor referencial mínimo para a função, com base em
   pesquisa de mercado". Isso evita a estranheza de o cliente ler "não foi informado" no
   relatório que recebe.
- Como sai de uma faixa de horas e um valor mínimo de custo, o resultado é naturalmente
  uma **faixa conservadora de reais/mês**. Apresente arredondado (ex.: "R$ 1.500–3.000/mês").
  Se usou valor mínimo da hora, a ponta inferior da faixa é a mais realista.

### 4. ROI líquido
```
roi_liquido_mensal ≈ economia_mensal − custo_mensal_das_ferramentas
```
Some o custo das ferramentas propostas (confirme preços na web). Mostre o custo das ferramentas
separado — transparência importa mais que um número grande.

### 5. Value Recap (seção "O que este relatório te entrega")

Além do ROI das ferramentas, o relatório entrega **horas de pesquisa economizadas** —
tempo que o cliente gastaria pesquisando soluções por conta própria.

Para `ESTIMATIVA_HORAS_PESQUISA`, use faixa conservadora:
- **Mínimo:** 2–3 h (cliente já tinha alguma noção do que precisa)
- **Máximo:** 6–10 h (cliente começou do zero, tema complexo)
- Baseie no transcript: "já pesquisei bastante" → ponta baixa. "Não faço ideia" → ponta alta.
- **Sempre em faixa** (ex.: "4–8"). Nunca número absoluto.

Esta estimativa é sobre o valor da curadoria em si — separada do ROI das ferramentas.

## Regras de apresentação

- **Sempre faixa.** "R$ 1.500–3.000/mês", "4–7 h/semana". Nunca "R$ 2.480,00".
- **Nunca copie os valores de exemplo dos marcadores `[[ ]]`.** Os marcadores têm
  `_ex_` justamente para indicar EXEMPLO DE FORMATO, não valor para copiar.
  Ex.: `FAIXA_HORAS_ex_4–7 h` — calcule seus próprios valores baseado no transcript.
- **Sempre base.** Cada número tem origem: transcript, suposição explícita, ou fonte web.
- **WebSearch de checagem.** Depois de calcular, pesquise na web para verificar se a
  faixa é plausível para aquele tipo de ferramenta/tarefa. Se a web não sustentar,
  reduza a faixa.
- **Conservador.** Na dúvida, puxe para baixo. É melhor entregar acima da promessa.
- **Sem base = não afirme.** Rebaixe para "a validar na conversa" em vez de inventar.
- **Coerência com a garantia.** O serviço promete devolver horas reais; o ROI do relatório
  precisa ser algo que a Cali defenda de cabeça erguida na conversa de revisão.

## Exemplo (formato, não valores a copiar)

> Assumindo ~15 orçamentos/semana, ~12 min cada, hoje feitos à mão. Um Custom GPT com o
> catálogo reduz ~60–80% desse tempo. Ganho estimado: **2–3 h/semana**. Com custo de hora de
> um assistente administrativo (faixa pesquisada), isso representa **R$ 700–1.400/mês**, contra
> **R$ 0–100/mês** de ferramenta (plano existente). *ROI líquido: R$ 600–1.300/mês.*
