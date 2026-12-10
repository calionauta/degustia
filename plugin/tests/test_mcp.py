"""Testes do MCP determinístico do Sommelier de IA.

    python3 -m pytest plugin/tests/ -q
"""

import importlib.util
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PLUGIN_DIR.parent


def _load():
    spec = importlib.util.spec_from_file_location("degustia_mcp", PLUGIN_DIR / "degustia-mcp.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mcp = _load()

PRIVATE = {"guide", "entrevista", "processo_mapa", "recommend", "quick_tip", "report_schema", "render_report", "validate_report", "search_tools", "get_tool", "list_tags"}
PUBLIC = {"guide", "entrevista", "processo_mapa", "recommend", "quick_tip", "report_schema", "render_report", "validate_report"}


# ─────────────────────────── protocolo ───────────────────────────

def test_initialize():
    resp = mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert resp["result"]["serverInfo"]["name"] == "degustia"
    assert "tools" in resp["result"]["capabilities"]


def test_tools_list_private():
    resp = mcp.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert {t["name"] for t in resp["result"]["tools"]} == PRIVATE


def test_skill_resource_e_servido_no_nome_publicado():
    """O URI do recurso tem que bater com o nome que a skill publica.

    Um URI dizendo `degustia-diagnostico` enquanto o diretório é `degustia`
    faz o host procurar um recurso que não existe — e o host então improvisa a
    entrevista, que é justamente o que a skill existe para evitar.
    """
    resp = mcp.handle({"jsonrpc": "2.0", "id": 21, "method": "resources/list"})
    uris = {r["uri"] for r in resp["result"]["resources"]}
    assert mcp.SKILL_URI in uris
    assert "skill://degustia/SKILL.md" == mcp.SKILL_URI
    # o arquivo por trás do URI existe no repo
    alvo = Path(mcp.__file__).parent / "skills" / "degustia" / "SKILL.md"
    assert alvo.is_file(), f"URI anuncia {mcp.SKILL_URI} mas {alvo} não existe"


def test_tool_desconhecida_da_erro():
    resp = mcp.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                       "params": {"name": "nao_existe", "arguments": {}}})
    assert "error" in resp and resp["error"]["code"] == -32602


def test_notificacao_nao_responde():
    assert mcp.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


# ───────────────────────────── tools ─────────────────────────────

def test_search_tools():
    saida = mcp.tool_search_tools(pain="receber pagamentos online com taxa baixa", tag="Pagamento")
    assert saida["total"] >= 1
    assert all(c.get("nome") for c in saida["candidates"])


def test_search_tools_respeita_regiao():
    br = mcp.tool_search_tools(pain="receber pagamento online", tag="Pagamento", k=8, region="BR")
    glob = mcp.tool_search_tools(pain="receber pagamento online", tag="Pagamento", k=8, region="Global")
    assert "Kiwify" in {c["nome"] for c in br["candidates"]}
    assert "Kiwify" not in {c["nome"] for c in glob["candidates"]}


def test_quick_tip_sem_tag():
    out = mcp.tool_quick_tip("qual ferramenta para receber pagamento online com taxa baixa?")
    assert out["recommended"]["nome"]  # sem tag, achou o melhor encaixe
    assert "alternatives" in out


def test_recommend_sem_tag():
    out = mcp.tool_recommend(pains=[{"pain": "receber pagamento online"}])
    assert out["opportunities"][0]["recommended"]["nome"]


def test_report_schema():
    out = mcp.tool_report_schema("encorpado")
    assert out["ok"] is True and "properties" in out["schema"]
    assert mcp.tool_report_schema("x")["ok"] is False


def test_get_tool():
    assert mcp.tool_get_tool("ChatGPT")["found"] is True
    assert mcp.tool_get_tool("Ferramenta Que Nao Existe")["found"] is False


def test_list_tags():
    saida = mcp.tool_list_tags()
    assert "Pagamento" in saida["tags"]
    assert saida["profiles"] == ["Iniciante", "Intermediario", "Avancado"]
    assert saida["languages"] == ["pt-BR", "en-US"]


def test_recommend_prefere_o_que_o_cliente_ja_usa():
    saida = mcp.tool_recommend(pains=[{"pain": "receber pagamento online com taxa baixa", "tag": "Pagamento"}],
                               client_tools=["Hotmart"], k=8)
    op = saida["opportunities"][0]
    assert op["recommended"]["nome"] == "Hotmart" and op["already_uses"] is True
    assert "alternatives" in op


