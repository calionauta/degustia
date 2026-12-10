#!/usr/bin/env python3
"""
validate_report.py — Validação automática do relatório HTML gerado.

Uso:
  python3 validate_report.py <arquivo.html> [--tipo sutil|encorpado]
  python3 validate_report.py <arquivo.html> --tipo encorpado --reviewer-json <reviewer_output.json>

Exit 0 se OK, 1 se erros, 2 se warnings não críticos.

Checagens:
  Estruturais (falha): DOCTYPE, fechamento html, assinatura, lang=pt-br
  Marcadores (falha): nenhum [[ pendente
  Conteúdo (falha): nenhuma instrução proibida
  Faixas (falha): ROI/horas em faixa, não número absoluto
  Genérico (warn): palavras/termos AI-slop
  Preços serviço (falha): nenhum valor de config.yaml vazou
  Citações (warn): ao menos 1 blockquote presente
  Bônus (warn): se Encorpado, bônus não deve ter texto genérico
  Links (warn): links parecem reais (contêm domínio conhecido)
  Upgrade gratuito (warn): ferramenta paga tem alternativa nível 1 gratuita da
                          mesma tag no catálogo → sinaliza pra LLM considerar
  Reviewer (warn): se --reviewer-json fornecido, cruza tools_checked com HTML
"""

import re
import sys
import os
import json
import yaml
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


SKILL_DIR = Path(__file__).resolve().parent.parent
VALIDACAO_YAML = SKILL_DIR / "references" / "validacao.yaml"
CONFIG_YAML = SKILL_DIR / "references" / "config.yaml"


class ReportCard:
    def __init__(self):
        self.erros: list[str] = []
        self.warnings: list[str] = []

    def erro(self, msg: str):
        self.erros.append(msg)

    def warn(self, msg: str):
        self.warnings.append(msg)

    @property
    def passed(self) -> bool:
        return len(self.erros) == 0

    def resumo(self) -> str:
        linhas = []
        if self.passed:
            linhas.append("✅ Validação passou")
        else:
            linhas.append(f"❌ {len(self.erros)} erro(s):")
            for e in self.erros:
                linhas.append(f"  • {e}")
        if self.warnings:
            linhas.append(f"⚠️  {len(self.warnings)} aviso(s):")
            for w in self.warnings:
                linhas.append(f"  • {w}")
        return "\n".join(linhas)


def carregar_catalogo_ferramentas() -> list[str]:
    """Carrega nomes de ferramentas do catálogo pré-selecionado.

    Lê `references/ferramentas/nivel-*.md` e extrai o nome de cada ferramenta
    do padrão `**[Tag] ToolName**` (também captura `ToolName (AltName)`).

    Returns:
        Lista de tool names lowercased para comparação case-insensitive.
    """
    catalogo_dir = SKILL_DIR / "references" / "ferramentas"
    if not catalogo_dir.exists():
        return []

    tool_names: set[str] = set()
    pattern = re.compile(r"^\- \*\*\[([^\]]+)\]\s+([^*]+)\*\*")

    for f in sorted(catalogo_dir.glob("nivel-*.md")):
        if not f.is_file():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            m = pattern.match(line)
            if not m:
                continue
            # ToolName pode ter "(AltName)" — captura o principal
            tool_name = m.group(2).strip()
            # Remove texto após "—" se existir (descrição)
            tool_name = tool_name.split("—", 1)[0].strip()
            # Captura nome principal + nome entre parênteses
            tool_names.add(tool_name.lower())
            paren = re.search(r"\(([^)]+)\)", tool_name)
            if paren:
                tool_names.add(paren.group(1).strip().lower())

    return sorted(tool_names)


def carregar_index_ferramentas() -> dict:
    """Carrega references/ferramentas/index.json (índice parseável).

    Returns dict com chaves 'ferramentas' (lista). Retorna dict vazio se
    arquivo não existir ou falhar parse (índice opcional).
    """
    path = SKILL_DIR / "references" / "ferramentas" / "index.json"
    if not path.exists():
        return {"ferramentas": []}
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {"ferramentas": []}


