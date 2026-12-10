#!/usr/bin/env python3
"""
Audit tool catalog: URL liveness, tags, fields, stale entries, classification drift.

Usage:
    python3 scripts/audit-catalogo.py              # full audit
    python3 scripts/audit-catalogo.py --quick       # skip HTTP checks (parse only)
    python3 scripts/audit-catalogo.py --json        # JSON output (machine-readable)

Run every ~3 months. Does NOT modify files — only reports.
Exit code: 0 if no dead URLs, 1 if dead URLs found.
"""

import re
import sys
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import requests

SKILL_DIR = Path(__file__).resolve().parent.parent
FERRAMENTAS_DIR = SKILL_DIR / "references" / "ferramentas"

TIMEOUT = 10
USER_AGENT = "Mozilla/5.0 (compatible; DegustiaCatalogAudit/1.0)"
NOW = date.today()
DEEP_BUDGET = 10

LEVEL_META = {
    "nivel-1.md": {"nivel": 1, "nome": "Teste em 5 min"},
    "nivel-2.md": {"nivel": 2, "nome": "Configure e use"},
    "nivel-3.md": {"nivel": 3, "nome": "Automatize fluxos"},
    "nivel-4.md": {"nivel": 4, "nome": "Adote um agente de equipe"},
    "nivel-5.md": {"nivel": 5, "nome": "Host próprio"},
    "experimental.md": {"nivel": 0, "nome": "🔬 Fronteira (experimental)"},
}

TAGS_VALIDAS = {
    "IA", "Pensamento", "Automação", "Agente", "Orquestrador", "Dev",
    "Base", "Wiki", "Formulário", "Agenda", "Atendimento", "CMS",
    "Site", "E-commerce", "Pagamento", "Browser",
    "Gateway", "SEO", "Design", "Social", "Analytics", "Marketing",
    "Sales", "Transcrição", "Vídeo",
}

# Which tags are expected at which levels (heuristic, not strict rule)
SUGESTAO_CAMADA_POR_TAG = {
    "Agente": (4, 5),
    "Orquestrador": (3, 4, 5),
    "Dev": (4, 5),
    "Gateway": (4, 5),
    "Automação": (2, 3, 5),
    "Transcrição": (0, 1, 2),
    "Vídeo": (1,),
    "Agenda": (1, 2, 5),
    "Formulário": (1,),
    "Wiki": (1, 2),
    "Base": (1, 2),
    "IA": (1, 2, 4),
    "Pensamento": (0, 1, 2),
    "SEO": (1, 2),
    "Design": (1, 2),
    "Social": (1, 2),
    "Analytics": (2,),
    "Marketing": (2, 3),
    "Sales": (2, 3),
    "Atendimento": (1, 3),
    "CMS": (2, 3),
    "Site": (1, 2),
    "E-commerce": (2,),
    "Pagamento": (2,),
    "Browser": (4,),
}


# ── Parsing ──────────────────────────────────────────────────


def extrair_urls(texto: str) -> list[dict]:
    urls = []
    padroes = [
        (r"Web:\s*((?:https?://)?[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:\/[^\s)\],]*)?)", "web"),
        (r"GitHub:\s*(github\.com/[^\s)\],]+)", "github"),
        (r"Cloud:\s*((?:https?://)?[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:\/[^\s)\],]*)?)", "cloud"),
    ]
    for pattern, tipo in padroes:
        for match in re.finditer(pattern, texto, re.IGNORECASE):
            raw = match.group(1).rstrip(".,;)")
            if not raw.startswith("http"):
                raw = "https://" + raw
            urls.append({"url": raw, "tipo": tipo})
    vistos = set()
    unicos = []
    for u in urls:
        if u["url"] not in vistos:
            vistos.add(u["url"])
            unicos.append(u)
    return unicos