def test_recommend_nao_vaza_sinais_internos():
    saida = mcp.tool_recommend(pains=[{"pain": "receber pagamento online", "tag": "Pagamento"}], k=4)
    rec = saida["opportunities"][0]["recommended"]
    for proibido in ("score", "matched_tokens", "justificativa"):
        assert proibido not in rec


def test_render_e_validate():
    payload = _payload_sutil()
    r = mcp.tool_render_report(type="sutil", report=payload)
    assert r["ok"] is True and "<html" in r["html"].lower()
    v = mcp.tool_validate_report(type="sutil", report=payload)
    assert v["ok"] is True and v["exit"] in (0, 2)


def test_render_json_invalido_falha():
    r = mcp.tool_render_report(type="sutil", report={"titulo_curto": "x"})
    assert r["ok"] is False


# ─────────────────── transcript anexado (opcional) ───────────────────

CONVERSA = ("E: Como você faz hoje quando um cliente pede um orçamento?\n"
            "P: Copio no WhatsApp e monto o PDF na mão.\n")


def test_render_sem_transcript_nao_anexa():
    r = mcp.tool_render_report(type="sutil", report=_payload_sutil())
    assert r["ok"] is True and r["transcript_anexado"] is False
    assert "degustia:transcript" not in r["html"]
    assert 'id="sec-conversa"' not in r["html"]


def test_render_com_transcript_anexa_no_mesmo_html():
    r = mcp.tool_render_report(type="sutil", report=_payload_sutil(), transcript=CONVERSA)
    assert r["ok"] is True and r["transcript_anexado"] is True
    # Um documento só: metadados no head + conversa no fim.
    assert '<meta name="degustia:transcript"' in r["html"]
    assert 'id="sec-conversa"' in r["html"]
    assert "Copio no WhatsApp" in r["html"]
    # Botão de PDF, para o usuário salvar o conjunto.
    assert "window.print()" in r["html"]


def test_render_com_transcript_vazio_nao_anexa():
    r = mcp.tool_render_report(type="sutil", report=_payload_sutil(), transcript="   ")
    assert r["ok"] is True and r["transcript_anexado"] is False
    assert 'id="sec-conversa"' not in r["html"]


def test_render_report_aceita_transcript_no_protocolo():
    """A tool expõe `transcript` no inputSchema (o host precisa saber que existe)."""
    schema = mcp.TOOLS["render_report"]["inputSchema"]["properties"]
    assert "transcript" in schema and schema["transcript"]["type"] == "string"
    resp = mcp.handle({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                       "params": {"name": "render_report",
                                  "arguments": {"type": "sutil", "report": _payload_sutil(),
                                                "transcript": CONVERSA}}})
    # O fallback inline (hosts sem UI) também carrega a conversa anexada.
    assert "Copio no WhatsApp" in resp["result"]["content"][0]["text"]


# ─────────────────────────── stdio real ───────────────────────────

def test_stdio_handshake():
    entrada = "\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        "",
    ])
    p = subprocess.run([sys.executable, str(PLUGIN_DIR / "degustia-mcp.py")],
                       input=entrada, capture_output=True, text=True, timeout=60)
    linhas = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
    assert len(linhas) == 2
    assert linhas[0]["result"]["serverInfo"]["name"] == "degustia"
    assert {t["name"] for t in linhas[1]["result"]["tools"]} == PRIVATE


# ─────────────────────── health e robustez HTTP ───────────────────────

def test_health_informa_versao():
    """`/health` responde "qual versão está no ar?" — é o único endpoint fora
    da allowlist de IP, então é o que um operador consegue consultar."""
    p, base = _start_http({"DEGUSTIA_MCP_ANON": "1"})
    try:
        with urllib.request.urlopen(base + "/health", timeout=5) as r:
            d = json.load(r)
        assert d["ok"] is True
        assert d["versao"] == mcp.VERSAO
        assert "protocolo" in d and isinstance(d["uptime_s"], int)
        assert d["modo"] == "anon"
    finally:
        p.terminate(); p.wait(timeout=10)


def test_serverinfo_usa_a_mesma_versao_do_health():
    """Versão duplicada em dois lugares vira drift silencioso."""
    resp = mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert resp["result"]["serverInfo"]["version"] == mcp.VERSAO


