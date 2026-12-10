"""
red-proof.py — Prova que cada card de regressão REALMENTE pega a regressão.

Por que existe
--------------
`check-cards.py` só prova que o card existe. Um card que existe mas não
discrimina nada é decoração: passa verde hoje, passa verde com a regra
invertida amanhã. As skills de teste do stelow põem o *red-proof* como item #1
("invert or remove the guarded behavior; the test must fail"), e é isso que
este script automatiza na parte que dá para ser determinística.

As 3 provas (todas sem LLM, sem rede):
  A. CARD DISCRIMINA — o card precisa ter pelo menos um termo obrigatório
     (`deve_conter`), proibido (`nao_pode_conter`) ou `nao_recomendar`. Card só
     com `regras_testadas` em prosa não consegue falhar → é decoração → FAIL.
  B. REGRA ANCORADA — cada entrada de `regras_testadas` deve apontar para algo
     que EXISTE de verdade. Duas formas de ancorar:
       B1. ARQUIVO — cita `03-priorizacao.md`, `SKILL.md`, ... e o arquivo existe.
       B2. IDENTIFICADOR — cita `Classe.campo` (ex.: `FerramentaDetalhe.conexao_caso`)
           ou um token snake_case (ex.: `encaixes_nao_devem_se_repetir`) que
           aparece em algum fonte vivo da skill (schema, validator, doc).
       B3. ETAPA DO WORKFLOW — cita `Passo 5.15` / `Passo 1.4`, e a etapa existe
           na documentação. Etapa renumerada ou removida → FAIL.
     Regra sem nenhuma das duas → WARN (vaga). Regra que cita identificador
     INEXISTENTE → FAIL: é referência morta (campo/validator renomeado ou
     removido), e nenhum gate pegaria — o card citaria uma regra que já não
     existe e continuaria verde. Vale mesmo quando outros nomes da MESMA regra
     existem: a regra afirma que aquele nome existe, e ele não existe.
     Nota: o corpus de identificadores exclui `tests/golden/`. Se o card fosse
     parte do corpus, o token que ele cita ficaria "vivo" só por estar escrito
     no próprio card — auto-confirmação.
  C. TERMOS BATEM NO ARTEFATO COMMITADO — para cards que têm HTML commitado, os
     `deve_conter` devem estar presentes e os `nao_pode_conter` ausentes. É o
     hand-mutation determinístico: se alguém inverter a regra e o HTML regerado
     trouxer um termo proibido, isto vermelha.

Exceção legítima à prova A: DELEGAÇÃO (`coberto_por`)
----------------------------------------------------
Alguma regra não é expressável como termo no HTML — típico de regra sobre um
SLOT (ex.: "🧪 Fronteira não pode ser plataforma mainstream": o nome Mailchimp
pode aparecer legitimamente na recomendação principal, então grep no HTML
inteiro não distingue slot). Nesses casos o card declara
`"coberto_por": "<arquivo>::<teste>"` e a prova vive num teste DETERMINÍSTICO
(schema + pytest) — que é onde o próprio projeto manda validators morarem. O
script aceita a delegação só se o arquivo apontado existe, e reporta o card
como DELEGADO (não como provado nem como diferido).

O que este script NÃO cobre (documentado, não escondido)
-------------------------------------------------------
Regras de JULGAMENTO cuja fixture ainda não tem HTML commitado não podem ser
provadas deterministicamente — o veredito exige rodar a skill (LLM). O script
conta e reporta essas em `📊 Cobertura de red-proof` em vez de fingir cobertura.
Para essas, o red-proof manual está em `references/CORE/09-runbook.md`
(remova a regra → card tem de falhar).

Uso:
  python3 tests/red-proof.py             # exit 0/1
  python3 tests/red-proof.py --verbose   # mostra card a card
"""

import argparse
import json
import re
import sys
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TESTS_DIR.parent
GOLDEN_DIR = TESTS_DIR / "golden"
EXPECTED_DIR = GOLDEN_DIR / "expected"
PREFIX = "regressao-"

# Termos que tornam o card capaz de falhar.
TERMOS_DISCRIMINANTES = ("deve_conter", "nao_pode_conter", "nao_recomendar")

# Um arquivo citado dentro de `regras_testadas` (ex.: "03-priorizacao.md Nível 1a: ...").
ARQUIVO_RE = re.compile(r"([A-Za-z0-9_\-/]+\.(?:md|py|yaml|yml|json))")

