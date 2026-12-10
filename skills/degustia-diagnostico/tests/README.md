# Estratégia de Testes — DegustIA

> **Vocabulário:** este projeto **não usa mutation testing** (mutmut, cosmic-ray,
> Stryker, PIT). Nunca usou de verdade — o nome antigo (`mutation-*`,
> `mutation-runner.py`) sempre se referiu a **transcript fabricado para
> exercitar UMA regra**, com card de validação escrito à mão. Renomeado em
> 2026-09 para `regressao-*` porque um agente lendo "mutation test" podia
> (a) tentar adicionar tooling de mutação ou (b) apagar a suíte achando que era
> o padrão deprecado. Não faça nenhum dos dois.
>
> **Por que não mutation testing:** mutation testing mede se a suíte *executa* o
> código com o código mutado. Aqui o gargalo são os **oráculos** (o que é um
> relatório correto?), não o executor — mutar o render/output não descobre nada
> que os cards humanos já não peguem, e o custo é altíssimo (triagem de mutante
> equivalente, CI em horas). A regra do projeto é: **validator determinístico no
> schema + pytest**, e fixture de regressão só para regra de JULGAMENTO.

---

## As 3 camadas

```
┌──────────────────────────────────────────────────────────────────┐
│ 1. GATE DETERMINÍSTICO (segundos, zero LLM) — BLOQUEIA merge     │
│                                                                   │
│    make test-gate                                                 │
│      ├─ check-cards.py        todo `regressao-*` tem card         │
│      ├─ run-golden-reais.py   semântica no HTML COMMITADO         │
│      ├─ red-proof.py          cada card DISCRIMINA + ancora       │
│      └─ validate-recommendation-policy.py   regras estruturais    │
│                                                                   │
│    bash tests/run-eval.sh     cards (termos) sobre HTML esperado  │
│    python3 -m pytest tests/   182 testes (schema, typos, ranker)  │
│    python3 tests/eval-rank-precision.py   gate >= 80%             │
│                                                                   │
│    É a REDE DE SEGURANÇA REAL — roda em todo push/PR.             │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 2. FIXTURES DE REGRESSÃO — 35 cenários adversariais              │
│    tests/golden/regressao-*.txt  +  expected/regressao-*.{json}   │
│                                                                   │
│    Cada fixture exercita UMA regra de julgamento. Card humano diz │
│    o que deve/não pode conter. 4 têm HTML commitado (provados de  │
│    forma determinística); 30 dependem de LLM para veredito.       │
│    O gate prova que os cards DISCRIMINAM; a camada 3 prova o      │
│    veredito das que precisam de LLM.                              │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 3. VEREDITO COM LLM (SOB DEMANDA, serial)                        │
│    python3 tests/harness/run-regressao-opencode.py [--n N] [--core]│
│                                                                   │
│    Gera os HTMLs via opencode CLI (modelo free), serial com       │
│    retry/backoff em rate limit. Integrado ao .regressao-done.     │
│    Use quando: mudou regra em CORE/03-priorizacao.md, schema      │
│    novo validator, ou catálogo. ~8-20min por fixture encorpado.   │
└──────────────────────────────────────────────────────────────────┘
```

## Regra de ouro

**A camada 1 é o gate real.** Todo validator novo que a skill precisa deve
entrar como validator no schema Pydantic + teste pytest (determinístico),
**NÃO** depender de fixture de regressão com LLM para pegar regressão. Fixture
com LLM é para regras de JULGAMENTO (priorização, andaime, carga justa) que
nenhum validator consegue expressar — e roda sob demanda, não em todo commit.

## Red-proof: o card precisa saber falhar

Um card que existe mas não discrimina nada é **decoração**: passa verde hoje e
passa verde com a regra invertida amanhã. O `red-proof.py` exige 3 coisas:

