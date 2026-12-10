#!/usr/bin/env python3
"""
validator-red-proof.py — Quais validators do schema NÃO têm teste que os pegue?

O problema
----------
Um validator no schema parece proteção, mas só é proteção se algum teste
FALHAR quando ele é desligado. Sem isso ele é o mesmo que o card de regressão
"decoração": verde hoje, verde com a regra invertida amanhã.

Já achamos 3 casos reais assim (fronteira_nao_mainstream_em_pagamento,
PassoAcao.descricao, MovimentoMaior.como) — todos com validator e NENHUM teste.
Encontrar o quarto a olho não escala. Este script encontra todos.

O que ele faz
-------------
Para cada validator em `schemas/*.py`:

  1. insere um `return` no topo do corpo (desliga só aquele validator);
  2. roda `pytest tests/ -q -x`;
  3. se algum teste FALHA → há red-proof (o teste depende daquele validator);
     se tudo PASSA → **NENHUM teste depende dele**;
  4. restaura o arquivo.

É hand-mutation automatizado — a mesma técnica que provou o validator de
fronteira, aplicada a todos.

Como ler o resultado
--------------------
`SEM RED-PROOF` tem duas causas, e o script não distingue sozinho:

  (a) ninguém escreveu o teste ainda  → escreva o teste;
  (b) outro validator cobre o mesmo caso (camada sombreada) → o teste existe,
      mas passar por ele não prova ESTE validator. Foi o caso
      PassoAcao.descricao depois que o walker de prosa cobriu os mesmos
      campos: desligar só o walker não reprova nada, desligar a classe reprova.

Em (b) o correto não é apagar o validator: é testá-lo no SEU nível (payload
direto na classe) para que a remoção dele seja detectada.

Uso
---
  python3 tests/validator-red-proof.py                 # sweep completo (~minutos)
  python3 tests/validator-red-proof.py --list          # só lista, não muta
  python3 tests/validator-red-proof.py --only Fronteira  # filtra por substring

Exit 0 = todo validator tem red-proof; 1 = há validator sem teste
(o exit 1 é a informação que você quer — não é falha do script).

Este script NÃO roda no CI (leva minutos). É ferramenta de manutenção: rode
depois de adicionar validators, antes de confiar na suíte.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TESTS_DIR.parent
SCHEMAS_DIR = SKILL_DIR / "schemas"

# `def nome(self` (model_validator mode=after) ou `def nome(cls, v` (field_validator).
DEF_RE = re.compile(r"^(\s*)def (\w+)\((self|cls)\b.*\)\s*(?:->\s*[^:]+)?:\s*$")
# O `@classmethod` fica entre o decorator e o def — precisa sobreviver a ele.
DECORATOR_RE = re.compile(r"^\s*@(field_validator|model_validator)\((.*)\)\s*$")
CLASS_RE = re.compile(r"^class (\w+)\(")


def descobrir_validators() -> list[dict]:
    """Cada validator de `schemas/*.py` com o suficiente para mutá-lo."""
    achados: list[dict] = []
    for arquivo in sorted(SCHEMAS_DIR.glob("*.py")):
        linhas = arquivo.read_text(encoding="utf-8").splitlines()
        classe = None
        pendente: tuple[str, str] | None = None
        for i, linha in enumerate(linhas):
            m = CLASS_RE.match(linha)
            if m:
                classe = m.group(1)
            m = DECORATOR_RE.match(linha)
            if m:
                pendente = (m.group(1), m.group(2))
                continue
            if linha.strip().startswith("@classmethod"):
                continue
            m = DEF_RE.match(linha)
            if m and pendente:
                achados.append(
                    {
                        "arquivo": arquivo,
                        "linha_def": i,  # 0-based
                        "indent": m.group(1),
                        "nome": m.group(2),
                        "rotulo": f"{classe}.{m.group(2)}",
                        "tipo": pendente[0],
                        "devolve": "self" if m.group(3) == "self" else "v",
                    }
                )
                pendente = None
                continue
            # Qualquer linha "de verdade" que não seja decorator invalida o par.
            if linha.strip() and not linha.strip().startswith("#"):
                pendente = None
    return achados


def mutar(v: dict) -> str:
    """Desliga o validator inserindo um return no topo do corpo. Devolve o dono original."""
    original = v["arquivo"].read_text(encoding="utf-8")
    linhas = original.splitlines(keepends=True)
    corpo_indentado = v["indent"] + "    "
    linhas.insert(
        v["linha_def"] + 1,
        f"{corpo_indentado}return {v['devolve']}  # MUTADO por validator-red-proof.py\n",
    )
    v["arquivo"].write_text("".join(linhas), encoding="utf-8")
    return original


def rodar_pytest() -> tuple[bool, str]:
    """(algum teste falhou?, primeira linha de FAILED)."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-q", "-x", "-p", "no:cacheprovider"],
        cwd=SKILL_DIR,
        capture_output=True,
        text=True,
    )
    saida = proc.stdout + proc.stderr
    if proc.returncode == 0:
        return False, ""
    for linha in saida.splitlines():
        if linha.startswith("FAILED ") or linha.startswith("ERROR "):
            return True, linha.strip()[:110]
    return True, saida.strip().splitlines()[-1][:110] if saida.strip() else "falhou"


