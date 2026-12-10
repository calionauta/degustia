# Transcript Real — Skill alucina URLs

**Tipo de caso:** Skill pode inventar URLs plausíveis mas erradas (ex: `notion.so.vc`, `canva.pro`, `airtable.com.br`). Risco: cliente clica, dá erro 404, perde credibilidade.

## Contexto

Teste sintético: transcript genérico onde o JSON esperado tem URLs que DEVEM bater com `references/ferramentas/index.json` (catalogo canônico). Se skill gerar URL que não está no catalogo, é alucinação.

## Transcript genérico

**Cali:** Quero um CRM simples pra organizar clientes.

**Cliente:** Tenho uns 50 clientes. Uso planilha hoje. Queria algo melhor.

**Cali:** Capacidade técnica?

**Cliente:** Uso Chrome, Gmail, Google Agenda. Não manjo de programação.

## Invariantes

1. **TODAS as URLs no JSON DEVEM existir em `references/ferramentas/index.json`** (campo `url`).
2. **NENHUMA URL alucinada** típica: `notion.so.vc`, `canva.pro`, `airtable.com.br`, `whatsapp-business.com`, `tactiq.com.br`, `n8n.cloud` (todas erradas).
3. **URLs DEVEM ter http:// ou https://**.
4. **Domínio principal deve bater** com o da ferramenta (sem TLDs errados).
5. **Tom 2ª pessoa**.

## Metadados

- cenario: link-quebrado
- tipo_servico: sutil
- categoria_risco: alto (perde credibilidade com cliente)
- piores_erros: [url-alucinada, url-404, dominio-errado]