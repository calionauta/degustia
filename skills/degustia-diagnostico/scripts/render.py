#!/usr/bin/env python3
"""
render.py — Converte JSON validado em HTML do relatório.

Uso: python3 render.py <tipo:sutil|encorpado|interno> <input.json> [output.html]

Fluxo:
  1. Lê JSON do arquivo
  2. Valida contra schema Pydantic
  3. Carrega template HTML
  4. Substitui marcadores [[MARKER]] por valores do JSON via mapping explícito
  5. Processa blocos repetíveis (oportunidades, detalhamento)
  6. Escreve HTML final
"""

import json
import re
import sys
import os
from datetime import date
from enum import Enum
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n import resolver_labels, aplicar_lang, canonical  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
# Teto do transcript anexado (o anexo não passa pela validação do corpo).
MAX_TRANSCRIPT_BYTES = int(os.environ.get("DEGUSTIA_MAX_TRANSCRIPT_BYTES", "200000"))
TEMPLATES = {
    "sutil": SKILL_DIR / "assets" / "report-gratuito.html",
    "encorpado": SKILL_DIR / "assets" / "report-completo.html",
    "interno": SKILL_DIR / "assets" / "report-interno.html",
}


def carregar_template(tipo: str) -> str:
    path = TEMPLATES.get(tipo)
    if not path or not path.exists():
        sys.exit(f"ERRO: Template não encontrado para tipo '{tipo}': {path}")
    return path.read_text(encoding="utf-8")


def validar_com_schema(tipo: str, dados: dict) -> dict:
    ctx = {"idioma": (dados or {}).get("idioma") or "pt-BR"}
    if tipo == "encorpado":
        from schemas.report_encorpado import ReportEncorpado
        return ReportEncorpado.model_validate(dados, context=ctx).model_dump()
    elif tipo == "sutil":
        from schemas.report_sutil import ReportSutil
        return ReportSutil.model_validate(dados, context=ctx).model_dump()
    elif tipo == "interno":
        from schemas.nota_interna import NotaInterna
        return NotaInterna.model_validate(dados, context=ctx).model_dump()
    else:
        sys.exit(f"ERRO: Tipo desconhecido: {tipo}")


# ── Rótulos amigáveis de tag para o cliente (anti-jargão) ──
# A tag interna do catálogo (Wiki, CMS, Base...) é jargão de curadoria.
# No relatório, o badge mostra o rótulo amigável em pt-br.
# IMPORTANTE: todo valor de TipoFerramenta (schemas/report_encorpado.py) deve
# ter entrada EXPLÍCITA aqui — nunca depender do fallback silencioso
# (get(tipo, tipo)), que mascara tag nova não mapeada. Teste de sync em
# test_scripts.py cobre isso.
TIPO_ROTULO_AMIGAVEL = {
    "Wiki": "Documentação",
    "CMS": "Site",
    "Base": "Banco de dados",
    "Site": "Site",
    "E-commerce": "E-commerce",
    "Formulário": "Formulário",
    "Vídeo": "Reuniões online",
    "Automação": "Automação",
    "IA": "IA",
    "Atendimento": "Atendimento",
    "Agenda": "Agenda",
    "Agente": "Agente",
    "Orquestrador": "Orquestrador",
    "Gateway": "Gateway",
    "Pagamento": "Pagamento",
    "Dev": "Desenvolvimento",
    "SEO": "SEO",
    "Design": "Design",
    "Social": "Redes sociais",
    "Analytics": "Análise",
    "Transcrição": "Transcrição",
    "Pensamento": "Pensamento",
    "Marketing": "Marketing",
    "Sales": "Vendas",
}

# Rótulos EN (idioma != pt-BR). Chaves iguais às de TIPO_ROTULO_AMIGAVEL.
TIPO_ROTULO_AMIGAVEL_EN = {
    "Wiki": "Docs",
    "CMS": "Site",
    "Base": "Database",
    "Site": "Site",
    "E-commerce": "E-commerce",
    "Formulário": "Forms",
    "Vídeo": "Online meetings",
    "Automação": "Automation",
    "IA": "AI",
    "Atendimento": "Customer support",
    "Agenda": "Calendar",
    "Agente": "Agent",
    "Orquestrador": "Orchestrator",
    "Gateway": "Gateway",
    "Pagamento": "Payments",
    "Dev": "Development",
    "SEO": "SEO",
    "Design": "Design",
    "Social": "Social media",
    "Analytics": "Analytics",
    "Transcrição": "Transcription",
    "Pensamento": "Thinking",
    "Marketing": "Marketing",
    "Sales": "Sales",
}


def rotulo_amigavel_tipo(tipo: str, idioma: str = "pt-BR") -> str:
    """Converte a tag interna (ex.: Wiki) no rótulo exibido ao cliente (ex.: Documentação)."""
    if not tipo:
        return ""
    mapa = TIPO_ROTULO_AMIGAVEL if idioma == "pt-BR" else TIPO_ROTULO_AMIGAVEL_EN
    return mapa.get(tipo, tipo)


def _carregar_config_yaml() -> dict:
    """Lê references/config.yaml (fonte única de preços de serviço)."""
    import yaml as _yaml
    path = SKILL_DIR / "references" / "config.yaml"
    try:
        with open(path, encoding="utf-8") as f:
            return _yaml.safe_load(f) or {}
    except (OSError, _yaml.YAMLError):
        return {}


def _extrair_faixa_numerica(texto: str) -> Optional[list[float]]:
    """Extrai [min, max] de uma faixa tipo 'R$ 200–500/mês' ou 'R$ 200-500'."""
    if not texto:
        return None
    nums = re.findall(r"[\d.,]+", texto.replace("–", "-").replace("~", "-"))
    vals: list[float] = []
    for n in nums:
        n = n.replace(".", "").replace(",", ".")
        try:
            vals.append(float(n))
        except ValueError:
            continue
    if not vals:
        return None
    if len(vals) == 1:
        return [vals[0], vals[0]]
    # Pega a maior faixa contígua (ex.: '200-500' → min/max)
    return [min(vals), max(vals)]