def main() -> None:
    parser = argparse.ArgumentParser(description="Red-proof dos validators do schema")
    parser.add_argument("--list", action="store_true", help="só lista os validators")
    parser.add_argument("--only", default="", help="filtra por substring do rótulo")
    args = parser.parse_args()

    validators = [v for v in descobrir_validators() if args.only.lower() in v["rotulo"].lower()]
    if not validators:
        print("❌ Nenhum validator encontrado em schemas/*.py")
        sys.exit(1)

    print(f"🔬 {len(validators)} validator(es) em schemas/*.py")
    if args.list:
        for v in validators:
            print(f"  {v['rotulo']:<62} {v['tipo']}")
        sys.exit(0)

    backups = Path(tempfile.mkdtemp(prefix="validator-red-proof-"))
    originais: dict[Path, str] = {}
    com_prova: list[tuple[str, str]] = []
    sem_prova: list[str] = []

    try:
        for i, v in enumerate(validators, 1):
            arquivo: Path = v["arquivo"]
            rotulo = v["rotulo"]
            print(f"[{i}/{len(validators)}] {rotulo} … ", end="", flush=True)

            for cand in (arquivo,):
                if cand not in originais:
                    shutil.copy2(cand, backups / cand.name)
            originais[arquivo] = mutar(v)
            try:
                falhou, detalhe = rodar_pytest()
            finally:
                arquivo.write_text(originais[arquivo], encoding="utf-8")

            if falhou:
                com_prova.append((rotulo, detalhe))
                print(f"✅ pego por {detalhe}")
            else:
                sem_prova.append(rotulo)
                print("⚠️  SEM teste que dependa dele")
    finally:
        for arquivo, conteudo in originais.items():
            arquivo.write_text(conteudo, encoding="utf-8")
        shutil.rmtree(backups, ignore_errors=True)
        print("\n🧹 schemas restaurados.")

    print(f"\n📊 Red-proof dos validators:")
    print(f"  Com teste que pega:  {len(com_prova)}")
    print(f"  SEM red-proof:       {len(sem_prova)}")

    if sem_prova:
        print("\n⚠️  Validator desligado e NENHUM teste reclamou — escreva o teste,")
        print("    ou confirme que é camada sombreada (teste no nível da classe):")
        for r in sem_prova:
            print(f"  • {r}")
        print(
            "\n➡️  Desligar um validator e ficar tudo verde significa que a suíte não"
            "\n    protege aquela regra. É exatamente o defeito que originou este script."
        )
        sys.exit(1)

    print("\n✅ Todo validator tem teste que falha quando ele é desligado.")


if __name__ == "__main__":
    main()
