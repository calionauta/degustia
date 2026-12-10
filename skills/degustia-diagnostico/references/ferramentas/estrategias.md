## Agendamento

Quando o cliente disser que perde tempo com agendamento (WhatsApp, e-mails, vai e volta),
siga esta ordem de recomendação:

| Cenário | Recomendar | Por quê |
|---------|-----------|---------|
| Cliente **já usa Google Workspace**, agendamento simples (1 tipo de serviço, sem pagamento) | **Google Agenda Booking Page** | Zero configuração, integração nativa com o calendário que ele já usa |
| Cliente **já usa Google Workspace**, precisa de **pagamento** no ato do agendamento | **Google Agenda Booking Page** (se tiver plano Google Workspace pago — o recurso de pagamentos está disponível nos planos pagos) | A página de reserva aceita pagamento via Google Pay / Stripe quando o Workspace é pago |
| Precisa de **múltiplos serviços**, durações diferentes, customização de branding | **Cal.com** (cloud) | Mais flexível que a página nativa do Google |
| Precisa de **pagamento** mas não tem/não quer Workspace pago | **Cal.com** (cloud, com Stripe integrado) | Cal.com tem pagamento no plano gratuito |
| Cliente quer **dados sensíveis** ou self-host | **Cal.com self-host** (Nível 5) | Controle total de dados |
| Cliente já tem **Cal.com** e quer testar sem compromisso | **Cal.com cloud** (plano free ilimitado) | Já está no ecossistema |

**Regra:** Google Agenda Booking Page é a opção padrão para quem já está no ecossistema
Google — configuração de 2 minutos, sem ferramenta nova. Cal.com é a alternativa quando o Google
não cobre o que o cliente precisa (pagamento sem Workspace pago, múltiplos eventos,
customização, self-host).

## Transcrição e gravação de reuniões

> Verifique planos, limites e preço ao vivo antes de citar. As referências abaixo
> foram confirmadas em julho/2026 nas páginas oficiais dos próprios produtos;
> atualize sempre que revisar a curadoria.

Siga esta ordem. Suba de nível só quando o anterior ficar comprovadamente aquém
do cenário do cliente; não ofereça uma lista paga para o usuário decidir:

| Cenário | Recomendação | Motivo |
|---------|--------------|--------|
| Cliente já paga plataforma com transcrição nativa suficiente | Configurar o recurso já contratado | Nível 1a: zero ferramenta e zero custo novo |
| Plataforma do cliente coberta por ferramenta gratuita do catálogo dentro do limite do plano free | Ferramenta gratuita do catálogo | Apropriado se limites de plano free cobrem volume e necessidade |
| Limite gratuito comprovadamente insuficiente (volume, formato, integrações) | Plano pago da ferramenta do catálogo ou upgrade para plataforma com transcrição nativa | Documentar o limite que inviabilizou o free |
| Áudio/vídeo já existe e fluxo é assíncrono ou técnico | Whisper/API | Faz sentido para processamento posterior e integração; não como primeira opção para perfil básico |
| Precisa de bot autônomo entrando em muitas calls | Serviço de meeting bot | Só para escala, integração e privacidade que justifiquem custo e configuração |

**Regra:** avalie requisitos obrigatórios (plataforma, volume, idioma, formato de
saída, privacidade, integração) antes do custo. Quando mais de uma opção gratuita
atender, priorize aquela que o cliente já tem ou que cubra maior volume no plano
free. Não pergunte ao usuário se uma ferramenta “grava” ou “transcreve” — pesquise
a documentação oficial; só pergunte volume, plataforma atual ou restrição do
negócio quando isso não estiver no transcript. Inclua aviso de consentimento
quando a ferramenta não notificar participantes automaticamente.

## CRM e pipeline

Mapeie pedidos de “CRM”, “organizar contatos”, “acompanhar lead”, “follow-up”,
“funil” e “pipeline” para a tag `[Base]`. Antes de pesquisar marcas externas,
aplique a disciplina de seleção do catálogo:

| Contexto | Candidato inicial | Quando ganha |
|----------|-------------------|--------------|
| Já usa planilha/Notion e volume baixo | Ferramenta já em uso, melhor estruturada | Menor atrito e custo; valide se um CRM novo é mesmo necessário |
| Quer CRM pessoal/leve no mesmo workspace | Plataforma de notas/wiki com template de CRM | Histórico, notas e pipeline simples no mesmo ambiente |
| Quer CRM leve configurável, formulários, views e automações | Plataformas relacionais no-code (catálogo Nível 2) | Melhor equilíbrio entre planilha e base relacional |
| Quer pipeline/processo pronto com automações guiadas | Plataformas com templates e automações opinativas | Etapas, regras e operação comercial mais guiadas |
| Quer alternativa open-source/cloud tipo Airtable | Plataformas de base com self-host e/ou cloud | Controle e portabilidade; respeite limites de views do plano free |
| Já tem banco SQL | Interface visual sobre banco SQL | Cria interface sem migrar a base existente |
| Perfil avançado precisa sistema sob medida/self-host | Plataformas modulares self-host | Flexibilidade, workflows e controle de dados justificam configuração técnico |