def gerar_payback(tipo: str, dados: dict) -> str:
    """Calcula o retorno do investimento da curadoria em meses.

    Preço do serviço vem de references/config.yaml (servicos.estruturado.preco)
    — FONTE ÚNICA da verdade. ROI mensal vem de impacto.roi_liquido (faixa).
    O resultado é MESES/semanas (nunca exibe o preço do serviço no HTML).

    Retorna '' quando não dá pra calcular (sem preço numérico ou sem ROI).
    """
    if tipo != "encorpado":
        return ""
    cfg = _carregar_config_yaml()
    preco = (cfg.get("servicos", {}).get("estruturado", {}) or {}).get("preco")
    if not isinstance(preco, (int, float)) or preco <= 0:
        return ""
    roi = dados.get("impacto", {}).get("roi_liquido") or ""
    faixa = _extrair_faixa_numerica(roi)
    if not faixa or faixa[0] <= 0:
        return ""

    def _meses(valor: float) -> tuple[float, str]:
        """Retorna (magnitude_em_semanas, unidade) para evitar mostrar
        '1 a 3 meses' quando o cálculo dá 1 a 3 SEMANAS."""
        m = preco / valor
        if m < 1:
            return (round(m * 4.33), "semanas")
        return (round(m), "meses")

    min_m, min_u = _meses(faixa[1])  # ROI alto → menos tempo
    max_m, max_u = _meses(faixa[0])
    if min_u != max_u:
        # payback cai em unidades diferentes — converter tudo para semanas
        if min_u == "semanas" and max_u == "meses":
            min_s = min_m
            max_s = max_m * 4.33
            return f"cerca de {min_s:.0f} a {max_s:.0f} semanas"
        # outros casos improváveis
    if min_m == max_m:
        return f"menos de 1 semana" if min_m < 1 else (
            f"cerca de {min_m} {'semana' if min_u == 'semanas' and min_m == 1 else min_u[:-1]}"
        )
    if max_m < 1:
        return f"menos de 1 semana"
    return (
        f"cerca de {min_m} a {max_m} {max_u}"
    )


def _sem_acento(s: str) -> str:
    """Remove acentos (NFC→NFD→ASCII). Mesmo helper do schema."""
    from unicodedata import normalize
    return normalize("NFD", s).encode("ascii", "ignore").decode("ascii")


def _str_valor(valor) -> str:
    """Converte valor para string, tratando Enum corretamente."""
    if isinstance(valor, Enum):
        return str(valor.value)
    texto = str(valor)
    # Remove prefixos duplicados de contraste (template já tem "🌱 Simples:")
    texto = re.sub(r'^Alternativa mais simples:\s*', '', texto)
    return texto


def _limpar_aspas(texto) -> str:
    """Remove aspas tipográficas ou normais redundantes nas pontas,
    pois o CSS .ev-quote::before / ::after já insere as aspas visuais."""
    if texto is None:
        return ""
    t = _str_valor(texto).strip()
    return t.strip('“”"\' ')


def _custo_pt_br(valor, idioma: str = "pt-BR") -> str:
    """Normaliza custo para pt-br de exibição: 'Free' → 'Grátis'.

    A skill escreve o JSON com 'Free' (termo do catálogo/mercado), mas o
    relatório é pt-br. Regra UX round 2: 'em vez de usar termo free,
    deveria ser em português brasileiro'. Só o valor do custo muda —
    nomes de ferramenta (ex.: 'Airtable Free') ficam como estão.
    Para `idioma != pt-BR`, NÃO converte ('Free' permanece).
    """
    texto = _str_valor(valor)
    if not texto or idioma != "pt-BR":
        return texto
    # 'Free' isolado (custo puro) → 'Grátis'
    if texto.strip().lower() == "free":
        return "Grátis"
    # 'Free' seguido de unidade/faixa (ex.: 'Free (até 2.000 linhas)')
    texto = re.sub(r'(?i)\bFree\b', 'Grátis', texto)
    return texto


def _pronome_tratamento(cliente_nome: str) -> str:
    """Retorna o pronome de tratamento (2ª pessoa) — usado após preposição
    no template (ex.: "que ouvi de [[PRONOME_PROCESSO]]").

    Plural "vocês" quando o cliente_nome contém separador de nomes
    (" + ", " & ", " e ") indicando mais de uma pessoa. Senão, "você" singular.

    Nota: a SKILL.md também cita o caso "diagnóstico para uma empresa" (mesmo
    com um representante) como "vocês". Este helper cobre a heurística de
    separadores (suficiente para os transcripts reais); o Revisor Contextual
    pode flagar desvio se a SKILL apontar para outro sinal.
    """
    nome = (cliente_nome or "")
    if any(sep in nome for sep in (" + ", " & ", " e ")):
        return "vocês"
    return "você"


def _formatar_nomes_cliente(cliente_nome: str) -> str:
    """Formata o nome do cliente na capa (pt-br).

    Formato (regra da SKILL.md, sem Oxford comma):
    - 1 pessoa: só o nome.
    - 2 pessoas: "A & B".
    - 3+ pessoas: "A, B & C" (vírgula + espaço entre as primeiras, " & " antes
      da última).

    Tolera separadores comuns no input ("+", " e ", " & ", ",") e normaliza.
    Se o input parece ser um nome de empresa (não contém separador de pessoas
    com nomes próprios, ex.: "Degustia"), retorna como está.
    """
    if not cliente_nome:
        return cliente_nome or ""
    s = cliente_nome.strip()
    # Divide em separadores comuns de lista de pessoas.
    import re
    partes = [p.strip() for p in re.split(r"\s+(?:\+|e|&|,)\s+", s) if p.strip()]
    if len(partes) <= 1:
        return s  # nome único (pessoa ou empresa) — sem alteração
    if len(partes) == 2:
        return f"{partes[0]} & {partes[1]}"
    # 3+: vírgula entre as primeiras, " & " antes da última
    return ", ".join(partes[:-1]) + " & " + partes[-1]


def _solucao_com_ferramenta(solucao: str, ferramenta: str, verbo: str = "com",
                            url: str = "") -> str:
    """Retorna a solução com a ferramenta em destaque, SEM duplicar.

    O template hardcodava '[[SOLUCAO_RECOMENDADA]] com
    <b>[[FERRAMENTA_RECOMENDADA]]</b>', mas a solucao já cita a ferramenta
    ('Configure o WhatsApp Business com Respostas Rapidas...') → saída
    '...com <b>WhatsApp Business</b>' redundante.

    Regra: se a solucao JÁ menciona a ferramenta (substring case/acento-
    insensitive, tolerando sufixo entre parênteses — ex. 'Google Agenda
    (Agendamento de horários)'), retorna só a solucao. Se não menciona,
    adiciona ' com <b>Ferramenta</b>' (encorpado) / ' usando <b>Ferramenta</b>'
    (sutil) para a ferramenta sempre aparecer.

    Se `url` for fornecida, o nome da ferramenta vira link para o site dela
    (requisito UX: nome clicável, mantendo o estilo .opp-sol b var(--accent)).
    """
    sol = _str_valor(solucao).strip()
    fer = _str_valor(ferramenta).strip()
    if not sol or not fer:
        return sol
    # Nome-base sem o parêntese de contexto ('Google Agenda (Agendamento de
    # horários)' → 'Google Agenda'); fallback pro nome completo.
    base = re.split(r"\s*\(", fer, maxsplit=1)[0].strip() or fer
    alvo = " " + _sem_acento(sol).lower() + " "
    for candidato in (base, fer):
        fold = _sem_acento(candidato).lower().strip()
        if fold and fold in alvo:
            resultado = sol
            # Sutil: a frase já é completa e o template não fornece ponto.
            # Garante um único ponto final quando a solução não tem.
            if verbo == "usando" and not resultado.rstrip().endswith("."):
                resultado += "."
            return resultado
    # Remove pontuação final da solução antes de anexar o verbo (evita
    # '...fluxo completo. com <b>Notion</b>'), e reaplica o ponto final no
    # sutil (template dele não fornece).
    sol_sem_ponto = sol.rstrip(".!? ")
    if url:
        fer_html = f'<b><a href="{url}" target="_blank" rel="noopener">{fer}</a></b>'
    else:
        fer_html = f"<b>{fer}</b>"
    resultado = f"{sol_sem_ponto} {verbo} {fer_html}"
    if verbo == "usando":
        resultado += "."
    return resultado


