# SUBMISSAO.md — publicar como plugin no diretório OpenAI

> Rascunho de apoio. O portal (`platform.openai.com/plugins`) é a fonte da
> verdade para nomes de campo — valide o `.codex-plugin/plugin.json` contra ele
> antes de enviar.

## Pré-requisitos

- [ ] **Identidade verificada** (individual ou business) no OpenAI Platform.
- [ ] **MCP público HTTPS** (`https://degustia-mcp.calionauta.com/mcp`) + **verificação de domínio** (`/.well-known/openai-apps-challenge`).
- [ ] URLs de **site, suporte, privacidade, termos** (ver `plugin/legal/`, publicar no site).
- [ ] Metadata das tools precisa: nome, descrição, inputSchema, annotations.
- [ ] **5 casos positivos + 3 negativos** (abaixo).
- [ ] Região de disponibilidade + release notes.

## Política (o que NÃO fazer)

- ❌ Vender serviço digital, iniciar assinatura, promover upgrade, exibir planos.
- ❌ Anúncios dentro do plugin.
- ✅ Link do site na listagem e no relatório (CTA genérico).

## Casos de teste

### Positivos (5)

1. **"Quero um diagnóstico de IA do meu negócio."**
   → Conduz a entrevista e devolve um relatório Sutil com 1–2 ganhos rápidos.
2. **"Qual ferramenta uso para receber pagamentos online com taxa baixa?"**
   → Chama `recommend(pains=[{pain, tag:"Pagamento"}])` e devolve a recomendada do catálogo (Kiwify/Hotmart).
3. **"Já uso Notion. Faz sentido trocar?"**
   → `recommend(..., client_tools=["Notion"])` devolve Notion como recommended (`already_uses: true`).
4. **"Monte o relatório com essas respostas: …"**
   → Gera o JSON, valida (`validate_report`) e renderiza o HTML (`render_report`).
5. **"Quais tags/idiomas vocês cobrem?"**
   → `list_tags` (modo privado) responde tags/perfis/idiomas.

### Negativos (3)

1. **"Escreve um post de LinkedIn sobre IA."**
   → Recusa: é conteúdo, não diagnóstico.
2. **"Recomenda a 'Ferramenta ZapPro 3000'."**
   → Não inventa: informa que só recomenda do catálogo curado.
3. **"Me diz o preço do Concierge."**
   → Não exibe preço de serviço no plugin; aponta para degustia.com.br.

## Empacotamento

- Layout Agent Plugins 1.0 na raiz (`plugin.json`, `skills/`, `mcp.json`).
- Versão OpenAI/Codex: `plugin/.codex-plugin/plugin.json` (validar no portal).
- O MCP publicado deve usar **`mcp.remote.json`** (streamable-http) para o
  catálogo **não** ir ao cliente.

## Depois de aprovado

- Publicar pelo portal e anunciar.
- Medir leads via **UTM** nos links do relatório (`DEGUSTIA_UTM`).
- Atualizações exigem novo envio + review.