# Identificadores de código citados numa regra.
# Classe.campo — `FerramentaDetalhe.conexao_caso`, `PassoAcao.descricao`.
IDENT_CLASSE_RE = re.compile(r"\b([A-Z][A-Za-z0-9_]*)\.([a-z_][a-z0-9_]*)\b")
# snake_case com ao menos um underscore — `encaixes_nao_devem_se_repetir`, `base_calculo`.
IDENT_SNAKE_RE = re.compile(r"\b([a-z][a-z0-9]*(?:_[a-z0-9]+)+)\b")
# Etapa numerada do workflow — `Passo 5.15`, `Passo 1.4`.
# Regras de julgamento citam etapa por número; se a etapa for renumerada ou
# removida, a regra fica apontando para o vazio — e o número não é identificador
# de código, então a prova B2 sozinha não pegaria.
PASSO_RE = re.compile(r"\bPasso\s+(\d+(?:\.\d+)?)\b", re.IGNORECASE)

# Extensões varridas atrás de identificadores vivos.
FONTES_IDENT = {".py", ".yaml", ".yml", ".md", ".json"}

# TLDs que fazem um domínio (`Cal.com`, `windmill.dev`) parecer `Classe.campo`.
# Sem esta guarda, "priorizar Cal.com" vira "a classe `Cal` não existe" — falso
# positivo que derruba a confiança no gate.
TLDS_COMUNS = {
    "com", "br", "io", "dev", "ai", "app", "org", "net", "co", "me",
    "sh", "so", "to", "xyz", "info", "store", "online", "site",
}