def _mes_ano_atual_pt_br(idioma: str = "pt-BR") -> str:
    """Mês/ano atual curto (pt-br 'ago/2026' ou EN 'Aug/2026'). Sempre dinâmico —
    o relatório nunca deve exibir data hardcoded do template.
    """
    from datetime import date
    if idioma == "pt-BR":
        MESES = ["jan", "fev", "mar", "abr", "mai", "jun",
                 "jul", "ago", "set", "out", "nov", "dez"]
    else:
        MESES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                 "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    hoje = date.today()
    return f"{MESES[hoje.month - 1]}/{hoje.year}"


def _url_ferramenta_catalogo(nome: str) -> str:
    """URL da ferramenta no catálogo (index.json) para linkar o nome.

    Usado para tornar o nome da ferramenta clicável (requisito UX) tanto na
    recomendação da oportunidade quanto no 'Mão na massa'. Se a ferramenta
    não estiver no catálogo, retorna '' (nome sem link).
    """
    try:
        from schemas.report_encorpado import carregar_index_ferramentas
    except ImportError:
        return ""
    idx = carregar_index_ferramentas()
    nome_norm = _sem_acento(nome).strip().lower()
    for t in idx.get("ferramentas", []):
        if _sem_acento(t.get("nome", "")).strip().lower() == nome_norm:
            return t.get("url", "") or ""
    return ""


def _extrair_valor(dados: dict, caminho: str):
    """Pega valor de um caminho tipo 'oportunidades.0.dor'."""
    partes = caminho.split(".")
    atual = dados
    for parte in partes:
        if isinstance(atual, dict):
            if parte not in atual:
                return None
            atual = atual[parte]
        elif isinstance(atual, list):
            try:
                idx = int(parte)
                if idx < 0 or idx >= len(atual):
                    return None
                atual = atual[idx]
            except ValueError:
                return None
        else:
            return None
    return atual