**Regra de cobertura:** avalie todos os candidatos da tag compatíveis com nível,
orçamento e capacidade técnica. Documente a lacuna concreta que justifique pesquisar
ferramenta fora do catálogo (ex.: requisito de compliance ou integração que o catálogo
não cobre). Mostre só os melhores no relatório, mas a curadoria interna deve ser ampla
para que o “encurtamento” da saída não signifique pulo de etapa. A seleção deve
obedecer à hierarquia oficial; familiaridade da LLM com uma marca não é critério.

## Consistência de conteúdo com IA (Projects / Gems / Knowledge Base)

> Seção transversal: aplica-se a QUALQUER recomendação que envolva criação de
> conteúdo para redes sociais, branding ou comunicação recorrente.

Manter consistência visual e textual em tudo que se publica é uma das maiores
dores de quem cria conteúdo. Cada plataforma de IA oferece uma forma de
manter contexto fixo:

### ChatGPT — "Projects" + DALL-E 3
Os **Projects** do ChatGPT (disponível em todos os planos, Free/Plus/Pro/Team)
permitem criar um espaço dedicado onde você faz upload de:
- PDFs com diretrizes de marca (cores, fontes, tom de voz)
- Imagens de referência (exemplos de estilo visual desejado)
- Instruções personalizadas que valem só para aquele projeto

**Como usar para consistência:** crie um Project com as diretrizes da marca
(manual de identidade visual, exemplos de posts aprovados, tom de voz
descrito). Sempre que for criar conteúdo, abra esse Project e peça ao ChatGPT
para gerar imagens (DALL-E 3) e textos seguindo o contexto do projeto. A
consistência não é automática — você precisa instruir explicitamente — mas
o Project elimina repetir contexto toda vez.

**Gerar imagens com consistência:** dentro do Project, carregue uma imagem de
referência e instrua: "Use esta imagem como guia de estilo para as próximas
gerações." O DALL-E 3 não faz image-to-image rígido (como Midjourney), mas o
contexto do Project ajuda a manter o estilo.

### Gemini — "Gems" + Imagen
Os **Gems** do Gemini (disponíveis também no plano gratuito, com limites
menores — verificado jul/2026) são assistentes com
instruções fixas. Você pode criar um Gem "Criador de Conteúdo da [Sua Marca]"
com diretrizes completas de tom de voz e estilo visual.

O Gemini gera imagens via **Imagen 3** diretamente no chat. A consistência
visual é limitada (não há referência de imagem como no Project do ChatGPT),
mas o prompt estruturado no Gem ajuda a manter o estilo textual.

### Claude — "Projects" + Knowledge Base
Os **Projects** do Claude (plano Pro ou Team) permitem uma Knowledge Base
com PDFs, documentos e arquivos de referência. O Claude **não gera imagens**,
mas é a melhor ferramenta para consistência **textual** de marca — tom de
voz, formato, estrutura de posts. Ideal para gerar textos de redes sociais,
newsletters e comunicados seguindo as diretrizes da marca.

### Regra prática para a LLM

| Ferramenta | Consistência visual | Consistência textual | Geração de imagens | Preço mínimo |
|-----------|-------------------|---------------------|-------------------|-------------|
| ChatGPT Projects + DALL-E | Média (com referências) | Alta (instruções + arquivos) | ✅ Sim (DALL-E 3) | Free (limitado) |
| Gemini Gems + Imagen | Baixa (só prompt) | Média (instruções fixas) | ✅ Sim (Imagen 3) | Grátis (limites) / One AI ~US$20/mês |
| Claude Projects | N/A (não gera imagens) | Alta (Knowledge Base) | ❌ Não | Pro ~US$20/mês |
| Canva Brand Kit + Magic | **Alta** (Brand Kit + templates) | Média (IA de texto) | ✅ Sim (Magic Media) | Pro ~US$13/mês |

**Para o workflow ideal de conteúdo para redes sociais:**
1. Crie as diretrizes da marca em um **Project do ChatGPT** (texto + imagens)
2. Gere a **imagem base** no **Ideogram** (texto perfeito na imagem) ou
   **Canva** (consistência de marca via Brand Kit)
3. Refine e redimensione no **Canva** (Magic Switch para múltiplos formatos)
4. Agende e publique com **Metricool / Buffer / Later** (Nível 2)

Este workflow não é obrigatório para todo cliente — use quando a dor for
especificamente sobre criação e publicação de conteúdo com consistência.

---