def test_keepalive_nao_desincroniza_com_corpo_ignorado():
    """Regressão: POST numa rota que não lê o corpo + GET no mesmo socket.

    O corpo não lido virava a próxima request line e o servidor respondia 501
    com o payload colado na mensagem (`Unsupported method ('{...}GET')`).
    """
    import socket
    import time as _t
    p, base = _start_http({"DEGUSTIA_MCP_ANON": "1"})
    porta = int(base.rsplit(":", 1)[1])
    try:
        corpo = b'{"jsonrpc":"2.0","id":1,"method":"ping"}'
        s = socket.create_connection(("127.0.0.1", porta), timeout=5)
        s.sendall(b"POST /health HTTP/1.1\r\nHost: x\r\n"
                  b"Content-Length: " + str(len(corpo)).encode() + b"\r\n\r\n" + corpo)
        _t.sleep(0.3)
        s.sendall(b"GET /health HTTP/1.1\r\nHost: x\r\n\r\n")
        _t.sleep(0.3)
        s.settimeout(2)
        dados = b""
        try:
            while True:
                bloco = s.recv(4096)
                if not bloco:
                    break
                dados += bloco
        except socket.timeout:
            pass
        s.close()
        assert b"Unsupported method" not in dados, dados[:400]
        assert b"501" not in dados, dados[:400]
        # A segunda requisição foi realmente atendida.
        assert dados.count(b"HTTP/1.1") >= 2
    finally:
        p.terminate(); p.wait(timeout=10)


def test_rota_desconhecida_nao_vaza_o_payload():
    """Erro de rota/método não deve ecoar o corpo do cliente."""
    p, base = _start_http({"DEGUSTIA_MCP_ANON": "1"})
    try:
        marca = "payload-secreto-123"
        corpo = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping", "marca": marca}).encode()
        req = urllib.request.Request(base + "/rota-que-nao-existe", data=corpo,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                texto = r.read().decode()
                assert r.status == 404
        except urllib.error.HTTPError as e:
            texto = e.read().decode()
            assert e.code == 404
        assert marca not in texto
    finally:
        p.terminate(); p.wait(timeout=10)


def test_metodo_nao_suportado_devolve_405():
    """PUT/PATCH não podem cair no 501 cru do http.server."""
    p, base = _start_http({"DEGUSTIA_MCP_ANON": "1"})
    try:
        for metodo in ("PUT", "PATCH"):
            req = urllib.request.Request(base + "/mcp", data=b"{}", method=metodo,
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=5) as r:
                    assert r.status == 405
            except urllib.error.HTTPError as e:
                assert e.code == 405, (metodo, e.code)
    finally:
        p.terminate(); p.wait(timeout=10)


# ─────────────────────────── HTTP ───────────────────────────

def _start_http(extra_env=None):
    import os
    import socket
    s = socket.socket(); s.bind(("127.0.0.1", 0)); porta = s.getsockname()[1]; s.close()
    env = {**os.environ, "MCP_PORT": str(porta), **(extra_env or {})}
    p = subprocess.Popen([sys.executable, str(PLUGIN_DIR / "degustia-mcp.py"), "--http"],
                         env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    _esperar_porta("127.0.0.1", porta)
    return p, f"http://127.0.0.1:{porta}"


def _esperar_porta(host, porta, tentativas=50):
    import socket
    import time
    for _ in range(tentativas):
        try:
            with socket.create_connection((host, porta), timeout=0.2):
                return
        except OSError:
            time.sleep(0.1)
    raise AssertionError("servidor HTTP não subiu")


def _post(base, metodo, params=None, headers=None):
    corpo = json.dumps({"jsonrpc": "2.0", "id": 1, "method": metodo, "params": params or {}}).encode()
    h = {"Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(base + "/mcp", data=corpo, headers=h)
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.load(r)


def test_http_exige_token():
    p, base = _start_http({"DEGUSTIA_MCP_TOKEN": "segredo"})
    try:
        try:
            _post(base, "ping"); code = 200
        except urllib.error.HTTPError as e:
            code = e.code
        assert code == 401
        assert _post(base, "ping", headers={"Authorization": "Bearer segredo"})["result"] == {}
    finally:
        p.terminate(); p.wait(timeout=10)


def test_http_anonimo_recommend_only():
    p, base = _start_http({"DEGUSTIA_MCP_ANON": "1"})
    try:
        tools = {t["name"] for t in _post(base, "tools/list")["result"]["tools"]}
        assert tools == PUBLIC  # recommendation-only: catálogo não exposto
        # search_tools indisponível no público
        assert "error" in _post(base, "tools/call", {"name": "search_tools", "arguments": {}})
        # recommend funciona
        out = _post(base, "tools/call", {"name": "recommend",
                                         "arguments": {"pains": [{"pain": "receber pagamento", "tag": "Pagamento"}]}})
        assert json.loads(out["result"]["content"][0]["text"])["total"] >= 1
    finally:
        p.terminate(); p.wait(timeout=10)


def test_http_allowlist_de_ip():
    p, base = _start_http({"DEGUSTIA_MCP_ANON": "1", "DEGUSTIA_MCP_ALLOW_IPS": "10.9.9.9/32"})
    try:
        try:
            _post(base, "ping"); code = 200
        except urllib.error.HTTPError as e:
            code = e.code
        assert code == 403
    finally:
        p.terminate(); p.wait(timeout=10)

    p2, base2 = _start_http({"DEGUSTIA_MCP_ANON": "1", "DEGUSTIA_MCP_ALLOW_IPS": "127.0.0.1/32"})
    try:
        assert _post(base2, "ping")["result"] == {}
    finally:
        p2.terminate(); p2.wait(timeout=10)


def test_resources_widget():
    r = mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "resources/list"})
    assert mcp.WIDGET_URI in [x["uri"] for x in r["result"]["resources"]]
    rd = mcp.handle({"jsonrpc": "2.0", "id": 2, "method": "resources/read",
                     "params": {"uri": mcp.WIDGET_URI}})
    c = rd["result"]["contents"][0]
    assert c["mimeType"] == "text/html;profile=mcp-app"
    assert "ui/notifications/tool-result" in c["text"]  # widget escuta o resultado


def test_guide_e_skill_resource():
    g = mcp.handle({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "guide", "arguments": {}}})
    import json as _j
    assert _j.loads(g["result"]["content"][0]["text"])["ok"] is True
    uris = [x["uri"] for x in mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "resources/list"})["result"]["resources"]]
    assert mcp.SKILL_URI in uris
    rd = mcp.handle({"jsonrpc": "2.0", "id": 2, "method": "resources/read", "params": {"uri": mcp.SKILL_URI}})
    texto = rd["result"]["contents"][0]["text"]
    # O recurso servido é a skill; ela é publicada em inglês e o nome do artefato
    # é `degustia`. Não fixar a persona ("Sommelier de IA"): ela é copy, não contrato.
    assert re.search(r"^name:\s*degustia$", texto, re.M), "o resource não serve a skill `degustia`"


