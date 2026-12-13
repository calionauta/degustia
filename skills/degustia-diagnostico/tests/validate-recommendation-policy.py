#!/usr/bin/env python3
"""Structural regression checks for the recommendation policy.

The catalog-first rule is enforced by `references/ferramentas/00-intro.md`,
`references/CORE/03-priorizacao.md` and the relevant strategy files. This
script asserts the load-bearing language is still present after edits, and
that no product-level blocklist snuck back in. It does NOT check for
specific tool names; the catalog already documents per-product facts.
"""

from pathlib import Path

import json
import re
import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent

def _repo_root(start: Path) -> Path:
    """Walk up to the directory holding .git — resilient to where the skill sits.

    A hardcoded `parents[N]` broke silently when the skill moved out of
    `skills/`; the depth changed and the tests started copying `/tmp`.
    """
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            return p
    return start.parents[-1]

REPO_DIR = _repo_root(SKILL_DIR)  # raiz do repo (app/, plugin/)


def read(relative_path: str) -> str:
    """Lê um arquivo. Caminho relativo à skill; prefixo `repo:` = raiz do repo."""
    if relative_path.startswith("repo:"):
        return (REPO_DIR / relative_path[len("repo:"):]).read_text(encoding="utf-8")
    return (SKILL_DIR / relative_path).read_text(encoding="utf-8")


def require(relative_path: str, *fragments: str) -> None:
    text = read(relative_path)
    missing = [fragment for fragment in fragments if fragment not in text]
    if missing:
        joined = ", ".join(repr(fragment) for fragment in missing)
        raise AssertionError(f"{relative_path}: missing {joined}")


def forbid(relative_path: str, *fragments: str) -> None:
    text = read(relative_path).lower()
    for fragment in fragments:
        if fragment.lower() in text:
            raise AssertionError(
                f"{relative_path}: contém termo proibido {fragment!r} — política é genérica"
            )


# Regra 1: factual dúvidas exigem websearch, nunca pergunta ao usuário.
require(
    "SKILL.md",
    "Dúvida factual exige pesquisa, não pergunta",
    "Curadoria é responsabilidade da skill",
)

# Regra 2: o passo 1.5 trata o orçamento e exige websearch ao vivo.
require(
    "references/CORE/00-workflow.md",
    "pesquisar documentação oficial **na hora**",
    "NUNCA pergunte",
)

# Regra 3: a hierarquia 1a → 1b → 2 → 3 e a regra de cobertura por tag.
require(
    "references/CORE/03-priorizacao.md",
    "todos os candidatos das tags relevantes",
    "lacuna concreta justificou a busca",
    "requisitos obrigatórios",
    "Capacidade suficiente antes de upgrade",
)

# Regra 4: tags CRM/pipeline/transcrição exigem varredura completa por tag.
require(
    "references/CORE/05-rota-decisao.md",
    "organizar contatos, leads, follow-up, funil ou CRM",
    "transcrever ou gravar reuniões",
)

# Regra 5: estratégia de transcrição/CRM/CR sem hard-code de marca.
require(
    "references/ferramentas/estrategias.md",
    "## Transcrição e gravação de reuniões",
    "recurso já contratado",
    "Ferramenta gratuita do catálogo",
    "## CRM e pipeline",
    "requisito de compliance ou integração que o catálogo",
)
forbid(
    "references/ferramentas/estrategias.md",
    "Attio, Folk e HubSpot",
    "Twenty",
)

# Regra 6: a disciplina de seleção do catálogo fala em tags/requisitos, não em marcas.
require(
    "references/ferramentas/00-intro.md",
    "## Disciplina de seleção",
    "requisitos obrigatórios",
    "lacuna concreta",
)
forbid("references/ferramentas/00-intro.md", "Twenty")

# Regra 7: Cal.com documenta o que o Free cobre e o que exige Teams+;
# a regra continua genérica ("Cal.com informa Teams+"), sem banir o produto.
require(
    "references/ferramentas/nivel-1.md",
    "não inclui gravação nem transcrição do Cal Video",
    "Teams ou superior",
)
forbid("references/ferramentas/nivel-1.md", "Tactiq Free e TranscripTonic")

# Regra 8: Airtable é uma entrada completa do catálogo (campos obrigatórios).
require(
    "references/ferramentas/nivel-2.md",
    "**[Base] Airtable**",
    "Planilha-relacional",
)

# Regra 9: entrevista é sobre contexto interno, não sobre fatos verificáveis.
require(
    "references/passo-3-entrevista.md",
    "### O que NUNCA perguntar",
    "pesquise a documentação oficial neste turno",
)

# Regra 10: o validator e o config NÃO devem carregar blocklist hardcoded de ferramentas.
forbid("references/validacao.yaml", "ferramentas_bloqueadas")
forbid("scripts/validate_report.py", "ferramentas_bloqueadas", "Ferramenta bloqueada")
forbid("SKILL.md", "Twenty está excluído")
forbid("references/CORE/03-priorizacao.md", "Twenty")
forbid("references/passo-3-entrevista.md", "Twenty")

validation = yaml.safe_load(read("references/validacao.yaml"))
if "ferramentas_bloqueadas" in validation:
    raise AssertionError("references/validacao.yaml: nenhuma blocklist de ferramentas")

# ─────────────────────────────────────────────────────────────────────────
# Regras 11-15 (julho/2026): defesas contra a falha "Cal.com Pro quando
# existe Tactiq/TranscripTonic free". Cinco correções implementadas em
# batch após gap analysis inicial. Cada regra verifica que a correção
# sobreviveu a edições subsequentes.
# ─────────────────────────────────────────────────────────────────────────

# Regra 11: Passo 1.4 existe no workflow — varredura catálogo ANTES de websearch.
require(
    "references/CORE/00-workflow.md",
    "## Passo 1.4 · Varredura catálogo pré-selecionado",
    "ANTES de websearch",
    "custo zero / plano gratuito",
    "lacuna documentada",
    "Pré-filtro obrigatório do Passo 1.4",
)

# Regra 12: índice parseável existe e tem pelo menos as tags-chave que
# a falha original envolveu (Transcrição, Agenda, Design).
require("references/ferramentas/index.json", '"tag"', '"custo_min"', '"plano_free"', '"nivel"')
index_data = json.loads(read("references/ferramentas/index.json"))
tags_presentes = {t for f in index_data.get("ferramentas", []) for t in f.get("tag", [])}
for tag_obrigatoria in ("Transcrição", "Agenda", "Design", "IA", "Base"):
    if tag_obrigatoria not in tags_presentes:
        raise AssertionError(
            f"references/ferramentas/index.json: tag obrigatória '{tag_obrigatoria}' ausente. "
            f"Tags presentes: {sorted(tags_presentes)}"
        )
# Verifica que existem ferramentas nível 1 com plano_free e custo 0 em cada tag crítica
for tag_obrigatoria in ("Transcrição", "Agenda", "Design"):
    gratis = [
        f for f in index_data.get("ferramentas", [])
        if f.get("nivel") == 1
        and f.get("plano_free")
        and (f.get("custo_min", 0) or 0) == 0
        and tag_obrigatoria in f.get("tag", [])
    ]
    if not gratis:
        raise AssertionError(
            f"references/ferramentas/index.json: nenhuma ferramenta nível 1 "
            f"gratuita para tag '{tag_obrigatoria}'. Filtro de upgrade_upgrade não "
            f"vai funcionar."
        )