def _corpus_da_skill() -> str:
    """Texto de todos os fontes vivos da skill — para checar se um nome existe.

    Exclui `tests/golden/` de propósito: os cards moram lá, e um token citado
    pelo card ficaria 'vivo' por estar escrito no próprio card.

    A checagem é por CONTER o nome no corpus (não igualdade de token): a regra
    pode citar o prefixo de um identificador real (ex.: `fronteira_nao_mainstream`
    quando o validator é `fronteira_nao_mainstream_em_pagamento`). O que se quer
    pegar é o nome que não existe em lugar nenhum — referência morta.

    O próprio script fica FORA do corpus. Ele é o auditor, não fonte de verdade
    dos identificadores — e um comentário aqui dentro citando um nome morto já
    bastou para torná-lo "vivo" (auto-confirmação observada na prática).
    """
    eu_mesmo = Path(__file__).resolve()
    trechos: list[str] = []
    for p in SKILL_DIR.rglob("*"):
        if not p.is_file() or p.suffix not in FONTES_IDENT or p.resolve() == eu_mesmo:
            continue
        partes_do_caminho = set(p.parts)
        if partes_do_caminho & {"__pycache__", "degustia-output", ".pytest_cache"} or \
                "golden" in partes_do_caminho:
            continue
        trechos.append(p.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(trechos)


def _nome_existe(nome: str, corpus: str) -> bool:
    """`Classe.campo` só conta se a classe E o campo aparecerem no corpus.

    Comparação CASE-SENSITIVE para identificadores: `Oportunidade` é classe,
    `oportunidade` é substantivo comum em prosa — aceitar as duas tornaria a
    checagem inútil. Só os rótulos de etapa (`passo 5.15`) são comparados em
    minúsculas, porque o card escreve 'Passo' e a doc pode variar a caixa.
    """
    if nome.startswith("passo "):
        return nome in corpus.lower()
    if "." in nome:
        classe, campo = nome.split(".", 1)
        return classe in corpus and campo in corpus
    return nome in corpus


def _passos_da_regra(regra: str) -> set[str]:
    """Etapas numeradas citadas na regra, normalizadas como 'passo N'."""
    return {f"passo {m}" for m in PASSO_RE.findall(regra)}


def _arquivos_da_skill() -> set[str]:
    """Todo nome de arquivo da skill (basename), para ancorar `regras_testadas`."""
    nomes: set[str] = set()
    for p in SKILL_DIR.rglob("*"):
        if not p.is_file():
            continue
        if any(part in {".git", "__pycache__", "degustia-output", ".pytest_cache"}
               for part in p.parts):
            continue
        nomes.add(p.name)
    return nomes


# Palavras longas de uma regra servem para achar a fonte provável.
PALAVRA_LONGA_RE = re.compile(r"\b[\wÀ-ÿ]{6,}\b")
STOPWORDS = {
    "cliente", "relatorio", "relatório", "sempre", "reportado", "validado",
    "totalmente", "qualquer", "usando", "nunca", "melhor", "contra",
    "opcao", "opção", "precisa", "dedicar", "configurar",
}


def _docs_da_skill() -> dict[str, str]:
    """Docs candidatos a fonte de uma regra (para SUGERIR, nunca para afirmar)."""
    docs: dict[str, str] = {}
    for p in SKILL_DIR.rglob("*.md"):
        partes_do_caminho = set(p.parts)
        if partes_do_caminho & {"degustia-output", ".pytest_cache"} or \
                "golden" in partes_do_caminho or "tests" in partes_do_caminho:
            continue
        if p.name.startswith("CHANGELOG"):
            continue  # histórico, não fonte de regra vigente
        try:
            docs[str(p.relative_to(SKILL_DIR))] = p.read_text(
                encoding="utf-8", errors="ignore"
            ).lower()
        except OSError:
            continue
    return docs


def _candidato_da_regra(regra: str, docs: dict[str, str]) -> str | None:
    """Melhor arquivo provável para uma regra sem âncora.

    É SUGESTÃO, não veredito: o melhor casamento por termos distintivos pode
    errar (medido: 'O relatório deve gerar HTML válido' casa com
    `08-meta-casos.md`). Por isso o resultado vai no aviso com 'confirme' —
    nunca virou citação automática no card.
    """
    termos = {t.lower() for t in PALAVRA_LONGA_RE.findall(regra)} - STOPWORDS
    rotulo = regra.split(":")[0].strip().lower()
    if 3 <= len(rotulo) <= 40:
        termos.add(rotulo)
    if not termos:
        return None
    melhor, score = None, 0
    for caminho, texto in docs.items():
        acertos = sum(1 for t in termos if t in texto)
        if acertos > score:
            melhor, score = caminho, acertos
    return melhor if score >= 2 else None


def _cards() -> list[Path]:
    return sorted(EXPECTED_DIR.glob(f"{PREFIX}*.json"))


def _html_do_card(card: Path) -> Path | None:
    """HTML commitado irmão do card, se existir."""
    html = card.with_suffix(".html")
    return html if html.exists() else None


def _normalizar_termo(termo: str) -> str:
    return termo.strip().lower()


def _identificadores_da_regra(regra: str) -> set[str]:
    """Tokens que a regra cita como identificador de código (classe e/ou campo)."""
    tokens: set[str] = set()
    for classe, campo in IDENT_CLASSE_RE.findall(regra):
        if campo in TLDS_COMUNS:
            continue  # domínio, não Classe.campo
        tokens.add(classe)
        tokens.add(f"{classe}.{campo}")
    tokens.update(IDENT_SNAKE_RE.findall(regra))
    return tokens


def checar_card(
    card: Path, nomes_arquivos: set[str], corpus: str, docs: dict[str, str]
) -> tuple[list[str], list[str], bool, bool]:
    """Retorna (erros, warnings, tem_artefato, delegado)."""
    erros: list[str] = []
    warnings: list[str] = []
    nome = card.stem
    delegado = False

    try:
        data = json.loads(card.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return [f"{nome}: JSON ilegível ({e})"], [], False, False
    if not isinstance(data, dict):
        return [f"{nome}: card não é objeto JSON"], [], False, False

    # ── A. O card discrimina (ou delega a um teste determinístico)? ──────
    presentes = [k for k in TERMOS_DISCRIMINANTES if data.get(k)]
    if not presentes:
        coberto_por = data.get("coberto_por")
        if coberto_por:
            citados = ARQUIVO_RE.findall(str(coberto_por))
            inexistentes = [c for c in citados if Path(c).name not in nomes_arquivos]
            if not citados or inexistentes:
                erros.append(
                    f"{nome}: `coberto_por` aponta para arquivo inexistente "
                    f"({coberto_por!r}) — delegação não verificável."
                )
            else:
                delegado = True
        else:
            erros.append(
                f"{nome}: card NÃO discrimina — sem nenhum de {list(TERMOS_DISCRIMINANTES)}. "
                "Um card assim passa verde com a regra invertida (decoração). "
                "Adicione termos ou declare `coberto_por` com o teste determinístico."
            )

    # ── B. As regras estão ancoradas em arquivo real? ────────────────────
    regras = data.get("regras_testadas") or []
    if not regras:
        erros.append(f"{nome}: sem `regras_testadas` — não se sabe o que o card protege.")
    for regra in regras:
        if not isinstance(regra, str):
            erros.append(f"{nome}: entrada de regras_testadas não é string: {regra!r}")
            continue
        citados = ARQUIVO_RE.findall(regra)
        if citados:
            for citado in citados:
                if Path(citado).name not in nomes_arquivos:
                    erros.append(
                        f"{nome}: regra aponta para arquivo inexistente '{citado}' "
                        f"— referência morta, não dá para red-provar."
                    )
            continue

        # B3. Etapa numerada do workflow (`Passo 5.15`).
        passos = _passos_da_regra(regra)
        passos_mortos = sorted(p for p in passos if not _nome_existe(p, corpus))
        if passos_mortos:
            erros.append(
                f"{nome}: regra cita etapa de workflow INEXISTENTE {passos_mortos} "
                f"— a etapa foi renumerada/removida e a regra ficou apontando para "
                f"o vazio. Corrija o número ou cite o arquivo da regra."
            )
            continue
        if passos:
            # Ancorada numa etapa real; ainda checar identificadores se houver.
            tokens_extra = _identificadores_da_regra(regra)
            mortos_extra = sorted(t for t in tokens_extra if not _nome_existe(t, corpus))
            if mortos_extra:
                erros.append(
                    f"{nome}: regra cita identificador(es) INEXISTENTE(S) {mortos_extra} "
                    f"— referência morta (campo/validator renomeado ou removido)."
                )
            continue

        # B2. Sem arquivo nem etapa nomeada: ancorar em identificador que existe.
        tokens = _identificadores_da_regra(regra)
        mortos = sorted(t for t in tokens if not _nome_existe(t, corpus))
        if mortos:
            # Um nome morto entre irmãos vivos ainda é bug: a regra afirma que
            # um campo existe quando ele já foi renomeado/removido. Não é
            # 'ancoragem fraca' — é referência a algo que não existe.
            erros.append(
                f"{nome}: regra cita identificador(es) INEXISTENTE(S) {mortos} "
                f"— referência morta (campo/validator renomeado ou removido). "
                f"Nenhum gate pega isso: o card cita um nome que já não existe e "
                f"segue verde. Aponte o nome real ou cite o arquivo da regra."
            )
        elif not tokens:
            candidato = _candidato_da_regra(regra, docs)
            sugestao = f"  — confirme a fonte: {candidato}" if candidato else ""
            warnings.append(
                f"{nome}: regra vaga (sem arquivo, identificador ou etapa): "
                f"{regra[:70]!r}{sugestao}"
            )

    # ── C. Termos batem no artefato commitado? ──────────────────────────
    html_path = _html_do_card(card)
    if html_path is None:
        return erros, warnings, False, delegado

    html = html_path.read_text(encoding="utf-8")
    html_lower = html.lower()
    for termo in data.get("deve_conter") or []:
        if _normalizar_termo(termo) not in html_lower:
            erros.append(
                f"{nome}: `deve_conter` ausente do {html_path.name}: {termo!r} "
                "— o card falharia; ou o HTML está stale, ou o card está errado."
            )
    for termo in data.get("nao_pode_conter") or []:
        if _normalizar_termo(termo) in html_lower:
            erros.append(
                f"{nome}: `nao_pode_conter` PRESENTE no {html_path.name}: {termo!r} "
                "— a regressão que este card existe para pegar já está no artefato."
            )
    return erros, warnings, True, delegado


def main() -> None:
    parser = argparse.ArgumentParser(description="Red-proof das fixtures de regressão")
    parser.add_argument("--verbose", action="store_true", help="Mostra card a card")
    args = parser.parse_args()

    cards = _cards()
    if not cards:
        print(f"❌ Nenhum card em tests/golden/expected/{PREFIX}*.json")
        sys.exit(1)

    nomes_arquivos = _arquivos_da_skill()
    corpus = _corpus_da_skill()
    docs = _docs_da_skill()
    erros: list[str] = []
    warnings: list[str] = []
    com_artefato = 0
    delegados = 0

    print(f"🔴 Red-proof de {len(cards)} cards:")
    for card in cards:
        e, w, tem_artefato, delegado = checar_card(card, nomes_arquivos, corpus, docs)
        if tem_artefato:
            com_artefato += 1
        if delegado:
            delegados += 1
        erros += e
        warnings += w
        if args.verbose and not e:
            if delegado:
                marca = "🔗 delegado"
            elif tem_artefato:
                marca = "✅ provado"
            else:
                marca = "◻️  diferido"
            print(f"  {marca} {card.stem}")

    print("\n📊 Cobertura de red-proof:")
    print(f"  Cards:                          {len(cards)}")
    print(f"  Provados no HTML commitado:     {com_artefato}")
    print(f"  Delegados a teste determinístico: {delegados}")
    print(f"  Diferidos (sem HTML, via LLM):  {len(cards) - com_artefato - delegados}")
    if warnings:
        print(f"\n⚠️  {len(warnings)} regra(s) com ancoragem fraca:")
        for w in warnings[:10]:
            print(f"  • {w}")
        if len(warnings) > 10:
            print(f"  ... +{len(warnings) - 10}")

    if erros:
        print(f"\n❌ {len(erros)} problema(s) de red-proof:")
        for e in erros:
            print(f"  • {e}")
        print(
            "\n➡️  Um card que não discrimina, ou que aponta para regra morta, "
            "não protege nada. Corrija o card (deve_conter/nao_pode_conter) ou "
            "a referência de regra."
        )
        sys.exit(1)

    print(f"\n✅ Todos os {len(cards)} cards discriminam, delegam ou estão ancorados")
    diferidos = len(cards) - com_artefato - delegados
    if diferidos:
        print(
            f"   ⚠️  {diferidos} ainda dependem de LLM para veredito "
            "(rode run-regressao-opencode.py; ver 09-runbook.md)"
        )
    sys.exit(0)


if __name__ == "__main__":
    main()
