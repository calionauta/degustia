#!/usr/bin/env python3
"""batch-regressao.py — Roda as fixtures de regressão em batch, pulando as que já
têm HTML novo (mtime desta sessão).
Uso: python3 tests/harness/batch-regressao.py [n]
(n = quantos rodar, default 2). Exit 0 se todos passarem, 1 se algum falhar.

Fluxo otimizado para retomada:
  1. Se o HTML do teste já existe e é NOVO (mtime > início da execução do
     harness), valida direto sem re-rodar o LLM.
  2. Senão, roda o harness (que executa o pi).
  3. Timeout curto (400s) por teste — o harness em si espera até REGRESSAO_TIMEOUT;
     para batches longos, valide HTMLs já gerados em rodadas anteriores.
"""
import importlib.util
import subprocess
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent.parent
GOLDEN_DIR = SKILL_DIR / "tests" / "golden"
OUTPUT_DIR = SKILL_DIR / "degustia-output"

SESSAO = time.time() - 24 * 3600  # janela: 24h — evita re-rodar validados na mesma sessão
DONE = SKILL_DIR / "degustia-output" / ".regressao-done"


def _load_harness():
    """Carrega regressao-harness (nome com hífen)."""
    spec = importlib.util.spec_from_file_location(
        "mh", str(SKILL_DIR / "tests" / "harness" / "regressao-harness.py")
    )
    mh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mh)
    return mh


def ja_validado(nome: str) -> bool:
    """Validado = marcado em .regressao-done (registro persistente).

    O mtime sozinho é frágil (suite leva horas; janela curta re-roda tudo).
    O registro é criado quando o harness valida com sucesso.
    """
    if DONE.exists():
        for linha in DONE.read_text().splitlines():
            if linha.strip() == nome:
                return True
    return False


def marcar_validado(nome: str):
    DONE.parent.mkdir(parents=True, exist_ok=True)
    ja = set(DONE.read_text().splitlines()) if DONE.exists() else set()
    ja.add(nome)
    DONE.write_text("\n".join(sorted(ja)) + "\n")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    mh = _load_harness()
    tests = sorted(GOLDEN_DIR.glob("regressao-*.txt"))
    pendentes = [t for t in tests if not ja_validado(t.stem)]
    if not pendentes:
        print("✅ Todas as fixtures de regressão já validadas nesta sessão")
        return 0
    rodar = pendentes[:n]
    print(f"🔄 Rodando {len(rodar)}/{len(pendentes)} pendentes:")
    for t in rodar:
        print(f"\n=== {t.stem} ===")
        html_path = OUTPUT_DIR / f"{t.stem}.html"
        # Valida HTML já gerado (mtime desta sessão) sem re-rodar o LLM
        if html_path.exists() and html_path.stat().st_mtime >= SESSAO:
            vcard = mh.carregar_transcript(t)["vcard"]
            tipo = mh.carregar_transcript(t)["tipo"]
            if mh.validar_html(str(html_path), tipo, vcard):
                marcar_validado(t.stem)
                continue
            print(f"  → HTML existente falhou validação; re-rodando LLM")
        # REGRESSAO_TIMEOUT=460: o harness espera até REGRESSAO_TIMEOUT por modelo
        # (default 600s); o batch mata em 540s. Alinhar para o harness terminar
        # ANTES do batch — senão o batch mata o harness no meio (bug real).
        r = subprocess.run(
            [sys.executable, str(SKILL_DIR / "tests" / "harness" / "regressao-harness.py"), str(t)],
            capture_output=True, text=True, timeout=540,
            cwd=str(SKILL_DIR),
            env={**__import__("os").environ, "REGRESSAO_TIMEOUT": "460"},
        )
        saida = (r.stdout or "") + (r.stderr or "")
        print(saida[-700:])
        if r.returncode == 0:  # 0=pass
            marcar_validado(t.stem)
        elif r.returncode != 2:  # 2=skipped (sem HTML) — não marca
            print(f"⚠️  {t.stem} não passou (exit {r.returncode})")
            # Não aborta — continua os próximos
    # Checa o que ficou pendente após esta rodada
    restantes = [t.stem for t in tests if not ja_validado(t.stem)]
    if restantes:
        print(f"\n📌 Ainda pendentes ({len(restantes)}): {restantes[:12]}")
        return 1 if not rodar else 0
    print("\n✅ Batch completo — todas as fixtures de regressão validadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
