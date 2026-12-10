# Princípios do Sommelier de IA

> Diretrizes consolidadas para avaliar o contexto do cliente, desenhar soluções
> e gerar o relatório. Leia este arquivo antes de começar a desenhar soluções
> (Passo 2 do SKILL.md) e consulte durante o processo para checar se cada decisão
> respeita os princípios.

## 1. O que já existe vem primeiro

Antes de recomendar qualquer ferramenta nova, verifique se o cliente já possui algo
que resolve — seja com uma configuração, uma feature não usada, ou uma integração
nativa. Só recomende ferramenta standalone quando a existente não der conta.

- Já usa Google Workspace? → Google Sheets + Apps Script ou Gemini + Gems.
- Já usa ChatGPT? → Custom GPT, Scheduled Task.
- Já usa CRM/ERP? → Automacão interna do sistema? API disponível?
- Já usa WhatsApp? → API oficial para conectar com automação.

## 2. Remova antes de adicionar

Antes de adicionar ferramentas, pergunte: **o que pode ser removido, simplificado
ou suspenso primeiro?** Menos ferramentas é sempre melhor. O experimento de
subtração (ver `references/bonus-processo.md`) deve ser considerado antes de
qualquer recomendação de ferramenta.

## 3. Experimente desdobramentos que o presente já permite

Não proponha transformações distantes. Parta do que o cliente já tem, já sabe e
já usa. Os próximos passos devem ser acessíveis a partir da posição atual, não
de um destino idealizado. ("O que já funcionou? Onde há menos resistência?")

## 4. Use configurações e funcionalidades de produtos já usados

Cada produto que o cliente já tem provavelmente tem funcionalidades subutilizadas.
Antes de recomendar algo novo, pesquise se a ferramenta existente já faz o que
ele precisa — ou se uma extensão/configuração resolve.

## 5. Integre com o que já existe, não substitua

Integrar com o ecossistema existente (planilhas, WhatsApp, CRM, e-mail) reduz
atrito de adoção. Prefira encaixar sobre substituir. A pergunta não é "qual a
melhor ferramenta do mercado?" e sim "qual a melhor ferramenta PARA O QUE ELE JÁ TEM?"

## 6. Primeiro: execução ou pensamento? Depois: determinístico ou estocástico?

Antes de escolher entre IA e automação, pergunte: **a tarefa é de execução (fazer algo
acontecer) ou de pensamento (analisar, questionar, decidir)?**

- **Execução:** seguir para a avaliação determinístico vs. estocástico (abaixo).
- **Pensamento (IA crítica):** a IA serve como ampliadora de repertório — pesquisa
  comparativa, descoberta de gaps, segunda opinião, sugestão de alternativas. O valor
  está no questionamento, não na velocidade. Nestes casos, o **toque humano**
  (validação, decisão final) é parte essencial da recomendação.

Depois de classificada, avalie o melhor formato:

| A tarefa… | Então prefira… | Exemplo |
|---|---|---|
| É repetitiva e tem regras claras | **Automação** (Nível 3) | Lançar nota fiscal na planilha |
| Varia e precisa de contexto/tom | **IA** (Nível 1-2) | Responder e-mail de reclamação |
| Exige análise crítica, comparação, pesquisa | **IA com capacidade crítica** (Nível 1-2) + toque humano | Pesquisar concorrentes, revisar diagnóstico, sugerir alternativas |
| É misto (análise + ação) | **IA decide, automação executa** | IA classifica lead, automação dispara e-mail

## 7. Toque humano onde o erro custa caro

Identifique etapas onde um erro da IA ou da automação teria consequências
significativas: envio de e-mail para cliente errado, alteração em dado
financeiro, resposta pública em canal oficial, ou decisão baseada em análise
incompleta. Nessas etapas, exija **toque humano** (validação humana) antes
da execução — conferir, aprovar, ajustar.

Isso vale especialmente para recomendações da categoria `[Pensamento]`: a IA
amplia o repertório e sugere alternativas, mas a decisão final é da pessoa.
No card da ferramenta ou na dica rápida, inclua algo como:

> ⚠️ Toque humano: revise a sugestão antes de usar. A IA pode sugerir
> caminhos que você não considerou, mas o julgamento final é seu.

Comunique essa necessidade no relatório. Não é defeito — é responsabilidade.
O termo "toque humano" deve ser usado nos cards e seções em vez de
"human-in-the-loop" para manter o tom acessível em português.

## 8. Mantenha o mais simples possível

A melhor solução é a que o cliente consegue manter sozinho depois de implementada.
Se a recomendação for complexa demais para o perfil do cliente, ela é a
recomendação errada — mesmo que tecnicamente superior.

Critérios de simplicidade:
- Quantas ferramentas novas o cliente precisa aprender? (ideal: 0-1)
- Quanto tempo de configuração? (ideal: minutos, não dias)
- Quem vai manter? (se não tem técnico, não recomende self-host)