# Regra 13: campo `justificativa_upgrade` existe nos dois schemas (Sutil + Encorpado)
# com o validator que consulta o index.json.
sutil_src = read("schemas/report_sutil.py")
encorpado_src = read("schemas/report_encorpado.py")
for fname, src in (("report_sutil.py", sutil_src), ("report_encorpado.py", encorpado_src)):
    for trecho in (
        "justificativa_upgrade",
        "_tool_por_nome",
        "_tem_alternativa_gratis_nivel1",
        "alternativa gratuita nível 1",
        "Suba de custo somente quando documentar",
    ):
        if trecho not in src:
            raise AssertionError(
                f"schemas/{fname}: trecho essencial ausente: '{trecho}'. "
                f"Validador de upgrade_upgrade pode ter sido removido."
            )

# Regra 13b: gate de oferta do Encorpado (`upsell_mode`) sobreviveu.
# Schema tem o Literal com as 4 escolhas + default `nenhuma`; render filtra as
# seções de convite; template tem as 2 seções; SKILL exige escolha explícita.
for trecho in (
    "upsell_mode",
    '"nenhuma", "concierge", "projeto", "ambos"',
    'default="nenhuma"',
):
    if trecho not in encorpado_src:
        raise AssertionError(
            f"schemas/report_encorpado.py: trecho essencial ausente: '{trecho}'. "
            f"Gate de oferta (Passo 4.5) pode ter sido removido."
        )
require(
    "scripts/render.py",
    "_filter_upsell_sections",
    'data-upsell="',
    'dados_validados["upsell_mode"]',
)
require(
    "assets/report-completo.html",
    '<section data-upsell="concierge">',
    '<section data-upsell="projeto">',
    "o Projeto",
)
require(
    "SKILL.md",
    "upsell_mode",
    "nenhuma, concierge, projeto ou ambos",
    "não gere",
)

# Regra 14: validate_report.py emite warning automático quando ferramenta paga
# coexiste com alternativa gratuita da mesma tag.
require(
    "scripts/validate_report.py",
    "Upgrade gratuito ignorado",
    "carregar_index_ferramentas",
    "_tem_alternativa_gratis_nivel1",
    "alternativa gratuita nível 1",
)

# Regra 15: meta-caso documentado (skill usada pela Cali para automação interna).
require(
    "references/CORE/08-meta-casos.md",
    "Caso 2 · Operação interna da Cali",
    "Caso 1 · Cliente final",
    "Restrições (diferentes do Caso 1)",
)
# E referenciado em _index.md como arquivo CORE
require("references/CORE/_index.md", "11 arquivos", "08-meta-casos.md", "09-runbook.md")

# ─────────────────────────────────────────────────────────────────────────
# Regras 16-18 (julho/2026): single-source-of-truth via build scripts.
# - nivel-X.md é a fonte; index.json é derivado via build-index.py.
# - schemas/*.py é a fonte; 01-schemas.md é derivado via build-schema-docs.py.
# ─────────────────────────────────────────────────────────────────────────

# Regra 16: frontmatter YAML presente em entries do catálogo.
# Verifica que CADA ferramenta no index.json tem frontmatter correspondente no .md.
# (Aceita entries no .md sem frontmatter como work-in-progress, mas ferramentas
# oficiais do catálogo devem ter.)
for nivel_path in (
    "references/ferramentas/nivel-1.md",
    "references/ferramentas/nivel-2.md",
    "references/ferramentas/nivel-3.md",
    "references/ferramentas/nivel-4.md",
    "references/ferramentas/nivel-5.md",
):
    text = read(nivel_path)
    # Extrai nomes das entries
    entries_nomes = re.findall(
        r"^\- \*\*\[[^\]]+\]\s+([^*\n]+)\*\*",
        text, re.MULTILINE,
    )
    # Para cada nome, verifica se tem frontmatter próximo (até 100 linhas antes)
    sem_fm = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        m = re.match(r"^\- \*\*\[[^\]]+\]\s+([^*\n]+)\*\*", line)
        if not m:
            continue
        nome = m.group(1).strip().split("—")[0].strip()
        # Procura --- antes
        tem_fm = False
        for j in range(i - 1, max(0, i - 20), -1):
            if lines[j].strip() == "---":
                tem_fm = True
                break
            if lines[j].startswith("- **["):
                break
        if not tem_fm:
            sem_fm.append(nome)
    if sem_fm:
        # Tolerância: 50% das entries podem estar sem frontmatter (work-in-progress)
        ratio = len(sem_fm) / max(1, len(entries_nomes))
        if ratio > 0.5:
            raise AssertionError(
                f"{nivel_path}: {len(sem_fm)}/{len(entries_nomes)} entries sem frontmatter "
                f"({ratio:.0%} > 50% threshold). Rode `python3 scripts/inject-frontmatter.py`."
            )

# Regra 17: index.json é derivado e está em sincronia com nivel-*.md.
# build-index.py --check retorna exit 0 se sincronizado. Rodamos subprocess.
import subprocess
res = subprocess.run(
    ["python3", "scripts/build-index.py", "--check"],
    cwd=str(SKILL_DIR),
    capture_output=True,
    text=True,
)
if res.returncode != 0:
    raise AssertionError(
        f"references/ferramentas/index.json está fora de sincronia com nivel-*.md. "
        f"Rode `python3 scripts/build-index.py`.\n{res.stdout}{res.stderr}"
    )

# Regra 18: 01-schemas.md é derivado e está em sincronia com schemas/*.py.
res = subprocess.run(
    ["python3", "scripts/build-schema-docs.py", "--check"],
    cwd=str(SKILL_DIR),
    capture_output=True,
    text=True,
)
if res.returncode != 0:
    raise AssertionError(
        f"references/CORE/01-schemas.md está fora de sincronia com schemas/*.py. "
        f"Rode `python3 scripts/build-schema-docs.py`.\n{res.stdout}{res.stderr}"
    )

# Regra 19: scripts/inject-frontmatter.py e scripts/check-drift.py existem.
# (Garantem que o pipeline de manutenção está completo.)
import os
for required_script in (
    "scripts/inject-frontmatter.py",
    "scripts/build-index.py",
    "scripts/check-drift.py",
    "scripts/build-schema-docs.py",
    "scripts/check-render-sync.py",
):
    if not (SKILL_DIR / required_script).exists():
        raise AssertionError(
            f"{required_script} ausente — pipeline de manutenção incompleto"
        )

# Regra 20-22: drift schema ↔ render ↔ template + campos derivados.
# (R1) MARKER_MAP aponta pra campo que existe no schema
# (R2) [[MARKER]] em template existe em MARKER_MAP ou BLOCK_MAP
# (R3) campos derivados consistentes via smoke test com JSON real
res = subprocess.run(
    ["python3", "scripts/check-render-sync.py"],
    cwd=str(SKILL_DIR),
    capture_output=True,
    text=True,
)
if res.returncode != 0:
    raise AssertionError(
        f"check-render-sync.py detectou drift schema ↔ render ↔ template.\n"
        f"{res.stdout}{res.stderr}"
    )

# Regra 23 (G6 — integridade): toda fixture de regressão tem card.
# Cada tests/golden/regressao-*.txt deve ter expected/regressao-NAME.json ou .html.
# Isto é integridade referencial, NÃO validação de regra — ver check-cards.py.
res = subprocess.run(
    ["python3", "tests/check-cards.py"],
    cwd=str(SKILL_DIR),
    capture_output=True,
    text=True,
)
if res.returncode != 0:
    raise AssertionError(
        f"check-cards.py encontrou fixture(s) de regressão sem card válido.\n"
        f"{res.stdout}{res.stderr}"
    )

