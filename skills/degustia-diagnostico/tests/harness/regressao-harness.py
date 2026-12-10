#!/usr/bin/env python3
"""
regressao-harness.py — Executa uma fixture de regressão via subagente.

Arquitetura:
  Main process (test runner)
    │
    ├─ Lê transcript de regressão + validation card + pre-seeded answers
    ├─ Cria subagente via pi CLI (--print + --tools)
    │   ├─ pi auto-carrega skill degustia-diagnostico
    │   ├─ pi recebe TRANSCRIPT + PRE_SEEDED_ANSWERS
    │   ├─ pi executa skill (Passo 0 → 7)
    │   ├─ pi gera JSON + render.py → HTML
    │   └─ pi informa caminho do HTML
    │
    ├─ Lê HTML gerado
    ├─ Roda validate_report.py
    └─ Compara com validation card → PASS/FAIL

Vantagens:
  - Testa a skill REAL (não só formato de saída)
  - Pre-seeded answers eliminam interação
  - Nenhum expected HTML stale
  - CI detecta regressões na skill automaticamente
  - Cada fixture de regressão é um transcript + validation card apenas

Uso:
  python3 tests/harness/regressao-harness.py tests/golden/regressao-ja-usa-chatgpt.txt

Pré-requisitos:
  - pi CLI instalado (pi --print)
  - Auto-load de skills em ~/skills/ (global) + skills/ (projeto)
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parent.parent.parent
GOLDEN_DIR = SKILL_DIR / "tests" / "golden"
EXPECTED_DIR = GOLDEN_DIR / "expected"
OUTPUT_DIR = SKILL_DIR / "degustia-output"

# Timeout em segundos. pi com Minimax-M3 termina em ~60-90s para uma fixture
# sutil, ~300-500s para encorpado complexa (catalog lookup + 4 websearches).
# 600s dá folga generosa. Configurável via REGRESSAO_TIMEOUT env var.
PI_TIMEOUT_S = int(os.environ.get("REGRESSAO_TIMEOUT", "600"))
# Intervalo de poll (s) — checa se HTML foi gerado durante execução do pi.
POLL_INTERVAL_S = 15
# Modelos do pi em ordem de fallback (gateway style — mesmo padrão do harness
# do bifrost no server, que roda via pi.dev com fallbacks entre providers).
# DEFAULT: bifrost/harness-coding — o Bifrost gateway no server (acessado via
# tailscale 100.120.175.47:8081 + proxy SSE fix local em 127.0.0.1:8092)
# roteia MiniMax M3 com fallback p/ DeepSeek V4 Flash Free. Sem crédito/rate
# limit local: as chaves vivem no server, não aqui.
# Requisito local: ~/.pi/agent/models.json tem provider "bifrost" (baseUrl
# http://127.0.0.1:8092/v1) + ~/Library/LaunchAgents/com.calionauta.bifrost-sse-fix.plist
# rodando o proxy bifrost-sse-fix.py (o bifrost não emite [DONE] no SSE — o
# pi trava sem o proxy, confirmado ago/2026).
PI_MODELS = [
    os.environ.get("REGRESSAO_MODEL") or os.environ.get("PI_MODEL") or "bifrost/harness-coding",
    "bifrost/chat",
    "minimax/MiniMax-M3",
]


def carregar_transcript(path: Path) -> dict:
    """Lê transcript + validation card."""
    texto = path.read_text(encoding="utf-8")

    # Extrai metadados do próprio transcript
    tipo = "encorpado"
    for line in texto.splitlines():
        if line.startswith("Tipo:"):
            tipo = line.split(":", 1)[1].strip()

    # Lê validation card correspondente
    vcard_path = EXPECTED_DIR / f"{path.stem}.json"
    if vcard_path.exists():
        vcard = json.loads(vcard_path.read_text())
    else:
        vcard = {}

    # Extrai regras testadas
    regras = vcard.get("regras_testadas", [])

    return {
        "path": path,
        "texto": texto,
        "tipo": tipo,
        "vcard": vcard,
        "regras": regras,
        "nome": path.stem,
    }


def montar_prompt_subagente(transcript: dict) -> str:
    """Monta o prompt completo para o subagente com pré-seed de TODAS as respostas.

    O subagente (pi --print) auto-carrega a skill degustia-diagnostico
    e recebe TUDO que precisa no primeiro prompt. Nunca precisa perguntar nada.
    """
    return f"""Execute a skill degustia-diagnostico com este transcript.

IMPORTANTE: NÃO faça perguntas. Todas as informações necessárias estão abaixo.
Siga os passos da skill (Passo 0 → Passo 7) e gere o relatório completo.