def montar_mapa_marcadores(tipo: str, dados: dict) -> dict[str, str]:
    """Constrói dict mapeando cada marcador [[FOO]] ao seu valor final.

    Usa FIELD_MAP_* para saber qual caminho do schema cada marcador representa.
    Para blocos repetíveis, usa BLOCK_MAP_* para gerar N cópias indexadas.
    """
    from schemas.report_encorpado import MARKER_MAP_ENCORPADO, BLOCK_MAP_ENCORPADO
    from schemas.report_sutil import MARKER_MAP_SUTIL, BLOCK_MAP_SUTIL
    from schemas.nota_interna import MARKER_MAP_INTERNO, BLOCK_MAP_INTERNO

    if tipo == "encorpado":
        field_map = MARKER_MAP_ENCORPADO
        block_map = BLOCK_MAP_ENCORPADO
    elif tipo == "sutil":
        field_map = MARKER_MAP_SUTIL
        block_map = BLOCK_MAP_SUTIL
    elif tipo == "interno":
        field_map = MARKER_MAP_INTERNO
        block_map = BLOCK_MAP_INTERNO
    else:
        field_map = {}
        block_map = {}

    marcadores = {}

    # 1. Marcadores simples (field_map direto)
    for marker, caminho in field_map.items():
        valor = _extrair_valor(dados, caminho)
        if valor is not None:
            v = _str_valor(valor)
            # Formata o nome do cliente na capa (pt-br: vírgula entre itens,
            # " & " antes do último, sem Oxford comma). Tolera separadores comuns
            # no input ("+", " e ", " & ", ",").
            if marker in ("NOME_DO_CLIENTE_OU_EMPRESA", "CLIENTE"):
                v = _formatar_nomes_cliente(v)
            marcadores[marker] = v

    # 2. Blocos repetíveis: gerar marcadores indexados
    for bloco_nome_template, (caminho_array, mapeamentos) in block_map.items():
        arr = _extrair_valor(dados, caminho_array)
        if not isinstance(arr, list):
            continue
        for idx, item in enumerate(arr):
            for tmpl_marker_template, schema_suffix in mapeamentos:
                caminho_item = f"{caminho_array}.{idx}{schema_suffix}"
                valor = _extrair_valor(dados, caminho_item)
                before, after = tmpl_marker_template.split("{i}", 1)
                marcador = f"{before}{idx}{after}"
                # Rótulo amigável para badges de tipo (Wiki->Documentação, etc.)
                if "TIPO" in tmpl_marker_template.upper() and isinstance(valor, str):
                    valor = rotulo_amigavel_tipo(valor, dados.get("idioma") or "pt-BR")
                # Custo em pt-br: 'Free' → 'Grátis' (nunca altera nome de tool)
                if "CUSTO" in tmpl_marker_template.upper() and not isinstance(valor, list):
                    valor = _custo_pt_br(valor, dados.get("idioma") or "pt-BR")
                # Solução + ferramenta da MESMA oportunidade/ganho: monta com
                # dedup — se a solucao já cita a ferramenta, NÃO repete
                # ('...com <b>Ferramenta</b>' redundante).
                # Encorpado: SOLUCAO_RECOMENDADA_{i} → verbo "com".
                # Sutil: SOLUCAO_{i} → verbo "usando".
                if (tmpl_marker_template.upper().startswith("SOLUCAO_RECOMENDADA")
                        or tmpl_marker_template.upper().startswith("SOLUCAO")):
                    ferramenta = _extrair_valor(dados, f"{caminho_array}.{idx}.ferramenta") or ""
                    verbo = "com" if "RECOMENDADA" in tmpl_marker_template.upper() else "usando"
                    url = _url_ferramenta_catalogo(ferramenta)
                    marcadores[marcador] = _solucao_com_ferramenta(
                        _str_valor(valor), ferramenta, verbo, url
                    )
                    continue
                # Nome da ferramenta no "Mão na massa": linka para o primeiro
                # link verificado do detalhamento (se houver) — o nome vira
                # clicável sem precisar de texto extra.
                if tmpl_marker_template.upper().startswith("NOME_FERRAMENTA"):
                    idx = int("".join(ch for ch in marcador if ch.isdigit()) or 0)
                    links = _extrair_valor(dados, f"detalhamento.{idx}.links")
                    nome = _str_valor(valor) if valor else ""
                    url = ""
                    if isinstance(links, list) and links and links[0]:
                        url = links[0]
                    elif nome:
                        url = _url_ferramenta_catalogo(nome)
                    if nome and url:
                        marcadores[marcador] = (
                            f'<a href="{url}" target="_blank" rel="noopener">{nome}</a>'
                        )
                    else:
                        marcadores[marcador] = nome
                    continue
                # Mês/ano de verificação: se o JSON não trouxe, usa o mês/ano
                # ATUAL (nunca data hardcoded do template/schema).
                if tmpl_marker_template.upper().startswith("MES_ANO_VERIFICACAO"):
                    valor_str = _str_valor(valor) if valor else ""
                    marcadores[marcador] = valor_str or _mes_ano_atual_pt_br(dados.get("idioma") or "pt-BR")
                    continue
                # ENCAIXE_BLOCO é um campo removido do relatório — o componente
                # "Onde entra no seu processo" confunde mais do que ajuda. O
                # marcador permanece no template para não quebrar
                # compatibilidade, mas sempre é renderizado como string vazia.
                # O schema mantém `encaixe_fluxo` opcional para registro interno.
                if "ENCAIXE_BLOCO" in tmpl_marker_template.upper():
                    marcadores[marcador] = ""
                    continue
                # Cross-array: "por que esta ferramenta" (conexao_caso) e a
                # evidência ("O que foi dito") vivem em detalhamento — que é PARALELO
                # a oportunidades (MESMA ordem/quantidade, validado no schema).
                # O bloco opp renderiza aqui, mas lê de detalhamento.{idx}.
                if "CONEXAO_CASO_OPP" in tmpl_marker_template.upper():
                    idx = int("".join(ch for ch in marcador if ch.isdigit()) or 0)
                    texto = _extrair_valor(dados, f"detalhamento.{idx}.conexao_caso")
                    marcadores[marcador] = _str_valor(texto) if texto else ""
                    continue
                if "EVIDENCIA_OPP" in tmpl_marker_template.upper():
                    idx = int("".join(ch for ch in marcador if ch.isdigit()) or 0)
                    trechos = _extrair_valor(dados, f"detalhamento.{idx}.evidencia")
                    if isinstance(trechos, list):
                        quotes = "\n".join(
                            f'<blockquote class="ev-quote">{_limpar_aspas(q)}</blockquote>'
                            for q in trechos if q and _limpar_aspas(q)
                        )
                        marcadores[marcador] = quotes
                    else:
                        marcadores[marcador] = ""
                    continue
                # Formatação especial para listas
                if isinstance(valor, list):
                    # ROTINA_PASSOS → <li>...</li> (sem <ol> — o template já tem)
                    if "PASSOS" in tmpl_marker_template.upper() or "passos" in caminho_item:
                        items_html = "\n".join(f"<li>{p}</li>" for p in valor if p)
                        marcadores[marcador] = items_html if items_html else ""
                    # LINKS → <a href="url">url</a>
                    elif "links" in caminho_item.lower() or "LINKS" in tmpl_marker_template:
                        links_html = " · ".join(
                            f'<a href="{l}">{l.replace("https://", "").replace("http://", "").rstrip("/")}</a>'
                            for l in valor if l
                        )
                        marcadores[marcador] = links_html if links_html else ""
                    # EVIDENCIA → mini-quotes empilhadas (cada trecho com aspas próprias via CSS)
                    elif "EVIDENCIA" in tmpl_marker_template.upper() or "evidencia" in caminho_item.lower():
                        quotes = "\n".join(
                            f'<blockquote class="ev-quote">{_limpar_aspas(q)}</blockquote>'
                            for q in valor if q and _limpar_aspas(q)
                        )
                        marcadores[marcador] = quotes if quotes else ""
                    # FLUXO_FERRAMENTAS → chips (badges pequenos)
                    elif "FERRAMENTAS" in tmpl_marker_template.upper():
                        chips = "".join(
                            f'<span class="flux-chip">{f}</span>' for f in valor if f
                        )
                        marcadores[marcador] = chips if chips else ""
                    else:
                        marcadores[marcador] = ", ".join(_str_valor(v) for v in valor if v)
                else:
                    marcadores[marcador] = _str_valor(valor) if valor is not None else ""

    return marcadores


