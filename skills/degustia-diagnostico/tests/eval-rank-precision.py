#!/usr/bin/env python3
"""
eval-rank-precision.py — Mede a precisão do rank_candidates (issue degustia#4t9m).

Gate: precisão@3 ≥ 80% (3 de 4 acertos por caso, no mínimo 8 de 10 no total).

Casos rotulados de duas fontes:
  1. GOLDEN REAIS — dor real do transcript + ferramenta que o relatório
     realmente recomendou (tests/golden/cenarios/expected-*.json). É o ground
     truth do negócio: "para essa dor, o curador recomendou X".
  2. CURADORIA N4 — casos de routing típicos do Passo 1.4 (gateways,
     SEO/enrichment, browser anti-detect). Valida que o ranker não regride.

O que o eval mede:
  - Para cada caso, roda rank(dor, tag, perfil, custo_max, k=3).
  - PASS se a ferramenta esperada aparece no top-3 (após MMR).
  - Precisão = PASS / total. Falha se < 0.80.

Por que não é circular:
  - A tag/perfil passados vêm do catálogo (tag primária da ferramenta
    esperada) e do perfil mínimo da própria ferramenta — é o mínimo em que
    a recomendação é possível. O que se mede é se ela RANKEIA alto o
    suficiente entre as concorrentes da mesma tag, não se passa no filtro.

Uso:
  python3 tests/eval-rank-precision.py            # exit 0/1
  python3 tests/eval-rank-precision.py --verbose  # mostra cada caso
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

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

SCRIPTS_DIR = SKILL_DIR / "scripts"

GATE = 0.80  # precisão mínima (issue 4t9m)
K = 3        # top-K que conta como acerto

# ── Casos rotulados ─────────────────────────────────────────────────────
# (nome, dor, tag, perfil, custo_max, ferramenta_esperada, fonte)
# Fonte "golden-*" = dor/ferramenta extraídos de tests/golden/cenarios/expected-*.json
CASES = [
    # — Golden reais: iniciante-selfhost (perfil Iniciante) —
    (
        "golden-iniciante-1",
        "Você quer organizar clientes sem complicar",
        "Base", "Iniciante", 0, "Airtable",
        "golden: expected-iniciante-selfhost.json (op. 1)",
    ),
    (
        "golden-iniciante-2",
        "Você quer agendar banho e tosa sem conflito",
        "Agenda", "Iniciante", 0, "Google Agenda",
        "golden: expected-iniciante-selfhost.json (op. 2)",
    ),
    (
        "golden-iniciante-3",
        "Você perde tempo respondendo preço de banho e tosa",
        "Atendimento", "Iniciante", 0, "WhatsApp Business",
        "golden: expected-iniciante-selfhost.json (op. 3)",
    ),
    # — Golden reais: volume-alto (3 atendentes, leads manuais) —
    # custo_max reflete o custo REAL da recomendação do golden
    # (expected-volume-alto.json: "US$ 20/mês (cloud) ou R$ 50/mês
    # (auto-hospedado)"). Antes era 0 porque o catálogo dizia que o n8n
    # cloud era gratuito — plano que não existe (só trial de 14 dias).
    # Com 0, o n8n cloud é corretamente filtrado e o card mediria a tool
    # errada.
    (
        "golden-volume-1",
        "Vocês perdem 7,5h/dia digitando leads manualmente no CRM",
        "Automação", "Iniciante", 50, "n8n",
        "golden: expected-volume-alto.json (op. 1)",
    ),
    # Mesmo caso, orçamento ZERO: o n8n cloud (€20/mês) sai do top-3 e
    # quem deve aparecer é a alternativa gratuita permanente — é o que
    # trava a regressão "n8n cloud grátis voltou a ser recomendada".
    (
        "golden-volume-1-sem-budget",
        "Vocês perdem 7,5h/dia digitando leads manualmente no CRM",
        "Automação", "Iniciante", 0, "Activepieces",
        "golden: expected-volume-alto.json (op. 1, sem budget de cloud)",
    ),
    (
        "golden-volume-2",
        "Leads esfriam esperando 2-3h por resposta",
        "Atendimento", "Avancado", 200, "WhatsApp Business API",
        "golden: expected-volume-alto.json (op. 2)",
    ),
    (
        "golden-volume-3",
        "Equipe não vê leads quentes em tempo real",
        "Atendimento", "Iniciante", 0, "Slack",
        "golden: expected-volume-alto.json (op. 3)",
    ),
    # — Golden real: transcricao-premium (Sutil: Tactiq Pro) —
    (
        "golden-transcricao-1",
        "transcrever as calls sem perder 30 min por call anotando à mão",
        "Transcrição", "Intermediario", 50, "Tactiq",
        "golden: expected-transcricao.json (Sutil, Tactiq Pro US$ 8/mês)",
    ),
    # — Curadoria N4: routing típico do Passo 1.4 —
    (
        "n4-seo-backlinks",
        "extrair backlinks de um domínio",
        "SEO", "Avancado", 200, "Treg",
        "curadoria: ranker test_rank_seo_retorna_treg",
    ),
    (
        "n4-gateway-interno",
        "centralizar integrações e tools dos agentes num catálogo único",
        "Gateway", "Intermediario", 0, "Executor",
        "curadoria: ranker test_rank_gateway_interno_retorna_executor",
    ),
    (
        "n4-browser-anti-bot",
        "site bloqueia Playwright, preciso raspar SERP do Google",
        "Browser", "Avancado", 0, "camofox-browser",
        "curadoria: ranker test_rank_browser_retorna_camofox",
    ),
    # — Curadoria N4/N5: cobertura de camadas e perfis variados —
    (
        "n5-n8n-selfhost",
        "automação com volume alto e orçamento zero de cloud (já tem servidor)",
        "Automação", "Avancado", 0, "n8n self-host",
        "curadoria: N5 self-host com custo zero e volume",
    ),
    (
        "n5-calcom-selfhost",
        "agendamento próprio sem pagar SaaS, time com dev",
        "Agenda", "Avancado", 0, "Cal.com self-host",
        "curadoria: N5 self-host de agenda",
    ),
    (
        "n4-multica-orquestracao",
        "orquestrar agents rodando em issues com runtime e mcp_config",
        "Orquestrador", "Avancado", 0, "multica.ai",
        "curadoria: N4 orquestrador de agents",
    ),
    (
        "n5-openknowledge",
        "base de conhecimento markdown que agentes de IA possam consultar",
        "Wiki", "Intermediario", 0, "OpenKnowledge",
        "curadoria: N5 knowledge base markdown-first",
    ),
]

# Casos SEM TAG — o caminho que ninguém testava (bug: fallback injetava sinônimos
# da própria tag e devolvia lixo com score alto). Cobre pt-BR e en-US, que são os
# locales do produto (pt-BR é a base, en-US tem pack).
# esperada = None significa "deve devolver vazio" (sem_correspondencia).
CASOS_SEM_TAG = [
    ("notag-transcricao-pt", "transcrever entrevistas longas em texto", "Iniciante", 1000, "Tactiq", "golden real"),
    ("notag-transcricao-en", "transcribe long interviews to text", "Iniciante", 1000, "Tactiq", "en-US"),
    ("notag-social-pt", "agendar posts no instagram", "Iniciante", 1000, "Typefully", "dor real"),
    ("notag-social-en", "schedule social media posts", "Iniciante", 1000, "Typefully", "en-US"),
    ("notag-imagens-pt", "gerar imagens para post", "Iniciante", 1000, ("__tag__", "Design"), "dor real"),
    ("notag-imagens-en", "generate images for posts", "Iniciante", 1000, ("__tag__", "Design"), "en-US"),
    ("notag-followup-pt", "automatizar follow-up de leads", "Iniciante", 1000, "HubSpot CRM", "dor real"),
    ("notag-followup-en", "automate lead follow-up", "Iniciante", 1000, "HubSpot CRM", "en-US"),
    ("notag-seo-pt", "extrair backlinks de dominio", "Iniciante", 1000, ("OpenSEO", "Treg"), "curadoria"),
    ("notag-notas-pt", "organizar notas de reuniao", "Iniciante", 1000, "Tactiq", "dor real"),
    ("notag-sem-match-pt", "consertar impressora quebrada", "Iniciante", 1000, None, "negativo"),
    # Gateway: a dor "um lugar só para as ferramentas" infere Gateway; com perfil
    # Iniciante não há candidato acima do piso (Executor é Intermediario), então a
    # resposta honesta é sem_correspondencia. Com Intermediario, Executor aparece.
    ("notag-gateway-int", "quero um lugar só pros agentes acessarem as integrações num catálogo único", "Intermediario", 1000, ("__tag__", "Gateway"), "dor real"),
    ("notag-gateway-beginner", "quero um lugar só pros agentes acessarem as integrações num catálogo único", "Iniciante", 1000, ("__tag__", "Gateway"), "iniciante: só há diretório de plugins na categoria"),
    ("notag-sem-match-en", "fix a broken printer", "Iniciante", 1000, None, "negativo en-US"),
]


def _carregar_mcp():
    """Importa o plugin do MCP para exercitar o caminho sem tag (inferência inclusa)."""
    import importlib.util
    p = _repo_root(SKILL_DIR) / "plugin" / "degustia-mcp.py"
    if not p.exists():
        return None
    spec = importlib.util.spec_from_file_location("degustia_mcp_eval", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_sem_tag(mcp, dor, perfil, custo_max, k):
    class _R:
        def rank(self, **kw):
            return run_rank(kw["dor"], kw.get("tag"), kw.get("perfil"), kw.get("custo_max"), kw.get("k"))
    return mcp._rank_any_tag(_R(), dor, perfil, custo_max, k, None)


def run_rank(dor, tag, perfil, custo_max, k):
    argv = [
        sys.executable, str(SCRIPTS_DIR / "rank_candidates.py"),
        "--dor", dor,
        "--perfil", perfil, "--custo-max", str(custo_max), "--k", str(k),
    ]
    if tag:  # sem tag = ranking global; o CLI omite a flag
        argv += ["--tag", tag]
    result = subprocess.run(argv, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"rank_candidates falhou: {result.stderr}")
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description="Precisão do rank_candidates (gate ≥80%)")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    passes = 0
    print(f"🧪 Precisão do ranker (k={K}, gate {GATE:.0%}): {len(CASES)} casos\n")
    for nome, dor, tag, perfil, custo_max, esperada, fonte in CASES:
        try:
            results = run_rank(dor, tag, perfil, custo_max, K)
        except RuntimeError as e:
            print(f"  ❌ {nome}: erro — {e}")
            continue
        nomes = [r["nome"] for r in results]
        ok = esperada in nomes
        passes += ok
        status = "✅" if ok else "❌"
        if args.verbose or not ok:
            print(f"  {status} {nome}: esperava '{esperada}'")
            print(f"      dor: {dor[:75]}")
            print(f"      top-{K}: {nomes}")
            if not ok:
                print(f"      fonte: {fonte}")
        else:
            print(f"  {status} {nome}: '{esperada}' no top-{K} ({fonte.split(':')[0]})")

    # — suíte SEM TAG (inferência + fallback + piso de score) —
    mcp = _carregar_mcp()
    passes_st = total_st = 0
    if mcp is None:
        print("\n  ⚠️  plugin do MCP não encontrado — suíte sem tag pulada")
    else:
        print(f"\n🧪 Caminho SEM TAG ({len(CASOS_SEM_TAG)} casos, pt-BR + en-US)\n")
        for nome, dor, perfil, custo_max, esperada, fonte in CASOS_SEM_TAG:
            resultados = run_sem_tag(mcp, dor, perfil, custo_max, K)
            nomes = [r["nome"] for r in resultados]
            total_st += 1
            if esperada is None:
                ok = not nomes
            elif isinstance(esperada, tuple) and esperada and esperada[0] == "__tag__":
                # asserta a categoria, não a marca: qualquer ferramenta daquela
                # tag no top-K conta (evita teste frágil a mudança de marca)
                ok = any(
                    esperada[1] in (set(r.get("tag") or []) | set(r.get("tags_secundarios") or []))
                    for r in resultados
                )
            elif isinstance(esperada, tuple):
                ok = any(e in nomes for e in esperada)
            else:
                ok = esperada in nomes
            passes_st += ok
            if args.verbose or not ok:
                print(f"  {'✅' if ok else '❌'} {nome}: esperava {esperada!r}")
                print(f"      dor: {dor[:70]}")
                print(f"      top-{K}: {nomes}")
            else:
                print(f"  ✅ {nome}: {esperada!r} no top-{K} ({fonte})")
        precisao_st = passes_st / total_st
        print(f"\n  Precisão sem tag: {passes_st}/{total_st} = {precisao_st:.0%} (gate {GATE:.0%})")
    precisao = passes / len(CASES)
    print(f"\n  Precisão com tag: {passes}/{len(CASES)} = {precisao:.0%} (gate {GATE:.0%})")

    ok_geral = precisao >= GATE and (mcp is None or passes_st / max(total_st, 1) >= GATE)
    if ok_geral:
        print("✅ Gate de precisão atingido (com tag e sem tag) — ranker confiável")
        return 0
    else:
        print(
            "❌ Precisão abaixo do gate. Aja: enriqueça descricao_curta/quando_usar "
            "das ferramentas falhando (rank_candidates só pontua o que está no "
            "frontmatter estruturado) ou ajuste a taxonomia."
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