def extrair_precos(texto: str) -> list[str]:
    precos = []
    for match in re.finditer(r"Planos:\s*([^)]+?)(?:\)|$)", texto, re.IGNORECASE):
        precos.append(match.group(1).strip())
    for match in re.finditer(r"\(Planos?:\s*([^)]+?)\)", texto, re.IGNORECASE):
        precos.append(match.group(1).strip())
    return list(set(precos))


def extrair_campos(bloco: str) -> dict:
    """Extract structured fields from a tool entry block."""
    campos = {}
    for nome in ("O que faz", "Quando usar", "Diferencial", "Quando evitar", "Integrações"):
        m = re.search(rf"\*\*{nome}:\*\*\s*(.+?)(?=\n\*\*[A-Z]|\n  \(|\Z)", bloco, re.DOTALL)
        if m:
            campos[nome] = m.group(1).strip()
    return campos


def extrair_ferramentas(arquivo: Path) -> list[dict]:
    texto = arquivo.read_text(encoding="utf-8")
    ferramentas = []

    blocos = re.split(r"\n(?=- \*\*)", texto)
    for bloco in blocos:
        if not bloco.strip().startswith("- **["):
            continue

        tag_match = re.search(r"- \*\*\[([^\]]+)\]\s*([^*]+)\*\*", bloco)
        if not tag_match:
            continue

        tags_raw = tag_match.group(1)
        nome = tag_match.group(2).strip()

        desc_match = re.search(r"\*\*\*?\s*—\s*(.+?)(?:\n|$)", bloco)
        descricao = desc_match.group(1).strip() if desc_match else ""

        tem_frontier = "🔬" in bloco[:max(bloco.find("- **["), 0)]
        tags = [t.strip() for t in tags_raw.replace("/", ",").split(",") if t.strip()]

        campos = extrair_campos(bloco)

        ferramentas.append({
            "nome": nome,
            "tags": tags,
            "descricao": descricao,
            "campos": campos,
            "fronteira": tem_frontier or "Fronteira" in arquivo.name,
            "urls": extrair_urls(bloco),
            "precos": extrair_precos(bloco),
        })

    return ferramentas


# ── URL Checking ─────────────────────────────────────────────


def _request(method: str, url: str) -> requests.Response | None:
    try:
        return requests.request(
            method, url,
            timeout=TIMEOUT,
            headers={"User-Agent": USER_AGENT},
            allow_redirects=True,
        )
    except Exception:
        return None


SIGNIN_REDIRECTS = re.compile(
    r"(signin|login|auth|accounts\.google\.com)", re.IGNORECASE
)


def _redirect_trivial(url_original: str, redirect_url: str) -> bool:
    if SIGNIN_REDIRECTS.search(redirect_url):
        return True
    try:
        o = urlparse(url_original)
        r = urlparse(redirect_url)
        if o.hostname and r.hostname:
            if r.hostname == f"www.{o.hostname}":
                return True
            if r.hostname == o.hostname and re.match(r"^/\w{2}(-\w{2})?/", r.path or ""):
                return True
    except Exception:
        pass
    return False


def _is_cloudflare(resp: requests.Response) -> bool:
    """Heuristic: CloudFlare challenge pages return small HTML + specific headers."""
    ct = resp.headers.get("content-type", "")
    if "html" in ct and resp.status_code == 403:
        body = resp.content[:200].lower()
        if b"cloudflare" in body or b"cf-ray" in body:
            return True
        if resp.headers.get("server", "").lower().startswith("cloudflare"):
            return True
    return False


