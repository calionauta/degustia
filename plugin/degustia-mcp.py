#!/usr/bin/env python3
"""degustia-mcp.py — MCP determinístico do Sommelier de IA.

Serve o *julgamento* (catálogo curado + ranqueamento + priorização +
render/validação) como tools MCP, **sem chamar nenhum LLM**. Quem raciocina é o
agente host do usuário (ChatGPT, Claude, Codex, Cursor, opencode, pi…), e é ele
quem paga a inferência.

Divisão público/privado:
  PÚBLICO : metadata das tools (nome, descrição, inputSchema) + a Skill fina.
  PRIVADO : catálogo (91 ferramentas com preços/caveats), pesos do ranqueamento
            e as regras de priorização — tudo vive AQUI.

Tools:
  buscar_ferramentas(dor, tag, perfil, custo_max, k)      → candidatos ranqueados
  priorizar_oportunidades(dores, ferramentas_cliente, …)  → hierarquia 1a→catálogo
  detalhe_ferramenta(nome)                                → ficha completa (fechada)
  listar_tags()                                           → tags/perfis aceitos
  renderizar_relatorio(tipo, relatorio)                   → HTML autocontido (+UTM)
  validar_relatorio(tipo, relatorio)                      → veredito do schema

Transporte:
  stdio (default)  → newline-delimited JSON-RPC 2.0 (MCP padrão)
  http  (--http)   → Streamable HTTP (POST JSON-RPC; resposta JSON ou SSE,
                     Mcp-Session-Id, MCP-Protocol-Version, GET→405, DELETE→204),
                     + /.well-known/openai-apps-challenge p/ verificação de domínio.

Rodar:
    python3 plugin/degustia-mcp.py                         # stdio
    python3 plugin/degustia-mcp.py --http                  # http 127.0.0.1:8098/mcp
    DEGUSTIA_MCP_TOKEN=segredo python3 plugin/degustia-mcp.py --http
"""

import importlib.util
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
from collections import defaultdict, deque
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
def _default_skill_dir(root: Path) -> Path:
    """Where the skill lives in this repo, tolerating both layouts.

    A single public repo keeps it under `skills/`; an install through a skills
    hub puts it under `skills/`. Order matters: the repo's own copy is
    the one this file ships beside.
    """
    for rel in (("skills", "degustia-diagnostico"),
                (".agents", "skills", "degustia-diagnostico")):
        candidate = root.joinpath(*rel)
        if (candidate / "scripts" / "i18n.py").is_file():
            return candidate
    return root.joinpath("skills", "degustia-diagnostico")


SKILL_DIR = Path(os.environ.get("DEGUSTIA_SKILL_DIR") or _default_skill_dir(REPO_ROOT))
SCRIPTS = SKILL_DIR / "scripts"
FERRAMENTAS = SKILL_DIR / "references" / "ferramentas"
PYTHON = os.environ.get("DEGUSTIA_PYTHON") or sys.executable

# Versão do artefato: sobe junto com o código e aparece no /health, para
# responder "a versão nova está no ar?" sem precisar de acesso à allowlist.
VERSAO = "0.11.0"
PROTOCOL_VERSION = os.environ.get("MCP_PROTOCOL_VERSION", "2026-07-28")
INICIO = time.time()   # marcado no import; re-marcado quando o HTTP sobe
TOKEN = os.environ.get("DEGUSTIA_MCP_TOKEN", "")
# Modo anônimo read-only (recomendado para o plugin público no ChatGPT): não exige
# token. O catálogo é protegido por rate limit + allowlist de IP. Uso privado: ANON=0.
ANON = os.environ.get("DEGUSTIA_MCP_ANON", "0") == "1"
OPEN = os.environ.get("DEGUSTIA_MCP_OPEN", "0") == "1"   # postura aberta (sem allowlist)
# Allowlist de IPs/CIDRs (ex.: egress da OpenAI). Vazio = aceita qualquer IP.
ALLOW_IPS = [x.strip() for x in os.environ.get("DEGUSTIA_MCP_ALLOW_IPS", "").split(",") if x.strip()]

# Hardening do modo HTTP (defesa contra abuso/DoS).
SUBPROCESS_TIMEOUT_S = int(os.environ.get("DEGUSTIA_MCP_SUBPROC_TIMEOUT", "30"))
MAX_BODY = int(os.environ.get("DEGUSTIA_MCP_MAX_BODY", "65536"))     # 64 KB: JSON-RPC de consulta não precisa de mais


def _clamp_int(valor, lo, hi, default):
    """Entrada de cliente é não confiável: k=10**6 derrubaria o ranqueador."""
    try:
        v = int(valor)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, v))
MAX_CONC = int(os.environ.get("DEGUSTIA_MCP_MAX_CONC", "4"))         # requisições simultâneas