def gerar_diagrama_fluxo(
    fluxo_atual: list[dict], *, greenfield: bool = False
) -> str:
    """Gera o diagrama CSS puro do processo ATUAL do cliente.

    Recebe os dados JÁ VALIDADOS pelo schema (nunca texto livre da LLM).
    Cada etapa vira uma caixa com badge de tipo visual:
      - confirmado: ✓ "Você me contou" (sólido)
      - lacuna:     ? "Algo entre os passos" (tracejado + nota de hipóteses)
      - duvida:     ! "Dúvida" (contorno + nota de hipóteses)

    Se ``greenfield=True`` (fluxo futuro/planejado, sem etapas confirmadas),
    o badge e a nota de cada etapa são omitidos — o intro já explica que o
    processo ainda não existe, e repetir "Pelo que entendi, vocês descreveram
    o fluxo desejado" em CADA etapa é redundante e antecipa informação que
    o relatório vai revelar nas Oportunidades.

    Diagrama 100% CSS: flex com setas → entre etapas; em mobile colapsa
    para coluna (o template já tem @media 640px que quebra grids em 1 coluna).

    A nota de lacuna/duvida NÃO usa prefixo "Não assumimos:" (soa IA); o
    badge visual + borda tracejada já marcam a natureza do passo.
    """
    if not fluxo_atual:
        return ""

    TIPO_LABEL = {
        "confirmado": ("✓", "Você me contou"),
        "lacuna": ("?", "Algo entre os passos"),
        "duvida": ("!", "Dúvida"),
    }

    etapas_html = []
    for i, etapa in enumerate(fluxo_atual):
        # model_dump() do Pydantic pode deixar Enum objects — normaliza p/ str
        tipo = _str_valor(etapa.get("tipo", "confirmado")).lower()
        if tipo not in TIPO_LABEL:
            tipo = "confirmado"
        icon, label = TIPO_LABEL[tipo]
        titulo = _str_valor(etapa.get("titulo", ""))
        detalhe = _str_valor(etapa.get("detalhe") or "")
        ferramentas = etapa.get("ferramentas") or []

        chips = "".join(
            f'<span class="flux-chip">{_str_valor(f)}</span>' for f in ferramentas if f
        )
        # Bloco de ferramentas com label honesta: cobre tanto o caso em que o
        # cliente USA a ferramenta naquele passo quanto o caso em que JÁ USOU
        # em projetos passados (referência). Ferramentas futuras/recomendadas
        # NÃO vão aqui — vão na Oportunidade. A label naturalmente exclui
        # "vai usar" e força a LLM a colocar a futura na recomendação, não no
        # flow. Esconde o bloco inteiro se não houver chips (CSS :empty).
        tools_block = (
            f'<div class="flux-tools"><span class="flux-tools-label">'
            f'Usa ou já usou nesse tipo de etapa:</span> {chips}</div>'
            if chips else ''
        )

        # Greenfield: todo o fluxo é planejado (o intro já explica);
        # omitir badge e note para não poluir nem antecipar informação.
        nota = ""
        if tipo in ("lacuna", "duvida") and detalhe and not greenfield:
            nota = f'<div class="flux-note">{detalhe}</div>'

        show_badge = tipo in ("lacuna", "duvida") and not greenfield

        etapas_html.append(
            f'<div class="flux-step flux-{tipo}">'
            + (f'<div class="flux-badge">{icon} {label}</div>' if show_badge else '')
            + f'<div class="flux-title">{titulo}</div>'
            + f'{tools_block}'
            + f"{nota}"
            + f"</div>"
        )

    # Seta entre etapas
    corpo = ""
    for i, etapa_html in enumerate(etapas_html):
        if i > 0:
            corpo += '<div class="flux-arrow" aria-hidden="true">→</div>'
        corpo += etapa_html

    return (
        '<div class="flux-diagram" role="list" aria-label="Como você trabalha hoje">'
        f"{corpo}"
        "</div>"
    )


def expandir_blocos(tipo: str, html: str, dados: dict) -> str:
    """Expande blocos <!-- REPETÍVEL: NOME -->.

    Encontra o bloco, clona N vezes (N do array de dados),
    substitui [[MARKER]] interno por [[MARKER_INDEXADO]].
    """
    from schemas.report_encorpado import BLOCK_MAP_ENCORPADO
    from schemas.report_sutil import BLOCK_MAP_SUTIL
    from schemas.nota_interna import BLOCK_MAP_INTERNO
    if tipo == "encorpado":
        block_map = BLOCK_MAP_ENCORPADO
    elif tipo == "sutil":
        block_map = BLOCK_MAP_SUTIL
    elif tipo == "interno":
        block_map = BLOCK_MAP_INTERNO
    else:
        block_map = {}

    for bloco_nome_template, (caminho_array, mapeamentos) in block_map.items():
        padrao = rf"<!--\s*REPETÍVEL:\s*{bloco_nome_template}.*?-->(.*?)<!--\s*/REPETÍVEL\s*-->"
        match = re.search(padrao, html, re.DOTALL)
        if not match:
            continue

        arr = _extrair_valor(dados, caminho_array)
        if not isinstance(arr, list):
            html = html.replace(match.group(0), "")
            continue

        if len(arr) == 0:
            html = html.replace(match.group(0), "")
            continue

        bloco_raw = match.group(1)
        blocos = []
        for idx in range(len(arr)):
            bloco = bloco_raw
            for tmpl_marker_template, schema_suffix in mapeamentos:
                before, after = tmpl_marker_template.split("{i}", 1)
                # Constrói marcador original: remove underscore na junção
                if after == "":
                    marcador_original = f"[[{before.rstrip('_')}]]"
                else:
                    marcador_original = f"[[{before}{after}]]"
                marcador_indexado = f"[[{before}{idx}{after}]]"
                bloco = bloco.replace(marcador_original, marcador_indexado)
            blocos.append(bloco)

        html = html.replace(match.group(0), "\n".join(blocos))

    return html


def _filter_upsell_sections(html: str, mode: str) -> str:
    return re.sub(
        r'<section data-upsell="(concierge|projeto)">.*?</section>',
        lambda match: match.group(0) if mode in (match.group(1), "ambos") else "",
        html,
        flags=re.DOTALL,
    )


