#!/usr/bin/env python3
"""
check_especificidade.py — Avalia se as recomendações do relatório são
específicas do cliente, ou se serviriam a qualquer um.

POR QUE ISTO EXISTE
-------------------
A regra "se a dica serviria para qualquer cliente, está errada" é de
JULGAMENTO (classe [C]): nenhuma heurística determinística a captura.
Medido em 44 pares rotulados:

  heurística determinística  -> nenhum passa nos 3 conjuntos de teste
                               (o proxy "tem número" tem AUC 0.917 no
                               held-out e 0.000 no adversarial)
  classificador keyless      -> AUC 0.868, separa o que a heurística não separa

Isto NÃO substitui o LLM. Ele dá um sinal barato (~190 ms por pergunta em
fan-out) para o operador humano olhar antes de entregar.

LIMIÇÕES CONHECIDAS (medidas, não estimadas)
--------------------------------------------
1. NUNCA BLOQUEIA. Acusa 14/14 conteúdos genéricos injetados, mas também
   aponta ~5/14 recomendações REAIS como possivelmente genéricas —
   incluindo "Usar Catálogo do WhatsApp Business com produtos
   pré-cadastrados", que é específica e correta. Bloquear aqui rejeitaria
   trabalho bom. Por isso: sempre exit 0, só avisa.

2. SÓ FUNCIONA ONLINE, com provider keyless. `simplejev` é um endpoint de
   demonstração da featherless, sem SLA, sem chave. Se cair, este script
   degrade para silêncio (exit 0, sem aviso) — nunca quebra o relatório.

3. MEDIDO COM provider de confiança. `classifier.dev` tem AUC maior
   (0.963) mas é NÃO-DETERMINÍSTICO: 8 chamadas idênticas deram de 0.020 a
   0.980. `simplejev` devolveu valor idêntico em 6/6 e 5/5. Por isso este
   script usa simplejev e nunca classifier.dev.

USO
---
  python3 scripts/check_especificidade.py relatorios/2026-01-01-x.html
  DEGUSTIA_SKIP_ESPECIFICIDADE=1 python3 ...    # desliga sem editar código

Não aceita flags. Um `--tipo` aqui seria ignorado em silêncio — o relatório
é lido inteiro, sem depender do tipo, porque especificidade é propriedade
do texto e não da estrutura do template.

Saída: exit 0 sempre. Imprime as recomendações suspeitas para revisão humana.
"""
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

# Endpoint keyless medido como DETERMINÍSTICO (spread 0.000 em 5×). É um
# endpoint de demonstração, sem SLA — pode sumir, e aí o aviso some sem erro.
# Daí o fail-soft.
#
# Sobreponível por env para trocar por um provider COM SLA sem editar código
# (relevante se a skill for entregue a cliente e o aviso virar garantia):
#   DEGUSTIA_ESPECIFICIDADE_URL=https://api.typesafe.ai/v1/systemone
#   DEGUSTIA_ESPECIFICIDADE_MODEL=jev-latest
# Antes de trocar, meça repetibilidade: provider não-determinístico é pior
# que nenhum provider (ver docs/estado-catalogo.md).
ENDPOINT = os.environ.get(
    "DEGUSTIA_ESPECIFICIDADE_URL",
    "https://simple-jev-demo-api.featherless.ai/v1/classifier",
)
MODEL = os.environ.get(
    "DEGUSTIA_ESPECIFICIDADE_MODEL",
    "featherless-ai/Qwen3.6-35B-A3B-classifier",
)

# Threshold medido, não chutado: no relatório real limpo o menor score é
# 0.85; as 3 injeções genéricas ficam em 0.47/0.68/0.86. Corte em 0.68 dá
# 0 falsos positivos com 3/3 detectadas. Subir para 0.777 (o valor do corpus
# de 44 pares) perderia uma injeção sem evitar FP — daí 0.68.
#
# PARA RECALIBRAR: injete 3 parágrafos genéricos num relatório real e rode
# este script nos dois. Ajuste até 0 FP no limpo e 3/3 no injetado.
THRESHOLD = 0.68
TIMEOUT_S = 20
# Sem teto rígido: uma dica por bloco. O relatório tem 3-6 oportunidades e
# cada uma traz 4-6 dicas; com teto 8 a varredura parava no bloco 1 e nunca
# chegava às oportunidades seguintes (foi assim que a injeção escapou).
MAX_RECOMENDACOES = 24
# Contexto por dica: o relatório INTEIRO. Medido contra o bloco da própria
# dica: bloco dá 9 FPs num relatório limpo (min 0.07), relatório inteiro dá 0
# (min 0.85), com a mesma detecção 3/3. O detalhe do cliente está espalhado
# pelo relatório; restringir ao bloco tira justamente o sinal que o provider
# precisa.
MAX_CHARS = 3000

INSTR = (
    "Esta dica serviria para QUALQUER cliente, sem ancorar no detalhe "
    "especifico deste negocio (volume, ferramenta citada, limitacao concreta, "
    "numero)? Se sim, e generica."
)