# ── MCP Apps UI (opção b): o relatório renderiza num iframe do host ────────
WIDGET_URI = "ui://degustia/report.html"
SKILL_URI = "skill://degustia/SKILL.md"
# The prose skill this plugin serves over `skill://`. In the single repo it
# lives beside its engine under `skills/`; inside a deployed plugin bundle it
# sits next to this file. Prefer the repo layout, fall back to the bundle.
_SKILL_CANDIDATES = (
    Path(__file__).resolve().parent.parent / "skills" / "degustia" / "SKILL.md",
    Path(__file__).resolve().parent / "skills" / "degustia" / "SKILL.md",
)
SKILL_PATH = next((p for p in _SKILL_CANDIDATES if p.is_file()), _SKILL_CANDIDATES[0])
WIDGET_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>html,body{margin:0;padding:0;background:#faf8f5}</style></head>
<body><div id="root"></div>
<script>
(function(){
  var root=document.getElementById('root');
  function inject(html){
    if(!html){root.textContent='Gerando relatório…';return;}
    var doc=new DOMParser().parseFromString(html,'text/html');
    doc.querySelectorAll('style').forEach(function(n){document.head.appendChild(n.cloneNode(true));});
    doc.querySelectorAll('link[rel="stylesheet"]').forEach(function(n){document.head.appendChild(n.cloneNode(true));});
    root.innerHTML = doc.body ? doc.body.innerHTML : html;
  }
  var htmlAtual=null, idReq=1, pendentes={};
  function pedir(method,params){
    var id=idReq++;
    return new Promise(function(res,rej){
      pendentes[id]={res:res,rej:rej};
      try{window.parent.postMessage({jsonrpc:'2.0',id:id,method:method,params:params||{}},'*');}
      catch(e){rej(e);}
    });
  }
  // Download dentro do sandbox é bloqueado: pede ao host (ui/download-file) e,
  // sem essa capacidade, cai no print() — que é o "salvar em PDF" do navegador.
  function salvar(){
    if(!htmlAtual) return;
    var conteudo=[{type:'resource',resource:{uri:'file:///degustia-relatorio.html',
      mimeType:'text/html',text:htmlAtual}}];
    pedir('ui/download-file',{contents:conteudo}).then(function(){
      root.insertAdjacentHTML('afterbegin','<div id="aviso">Relatório baixado.</div>');
      setTimeout(function(){var a=document.getElementById('aviso'); if(a) a.remove();},2500);
    }).catch(function(){
      try{window.print();}catch(e){}
    });
  }
  window.addEventListener('message',function(e){
    if(e.source!==window.parent) return;
    var m=e.data; if(!m||m.jsonrpc!=='2.0') return;
    if(m.id!==undefined&&pendentes[m.id]){var p=pendentes[m.id];delete pendentes[m.id];
      m.error?p.rej(m.error):p.res(m.result);return;}
    if(m.method==='ui/notifications/tool-result'){
      var sc=m.params&&m.params.structuredContent;
      htmlAtual=sc&&sc.html;
      inject(htmlAtual);
      var b=root.querySelector('.pdf-wrap button');
      if(b){b.onclick=function(ev){ev.preventDefault();salvar();};}
    }
  },{passive:true});
  try{window.parent.postMessage({jsonrpc:'2.0',id:1,method:'ui/initialize',params:{}}, '*');}catch(e){}
})();
</script></body></html>"""
RATE_MAX = int(os.environ.get("DEGUSTIA_MCP_RATE", "60"))        # req por janela (por IP real)
GLOBAL_RATE_MAX = int(os.environ.get("DEGUSTIA_MCP_GLOBAL_RATE", "600"))  # teto global por janela
RENDER_RATE_MAX = int(os.environ.get("DEGUSTIA_MCP_RENDER_RATE", "60"))  # teto global das tools que spawnam subprocesso
RATE_JANELA_S = int(os.environ.get("DEGUSTIA_MCP_RATE_JANELA", "60"))
CHALLENGE = os.environ.get("OPENAI_APPS_CHALLENGE", "")          # verificação de domínio
UTM = os.environ.get("DEGUSTIA_UTM", "utm_source=plugin&utm_medium=relatorio&utm_campaign=degustia")

def _skill_desinstalada(motivo):
    """Erro de instalação com a saída na cara, não um traceback de import.

    O `plugin/` publicado é fino de propósito: o catálogo e os scripts vivem na
    skill (repo privado), e o MCP os reaproveita por `DEGUSTIA_SKILL_DIR`. Quem
    aponta o `mcp.json` para uma cópia solta do `degustia-mcp.py` recebia antes
    `ModuleNotFoundError: No module named 'i18n'` sem saber o que fazer.
    """
    sys.stderr.write(
        "degustia-mcp: skill não encontrada.\n"
        f"  procurei em: {SKILL_DIR}\n"
        f"  motivo: {motivo}\n"
        "  o catálogo e os scripts vivem na skill, não neste arquivo. Aponte\n"
        "  DEGUSTIA_SKILL_DIR para o checkout do repo (ou para o hub de skills)\n"
        "  ou use o MCP remoto de `mcp.remote.json`, que não precisa disso.\n")
    raise SystemExit(2)


if not (SCRIPTS / "i18n.py").is_file():
    _skill_desinstalada(f"{SCRIPTS / 'i18n.py'} não existe")

sys.path.insert(0, str(SCRIPTS))
try:
    from i18n import locales_disponiveis  # noqa: E402
except ImportError as exc:  # skill pela metade (repo sem as references/)
    _skill_desinstalada(str(exc))


# ─────────────────────────── carregamento ───────────────────────────

def _import_ranker():
    spec = importlib.util.spec_from_file_location("rank_candidates", SCRIPTS / "rank_candidates.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _index():
    with open(FERRAMENTAS / "index.json", encoding="utf-8") as fh:
        return json.load(fh).get("ferramentas", [])


def _fold(s):
    import unicodedata
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower().strip()


def _find_tool(nome):
    alvo = _fold(nome)
    for t in _index():
        if _fold(t.get("nome", "")) == alvo:
            return t
    return None


# ────────────────────────────── tools ──────────────────────────────

def tool_search_tools(pain, tag=None, profile="Iniciante", max_cost=1000, k=8, region="BR"):
    """[PRIVADO] Ranqueia o catálogo. `tag` opcional (sem tag, busca em todas)."""
    ranker = _import_ranker()
    k = _clamp_int(k, 1, 20, 8)
    max_cost = _clamp_int(max_cost, 0, 10000, 1000)
    if tag:
        candidates = ranker.rank(dor=pain, tag=tag, perfil=profile, custo_max=max_cost, k=k, regiao=region)
    else:
        candidates = _rank_any_tag(ranker, pain, profile, max_cost, k, region)
    return {"tag": tag, "profile": profile, "region": region, "total": len(candidates), "candidates": candidates}


def _all_tags():
    with open(FERRAMENTAS / "tag_taxonomy.json", encoding="utf-8") as fh:
        return list(json.load(fh).get("tags", {}).keys())


def _stems(texto):
    """Stems dos tokens do texto — mesma regra do ranker (generalista pt/en)."""
    toks = [t for t in re.split(r"[^a-z0-9]+", _fold(texto)) if len(t) >= 3]
    return {t[:6] if len(t) > 4 and not t.endswith(("oes", "aes")) else t for t in toks}


def _match_termo(termo, stems_dor):
    """Casa o termo (e suas flexões) por stem: sem lista de palavras por tag."""
    base = [t for t in re.split(r"[^a-z0-9]+", _fold(termo)) if len(t) >= 3]
    return bool(base) and {t[:6] if len(t) > 4 else t for t in base} <= stems_dor


def _infer_tags(pain):
    """Infere tags pelo texto da dor (nome pesa 2, sinônimo 1), com **fronteira de
    palavra** (evita 'form' casar dentro de 'forma'). Devolve tags por força."""
    with open(FERRAMENTAS / "tag_taxonomy.json", encoding="utf-8") as fh:
        tags = json.load(fh).get("tags", {})
    texto = _fold(pain)
    stems_dor = _stems(pain)
    scored = []
    for tag, info in tags.items():
        termos = [(tag, 2)] + [(s, 1) for s in (info.get("synonyms") or [])]
        score = 0
        for termo, peso in termos:
            if not termo:
                continue
            f = _fold(termo)
            if re.search(rf"\b{re.escape(f)}\b", texto):
                # evidência exata: frase multi-palavra > termo único
                score += peso * (3 if " " in f else 2)
            elif _match_termo(f, stems_dor):
                score += peso          # flexão (plural/verbo): evidência mais fraca
        if score:
            scored.append((tag, score))
    scored.sort(key=lambda x: (-x[1], x[0]))
    return [tag for tag, _ in scored]


MIN_SCORE = float(os.environ.get("DEGUSTIA_MCP_MIN_SCORE", "10"))

NIVEL_ACIMA = {"Iniciante": "Intermediario", "Intermediario": "Avancado", "Avancado": None}
NIVEL_LABEL = {"Iniciante": {"pt-BR": "iniciante", "en-US": "beginner"},
               "Intermediario": {"pt-BR": "intermediário", "en-US": "intermediate"},
               "Avancado": {"pt-BR": "avançado", "en-US": "advanced"}}


def _lang(valor):
    return "en-US" if str(valor or "").lower().startswith("en") else "pt-BR"


def _aviso_nivel(perfil, requer, idioma):
    """Aviso de que a recomendação exige um nível acima do perfil informado."""
    if idioma == "en-US":
        return (f"No tool in this catalog fits the {NIVEL_LABEL[perfil]['en-US']} level. "
                f"The closest option requires {NIVEL_LABEL[requer]['en-US']} level — "
                f"treat it as an upgrade, not a drop-in.")
    return (f"Nenhuma ferramenta do catálogo atende no nível "
            f"{NIVEL_LABEL[perfil]['pt-BR']}. A opção mais próxima exige nível "
            f"{NIVEL_LABEL[requer]['pt-BR']} — trate como upgrade, não como plug-and-play.")


def _hint_sem_correspondencia(idioma):
    if idioma == "en-US":
        return ("No catalog tool matches this pain with confidence for the given "
                "profile/cost. Rephrase the pain or search the web.")
    return ("Nenhuma ferramenta do catálogo atende a esta dor com confiança para o "
            "perfil/custo informados. Reformule a dor ou pesquise na web.")


def _rank_any_tag(ranker, pain, profile, max_cost, k, region):
    """Sem tag: infere até 2 tags e ranqueia. Se não inferir nada — ou se as tags
    inferidas não tiverem candidatos — cai para o ranking GLOBAL (tag=None), que
    NÃO injeta sinônimos de tag. Por fim aplica um piso de score: abaixo dele a
    resposta honesta é "não sei", não um palpite."""
    tags = _infer_tags(pain)[:2]

    # Scores de tags diferentes NÃO são comparáveis (cada tag filtra um
    # subconjunto e expande a query com o próprio vocabulário). Então usa a tag
    # com mais evidência de inferência; a segunda só entra se a primeira não
    # tiver NENHUM candidato acima do piso. Sem tags -> ranking global.
    def _da_tag(t):
        return [c for c in ranker.rank(dor=pain, tag=t, perfil=profile,
                                       custo_max=int(max_cost), k=int(k), regiao=region)
                if c["score"] >= MIN_SCORE]

    for t in tags:
        cand = _da_tag(t)
        if cand:
            return cand[:int(k)]

    cand = [c for c in ranker.rank(dor=pain, tag=None, perfil=profile,
                                   custo_max=int(max_cost), k=int(k), regiao=region)
            if c["score"] >= MIN_SCORE]
    return cand[:int(k)]


def _public_record(rec):
    """Registro do catálogo para o PÚBLICO — sem sinais internos de ranqueamento."""
    if not rec:
        return None
    return {k: v for k, v in rec.items() if k not in ("score", "matched_tokens", "justificativa", "ja_usa")}


def _buscar(ranker, pain, tag, profile, max_cost, k, region):
    if tag:
        return ranker.rank(dor=pain, tag=tag, perfil=profile,
                           custo_max=int(max_cost), k=int(k), regiao=region)
    return _rank_any_tag(ranker, pain, profile, max_cost, k, region)


def tool_recommend(pains, profile="Iniciante", region="BR", client_tools=None,
                   max_cost=1000, k=4, language="pt-BR"):
    """Para cada dor, devolve a **recomendação curada** (1 por dor) + alternativas.

    É a tool PÚBLICA: NÃO expõe o catálogo inteiro nem o algoritmo de ranqueamento.
    Hierarquia determinística: ferramenta que o cliente JÁ usa vence (caminho 1a);
    senão, o topo do catálogo (caminho 2)."""
    ranker = _import_ranker()
    if ANON:
        # Modo público: teto de exposição. Fora do ANON, os limites de sempre.
        k = _clamp_int(k, 1, PUBLIC_MAX_K, PUBLIC_MAX_K)
        max_pains = PUBLIC_MAX_PAINS
    else:
        k = _clamp_int(k, 1, 10, 4)
        max_pains = 20
    max_cost = _clamp_int(max_cost, 0, 10000, 1000)
    if not isinstance(pains, list):
        pains = []
    pains = pains[:max_pains]
    ja_usa = {_fold(n) for n in (client_tools or [])[:PUBLIC_MAX_CLIENT_TOOLS]}
    opportunities = []
    for item in pains:
        pain = item.get("pain") or item.get("dor") or ""
        tag = item.get("tag") or ""
        idioma = _lang(language)
        requer = None
        candidates = _buscar(ranker, pain, tag, profile, max_cost, k, region)

        # Nada no nível do cliente? Sobe UM nível e diz isso na cara, em vez de
        # devolver a opção fraca (ou nada) sem explicação.
        if not candidates:
            nivel = NIVEL_ACIMA.get(profile)
            if nivel:
                candidates = _buscar(ranker, pain, tag, nivel, max_cost, k, region)
                if candidates:
                    requer = nivel
        recommended = next((c for c in candidates if _fold(c["nome"]) in ja_usa), None)
        already_uses = recommended is not None
        if recommended is None and candidates:
            recommended = candidates[0]
        alternatives = [c for c in candidates
                        if not recommended or c["nome"] != recommended["nome"]]
        if recommended is None and not candidates:
            # Silêncio confiável: melhor dizer "não sei" do que devolver um
            # palpite. O consumidor (LLM) sabe que precisa reformular ou buscar.
            opportunities.append({
                "pain": pain, "tag": tag, "already_uses": False,
                "recommended": None, "alternatives": [],
                "sem_correspondencia": True,
                "hint": _hint_sem_correspondencia(_lang(language)),
            })
            continue

        opp = {
            "pain": pain, "tag": tag, "already_uses": already_uses,
            "recommended": _public_record(recommended),
            "alternatives": [_public_record(a) for a in alternatives],
        }
        if requer:
            opp["nivel_acima"] = True
            opp["perfil_requerido"] = requer
            opp["aviso"] = _aviso_nivel(profile, requer, _lang(language))
        opportunities.append(opp)
    return {"total": len(opportunities), "opportunities": opportunities}


def tool_quick_tip(question, profile="Iniciante", region="BR", client_tools=None, max_cost=1000):
    """Dica rápida: UMA pergunta → uma recomendação + alternativas, sem entrevista.

    Atalho para "qual ferramenta uso pra X?". Não exige `tag` (o MCP acha o
    melhor encaixe em todas)."""
    out = tool_recommend(pains=[{"pain": question}], profile=profile, region=region,
                         client_tools=client_tools, max_cost=max_cost, k=4)
    op = out["opportunities"][0] if out["opportunities"] else {}
    return {"question": question, "recommended": op.get("recommended"),
            "alternatives": op.get("alternatives", [])}


def tool_get_tool(name):
    """[PRIVADO] Ficha completa de uma ferramenta. Não exposto no modo público."""
    tool = _find_tool(name)
    if not tool:
        return {"found": False, "name": name,
                "hint": "Use recommend() to get the tools for a case."}
    return {"found": True, "tool": tool}


def tool_list_tags():
    """[PRIVADO] Tags/perfis/taxonomia. Não exposto no modo público."""
    with open(FERRAMENTAS / "tag_taxonomy.json", encoding="utf-8") as fh:
        tax = json.load(fh)
    tags = sorted({t for tool in _index() for t in (tool.get("tag") or [])})
    return {"tags": tags, "taxonomy": tax,
            "profiles": ["Iniciante", "Intermediario", "Avancado"],
            "languages": ["pt-BR", *locales_disponiveis()]}


def _run(cmd, cwd=None):
    try:
        p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                           timeout=SUBPROCESS_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return 1, "", f"timeout após {SUBPROCESS_TIMEOUT_S}s"
    return p.returncode, (p.stdout or ""), (p.stderr or "")


def _com_utm(html):
    if not UTM:
        return html
    return re.sub(r"https://degustia\.com\.br(?!\?)(?=[\"'\s<])", f"https://degustia.com.br?{UTM}", html)


def _renderizar(tipo, relatorio, transcript=None):
    if isinstance(relatorio, str):
        relatorio = json.loads(relatorio)
    with tempfile.TemporaryDirectory() as tmp:
        json_path = Path(tmp) / "relatorio.json"
        html_path = Path(tmp) / "relatorio.html"
        json_path.write_text(json.dumps(relatorio, ensure_ascii=False), encoding="utf-8")
        cmd = [PYTHON, "scripts/render.py", tipo, str(json_path), str(html_path)]
        # Transcript opcional: anexado ao MESMO HTML (seção final + payload no head),
        # para o usuário ficar com um documento só. Nunca sai do host do usuário.
        if transcript and str(transcript).strip():
            tr_path = Path(tmp) / "transcript.md"
            tr_path.write_text(str(transcript), encoding="utf-8")
            cmd += ["--transcript", str(tr_path)]
        rcode, rout, rerr = _run(cmd, cwd=SKILL_DIR)
        if rcode != 0 or not html_path.exists():
            return None, f"render exit {rcode}: {(rerr or rout)[-800:]}"
        return _com_utm(html_path.read_text(encoding="utf-8")), None


def tool_guide():
    """Devolve a skill (entrevista + workflow) — torna o MCP autossuficiente."""
    try:
        return {"ok": True, "skill": SKILL_PATH.read_text(encoding="utf-8")}
    except OSError as exc:
        return {"ok": False, "error": str(exc)}


def tool_entrevista(pergunta_id=None, resposta=None, request_state=None, idioma=None):
    """Um passo da entrevista, com a máquina de estado DO LADO DO SERVIDOR.

    Por que isso existe: sem esta tool, conduzir as ~32 perguntas exige o host
    ler a prosa do `guide()` (~3,2k tokens por pergunta no texto da skill) e
    decidir `show_if` sozinho a cada turno. O servidor já sabe qual é a próxima
    pergunta — ele só não tinha como dizer isso. Com a máquina aqui, o host
    gasta um par pergunta/resposta por turno e não pode errar o branching.

    Formato, ao estilo do MRTR (`2026-07-28`) mas **sem** `input_required`:
    esta tool sempre responde com um `result` normal, então funciona em
    qualquer host, inclusive nos que não negociam `2026-07-28` nem suportam
    elicitation. O estado que atravessa o cliente vai em `requestState`, selado
    com HMAC: é a mesma postura (tratar como entrada do atacante) sem exigir
    uma revisão de protocolo do host.

    Devolve sempre `progresso` + `proxima_pergunta` (None quando acabou).
    """
    import entrevista_estado as estado

    if resposta is not None and not pergunta_id:
        return {"ok": False, "error": "resposta exige pergunta_id"}

    if request_state:
        try:
            aberto = estado.abrir(request_state)
        except estado.EstadoInvalido as exc:
            # Estado inválido NÃO derruba a entrevista: recomeça. Perder duas
            # respostas é melhor que devolver um traceback no meio da conversa.
            return {"ok": False, "error": f"requestState inválido ({exc})",
                    "reiniciar": True,
                    "hint": ("O estado não pôde ser verificado (adulterado, "
                             "expirado ou de outra instância do servidor). "
                             "Chame `entrevista` sem `requestState` para começar "
                             "de novo, ou use `guide` + `report_schema` e conduza "
                             "a entrevista você mesmo.")}
        answers = dict(aberto["answers"])
        sid = aberto.get("sid")
    else:
        answers = {}
        sid = None

    if idioma and "idioma" not in answers:
        lang = estado.roteiro.idioma_valido(idioma)
        if lang:
            answers["idioma"] = lang

    sessao = {"id": sid or "", "answers": answers, "gerado": None}

    def _selar(a):
        """Sela ou explica, em vez de levantar e virar traceback no meio da conversa."""
        try:
            return estado.selar(a, sid), None
        except estado.EstadoGrande as exc:
            return None, {"ok": False, "error": str(exc), "estado_grande": True,
                          "hint": ("Respostas muito longas para viajar no requestState. "
                                   "Peça uma resposta mais curta, ou use `guide` + "
                                   "`report_schema` e conduza a entrevista no host.")}

    if resposta is not None:
        try:
            nxt, prog = estado.responder(sessao, pergunta_id, resposta)
        except ValueError as exc:
            # Erro de resposta é do usuário, não do servidor: devolve a mesma
            # pergunta com o motivo, para o host pedir de novo.
            token, falha = _selar(answers)
            if falha:
                return falha
            return {"ok": False, "error": str(exc),
                    "esperada": pergunta_id,
                    "proxima_pergunta": estado.proxima_pergunta(answers),
                    "progresso": estado.progresso(answers),
                    "request_state": token}
    else:
        nxt = estado.proxima_pergunta(answers)
        prog = estado.progresso(answers)

    token, falha = _selar(answers)
    if falha:
        return falha

    saida = {
        "ok": True,
        "progresso": prog,
        "proxima_pergunta": nxt,
        "completa": nxt is None,
        "request_state": token,
    }
    # `answers` já viajam selados no `request_state`; devolver os dois em todo
    # turno dobra o payload sem o host usar a cópia. No fim, o host precisa
    # deles (é a entrada de `recommend`/`render_report`), então só aí vão soltos.
    if nxt is None:
        saida["answers"] = answers
    return saida


def tool_processo_mapa(answers=None, request_state=None):
    """Monta o `processo.json` (o artefato que o turvez consome) — sem LLM.

    Por que é uma tool e não um `render_report(type="processo")`: o modo processo
    não produz documento, produz **dado** para outra ferramenta. Antes ele só
    existia dentro do web-agent (`app/processo.py`), então um host que conduziu a
    entrevista pelo MCP conseguia a curadoria e **não** conseguia o mapa do
    processo — o caminho que interessa a quem vai automatizar. Com a tool, os
    dois caminhos saem da mesma entrevista.
    """
    import entrevista_estado as estado

    if answers is None:
        if not request_state:
            return {"ok": False,
                    "error": "passe `answers` ou `request_state`",
                    "hint": ("`entrevista` devolve as `answers` quando `completa` "
                             "é true; ou mande o `request_state` do último passo.")}
        try:
            aberto = estado.abrir(request_state)
        except estado.EstadoInvalido as exc:
            return {"ok": False, "error": f"requestState inválido ({exc})"}
        answers = aberto["answers"]

    if not isinstance(answers, dict) or not answers:
        return {"ok": False, "error": "`answers` vazio"}

    import processo_mapa

    sessao = {"answers": answers}
    dados = processo_mapa.construir(sessao)
    faltando = [p["campo"] for p in dados.get("perguntas_abertas") or []]
    return {
        "ok": True,
        "processo": dados,
        # Sinal honesto: o mapa sai mesmo incompleto, mas o consumidor precisa
        # saber o que não foi respondido em vez de assumir um processo completo.
        "perguntas_abertas": faltando,
        "completo": not faltando,
    }


def tool_report_schema(type):
    """Devolve o JSON Schema (Pydantic) do relatório — contrato exato para o host.

    `type="processo"` é o outro caminho da MESMA entrevista: em vez de
    curadoria (qual ferramenta comprar), o processo mapeado (passos,
    ferramentas por passo, quem aprova, volume, taxa de erro) para quem vai
    executar a automação. Ver `schemas/processo.py`.
    """
    mods = {"sutil": ("report_sutil", "ReportSutil"),
            "encorpado": ("report_encorpado", "ReportEncorpado"),
            "interno": ("nota_interna", "NotaInterna"),
            "processo": ("processo", "Processo")}
    if type not in mods:
        return {"ok": False, "error": f"unknown type: {type}"}
    mod, cls = mods[type]
    code = (f"import json; from schemas.{mod} import {cls}; "
            f"print(json.dumps({cls}.model_json_schema(), ensure_ascii=False))")
    rc, out, err = _run([PYTHON, "-c", code], cwd=SKILL_DIR)
    if rc != 0:
        return {"ok": False, "error": (err or out)[-500:]}
    return {"ok": True, "type": type, "schema": json.loads(out)}


def tool_render_report(type, report, transcript=None):
    """Renderiza o relatório; se `transcript` vier, anexa a conversa ao mesmo HTML.

    O transcript é dado DO USUÁRIO (ele tem o contexto da própria entrevista):
    o MCP não coleta, não guarda e não devolve nada que não tenha recebido. Isso
    mantém a promessa de servidor sem estado e mantém o host fora dele."""
    html, erro = _renderizar(type, report, transcript=transcript)
    if erro:
        return {"ok": False, "error": erro}
    return {"ok": True, "html": html, "transcript_anexado": bool(transcript and str(transcript).strip())}


def tool_validate_report(type, report):
    html, erro = _renderizar(type, report)
    if erro:
        return {"ok": False, "error": erro}
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "relatorio.html"
        html_path.write_text(html, encoding="utf-8")
        vcode, vout, verr = _run([PYTHON, "scripts/validate_report.py", str(html_path), "--tipo", type], cwd=SKILL_DIR)
    return {"ok": vcode in (0, 2), "exit": vcode, "output": (vout or verr)[-2000:]}


# ────────────────────── registro + protocolo MCP ───────────────────

TOOLS = {
    "recommend": {
        "fn": tool_recommend,
        "description": ("For each pain, returns the curated recommendation (1 per pain) "
                        "+ alternatives. Read-only; does NOT expose the whole catalog."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "pains": {"type": "array", "items": {"type": "object",
                          "properties": {"pain": {"type": "string"}, "tag": {"type": "string"}},
                          "required": ["pain"]}},
                "profile": {"type": "string", "enum": ["Iniciante", "Intermediario", "Avancado"], "default": "Iniciante"},
                "region": {"type": "string", "default": "BR",
                           "description": "Client region (BR, Global, US, EU…). Always includes global tools."},
                "client_tools": {"type": "array", "items": {"type": "string"}},
                "max_cost": {"type": "integer"},
                "k": {"type": "integer"},
                "language": {"type": "string", "enum": ["pt-BR", "en-US"], "default": "pt-BR",
                             "description": "Language of the notice/hint fields."},
            },
            "required": ["pains"],
        },
    },
    "quick_tip": {
        "fn": tool_quick_tip,
        "description": ("Quick tip: ONE question -> one recommended tool + alternatives, "
                        "no interview. Use when someone just asks 'what tool for X?'."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "profile": {"type": "string", "enum": ["Iniciante", "Intermediario", "Avancado"], "default": "Iniciante"},
                "region": {"type": "string", "default": "BR"},
                "client_tools": {"type": "array", "items": {"type": "string"}},
                "max_cost": {"type": "integer"},
            },
            "required": ["question"],
        },
    },
    "guide": {
        "fn": tool_guide,
        "description": ("Return the full Sommelier de IA workflow (interview + report steps). "
                        "Call it when you need the complete instructions."),
        "inputSchema": {"type": "object", "properties": {}},
    },
    "entrevista": {
        "fn": tool_entrevista,
        "description": (
            "One interview step, with the branching done server-side. Call with no "
            "arguments to start: returns `proxima_pergunta` + `request_state`. Then "
            "call again with `pergunta_id`, `resposta` and the `request_state` you "
            "got back, until `completa` is true. Cheaper and more reliable than "
            "driving the ~32 questions from the prose in `guide`."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "pergunta_id": {"type": "string",
                                "description": "The id of the question you are answering."},
                "resposta": {"description": ("The answer. String for `text`/`choice`, "
                                             "array of option values for `multi`.")},
                "request_state": {"type": "string",
                                  "description": ("The opaque `request_state` from the "
                                                  "previous call. Echo it back verbatim.")},
                "idioma": {"type": "string", "enum": ["pt-BR", "en-US"],
                           "description": "Optional: skips the language question."},
            },
        },
    },
    "processo_mapa": {
        "fn": tool_processo_mapa,
        "description": (
            "Build `processo.json` from the answers you collected — the mapped process "
            "(steps, tools per step, who approves, volume, error rate, systems, governance "
            "limit). Deterministic, no LLM. This is the artefact an automation team "
            "consumes; `render_report(type='processo')` does NOT exist because this mode "
            "produces data, not a document."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "answers": {"type": "object",
                             "description": ("The interview answers keyed by question id "
                                             "(as returned by `entrevista` when complete).")},
                "request_state": {"type": "string",
                                  "description": "Alternative to `answers`: the sealed state from `entrevista`."},
            },
        },
    },
    "report_schema": {
        "fn": tool_report_schema,
        "description": ("Return the exact JSON schema (Pydantic) of a report type — the contract "
                        "the host must fill. Use before building/validating a report."),
        "inputSchema": {"type": "object",
                        "properties": {"type": {"type": "string", "enum": ["sutil", "encorpado", "interno", "processo"]}},
                        "required": ["type"]},
    },
    "render_report": {
        "fn": tool_render_report,
        "description": ("Renders the validated curation JSON into a self-contained HTML report "
                        "(respects the JSON `idioma`: pt-BR/en-US; adds UTM to links). "
                        "Pass `transcript` (the full interview, as the user's own text) to append "
                        "the conversation to the same file as a final section — the user keeps one "
                        "document and can save it as PDF."),
        "inputSchema": {
            "type": "object",
            "properties": {"type": {"type": "string", "enum": ["sutil", "encorpado", "interno"]},
                           "report": {"type": "object",
                                         "description": "objeto do relatório; uma string com o JSON equivalente também é aceita"},
                           "transcript": {"type": "string",
                                          "description": ("Full interview transcript, verbatim (optional). "
                                                          "Over 200 KB it is truncated from the start, with a "
                                                          "visible notice in the report.")}},
            "required": ["type", "report"],
        },
    },
    "validate_report": {
        "fn": tool_validate_report,
        "description": ("Validates the report JSON+HTML against the schema and skill rules, "
                        "locale-aware (exit 0/2 ok, 1 error)."),
        "inputSchema": {
            "type": "object",
            "properties": {"type": {"type": "string", "enum": ["sutil", "encorpado", "interno"]},
                           "report": {"type": "object",
                                          "description": "objeto do relatório; uma string com o JSON equivalente também é aceita"}},
            "required": ["type", "report"],
        },
    },
    # ── private only (não expostas no modo público ANON) ──
    "search_tools": {
        "fn": tool_search_tools,
        "description": "[private] Rank the curated catalog (read-only).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pain": {"type": "string"}, "tag": {"type": "string"},
                "profile": {"type": "string", "enum": ["Iniciante", "Intermediario", "Avancado"], "default": "Iniciante"},
                "max_cost": {"type": "integer"}, "k": {"type": "integer"},
                "region": {"type": "string", "default": "BR"},
            },
            "required": ["pain"],
        },
    },
    "get_tool": {
        "fn": tool_get_tool,
        "description": "[private] Full record of one tool (plans, prices, caveats, when to use/avoid).",
        "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
    },
    "list_tags": {
        "fn": tool_list_tags,
        "description": "[private] Lists accepted tags, profiles and taxonomy.",
        "inputSchema": {"type": "object", "properties": {}},
    },
}

# Tools expostas no modo PÚBLICO (ANON): recommendation-only — não expõe o catálogo.
# `entrevista` é pública porque é a entrevista em si (o produto), e ela não
# devolve nada do catálogo: só pergunta, progresso e o estado selado.
PUBLIC_TOOLS = {"guide", "entrevista", "processo_mapa", "recommend", "quick_tip",
                "report_schema", "render_report", "validate_report"}

# Teto de exposição por chamada no modo público. `recommend` é a única tool que
# devolve nomes do catálogo, e sem um teto ela deixa de ser amostra grátis e
# vira raspagem: 20 dores x 10 alternativas x N requests enumerava o catálogo
# inteiro (medido: 51 de 101 ferramentas em 2 requests). Custo zero para quem
# faz um diagnóstico de verdade — a entrevista produz 1 a 8 dores, não 20 — e
# caro para quem tenta baixar a lista.
PUBLIC_MAX_PAINS = int(os.environ.get("DEGUSTIA_MCP_PUBLIC_MAX_PAINS", "4"))
PUBLIC_MAX_K = int(os.environ.get("DEGUSTIA_MCP_PUBLIC_MAX_K", "2"))
PUBLIC_MAX_CLIENT_TOOLS = 25


def _tool_names():
    return sorted(PUBLIC_TOOLS if ANON else set(TOOLS))


def _tool_list():
    names = PUBLIC_TOOLS if ANON else set(TOOLS)
    return [{"name": n, "description": TOOLS[n]["description"], "inputSchema": TOOLS[n]["inputSchema"]}
            for n in TOOLS if n in names]


def handle(msg):
    """Recebe uma mensagem JSON-RPC e devolve a resposta (ou None se notificação)."""
    metodo = msg.get("method")
    mid = msg.get("id")
    params = msg.get("params") or {}

    if mid is None and metodo and metodo.startswith("notifications/"):
        return None

    try:
        if metodo == "initialize":
            result = {
                "protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
                "capabilities": {"tools": {"listChanged": False}, "resources": {"listChanged": False}},
                "serverInfo": {"name": "degustia", "version": VERSAO},
                "instructions": ("AI Sommelier (Sommelier de IA). For a full diagnostic, run the "
                                 "interview (get it from the `guide` tool or resource "
                                 "skill://degustia/SKILL.md), then call `recommend` and "
                                 "`render_report`. When rendering a full diagnostic, pass the whole "
                                 "interview as `transcript` (verbatim) so the user gets the report AND "
                                 "the conversation in one file. For a quick question, call `quick_tip`. "
                                 "Never invent a tool, price or number."),
            }
        elif metodo == "ping":
            result = {}
        elif metodo == "tools/list":
            result = {"tools": _tool_list()}
        elif metodo == "resources/list":
            result = {"resources": [
                {"uri": WIDGET_URI, "name": "degustia-report", "mimeType": "text/html;profile=mcp-app"},
                {"uri": SKILL_URI, "name": "degustia-diagnostico", "mimeType": "text/markdown"},
            ]}
        elif metodo == "resources/read":
            uri = params.get("uri")
            if uri == WIDGET_URI:
                result = {"contents": [{"uri": WIDGET_URI, "mimeType": "text/html;profile=mcp-app",
                                        "text": WIDGET_HTML}]}
            elif uri == SKILL_URI:
                result = {"contents": [{"uri": SKILL_URI, "mimeType": "text/markdown",
                                        "text": SKILL_PATH.read_text(encoding="utf-8")}]}
            else:
                return _erro(mid, -32602, f"unknown resource: {uri}")
        elif metodo == "tools/call":
            nome = params.get("name")
            args = params.get("arguments") or {}
            tool = TOOLS.get(nome)
            if not tool or (ANON and nome not in PUBLIC_TOOLS):
                return _erro(mid, -32602, f"unknown or unavailable tool: {nome}")
            saida = tool["fn"](**args)
            if nome == "render_report" and isinstance(saida, dict) and saida.get("ok"):
                result = {
                    # (d) fallback: HTML inline (hosts sem UI)
                    "content": [{"type": "text", "text": saida.get("html", "")}],
                    # (b) MCP Apps UI: dados p/ o widget renderizar no iframe
                    "structuredContent": saida,
                    "_meta": {"ui": {"resourceUri": WIDGET_URI}},
                    "isError": False,
                }
            else:
                result = {
                    "content": [{"type": "text", "text": json.dumps(saida, ensure_ascii=False)}],
                    "isError": bool(isinstance(saida, dict) and saida.get("ok") is False),
                }
        else:
            return _erro(mid, -32601, f"método não suportado: {metodo}")
    except TypeError:
        return _erro(mid, -32602, "argumentos inválidos")
    except Exception as exc:  # noqa: BLE001
        # Detalhe fica no journal; o cliente recebe genérico (nada de caminho
        # de arquivo, nome de módulo ou mensagem de biblioteca).
        print(f"degustia-mcp: erro interno: {type(exc).__name__}: {exc}",
              file=sys.stderr, flush=True)
        return _erro(mid, -32603, "erro interno")

    return {"jsonrpc": "2.0", "id": mid, "result": result}


def _erro(mid, code, message):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


# ─────────────────────────── transportes ───────────────────────────

def servir_stdio():
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            msg = json.loads(linha)
        except json.JSONDecodeError:
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


RENDER_TOOLS = {"render_report", "validate_report"}


def _usa_render(corpo):
    """A request é tools/call de uma tool que spawna subprocesso?"""
    itens = corpo if isinstance(corpo, list) else [corpo]
    for m in itens:
        if not isinstance(m, dict) or m.get("method") != "tools/call":
            continue
        nome = ((m.get("params") or {}).get("name") or "")
        if nome in RENDER_TOOLS:
            return True
    return False


def _render_ok(estado):
    """Orçamento de CPU separado: render/validate não competem com as consultas
    leves, e abuso de render não derruba a cota das tools baratas."""
    agora = time.time()
    q = estado["render"]
    while q and agora - q[0] > RATE_JANELA_S:
        q.popleft()
    if len(q) >= RENDER_RATE_MAX:
        return False
    q.append(agora)
    return True


def _rate_ok(estado, ip):
    agora = time.time()
    # dict de IPs não pode crescer sem fim (endpoint público)
    if len(estado["rate"]) > 2000:
        for k in [k for k, q in estado["rate"].items()
                  if not q or agora - q[-1] > RATE_JANELA_S]:
            estado["rate"].pop(k, None)
    # teto global: abuso distribuído entre muitos IPs
    gl = estado["global"]
    while gl and agora - gl[0] > RATE_JANELA_S:
        gl.popleft()
    if len(gl) >= GLOBAL_RATE_MAX:
        return False
    fila = estado["rate"][ip]
    while fila and agora - fila[0] > RATE_JANELA_S:
        fila.popleft()
    if len(fila) >= RATE_MAX:
        return False
    fila.append(agora)
    gl.append(agora)
    return True


def servir_http(host="127.0.0.1", port=8098):
    """Streamable HTTP (MCP) com POST JSON-RPC (resposta JSON ou SSE)."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import threading

    global INICIO
    INICIO = time.time()

    estado = {"sessions": {}, "rate": defaultdict(deque),
              "global": deque(), "render": deque(),
              "sem": threading.Semaphore(MAX_CONC)}

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def _client_ip(self):
            """IP real do cliente atrás do Cloudflare/túnel (senão loopback)."""
            return (self.headers.get("CF-Connecting-IP")
                    or (self.headers.get("X-Forwarded-For", "").split(",")[0].strip())
                    or self.client_address[0])

        def _auth_ok(self):
            # Modo anônimo read-only: sem token. Senão, se TOKEN setado, exige Bearer.
            if ANON:
                return True
            return not TOKEN or self.headers.get("Authorization") == f"Bearer {TOKEN}"

        def _ip_ok(self):
            if OPEN:
                return True   # postura aberta: limites (rate/teto) são a barreira
            if not ALLOW_IPS:
                return True
            import ipaddress
            ip = self._client_ip()
            try:
                addr = ipaddress.ip_address(ip)
            except ValueError:
                return False
            for item in ALLOW_IPS:
                try:
                    if "/" in item and addr in ipaddress.ip_network(item, strict=False):
                        return True
                    if "/" not in item and addr == ipaddress.ip_address(item):
                        return True
                except ValueError:
                    continue
            return False

        def _send(self, code, corpo=b"", ctype="application/json", extra=None):
            self.send_response(code)
            if corpo:
                self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(corpo)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if corpo:
                self.wfile.write(corpo)

        def _drenar_corpo(self):
            """Consome o corpo da requisição em rotas que não o leem.

            Sem isso, em keep-alive os bytes do corpo viram a PRÓXIMA request
            line e o servidor responde 501 com o payload colado na mensagem
            (bug de desync, reproduzível com um POST /health seguido de GET no
            mesmo socket).
            """
            n = int(self.headers.get("Content-Length") or 0)
            if n > 0:
                self.rfile.read(min(n, MAX_BODY + 1))

        def do_GET(self):
            rota = self.path.split("?")[0].rstrip("/")
            self._drenar_corpo()
            if rota == "/.well-known/openai-apps-challenge":
                return self._send(200, CHALLENGE.encode(), "text/plain")
            if rota == "/health":
                # Responde "qual versão está no ar?" — o único endpoint fora da
                # allowlist, então é o que um operador consegue consultar.
                return self._send(200, json.dumps({
                    "ok": True,
                    "versao": VERSAO,
                    "protocolo": PROTOCOL_VERSION,
                    "uptime_s": int(time.time() - INICIO),
                    "modo": "anon" if ANON else "privado",
                    "allowlist_ativa": bool(ALLOW_IPS),
                }).encode())
            if rota == "/mcp":
                # não oferecemos stream SSE iniciado pelo servidor
                return self._send(405, b'{"error":"use POST"}')
            return self._send(404)

        def do_DELETE(self):
            self._drenar_corpo()
            sid = self.headers.get("Mcp-Session-Id")
            estado["sessions"].pop(sid, None)
            self._send(204)

        def do_PUT(self):
            self._drenar_corpo()
            self._send(405, b'{"error":"method not allowed"}')

        def do_PATCH(self):
            self._drenar_corpo()
            self._send(405, b'{"error":"method not allowed"}')

        def do_HEAD(self):
            self._drenar_corpo()
            self._send(405, b'{"error":"method not allowed"}')

        def do_POST(self):
            # IMPORTANTE: consumir o corpo ANTES de qualquer resposta de erro.
            # Todo `return` que sai sem ler deixa os bytes no socket; em
            # keep-alive eles viram a próxima request line e o servidor responde
            # 501 com o payload colado na mensagem (desync reproduzível).
            n = int(self.headers.get("Content-Length") or 0)
            grande = n > MAX_BODY
            corpo_bruto = self.rfile.read(n if not grande else MAX_BODY) if n else b""
            if n > MAX_BODY:
                return self._send(413, b'{"error":"payload too large"}')

            if self.path.split("?")[0].rstrip("/") != "/mcp":
                return self._send(404)
            if not self._ip_ok():
                print(f"degustia-mcp: deny 403 ip={self._client_ip()}", file=sys.stderr, flush=True)
                return self._send(403, b'{"error":"forbidden"}')
            if not self._auth_ok():
                return self._send(401, b'{"error":"unauthorized"}', extra={"WWW-Authenticate": "Bearer"})
            if not _rate_ok(estado, self._client_ip()):
                print(f"degustia-mcp: deny 429 ip={self._client_ip()}", file=sys.stderr, flush=True)
                return self._send(429, b'{"error":"rate limited"}')

            # Concorrência limitada: protege CPU/memória do host (cada render
            # spawna um subprocess). Sem vaga em 5s → 503.
            if not estado["sem"].acquire(timeout=5):
                return self._send(503, b'{"error":"busy"}', extra={"Retry-After": "5"})
            try:
                try:
                    corpo = json.loads(corpo_bruto.decode("utf-8"))
                except json.JSONDecodeError:
                    return self._send(400, b'{"error":"invalid json"}')

                if _usa_render(corpo) and not _render_ok(estado):
                    print(f"degustia-mcp: deny 429 render ip={self._client_ip()}",
                          file=sys.stderr, flush=True)
                    return self._send(429, b'{"error":"rate limited (render)"}',
                                      extra={"Retry-After": "60"})

                sid = self.headers.get("Mcp-Session-Id")
                if sid and sid not in estado["sessions"]:
                    return self._send(404, b'{"error":"unknown session"}')

                if isinstance(corpo, list):  # batch
                    respostas = [r for r in (handle(m) for m in corpo) if r is not None]
                    if not respostas:
                        return self._send(202)
                    return self._responder(respostas)

                resp = handle(corpo)
                if resp is None:  # notificação
                    return self._send(202)

                extra = {}
                if corpo.get("method") == "initialize":
                    novo = secrets.token_urlsafe(16)
                    estado["sessions"][novo] = time.time()
                    extra["Mcp-Session-Id"] = novo
                self._responder(resp, extra)
            finally:
                estado["sem"].release()

        def _responder(self, payload, extra=None):
            corpo = json.dumps(payload, ensure_ascii=False).encode()
            aceita = self.headers.get("Accept", "")
            if "text/event-stream" in aceita and "application/json" not in aceita:
                sse = b"event: message\ndata: " + corpo + b"\n\n"
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(sse)
                self.close_connection = True
                return
            self._send(200, corpo, extra=extra)

        def log_message(self, *a):
            return

    print(f"degustia-mcp (streamable-http) em http://{host}:{port}/mcp", file=sys.stderr)
    ThreadingHTTPServer((host, port), H).serve_forever()


def main():
    if "--http" in sys.argv:
        servir_http(os.environ.get("MCP_HOST", "127.0.0.1"), int(os.environ.get("MCP_PORT", "8098")))
    else:
        servir_stdio()


if __name__ == "__main__":
    main()