def renderizar(tipo: str, dados: dict, output_path: str = None) -> str:
    dados_validados = validar_com_schema(tipo, dados)
    html = carregar_template(tipo)
    html = resolver_labels(html, (dados or {}).get("idioma"))
    html = aplicar_lang(html, (dados or {}).get("idioma"))
    if tipo == "encorpado":
        html = _filter_upsell_sections(html, dados_validados["upsell_mode"])

    # Expande blocos repetíveis (substitui [[MARKER]] → [[MARKER_0]], [[MARKER_1]], etc.)
    html = expandir_blocos(tipo, html, dados_validados)

    # Monta mapa de todos os marcadores para seus valores finais
    marcadores = montar_mapa_marcadores(tipo, dados_validados)

    # Pós-processamento ANTES da substituição geral: matriz (<ul><li>)
    for marker_base, campo in [("MATRIZ_GANHOS", "ganhos_rapidos_matriz"),
                                ("MATRIZ_PROJETOS", "projetos_maiores_matriz")]:
        items = dados_validados.get(campo, [])
        if items:
            items_html = "".join(
                f'<li style="margin-bottom:4px;">{item}</li>' for item in items
            )
            ul_html = f'<ul style="margin-top:10px;font-size:.88rem;padding-left:18px;opacity:.9;">{items_html}</ul>'
            html = html.replace(f"[[{marker_base}]]", ul_html)
        else:
            html = html.replace(f"[[{marker_base}]]", "")

    # Diagrama do fluxo atual (gerado dos dados validados — nunca texto livre)
    fluxo_html = gerar_diagrama_fluxo(
        dados_validados.get("fluxo_atual") or [],
        greenfield=bool(dados_validados.get("fluxo_atual_e_processo_desejado")),
    )
    html = html.replace("[[FLUXO_ATUAL]]", fluxo_html)

    # Payback: calculado do config.yaml (fonte única do preço) ÷ ROI — não é
    # estimativa da LLM. Substitui [[PAYBACK]] antes da varredura de marcadores.
    payback = gerar_payback(tipo, dados_validados)
    html = html.replace("[[PAYBACK]]", payback)
    html = html.replace(
        "[[PAYBACK_HOOK]]",
        f"e se paga em {payback}" if payback else "",
    )

    # Mês/ano atual (pt-br) para o rodapé de verificação — NUNCA hardcoded.
    # Mês/ano + pronomes de tratamento: pt-BR flexiona você/vocês; EN usa "you".
    _idioma = canonical(dados.get("idioma"))
    html = html.replace("[[MES_ANO_ATUAL]]", _mes_ano_atual_pt_br(_idioma))
    if _idioma != "pt-BR":
        html = html.replace("[[PRONOME_PROCESSO]]", "you")
        html = html.replace("[[CITE_CITACAO]]", "what you said in the conversation")
        html = html.replace("[[PRONOME_CITE]]", "you")
    else:
        html = html.replace(
            "[[PRONOME_PROCESSO]]",
            _pronome_tratamento(dados.get("cliente_nome", "")),
        )
        # Citação flexionada: "você disse" (singular) / "vocês disseram" (plural)
        _eh_plural = _pronome_tratamento(dados.get("cliente_nome", "")) == "vocês"
        html = html.replace(
            "[[CITE_CITACAO]]",
            "o que vocês disseram na conversa" if _eh_plural
            else "o que você disse na conversa",
        )
        html = html.replace(
            "[[PRONOME_CITE]]",
            "vocês" if _eh_plural else "você",
        )

    # Substitui no HTML
    for marker, valor in marcadores.items():
        # Ferramentas do plano de ação: "Carrd + Kiwify" → multi-tag
        if marker.endswith("_FERRAMENTA"):
            partes = [f.strip() for f in str(valor).split("+") if f.strip()]
            ferramentas_html = " ".join(f"<b>{f}</b>" for f in partes)
            html = html.replace(f"[[{marker}]]", ferramentas_html)
        else:
            html = html.replace(f"[[{marker}]]", _str_valor(valor))

    # LABEL_SERVICO: fonte única é config.yaml.servicos.<tipo>.label_relatorio
    # (fonte da verdade). O JSON.label_servico é fallback se config não tiver
    # o label para este tipo (evita inconsistência entre site e report).
    cfg = _carregar_config_yaml()
    tipo_servico = tipo  # 'encorpado' | 'sutil' | 'interno'
    if tipo_servico in ("encorpado", "sutil"):
        cfg_label = ((cfg.get("servicos") or {}).get(
            {"encorpado": "estruturado", "sutil": "sutil"}.get(tipo_servico, "")
        ) or {}).get("label_relatorio")
        if cfg_label:
            # Traduz o nome do serviço por locale (ex.: "Curadoria Encorpada" →
            # "Complete Curation" em en-US). pt-BR = identidade.
            from i18n import carregar_pack
            html = html.replace("[[LABEL_SERVICO]]", carregar_pack(dados.get("idioma")).get(cfg_label, cfg_label))

    # Remove quadrante vazio "Projetos maiores" da matriz
    items = dados_validados.get("projetos_maiores_matriz", [])
    if not items or (len(items) == 1 and "Nada identificado" in str(items[0])):
        padrao = r'(<div class="quad[^"]*">\s*<div class="qn">Projetos maiores.*?</div>\s*</div>)'
        match = re.search(padrao, html, re.DOTALL)
        if match:
            html = html.replace(match.group(1), "")

    # Citação opcional (Sutil): sem citacao_literal, remove o bloco inteiro
    # (nada de caixa vazia). O template traz <!-- CITACAO --> ... <!-- /CITACAO -->.
    if tipo == "sutil" and not dados_validados.get("citacao_literal"):
        html = re.sub(r'<!--\s*CITACAO\s*-->.*?<!--\s*/CITACAO\s*-->', "", html, flags=re.DOTALL)

    # Remove seções opcionais com marcador vazio (bônus de processo, etc.)
    if dados_validados.get("bonus_processo") is None:
        # Âncora no comentário <!-- BÔNUS: PROCESSO E CULTURA --> (não no
        # <section> genérico): o primeiro <section> sem id é o Sumário, que
        # vem ANTES da sec-fluxo — '<section>.*?Além das ferramentas' comia
        # a sec-fluxo inteira junto (diagrama sumia com bônus null).
        padrao = r'(<!--\s*BÔNUS: PROCESSO E CULTURA.*?</section>)'
        match = re.search(padrao, html, re.DOTALL)
        if match:
            html = html.replace(match.group(1), "")

    # Remove seções comentadas com conteúdo vazio (template interno)
    # Seções marcadas como <!-- NOME -->...<!-- /NOME --> onde o conteúdo
    # entre as tags tem [[NOME_RESIDUAL]] ou está vazio
    secao_padrao = r'<!--\s*([A-Z_]+)\s*-->.*?<!--\s*/\1\s*-->'
    for m in list(re.finditer(secao_padrao, html, re.DOTALL)):
        conteudo = m.group(0)
        # Se contém marcador residual não preenchido, remove
        if re.search(r'\[\[[A-Z_]+\]\]', conteudo):
            html = html.replace(conteudo, '')

    # Remove QUALQUER marcador [[ ]] residual substituindo por string vazia
    # Isso é seguro porque marcadores legítimos já foram substituídos
    html = re.sub(r'\[\[[A-Z_0-9]+\]\]', '', html)

    # Remove alternativas vazias (slot null → marcadores vazios → bloco com
    # <span class="opp-alt-desc"></span> e "Custo: None"). Cobre também a
    # própria opção equivalente quando null (mesma estrutura de bloco).
    def _alt_vazia(bloco: str) -> bool:
        m = re.search(r'<span class="opp-alt-desc">(.*?)</span>', bloco, re.DOTALL)
        return (not m) or (m.group(1).strip() == "")

    # ATENÇÃO ao padrão de abertura: usar `opp-alt[^>]*` também casa com o
    # wrapper `<div class="opp-alts">` e com `<div class="opp-alts-title">`,
    # engolindo o título da seção junto (regressão: opções equivalentes null
    # comiam wrapper + "Alternativas" das demais oportunidades).
    # A abertura é exata: `<div class="opp-alt">` ou `<div class="opp-alt
    # opp-alt-equiv">`.
    html = re.sub(
        r'<div class="opp-alt(?: opp-alt-equiv)?">.*?</div>\s*</div>',
        lambda m: "" if _alt_vazia(m.group(0)) else m.group(0),
        html,
        flags=re.DOTALL,
    )
    # Se todas as alternativas foram removidas, remove a seção "Alternativas"
    # inteira (safety net — schema exige ≥1 alternativa, então é improvável).
    html = re.sub(
        r'<div class="opp-alts">\s*<div class="opp-alts-title">Alternativas</div>\s*</div>',
        '',
        html,
        flags=re.DOTALL,
    )

    # Remove .opp-evidence sem nenhuma .ev-quote (evidencia opcional vazia)
    html = re.sub(
        r'<div class="opp-evidence">\s*<div class="ev-label">O que foi dito</div>\s*</div>',
        '',
        html,
    )

    # Mini-encaixes vazios (encaixe_fluxo null na oportunidade)
    html = re.sub(
        r'<div class="encaixe"[^>]*>\s*<div class="encaixe-label">Onde entra no seu processo</div>\s*</div>',
        '',
        html,
    )

    # Configuração vazia (configuracao_passos null/empty) — a LLM nem sempre
    # preenche configuração per-tool (segue dica_rapida); o card não deve mostrar a
    # seção "Configuração:" sem conteúdo. Remove o div quando o <ol> interno
    # está vazio (não tem <li>).
    html = re.sub(
        r'<div class="detail-config">\s*<b>🔧 Configuração:</b>\s*<ol>\s*</ol>\s*</div>',
        '',
        html,
    )

    # Remove seção de fluxo atual sem diagrama (fluxo_atual null)
    # A regex só remove quando o conteúdo NÃO tem .flux-diagram (diagrama vazio).
    # Detecta presença de flux-diagram NO BODY (exclui CSS do <style>).
    body_start = html.find('<body>')
    body_html = html[body_start:] if body_start >= 0 else html
    tem_fluxo = bool(re.search(r'flux-diagram', body_html))
    html = re.sub(
        r'<section id="sec-fluxo">.*?</section>',
        lambda m: "" if "flux-diagram" not in m.group(0) else m.group(0),
        html,
        flags=re.DOTALL,
    )
    # Remove link "Seu processo" do TOC quando não há seção de fluxo
    if not tem_fluxo:
        html = re.sub(
            r'\s*<li><a href="#sec-fluxo">Seu processo</a></li>',
            '', html
        )

    # Remove .after-item vazios (template tem 3 fixos 01/02/03; schema permite 2-3
    # itens em "depois"). Um item vazio tem .txt sem texto (só <br><span></span>).
    def _after_item_vazio(item: str) -> bool:
        m = re.search(r'<div class="txt">(.*?)</div>', item, re.DOTALL)
        if not m:
            return True
        txt = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        return not txt

    html = re.sub(
        r'<div class="after-item">.*?</div></div>',
        lambda m: "" if _after_item_vazio(m.group(0)) else m.group(0),
        html,
        flags=re.DOTALL,
    )

    # Verifica marcadores residuais (deve ser 0 após o sub acima)
    pendentes = re.findall(r"\[\[([A-Z_0-9]+)\]\]", html)
    if pendentes:
        print(f"AVISO: {len(pendentes)} marcadores não preenchidos:", file=sys.stderr)
        for p in pendentes[:10]:
            print(f"  [[{p}]]", file=sys.stderr)

    # NFC normalization: LLMs às vezes emitem texto decomposto (é como 'e' +
    # combining accent). Normaliza o HTML final para NFC (pré-composto) —
    # garante acentos visíveis e busca/validação consistentes.
    from unicodedata import normalize as _unicode_normalize
    html = _unicode_normalize("NFC", html)

    # Gera nome do arquivo se não especificado
    if not output_path:
        hoje = date.today().isoformat()
        if tipo == "interno":
            slug = re.sub(r"[^a-zA-Z0-9]", "-", dados_validados.get("titulo", "nota").lower()).strip("-")
            slug = slug[:60]
        else:
            slug = dados_validados.get("cliente_nome", "cliente").split("·")[0].strip()
            slug = re.sub(r"[^a-zA-Z0-9]", "-", slug.lower()).strip("-")
        saida_dir = Path.cwd() / "relatorios"
        saida_dir.mkdir(parents=True, exist_ok=True)
        output_path = str(saida_dir / f"{hoje}-{slug}-{tipo}.html")

    # Ajusta caminho para absoluto
    if not os.path.isabs(output_path):
        output_path = os.path.abspath(output_path)

    Path(output_path).write_text(html, encoding="utf-8")
    return output_path