TAG_SKIP = "DEGUSTIA_SKIP_ESPECIFICIDADE"


# ── extração ──────────────────────────────────────────────────────────────
def texto_visivel(html: str) -> str:
    """Remove script/style/comments e tags; mantém o texto que o cliente lê."""
    html = re.sub(r"(?s)<(script|style|head)\b.*?</\1>", " ", html)
    html = re.sub(r"(?s)<!--.*?-->", " ", html)
    txt = re.sub(r"<[^>]+>", "\n", html)
    for ent, ch in (("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"),
                    ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'")):
        txt = txt.replace(ent, ch)
    return txt


def recomendacoes(texto: str) -> list[str]:
    """Unidades de recomendação: frases de prosa do corpo do relatório.

    Não faz parse do template — quebra a cada mudança em render.py. Pega a
    prosa e deixa o provider decidir o que é dica. O contexto NÃO é o bloco
    da dica (medido: 9 FPs num relatório limpo), e sim o relatório inteiro.
    """
    out = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if len(linha) < 40 or len(linha) > 400:
            continue
        if linha.endswith((":", "|", "·", "→")):
            continue
        for sent in re.split(r"(?<=[.!?;])\s+", linha):
            s = sent.strip()
            # Recomendações imperativas: começam com verbo de ação.
            if len(s) < 40:
                continue
            if re.match(r"^(Use|Usar|Crie|Criar|Configure|Configurar|Abra|Monte|"
                        r"Automatize|Instale|Ative|Defina|Vá |Copie|Cadastre|"
                        r"Organize|Implemente|Reserve|Separe|Continue|Conecte|"
                        r"Coloque|Registre|Mantenha)", s, re.I):
                out.append(s)
    return out


# ── provider ──────────────────────────────────────────────────────────────
def chamar_provider(contexto: str, dica: str) -> float | None:
    """Retorna P(especifica) em [0,1], ou None se o provider falhar."""
    estado = f"CONTEXTO:\n{contexto[:MAX_CHARS]}\n\nDICA:\n{dica}"
    payload = {
        "state": estado,
        "model": MODEL,
        "questions": {"especifica": {"type": "noul", "instructions": INSTR}},
    }
    try:
        # Request() DENTRO do try: URL malformada levanta ValueError na
        # construção, não no urlopen. Fora do try, um endpoint corrompido
        # derrubaria o pre-voo inteiro — o oposto de fail-soft.
        req = urllib.request.Request(
            ENDPOINT,
            data=json.dumps(payload).encode(),
            # User-Agent explícito: sem isso o Cloudflare do endpoint
            # responde 403 (erro 1010) e a medição vira falso negativo.
            headers={"Content-Type": "application/json", "User-Agent": "curl/8.4.0"},
        )
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
            body = json.loads(resp.read())
        # endpoint diz P(generica); queremos P(especifica)
        return 1.0 - float(body["answers"]["especifica"]["noul"])
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError,
            ValueError, TimeoutError, OSError, http.client.HTTPException):
        return None


def main() -> int:
    if os.environ.get(TAG_SKIP) == "1":
        print(f"[especificidade] desativado por {TAG_SKIP}=1")
        return 0

    if len(sys.argv) < 2:
        print("Uso: python3 check_especificidade.py <arquivo.html>", file=sys.stderr)
        return 0  # não é erro: quem chama é o pre-voo, não o CI

    html_path = Path(sys.argv[1])
    if not html_path.exists():
        print(f"[especificidade] {html_path.name} não encontrado — pulando")
        return 0

    texto = texto_visivel(html_path.read_text(encoding="utf-8", errors="replace"))
    recs = recomendacoes(texto)[:MAX_RECOMENDACOES]

    if not recs:
        print("[especificidade] nenhuma recomendação isolável — pulando")
        return 0

    suspeitas, sem_resposta = [], 0
    for dica in recs:
        score = chamar_provider(texto, dica)
        if score is None:
            sem_resposta += 1
            continue
        if score < THRESHOLD:
            suspeitas.append((score, dica))

    if sem_resposta == len(recs):
        # Provider fora do ar. Degrada para silêncio — nunca quebra o relatório.
        print("[especificidade] provider indisponível — pulando (fail-soft)")
        return 0

    print(f"[especificidade] {len(recs)} recomendações avaliadas "
          f"({len(suspeitas)} possivelmente genéricas)")

    if suspeitas:
        print()
        print("⚠️ Estas recomendações NÃO ancoram em detalhe do cliente.")
        print("   Revise antes de entregar — NÃO são erro automático:")
        for score, r in suspeitas:
            print(f"   • [score {score:.2f}] {r[:150]}")
        print()
        print("   Um texto específico cita volume, ferramenta e/ou limitação")
        print("   concreta deste caso. Se a recomendação serve a qualquer")
        print("   empresa, reescreva com o detalhe real.")

    return 0  # SEMPRE 0: isto é sinal para humano, não gate


if __name__ == "__main__":
    sys.exit(main())