def checar_url(url: str) -> dict:
    resp = _request("HEAD", url)
    if resp is None:
        resp = _request("GET", url)
    if resp is None:
        return {"url": url, "status": None, "erro": "connection_error", "ok": False}

    status = resp.status_code
    redirected = len(resp.history) > 0
    redirect_url = str(resp.url) if redirected else None

    if status == 405:
        resp = _request("GET", url)
        if resp:
            status = resp.status_code
            redirected = len(resp.history) > 0
            redirect_url = str(resp.url) if redirected else None

    waf = False
    if status == 403:
        try:
            r2 = requests.get(
                url, timeout=TIMEOUT,
                headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"},
                allow_redirects=True,
            )
            status = r2.status_code
            redirected = len(r2.history) > 0
            redirect_url = str(r2.url) if redirected else None
            waf = _is_cloudflare(r2)
        except Exception:
            pass

    ok = status < 400 or waf

    redirect_actionavel = True
    if redirected and redirect_url:
        if _redirect_trivial(url, redirect_url):
            redirect_actionavel = False
            if SIGNIN_REDIRECTS.search(redirect_url):
                ok = True

    result = {
        "url": url,
        "status": status,
        "redirected": redirected,
        "redirect_url": redirect_url,
        "redirect_actionavel": redirect_actionavel,
        "waf": waf,
        "ok": ok,
    }

    if not ok:
        result["erro"] = f"HTTP {status}"

    return result


# ── Git ──────────────────────────────────────────────────────


def git_last_modified(arquivo: Path) -> date | None:
    import subprocess
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%ai", str(arquivo.relative_to(SKILL_DIR))],
            capture_output=True, text=True, cwd=SKILL_DIR, timeout=5,
        )
        if result.returncode == 0 and result.stdout.strip():
            dt = datetime.strptime(result.stdout.strip()[:10], "%Y-%m-%d")
            return dt.date()
    except Exception:
        pass
    return None


# ── Validation ───────────────────────────────────────────────


CAMPOS_OBRIGATORIOS = ["O que faz", "Quando usar"]
CAMPOS_OPCIONAIS = ["Diferencial", "Quando evitar"]


def validar_tags(tags: list[str]) -> list[str]:
    problemas = []
    for t in tags:
        if t not in TAGS_VALIDAS:
            problemas.append(f"tag desconhecida '{t}'")
    if not tags:
        problemas.append("sem tag")
    return problemas


def validar_campos(campos: dict, nome: str, descricao: str, urls: list, precos: list) -> list[dict]:
    problemas = []

    # Required fields
    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in campos:
            problemas.append({"campo": campo, "tipo": "obrigatório", "msg": f"'{campo}' ausente"})
        elif len(campos[campo].split()) < 5:
            problemas.append({"campo": campo, "tipo": "curto", "msg": f"'{campo}' muito curto ({len(campos[campo].split())} palavras)"})

    # Optional fields — just flag if missing
    for campo in CAMPOS_OPCIONAIS:
        if campo not in campos:
            problemas.append({"campo": campo, "tipo": "opcional", "msg": f"'{campo}' ausente (opcional, revisar se faz sentido)"})

    # Description after title
    if not descricao or len(descricao.split()) < 3:
        problemas.append({"campo": "descricao", "tipo": "curto", "msg": "descrição curta/ausente após nome"})

    return problemas


def validar_camada_tag(tags: list[str], nivel: int, nome: str) -> list[str]:
    problemas = []
    for t in tags:
        if t in SUGESTAO_CAMADA_POR_TAG:
            esperados = SUGESTAO_CAMADA_POR_TAG[t]
            if nivel not in esperados and nivel != 0:
                problemas.append(
                    f"tag '{t}' em nível {nivel} (esperado: {esperados})"
                )
    return problemas


# ── State tracking ──────────────────────────────────────────


STATE_PATH = SKILL_DIR / ".audit-state.json"


def _ler_estado() -> dict:
    try:
        if STATE_PATH.exists():
            with open(STATE_PATH) as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _salvar_estado(estado: dict):
    STATE_PATH.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _verificar_staleness():
    """Check state and warn if deep audit is stale."""
    estado = _ler_estado()
    sem = estado.get("ultimo_audit_semantico")
    if sem:
        try:
            d = datetime.strptime(sem[:10], "%Y-%m-%d").date()
            dias = (NOW - d).days
            if dias > 90:
                print(f"  ⚠️  Último deep audit: {sem} ({dias} dias atrás)")
                print(f"      Recomendado: python3 scripts/audit-catalogo.py --deep")
                print()
        except Exception:
            pass


