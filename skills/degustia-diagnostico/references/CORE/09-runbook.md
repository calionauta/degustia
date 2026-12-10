# Runbook — operações da skill

Guia passo-a-passo para as operações de manutenção da skill.

Se algo aqui ficar desatualizado, é falha do autor. Atualize junto com o código.

---

## Matriz de validações (quando rodar cada coisa)

| Camada | Quando | O que roda | Tempo | Bloqueia? |
|---|---|---|---|---|
| **Durante uso da skill** | LLM gera JSON do relatório | `model_validate()` Pydantic nos schemas | <100ms | ✅ rejeita JSON inválido na hora |
| **Pre-commit (hook local)** | `git commit` | `build-index --check` + `build-schema-docs --check` + `check-drift` + `check-render-sync` + `pytest` | ~5s | ✅ **bloqueia commit** se drift |
| **CI push/PR (GitHub)** | `git push` ou pull request | Tudo acima + `pytest tests/` + `validate-recommendation-policy` + `check-cards` + `run-golden-reais` + `red-proof` + structural | ~1min | ✅ **bloqueia merge** se falhar |
| **Fixtures de regressão (LLM)** | Mudou regra de julgamento / antes de usar com cliente real | `run-regressao-opencode.py --core` (invoca LLM para gerar relatório e comparar com o card) | ~1.5-2.5h | ❌ sob demanda — o gate determinístico cobre o essencial |

> `run-golden-reais.py` é **determinístico** (lê `tests/golden/cenarios/*.json` + HTML commitado; nenhuma chamada de LLM, nenhuma API key). Por isso é portão de CI, não sanity mensal. Quem precisa de LLM são as 30 fixtures de regressão sem HTML commitado.

**Regra prática:** se editou arquivo da skill, rode **pre-commit** antes de commitar. Se for edição grande (schema novo, ferramenta nova), rode **CI completo** local antes de push.

---

## 1. Adicionar nova ferramenta ao catálogo

**Quando:** nova ferramenta surge, relevante para o tipo de cliente do Sommelier.

### Passo 1: Editar o nivel-X.md apropriado

```markdown
---
nome: Minha Nova Ferramenta
tag: [IA]
nivel: 1
custo_min: 0
custo_max: 20
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "Free: até 100 req/dia."
url: "https://minhanovaferramenta.com"
descricao_curta: "Descrição em 1 linha."
perfil_minimo: Iniciante
---

- **[IA] Minha Nova Ferramenta** — Descrição completa.
  **O que faz:** propósito em 1-2 linhas.
  **Quando usar:** cenário ideal.
  **Diferencial:** (opcional) só se há alternativa direta.
  **Quando evitar:** (opcional) só se há armadilhas conhecidas.
```

**Atenção:** tags DEVEM estar em `references/ferramentas/00-intro.md` (tabela "Tags por tipo de problema"). Se não estiver, adicione lá primeiro.

### Passo 2: Regenerar index.json

```bash
python3 scripts/build-index.py
```

Saída esperada: `✅ index.json atualizado: N+1 ferramentas, N tags`

### Passo 3: Validar

```bash
python3 scripts/check-drift.py
```

Saída esperada: `✅ Sem drift`

### Passo 4: Commitar

```bash
git add references/ferramentas/nivel-X.md references/ferramentas/index.json
git commit -m "feat(catalogo): adicionar Minha Nova Ferramenta"
```

---

## 2. Adicionar novo campo no schema Pydantic

**Quando:** precisa de informação nova no relatório que schema atual não cobre.

### Passo 1: Editar schemas/report_X.py

```python
class MinhaClasse(BaseModel):
    model_config = {"extra": "forbid"}  # SEMPRE presente
    campo_existente: str = Field(...)
    novo_campo: str = Field(..., max_length=200)  # NOVO
```

Se campo é opcional:

```python
novo_campo: Optional[str] = Field(None, max_length=200)
```

### Passo 2: Atualizar MARKER_MAP e BLOCK_MAP

```python
MARKER_MAP_ENCORPADO = {
    # ...
    "MEU_NOVO_MARCADOR": "novo_campo",  # NOVO
}

BLOCK_MAP_ENCORPADO = {
    # Se for campo em array:
    "meu_array": ("nome_do_array", [
        ("MEU_NOVO_MARCADOR_{i}", ".novo_campo"),  # NOVO
        # ...
    ]),
}
```