def test_render_report_ui_e_inline():
    resp = mcp.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                       "params": {"name": "render_report", "arguments": {"type": "sutil", "report": _payload_sutil()}}})
    res = resp["result"]
    # (b) MCP Apps UI
    assert res["_meta"]["ui"]["resourceUri"] == mcp.WIDGET_URI
    assert res["structuredContent"]["ok"] is True and res["structuredContent"]["html"]
    # (d) fallback: HTML inline
    assert "<html" in res["content"][0]["text"].lower()


def _payload_sutil():
    return {
        "confianca_input": "alta", "campos_inferidos": [], "nota_sobre_input": None,
        "dores_mapeadas": ["Pedidos espalhados em canais", "Repetição manual de perguntas"],
        "titulo_curto": "Atendimento sem retrabalho", "cliente_nome": "Ana",
        "data": "outubro/2026", "label_servico": "Curadoria Sutil",
        "resumo_dor": ("Você recebe pedidos em canais diferentes e anota parte das conversas à mão, "
                       "então algumas ficam sem retorno e você não sabe o que já foi combinado."),
        "citacao_literal": None,
        "ganhos": [{
            "dor_atual": "Cada pedido chega em um canal e você responde um por um, anotando à mão.",
            "solucao_simples": "Separar o atendimento em um canal só com o WhatsApp Business e etiquetas.",
            "ferramenta": "WhatsApp Business",
            "contraste_simples": "Em vez de procurar mensagem antiga, um toque mostra os pendentes.",
            "primeiro_passo": "Instale o WhatsApp Business e crie as etiquetas novo, confirmado e entregue.",
        }],
        "suposicao": "Você consegue dedicar um tempo curto para organizar o atendimento.",
        "primeirissimo_passo": "Comece pelo WhatsApp Business e marque os próximos pedidos conforme chegarem.",
    }


# ─────────────────── modo processo (mesma entrevista) ───────────────────

def test_report_schema_processo():
    """`processo` é o segundo consumidor da MESMA entrevista: quem vai executar
    recebe o processo mapeado, não a prescrição de ferramenta. É contrato
    público porque o host precisa saber os campos antes de montar o JSON."""
    out = mcp.tool_report_schema("processo")
    assert out["ok"] is True
    props = set(out["schema"]["properties"])
    # o que decide se dá para automatizar: passo real, dono, aprovação, volume
    assert {"cliente", "sistemas", "dor_principal", "quantificacao",
            "perguntas_abertas"} <= props
    q = out["schema"]["properties"]["dor_principal"]
    assert "exemplo_recente" in q.get("properties", {}) or "$ref" in q