# Regra 24 (G-R5): CHANGELOG-SCHEMA.md existe e documenta mudanças recentes.
changelog_path = SKILL_DIR / "CHANGELOG-SCHEMA.md"
require(
    "CHANGELOG-SCHEMA.md",
    "# CHANGELOG dos schemas Pydantic",
    "Single source of truth",
    "justificativa_upgrade",  # campo recente, deve estar documentado
    "v2.1",
)

# ─────────────────────────────────────────────────────────────────────────
# Regras 25-27 (ago/2026): cobertura das mudanças recentes.
# - Tags Site/E-commerce adicionadas ao enum TipoFerramenta.
# - Princípio 18 (avoid pegadinhas), critério 3.5 (consolidação),
#   marcador [[ALTERNATIVA_CONSOLIDACAO]].
# - Planos específicos: Zoom Pro+, Google Meet Business Plus+,
#   Notion Sites custom domain $8/mês.
# ─────────────────────────────────────────────────────────────────────────

# Regra 25a: enum TipoFerramenta no schema tem Site e E-commerce.
sutil_src_full = read("schemas/report_sutil.py")
encorpado_src_full = read("schemas/report_encorpado.py")
for trecho in ("site = \"Site\"", "ecommerce = \"E-commerce\""):
    if trecho not in encorpado_src_full:
        raise AssertionError(
            f"schemas/report_encorpado.py: tag '{trecho}' ausente do enum "
            f"TipoFerramenta. Adicione para suportar tags [Site] e [E-commerce] "
            f"usadas em nivel-X.md."
        )

# Regra 25b: 00-intro.md documenta as tags novas.
require(
    "references/ferramentas/00-intro.md",
    "[Site]",
    "[E-commerce]",
)

# Regra 25c: princípio 18 (evite pegadinhas) sobreviveu.
require(
    "references/principios.md",
    "## 18. Evite serviços one-feature pagos",
    "Sinais de alerta",
    "Hierarquia de preferência",
)

# Regra 25d: regra de consolidação (critério 3.5) sobreviveu.
require(
    "references/CORE/03-priorizacao.md",
    "3.5 | **Consolidação**",
    "Visibilidade da alternativa por consolidação",
)

# Regra 25e: marcador [[ALTERNATIVA_CONSOLIDACAO]] documentado em como-apresentar.
require(
    "references/ferramentas/como-apresentar.md",
    "ALTERNATIVA_CONSOLIDACAO",
    "Alternativa por consolidação",
)

# Regra 26: ferramentas-pegadinha (um padrão, não uma lista de marcas)
# NÃO aparecem em nenhuma entrada do catálogo (nivel-X.md) como
# recomendação principal. Podem aparecer como menção breve em
# principios.md/tool-caveats.md (negative-knowledge), mas se aparecer
# em nivel-X.md significa que alguém regrediu e está recomendando.
# Verificamos apenas nivel-X.md (catálogo de recomendação).
pegadinhas = ("Sync2Sheets", "Whalesync", "FormtoNotion", "Addsync")
for nivel_path in (
    "references/ferramentas/nivel-1.md",
    "references/ferramentas/nivel-2.md",
    "references/ferramentas/nivel-3.md",
    "references/ferramentas/nivel-4.md",
    "references/ferramentas/nivel-5.md",
):
    text = read(nivel_path)
    for p in pegadinhas:
        if p in text:
            raise AssertionError(
                f"{nivel_path}: ferramenta-pegadinha '{p}' encontrada no catálogo. "
                f"Princípio 18: evite serviços one-feature pagos. "
                f"Se for genuinamente a única opção, documente custo recorrente."
            )

# Regra 27: planos específicos sobreviveram às edições recentes.
# Zoom: Pro+ para attendance/participantes reports.
# Google Meet: Business Plus+ (não Business Standard) para attendance tracking.
# Notion Sites: custom domain add-on $8/mês.
require(
    "references/ferramentas/nivel-1.md",
    "Pro+",  # Zoom
    "Business **Plus**",  # Google Meet (com negrito para evitar match ambíguo)
    "US$ 8/mês por domínio",  # Notion Sites
)

# Regra 28: Treg — entry N4 com posicionamento correto.
# Razão histórica: adicionado após investigação que cruzou README + treg.to +
# docs/context/architecture/*.md + PyPI. Verificado que é Apache 2.0 + termos
# adicionais (não MIT puro como Executor), MCP nativo, catálogo pré-pago.
# As âncoras abaixo viraram invariants: se alguma desaparecer, é regressão.
require(
    "references/ferramentas/nivel-4.md",
    "nome: Treg",
    "tag: [Gateway]",
    "nivel: 4",
    "perfil_minimo: Avancado",
    "https://treg.to",
    "OpenRouter for agent tools",  # descricao_curta
    "2.617 endpoints",  # número verificável no treg.to (era "~2.600" no README)
)

# Regra 29: Treg não pode ser recomendado como substituto do Executor.
# Os dois são complementares por escopo: Executor = sistemas internos (BYOK),
# Treg = APIs externas (catálogo pré-pago). Se essa framing sumir, alguém
# regrediu na curadoria e o relatório vai confundir o cliente.
require(
    "references/ferramentas/nivel-4.md",
    "Treg + Executor.sh:** complementares, não substitutos",
    "Executor.sh = sistemas internos",
    "Treg = APIs externas",
    "Time maduro roda os dois lado a lado",
)
forbid(
    "references/ferramentas/nivel-4.md",
    "Treg substitui Executor",
    "Treg substitui o Executor",
    "Executor.sh substitui Treg",
)

# Regra 30: Treg tem restrição de perfil documentada.
# Treg exige Claude Code/Cursor/Codex + plugin install + compreensão de billing
# pay-per-call. NÃO é pra cliente Iniciante/Usuário de IA. Se a restrição
# sumir do "Quando NÃO recomendar", o catálogo pode acabar recomendando pra
# quem não tem como operar.
require(
    "references/ferramentas/nivel-4.md",
    "Cliente Iniciante/Usuário de IA",
    "sem Claude Code/Cursor/Codex",
    "Cliente já assina Semrush/Moz/Apollo/Hunter",
)
forbid(
    "references/ferramentas/nivel-4.md",
    "Treg é pra qualquer cliente",
    "Treg substitui",
)

# Regra 31: Treg tem restrição de licença documentada.
# Apache 2.0 + termos adicionais proíbem revender como SaaS/managed/embedded
# a terceiros sem autorização escrita. A skill não faz isso (só recomenda),
# mas a restrição tem que estar visível — se sumir, alguém pode usar a entry
# como base pra oferecer Treg embutido num produto e violar a licença.
require(
    "references/ferramentas/nivel-4.md",
    "Apache 2.0 + termos adicionais",
    "oferecer Treg como SaaS",
    "jason@superdesign.dev",
)

# Regra 32: stack-agents-empresariais.md inclui Treg como camada paralela.
# Se a receita de combinação OpenKnowledge + Executor + Multica perder Treg,
# quem chega nesse arquivo (perfil Avançado com dor de agents empresariais)
# não descobre a opção de enrichment externo.
require(
    "references/ferramentas/stack-agents-empresariais.md",
    "Treg (camada paralela opcional)",
    "gateway de ferramentas EXTERNAS",
    "Complementa Executor lado a lado via MCP",
    "Perfil Avançado",
)