def _tool_por_nome(nome: str, idx: dict) -> Optional[dict]:
    """Busca ferramenta no índice por nome (case-insensitive)."""
    nome_norm = (nome or "").lower().strip()
    for t in idx.get("ferramentas", []):
        if t.get("nome", "").lower().strip() == nome_norm:
            return t
    return None


def _carregar_css_classes(tipo: str) -> dict[str, list[str]]:
    """Lê assets/css-classes.yaml e retorna dict {categoria: [classes]} pro tipo.

    Single source of truth: se template mudar classe, atualizar yaml + validate-report.
    Retorna dict vazio se arquivo ausente (validate_report continua funcionando,
    só perde a detecção específica de ferramentas).
    """
    yaml_path = SKILL_DIR / "assets" / "css-classes.yaml"
    if not yaml_path.exists():
        return {}
    try:
        with open(yaml_path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except (yaml.YAMLError, OSError):
        return {}
    classes = data.get("classes", {})
    out: dict[str, list[str]] = {}
    for categoria, info in classes.items():
        if not isinstance(info, dict):
            continue
        out[categoria] = info.get(tipo, []) or []
    return out


def _tem_alternativa_gratis_nivel1(tags: list[str], excluir_nome: str, idx: dict) -> Optional[dict]:
    """Retorna primeira ferramenta nível 1 com plano_free=True que cubra qualquer tag."""
    for t in idx.get("ferramentas", []):
        if t.get("nivel") != 1:
            continue
        if not t.get("plano_free"):
            continue
        if t.get("nome", "").lower() == excluir_nome.lower():
            continue
        t_tags = set(t.get("tag", []))
        if any(tag in t_tags for tag in (tags or [])):
            return t
    return None


def carregar_validacao() -> dict:
    if not VALIDACAO_YAML.exists():
        return {
            "padroes_proibidos": [],
            "palavras_genericas": [],
            "placeholders_residuais": [],
        }
    with open(VALIDACAO_YAML) as f:
        return yaml.safe_load(f) or {}


def carregar_config() -> dict:
    if not CONFIG_YAML.exists():
        return {}
    with open(CONFIG_YAML) as f:
        return yaml.safe_load(f) or {}


def validar(html_path: str, tipo: str = "encorpado") -> ReportCard:
    card = ReportCard()
    config = carregar_config()
    rules = carregar_validacao()

    if not os.path.exists(html_path):
        card.erro(f"Arquivo não encontrado: {html_path}")
        return card

    html = Path(html_path).read_text(encoding="utf-8")
    is_interno = tipo == "interno"

    # ── Estrutura ──
    if "<!DOCTYPE html>" not in html:
        card.erro("Falta DOCTYPE")
    if "</html>" not in html:
        card.erro("Falta fechamento </html>")
    if not is_interno and "Sob medida, Cali" not in html:
        card.erro("Falta assinatura 'Sob medida, Cali'")
    _lang_m = re.search(r'<html\b[^>]*\blang="([^"]+)"', html, re.IGNORECASE)
    lang = (_lang_m.group(1).strip().lower() if _lang_m else "")
    if not is_interno and not lang:
        card.erro("Falta atributo lang no <html>")
    elif not is_interno and not (lang.startswith("pt") or lang.startswith("en")):
        card.warn(f"lang='{lang}' não é suportado (pt-BR/en-US)")
    # Guardrail i18n×região: relatório em inglês não deveria recomendar tool BR.
    if not is_interno and lang.startswith("en"):
        for _t in carregar_index_ferramentas().get("ferramentas", []):
            _regs = _t.get("regiao") or ["Global"]
            if isinstance(_regs, str):
                _regs = [_regs]
            if [str(r).upper() for r in _regs] == ["BR"] and _t.get("nome") and _t["nome"] in html:
                card.warn(f"Relatório em EN recomenda ferramenta BR: '{_t['nome']}' — confira a região.")

    # ── Marcadores residuais (ignora comentários HTML) ──
    html_sem_comentarios = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
    pendentes = re.findall(r"\[\[[A-Z_0-9]+\]\]", html_sem_comentarios)
    if pendentes:
        card.erro(f"{len(pendentes)} marcadores [[ ]] pendentes: {pendentes[:5]}")

    # ── Instruções proibidas (ignora comentários HTML) ──
    html_sem_comentarios = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
    # O template renderiza `<b>🔧 Configuração:</b>` como rótulo da seção de
    # configuracao_passos (label intencional — SKILL.md veda trocar por
    # "Setup"). A proibição mira "Configuração: X min" escrito pela LLM
    # (estimativa de tempo), não o rótulo. Isenta o rótulo exato; o resto
    # da regra segue valendo (outros termos do card setup-time pegam o tempo).
    html_prosa = html_sem_comentarios.replace("<b>🔧 Configuração:</b>", "")
    for padrao in rules.get("padroes_proibidos", []):
        if padrao.lower() in html_prosa.lower():
            card.erro(f"Texto proibido encontrado: '{padrao}'")

    # ── Placeholders residuais ──
    for ph in rules.get("placeholders_residuais", []):
        if ph in html:
            card.warn(f"Placeholder residual: '{ph}'")

    # ── Conteúdo genérico (AI-slop) ──
    for palavra in rules.get("palavras_genericas", []):
        if palavra.lower() in html.lower():
            card.warn(f"Termo genérico: '{palavra}'")

    # ── Faixas: verifica APENAS nas seções que DEVEM ter faixa ──
    # (Impacto Financeiro, Resumo Executivo, Valor da Curadoria)
    # NÃO verifica preços de ferramentas (R$ 97/mês, R$ 19,90/mês) — são valores reais
    secoes_faixa = ["Impacto financeiro", "Sumário", "Valor desta curadoria"]
    for secao in secoes_faixa:
        if secao in html:
            # Pega 500 chars após cada seção
            idx = html.find(secao)
            trecho = html[idx:idx + 800]
            # Procura padrões "R$ X" sem "–" neste trecho
            absolutos = re.findall(r"R\$\s?\d+[\.\d]*", trecho)
            for val in absolutos:
                num = re.sub(r"[R$\s.]", "", val)
                if num.isdigit() and int(num) > 0:
                    pos = trecho.find(val)
                    ctx = trecho[max(0, pos - 10): pos + len(val) + 10]
                    if "–" not in ctx and "~" not in ctx:
                        card.warn(f"Possível valor absoluto em '{secao}': '{val}'")
                        break  # 1 warning por seção basta

    # ── Preços de serviço vazados ── (pula para notas internas)
    servicos = config.get("servicos", {})
    if not is_interno:
        for nome_serv, dados_serv in servicos.items():
            preco = dados_serv.get("preco")
        if preco and isinstance(preco, (int, float)) and preco > 0:
            # Pega seção do Concierge e verifica se preço aparece antes do convite
            idx_concierge = html.find("Concierge</h3>")
            idx_ass = html.find("Sob medida, Cali")
            if idx_concierge > 0 and idx_ass > 0:
                trecho_concierge = html[idx_concierge:idx_ass]
                if f"R$ {preco}" in trecho_concierge or f"R${preco}" in trecho_concierge:
                    card.warn(f"Preço do '{nome_serv}' (R$ {preco}) aparece no convite do Concierge")
            # Também verifica se aparece em qualquer outro lugar (que não seja link degustia)
            restante = html
            if idx_concierge > 0:
                restante = html[:idx_concierge]
            if f"R$ {preco}" in restante or f"R${preco}" in restante:
                # Pode ser referência a abatimento — verificar contexto
                for match in re.finditer(rf"R\$\s?{preco}", restante):
                    ctx = restante[max(0, match.start() - 30):match.end() + 30]
                    if "degustIA" not in ctx and "crédito" not in ctx.lower() and "abatido" not in ctx.lower():
                        card.warn(f"Preço do serviço '{nome_serv}' (R$ {preco}) aparece sem contexto de crédito/site")

    # ── Anti-alucinação + upgrade gratuito (pula para notas internas) ──
    if not is_interno:
        catalogo = carregar_catalogo_ferramentas()
        tool_candidates: list[str] = []
        for m in re.finditer(r'<span class="opp-sol">[^<]*(?:<b>([^<]+)</b>)?', html):
            if m.group(1):
                tool_candidates.append(m.group(1).strip())
        for m in re.finditer(r'<span class="opp-alt-url">\s*<a [^>]+href="([^"]+)"[^>]*>([^<]+)</a>', html):
            link_text = m.group(2).strip()
            cleaned = re.sub(r"^(saber mais sobre|ir para|ver|link para|saiba mais sobre)\s+", "", link_text, flags=re.IGNORECASE)
            if cleaned:
                tool_candidates.append(cleaned)
        urls_no_html = set(re.findall(r'href="(https?://[^"]+)"', html))

        STOP_TERMS = {
            "configurar", "testar", "validar", "veja", "saiba", "aqui", "isso",
            "este", "esta", "esse", "essa", "aquilo", "links", "para",
            "veja mais", "conferir", "clique", "exemplos", "exemplo",
            "degustia", "degustia.com.br", "degustia.com",
            "volt", "portal", "menu", "in\u00edcio", "inicio",
            "encorpado", "concierge", "projeto", "sutil",
            "degustia",
        }

        for nome_ferramenta in tool_candidates:
            nome_limpo = nome_ferramenta.strip()
            if len(nome_limpo) < 3:
                continue
            if nome_limpo.lower() in STOP_TERMS:
                continue
            nome_lower = nome_limpo.lower()
            if any(cat in nome_lower for cat in catalogo):
                continue
            verificada = any(
                nome_lower.replace(" ", "").lower() in url.lower().replace(" ", "")
                or any(part in url.lower() for part in nome_lower.split() if len(part) > 3)
                for url in urls_no_html
            )
            if verificada:
                continue
            card.erro(
                f"Ferramenta não está no catálogo e não tem URL verificada: '{nome_limpo}'. "
                f"Adicione em references/ferramentas/nivel-*.md ou inclua URL real (websearch)."
            )

        # ── Upgrade gratuito ignorado: ferramenta paga com alternativa nível 1 free ──
        idx = carregar_index_ferramentas()
        if idx.get("ferramentas"):
            ferramentas_mencionadas: set[str] = set()
            css_classes = _carregar_css_classes(tipo)

            for cls in css_classes.get("ferramenta_principal", []):
                for m in re.finditer(rf'<[^>]*class="[^"]*\b{re.escape(cls)}\b[^"]*"[^>]*>(?:[^<]*<b>([^<]+)</b>)?', html):
                    if m.group(1):
                        ferramentas_mencionadas.add(m.group(1).strip())
            for cls in css_classes.get("ferramenta_alternativa_link", []):
                for m in re.finditer(rf'<[^>]*class="[^"]*\b{re.escape(cls)}\b[^"]*"[^>]*>\s*<a [^>]+href="([^"]+)"[^>]*>([^<]+)</a>', html):
                    link_text = m.group(2).strip()
                    cleaned = re.sub(r"^(saber mais sobre|ir para|ver|link para|saiba mais sobre)\s+", "", link_text, flags=re.IGNORECASE)
                    if cleaned:
                        ferramentas_mencionadas.add(cleaned)
            for cls in css_classes.get("ferramenta_detalhe", []):
                if cls.startswith("h") and len(cls) <= 3:
                    for m in re.finditer(rf'<{cls}[^>]*>([A-Z][^<]+)</{cls}>', html):
                        ferramentas_mencionadas.add(m.group(1).strip())
                else:
                    pass
            for m in re.finditer(r'<b>([A-ZÀ-Ý][\wÀ-Ý]+(?:\s+[A-ZÀ-Ý][\wÀ-Ý]+){0,2})</b>', html):
                nome = m.group(1).strip()
                if 3 <= len(nome) <= 30:
                    ferramentas_mencionadas.add(nome)

            for nome in ferramentas_mencionadas:
                if len(nome) < 3 or nome.lower() in STOP_TERMS:
                    continue
                tool = _tool_por_nome(nome, idx)
                if not tool:
                    continue
                custo_max = tool.get("custo_max", 0) or 0
                if custo_max <= 0:
                    continue
                tags = tool.get("tag", [])
                alternativa = _tem_alternativa_gratis_nivel1(tags, nome, idx)
                if not alternativa:
                    continue
                card.warn(
                    f"Ferramenta '{nome}' tem versão paga (até US${custo_max}/mês) "
                    f"e existe alternativa gratuita nível 1 da mesma tag no catálogo: "
                    f"'{alternativa['nome']}' (tags: {', '.join(tags)}). "
                    f"Considere usar a versão gratuita a menos que o cliente já tenha "
                    f"a paga ou o requisito específico inviabilize a opção free. "
                    f"Regra em CORE/03-priorizacao.md: 'Suba de custo somente quando "
                    f'documentar qual limite ou requisito inviabilizou as opções '
                    f'anteriores.\''
                )

    # ── Seções: verifica anti-overlapping (04-secoes-relatorio.md) ──
    if not is_interno and tipo == "encorpado":
        # "Um gostinho" NÃO deve conter verbos de configuração
        gostinhos = re.findall(
            r'⚡ Um gostinho:</b> ([^<]+)',
            html
        )
        verbos_config = ["crie ", "configure ", "instale ", "vá em ", "acesse "]
        for g in gostinhos:
            g_lower = g.lower()
            for v in verbos_config:
                if v in g_lower:
                    card.warn(f"'⚡ Um gostinho' contém verbo de configuração '{v}': '{g[:80]}...'")
                    break

        # "Um gostinho" NÃO deve prometer tempo
        promessas_tempo = ["minuto", "segundo", "em 5 ", "em 10 ", "em 15 ", "leva "]
        for g in gostinhos:
            g_lower = g.lower()
            for p in promessas_tempo:
                if p in g_lower:
                    card.warn(f"'⚡ Um gostinho' promete tempo: '{g[:80]}...'")
                    break

        # "Rotina dia a dia" NÃO deve conter verbos de configuração
        routines = re.findall(
            r'Rotina dia a dia:</b></div>\s*<ol[^>]*>(.*?)</ol>',
            html, re.DOTALL
        )
        for r in routines:
            r_lower = r.lower()
            for v in verbos_config:
                if v in r_lower:
                    card.warn(f"'📋 Rotina dia a dia' contém verbo de configuração '{v}'")
                    break

    # ── Citações literais ──
    if not is_interno:
        quotes = re.findall(r"<blockquote[^>]*>", html)
        if tipo == "encorpado" and len(quotes) < 1:
            card.warn("Nenhum <blockquote> (citação literal) encontrado")
        if tipo == "sutil" and len(quotes) < 1:
            card.warn("Nenhum <blockquote> (citação literal) encontrado")

    # ── Links: verifica se contêm domínios (não são texto inventado) ──
    links = re.findall(r'href="([^"]+)"', html)
    for link in links:
        if link.startswith("http") and "//" in link:
            dominio = link.split("//")[1].split("/")[0]
            if "." not in dominio:
                card.warn(f"Link suspeito (domínio inválido): {link}")

    # ── Bônus de processo: verificar se não é genérico ──
    if not is_interno and tipo == "encorpado" and "Além das ferramentas" in html:
        bonus_section = html[html.find("Além das ferramentas"):html.find("Além das ferramentas") + 800]
        # Verifica se contém ao menos um termo concreto
        termos_concretos = ["experimento", "delegar", "suspender", "remover",
                           "subtração", "observar", "testar", "dia"]
        if not any(t in bonus_section.lower() for t in termos_concretos):
            card.warn("Seção de bônus pode estar genérica — sem termo concreto identificado")

    return card


def validar_reviewer_json(reviewer_json_path: str, html: str) -> ReportCard:
    """Valida o output do Revisor Factual contra o HTML gerado.
    
    Lê o JSON do revisor (ferramentas em tools_checked) e verifica:
    - Cada ferramenta com URL tem link correspondente no HTML
    - Se alguma ferramenta foi marcada como inexistente (http_status != 200)
    - Se há discrepâncias entre preços informados
    """
    card = ReportCard()

    if not os.path.exists(reviewer_json_path):
        card.erro(f"Arquivo do revisor não encontrado: {reviewer_json_path}")
        return card

    try:
        with open(reviewer_json_path) as f:
            reviewer = json.load(f)
    except (json.JSONDecodeError, Exception) as e:
        card.warn(f"Reviewer JSON inválido: {e}")
        return card

    # Verifica status do revisor
    status = reviewer.get("status", "unknown")
    if status == "blocked":
        card.erro("Revisor Factual retornou BLOCKED — corrigir antes de renderizar")
        for w in reviewer.get("warnings", []):
            if w.get("severity") == "🔴":
                card.erro(f"  Review: {w.get('issue', 'sem descrição')}")

    if status == "warnings":
        for w in reviewer.get("warnings", []):
            # Só reporta se não for duplicata de tools_checked
            tipo = w.get("type", "")
            if tipo in ("url_invalida", "ferramenta_inexistente", "preco_desatualizado"):
                continue  # tools_checked vai reportar com mais precisão
            card.warn(f"Review 🟡: {w.get('issue', 'sem descrição')}")

    # Verifica links das ferramentas
    html_links = re.findall(r'href="([^"]+)"', html)
    html_link_set = set(html_links)
    tools_warned_urls = set()  # evita warnings duplicados

    for tool in reviewer.get("tools_checked", []):
        tool_url = tool.get("url", "")
        tool_name = tool.get("name", tool_url)
        http_status = tool.get("http_status", 0)

        # Se a ferramenta tem URL e ela não aparece no HTML
        if tool_url and tool_url not in html_link_set and tool_url not in tools_warned_urls:
            card.warn(f"Ferramenta '{tool_name}' ({tool_url}) não encontrada nos links do HTML")
            tools_warned_urls.add(tool_url)

        # Se o link retornou erro
        if http_status and http_status >= 400:
            if tool_url not in tools_warned_urls:
                card.warn(f"Link da ferramenta '{tool_name}' retornou HTTP {http_status}: {tool_url}")
                tools_warned_urls.add(tool_url)
        elif http_status == 0 and tool_url and tool_url not in tools_warned_urls:
            card.warn(f"Link da ferramenta '{tool_name}' não pôde ser verificado: {tool_url}")
            tools_warned_urls.add(tool_url)

        # Se o plano gratuito não existe mais
        if tool.get("free_plan_available") is False:
            card.warn(f"Plano gratuito de '{tool_name}' não está mais disponível (segundo revisor)")

        # Se há nota de preço diferente
        if tool.get("price_note"):
            # Verifica se o preço no HTML é diferente do que o revisor encontrou
            price_html = re.findall(rf"{re.escape(tool_name)}[^<]*?R\$\s?[\d.,]+", html, re.IGNORECASE)
            if price_html:
                card.warn(f"Preço da ferramenta '{tool_name}' pode estar desatualizado. Revisor: {tool['price_note']}")

    return card


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 validate_report.py <arquivo.html> [--tipo sutil|encorpado|interno] [--reviewer-json <arquivo.json>]", file=sys.stderr)
        sys.exit(1)

    html_path = sys.argv[1]
    tipo = "encorpado"
    reviewer_json_path = None

    if "--tipo" in sys.argv:
        idx = sys.argv.index("--tipo")
        if idx + 1 < len(sys.argv):
            tipo = sys.argv[idx + 1]

    if "--reviewer-json" in sys.argv:
        idx = sys.argv.index("--reviewer-json")
        if idx + 1 < len(sys.argv):
            reviewer_json_path = sys.argv[idx + 1]

    card = validar(html_path, tipo)

    if reviewer_json_path:
        html = Path(html_path).read_text(encoding="utf-8")
        reviewer_card = validar_reviewer_json(reviewer_json_path, html)
        card.erros.extend(reviewer_card.erros)
        card.warnings.extend(reviewer_card.warnings)

    print(card.resumo())

    if not card.passed:
        sys.exit(1)
    if card.warnings:
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