def test_render_e_validate_recusam_processo():
    """Processo não é HTML: render/validate continuam só com relatório."""
    assert mcp.tool_render_report("processo", {})["ok"] is False
    assert mcp.tool_validate_report("processo", {})["ok"] is False


def test_schema_processo_aceita_um_payload_real():
    """O schema é o mesmo que o app valida — um payload do app passa aqui."""
    import subprocess
    code = (
        "import json,sys;"
        "sys.path.insert(0,'schemas');"
        "from processo import Processo;"
        "p=Processo.model_validate(json.load(sys.stdin));"
        "print(json.dumps(p.para_json())[:60])"
    )
    payload = {
        "schema": "degustia.processo/1", "gerado_em": "2026-11-18",
        "cliente": {"nome": "Ana", "region": "BR"},
        "sistemas": {"atuais": ["WhatsApp Business"], "pagos": "ChatGPT Plus R$ 110"},
        "dor_principal": {"tipo": "repetitivo", "greenfield": False},
        "quantificacao": {"frequencia": "todo_dia", "aprovacao": "nao"},
        "respostas": {"perfil": {}, "fluxo": {}, "dor": {}, "fechamento": {}},
        "perguntas_abertas": [{"campo": "ultima_vez", "porque": "sem exemplo é hipótese"}],
    }
    r = subprocess.run([sys.executable, "-c", code], cwd=PLUGIN_DIR.parent / "skills/degustia-diagnostico",
                       input=json.dumps(payload), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


# ── distribuição: os manifestos não podem mentir sobre o que o host recebe ──

def test_manifestos_concordam_com_a_versao_do_mcp():
    """`initialize` reporta VERSAO; os manifestos são o que o cliente lê antes.

    Divergiram (plugin.json 0.1.0 vs VERSAO 0.10.0) e nada reclamou: quem
    instalava não sabia o que tinha recebido. Fonte única é VERSAO.
    """
    raiz = Path(__file__).resolve().parent.parent
    for arq in ("plugin.json", ".codex-plugin/plugin.json"):
        d = json.loads((raiz / arq).read_text())
        assert d["version"] == mcp.VERSAO, f"{arq} diz {d['version']}, MCP diz {mcp.VERSAO}"


def test_skill_publica_nao_colide_com_o_motor_privado():
    """Duas skills com o mesmo `name` e triggers diferentes: o host escolhe errado.

    A pública (funil, autossuficiente) e a privada (motor + catálogo) são duas
    metades do produto, não duas cópias. O `name` tem que distinguir.
    """
    raiz = Path(__file__).resolve().parent.parent
    publica = (raiz / "skills" / "degustia" / "SKILL.md").read_text()
    privada = (raiz.parent / "skills" / "degustia-diagnostico" / "SKILL.md")
    nome_pub = re.search(r"^name:\s*(\S+)", publica, re.M).group(1)
    assert nome_pub == "degustia", nome_pub
    if privada.is_file():
        nome_priv = re.search(r"^name:\s*(\S+)", privada.read_text(), re.M).group(1)
        assert nome_pub != nome_priv, f"colisão de nome: {nome_pub}"


def test_skill_publica_nao_vaza_paths_do_repo_privado():
    """Quem instala o plugin não tem `scripts/` nem `.agents/`: citar quebra a confiança."""
    raiz = Path(__file__).resolve().parent.parent
    texto = (raiz / "skills" / "degustia" / "SKILL.md").read_text()
    for proibido in ("scripts/entrevista", ".agents/skills", "index.json"):
        assert proibido not in texto, f"a skill pública cita {proibido}"


def test_manifesto_aponta_para_a_skill_que_existe():
    """`skills: ["./skills/x"]` com x ausente instala um plugin vazio, sem erro."""
    raiz = Path(__file__).resolve().parent.parent
    for arq in ("plugin.json", ".codex-plugin/plugin.json"):
        d = json.loads((raiz / arq).read_text())
        for s in d.get("skills") or []:
            alvo = (raiz / s).resolve()
            assert alvo.is_dir(), f"{arq} aponta {s}, que não existe"
            assert (alvo / "SKILL.md").is_file(), f"{s}/SKILL.md ausente"