# Regra 33: index.json inclui Treg com campos derivados corretos.
# Se o build-index.py parar de gerar o entry certo, isso aqui falha.
import json as _json_regra33
_index = _json_regra33.loads(read("references/ferramentas/index.json"))
_treg_in_index = [t for t in _index["ferramentas"] if t["nome"] == "Treg"]
assert len(_treg_in_index) == 1, (
    f"Esperado exatamente 1 entry Treg no index.json, encontrei {len(_treg_in_index)}. "
    f"Verifique se build-index.py rodou e nivel-4.md tem frontmatter válido."
)
_treg = _treg_in_index[0]
assert _treg["nivel"] == 4, f"Treg deveria estar em nivel 4, está em {_treg['nivel']}"
assert "Gateway" in _treg["tag"], f"Treg deveria ter tag Gateway, tem {_treg['tag']}"
assert _treg["perfil_minimo"] == "Avancado", (
    f"Treg deveria ter perfil_minimo Avancado, tem {_treg['perfil_minimo']}"
)
assert _treg["url"] == "https://treg.to", (
    f"Treg.url deveria ser https://treg.to, é {_treg['url']}"
)
assert _treg["plano_free"] is True, "Treg deveria ter plano_free=True"
assert "1.00" in _treg["plano_free_limitacao"], (
    "Treg.plano_free_limitacao deveria mencionar o crédito inicial de $1.00"
)

# ── Escala do catálogo (PLAN-catalog-scale-150.md, revisão 2) ──────────────

_NOVOS_CAMPOS = (
    "tags_secundarios", "quando_usar", "quando_nao", "complementa",
    "substitui", "substituido_por", "features", "licenca", "regiao",
)
_POC_OBRIGATORIOS = (
    "tags_secundarios", "quando_usar", "quando_nao",
    "complementa", "features", "licenca", "regiao",
)


def _entries_de(path: str) -> list[dict]:
    """Extrai frontmatters das entries (mesma lógica do build-index.py)."""
    lines = read(path).split("\n")
    out = []
    for i, line in enumerate(lines):
        if not re.match(r"^\- \*\*\[[^\]]+\]", line):
            continue
        if i >= 2 and lines[i - 1].strip() == "---":
            start = i - 2
            while start >= 0 and lines[start].strip() != "---":
                start -= 1
            if start >= 0:
                try:
                    fm = yaml.safe_load("\n".join(lines[start + 1:i - 1]))
                except yaml.YAMLError:
                    fm = None
                if isinstance(fm, dict) and "nome" in fm:
                    out.append(fm)
    return out


# Regra 34: schema estruturado — (a) all-or-none; (b) PoC completa;
# (c) progresso suave de migração N4/N5.
# Razão histórica: regra da revisão 1 quebrava o CI no dia 1 (exigia os campos
# em TODAS as N4/N5). Escopada: consistência incremental + PoC + relatório.
_NIVEL_4_5 = ("references/ferramentas/nivel-4.md", "references/ferramentas/nivel-5.md")
_poc_nomes = {"camofox-browser", "Executor", "Bifrost", "Treg", "OpenTag"}
_migradas = 0
_migradas_total = 0
for _nivel_path in _NIVEL_4_5:
    for _fm in _entries_de(_nivel_path):
        _nome_e = _fm.get("nome", "")
        _tem = [c for c in _NOVOS_CAMPOS if c in _fm]
        # (a) all-or-none
        if 0 < len(_tem) < len(_NOVOS_CAMPOS):
            raise AssertionError(
                f"{_nivel_path}: entry {_nome_e!r} tem campos estruturados PARCIAIS "
                f"{sorted(_tem)}. Regra all-or-none (SCHEMA.md): ou todos os 9, ou nenhum."
            )
        # (b) PoC: camofox + 4 gateways exigem os 7 obrigatórios
        if _nome_e in _poc_nomes:
            faltando = [c for c in _POC_OBRIGATORIOS if c not in _fm]
            if faltando:
                raise AssertionError(
                    f"{_nivel_path}: entry PoC {_nome_e!r} sem {faltando}. "
                    f"Frontmatter completo obrigatório (SCHEMA.md)."
                )
        if _tem:
            _migradas += 1
        _migradas_total += 1
print(f"  ℹ️  Migração N4/N5: {_migradas}/{_migradas_total} entries com schema estruturado "
      f"(meta: 100% em 3 meses)")

# Regra 35: consistência de nomes canônicos nas relações.
# Se `complementa`/`substitui`/`substituido_por` referencia uma tool que EXISTE
# no catálogo, deve usar o nome canônico exato (normalizado: lower + não-alfanum).
# Razão histórica: a revisão 1 propôs anti-simetria ('A complementa B ⇒ B NÃO
# complementa A'), que contradiz a framing do próprio catálogo (Treg↔Executor
# são complementares mútuos). Esta regra ataca o drift real: nomes divergentes.

def _norm_nome(s: str) -> str:
    import unicodedata as _u
    nfkd = _u.normalize("NFKD", s)
    ascii_s = "".join(c for c in nfkd if not _u.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "", ascii_s)

_index_regra35 = json.loads(read("references/ferramentas/index.json"))
_nome_canonico: dict[str, str] = {}
for _tool in _index_regra35["ferramentas"]:
    _nome_canonico.setdefault(_norm_nome(_tool["nome"]), _tool["nome"])
for _nivel_path in _NIVEL_4_5:
    for _fm in _entries_de(_nivel_path):
        for _campo_rel in ("complementa", "substitui", "substituido_por"):
            for _ref in _fm.get(_campo_rel, []) or []:
                _canonico = _nome_canonico.get(_norm_nome(str(_ref)))
                if _canonico and _canonico != _ref:
                    raise AssertionError(
                        f"{_nivel_path}: {_fm.get('nome')!r}.{_campo_rel} usa {_ref!r} — "
                        f"nome canônico do catálogo é {_canonico!r} (Regra 35)"
                    )

# Regra 36: camofox tem nota ético-legal explícita.
require(
    "references/ferramentas/nivel-4.md",
    "Risco ético-legal",
    "viola os Termos de Serviço",
)

# Regra 37: camofox no index.json com campos derivados corretos.
_camofox_in_index = [
    t for t in _index_regra35["ferramentas"] if t["nome"] == "camofox-browser"
]
assert len(_camofox_in_index) == 1, (
    "Esperado exatamente 1 entry camofox-browser no index.json. "
    "Rode python3 scripts/build-index.py"
)
_camofox = _camofox_in_index[0]
assert "Browser" in _camofox["tag"], f"camofox deveria ter tag Browser, tem {_camofox['tag']}"
assert _camofox["nivel"] == 4, f"camofox deveria estar em nivel 4, está em {_camofox['nivel']}"
assert _camofox["perfil_minimo"] == "Avancado", (
    f"camofox deveria ter perfil Avancado, tem {_camofox['perfil_minimo']}"
)
assert _camofox["url"] == "https://github.com/jo-inc/camofox-browser", (
    f"camofox.url errada: {_camofox['url']!r}"
)
assert _camofox["licenca"] == "MIT", f"camofox deveria ser MIT, tem {_camofox['licenca']}"
assert "Dev" in (_camofox.get("tags_secundarios") or []), (
    "camofox deveria ter tags_secundarios com Dev"
)

# Regra 38: growth gate — teto de 200 tools (pedido do dono do repo).
_n_catalog = len(_index_regra35["ferramentas"])
if _n_catalog > 200:
    raise AssertionError(
        f"Catálogo em {_n_catalog} tools — ACIMA do teto de 200. "
        f"Podar/consolidar antes de adicionar."
    )
if _n_catalog >= 160:
    print(f"  ⚠️  Catálogo em {_n_catalog} tools — próximo do teto (200). "
          f"Revisar curadoria antes de adicionar.")

