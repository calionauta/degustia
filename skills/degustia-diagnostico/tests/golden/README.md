# Golden Transcripts — Testes de Regressão da Skill

> **Isto NÃO é mutation testing.** Os arquivos `regressao-*.txt` são
> **transcripts fabricados** (input adversariais), não código mutado. O nome
> antigo era `mutation-*`; trocado em 2026-09 para não ser confundido com
> mutation testing de software. Não adicione mutmut/cosmic-ray/Stryker.

## O que são

Fixtures de regressão. Cada uma tem:

1. **Arquivo `.txt`** — transcript simulado de conversa com cliente (input)
2. **Arquivo `.json`** em `expected/` — card de validação com checks esperados

## Para que servem

- **Detectar regressão** quando a SKILL.md ou referências mudam
- **Documentar comportamento esperado** através de exemplos concretos
- **Garantir qualidade consistente** entre execuções da skill
- **Testar regras específicas** (fixtures de regressão)

## Tipos

### Golden transcripts (`transcript-*.txt`)
Cobrem setores diferentes (confeitaria, RH, estética, veterinária, etc.).
Cada um valida que o relatório gerado para aquele perfil está correto.

### Fixtures de regressão (`regressao-*.txt`)
Testam regras ESPECÍFICAS de `references/CORE/03-priorizacao.md`.
Cada fixture é um transcript projetado para exercitar UMA regra.
Se a regra mudar ou for removida, o card de validação deve falhar.

## Estrutura do card

```json
{
  "tipo": "sutil|encorpado",
  "regras_testadas": ["03-priorizacao.md Nível 1a: Google Agenda antes de ferramenta nova"],
  "deve_conter": ["Google Agenda"],
  "nao_pode_conter": ["Cal.com", "Typeform"],
  "coberto_por": "tests/test_scripts.py::TestFronteiraNaoMainstream"
}
```

| Campo | Obrigatório | Função |
|-------|-------------|--------|
| `regras_testadas` | sim | O que a fixture protege. Cite o **arquivo** de origem — `red-proof.py` falha se o arquivo não existir. |
| `deve_conter` | um dos dois | Termos que TÊM de aparecer no HTML esperado. |
| `nao_pode_conter` | um dos dois | Termos que NÃO podem aparecer. |
| `coberto_por` | só no lugar dos dois acima | Teste determinístico que prova a regra, quando ela não é expressável por termo no HTML (regra sobre slot). |

**Um card precisa discriminar.** Sem `deve_conter`/`nao_pode_conter`/`coberto_por`
ele é decoração — `red-proof.py` rejeita.

## Como rodar

```bash
python3 tests/check-cards.py        # integridade: toda fixture tem card
python3 tests/run-golden-reais.py   # semântica no HTML commitado (reais/)
python3 tests/red-proof.py          # cada card discrimina + regra viva
bash tests/run-eval.sh              # cards (termos) sobre os HTMLs esperados
```

## Como adicionar um novo

1. Crie `tests/golden/transcript-meu-setor.txt` com o transcript
2. Crie `tests/golden/expected/01-meu-setor.json` com os checks
3. Rode `bash tests/run-eval.sh` para verificar

Para fixtures de regressão:
1. Crie `tests/golden/regressao-minha-regra.txt`
2. Crie `tests/golden/expected/regressao-minha-regra.json` — **com termos que
   discriminam** (`deve_conter`/`nao_pode_conter`), ou `coberto_por` apontando
   para o teste determinístico
3. Rode `python3 tests/check-cards.py && python3 tests/red-proof.py`
4. Prove que falha: remova a regra da referência → o card tem de reprovar
   (ver `references/CORE/09-runbook.md`, "Red-proof manual")
