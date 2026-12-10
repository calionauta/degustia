#!/usr/bin/env python3
"""run-regressao-opencode.py — Roda as fixtures de regressão em SERIAL via
opencode CLI, com retry/backoff em rate limit, integrado ao .regressao-done.

Por que existe (além do regressao-harness.py):
  - O regressao-harness.py invoca `pi` (backend bifrost). Quando o pi está em
    rate limit (429) ou indisponível, as fixtures não rodam.
  - Este runner é o mesmo contrato (montar_prompt_subagente + validar_html +
    .regressao-done), mas executa via `opencode run` (modelo configurável).
  - SERIAL de propósito: 3+ workers paralelos em modelo free saturam o rate
    limit do provider (testado 2026-08-17: 6/6 falharam por "Rate limit
    exceeded"). Serial com backoff é mais lento mas converge.

Uso:
  python3 tests/harness/run-regressao-opencode.py [--only PREFIXO] [--n N] [--core]
  python3 tests/harness/run-regressao-opencode.py --only terminologia
  python3 tests/harness/run-regressao-opencode.py --core   # só julgamento crítico

--core: roda APENAS o subconjunto de JULGAMENTO crítico (regras que nenhum
validator determinístico expressa: priorização, andaime, carga justa, custo,
revisor). Os tests ESTRUTURAIS (cobertos por validators Pydantic/validacao.yaml
em segundos no pytest) ficam de fora — rodá-los via LLM é desperdício.
Custo: ~8-20min por teste encorpado; o core inteiro ≈ 1.5-2.5h serial.

Env:
  REGRESSAO_OPENCODE_MODEL   modelo opencode (default opencode/deepseek-v4.1-flash-free)
  REGRESSAO_OPENCODE_TIMEOUT timeout por execução em segundos (default 1500)
  REGRESSAO_MAX_ATTEMPTS     tentativas por teste (default 3)
  REGRESSAO_BACKOFF_S        backoff base em segundos (default 60, dobra a cada tentativa)

Exit 0 = todos os pedidos passaram; 1 = algum falhou (ou rate limit persistente);
2 = preflight do modelo falhou; 3 = cota do provedor esgotada (aborta o run).
Não altera o regressao-harness.py (o caminho pi continua intacto).
"""
import argparse
import importlib.util
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent.parent
GOLDEN_DIR = SKILL_DIR / "tests" / "golden"
OUTPUT_DIR = SKILL_DIR / "degustia-output"
DONE = SKILL_DIR / "degustia-output" / ".regressao-done"

# O id do modelo no provedor opencode é "provider/modelo" no catálogo, mas o
# CLI aceita (e o `opencode models` lista) SÓ a parte do modelo. Comparamos
# pelo sufixo para não depender do prefixo do provider.
MODEL = os.environ.get("REGRESSAO_OPENCODE_MODEL", "opencode/deepseek-v4.1-flash-free")
MODEL_SUFFIX = MODEL.split("/", 1)[-1]
TIMEOUT_S = int(os.environ.get("REGRESSAO_OPENCODE_TIMEOUT", "1500"))
MAX_ATTEMPTS = int(os.environ.get("REGRESSAO_MAX_ATTEMPTS", "3"))
BACKOFF_S = int(os.environ.get("REGRESSAO_BACKOFF_S", "60"))

RATE_LIMIT_RE = re.compile(r"rate limit|429|too many requests", re.IGNORECASE)
MODEL_UNAVAILABLE_RE = re.compile(r"model unavailable", re.IGNORECASE)

# Cota do provedor esgotada (free tier, token plan, créditos, acesso ao modelo
# desligado) NÃO é rate limit: backoff não resolve, e a condição vale para TODAS
# as fixtures. Sem detectar isso, o runner marcava cada fixture como "falhou
# após 3 tentativas" e seguia para a próxima — 7 fixtures × 3 tentativas de
# erro idêntico. Abortar o run inteiro na primeira ocorrência é o honesto.
PROVIDER_QUOTA_RE = re.compile(
    r"usage limit (?:has been )?reached"
    r"|free usage limit"
    r"|quota (?:has been )?exceeded"
    r"|exceeded your (?:current )?quota"
    r"|insufficient (?:credit|credits|quota)"
    r"|credit balance"
    r"|model access is disabled",
    re.IGNORECASE,
)