# Regra 39: taxonomia sincronizada com tags do intro.md + tags_secundarios ⊆ conhecidas.
_intro_text = read("references/ferramentas/00-intro.md")
_tags_conhecidas = set(re.findall(r"\|\s*`\[([^\]]+)\]`", _intro_text))
_taxonomia = json.loads(read("references/ferramentas/tag_taxonomy.json"))
_tags_taxonomia = set(_taxonomia.get("tags", {}))
if _tags_taxonomia != _tags_conhecidas:
    raise AssertionError(
        f"tag_taxonomy.json fora de sync com 00-intro.md. "
        f"Sobrando na taxonomia: {sorted(_tags_taxonomia - _tags_conhecidas)}; "
        f"faltando: {sorted(_tags_conhecidas - _tags_taxonomia)}. "
        f"Chaves da taxonomia = tags da tabela do intro.md."
    )
for _nivel_path in _NIVEL_4_5:
    for _fm in _entries_de(_nivel_path):
        for _sec in _fm.get("tags_secundarios", []) or []:
            if _sec not in _tags_conhecidas:
                raise AssertionError(
                    f"{_nivel_path}: {_fm.get('nome')!r}.tags_secundarios tem {_sec!r} — "
                    f"não é tag conhecida (enum de 00-intro.md). Regra 39."
                )

# Regra 40: TODO o catálogo N1-N5 com campos de compensação estruturados.
# Depois da migração de prosa (Fase 2), toda entry precisa ter quando_usar e
# quando_nao — são os campos que o ranker BM25 pontua. Se uma entry nova entrar
# sem eles, ela fica invisível pro ranking e o eval de precisão degrada.
_n1n5 = [
    "references/ferramentas/nivel-1.md",
    "references/ferramentas/nivel-2.md",
    "references/ferramentas/nivel-3.md",
    "references/ferramentas/nivel-4.md",
    "references/ferramentas/nivel-5.md",
]
_faltando_compensacoes = []
for _nivel_path in _n1n5:
    for _fm in _entries_de(_nivel_path):
        _nome = _fm.get("nome", "?")
        if not _fm.get("quando_usar"):
            _faltando_compensacoes.append(f"{_nivel_path}:{_nome} sem quando_usar")
        if not _fm.get("quando_nao"):
            _faltando_compensacoes.append(f"{_nivel_path}:{_nome} sem quando_nao")
        _desc = str(_fm.get("descricao_curta", ""))
        if not _desc or "não catalogada" in _desc:
            _faltando_compensacoes.append(f"{_nivel_path}:{_nome} descricao_curta placeholder")
if _faltando_compensacoes:
    raise AssertionError(
        "Entries com compensações não estruturadas (invisíveis pro ranker BM25):\n  "
        + "\n  ".join(_faltando_compensacoes[:20])
    )

# Regra 41: evidencia + fluxo_atual estão no schema do Encorpado e no template.
_schema_enc = read("schemas/report_encorpado.py")
for _token in ("evidencia", "fluxo_atual", "TipoFluxoEtapa", "lacuna_ou_duvida_exige_detalhe"):
    if _token not in _schema_enc:
        raise AssertionError(f"schemas/report_encorpado.py perdeu '{_token}' — regressão nas propostas de evidência/fluxo.")
_template = read("assets/report-completo.html")
for _token in ("[[EVIDENCIA_OPP]]", "[[FLUXO_ATUAL]]", "[[CITE_CITACAO]]", "flux-diagram", "ev-quote"):
    if _token not in _template:
        raise AssertionError(f"assets/report-completo.html perdeu '{_token}' — regressão nas propostas de evidência/fluxo.")
_render = read("scripts/render.py")
for _token in ("gerar_diagrama_fluxo", "Não assumimos:", "ev-quote"):
    if _token not in _render:
        raise AssertionError(f"scripts/render.py perdeu '{_token}' — regressão nas propostas de evidência/fluxo.")

# ─────────────────────────────────────────────────────────────────────────
# Regras 42-43 (ago/2026): verbo no modo infinitivo nas recomendações.
# A LLM pode gerar 'Crie um CRM', 'Substitua
# o WordPress', etc. — imperativo de 2ª pessoa. A recomendação é uma
# PROPOSTA de ação estratégica, não um comando: deve começar com
# infinitivo ('Criar', 'Substituir'). A SKILL.md já tinha a regra (não
# havia validator no schema) e o relatório passou.
# Correção (ago/2026): `solucao_comeca_com_infinitivo` em
# schemas/report_encorpado.py + helper compartilhado
# `_validar_inicio_infinitivo`; `solucao_simples_comeca_com_infinitivo`
# no schema Sutil. Regra abaixo protege contra remoção acidental do
# validator em refactor futuro.
# ─────────────────────────────────────────────────────────────────────────

# Regra 42: helper compartilhado e validator existem em ambos os schemas.
for trecho in (
    "_validar_inicio_infinitivo",
    "_INFINITIVOS_IRREGULARES",
    "solucao_comeca_com_infinitivo",
    "modo infinitivo",
    "modo imperativo",
):
    if trecho not in encorpado_src_full:
        raise AssertionError(
            f"schemas/report_encorpado.py: trecho essencial '{trecho}' ausente. "
            f"O validador de Infinitivo pode ter sido removido por refactor "
            f"(verificador de regressão)."
        )
for trecho in (
    "_validar_inicio_infinitivo",
    "solucao_simples_comeca_com_infinitivo",
):
    if trecho not in sutil_src_full:
        raise AssertionError(
            f"schemas/report_sutil.py: trecho essencial '{trecho}' ausente. "
            f"O validador de Infinitivo pode ter sido removido por refactor."
        )

# Regra 43: a SKILL.md continua ensinando o contraste Infinitivo vs Imperativo.
# Razão histórica: a regra ORIGINAL ('Verbo no Infinitivo na Recomendação')
# já listava exemplos, mas se alguém encurtá-la e perder exemplos + nomes
# gramaticais, a LLM volta a gerar imperativo sem aviso.
require(
    "SKILL.md",
    "Verbo no Infinitivo na Recomendação",  # título da regra intacto
    "**modo infinitivo**",  # nome gramatical pt-br presente
    "**modo imperativo**",  # nome gramatical pt-br presente
    "solucao_comeca_com_infinitivo",  # ancora no validator
    "Criar...", "Substituir...",  # exemplos positivos
)

# ─────────────────────────────────────────────────────────────────────
# Regras 44-46 (ago/2026): defesas contra as falhas do relatório
# Verificação pós-render.
#
# Regra 44: o componente "Onde entra no seu processo" (mini-diagrama
#   de encaixe) foi descontinuado porque confundia mais do que ajudava.
#   O render sempre substitui o marcador por string vazia, a CSS
#   `.encaixe*` foi removida do template, e a função
#   `gerar_mini_encaixe` foi apagada do render.py. Esta regra protege
#   contra reintrodução acidental.
#
# Regra 45: o bônus precisa ser um experimento NOVO, não reaproveitamento
#   de algo que o cliente já fez com sucesso. Validator Pydantic
#   `experimento_deve_ser_novo` no schema rejeita frases como
#   "reativar", "retomar", "já deu certo", "já testaram", etc.
#
# Regra 46: nomes de features em `solucao` devem existir na ferramenta.
#   Validator Pydantic `solucao_nao_invocar_feature_inexistente` no
#   schema rejeita nomes fabricados (ex.: "catálogo de links" no
#   WhatsApp Business, que NÃO existe — o recurso é "Catálogo de
#   PRODUTOS").
# ─────────────────────────────────────────────────────────────────────

# Regra 44: componente "Onde entra no seu processo" descontinuado.
_render_src = read("scripts/render.py")
_template_src = read("assets/report-completo.html")
_schema_enc_src = read("schemas/report_encorpado.py")

