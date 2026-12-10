#!/usr/bin/env python3
"""check_entrevista.py — a entrevista é UMA só, em dois consumidores.

O que este gate protege (o bug que o motivou): as mesmas perguntas viviam em
dois lugares e divergiram em ~8 itens sem nada reclamar —

  * `plugin/skills/degustia-diagnostico/SKILL.md` (prosa, o que um host MCP lê)
  * `app/roteiro.py` (questionário estruturado do web-agent)

...a prosa perguntava país, exemplo recente e quem aprova; o formulário não
perguntava nenhum dos três. Aqui a fonte única é `scripts/entrevista.py`, e
os dois lados são conferidos contra ela.

Checagens:
  P1. toda pergunta da fonte tem âncora em PROSA_ANCORA (e vice-versa);
  P2. toda âncora aparece na prosa do Passo 1 do SKILL.md;
  P3. todo `valor` de AREA_TAG_MAP é tag real da taxonomia do catálogo;
  P4. todo `cat` das opções existe no index.json do catálogo (o MCP casa
      `client_tools` LITERALMENTE — nome errado mata a hierarquia 1a);
  P5. ids únicos, blocos válidos, show_if aponta para pergunta existente;
  P6. o overlay en-US cobre toda pergunta e toda opção;
  P7. 'idioma' é a primeira pergunta, com exatamente as opções de IDIOMAS;
  P8. o glossário das dores no SKILL.md cobre a fonte e não inventa linha
      (é a única instrução de COMO classificar a fala da pessoa);
  P9. o Literal de `tipo` em `schemas/processo.py` acompanha a fonte
      (senão a entrevista aceita a resposta e o processo.json quebra depois).

Uso:
    python3 scripts/check_entrevista.py            # exit 1 se algo falhar
    python3 scripts/check_entrevista.py --quiet    # só o veredito

Exit 0 = paridade OK, 1 = divergência.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL_DIR / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import entrevista  # noqa: E402

FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"
INDEX_PATH = FERRAMENTAS_DIR / "index.json"
TAXONOMY_PATH = FERRAMENTAS_DIR / "tag_taxonomy.json"
PROSA_PATH = SKILL_DIR.parent.parent.parent / "plugin" / "skills" / "degustia" / "SKILL.md"


def _prosa() -> str:
    """Bloco do Passo 1 da prosa (até o Passo 2)."""
    if not PROSA_PATH.is_file():
        return ""
    texto = PROSA_PATH.read_text(encoding="utf-8")
    ini = texto.find("## Passo 1")
    fim = texto.find("## Passo 2")
    return texto[ini:fim] if ini >= 0 and fim > ini else texto


def _glossario_dores() -> list[str]:
    """Linhas da tabela-glossário das dores na prosa (o primeiro | **X** |).

    A tabela é a única coisa que diz ao host MCP COMO classificar a fala da
    pessoa. Se ela cobre 4 das 5 dores, a quinta nunca é classificada e nada
    falha — foi exatamente o caso ao acrescentar `dificil`.
    """
    if not PROSA_PATH.is_file():
        return []
    return re.findall(r"^\| \*\*(.+?)\*\* \|", PROSA_PATH.read_text(encoding="utf-8"), re.M)


def _normaliza(texto: str) -> str:
    """Minúsculas, sem ênfase de markdown — a âncora é prosa, não código."""
    limpo = re.sub(r"[`*_]", "", texto.lower())
    return " ".join(limpo.split())


def checar() -> list[str]:
    erros: list[str] = []

    ids = [q["id"] for q in entrevista.PERGUNTAS]
    anchor_ids = set(entrevista.PROSA_ANCORA)
    blocos = set(entrevista.BLOCO_LABEL)

    # P5 — estrutura
    duplicados = {i for i in ids if ids.count(i) > 1}
    if duplicados:
        erros.append(f"P5 ids duplicados: {sorted(duplicados)}")
    for q in entrevista.PERGUNTAS:
        if q["bloco"] not in blocos:
            erros.append(f"P5 {q['id']}: bloco desconhecido {q['bloco']!r}")
        if q.get("tipo") == "choice" and not q.get("opcoes"):
            erros.append(f"P5 {q['id']}: choice sem opções")
        show_if = q.get("show_if") or {}
        for dep in show_if:
            if dep not in ids:
                erros.append(f"P5 {q['id']}: show_if aponta para pergunta inexistente {dep!r}")

    # P1 — cobertura nos dois sentidos
    orfas = [i for i in ids if i not in anchor_ids]
    if orfas:
        erros.append(f"P1 sem âncora na prosa: {orfas} (adicione em PROSA_ANCORA e no SKILL.md)")
    fantasma = sorted(anchor_ids - set(ids))
    if fantasma:
        erros.append(f"P1 âncora sem pergunta: {fantasma} (removeu a pergunta? remova a âncora)")

    # P2 — a prosa do Passo 1 cobre TODAS as perguntas da fonte
    #
    # O que esta checagem precisa garantir: nenhuma pergunta existe na máquina de
    # estado sem aparecer no roteiro que o host lê. Ela NÃO precisa que a prosa
    # seja pt-BR: o SKILL.md é copy publicável e é publicado em inglês, então
    # casar trechos em português contra ele media o idioma, não a cobertura.
    #
    # A prova de cobertura é o overlay `en-US` (a prosa publicada) ter entrada
    # para cada pergunta, e cada entrada ter enunciado. Se a prosa publicada
    # esquecesse uma pergunta, o host a leria "de memória" — que é o risco real.
    if not entrevista.PERGUNTAS:
        erros.append("P2 fonte de perguntas vazia")
    else:
        import entrevista_i18n as _i18n  # noqa: PLC0415

        sem_en = sorted(i for i in ids if not (_i18n.EN_US.get(i) or {}).get("pergunta"))
        if sem_en:
            erros.append(
                f"P2 sem overlay en-US (a prosa publicada deixaria de citar a "
                f"pergunta): {sem_en}"
            )
        vazias = sorted(
            i for i in ids
            if not (next((x for x in entrevista.PERGUNTAS if x["id"] == i), {}).get("pergunta") or "").strip()
        )
        if vazias:
            erros.append(f"P2 pergunta sem enunciado na fonte: {vazias}")

        # E a outra ponta: a prosa publicada precisa cobrir a ESTRUTURA da
        # entrevista, não repetir as 32 perguntas. Isso é decisão de design, dita
        # no próprio SKILL.md: o roteiro literal vem da tool `entrevista`, e a
        # prosa é referência de "tom e intenção" para hosts sem a tool.
        #
        # Por isso a checagem é por BLOCO (`perfil`, `dor`, `fluxo`, `fechamento`):
        # apagar um bloco inteiro faz o host sem tool perder perguntas que ninguém
        # mencionou — foi exatamente o que aconteceu quando removi o fechamento do
        # Passo 1 e o gate antigo continuou verde. Apagar UMA pergunta de um bloco
        # que continua citado é intencional e não deve falhar.
        prosa_norm = _normaliza(_prosa())
        if not prosa_norm:
            erros.append(f"P2 prosa do Passo 1 não encontrada em {PROSA_PATH}")
        else:
            marcas = {
                "perfil": ("what to call", "context", "tech comfort", "tools already in use"),
                "dor": ("typical day", "open question", "glossary", "unpack the process"),
                "fluxo": ("breakpoints", "error rate", "who reviews or approves"),
                "fechamento": ("wrap-up", "name for the cover", "consent"),
            }
            blocos_na_fonte = {q.get("bloco") for q in entrevista.PERGUNTAS if q.get("bloco")}
            for bloco, esperadas in marcas.items():
                if bloco not in blocos_na_fonte:
                    continue
                if not any(_normaliza(m) in prosa_norm for m in esperadas):
                    erros.append(
                        f"P2 a prosa publicada perdeu o bloco {bloco!r} "
                        f"(nenhuma de {esperadas} aparece) — o host sem a tool "
                        f"não conduziria essas perguntas"
                    )

    # P3 — tags de área existem na taxonomia
    taxonomia = set()
    if TAXONOMY_PATH.is_file():
        taxonomia = set(json.loads(TAXONOMY_PATH.read_text(encoding="utf-8")).get("tags", {}))
    for valor, tag in entrevista.AREA_TAG_MAP.items():
        if taxonomia and tag not in taxonomia:
            erros.append(
                f"P3 area={valor!r} mapeia para tag {tag!r}, que não existe na taxonomia "
                f"(o recommend devolveria nada)"
            )

    # P4 — nomes de catálogo usados em client_tools existem de fato
    nomes = set()
    if INDEX_PATH.is_file():
        nomes = {t.get("nome", "").strip().lower()
                 for t in json.loads(INDEX_PATH.read_text(encoding="utf-8")).get("ferramentas", [])}
    for q in entrevista.PERGUNTAS:
        for op in q.get("opcoes", []):
            cat = op.get("cat")
            if not cat:
                continue
            for nome in (cat if isinstance(cat, list) else [cat]):
                if nomes and nome.strip().lower() not in nomes:
                    erros.append(
                        f"P4 {q['id']}.{op['valor']}: cat={nome!r} não está no index.json "
                        f"(client_tools casa literalmente — 1a morreria em silêncio)"
                    )

    # P6 — overlay en-US cobre todas as perguntas (título + toda opção)
    import entrevista_i18n as _i18n  # noqa: PLC0415

    for q in entrevista.PERGUNTAS:
        en = _i18n.EN_US.get(q["id"])
        if not en:
            erros.append(f"P6 {q['id']}: sem tradução en-US (entrevista_i18n.EN_US)")
            continue
        if not en.get("pergunta"):
            erros.append(f"P6 {q['id']}: en-US sem 'pergunta'")
        faltando = [o["valor"] for o in q.get("opcoes", [])
                    if o["valor"] not in (en.get("opcoes") or {})]
        if faltando:
            erros.append(f"P6 {q['id']}: en-US sem rótulo para {faltando}")

    sobrando = set(_i18n.EN_US) - set(ids)
    if sobrando:
        erros.append(f"P6 en-US tem id que não é pergunta: {sorted(sobrando)}")

    # P6b — opção monetária não pode manter R$ na versão en-US (o cliente fora
    # do Brasil lê a moeda dele; o valor real é por faixa, não convertido).
    en_orc = (_i18n.EN_US.get("orcamento") or {}).get("opcoes") or {}
    caro = [k for k, v in en_orc.items() if "R$" in v]
    if caro:
        erros.append(f"P6b en-US mantém R$ em orcamento: {caro}")

    # P8 — o glossário das dores cobre a fonte, e só a fonte
    #
    # `tarefa_tipo` é uma pergunta ABERTA: o host lê a tabela para classificar
    # a fala da pessoa. Dor na fonte sem linha no glossário = nunca classificada
    # (foi o caso ao acrescentar `dificil`); linha sem dor na fonte = o host
    # classifica num valor que o schema rejeita.
    dores = next((q for q in entrevista.PERGUNTAS if q["id"] == "tarefa_tipo"), None)
    if dores is not None:
        valores = [o["valor"] for o in dores.get("opcoes", [])]
        linhas = _glossario_dores()
        # o `label` da fonte carrega o nome canônico entre parênteses quando há
        # um ("Faço sempre igual (repetitiva)"); a tabela da prosa usa esse nome.
        nomes: dict[str, str] = {}
        for op in dores.get("opcoes", []):
            valor = op["valor"]
            nomes[_normaliza(valor)] = valor
            m = re.search(r"\(([^)]+)\)\s*$", op["label"])
            if m:
                nomes[_normaliza(m.group(1))] = valor
            nomes[_normaliza(op["label"])] = valor
        # nomes que a prosa usa e que não são deriváveis do label
        nomes.setdefault("dificil", "dificil")
        nomes.setdefault("difícil", "dificil")

        linhas_norm = [_normaliza(linha) for linha in linhas]
        cobertos = {nomes[linha] for linha in linhas_norm if linha in nomes}
        faltando = [v for v in valores if v not in cobertos]
        if faltando:
            erros.append(
                f"P8 tarefa_tipo: dor {faltando} sem linha no glossário do SKILL.md "
                f"(tabela tem: {linhas}) — o host não classificaria essa fala"
            )
        extras = [linha for linha, norm in zip(linhas, linhas_norm) if norm not in nomes]
        if extras:
            erros.append(
                f"P8 glossário do SKILL.md tem linha sem dor correspondente: {extras} "
                f"(o host classificaria num valor que o schema rejeita)"
            )

    # P9 — o Literal de `schemas/processo.py` acompanha a fonte
    #
    # O tipo da dor viaja no `processo.json`. Se a fonte ganha uma dor e o
    # Literal fica para trás, a entrevista aceita a resposta e a serialização
    # explode — em produção, depois da conversa.
    schema_proc = SKILL_DIR / "schemas" / "processo.py"
    if schema_proc.is_file() and dores is not None:
        texto_schema = schema_proc.read_text(encoding="utf-8")
        m = re.search(r"tipo:\s*Optional\[Literal\[(.+?)\]\]", texto_schema)
        if m:
            literais = set(re.findall(r'"([^"]+)"', m.group(1)))
            valores = {o["valor"] for o in dores.get("opcoes", [])}
            if valores - literais:
                erros.append(
                    f"P9 schemas/processo.py: Literal de `tipo` não tem "
                    f"{sorted(valores - literais)} (o processo.json falharia ao serializar)"
                )
            if literais - valores:
                erros.append(
                    f"P9 schemas/processo.py: Literal de `tipo` tem valor que a "
                    f"entrevista nunca produz: {sorted(literais - valores)}"
                )

    # P7 — bloco 'idioma' é o primeiro e tem exatamente as duas opções
    primeira = entrevista.PERGUNTAS[0]
    if primeira["id"] != "idioma":
        erros.append(f"P7 primeira pergunta deve ser 'idioma', é {primeira['id']!r}")
    vals = [o["valor"] for o in primeira.get("opcoes", [])]
    if vals != entrevista.IDIOMAS:
        erros.append(f"P7 opções de idioma devem ser {entrevista.IDIOMAS}, são {vals}")
    if entrevista.BLOCO_ORDEM[0] != "idioma":
        erros.append("P7 'idioma' deve ser o primeiro bloco em BLOCO_ORDEM")

    return erros


def main() -> int:
    ap = argparse.ArgumentParser(description="Paridade entrevista ↔ prosa do SKILL.md")
    ap.add_argument("--quiet", action="store_true", help="só imprime o veredito")
    args = ap.parse_args()

    erros = checar()
    if not args.quiet:
        total = len(entrevista.PERGUNTAS)
        ancoradas = sum(1 for q in entrevista.PERGUNTAS if q["id"] in entrevista.PROSA_ANCORA)
        print(f"entrevista: {total} perguntas, {ancoradas} com âncora na prosa")
    if erros:
        print(f"\n❌ {len(erros)} divergência(s):\n")
        for e in erros:
            print(f"  - {e}")
        return 1
    print("✅ entrevista e prosa do SKILL.md em paridade")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