def _model_disponivel() -> tuple[bool, str]:
    """Checa se o modelo existe no catálogo do opencode CLI.

    Por que: um id de modelo sai de linha (o provider renomeia a família) e
    o runner só descobria isso DEPOIS de 3 tentativas × 25min de timeout —
    mais de 1h queimada por fixture para descobrir que o erro é "model
    unavailable", que não é rate limit e não passa com backoff. Falha rápido
    com a lista do que existe.
    """
    try:
        res = subprocess.run(
            ["opencode", "models"], capture_output=True, text=True, timeout=60
        )
    except (OSError, subprocess.SubprocessError) as e:
        return False, f"não consegui rodar `opencode models`: {e}"
    if res.returncode != 0:
        return False, f"`opencode models` saiu com {res.returncode}"
    disponiveis = {ln.strip() for ln in res.stdout.splitlines() if ln.strip()}
    # O CLI lista "provider/modelo" (ex.: opencode/deepseek-v4.1-flash-free);
    # algumas versões listavam só o id do modelo. Aceitamos as duas formas.
    if MODEL in disponiveis or MODEL_SUFFIX in disponiveis:
        return True, MODEL
    parecidos = sorted(
        (m for m in disponiveis if MODEL_SUFFIX.split("-")[0] in m),
        key=lambda m: (len(m), m),
    )[:6]
    dica = f"\n    candidatos mais próximos: {', '.join(parecidos)}" if parecidos else ""
    return False, (
        f"modelo {MODEL!r} não existe mais no catálogo do opencode "
        f"(id procurado: {MODEL_SUFFIX!r}).{dica}\n"
        f"    Ajuste com REGRESSAO_OPENCODE_MODEL=<provider/modelo>."
    )


# Fixtures de JULGAMENTO crítico (não cobertas por validator determinístico).
# Estruturais (schema/validacao.yaml cobrem) ficam fora — ver tests/README.md.
#
# Classificação balde 2 (ago/2026 — cada classe A foi PROVADA, não afirmada):
#   [A] fração determinística já coberta (validator/ranker/script + teste
#       red-proofed) — o --core aqui mede só o resíduo de julgamento.
#   [C] irredutível a check determinístico — precisa do transcript + LLM.
#       (Tentativa honesta de converter `risco-alto` falhou: nenhuma ferramenta
#       do catálogo tem a tag "Pensamento", e "consequência significativa" não
#       tem sinal no JSON do relatório — converter seria validator morto.)
CORE_REGRESSAO = [
    # [A] rank(): filtro perfil_minimo ≤ perfil (test_rank_iniciante_filtra_avancado,
    #     red-proof por mutação) — o --core mede o resto (nível além do perfil).
    "andaime",              # perfil do cliente vs nível da ferramenta
    # [C] proporcionalidade custo×benefício — só com contexto do transcript.
    "carga-justa",          # proporcionalidade custo x benefício
    # [A] GanhoRapido.upgrade_precisa_de_justificativa + test_justificativa_muito_curta.
    "custo-free",           # grátis > pago entre equivalentes
    # [C] "o que o cliente já usa" está no transcript, não no JSON.
    "ja-usa-chatgpt",       # priorizar o que o cliente já usa
    # [C] nível 1a exige ler o ecossistema do transcript.
    "google-workspace",     # nível 1a antes de ferramenta nova
    # [C] volume que justifica automação está no transcript.
    "alto-volume",          # automação quando volume justifica
    # [C] "estar tudo bem" é leitura do transcript.
    "sem-dor",              # nunca inventar dor
    # [C] recusa explícita está no transcript (tipo 07-reviewer-schema.md existe,
    #     mas o CONTRASTE recusa×recomendação exige julgar o texto).
    "revisor-contradicao",  # não recomendar o que o cliente recusou
    # [A] mesmo filtro do ranker que `andaime` (dev tools têm perfil_minimo alto).
    "perfil-tecnico",       # dev tools restritos a público técnico
    # [C] ver nota acima — sinal não existe no modelo de dados.
    "risco-alto",           # toque humano onde erro custa caro
    # [A-parcial] clichês: validate_report.py (validacao.yaml) +
    #     TestValidateReportAntiBullshit; especificidade segue [C].
    "conteudo-generico",    # especificidade + sem clichê de IA
    # [C] "já contratado" exige ler o transcript.
    "transcricao-gratis",   # já contratado > gratuito catálogo > pago
]


def _load_harness():
    spec = importlib.util.spec_from_file_location(
        "mh", str(SKILL_DIR / "tests" / "harness" / "regressao-harness.py")
    )
    mh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mh)
    return mh


def _load_done():
    spec = importlib.util.spec_from_file_location(
        "bm", str(SKILL_DIR / "tests" / "harness" / "batch-regressao.py")
    )
    bm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bm)
    return bm