# (a) render não tem mais a função `gerar_mini_encaixe` (removida em ago/2026).
if "def gerar_mini_encaixe(" in _render_src:
    raise AssertionError(
        "scripts/render.py ainda contém 'gerar_mini_encaixe'. O componente "
        "'Onde entra no seu processo' foi removido do relatório "
        "— a função deve ser removida do render."
    )
# (b) template não tem mais as classes CSS .encaixe* (cosmética).
forbidden_css = [".encaixe{", ".encaixe-label{", ".encaixe-row{", ".encaixe-etapa{", ".encaixe-here{", ".encaixe-sug{", ".encaixe-arrow{"]
for css in forbidden_css:
    if css in _template_src:
        raise AssertionError(
            f"assets/report-completo.html ainda contém CSS '{css}'. "
            f"O componente 'Onde entra no seu processo' foi descontinuado — "
            f"a CSS .encaixe* deve ser removida do template."
        )
# (c) o marcador [[ENCAIXE_BLOCO]] é tratado como string vazia no render.
if 'marcadores[marcador] = ""' not in _render_src or "ENCAIXE_BLOCO" not in _render_src:
    raise AssertionError(
        "scripts/render.py: a lógica que substitui [[ENCAIXE_BLOCO]] por "
        "string vazia sumiu. O componente 'Onde entra no seu processo' "
        "foi removido do relatório."
    )

# Regra 45: BonusProcesso rejeita experimentos já feitos.
for trecho in (
    "experimento_deve_ser_novo",
    "PADROES_JA_FEITO",
    "já testaram", "já fizeram", "já deu certo",
    "reativar", "retomar", "trazer de volta",
):
    if trecho not in _schema_enc_src:
        raise AssertionError(
            f"schemas/report_encorpado.py: trecho essencial '{trecho}' "
            f"ausente. O validator 'experimento_deve_ser_novo' pode ter "
            f"sido removido."
        )
# SKILL.md explica a regra do experimento NOVO.
require(
    "SKILL.md",
    "experimento NOVO",  # título do parágrafo novo
    "experimento_deve_ser_novo",  # ancora no validator
    "retomar", "reativar", "trazer de volta",  # palavras proibidas ensinadas
)

# Regra 46: features proibidas em `solucao`.
for trecho in (
    "solucao_nao_invocar_feature_inexistente",
    "FORBIDDEN_FEATURES_POR_FERRAMENTA",
    "catálogo de links", "catalogo de links",  # caso conhecido documentado
):
    if trecho not in _schema_enc_src:
        raise AssertionError(
            f"schemas/report_encorpado.py: trecho essencial '{trecho}' "
            f"ausente. O validator 'solucao_nao_invocar_feature_inexistente' "
            f"pode ter sido removido."
        )

# Regra 47: Activepieces no catálogo (N3 cloud free + N5 self-host).
# Razão histórica: o catálogo citava Activepieces só como menção em prosa
# (nenhuma entry), enquanto o n8n cloud perdia o plano gratuito. Sem
# entry própria, a skill não tinha nenhuma alternativa com cloud grátis
# permanente para recomendar — o buraco era estrutural, não de texto.
# Âncoras: entry N3 com free cloud, entry N5 com self-host + 1 clique
# Hostinger, e o número de integrações (775) que diferencia do n8n (400+).
_activepieces = [
    t for t in _index_regra35["ferramentas"] if t["nome"].startswith("Activepieces")
]
_ap_nomes = {t["nome"] for t in _activepieces}
if not {"Activepieces", "Activepieces self-host"} <= _ap_nomes:
    raise AssertionError(
        "Catálogo precisa das entries 'Activepieces' (N3) e 'Activepieces "
        f"self-host' (N5). Encontradas: {sorted(_ap_nomes)}."
    )
for _ap in _activepieces:
    if not _ap.get("plano_free"):
        raise AssertionError(
            f"{_ap['nome']!r}: Activepieces tem cloud Free US$ 0 permanente e "
            "Community Edition MIT grátis — plano_free deveria ser True."
        )
    if _ap.get("licenca") != "MIT":
        raise AssertionError(
            f"{_ap['nome']!r}: licença do core Activepieces é MIT — esperado 'MIT'."
        )
    _desc = str(_ap.get("descricao_curta", ""))
    if "775" not in _desc:
        raise AssertionError(
            f"{_ap['nome']!r}.descricao_curta deveria citar '775' integrações "
            f"(número verificável em activepieces.com/pieces). Encontrado: {_desc!r}"
        )
require(
    "references/ferramentas/nivel-3.md",
    "nome: Activepieces",
    "1.000 créditos/mês",
    "chat-to-automation",
    "775 integrações",
)
require(
    "references/ferramentas/nivel-5.md",
    "nome: Activepieces self-host",
    "1 clique via Hostinger",
    "hostinger.com/br/applications/activepieces",
)

# Regra 48: n8n cloud NÃO tem plano gratuito permanente.
# Razão histórica: o entry do n8n afirmava "Cloud free: 2.000 execuções/mês"
# — plano que não existe mais (só trial de 14 dias; Starter €20/mês anual).
# A versão gratuita real é a Community Edition auto-hospedada (N5). Reportar
# "n8n cloud gratis" ao cliente é erro de venda: cobra-se Starter no 2º mês.
_n8n_n3 = [t for t in _index_regra35["ferramentas"] if t["nome"] == "n8n"]
if len(_n8n_n3) != 1:
    raise AssertionError(f"Esperado exatamente 1 entry 'n8n' no catálogo. Achados: {len(_n8n_n3)}")
if _n8n_n3[0].get("plano_free"):
    raise AssertionError(
        "n8n (N3) não tem plano cloud gratuito permanente — só trial de 14 dias "
        "(Starter €20/mês anual). A versão gratuita é a Community Edition "
        "auto-hospedada (entry 'n8n self-host', N5). plano_free=True faria a "
        "skill prometer um plano que não existe."
    )
if int(_n8n_n3[0].get("custo_min", 0)) < 20:
    raise AssertionError(
        "n8n (N3): custo_min deveria ser 20 (Starter €20/mês anual) — o "
        f"preço mais baixo do cloud. Encontrado: {_n8n_n3[0].get('custo_min')}"
    )
for _n3_path in (
    "references/ferramentas/nivel-3.md",
    "references/ferramentas/nivel-5.md",
    "references/tool-caveats.md",
):
    # Termos forbidden SÓ para o n8n — não valem para outras tools da tag
    # (Windmill tem cloud Community gratuito, Chatwoot tem cloud free).
    forbid(
        _n3_path,
        "cloud free: 2.000",
        "cloud free 2.000",
        "n8n cloud free",
        "n8n cloud 2.000",
        "free da cloud",
    )
require(
    "references/ferramentas/nivel-3.md",
    "NÃO tem plano gratuito permanente",
)
require(
    "references/tool-caveats.md",
    "Cloud SEM plano gratuito permanente",
)

# Regra 50: as três ferramentas de social media open-source não podem duplicar.
# Razão histórica: Postiz, Postmill e Hermoso cobrem territórios vizinhos e são
# fáceis de confundir. Postmill é literalmente um FORK do Postiz (crédito no
# README), então o par é o candidato natural a duplicata — o que os distingue é
# o escopo: Postiz agenda; Postmill acrescenta designer de imagem/vídeo, inbox e
# campanha; Hermoso vai além do social (anúncio pago, e-mail, DM, CRM, site) e
# por isso NÃO leva a tag [Social] como primária. Se alguém colapsar Hermoso em
# [Social], a árvore de decisão passa a oferecê-lo para "só agendar posts" —
# exatamente o caso em que ele é escopo errado.
_social_os = {t["nome"]: t for t in _index_regra35["ferramentas"]
              if t["nome"] in ("Postiz", "Postmill", "Hermoso")}