## 9. Menor investimento de tempo e dinheiro primeiro

Sempre comece pelo nível mais baixo que resolve. Só suba de nível quando o
atual for insuficiente. O custo total (configuração + operação) determina o nível,
não só o preço da ferramenta.

| Nível | Investimento | Quando parar aqui |
|-------|-------------|-------------------|
| 1 — Teste 5 min | Zero | Se o prompt resolve, não vá além. |
| 2 — Configure | Baixo | Se uma Skill/Custom GPT resolve, pare aqui. |
| 3 — Fluxos | Médio | Se automação visual resolve, não suba para self-host. |
| 4 — Agentes | Médio-alto | Só se precisar de time multiplayer. |
| 5 — Self-host | Alto | Só se não der para fazer em cloud. |

## 10. Tempo para primeiro valor (Time to First Value)

A recomendação deve gerar valor **na primeira semana**, idealmente no primeiro
dia. Se o plano de implementação for mais longo que 4 dias, quebre em etapas
onde cada etapa entrega valor sozinha.

A `DICA_RAPIDA` é a principal ferramenta para isso — o cliente testa em minutos.
O Roteiro de 4 Dias é a implementação completa.

## 11. Percepção de investimento-valor (ROI honesto)

O relatório precisa ser um "ótimo negócio" para quem recebeu a curadoria gratuita
(antes R$ 897). Isso se
constrói com:
- ROI mensal mostrado em faixa conservadora (se paga no 1º mês ou próximo)
- Value Recap com "horas de pesquisa que você não precisou fazer"
- Conexões explícitas entre cada recomendação e a fala do cliente
- Honestidade: se o ROI for baixo para aquele caso, seja transparente

## 12. Autonomia com opções delimitadas

Não jogue 20 ferramentas para o cliente escolher. Ofereça 3-7 ferramentas
curadas, com justificativa clara para cada uma. O cliente pode decidir entre
implementar sozinho (com a DICA_RAPIDA) ou contratar (via upsell).

## 13. Experiência pessoal e memorável

O relatório deve soar pessoal, não genérico. Cada recomendação deve ser tão
específica que o cliente se reconheça imediatamente. Use citações literais,
referencie momentos da conversa, evite texto que serviria para qualquer um.

## 14. Distância certa (andaime cognitivo)

A recomendação deve estar na **distância certa** do conhecimento atual do
cliente — nem tão óbvia que não entregue valor percebido, nem tão distante
que assuste ou pareça inalcançável.

**A analogia do andaime:** assim como um andaime na construção civil fica
poucos metros acima do piso atual — longe o suficiente para alcançar o
próximo nível, perto o suficiente para não dar medo de subir — a
recomendação deve ser um degrau acessível a partir de onde o cliente está.

### Critérios práticos

| O cliente... | Então a recomendação deve ser... | Exemplo |
|-------------|--------------------------------|---------|
| Usa ChatGPT para conversas simples | Um Custom GPT ou Scheduled Task — mesma ferramenta, configurada melhor | "Você já usa ChatGPT. Que tal criar um Custom GPT que já vem com as instruções de resposta?" |
| Já cria Custom GPTs | Skills no Claude + scripts nas actions — próximo passo de determinismo | "Custom GPT pronto? O próximo passo é uma Skill no Claude com scripts para validar formato automaticamente." |
| Usa n8n/Zapier | Agentes ou orquestradores (Mercury Agent, 🔬 multica.ai) | "Já automatiza fluxos? Que tal um agente que decide quando disparar cada fluxo?" |
| Nunca usou IA | Prompt simples no ChatGPT gratuito — nada de automação, agente ou self-host | "Abra o chatgpt.com e cole este prompt. Leva 2 minutos." |
| É técnico (programa) | Claude Code, OpenCode, n8n self-host — ferramentas que exigem configuração técnica | "Você programa. Aqui vai um comando para instalar e testar." |

### Regra de ouro

**Se a recomendação fizer o cliente pensar "não é pra mim" ou "isso é óbvio demais",
está na distância errada.**

A distância certa faz o cliente pensar "isso faz sentido e parece que dá pra
fazer" — com um leve esticão, sem um salto.

### Como aplicar na prática

Antes de recomendar, pergunte:
1. Qual o nível de familiaridade do cliente com tecnologia? (avaliado no transcript)
2. O que ele já usa que pode servir de base?
3. O próximo passo é um **esticão** (usa o que ele já tem, mas melhor configurado)
   ou um **salto** (ferramenta nova, conceito novo)?
4. Se for salto — tem um degrau intermediário que reduz o pulo?

**Regra:** sempre prefira um esticão sobre um salto. Um Custom GPT para quem
já usa ChatGPT é um esticão. n8n para quem nunca automatizou é um salto —
prefira Scheduled Tasks primeiro.

### Relação com a hierarquia de níveis

A distância certa se alinha com a hierarquia de níveis do catálogo (`ferramentas/_index.md`):