### Passo 3: Adicionar [[MEU_NOVO_MARCADOR]] no template HTML

Em `assets/report-{gratuito,completo}.html`, adicione onde o campo deve aparecer:

```html
<div class="novo-campo">[[MEU_NOVO_MARCADOR]]</div>
```

### Passo 4: Atualizar CHANGELOG-SCHEMA.md

```markdown
### v2.X — mês/ano — Adicionar `novo_campo`

- **Adicionado** campo `novo_campo: str = Field(..., max_length=200)` em `MinhaClasse`
- **Razão:** [explique por quê]
- **Migração:** JSONs antigos sem este campo falham (Pydantic strict).
```

### Passo 5: Regenerar docs e validar

```bash
python3 scripts/build-schema-docs.py   # regenera references/CORE/01-schemas.md
python3 scripts/check-render-sync.py   # valida MARKER_MAP ↔ schema
```

### Passo 6: Smoke test

```bash
python3 scripts/render.py sutil /tmp/teste.html --data tests/golden/fixtures/sutil-min.json
# (ou similar — adapte conforme script render.py)
```

---

## 3. Remover campo do schema (breaking change)

**Quando:** campo virou lixo ou foi renomeado.

### Passo 1: Marcar como deprecated primeiro

Não remova direto. Em vez disso:

```python
class MinhaClasse(BaseModel):
    campo_legacy: Optional[str] = Field(
        None,
        deprecated="Será removido em v3.0. Use novo_campo.",
        max_length=200,
    )
```

Aguarde 1 semana de produção sem uso. Monitore relatórios gerados:
```bash
grep -l "campo_legacy" relatorios/*.json
```

### Passo 2: Atualizar CHANGELOG-SCHEMA.md

```markdown
### v3.0 — mês/ano — REMOVER `campo_legacy`

- **Removido** campo `campo_legacy` de `MinhaClasse`
- **Sucessor:** `novo_campo` (desde v2.X)
- **Migração:** relatórios antigos com `campo_legacy` precisarão regenerar.
```

### Passo 3: Atualizar render.py, MARKER_MAP, BLOCK_MAP, template

Remova todas as referências ao campo. Valide que `check-render-sync.py` passa.

### Passo 4: Atualizar tests/test_typos.py

Se havia teste que esperava o campo removido, atualize.

---

## 4. Debuggando drift detectado em CI

### Sintoma: "build-index.py detectou drift"

Causa: `index.json` foi commitado mas `.md` mudou (ou vice-versa).

```bash
# Ver diff
git diff references/ferramentas/

# Regenerar
python3 scripts/build-index.py
git add references/ferramentas/index.json
git commit --amend --no-edit
```

### Sintoma: "check-render-sync.py detectou drift"

Causa: MARKER_MAP referencia campo que não existe no schema, OU template usa marcador não mapeado.

```bash
python3 scripts/check-render-sync.py  # mostra o erro específico
```

Erros comuns:
- `MARKER_MAP.X = 'path' não existe no schema` → remover do MARKER_MAP OU adicionar campo
- `[[Y]] no template não está em nenhum MAP` → adicionar ao MARKER_MAP ou ao template remover

### Sintoma: "check-cards detectou fixture de regressão sem card"

Causa: alguém adicionou `tests/golden/regressao-NAME.txt` sem `expected/regressao-NAME.json`.

```bash
ls tests/golden/regressao-NOME-NOVO.txt
ls tests/golden/expected/regressao-NOME-NOVO.json  # deve existir
```

Se `expected/` não tem, criar:
```json
{
  "tipo": "sutil|encorpado",
  "regras_testadas": ["..."],
  "deve_conter": ["..."],
  "nao_pode_conter": ["..."]
}
```

---

## 5. Troubleshooting checklist

Quando algo quebra, rodar nesta ordem:

```bash
# 1. Tudo passa local?
bash tests/run-eval.sh  # se falha aqui, CI vai falhar

# 2. Drift estrutural?
python3 scripts/build-index.py --check
python3 scripts/build-schema-docs.py --check
python3 scripts/check-drift.py
python3 scripts/check-render-sync.py

# 3. Fixtures de regressão (integridade + red-proof)?
python3 tests/check-cards.py
python3 tests/red-proof.py

# 4. Testes unitários?
python3 -m pytest tests/

# 5. Policy check final?
python3 tests/validate-recommendation-policy.py
```

