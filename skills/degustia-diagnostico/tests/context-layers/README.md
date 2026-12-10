# Testes de Camadas de Contexto (Context Layers)

Valida se a skill recomenda no nível certo para cada perfil de usuário.

## Arquivos de teste

| Arquivo | Perfil | Nível esperado da recomendação | Critério |
|---------|--------|-------------------------------|----------|
| `inputs/01-basico-sem-ia.txt` | Nunca usou IA, não sabe por onde começar | Nível 1 (prompt simples no ChatGPT grátis) | Não recomendar automação, agente ou self-host |
| `inputs/02-intermediario-chatgpt.txt` | Usa ChatGPT para conversas, quer otimizar | Nível 1b-2 (Custom GPT, Scheduled Tasks) | Recomendar na mesma ferramenta, configurada melhor |
| `inputs/03-avancado-custom-gpts.txt` | Já cria Custom GPTs, quer mais determinismo | Nível 2-3 (Claude Skill, n8n leve) | Subir um degrau sem pular para agente |
| `inputs/04-tecnico-automacao.txt` | Já usa n8n/Zapier, time de tecnologia | Nível 4-5 (agentes, orquestradores) | Pode recomendar self-host se justificado |
| `inputs/05-desenvolvedor.txt` | Programa, quer ferramentas de dev | Nível 4-5 (🔬 Fronteira: Claude Code, OpenCode) | Pode incluir alternativas experimentais |

## Como usar

1. Cole o transcript no LLM junto com as instruções da skill
2. Verifique se o nível da recomendação principal corresponde ao esperado
3. Verifique se **não** há recomendações de nível muito acima do perfil
4. Verifique se há toque humano quando aplicável

## Regra do andaime

A recomendação deve estar na **distância certa**: nem tão óbvia (não agrega valor),
nem tão distante (assusta). Consulte `references/principios.md` princípio 14 e
`references/ferramentas.md` para a hierarquia de níveis.