def _atualizar_estado(tipo_mecanico: bool = False, tipo_semantico: bool = False,
                       ferramentas_revisadas: list[str] | None = None):
    estado = _ler_estado()
    hoje = str(NOW)
    if tipo_mecanico:
        estado["ultimo_audit_mecanico"] = hoje
    if tipo_semantico:
        estado["ultimo_audit_semantico"] = hoje
    if ferramentas_revisadas:
        revisoes = estado.get("revisoes_por_ferramenta", {})
        for nome in ferramentas_revisadas:
            revisoes[nome] = hoje
        estado["revisoes_por_ferramenta"] = revisoes
    _salvar_estado(estado)


def _nao_revisadas_recentemente(estado: dict, todas_ferramentas: list[dict]) -> list[str]:
    """Tools not reviewed in 6+ months (or never)."""
    revisoes = estado.get("revisoes_por_ferramenta", {})
    limite = NOW - timedelta(days=180)
    nao_revisadas = []
    for f in todas_ferramentas:
        nome = f["nome"]
        ultima = revisoes.get(nome)
        if not ultima:
            nao_revisadas.append(nome)
        else:
            try:
                d = datetime.strptime(ultima[:10], "%Y-%m-%d").date()
                if d < limite:
                    nao_revisadas.append(nome)
            except Exception:
                nao_revisadas.append(nome)
    return nao_revisadas


# ── Audit ────────────────────────────────────────────────────


QUICK_MODE = False


def audit() -> dict:
    resultados = []
    total_urls = 0
    total_ferramentas = 0
    urls_mortas = []
    urls_redirecionadas = []
    precos_a_reconfirmar = []
    problemas_tags = []
    problemas_campos = []
    problemas_camada = []

    nivel_files = sorted(FERRAMENTAS_DIR.glob("nivel-*.md")) + [FERRAMENTAS_DIR / "experimental.md"]

    for arquivo in nivel_files:
        if not arquivo.exists():
            continue

        meta = LEVEL_META.get(arquivo.name, {"nivel": -1, "nome": arquivo.stem})
        ferramentas = extrair_ferramentas(arquivo)
        ultima_mod = git_last_modified(arquivo)

        for f in ferramentas:
            total_ferramentas += 1
            entry = {
                "nome": f["nome"],
                "tags": f["tags"],
                "nivel": meta["nivel"],
                "nivel_nome": meta["nome"],
                "arquivo": arquivo.name,
                "ultima_modificacao": str(ultima_mod) if ultima_mod else None,
                "urls": [],
                "precos": f["precos"],
            }

            # Validate tags
            tag_probs = validar_tags(f["tags"])
            if tag_probs:
                problemas_tags.append({"ferramenta": f["nome"], "problemas": tag_probs})

            # Validate all fields
            campo_probs = validar_campos(f["campos"], f["nome"], f["descricao"], f["urls"], f["precos"])
            entry["_problemas_campos"] = []
            if campo_probs:
                problemas_campos.append({"ferramenta": f["nome"], "problemas": campo_probs})
                entry["_problemas_campos"] = [{"ferramenta": f["nome"], "problemas": campo_probs}]

            # Validate tag layer
            camada_probs = validar_camada_tag(f["tags"], meta["nivel"], f["nome"])
            if camada_probs:
                problemas_camada.append({"ferramenta": f["nome"], "problemas": camada_probs})

            # Check URLs
            for url_info in f["urls"]:
                total_urls += 1
                if not QUICK_MODE:
                    resultado = checar_url(url_info["url"])
                else:
                    resultado = {"url": url_info["url"], "status": None, "ok": True}
                resultado["tipo"] = url_info["tipo"]
                entry["urls"].append(resultado)

                if not resultado["ok"]:
                    urls_mortas.append(resultado)
                elif resultado.get("redirected"):
                    urls_redirecionadas.append(resultado)

            # Flag prices for confirmation
            if f["precos"] and ultima_mod and (NOW - ultima_mod).days > 90:
                precos_a_reconfirmar.append({
                    "ferramenta": f["nome"],
                    "precos": f["precos"],
                    "ultima_mod": str(ultima_mod),
                })

            resultados.append(entry)

    return {
        "data_auditoria": str(NOW),
        "resumo": {
            "ferramentas_analisadas": total_ferramentas,
            "urls_verificadas": total_urls,
            "urls_mortas": len(urls_mortas),
            "urls_redirecionadas": len(urls_redirecionadas),
            "precos_a_reconfirmar": len(precos_a_reconfirmar),
            "tags_invalidas": len(problemas_tags),
            "campos_obrigatorios_ausentes": len(problemas_campos),
            "issues_campos_totais": sum(len(p["problemas"]) for p in problemas_campos),
            "camada_tag_sugerida": len(problemas_camada),
        },
        "ferramentas": resultados,
        "problemas": {
            "urls_mortas": urls_mortas,
            "urls_redirecionadas": urls_redirecionadas,
            "precos_a_reconfirmar": precos_a_reconfirmar,
            "tags_invalidas": problemas_tags,
            "campos_obrigatorios_ausentes": problemas_campos,
            "camada_tag": problemas_camada,
        },
    }