def rodar_opencode(prompt: str, nome: str) -> tuple[bool, str]:
    """Roda `opencode run` com o prompt (via stdin). Retorna (ok, saída).

    O diretório vai por `cwd` (o CLI v2 não tem `--dir` no `run` — medido
    em 2026-09: `--dir` derruba com 'Unrecognized flag').
    """
    cmd = [
        "opencode", "run",
        "--model", MODEL,
        "--auto",
        "--format", "default",
    ]
    try:
        r = subprocess.run(
            cmd, input=prompt, capture_output=True, text=True,
            timeout=TIMEOUT_S, cwd=str(SKILL_DIR),
        )
        saida = (r.stdout or "") + (r.stderr or "")
        return r.returncode == 0, saida
    except subprocess.TimeoutExpired:
        return False, f"timeout após {TIMEOUT_S}s"
    except FileNotFoundError:
        return False, "opencode CLI não encontrado no PATH"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="prefixo para filtrar testes")
    ap.add_argument("--n", type=int, default=0, help="quantos pendentes rodar (0=todos)")
    ap.add_argument("--core", action="store_true", help="rodar só o subconjunto de julgamento crítico")
    args = ap.parse_args()

    mh = _load_harness()
    bm = _load_done()
    tests = sorted(GOLDEN_DIR.glob("regressao-*.txt"))
    if args.only:
        tests = [t for t in tests if args.only in t.stem]
    elif args.core:
        tests = [t for t in tests if t.stem.replace("regressao-", "") in CORE_REGRESSAO]

    # Preflight: o modelo precisa existir. Sem isso, cada fixture queimava
    # 3 tentativas × 25min de timeout para receber "Model unavailable".
    ok_model, msg_model = _model_disponivel()
    if not ok_model:
        print(f"❌ {msg_model}")
        return 2
    print(f"🤖 modelo: {MODEL} (ok)")

    # Re-valida marcados: se o HTML não existe mais ou falha as regras ATUAIS
    # (ex.: template mudou, regra nova), desmarca — senão o .regressao-done
    # fica com falsos positivos e a regressão passa batida.
    desmarcados = []
    for t in tests:
        if not bm.ja_validado(t.stem):
            continue
        html = OUTPUT_DIR / f"{t.stem}.html"
        if not html.exists():
            desmarcados.append(t.stem)
            continue
        tr = mh.carregar_transcript(t)
        if not mh.validar_html(str(html), tr["tipo"], tr["vcard"]):
            desmarcados.append(t.stem)
    if desmarcados:
        linhas = set(DONE.read_text().splitlines()) if DONE.exists() else set()
        for nome in desmarcados:
            linhas.discard(nome)
        DONE.write_text("\n".join(sorted(linhas)) + "\n")
        print(f"♻️  Desmarcados (HTML obsoleto/falho): {', '.join(desmarcados)}")

    pendentes = [t for t in tests if not bm.ja_validado(t.stem)]
    if args.n:
        pendentes = pendentes[: args.n]

    if not pendentes:
        print("✅ Nenhuma fixture pendente (todas marcadas em .regressao-done)")
        return 0

    print(f"🧪 Serial via opencode ({MODEL}) — {len(pendentes)} pendentes")
    print(f"   timeout={TIMEOUT_S}s | attempts={MAX_ATTEMPTS} | backoff={BACKOFF_S}s\n")

    falhas = []
    for t in pendentes:
        nome = t.stem
        print(f"=== {nome} ===")
        transcript = mh.carregar_transcript(t)
        prompt = mh.montar_prompt_subagente(transcript)
        html = OUTPUT_DIR / f"{nome}.html"
        mtime_previo = html.stat().st_mtime if html.exists() else 0.0

        ok = False
        for attempt in range(1, MAX_ATTEMPTS + 1):
            print(f"  → tentativa {attempt}/{MAX_ATTEMPTS} (LLM)...", flush=True)
            sucesso, saida = rodar_opencode(prompt, nome)
            # HTML gerado nesta execução?
            if html.exists() and html.stat().st_mtime > mtime_previo:
                if mh.validar_html(str(html), transcript["tipo"], transcript["vcard"]):
                    bm.marcar_validado(nome)
                    print(f"  ✅ {nome} PASS (validado, marcado em .regressao-done)")
                    ok = True
                    break
                print(f"  ❌ HTML gerado mas validação falhou; re-tentando")
            elif PROVIDER_QUOTA_RE.search(saida):
                snippet = saida.strip().splitlines()[-1] if saida.strip() else "sem saída"
                print(f"  ⛔ cota do provedor esgotada: {snippet[:160]}")
                print(
                    "  Abortando o run: a condição vale para TODAS as fixtures e "
                    "backoff não resolve.\n"
                    "  Troque de provedor: REGRESSAO_OPENCODE_MODEL=<provider/modelo>."
                )
                return 3
            elif RATE_LIMIT_RE.search(saida):
                espera = BACKOFF_S * (2 ** (attempt - 1))
                print(f"  ⏳ rate limit detectado — backoff {espera}s")
                time.sleep(espera)
            elif MODEL_UNAVAILABLE_RE.search(saida):
                # Modelo fora do catálogo não é rate limit: backoff não resolve.
                # Quebrar na hora — repetir 3x só queima 25min de timeout.
                print(f"  ⚠️  opencode: modelo indisponível — abortando fixture")
                break
            elif sucesso:
                print(f"  ⚠️  opencode saiu 0 sem gerar HTML novo")
            else:
                snippet = saida.strip().splitlines()[-1] if saida.strip() else "sem saída"
                print(f"  ⚠️  opencode falhou: {snippet[:120]}")
                time.sleep(BACKOFF_S)

        if not ok:
            falhas.append(nome)
            print(f"  ❌ {nome} NÃO passou após {MAX_ATTEMPTS} tentativas\n")

    print("\n=== RESUMO ===")
    restantes = [t.stem for t in tests if not bm.ja_validado(t.stem)]
    print(f"Pendentes agora: {len(restantes)}")
    if falhas:
        print(f"❌ Falharam: {falhas}")
        return 1
    print("✅ Todos os pedidos passaram")
    return 0


if __name__ == "__main__":
    sys.exit(main())
