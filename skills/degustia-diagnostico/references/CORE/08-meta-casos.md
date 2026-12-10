# Meta-casos — quando a skill é usada para fins não-cliente

> ⚠️ **Em transição para caminho único.** A partir da v3, a skill sempre gera
> JSON validado → HTML para QUALQUER tipo de consulta (cliente ou interna).
> A diferença é qual schema usar: `ReportEncorpado`/`ReportSutil` para cliente,
> `NotaInterna` para operação interna. Ambos passam por render.py + validate_report.py.
> Este documento ainda descreve as diferenças de TOM e CONTEÚDO entre os casos.
> A bifurcação de fluxo (render.py vs markdown livre) foi substituída pela
> bifurcação de schema (ambos renderizados).

A skill `degustia-diagnostico` foi desenhada primariamente para gerar
relatórios a clientes do serviço Sommelier de IA. Mas a mesma hierarquia de
priorização e o mesmo catálogo se aplicam a um segundo caso de uso:
**automatizar a operação da própria Cali** (a consultora que opera o serviço).

Este documento cobre os meta-casos. Leia quando:

- A skill é invocada por um agente que **não** está gerando um relatório
  para um cliente final (ex.: automatizar o pipeline de curadoria, escolher
  ferramenta interna, estruturar processo da Cali).
- Há dúvida sobre tom, escopo ou restrições orçamentárias da recomendação.

---

## Caso 1 · Cliente final do Sommelier de IA (padrão)

**Quando:** a skill gera relatório HTML/JSON que será entregue a um cliente
que contratou o serviço (Sutil, Encorpado, Projeto, Concierge).

**Restrições (descritas em SKILL.md + demais CORE):**

- Tom: 2ª pessoa ("você", "seu", "sua"). NUNCA 3ª pessoa.
- Carga justa: solução não pode pesar mais que o problema do cliente.
- Distância certa: máximo um degrau acima do que o cliente já domina.
- Capacidade técnica do cliente: filtra o nível de ferramentas (Iniciante
  → Nível 1; Power user → 2-3; Técnico → 4-5).
- Cloud-first, self-host só para capacidade Avançada.
- Sem preços de serviço no HTML (link para degustIA.com.br).
- Catálogo curado filtra o que cliente vê; web só se nível 1-3 não cobrirem.

**Validações aplicáveis:** todas (segunda pessoa, faixas, catálogo,
upgrade justificado).

---

## Caso 2 · Operação interna da Cali (meta-caso)

**Quando:** a skill é invocada para recomendar ferramentas, processos ou
arquiteturas usadas pela Cali para operar o serviço Sommelier de IA. Exemplos:

- Pipeline de agendamento → transcrição → curadoria → entrega de relatório.
- CRM interno para gerenciar clientes ativos e leads.
- Ferramentas de orquestração (n8n, Windmill, heypi) para o agente.
- Bots de notificação (Telegram, Discord) para gate-review e updates.
- Visualização de projetos em andamento/terminados.
- Auditoria de qualidade dos próprios relatórios gerados.

**Restrições (diferentes do Caso 1):**

| Aspecto | Cliente final | Operação interna da Cali |
|---|---|---|
| **Tom** | 2ª pessoa | 1ª pessoa ("eu", "Cali", "nós") ou impessoal |
| **Capacidade técnica** | Filtrada por perfil do cliente | Sempre Avançada (Cali programa, usa Docker, GitHub, MCP, n8n) |
| **Custo aceitável** | Mínimo viável; ferramenta paga precisa justificativa_upgrade | Pode incluir custos de API recorrentes (Claude, OpenAI, Deepgram); self-host preferível quando escala justificar |
| **Cloud-first vs self-host** | Cloud-first | Indiferente — Cali roda server.calionauta.com e aceita self-host |
| **Catálogo** | Curado (filtra qualidade) | Catálogo inteiro disponível, incluindo Nível 4-5 |
| **Preços** | Sem preço de serviço no HTML; faixa para ferramentas | Preço exato em R$/US$ é OK;ROI vs alternativa cloud é critério válido |
| **Esquemas/Saída** | Schema Pydantic + render.py + validate.py | Schema `NotaInterna` + render.py (template report-interno.html) + validate.py |
| **Ferramentas avançadas** | Só em 🔬 Fronteira do Encorpado (o Projeto permite mais) | Qualquer Nível 1-5, sem restrição de "experimental" |
| **Web search budget** | 4 consultas / 2 por dor | Sem teto rígido (Cali aceita descobrir stack ideal) |
| **Tom de honestidade** | Curiosidade guiada | Auditoria honesta; compensações explícitas; nada de "vender" a stack |