# ────────────── anexo: transcript da entrevista ──────────────
# O transcript NUNCA entra no relatório validado (o validador varre o HTML e
# rejeitaria falas que contivessem padrões proibidos). Por isso ele é anexado
# DEPOIS do render/validação, como segundo documento autocontido. O relatório
# ganha apenas uma linha de acesso (sem nenhum texto do entrevistado).


def anexar_transcript(html: str, transcript_md: str, rotulo: str | None = None,
                      idioma: str | None = None, max_bytes: int | None = None) -> str:
    """Anexa o transcript ao relatório sem tocar no corpo validado.

    Injeta `<meta name="degustia:transcript">` (payload fiel ao transcript, para o
    assistente do usuário extrair como arquivo), um link de acesso e a seção
    `#sec-conversa` com o diálogo escapado. Devolve o HTML inalterado quando não
    há transcript (relatórios sem conversa seguem válidos e idênticos).
    """
    import html as _html

    if not transcript_md or not transcript_md.strip():
        return html
    if "</body>" not in html:
        print("AVISO: HTML sem </body> — transcript não anexado", file=sys.stderr)
        return html

    # Guarda de tamanho: o anexo não passa pela validação do corpo, então sem um
    # teto um texto gigante entra no relatório sem ninguém olhar. Trunca pela
    # frente (o fim é onde estão o consentimento e o fechamento) e AVISA — o
    # silêncio aqui faria o usuário pensar que recebeu a conversa inteira.
    limite = MAX_TRANSCRIPT_BYTES if max_bytes is None else max_bytes
    bruto = transcript_md.encode("utf-8")
    truncado = False
    if limite and len(bruto) > limite:
        corte = bruto[-limite:]
        if b"\n" in corte:                      # não começa no meio de uma linha
            corte = corte[corte.index(b"\n") + 1:]
        transcript_md = corte.decode("utf-8", errors="ignore")
        truncado = True

    # Escapa `--` (proibido em comentário XML/HTML) para o payload poder viajar
    # em atributo; não altera uma letra do texto em si.
    payload = transcript_md.replace("--", "‑‑")
    marcador = os.urandom(16).hex()
    permissao = ("fullscreen; download=allow; clipboard-write;"
                 " unload=allow; geolocation=(self 'https://degustia.com.br')")
    conversa = _html.escape(_recortar_frontmatter(transcript_md))
    idioma = _idioma_da_secao(idioma, payload)
    rotulo = rotulo or ("Read the full conversation" if idioma == "en" else "Ver a conversa completa")
    ancora_txt = "↳ " + rotulo

    # Remove o fechamento do template e reemite no fim (o render não reescreve o
    # <head>, então os metadados entram aqui, logo depois de <head>).
    corpo = re.sub(r"</body>\s*</html>\s*$", "", html.rstrip())

    # O anexo entra DENTRO de `.page` (é ele que carrega o padding e a largura do
    # relatório) e a operação é exatamente reversível: removendo o anexo, o
    # documento volta a ser o original, byte a byte. O ponto de inserção é o
    # último `</div>` — o que fecha `.page` — resolvido só no fim, depois de
    # todas as edições no documento.

    # Linha no sumário: a última do TOC é "O que pode vir depois"; a conversa
    # entra logo depois dela. Sem TOC reconhecível, vai só o link no fim.
    corpo = corpo.replace(
        '<li><a href="#sec-vir-depois">',
        f'<li><a href="#sec-conversa">{_html.escape(rotulo)}</a></li>'
        '\n        <li><a href="#sec-vir-depois">',
        1,
    )

    acesso = (
        f'<meta name="degustia:transcript" content="anchor:{marcador}">\n'
        "<style>\n"
        ".conversa-wrap{margin-top:26px;text-align:center;font-size:.86rem;}\n"
        ".conversa-wrap a:hover{border-bottom-color:var(--accent);}\n"
        ".conversa-wrap a{color:var(--accent);text-decoration:none;border-bottom:1px solid var(--accent);}\n"
        ".conversa{border-top:1px solid var(--line);}\n"
        ".conversa-corpo{white-space:pre-wrap;font-family:var(--sans);font-size:.85rem;"
        "line-height:1.6;opacity:.84;margin:0;}\n"
        ".conversa-aviso{display:block;font-size:.78rem;opacity:.7;font-style:italic;"
        "margin-bottom:10px;}\n"
        "@media print{.conversa{break-before:page;}}\n"
        "</style>\n"
    )

    # Botão de impressão/PDF: fica no fim do documento, escondido na impressão.
    # O script é 100% autocontido — sem rede, sem tracking.
    rotulo_pdf = "Salvar em PDF" if idioma == "pt-BR" else "Save as PDF"
    botao_pdf = (
        '<div class="pdf-wrap">'
        '<button type="button" onclick="window.print()">'
        + rotulo_pdf
        + "</button></div>\n"
        "<style>.pdf-wrap{margin:18px 0 24px;text-align:center;}\n"
        ".pdf-wrap button{font:inherit;font-size:.86rem;padding:9px 16px;border-radius:999px;"
        "border:1px solid var(--line);background:var(--bg-alt);color:var(--accent);cursor:pointer;}\n"
        "@media print{.pdf-wrap,.conversa-wrap{display:none;}}\n"
        "</style>\n"
    )
    sub = "A entrevista que originou esta curadoria" if idioma == "pt-BR" \
        else "The interview behind this curation"
    if truncado:
        aviso = ("O início da conversa foi omitido para caber no relatório." if idioma == "pt-BR"
                 else "The beginning of the conversation was omitted to fit the report.")
        conversa = f'<span class="conversa-aviso">{_html.escape(aviso)}</span>\n' + conversa
    documento = (
        f'<div class="conversa-wrap"><a href="#sec-conversa">{_html.escape(ancora_txt)}</a></div>\n'
        f'<section id="sec-conversa" class="pad conversa" data-permission="{permissao}">\n'
        f'<div class="sec-head"><div class="eyebrow">{_html.escape(sub)}</div>'
        f"<h2>{_html.escape(rotulo)}</h2></div>\n"
        f'<pre id="transcript-conteudo" class="conversa-corpo" lang="{idioma}">{conversa}</pre>\n'
        "</section>\n"
    )
    # Reemite o fechamento que o template deixa aberto (ele renderiza sem parser).
    # Injeta logo depois do `<head>` (preservando a quebra de linha original):
    # assim, removendo o bloco, o documento volta a ser exatamente o de antes.
    corpo = re.sub(r"(<head[^>]*>\n)", lambda m: m.group(1) + acesso, corpo, count=1)
    fecho = re.search(r"</div>\s*$", corpo)
    if not fecho:
        print("AVISO: HTML sem `.page` fechado — anexo vai no fim do arquivo", file=sys.stderr)
        return corpo + documento + botao_pdf + "\n</body>\n</html>\n"
    return (corpo[: fecho.start()] + documento + botao_pdf
            + corpo[fecho.start():] + "</body>\n</html>\n")