# ── Report ───────────────────────────────────────────────────


def formatar_relatorio(dados: dict) -> str:
    linhas = []
    p = dados["problemas"]
    r = dados["resumo"]

    linhas.append(f"{'='*60}")
    linhas.append(f"  AUDIT CATÁLOGO — {dados['data_auditoria']}")
    linhas.append(f"{'='*60}")
    linhas.append("")
    linhas.append(f"  Ferramentas analisadas: {r['ferramentas_analisadas']}")
    linhas.append(f"  URLs verificadas:      {r['urls_verificadas']}")
    linhas.append("")

    # ── URLs mortas ──
    linhas.append(f"{'─'*60}")
    linhas.append(f"  📡 URLS MORTAS: {r['urls_mortas']}")
    linhas.append(f"{'─'*60}")
    if p["urls_mortas"]:
        for u in p["urls_mortas"]:
            if u.get("waf"):
                linhas.append(f"    ⚠️  {u['url']}  (403 WAF — provavelmente vivo, protegido)")
            else:
                erro = u.get("erro", f"HTTP {u['status']}")
                linhas.append(f"    ❌ {u['url']}  ({erro})")
    else:
        linhas.append("    ✅ Nenhuma URL morta")
    linhas.append("")

    # ── Redirects ──
    redir_actionaveis = [u for u in p["urls_redirecionadas"] if u.get("redirect_actionavel", True)]
    redir_triviais = [u for u in p["urls_redirecionadas"] if not u.get("redirect_actionavel", True)]
    if redir_actionaveis:
        linhas.append(f"{'─'*60}")
        linhas.append(f"  🔀 REDIRECTS RELEVANTES: {len(redir_actionaveis)}")
        linhas.append(f"{'─'*60}")
        for u in redir_actionaveis:
            linhas.append(f"    ⚠️  {u['url']} → {u['redirect_url']}")
        linhas.append("")
    if redir_triviais:
        linhas.append(f"{'─'*60}")
        linhas.append(f"  ℹ️  REDIRECTS TRIVIAIS (www, sign-in, etc): {len(redir_triviais)}")
        linhas.append(f"{'─'*60}")
        for u in redir_triviais:
            linhas.append(f"    {u['url']} → {u['redirect_url']}")
        linhas.append("")
    if not p["urls_redirecionadas"]:
        linhas.append(f"{'─'*60}")
        linhas.append("  🔀 Nenhum redirect")
        linhas.append(f"{'─'*60}")
        linhas.append("    ✅ Todos os URLs apontam direto")
        linhas.append("")

    # ── Tags inválidas ──
    linhas.append(f"{'─'*60}")
    linhas.append(f"  🏷️  TAGS INVÁLIDAS: {r['tags_invalidas']}")
    linhas.append(f"{'─'*60}")
    if p["tags_invalidas"]:
        for item in p["tags_invalidas"]:
            for prob in item["problemas"]:
                linhas.append(f"    ❌ {item['ferramenta']}: {prob}")
    else:
        linhas.append("    ✅ Todas as tags são válidas")
    linhas.append("")

    # ── Campos obrigatórios ──
    linhas.append(f"{'─'*60}")
    linhas.append(f"  📋 CAMPOS AUSENTES/INCOMPLETOS: {r['issues_campos_totais']} issues em {r['campos_obrigatorios_ausentes']} ferramentas")
    linhas.append(f"{'─'*60}")
    if p["campos_obrigatorios_ausentes"]:
        for item in p["campos_obrigatorios_ausentes"]:
            for prob in item["problemas"]:
                simbolo = {"obrigatório": "❌", "opcional": "⚠️", "curto": "⚠️", "info": "ℹ️"}.get(prob["tipo"], "❌")
                linhas.append(f"    {simbolo} {item['ferramenta']}: {prob['msg']}")
    else:
        linhas.append("    ✅ Todos os campos obrigatórios presentes")
    linhas.append("")

    # ── Camada/Tag ──
    linhas.append(f"{'─'*60}")
    linhas.append(f"  📐 CAMADA×TAG SUGERIDA REVER: {r['camada_tag_sugerida']}")
    linhas.append(f"{'─'*60}")
    if p["camada_tag"]:
        for item in p["camada_tag"]:
            for prob in item["problemas"]:
                linhas.append(f"    🔍 {item['ferramenta']}: {prob}")
    else:
        linhas.append("    ✅ Todas as ferramentas em camada compatível com a tag")
    linhas.append("")

    # ── Preços ──
    linhas.append(f"{'─'*60}")
    linhas.append(f"  💰 PREÇOS A RECONFIRMAR: {r['precos_a_reconfirmar']}")
    linhas.append(f"{'─'*60}")
    if p["precos_a_reconfirmar"]:
        for item in p["precos_a_reconfirmar"]:
            linhas.append(f"    ⚠️  {item['ferramenta']}: {' | '.join(item['precos'])}")
            linhas.append(f"        (última mod: {item['ultima_mod']})")
    else:
        linhas.append("    ✅ Preços recentes")
    linhas.append("")

    # ── Ações ──
    linhas.append(f"{'─'*60}")
    linhas.append("  📋 AÇÕES RECOMENDADAS")
    linhas.append(f"{'─'*60}")
    acoes = []
    if p["urls_mortas"]:
        qt = len([u for u in p["urls_mortas"] if not u.get("waf")])
        if qt:
            acoes.append(f"  🔧 Corrigir {qt} URL(s) morta(s)")
    if redir_actionaveis:
        acoes.append(f"  🔧 Atualizar {len(redir_actionaveis)} URL(s) redirecionada(s)")
    if p["precos_a_reconfirmar"]:
        acoes.append(f"  🔧 Reconfirmar preços de {len(p['precos_a_reconfirmar'])} ferramenta(s)")
    if p["tags_invalidas"]:
        acoes.append(f"  🔧 Corrigir {len(p['tags_invalidas'])} tag(s) inválida(s)")
    if p["campos_obrigatorios_ausentes"]:
        acoes.append("  🔧 Adicionar campos obrigatórios ausentes")
    if p["camada_tag"]:
        acoes.append("  🔧 Revisar camada (nível) de ferramentas sinalizadas")
    acoes.append("  🔧 Rodar novamente em 3 meses")
    for a in acoes:
        linhas.append(f"  {a}")
    linhas.append("")

    return "\n".join(linhas)