_faltando_social = {"Postiz", "Postmill", "Hermoso"} - set(_social_os)
if _faltando_social:
    raise AssertionError(
        f"Catálogo perdeu {sorted(_faltando_social)} — as três opções de social "
        "mídia open-source precisam coexistir (escopos diferentes, não duplicatas)."
    )
for _nome, _nivel_esperado in (("Postiz", 2), ("Postmill", 5), ("Hermoso", 5)):
    _t = _social_os[_nome]
    if _t["nivel"] != _nivel_esperado:
        raise AssertionError(
            f"{_nome}: nível esperado {_nivel_esperado} (self-host nesta lista), "
            f"encontrado {_t['nivel']}. Nível errado muda a recomendação: "
            "N2 é 'zero código em minutos', N5 é 'instala e mantém infra'."
        )

# (a) Hermoso não é [Social]: a tag primária é [Marketing] (esteira de anúncio,
# e-mail, DM, CRM, site). Se virar [Social], é oferecido para dor de agendamento.
if _social_os["Hermoso"].get("tag") != ["Marketing"]:
    raise AssertionError(
        "Hermoso.tag deveria ser ['Marketing'] com 'Social' em tags_secundarios — "
        f"encontrado {_social_os['Hermoso'].get('tag')!r}. Hermoso cobre anúncio "
        "pago, e-mail, DM, CRM e site além do social."
    )
if "Social" not in (_social_os["Hermoso"].get("tags_secundarios") or []):
    raise AssertionError("Hermoso.tags_secundarios deveria incluir 'Social'.")

# (b) Licenças verificadas nos repositórios (MIT/Apache/AGPL não são sinônimas
# para quem hospeda para cliente: AGPL exige publicar alterações).
for _nome, _lic in (("Postiz", "AGPL-3.0"), ("Postmill", "AGPL-3.0"),
                    ("Hermoso", "Apache-2.0")):
    if _social_os[_nome].get("licenca") != _lic:
        raise AssertionError(
            f"{_nome}.licenca deveria ser {_lic!r} (LICENSE do repositório) — "
            f"encontrado {_social_os[_nome].get('licenca')!r}."
        )

# (c) O par fork: Postmill descende do Postiz. O catálogo tem que dizer isso,
# senão as duas entries parecem duplicata para quem lê o relatório.
_pm_fm = [fm for fm in _entries_de("references/ferramentas/nivel-5.md")
          if fm.get("nome") == "Postmill"]
if not _pm_fm:
    raise AssertionError("nivel-5.md: frontmatter de 'Postmill' não encontrado.")
if "fork do Postiz" not in str(_pm_fm[0].get("descricao_curta", "")) and \
        "fork" not in str(_pm_fm[0].get("descricao_curta", "")):
    # A relação pode viver na prosa; exigimos em pelo menos um dos dois lugares.
    require("references/ferramentas/nivel-5.md", "fork do Postiz")
require("references/ferramentas/nivel-5.md", "ghcr.io/postmill-ai/postmill-app")
require("references/ferramentas/nivel-5.md", "ghcr.io/hermoso-ai/hermoso")

# (d) Preço verificado: os três cobram por assinatura no cloud. custo_min: 0
# com self-host grátis é correto, mas custo_max: 0 mentiria na faixa de ROI.
for _nome, _max_min in (("Postiz", 29), ("Postmill", 9), ("Hermoso", 29)):
    _t = _social_os[_nome]
    if int(_t.get("custo_max", 0)) < 1:
        raise AssertionError(
            f"{_nome}: custo_max não pode ser 0 — há plano cloud pago "
            f"(referência: {_max_min}/mês). ROI em faixa sairia errado."
        )

# (e) As três são self-host: plano_free verdadeiro em todas (grátis sob a
# própria licença). plano_free=False faria a skill esconder a opção.
for _nome in ("Postiz", "Postmill", "Hermoso"):
    if not _social_os[_nome].get("plano_free"):
        raise AssertionError(
            f"{_nome}: self-host é grátis sob a licença do projeto — "
            "plano_free deveria ser True."
        )

# (f) A tag [Social] do intro.md precisa listar as três (Regra 25b).
_intro_social = read("references/ferramentas/00-intro.md")
for _nome in ("Postiz", "Postmill", "Hermoso"):
    if _nome not in _intro_social:
        raise AssertionError(
            f"00-intro.md não cita {_nome!r} na taxonomia de tags — "
            "tag catalogada sem exemplo documentado (Regra 25b)."
        )

# Regra 49: o runner de regressão com LLM tem preflight de modelo.
# Razão histórica: o default `opencode/deepseek-v4-flash-free` saiu do
# catálogo do provedor. O sintoma era caro e opaco — 3 tentativas × 25min
# de timeout por fixture para receber "Model unavailable", que não passa
# com backoff. Quem rodava achava que era instabilidade do provider.
# A regra protege: (a) o preflight existe e é chamado antes do loop,
# (b) o id retired não volta como default, (c) há teste do preflight.
require(
    "tests/harness/run-regressao-opencode.py",
    "def _model_disponivel",
    "MODEL_UNAVAILABLE_RE",
    "opencode",
    "models",
)
forbid(
    "tests/harness/run-regressao-opencode.py",
    'opencode/deepseek-v4-flash-free"',
)
require(
    "tests/test_harness_runner.py",
    "test_modelo_retirado_e_rejeitado_rapido",
    "_model_disponivel",
)
# O app web-agent interno tinha o MESMO id morto, mas ele não faz parte deste
# repositório: a skill não o publica. A regra fica onde o app vive.
# O preflight tem que ser CHAMADO antes de gastar timeout com o modelo.
_runner_txt = read("tests/harness/run-regressao-opencode.py")
if "_model_disponivel()" not in _runner_txt:
    raise AssertionError(
        "tests/harness/run-regressao-opencode.py: o preflight _model_disponivel() "
        "precisa ser chamado em main() — sem ele o runner volta a queimar "
        "25min por tentativa em modelo morto."
    )

# Regra 51: `nome` é ÚNICO no catálogo inteiro, e `nivel` do frontmatter bate
# com o arquivo que o contém.
# Razão histórica: `build-index.py` faz `continue` silencioso ao ver um nome
# repetido (linha `if data["nome"] in seen_names`). O efeito medido em
# 2026-12-08: duplicar uma entry renomeada em outro `nivel-X.md` passava em
# build-index, check-drift e em todas as regras anteriores — 106 tools no
# índice, dois registros com o mesmo `nome` e URLs divergentes, e o ranker
# passaria a pontuar a entry fantasma sem que nenhum gate falhasse. Nome
# repetido também quebra `complementa`/`substitui` (Regra 35 resolve por nome
# normalizado, então duas entries com o mesmo nome tornam a referência
# ambígua).
_todos_nomes: dict[str, str] = {}
_nomes_repetidos: list[str] = []
for _nivel_path, _nivel_esperado in zip(
    _n1n5, (1, 2, 3, 4, 5), strict=True
):
    for _fm in _entries_de(_nivel_path):
        _n = _fm.get("nome")
        if not _n:
            continue  # ausência de `nome` já é pega pela Regra 16
        if _n in _todos_nomes:
            _nomes_repetidos.append(
                f"{_n!r} aparece em {_todos_nomes[_n]} e em {_nivel_path}"
            )
        else:
            _todos_nomes[_n] = _nivel_path
        _nivel_declarado = _fm.get("nivel")
        if _nivel_declarado is not None and int(_nivel_declarado) != _nivel_esperado:
            raise AssertionError(
                f"{_nivel_path}: entry {_n!r} declara nivel: {_nivel_declarado} "
                f"mas mora em {_nivel_path} (esperado nivel: {_nivel_esperado}). Regra 51."
            )
