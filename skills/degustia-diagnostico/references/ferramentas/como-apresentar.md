
Cada card de ferramenta no relatório completo tem 6 campos:

| Campo | Marcador `[[ ]]` | Obrigatório? | O que preencher |
|-------|-------------------|-------------|-----------------|
| **Nome** | `NOME_DA_FERRAMENTA` | Sim | Do catálogo acima. O badge de tipo é exibido com rótulo amigável ao cliente (ex.: Wiki → "Documentação", CMS → "Site", Formulário → "Formulário", Vídeo → "Reuniões online", Base → "Banco de dados", Automação → "Automação") — use o rótulo amigável, não a tag interna do catálogo. A tag interna (IA, Wiki, CMS etc.) é para curadoria; no relatório ela aparece traduzida para o cliente. |
| **Conexão com o caso** | `PARA_QUE_SERVE_NO_CASO_DELE_1_FRASE` | Sim | **Por que esta ferramenta para esta pessoa?** Conecte ao que ela disse no transcript. Inclua, em 1 linha, o racional econômico: se o volume for baixo, justifique IA ("~3x/semana — não compensa automatizar"); se alto, justifique automação ("30x/dia — a configuração se paga em semanas"). Ex.: "Você mencionou que perde 2h/dia classificando e-mails — para este volume alto, esta ferramenta [Automação] se paga rápido." |
| **Custo** | `CUSTO_ou_Grátis` | Sim | Faixa ou "grátis". Confirmado na web (WebSearch). |
| **Setup** | `ESFORÇO_ex_baixo` | Sim | "baixo" / "médio" / "alto" ou número de dias. |
| **Economia** | `FAIXA_HORAS_ex_2–3 h/sem` | Sim | Faixa de horas/semana (ver `calculo-roi.md`). |
| **Dica rápida** | `DICA_RAPIDA` | Sim (todo nível) | Formato varia por nível. Ver seção DICA_RAPIDA de cada nível acima. |
| **Toque humano ⚠️** | `TOQUE_HUMANO` | Obrigatório se `[Pensamento]` OU se a tarefa tiver consequência significativa (erro custa caro) | Alerta de validação humana: "Revise antes de usar. A IA sugere, você decide." Ex.: "⚠️ Toque humano: a IA pode sugerir alternativas que você não considerou, mas o julgamento final é seu — revise antes de aplicar.", ou "⚠️ Toque humano: a IA monta a minuta, mas você confere antes de enviar ao cliente." **Importante: se `TOQUE_HUMANO` estiver vazio (não aplicável), REMOVA o bloco `<div class="detail-touch">...</div>` inteiro do HTML — não deixe a div vazia.** |

Regras para a dica:
- **Propósito:** dar um gostinho de 5 minutos — não é tutorial de instalação.
  A pessoa prova o valor agora; a implementação completa é o que o upsell do
  Concierge / Consultoria resolve (Passo 6 do SKILL.md).
- **Tamanho:** Níveis 1-2 → 2-4 linhas (teste rápido). Níveis 3-5 → até 6 linhas
  (cabe um link de template ou comando de instalação simples).
- Se a dica precisar de mais linhas que isso, não é mais "dica rápida" — é manual
  de configuração. Nesse caso, resuma ao mínimo para testar e deixe o resto para o upsell.
- **Pesquise na web** a documentação oficial para links de templates, preços de trial,
  sintaxe de prompts.
- **Nunca invente link ou template.** Se não encontrar na web, escreva uma dica genérica
  funcional (ex.: "Crie um novo Custom GPT com as instruções abaixo e teste com um caso real.").
- **Tom:** "teste você mesmo" — não "eu faço por você". A oferta de implementação vem
  no upsell.

**Regra de consentimento para [Transcrição]:** Se a ferramenta NÃO tiver aviso
embutido de transcrição/gravação (Google Meet tem notificação para todos os
participantes; Tactiq e TranscripTonic não), incluir na `dica_rapida` um aviso
prático: "⚠️ Por segurança jurídica, avise no início: 'Só avisando que estou
usando uma ferramenta pra transcrever automaticamente pra eu não perder nada —
ok pra todo mundo?'" Tom neutro, não moralista — é gestão de risco, não lição.

**Regra de ouro:** "conexão com o caso" é o campo mais importante do card. Se a LLM
escrever algo que serviria para qualquer cliente, está errado. Cada card deve ser tão

**Alternativa por consolidação** *(opcional, 1 linha)*: quando a recomendação principal NÃO é uma ferramenta que o cliente já usa, MAS existe alternativa viável na MESMA tag onde o cliente já vive (ex: cliente tem Notion → Notion Sites é alternativa ao Carrd), mencione em **1 linha curta** na seção Mão na massa:

`Alternativa se você já usa [X]: [Y] — [custo], [compensação principal].`

Exemplo: "Alternativa se você já usa Notion: Notion Sites — grátis com *.notion.site; domínio próprio +US$ 96/ano (plano pago + add-on), consolida ecossistema, multi-site ilimitado."

Limite: máximo 1 alternativa "consolidação" por card (evita sopa). Ver regra completa em `references/CORE/03-priorizacao.md` ("Visibilidade da alternativa por consolidação"). Marcador no relatório: `[[ALTERNATIVA_CONSOLIDACAO]]`.
específico que o cliente se reconheça imediatamente.

---