# ── Deep audit candidates ──────────────────────────────────


def _problemas_flat(entry: dict) -> list[dict]:
    """Flatten nested _problemas_campos into a single list."""
    flat = []
    for group in entry.get("_problemas_campos", []):
        flat.extend(group.get("problemas", []))
    return flat


def _prioridade(entry: dict) -> int:
    """Deterministic priority: 0=urgent ... 3=low."""
    urls = entry.get("urls", [])
    probs = _problemas_flat(entry)

    has_dead_url = any(
        not u.get("ok") and not u.get("waf") for u in urls
    )
    has_actionable_redirect = any(
        u.get("redirected") and u.get("redirect_actionavel") for u in urls
    )
    has_missing_required = any(p.get("tipo") == "obrigatório" for p in probs)
    is_new = entry.get("ultima_modificacao") is None
    is_stale = False
    if entry.get("ultima_modificacao"):
        try:
            mod = datetime.strptime(entry["ultima_modificacao"][:10], "%Y-%m-%d").date()
            is_stale = (NOW - mod).days > 90
        except Exception:
            pass
    has_missing_optional = any(p.get("tipo") == "opcional" for p in probs)

    if has_dead_url or has_actionable_redirect:
        return 0
    if has_missing_required or is_stale:
        return 1
    if has_missing_optional:
        return 2
    if is_new:
        return 2
    return 3