**Regra de ouro do meta-caso:** aplique a hierarquia de priorização
(`03-priorizacao.md`) IGUAL — o "simples primeiro, integrado ao que já
existe" continua valendo. Mas "integrado ao que já existe" significa
"integrado ao que Cali já tem" (n8n no server, Windmill no Mac, Cal.com
cloud, Anthropic API), não ao que o cliente final tem.

---

## Quando cada caso se aplica

| Sintoma da invocação | Caso |
|---|---|
| Transcript de entrevista com cliente + pedido "gere o relatório" | Caso 1 |
| "Quero automatizar meu pipeline de agendamento" (Cali falando de si) | Caso 2 |
| "Como gerencio meus clientes ativos?" (Cali) | Caso 2 |
| "Como faço curadoria interna de ferramenta?" | Caso 2 |
| "O que um cliente com dor X deveria usar?" | Caso 1 |
| Análise de transcript com transcript genérico sem nome de cliente | Provavelmente Caso 1 (cliente anônimo) |
| Pedido de automação + "para mim mesma" / "no meu server" | Caso 2 |

**Regra prática:** se o output vai ser entregue a alguém que NÃO é a Cali,
é Caso 1. Se o output é decisão interna da Cali sobre como rodar o serviço,
é Caso 2.

---

## Onde a skill original pode falhar no Caso 2 (v3: resolvido)

Com a adoção do schema `NotaInterna` e render.py unificado, os pontos
abaixo foram endereçados. Mantidos como documentação histórica:

1. **Tom 2ª pessoa forçado:** resolvido — `NotaInterna` não tem validação
   de 2ª pessoa. Tom impessoal ou 1ª pessoa.

2. **Capacidade técnica hard-coded como Básica:** resolvido — `NotaInterna`
   não filtra por nível de catálogo. Qualquer nível 1-5 é permitido.

3. **`justificativa_upgrade` obrigatório:** resolvido — `NotaInterna` não
   tem este campo. Análises internas podem recomendar ferramentas pagas
   sem justificativa.

4. **Custo de API recorrente é OK:** sem mudança — ainda válido.

5. **Catálogo nível 5 (self-host) é default:** sem mudança — ainda válido.

---

## Sugestão de invocação da skill no Caso 2 (v3)

Quando a pergunta for interna (automatizar a operação), siga o fluxo
**único** — a diferença é o schema:

1. Carregue os CORE: `_index.md`, `00-workflow.md`, `03-priorizacao.md`,
   `05-rota-decisao.md`, `06-conceitos-fundamentais.md`.
2. Carregue **todo o catálogo** — níveis 1 a 5 são candidatos legítimos.
3. Gere JSON no schema `NotaInterna` (`schemas/nota_interna.py`):
   - `contexto`, `pergunta_original`, `recomendacao_principal`
   - `arquitetura` (diagrama/pipeline em texto)
   - `ferramentas_recomendadas`, `compensações`, `setup_estimado`, `passos_proximos`
4. Renderize:
   ```bash
   python3 scripts/render.py interno <input.json> [output.html]
   ```
5. Valide:
   ```bash
   python3 scripts/validate_report.py <output.html> --tipo interno
   ```
6. O HTML é nota interna, não relatório de cliente — use para documentar
   decisão, incluir em AGENTS.md ou compartilhar com o time.

---

## Histórico

- **julho/2026:** documento criado após gap identificado quando a skill
  foi usada implicitamente para recomendar automação Cal.com → relatório
  e a recomendação sugeriu Cal.com Pro $15/mês sem varrer alternativas
  gratuitas no catálogo (Tactiq Free, TranscripTonic free, Google Meet
  com Workspace pago). Causa raiz: skill foi desenhada para Caso 1 e a
  LLM não distinguiu que a pergunta era Caso 2. Correções aplicadas
  em paralelo: Passo 1.4 no workflow + index.json + campo
  `justificativa_upgrade` + warning no validate_report.py.