def _recortar_frontmatter(transcript_md: str) -> str:
    """Remove o YAML de frontmatter (apresentação) do transcript anexado."""
    if not transcript_md.startswith("---"):
        return transcript_md.strip()
    linhas = transcript_md.splitlines()
    for i in range(1, len(linhas)):
        if linhas[i].strip() == "---":
            return "\n".join(linhas[i + 1:]).strip()
    return transcript_md.strip()


def _idioma_da_secao(idioma: str | None, payload: str) -> str:
    """Idioma da seção da conversa: o do relatório (fonte) ou, sem ele, o do texto."""
    if idioma:
        return "en" if str(idioma).lower().startswith("en") else "pt-BR"
    return "en" if _detectar_en(payload) else "pt-BR"


def _detectar_en(transcript_md: str) -> bool:
    """Achado simples de idioma EN para o atributo lang (best-effort, não bloqueia)."""
    comuns_en = (" the ", " you ", " and ", " with ", " how ", " what ")
    amostra = " " + transcript_md.lower() + " "
    return sum(1 for p in comuns_en if p in amostra) >= 3


def main():
    if len(sys.argv) < 3:
        print("Uso: python3 render.py <sutil|encorpado|interno> <input.json> [output.html] [--transcript ARQUIVO]", file=sys.stderr)
        sys.exit(1)

    tipo = sys.argv[1]
    input_path = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else None
    transcript_path = None
    if "--transcript" in sys.argv:
        pos = sys.argv.index("--transcript")
        transcript_path = sys.argv[pos + 1] if len(sys.argv) > pos + 1 else None

    if not os.path.exists(input_path):
        sys.exit(f"ERRO: Arquivo não encontrado: {input_path}")

    with open(input_path) as f:
        dados = json.load(f)

    caminho = renderizar(tipo, dados, output_path)
    if transcript_path:
        if not os.path.exists(transcript_path):
            print(f"AVISO: transcript não encontrado: {transcript_path}", file=sys.stderr)
        else:
            html = Path(caminho).read_text(encoding="utf-8")
            html = anexar_transcript(html, Path(transcript_path).read_text(encoding="utf-8"),
                                     idioma=dados.get("idioma"))
            Path(caminho).write_text(html, encoding="utf-8")
    tipo_label = {"sutil": "Relatório Sutil", "encorpado": "Relatório Encorpado", "interno": "Nota interna"}
    print(f"✅ {tipo_label.get(tipo, 'Output')} salvo em:\n{caminho}")


if __name__ == "__main__":
    main()