Se algum falha, ler a mensagem de erro — geralmente aponta a linha do problema.

### Falha "Schema rejeita X" inesperada

1. Schema é strict (`extra='forbid'`). Campos extras = erro.
2. Validator interno pode disparar com erro confuso. Olhar `model_validator` na classe.
3. Schema drift: rodar `python3 scripts/build-schema-docs.py --check`.

### Render produz HTML com [[ ]] literal

1. Marcador não está em MARKER_MAP_* → adicionar
2. Marcador é de bloco (BLOCK_MAP_*) mas template não tem `<!-- REPETÍVEL: ... -->` em volta
3. Verificar `check-render-sync.py` (deve pegar)

### Card reprova no red-proof

1. **"card NÃO discrimina"** — o card só tem `regras_testadas` em prosa. Adicione
   `deve_conter`/`nao_pode_conter`, ou declare `coberto_por` se a regra é sobre um
   slot (não expressável por grep no HTML inteiro).
2. **"regra aponta para arquivo inexistente"** — alguém renomeou/moveu a
   referência. Corrija o nome no `regras_testadas`.
3. **"regra cita identificador(es) INEXISTENTE(S)"** — a regra nomeia um campo,
   validator ou classe que não existe em nenhum fonte da skill (ex.: campo
   renomeado no schema e o card ficou para trás). Ache o nome real e corrija, ou
   troque o nome pela citação do arquivo da regra. **Não** "resolva" apagando a
   regra: o card existe para travá-la.
4. **"`deve_conter` ausente" / "`nao_pode_conter` presente"** — o HTML commitado
   e o card discordam. Ou o HTML está stale (rode `scripts/render.py` e commite),
   ou o card está errado (a regra mudou de propósito).

---

## Red-proof manual (regras de julgamento)

O gate determinístico prova que os cards **discriminam**; ele não consegue
provar o veredito de regra de julgamento (priorização, andaime, carga justa)
— isso exige rodar a skill. O procedimento:

1. Escolha uma fixture e anote o que ela protege:

   ```bash
   cat tests/golden/expected/regressao-<nome>.json | head -8   # leia regras_testadas
   ```

2. **Inverta/remova a regra** na referência que o card cita (ex.:
   `references/CORE/03-priorizacao.md`). Edite temporariamente — **não commite**.

3. Rode a fixture:

   ```bash
   python3 tests/harness/run-regressao-opencode.py --only <nome>
   ```

4. **O card tem de FALHAR.** Se continuar verde, a fixture não protege nada:
   o card está vago ou a regra não é a que ele diz testar. Conserte o card.

5. **Restaure a regra** (`git checkout -- <arquivo>`) e confirme que voltou a verde:

   ```bash
   git diff --stat   # deve estar vazio para o arquivo da regra
   ```

---

## 6. Boas práticas

### Edições mínimas

- Editar **um** arquivo por vez quando possível
- Rodar `run-eval.sh` entre edições pra isolar regressões
- Commits pequenos e descritivos

### Comentários no código

- Comentários explicam **por quê**, não o quê
- `# Mantido aqui pra evitar dependência cruzada` é aceitável (veja build-index.py)
- `# Hack: ...` é aceitável se a razão é genuína

### Naming consistente

- Snake_case em campos de schema
- UPPER_SNAKE em MARKER_MAP keys (são tokens no template)
- PascalCase em classes
- kebab-case em arquivos de script

### Antes de mergear

```bash
bash .git/hooks/pre-commit                # pre-commit (rápido, ~5s)
python3 tests/validate-recommendation-policy.py  # 24 regras (~30s)
python3 tests/run-golden-reais.py          # golden tests (~10s)
python3 scripts/build-index.py             # regenera JSON se editou .md
git diff                                   # leu tudo?
```

### Instalar pre-commit hook (1 vez)

```bash
ln -sf \
  ../../skills/degustia-diagnostico/scripts/git-hooks/pre-commit \
  .git/hooks/pre-commit
```

---

## 7. Onde pedir ajuda

- **docs:** `references/CORE/_index.md` lista todos os arquivos CORE
- **schema drift:** `scripts/check-render-sync.py` (mensagem específica)
- **build scripts:** `scripts/{inject-frontmatter,build-index,check-drift}.py` têm `--help`
- **problemas novos:** criar issue / perguntar via discord/chat