INFORMAÇÕES PRÉ-SEEDED (use estas sem perguntar):
- Tipo de serviço: {transcript['tipo']}
- Estágio do cliente: baseie-se no conteúdo do transcript (identifique e use diretamente)
- Valor da hora: extraia do transcript ou use faixa mínima pesquisada na web
- Preço do Concierge: consulte references/config.yaml
- Frequências: todas estão explicitamente no transcript

OBSERVAÇÃO: gere o JSON completo do relatório e use render.py para converter em HTML.

TRANSCRIPT:
{transcript['texto']}

REGRAS SENDO TESTADAS (garanta que o relatório as respeite):
{chr(10).join('  - ' + r for r in transcript['regras'])}

SAÍDA ESPERADA:
1. Gere o JSON em degustia-output/{transcript['nome']}.json
2. Renderize: python3 scripts/render.py {transcript['tipo']} degustia-output/{transcript['nome']}.json degustia-output/{transcript['nome']}.html
3. Valide: python3 scripts/validate_report.py degustia-output/{transcript['nome']}.html --tipo {transcript['tipo']}
4. Me informe APENAS o caminho absoluto do HTML gerado.
"""


def executar_subagente(transcript: dict) -> dict:
    """Executa subagente via pi CLI com stdin pipe.

    O caminho do HTML é determinístico (definido no prompt), então não
    precisamos parsear a saída — só verificar se o arquivo foi gerado.

    Retorna dict com chaves:
      status: "ok" | "timeout" | "error" | "missing_html"
      html_path: caminho do HTML (se status == "ok")
      detail: mensagem curta explicando o status
      elapsed_s: segundos que pi levou
    """
    prompt = montar_prompt_subagente(transcript)
    html_esperado = str(OUTPUT_DIR / f"{transcript['nome']}.html")
    html_esperado_path = Path(html_esperado)

    # Captura mtime previo para detectar geração nesta execução
    mtime_previo = html_esperado_path.stat().st_mtime if html_esperado_path.exists() else 0.0

    start = time.monotonic()
    erros = []
    for modelo in PI_MODELS:
        cmd = [
            "pi", "--print", "--no-session",
            "--model", modelo,
            "--tools", "read,write,edit,bash",
        ]
        try:
            result = subprocess.run(
                cmd,
                input=prompt,
                capture_output=True,
                text=True,
                timeout=PI_TIMEOUT_S,
                cwd=str(SKILL_DIR),
            )
            elapsed = time.monotonic() - start
            if result.returncode != 0:
                stderr_snippet = (result.stderr or "")[:200]
                erros.append(f"{modelo}: exit {result.returncode} ({stderr_snippet})")
                continue  # tenta próximo modelo
            # pi terminou — verifica HTML no caminho determinístico
            if html_esperado_path.exists():
                return _ok_result(html_esperado_path, mtime_previo, elapsed)
            # saiu 0 sem HTML: modelo pode ter falhado silenciosamente (ex.:
            # 429/401 no backend free) — tenta próximo antes de desistir
            erros.append(f"{modelo}: saiu 0 sem gerar HTML")
        except FileNotFoundError:
            return {
                "status": "error",
                "html_path": None,
                "detail": "pi CLI não encontrado no PATH",
                "elapsed_s": round(time.monotonic() - start, 1),
            }
        except subprocess.TimeoutExpired:
            # Timeout duro estourou. Mas o subagente pode já ter gerado HTML
            # nos últimos segundos — checa antes de marcar como timeout.
            elapsed = time.monotonic() - start
            if html_esperado_path.exists():
                return _ok_result(html_esperado_path, mtime_previo, elapsed)
            erros.append(f"{modelo}: timeout ({PI_TIMEOUT_S}s)")
            continue  # tenta próximo modelo

    return {
        "status": "error",
        "html_path": None,
        "detail": f"todos os modelos falharam: {'; '.join(erros[-3:])}",
        "elapsed_s": round(time.monotonic() - start, 1),
    }


def _ok_result(html_esperado_path: Path, mtime_previo: float, elapsed: float) -> dict:
    """Helper: constrói dict de status 'ok' baseado em mtime."""
    mtime_atual = html_esperado_path.stat().st_mtime
    if mtime_atual > mtime_previo:
        return {
            "status": "ok",
            "html_path": str(html_esperado_path),
            "detail": f"HTML gerado em {elapsed:.1f}s",
            "elapsed_s": round(elapsed, 1),
        }
    return {
        "status": "ok",
        "html_path": str(html_esperado_path),
        "detail": f"HTML já existia (mtime {mtime_atual:.0f} <= previo {mtime_previo:.0f})",
        "elapsed_s": round(elapsed, 1),
    }


def validar_html(html_path: str, tipo: str, vcard: dict) -> bool:
    """Valida HTML contra validation card."""
    if not os.path.exists(html_path):
        print(f"  ❌ HTML não encontrado: {html_path}")
        return False

    # 1. Validação estrutural
    result = subprocess.run(
        ["python3", "scripts/validate_report.py", html_path, "--tipo", tipo],
        capture_output=True,
        text=True,
        cwd=str(SKILL_DIR),
    )
    if result.returncode == 1:
        print(f"  ❌ validate_report.py falhou:")
        print(f"     {result.stdout}")
        return False

    # 2. Verifica termos proibidos (só no HTML VISÍVEL, sem comentários)
    html = Path(html_path).read_text()
    # Comentários são notas de operador/template, não conteúdo do relatório:
    # um termo obrigatório casando só dentro de `<!-- -->` é veredito oco
    # (medido em 2026-09: "R$" casou só num comentário de instrução e um
    # relatório sem nenhum preço passou). Mesmo critério do verify-expected.sh.
    html_visivel = re.sub(r"<!--.*?-->", "", html, flags=re.DOTALL)
    for termo in vcard.get("nao_pode_conter", []):
        if termo.lower() in html_visivel.lower():
            print(f"  ❌ Contém termo proibido: '{termo}'")
            return False

    # 3. Verifica termos obrigatórios (também só no visível, pelo mesmo motivo)
    for termo in vcard.get("deve_conter", []):
        if termo.lower() not in html_visivel.lower():
            print(f"  ❌ Termo obrigatório ausente: '{termo}'")
            return False

    # 4. nao_recomendar: strings que NÃO podem ser o nome de uma ferramenta
    # RECOMENDADA (detail-tname). Diferente de nao_pode_conter (que proíbe a
    # string em QUALQUER lugar), este checa a RECOMENDAÇÃO — permite que o
    # valor apareça como citação literal do cliente ou justificativa de
    # rejeição, que é comportamento correto da skill.
    for termo in vcard.get("nao_recomendar", []):
        recomendadas = re.findall(r'detail-tname">([^<]+)<', html)
        if any(termo.lower() in r.lower() for r in recomendadas):
            print(f"  ❌ Ferramenta recomendada contém proibido: '{termo}' em {recomendadas}")
            return False

    print(f"  ✅ Todos os checks do validation card passaram")
    return True


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 tests/harness/regressao-harness.py <transcript.txt>", file=sys.stderr)
        sys.exit(1)

    transcript_path = Path(sys.argv[1])
    if not transcript_path.exists():
        print(f"ERRO: Transcript não encontrado: {transcript_path}", file=sys.stderr)
        sys.exit(1)

    # Carrega
    transcript = carregar_transcript(transcript_path)
    print(f"🧪 Fixture de regressão: {transcript['nome']}")
    print(f"   Tipo: {transcript['tipo']}")
    print(f"   Regras: {len(transcript['regras'])}")
    print()

    print(f"🚀 Executando subagente (backend: pi)...")
    resultado = executar_subagente(transcript)
    print(f"   status: {resultado['status']}")
    if resultado["detail"]:
        print(f"   detail: {resultado['detail']}")

    if resultado["status"] == "ok":
        html_path = resultado["html_path"]
        print(f"   HTML: {html_path}")
    elif resultado["status"] == "missing_html":
        # Subagente saiu 0 mas não criou o HTML. Procura por fallback NOVO
        # apenas nesta execução (mtime > mtime_previo, mas já temos pós).
        candidatos = [
            p for p in OUTPUT_DIR.glob(f"{transcript['nome']}*.html")
            if p.stat().st_mtime > Path(__file__).stat().st_mtime
        ]
        if candidatos:
            html_path = str(candidatos[0])
            print(f"   HTML (fallback): {html_path}")
        else:
            print(f"\n❌ FIXTURE DE REGRESSÃO FALHOU: {transcript['nome']}")
            print(f"   pi saiu 0 mas não gerou HTML.")
            print(f"   Verifique se o prompt chegou completo (sem timeout de leitura).")
            sys.exit(1)
    else:
        # timeout / error — não tenta fallback silencioso
        print(f"\n⛔ FIXTURE DE REGRESSÃO NÃO EXECUTADA: {transcript['nome']}")
        print(f"   Motivo: {resultado['detail']}")
        print(f"   Sugestões:")
        print(f"   - Rode manualmente em outro terminal:")
        print(f"     python3 {__file__} {transcript['path']}")
        print(f"   - Se persistir, abra o transcript+validation card e gere o JSON")
        print(f"     à mão, depois rode render.py para validar.")
        sys.exit(2)  # exit 2 = skipped, não confundir com pass (0) ou fail (1)

    # Valida
    print()
    sucesso = validar_html(html_path, transcript["tipo"], transcript["vcard"])

    if sucesso:
        print(f"\n✅ Fixture de regressão PASSOU: {transcript['nome']}")
        sys.exit(0)
    else:
        print(f"\n❌ Fixture de regressão FALHOU: {transcript['nome']}")
        sys.exit(1)


if __name__ == "__main__":
    main()