if _nomes_repetidos:
    raise AssertionError(
        "Nome de ferramenta repetido no catálogo (Regra 51). `nome` é chave do "
        "índice e das relações complementa/substitui — duplicar cria entry "
        "fantasma que o build-index engole em silêncio:\n  "
        + "\n  ".join(_nomes_repetidos[:10])
    )

# Regra 52: uma entry nova precisa ser AUDITÁVEL — dados que ninguém consegue
# conferir não deveriam entrar no catálogo que gera relatório de cliente.
#
# Razão histórica: medido em 2026-12-08 — criar uma entry com URL
# `https://nao-existe-mesmo-12345.example`, `quando_usar: ["a"]`,
# `descricao_curta: "curta"` e prosa `sem prosa` passava em build-index,
# check-drift, nas Regras 16–51, no pre-commit inteiro e no CI. O catálogo
# aceitava qualquer coisa; o texto de MANUTENCAO.md pedia qualidade e nada
# verificava. Uma tool inventada chegaria ao relatório do cliente como
# recomendação.
#
# Os limites abaixo são frouxos de propósito (p5/p10 do catálogo real), para
# pegar lixo sem brigar com entry legítima e curta:
#   descricao_curta >= 40 chars (p5 real = 38)
#   cada item de quando_usar/quando_nao >= 20 chars (p10 real = 42)
#   features >= 3
#
# ESCOPO: os testes de conteúdo valem para entries com schema ESTRUTURADO
# (`quando_usar` presente) — hoje N4/N5, e toda entry nova, porque a Regra 34
# (all-or-none) obriga o bloco completo nos arquivos onde ele já existe. As
# entries antigas de N1–N3 usam o schema legado (sem `features`, `url` vazia)
# e não são penalizadas. Os testes de SANIDADE (moeda, periodo, url, relações)
# valem para qualquer entry, porque um valor inválido nunca foi intencional.
_MOEDAS_OK = {"USD", "BRL", "EUR"}
_PERIODOS_OK = {"mes", "ano"}
_RELACOES = ("complementa", "substitui", "substituido_por")
# Relações que apontam para FORA do catálogo. Lista fechada: cada nome aqui
# foi conferido contra a fonte oficial. Nome novo aqui precisa de conferência
# humana — é o ponto de revisão, não uma formalidade.
_EXTERNOS_OK = {
    "Browser-Use",
    "Composio",
    "Hootsuite",
    "LiteLLM",
    "Mailchimp",
    "ManyChat",
    "Playwright MCP",
    "Vercel agent-browser",
    "gws CLI",
}

_nomes_catalogo = {fm.get("nome") for fm in (_e for _p in _n1n5 for _e in _entries_de(_p))}
_problemas_entry: list[str] = []
for _nivel_path, _ in zip(_n1n5, (1, 2, 3, 4, 5), strict=True):
    for _fm in _entries_de(_nivel_path):
        _n = _fm.get("nome") or "?"
        _desc = str(_fm.get("descricao_curta") or "").strip()
        # Estruturada = tem o bloco completo (9 campos). É o que a Regra 34
        # exige para entry nova em N4/N5, e é o alvo dos testes de conteúdo.
        # Entry legada de N1–N3 tem só `quando_usar`/`quando_nao` e fica fora.
        _estruturada = all(c in _fm for c in _NOVOS_CAMPOS)
        if _estruturada and len(_desc) < 40:
            _problemas_entry.append(
                f"{_n!r}: descricao_curta com {len(_desc)} chars (min 40) — "
                "descrição curta demais para o cliente entender o que é"
            )
        if _estruturada:
            for _campo in ("quando_usar", "quando_nao"):
                _lista = _fm.get(_campo) or []
                if not isinstance(_lista, list):
                    _problemas_entry.append(f"{_n!r}: {_campo} não é lista")
                    continue
                for _item in _lista:
                    if len(str(_item).strip()) < 20:
                        _problemas_entry.append(
                            f"{_n!r}: {_campo} tem item raso {str(_item)[:30]!r} "
                            "(min 20 chars) — item assim não decide recomendação"
                        )
            _feats = _fm.get("features") or []
            if len(_feats) < 3:
                _problemas_entry.append(
                    f"{_n!r}: features com {len(_feats)} itens (min 3) — "
                    "o ranker BM25 não tem com o que casar"
                )
        _moeda = _fm.get("moeda")
        if _moeda is not None and str(_moeda).strip() not in _MOEDAS_OK:
            _problemas_entry.append(
                f"{_n!r}: moeda {_moeda!r} fora de {sorted(_MOEDAS_OK)}"
            )
        _per = _fm.get("periodo")
        if _per is not None and str(_per).strip() not in _PERIODOS_OK:
            _problemas_entry.append(
                f"{_n!r}: periodo {_per!r} fora de {sorted(_PERIODOS_OK)}"
            )
        _u = str(_fm.get("url") or "").strip()
        if _u and not _u.startswith(("http://", "https://")):
            _problemas_entry.append(f"{_n!r}: url não começa com http(s): {_u[:50]!r}")
        elif _estruturada and not _u:
            _problemas_entry.append(
                f"{_n!r}: entry estruturada sem url — sem fonte para auditar o dado"
            )
        for _campo in _RELACOES:
            for _alvo in _fm.get(_campo) or []:
                if _alvo not in _nomes_catalogo and _alvo not in _EXTERNOS_OK:
                    _problemas_entry.append(
                        f"{_n!r}: {_campo} aponta para {_alvo!r}, que não está no "
                        "catálogo nem na lista de externos conferidos (_EXTERNOS_OK)"
                    )
if _problemas_entry:
    raise AssertionError(
        "Entries não auditáveis (Regra 52). Cada item abaixo viraria uma "
        "afirmação no relatório do cliente:\n  "
        + "\n  ".join(_problemas_entry[:15])
    )

# Regra 53: `substitui` e `substituido_por` são o MESMO fato visto dos dois
# lados. Fixar só um lado deixa a relação invisível na entry que o relatório
# costuma citar primeiro (quem lê 'New API' não sabia que ele substitui o
# Bifrost). Alvo fora do catálogo (LiteLLM, Composio, Buffer…) não tem entry
# para espelhar — esses ficam de fora.
_by_nome = {}
for _p in _n1n5:
    for _fm in _entries_de(_p):
        _by_nome.setdefault(_fm.get("nome"), []).append(_fm)

_assimetrias: list[str] = []
for _n, _fms in _by_nome.items():
    for _fm in _fms:
        for _campo, _inverso in (
            ("substitui", "substituido_por"),
            ("substituido_por", "substitui"),
        ):
            for _alvo in _fm.get(_campo) or []:
                for _outro in _by_nome.get(_alvo, []):
                    # Entry legada (N1–N3) não tem o bloco de relações — não há
                    # onde espelhar, e cobrar isso viraria ruído de migração.
                    if not any(k in _outro for k in _RELACOES):
                        continue
                    if _n not in (_outro.get(_inverso) or []):
                        _assimetrias.append(
                            f"{_n!r}.{_campo} cita {_alvo!r}, mas "
                            f"{_alvo!r}.{_inverso} não cita {_n!r}"
                        )
if _assimetrias:
    raise AssertionError(
        "Relações assimétricas (Regra 53) — o mesmo fato precisa estar das "
        "duas pontas, senão só uma das entries o mostra:\n  "
        + "\n  ".join(sorted(set(_assimetrias))[:10])
    )

print("✅ Recommendation policy checks passed")