| Prova | O que exige | Falha quando |
|-------|-------------|--------------|
| A. Discrimina | `deve_conter` ou `nao_pode_conter` (ou `coberto_por`) | card só com `regras_testadas` em prosa |
| B. Regra ancorada | o nome citado existe de verdade — **arquivo** (`03-priorizacao.md`), **identificador** snake_case (`encaixes_nao_devem_se_repetir`), `Classe.campo` (`FerramentaDetalhe.conexao_caso`) ou **etapa do workflow** (`Passo 5.15`) aparece em algum fonte vivo da skill | o nome não existe em lugar nenhum (regra/arquivo/campo/etapa renomeado ou removido) |
| C. Termos batem | `deve_conter` ⊆ HTML commitado, `nao_pode_conter` ∩ HTML = ∅ | HTML stale ou card errado |

**Citações de arquivo (B1) verificadas, não sugeridas.** 24 entradas de
`regras_testadas` citam o documento-fonte com a passagem conferida (ex.:
Andaime → `05-rota-decisao.md [Passo 1]`; clichês de IA →
`validacao.yaml [palavras_genericas]`; revisores →
`07-reviewer-schema.md [contradicao_transcript|url_invalida|...]`).
Sugestão automática foi medida e REJEITADA: o melhor casamento por termos
erra (ex.: "gerar HTML válido" casava com `08-meta-casos.md`) — citação falsa
é pior que aviso. Restam ~18 warnings honestos em 3 grupos: (a) asserções de
cenário da fixture, sem fonte em doc (ex.: "7 dores → foca nas 3", "Dor do
WhatsApp é a principal", "caderno + Excel"); (b) orçamento em R$ do cenário
(ex.: "Orçamento de R$50/mês respeitado" — budget do transcript, não regra
da skill); (c) referência a comportamento de revisor sem passagem literal
em doc. Warning não quebra o gate; referência morta
(arquivo/identificador/etapa inexistente), sim.

**Caso `preco-brl` (resolvido, 2026-09).** O card exigia "Preços em BRL" e
proibia "US$" — mas a SKILL vigente desde 2026-08 (commit 709da80) manda
moeda oficial direta e NUNCA converter por conta própria (cotação oscila;
74/91 ferramentas do catálogo têm preço em USD; geo-IP exibe R$ mas cobra
em EUR/USD — ver `tool-caveats.md`). O card punia comportamento correto.
Fix em 3 camadas: (1) validators `sem_conversao_cambial_inventada` em
`Oportunidade` + `ImpactoFinanceiro` (hedge + R$ é o sinal; R$ exato segue
legítimo); (2) card recalibrado para a regra nova; (3) fixture com a regra
antiga documentada como superada. Ver `CHANGELOG-SCHEMA.md v2.8`.

**Por que B olha nome, não só arquivo.** A versão antiga aceitava qualquer arquivo
existente — o card `regressao-schema-completo` citava `resumo_executivo`, campo
que **não existe** no schema (o nome foi trocado), e passava verde há meses.
Nenhum gate pegava: o arquivo (`schemas/…`) nem era citado. Agora um nome
inexistente é FAIL, não warning — inclusive quando outros nomes da mesma regra
existem (a regra afirma que aquele nome existe; ele não existe).

**Armadilha da auto-confirmação.** O corpus de nomes exclui `tests/golden/` e o
próprio `red-proof.py`. Não é paranoia: um comentário *dentro do script* citando
o nome morto bastou para torná-lo "vivo" e esconder o bug — o auditor não pode
ser fonte de verdade dos nomes que audita.

**Exceção legítima — `coberto_por`.** Regra sobre um SLOT (ex.: "🧪 Fronteira
não pode ser plataforma mainstream") não é expressável por grep no HTML inteiro:
o nome `Brevo` pode aparecer legitimamente na recomendação principal. Nesse caso
o card declara `"coberto_por": "tests/test_scripts.py::TestFronteiraNaoMainstream"`
e a prova vive num teste determinístico (schema + pytest) — que é onde o próprio
projeto manda validators morarem.

**Ancoragem não é prova.** B só garante que o card aponta para algo que existe.
Continuar verde com a regra invertida segue possível enquanto a fixture não tiver
HTML commitado — é o que as provas A/C e o red-proof manual cobrem.

**Red-proof manual (regras de julgamento).** Para as 29 fixtures sem HTML, o
veredito exige rodar a skill. O red-proof manual é: **remova/comente a regra**
em `references/CORE/03-priorizacao.md` → rode `run-regressao-opencode.py --only
<nome>` → o card tem de FALHAR. Se continuar verde, a fixture não protege nada.
Passo a passo em `references/CORE/09-runbook.md`.

## Taxa multi-run (balde 3): com que frequência a regra é seguida?

Um PASS único com retry prova pouco: a saída da LLM é probabilística.
`tests/harness/run-taxa-regressao.py` mede **taxa de acerto de primeira**
(N runs, 1 tentativa por run, sem retry de validação) com o MESMO juiz do
runner serial (`validar_html` — nenhum critério novo, só repetição):

```bash
python3 tests/harness/run-taxa-regressao.py --core --runs 3
python3 tests/harness/run-taxa-regressao.py --only sem-dor --runs 2
python3 tests/harness/run-taxa-regressao.py --core --runs 5 --gate 0.8  # exit 1 se taxa < 80%
```

Regras de integridade da medição: rate limit conta como `bloqueado` (fora do
denominador, com 1 backoff + 1 re-tentativa), nunca como FAIL; `.regressao-done`
NÃO é tocado (medir taxa não é evidência de PASS). Cada medição salva
`degustia-output/.taxa-<data>.json` — rode 1x/semana e compare (série semanal).
Taxa < 100% não é "bug": é o sinal para subir a regra a validator
determinístico (se expressável) ou documentar a flakiness.

Achado inaugural do harness (2026-09): o card `regressao-sem-dor` proibia o
termo `ganho rápido` em `nao_pode_conter`, mas o próprio template Sutil rende
"Seu ganho rápido" / "Ganho rápido 01" — fixture impossível de passar, não
flaky. Removido o termo (o card segue discriminando por `deve_conter` +
clichês) e o HTML gerado na medição foi commitado como expected (prova C).

## Gerar HTMLs das fixtures (quando precisar)

```bash
# Serial, com backoff, integrado ao .regressao-done:
cd skills/degustia-diagnostico
python3 tests/harness/run-regressao-opencode.py            # todas as pendentes
python3 tests/harness/run-regressao-opencode.py --n 5      # só 5
python3 tests/harness/run-regressao-opencode.py --only terminologia

# Env úteis:
# REGRESSAO_OPENCODE_MODEL=opencode/deepseek-v4.1-flash-free (default)
# REGRESSAO_OPENCODE_TIMEOUT=1500  (s por execução)
# REGRESSAO_MAX_ATTEMPTS=3         (tentativas por teste)
# REGRESSAO_BACKOFF_S=60           (backoff base, dobra a cada tentativa)
```

O runner tem **preflight**: antes de qualquer chamada ele confere se o modelo
ainda existe em `opencode models`. Provider renomeia família de modelo com
frequência, e um id morto custava 3 tentativas × 25min de timeout por fixture
para receber "Model unavailable" — que não é rate limit e não passa com
backoff. Se o preflight reprovar, ele sai em segundos e sugere candidatos
próximos. Para apontar outro modelo: `REGRESSAO_OPENCODE_MODEL=<provider/modelo>`.

O runner **re-valida** as marcadas em `.regressao-done` no início: se o HTML
sumiu ou falha as regras atuais (ex.: template mudou), desmarca e re-roda.
Nunca dá `rm -f` antes de gerar — evidência de PASS não é destruída.

## Por que não paralelizar

Testado em 2026-08-17: 3 workers em paralelo com modelo free saturaram o
rate limit do provider em 6/6 tentativas. Serial com backoff é mais lento
mas converge. Se o provider voltar a ter cota folgada, dá para subir o
paralelismo — mas o default é serial.

## Instalação do pre-commit hook

```bash
# De dentro do diretório da skill:
ln -sf ../../scripts/git-hooks/pre-commit .git/hooks/pre-commit
```

Para pular os testes LLM num commit específico:
```bash
SKIP_LLM_TESTS=1 git commit -m "mensagem"
```