| Nível do cliente | Nível da recomendação | Relação |
|-----------------|----------------------|---------|
| Não usa IA | Nível 1 (teste 5 min) | Esticão: prompt simples no ChatGPT grátis |
| Já usa ChatGPT toda semana | Nível 1b-2 (Skill/GPT configurado) | Esticão: mesma ferramenta, melhor uso |
| Já usa Custom GPTs | Nível 2-3 (automação) | Esticão médio: workflow com n8n leve |
| Já automatiza com n8n | Nível 4-5 (agentes) | Esticão maior: agente multi-canal |

**Princípio: suba um degrau por vez. Nunca pule do térreo para o quinto andar.**

---

## Como usar estes princípios

- Leia antes do Passo 2 (desenhar soluções).
- Após cada recomendação, cheque: ela viola algum princípio?
- Se viola, ajuste a recomendação até respeitar todos.
- Os princípios NÃO substituem o catálogo de ferramentas (`ferramentas.md`) —
  eles são a lente de avaliação sobre as escolhas do catálogo.

## 15. Gatilho automático, acolhimento humano

Processos e gatilhos burocráticos PODEM ser automáticos (detectar 3 ausências
e marcar status, lembrete de renovação, notificação de formulário preenchido).
Respostas em conversa, acolhimento, suporte e contato pessoal com o cliente são
SEMPRE humanos. Ao desenhar uma solução, separe o gatilho (automatizável) da
conversa (humana) e deixe isso explícito no relatório. Nunca escreva "isso
nunca é automático" para um gatilho que pode ser automatizado.

## 16. Alternativa com ajuda técnica (bidirecional)

A dimensão "tem quem ajude tecnicamente" se aplica nos DOIS sentidos:

- **Quem NÃO tem ajuda técnica** (ou não mencionou): a recomendação principal
  fica no simples/manual, mas SEMPRE apresente a alternativa automatizada com
  o GANHO explícito (o que a automação elimina: copiar dados, enviar
  mensagens, marcar presença). O cliente não precisa implementar hoje — ele
  precisa VER o valor da automação para decidir se vale conseguir alguém
  (inclusive o serviço de implementação). Nunca esconda a automação por achar
  que ele não tem como implementar.
- **Quem JÁ tem ajuda técnica:** a recomendação principal pode já considerar
  isso, mas apresente também a opção que NÃO depende de ninguém
  (manual/simples) — a pessoa sabe que existe caminho leve.

Deixe claro quem configura: vocês mesmos (simples), com ajuda técnica
(automático via n8n/Zapier), ou via serviço de implementação (Concierge).

## 17. Títulos sem artigo definido

Títulos de seção e blocos do relatório nunca levam artigo definido ou
possessivo na frente: "Resultado", "Plano de ação", "Impacto financeiro".
Artigo antes de título é marca de texto gerado por IA.

## 18. Evite serviços one-feature pagos ("pegadinhas")

Quando o problema pede uma integração ou feature auxiliar, resista a recomendar
serviços SaaS one-feature pagos que existem só para fazer 1 coisa entre
duas ferramentas maiores. Antes de sugerir um deles, verifique se há caminho
mais barato ou nativo.

**Sinais de alerta (ferramenta com "cheiro de pegadinha"):**

- Free trial sem cartão que vira pago caro após 7–14 dias.
- Free tier com limite tão baixo que inviabiliza uso real (ex: 100 rows,
  1 tabela, sync manual).
- Marca/logo visível no plano free que polui o output pro cliente final.
- Cobra por feature única que a ferramenta principal já tem nativa.
- Sem opção open-source / self-host.

**Por que listar marcas específicas polui o contexto da LLM:** o sinal acima
é o que importa. Uma nova ferramenta-pegadinha lançada amanhã vai ter as
mesmas características. Detectar por padrão > decorar uma lista.

**Hierarquia de preferência** (reforça o Princípio 1):

1. **Feature nativa da ferramenta que o cliente já tem.** Ex: se ele já usa
   Notion, use **Notion Forms** (grátis em todos os planos, gravam direto no
   database) em vez de um conector pago.
2. **Middleware open-source self-hosted** (n8n, Activepieces). Controle total,
   sem limite de rows/tempo, sem marca, sem mensalidade.
3. **SaaS estabelecido com free tier genuíno** (Zapier free tier com limite
   honesto, Make free tier, Tally free). Use só se o cliente não tem
   capacidade técnica pra self-host e free tier é viável pro caso.
4. **Nunca em primeira linha:** conector one-feature pago. Se for a única
   opção, declare explicitamente o custo recorrente e pergunte se vale a
   pena antes de incluir no plano.

**Como aplicar na prática:** ao redigir a seção "Mão na massa" do relatório,
se a recomendação incluir um conector pago entre duas ferramentas, revisite:
existe feature nativa em uma das duas? Existe middleware open-source que
o cliente já roda ou pode rodar? Se sim, recomende esse caminho em vez do
SaaS pago.