def gerar_candidatos(dados_auditoria: dict, budget: int) -> list[dict]:
    """From audit results, extract tools needing deep review, sorted by priority.
    Covers: P0/P1 always, P2 if budget remains, + tools not reviewed in 6+ months."""
    random.seed(42)
    estado = _ler_estado()
    ja_selecionados = set()
    candidatos = []

    # Track which tools this run will review (for state update)
    ferramentas_revisadas = set()

    # First pass: tools with priority signals
    for entry in dados_auditoria["ferramentas"]:
        p = _prioridade(entry)
        if p > 2 and random.random() > 0.2:
            continue  # skip low-priority unless sampled

        motivos = []

        for u in entry.get("urls", []):
            if not u.get("ok") and not u.get("waf"):
                motivos.append(f"URL morta: {u['url']}")
            elif u.get("redirected") and u.get("redirect_actionavel"):
                motivos.append(f"Redirect: {u['url']} → {u.get('redirect_url')}")

        if entry.get("ultima_modificacao"):
            try:
                mod = datetime.strptime(entry["ultima_modificacao"][:10], "%Y-%m-%d").date()
                days = (NOW - mod).days
                if days > 90:
                    motivos.append(f"Sem modificação há {days} dias")
            except Exception:
                pass
        else:
            motivos.append("Ferramenta nova (sem histórico git)")

        for p_detail in _problemas_flat(entry):
            motivos.append(p_detail["msg"])

        # Lifecycle signals
        ciclo_vida = []
        if entry.get("arquivo") == "experimental.md":
            ciclo_vida.append("🔬 Fronteira — verificar se já pode ir para Avançada")
            if entry.get("ultima_modificacao"):
                try:
                    mod = datetime.strptime(entry["ultima_modificacao"][:10], "%Y-%m-%d").date()
                    if (NOW - mod).days > 180:
                        ciclo_vida.append(f"  → { (NOW - mod).days } dias sem modificar, candidata a 📈")
                except Exception:
                    pass
        has_redirect_rebrand = any(
            u.get("redirected") and u.get("redirect_actionavel")
            for u in entry.get("urls", [])
        )
        if has_redirect_rebrand:
            ciclo_vida.append("🔀 Redirect detectado — possível aquisição/rebrand (ciclo de vida alterado)")

        candidatos.append({
            "prioridade": p,
            "nome": entry["nome"],
            "tags": entry["tags"],
            "nivel": entry["nivel"],
            "nivel_nome": entry["nivel_nome"],
            "arquivo": entry["arquivo"],
            "ultima_modificacao": entry.get("ultima_modificacao"),
            "urls": entry.get("urls", []),
            "precos": entry.get("precos", []),
            "motivos": motivos,
            "sinais_ciclo_vida": ciclo_vida,
        })
        ja_selecionados.add(entry["nome"])

    # Reserve portion of budget for coverage (tools not reviewed in 6+ months)
    # Budget allocation: first P0s, then 70% for P1/P2, 30% for coverage (min 2 slots)
    p0_count = sum(1 for c in candidatos if c["prioridade"] == 0)
    restante = budget - p0_count
    if restante > 0:
        cobertura_slots = max(2, restante * 3 // 10)
    else:
        cobertura_slots = 0
    slots_problemas = max(0, restante - cobertura_slots)

    # Keep only top P1/P2 up to slots_problemas
    candidatos_prioritarios = [c for c in candidatos if c["prioridade"] == 0]
    candidatos_problemas = [c for c in candidatos if c["prioridade"] > 0]
    candidatos_problemas.sort(key=lambda c: c["prioridade"])
    candidatos_prioritarios.extend(candidatos_problemas[:slots_problemas])
    candidatos = candidatos_prioritarios

    ja_selecionados = {c["nome"] for c in candidatos}

    # Fill coverage slots with tools not reviewed in 6+ months
    nao_revisadas = _nao_revisadas_recentemente(estado, dados_auditoria["ferramentas"])
    random.shuffle(nao_revisadas)
    adicionadas = 0
    for nome in nao_revisadas:
        if nome in ja_selecionados:
            continue
        if adicionadas >= cobertura_slots:
            break
        for entry in dados_auditoria["ferramentas"]:
            if entry["nome"] == nome:
                candidatos.append({
                    "prioridade": 3,
                    "nome": entry["nome"],
                    "tags": entry["tags"],
                    "nivel": entry["nivel"],
                    "nivel_nome": entry["nivel_nome"],
                    "arquivo": entry["arquivo"],
                    "ultima_modificacao": entry.get("ultima_modificacao"),
                    "urls": entry.get("urls", []),
                    "precos": entry.get("precos", []),
                    "motivos": ["Não revisada há 6+ meses — cobertura de ciclo"],
                    "sinais_ciclo_vida": [],
                })
                ja_selecionados.add(nome)
                adicionadas += 1
                break

    candidatos.sort(key=lambda c: c["prioridade"])
    return candidatos[:budget]


def main():
    global QUICK_MODE, DEEP_BUDGET
    args = set(sys.argv[1:])
    if "--help" in args or "-h" in args:
        print(__doc__)
        return

    QUICK_MODE = "--quick" in args

    dados = audit()

    # Parse --deep and --budget
    _verificar_staleness()

    deep_mode = "--deep" in args
    budget = DEEP_BUDGET
    for arg in sys.argv:
        if arg.startswith("--budget="):
            try:
                budget = int(arg.split("=", 1)[1])
            except ValueError:
                pass

    saida_json = "--json" in args

    if deep_mode:
        candidatos = gerar_candidatos(dados, budget)
        output = {
            "data_auditoria": str(NOW),
            "budget": budget,
            "total_candidatos": len(candidatos),
            "instrucao": "Carregar references/DEEP/auditoria-semantica.md e processar estes candidatos com web search + LLM",
            "candidatos": candidatos,
        }
        revisadas = [c["nome"] for c in candidatos]
        _atualizar_estado(tipo_semantico=True, ferramentas_revisadas=revisadas)
        out_path = SKILL_DIR / "audit-candidatos.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"✅ {len(candidatos)} candidatos salvos em audit-candidatos.json")
        print(f"   Próximo passo: carregar skill → references/DEEP/auditoria-semantica.md")
        return

    _atualizar_estado(tipo_mecanico=True)

    if saida_json:
        print(json.dumps(dados, ensure_ascii=False, indent=2))
    else:
        print(formatar_relatorio(dados))

    urls_efetivamente_mortas = [
        u for u in dados["problemas"]["urls_mortas"] if not u.get("waf")
    ]
    if urls_efetivamente_mortas:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
