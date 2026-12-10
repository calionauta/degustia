from pydantic import BaseModel, Field, field_validator, model_validator, ValidationInfo
from typing import Literal, Optional, Self
from enum import Enum
import re
import json
from pathlib import Path

# Palavras comuns do pt-BR que aparecem legitimamente no corpo do relatório.
# Nomes de empresa reais as contêm ("Vende Mais", "Pet Shop", "Você Coach");
# o validator de nome próprio ignora tokens que sejam stopwords para não
# gerar falso positivo. Nomes próprios reais (Ana, João e Maria) continuam
# sendo checados.
NOME_PROPRIO_STOPWORDS = {
    "voce", "voces", "mais", "menos", "pet", "cliente", "clientes", "casa",
    "vende", "venda", "vendas", "cresce", "crescer", "feliz", "bicho",
    "shop", "coach", "consultoria", "transforme", "transformar", "encanto",
    "genérico", "generico", "ecommerce", "comercio", "comércio", "negocio",
    "negocio", "negócios", "negocios", "empresa", "empresas", "grupo",
    "instituto", "associacao", "associação", "agencia", "agência", "studio",
    "estudio", "estúdio", "solucoes", "soluções", "tecnologia", "digital",
    "marketing", "servicos", "serviços", "produtos", "educacao", "educação",
    "saude", "saúde", "beleza", "moda", "food", "tech", "pro", "plus",
    "max", "super", "mega", "top", "north", "south", "leste", "oeste",
    "norte", "sul", "vale", "city", "town", "center", "centro", "prime",
    "premium", "expert", "master", "lab", "labs", "club", "clube", "academy",
    "academia", "escola", "colegio", "colégio", "universidade", "faculdade",
}


def _sem_acento(s: str) -> str:
    """Remove acentos de uma string (para comparar stopwords).

    NFC antes de NFD garante que caracteres pré-compostos (é, ç) e
    decompostos (e + combining accent) sejam normalizados da mesma forma —
    o LLM às vezes emite texto NFD/NFD-híbrido; sem NFC o match de substrings
    e stopwords falha silenciosamente.
    """
    from unicodedata import normalize
    return normalize("NFD", normalize("NFC", s)).encode("ascii", "ignore").decode("ascii")


def _fold_substring(titulo: str, valor: str) -> bool:
    """Match por substring (case/acento-insensitive) em qualquer direção.

    'Você anota o pedido num caderno' casa com 'anota o pedido' (valor ∈ título)
    e com 'Você anota o pedido num caderno completo' (título ∈ valor). Usado
    para validar que encaixe_fluxo referencia etapas reais do fluxo_atual.
    """
    t = _sem_acento(titulo).lower().strip()
    v = _sem_acento(valor).lower().strip()
    if not t or not v:
        return False
    return v in t or t in v


# Palavras de alta frequência do pt-BR ignoradas no overlap de alternativas
# (artigos, preposições, verbos de ação genéricos). Evita falso positivo:
# "Use Airtable Free com view Kanban" vs "Use Airtable Free com view Kanban".
STOPWORDS_ALTERNATIVA = {
    "o", "a", "os", "as", "um", "uma", "de", "do", "da", "dos", "das",
    "em", "no", "na", "nos", "nas", "com", "sem", "por", "para", "ao",
    "use", "usar", "usando", "e", "ou", "que", "se", "ja", "já", "vai",
    "uma", "muito", "mais", "menos", "tambem", "também", "so", "só",
    "agora", "depois", "voce", "você", "seu", "sua", "seus", "suas",
    "do", "pro", "pra", "nao", "não", "esta", "está", "ficar", "fazer",
    "ter", "tem", "qual", "como", "onde", "quando",
}


def _tokens_significativos(texto: str) -> set[str]:
    """Tokens significativos de um texto (sem stopwords pt-BR, sem acento).

    Usado para detectar alternativas que só repetem a recomendação: se a
    alternativa usa a MESMA ferramenta E o MESMO vocabulário da solução,
    ela não agrega nada — deve diferenciar em ferramenta, configuração,
    estratégia ou integração.
    """
    tokens = set()
    for t in re.split(r"[^A-Za-zÀ-ú0-9]+", _sem_acento(texto).lower()):
        t = t.strip()
        if len(t) < 3 or t in STOPWORDS_ALTERNATIVA:
            continue
        tokens.add(t)
    return tokens


def _overlap_tokens(a: set[str], b: set[str]) -> float:
    """Fração dos tokens de `a` presentes em `b` (Jaccard-like, direção a→b)."""
    if not a:
        return 0.0
    return len(a & b) / len(a)


def _tokens_nome_proprio(cliente_nome: str) -> list[str]:
    """Tokens de cliente_nome que representam nome próprio (não stopword)."""
    out = []
    for t in re.split(r"[^A-Za-zÀ-ú]+", cliente_nome):
        if len(t) < 3 or not t[0].isupper():
            continue
        if _sem_acento(t.lower()) in NOME_PROPRIO_STOPWORDS:
            continue
        out.append(t)
    return out


# Termos em inglês com tradução de uso corrente no Brasil que NÃO podem
# aparecer na PROSA do relatório (campos de texto livre). Nomes de produto
# do catálogo (ex.: "n8n self-host", "Cal.com self-host") são exceção — só
# valem como tool_nome/ferramenta, nunca em descrição.
PROSA_ANGLICISMOS = {
    "self-host", "self-hosted", "self host", "self hosted",
    " scheduling", "preview", "repurposing",
    "onboarding",
    "database", "relational database",
}


def _prosa_tem_anglicismo(texto: str) -> Optional[str]:
    """Retorna o termo anglicista encontrado na prosa (ou None).

    Case/acento-insensitive. Ex.: "use Baserow self-host em VPS" → 'self-host'.
    Não dispara em nomes de produto que contenham "self-host" quando o termo
    faz parte do tool_nome — isso é validado separadamente (só tool_nome
    aceita, nunca descricao).
    """
    if not texto:
        return None
    t = " " + _sem_acento(texto).lower() + " "
    for termo in PROSA_ANGLICISMOS:
        if termo in t:
            return termo.strip()
    return None


# ── Prosa em INGLÊS (idioma != pt-BR): anti-slop próprio ──────────────────
# Regras equivalentes às do pt-BR, para o relatório não virar texto genérico
# de IA em inglês. Universal: travessão (—) é marca de IA nos dois idiomas.
PROSA_EN_BUZZWORDS = (
    "elevate", "unlock", "seamless", "seamlessly", "leverage", "delve",
    "game-changer", "game changer", "cutting-edge", "cutting edge",
    "streamline", "harness", "tapestry", "next level", "fast-paced",
    "supercharge", "revolutionize", "synergy", "effortless", "robust",
    "empower", "unleash",
)


def _prosa_en_ruim(texto: str) -> Optional[str]:
    """Regras anti-slop para prosa em inglês (retorna o motivo ou None).

    Usado quando `idioma` != pt-BR — dá um padrão real de qualidade em vez de
    simplesmente desligar os validadores pt-BR.
    """
    if not texto:
        return None
    if "—" in texto:
        return "em dash (—)"
    t = texto.lower()
    for termo in PROSA_EN_BUZZWORDS:
        if re.search(rf"(?<![a-z]){re.escape(termo)}(?![a-z])", t):
            return f"AI buzzword '{termo}'"
    if re.search(r"\bthe (client|customer)\b", t):
        return "third person ('the client'/'the customer')"
    return None


# ACENTUAÇÃO: detector baseado em DENSIDADE, não em lista de palavras.
# Lista fixa de palavras é frágil (impossível cobrir todo o pt-br) — em vez
# disso, pt-br natural tem uma densidade esperada de caracteres acentuados
# (á é í ó ú â ê ô ã õ à ç). Um texto razoável (>= 40 chars) SEM NENHUM
# caractere acentuado é quase certamente erro de geração da LLM (ela perde
# acentos ao serializar JSON).
# Limiar: prosa >= 40 chars deve ter >= 1 caractere acentuado. Textos curtos
# (labels, títulos de 1 palavra) podem legitimamente não ter acento.
ACENTUADOS_PT = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ")


def _prosa_sem_acentuacao(texto: str) -> bool:
    """True se a prosa parece ter perdido a acentuação (zero acentos em texto longo).

    Usado apenas como VALIDAÇÃO SUAVE nos testes (não bloqueia o schema):
    lista de palavras é frágil e densidade gera falso positivo em fixtures.
    A garantia principal de acentuação é a INSTRUÇÃO na SKILL + o Revisor
    Contextual no Passo 5.15 — não regex no schema.
    """
    if not texto:
        return False
    if len(texto) < 40:
        return False
    return not any(ch in ACENTUADOS_PT for ch in texto)


# Padrões de TEMPO DE CONFIGURAÇÃO/SETUP na prosa — o que a LLM deve evitar.
# A economia de tempo (ROI: "economiza 3h/semana") é legítima e NÃO é checada
# aqui; o alvo é tempo de IMPLEMENTAÇÃO/configuração ("configura em 1 dia",
# "leva 2 horas para montar", "setup em 30 min"). LLMs erram estimativas de
# esforço — guardrail rejeita.
#
# Distinção crítica (ago/2026): tempo de COMPENSAÇÃO/SETTLEMENT de plataforma
# de pagamento ("boleto compensa em 2 dias", "PIX na hora") é FAT da
# ferramenta, não estimativa de configuração — esses são PERMITIDOS quando o
# contexto deixa claro (compensação/liquidação/saque). Ver
# _prosa_tem_tempo_configuracao() abaixo.

# Palavras que, precedendo um tempo genérico, confirmam que é SETUP/IMPLEMENTAÇÃO
# (estimativa da LLM — proibida). A busca olha 60 chars antes do tempo.
SETUP_CONTEXT_WORDS = [
    "configurar", "configura", "configure", "configuracao",
    "montar", "monta", "monte", "montagem",
    "instalar", "instala", "instale", "instalacao",
    "implementar", "implementa", "implemente", "implementacao",
    "setup ", "implantar", "implantacao",
    "demorar", "demora", "demore", "demorou",
    "aproximadamente ", "cerca de ", "mais ou menos ",
]

# Palavras que, precedendo um tempo genérico, confirmam que é
# COMPENSAÇÃO/SETTLEMENT da plataforma (FATO documentado — permitido).
# A busca olha 60 chars antes do tempo. Se presente, ALLOW.
# IMPORTANTE: palavras sem acento — _sem_acento() normaliza o texto.
SETTLEMENT_CONTEXT_WORDS = [
    "boleto", "pix", "compensa", "compensacao",
    "liquidacao", "liquidar", "liquida",
    "saque", "antecipacao", "antecipar",
    "recebimento", "recebe", "receber",
    "cartao", "debito", "transferencia",
]

# Padrões SEMPRE proibidos (são de configuração diretos, sem ambiguidade).
PADROES_TEMPO_CONFIG_DIRETOS = [
    "configura em ", "configure em ", "configuração em ", "configurar em ",
    "setup em ", "setup de ", "de setup ",
    # NOTA: "leva " / "levam " sozinhos NÃO estão aqui — falso-positivo em
    # "leva ao checkout" / "levam à página" (verbo levar = conduzir, não tempo).
    # Só os qualificados ou com duração explícita são marcados.
    "leva cerca de ", "leva uns ", "leva mais ou menos ",
    "leva 2 horas", "leva 3 horas", "leva 4 horas",
    "em 10 min", "em 15 min", "em 20 min", "em 30 min", "em 45 min",
    "em 5 min", "em 1 hora", "em 2 horas", "em 3 horas", "em 4 horas",
    "leva um dia", "leva uma semana", "leva 1 dia",
    "leva 2 dias", "leva 3 dias", "leva 1 semana",
    "dias com dev", "horas com dev", "1 semana com dev", "semanas com dev",
]

# Padrões genéricos de tempo — só proibidos quando o contexto é de configuração
# (ou ambíguo, safe default). Settlement context = ALLOW.
PADROES_TEMPO_CONFIG_GENERICOS = [
    " em 1 dia ", " em 2 dias ", " em 3 dias ", " em 5 dias ",
    " em 1 semana ", " em 2 semanas ",
]


def _prosa_tem_tempo_configuracao(texto: str) -> Optional[str]:
    """Retorna o padrão de tempo de configuração encontrado, ou None.

    Distingue:
      - Padrões de configuração diretos (sempre rejeitados: "configura em", "setup em")
      - Padrões genéricos ("em N dias") — só rejeitados se o contexto
        ANTES (últimos 60 chars) for de configuração. Se for de compensação
      (boleto, pix, compensa), é FATO da ferramenta → ALLOW.
      - Sem contexto claro → rejeita (safe default).

    Exemplo:
      - "configura em 1 dia" → flag "configura em" (configuração-direta)
      - "boleto compensa em 2 dias" → None (settlement context, allow)
      - "setup em 30 min" → flag "setup em" (setup-direto)
      - "em 2 dias" sem contexto → flag (safe default)
    """
    if not texto:
        return None
    t = " " + _sem_acento(texto).lower() + " "

    # 1. Setup-diretos: sempre flag
    for pat in PADROES_TEMPO_CONFIG_DIRETOS:
        if pat in t:
            return pat.strip()

    # 2. Genéricos: checar contexto
    for pat in PADROES_TEMPO_CONFIG_GENERICOS:
        if pat in t:
            idx = t.index(pat)
            # últimos 60 chars antes do padrão
            preceding = t[max(0, idx - 60):idx]
            # settlement context → ALLOW (None)
            if any(ctx in preceding for ctx in SETTLEMENT_CONTEXT_WORDS):
                continue
            # configuração context → FLAG
            if any(ctx in preceding for ctx in SETUP_CONTEXT_WORDS):
                return pat.strip()
            # sem contexto claro → FLAG (safe default)
            return pat.strip()

    return None


# Padrões de 3ª PESSOA na prosa do corpo — o relatório fala COM o cliente
# ('você', 'seu', 'sua'), nunca DELE ('o cliente', 'ele', 'dela', 'deles').
# Citações LITERAIS do transcript (evidencia, citacao_dor) são exceção: são
# fala do cliente e podem conter 3ª pessoa legitimamente — a checagem roda
# só nos campos de texto livre listados no walker de prosa.
PADROES_TERCEIRA_PESSOA = [
    "o cliente ", " do cliente", "O cliente ", " a cliente ", " da cliente",
    " ele ", " ela ", " deles ", " delas ", " dele ", " dela ",
]


def _prosa_tem_terceira_pessoa(texto: str) -> Optional[str]:
    """Retorna o padrão de 3ª pessoa encontrado na prosa (ou None).

    Case/acento-insensitive, com espaços nas bordas para não pegar substrings
    de palavras (ex.: 'dele' dentro de 'modelo' não dispara).
    """
    if not texto:
        return None
    t = " " + _sem_acento(texto).lower() + " "
    for pat in PADROES_TERCEIRA_PESSOA:
        if pat in t:
            return pat.strip()
    return None


def _prosa_tem_travessao(texto: str) -> Optional[str]:
    """Retorna trecho com travessão (—, U+2014) na prosa (ou None).

    Travessão é marca de texto gerado por IA; o relatório usa ponto final ou
    vírgula. EXCEÇÃO: faixas numéricas usam – (en dash, U+2013), que é
    obrigatório e NÃO é travessão. Esta função só detecta o U+2014.
    """
    if not texto:
        return None
    idx = texto.find("\u2014")
    if idx == -1:
        return None
    inicio = max(0, idx - 35)
    fim = min(len(texto), idx + 36)
    return texto[inicio:fim].replace("\n", " ")


# Marcadores de hedge (linguagem interpretativa) — afirmações categóricas
# sobre passado/futuro do workflow do cliente exigem um destes.
_HEDGES_RE = re.compile(
    r"\b(?:pelo que entendi|acho que|parece(?:\s+que)?|pode(?:\s+ser)?|"
    r"provavelmente|pode ser que)\b|\bvale\b"
)

# Afirmações categóricas do workflow do cliente (passado/futuro) que exigem
# hedge — a LLM infere passado/futuro do transcript; reporte como interpretação,
# nunca como fato categórico.
_PADROES_CATEGORICOS_CLIENTE = re.compile(
    # 'já' ACENTUADO de propósito: a função não normaliza acentos (ver docstring
    # abaixo) e texto real escreve 'já'. A versão anterior usava 'ja' sem acento
    # e a alternativa ficava MORTA — o teste que a cobria passava por outra
    # alternativa ('ainda não está construído') do mesmo texto, escondendo o
    # furo. Mesmo raciocínio em 'irão'.
    r"\bvocê(?:s)?\s+j[áa]\s+(?:fizeram?|tinham|usavam?|construíram?|havia|tinha pronto|utilizavam?)\b"
    r"|\bvocê(?:s)?\s+(?:fizeram|usaram|construíram|tinham)\b"
    r"|\bvocê(?:s)?\s+(?:v[ãa]o|ir[ãa]o)\s+(?:precisar?|construir?|usar?|ter|montar|fazer|continuar)\b"
    r"|\bvai\s+(?:ser|ter|fazer|precisar|construir|montar|usar|continuar)\b"
    r"|\bainda\s+não\s+(?:está|foi|será|era|foram)\b"
    r"|\bnão\s+(?:está|foi|era|foram)\s+construí\w*\b",
    re.IGNORECASE,
)


def _prosa_tem_assertion_categorica_de_cliente_sem_hedge(texto: str) -> Optional[str]:
    """Afirmação categórica sobre passado/futuro do workflow do cliente sem
    marcador de hedge. A LLM infere passado/futuro do transcript; reporte
    como INTERPRETAÇÃO, não como fato categórico. Usado em `dor`,
    `resultado_esperado`, `dor_principal`. O presente factual (do transcript)
    não exige hedge — só passado/futuro do cliente."""
    if not texto:
        return None
    # Não stripamos acentos: os padrões abaixo usam formas acentuadas
    # (vão, você, construíram...) que casam com o texto original
    # (lower-cased). Os hedges (pelo que entendi, acho, parece, pode,
    # vale, provavelmente) não têm acentos, então casam em ambos.
    t = texto.lower()
    m = _PADROES_CATEGORICOS_CLIENTE.search(t)
    if not m:
        return None
    if _HEDGES_RE.search(t):
        return None
    return m.group(0)


def _registro_pessoal(texto: str) -> tuple[int, int]:
    """Conta ocorrências de 'você' e 'vocês' (word boundary, sem acento).

    Registro misturado no MESMO relatório é marca de texto gerado por IA:
    o schema exige UM registro consistente (regra na SKILL.md: 'você' por
    padrão; 'vocês' só com 2+ pessoas do cliente na conversa ou empresa).
    """
    t = _sem_acento(texto or "").lower()
    voce = len(re.findall(r"\bvoce\b", t))
    voces = len(re.findall(r"\bvoces\b", t))
    return voce, voces


# Allowlist de infinitivos irregulares que NÃO terminam em -ar/-er/-ir/-or.
# (A maioria dos irregulares — Fazer, Dizer, Trazer, Poder, Querer, etc. — já
# bate o pattern porque terminam em -er/-ir; só 'Pôr' precisa de allowlist
# explícita porque o 'r' final é precedido por 'ô' e não por 'o'.)
_INFINITIVOS_IRREGULARES = {"pôr", "por"}


def _validar_inicio_infinitivo(texto: str, contexto: str = "campo") -> None:
    """Garante que `texto` começa com verbo no **modo infinitivo** pt-br.

    Lança ValueError com mensagem didática se detectar imperativo ou início
    não-verbo (substantivo, nome próprio, etc.). Regra da SKILL.md (regra de
    ouro transversal): 'A recomendação deve SEMPRE começar com verbo no
    Infinitivo e NUNCA no Imperativo.'

    Detecção (cobre +99% dos casos pt-br; falsos positivos são raros):
      - Verbos regulares no infinitivo terminam em **-ar**, **-er**, **-ir**
        ou **-or** (cobre 'Pôr').
      - O 2ª-pessoa-do-imperativo (tu/você) dos verbos regulares termina em
        **-a** (verbo -er/-ir) ou **-e** (verbo -ar) precedido pela vogal
        temática — portanto o primeiro token NÃO bate o pattern se for
        imperativo: 'Crie', 'Substitua', 'Organize', 'Use', 'Exporte' ficam
        de fora.
      - O pattern aceita o token inicial se terminar em -ar/-er/-ir/-or,
        OU se for um infinitivo irregular da allowlist.

    Por que rejeita gerúndio e particípio: 'Criando' / 'Criado' no início
    também destoam (proposta de ação, não descrição de estado) — ambos
    falham o pattern porque não terminam em -ar/-er/-ir/-or.
    """
    if not texto:
        return
    texto_strip = texto.strip()
    if not texto_strip:
        return
    # Extrai o primeiro token significativo: ignora aspas, números,
    # pontuação inicial. Pega até o primeiro espaço, vírgula, dois-pontos
    # ou exclamação.
    match = re.match(r"^[\W\d_]*([^\s,;:!?\.]+)", texto_strip, re.UNICODE)
    if not match:
        return
    primeiro = match.group(1)
    # Tokens com 3+ chars são verbais curtos ou longos (verbos têm pelo menos
    # 3 letras em pt-br: 'Ir', 'Pôr', 'Dar', 'Ver', 'Criar', 'Usar', etc.).
    # Tokens mais curtos (artigos 'A', 'O', 'E', preposições 'De', 'Em',
    # 'Pra', contrações 'Na', 'No') não são verbos — não aplicar a regra.
    if len(primeiro) < 3:
        return
    termina_inf = bool(re.search(r"(?:ar|er|ir|or)$", primeiro, re.IGNORECASE))
    irregular = primeiro.lower() in _INFINITIVOS_IRREGULARES
    if termina_inf or irregular:
        return
    # Não é infinitivo — provavelmente imperativo de 2ª pessoa ou
    # substantivo. Mensagem aponta o nome gramatical certo (modo infinitivo
    # vs modo imperativo) e dá exemplos de reescrita.
    raise ValueError(
        f"{contexto}: deve começar com verbo no **Infinitivo** "
        f"(modo infinitivo: 'Criar', 'Substituir', 'Exportar'…) e NUNCA no "
        f"**Imperativo** ('{primeiro}' soa como imperativo de 2ª pessoa). "
        f"Reescreva iniciando com o infinitivo. Erros típicos: 'Crie' → "
        f"'Criar', 'Substitua' → 'Substituir', 'Organize' → 'Organizar', "
        f"'Use' → 'Usar', 'Exporte' → 'Exportar', 'Monte' → 'Montar'. "
        f"Recebido: '{texto[:80]}…'"
    )


# ── Helpers compartilhados (também usados em report_sutil.py) ──
SKILL_DIR = Path(__file__).resolve().parent.parent
INDEX_JSON_PATH = SKILL_DIR / "references" / "ferramentas" / "index.json"

# Cache de módulo para evitar recarregar index.json em cada validação
_INDEX_CACHE: Optional[dict] = None


def carregar_index_ferramentas() -> dict:
    """Carrega references/ferramentas/index.json (cache em módulo).

    Returns dict com chaves 'ferramentas' (lista) e 'tags' (mapa).
    Em caso de erro de leitura, retorna dict vazio (validators ficam no-op,
    evitando quebrar a skill se o índice for renomeado/removido).
    """
    global _INDEX_CACHE
    if _INDEX_CACHE is not None:
        return _INDEX_CACHE
    try:
        if INDEX_JSON_PATH.exists():
            with open(INDEX_JSON_PATH, encoding="utf-8") as f:
                _INDEX_CACHE = json.load(f)
                return _INDEX_CACHE
    except (json.JSONDecodeError, OSError):
        pass
    _INDEX_CACHE = {"ferramentas": [], "tags": {}}
    return _INDEX_CACHE


def _tool_por_nome(nome: str) -> Optional[dict]:
    """Busca ferramenta no índice por nome (case-insensitive, tolerante a acentos)."""
    idx = carregar_index_ferramentas()
    nome_norm = nome.lower().strip()
    for t in idx.get("ferramentas", []):
        if t.get("nome", "").lower().strip() == nome_norm:
            return t
    return None


def _tem_alternativa_gratis_nivel1(tags: list[str], excluir_nome: str) -> Optional[dict]:
    """Retorna a primeira ferramenta nível 1 com plano_free=True que cubra qualquer tag."""
    idx = carregar_index_ferramentas()
    for t in idx.get("ferramentas", []):
        if t.get("nivel") != 1:
            continue
        if not t.get("plano_free"):
            continue
        if t.get("nome", "").lower() == excluir_nome.lower():
            continue
        t_tags = set(t.get("tag", []))
        if any(tag in t_tags for tag in tags):
            return t
    return None


def _custo_string_e_pago(custo_str: str) -> bool:
    """Detecta se string de custo indica valor pago > 0 (R$, US$, etc.)."""
    if not custo_str:
        return False
    s = custo_str.lower()
    # Marcadores de gratuito / sem custo
    if any(marca in s for marca in ["grátis", "gratis", "free", "r$ 0", "us$ 0", "$ 0", "zero"]):
        return False
    # Padrões R$ N ou US$ N com N > 0
    m = re.search(r"(?:r\$|us\$|\$)\s*(\d+[\d.,]*)", s)
    if m:
        num = re.sub(r"[.,]", "", m.group(1))
        try:
            return int(num) > 0
        except ValueError:
            return False
    return False


# Hedge de conversão cambial chutada ("cerca de R$ 100", "equivale a R$...").
# Regra SKILL.md [Preços]: preço na MOEDA OFICIAL, nunca convertido por conta
# própria (cotação oscila; hardcode desatualiza). Conversão inventada sempre
# vem com hedge ("cerca de", "aproximadamente"...) — preço oficial ou pricing
# BR real se escreve exato. Por isso o hedge + R$ é o sinal: R$ puro é
# legítimo (pricing BR, orçamento do cliente em reais) e NÃO é barrado.
_CONVERSAO_CAMBIAL_RE = re.compile(
    r"\b(?:cerca de|aproximadamente|aprox\.?|equivale(?:m)? a|"
    r"em torno de|algo como|na casa de)\s*r\$",
    re.IGNORECASE,
)


def _tem_conversao_cambial_inventada(texto: str) -> str | None:
    """Devolve o trecho que denuncia conversão chutada, ou None."""
    if not texto:
        return None
    m = _CONVERSAO_CAMBIAL_RE.search(texto)
    return m.group(0) if m else None


def _tags_para_ferramenta(nome_ferramenta: str) -> list[str]:
    """Resolve tags de uma ferramenta via index.json."""
    t = _tool_por_nome(nome_ferramenta)
    return t.get("tag", []) if t else []


# ── Mapas de marcadores para o render.py ──
# MARKER_MAP_ENCORPADO: marcador [[FOO]] → caminho no schema (ex.: "oportunidades.0.dor")
MARKER_MAP_ENCORPADO = {
    # Capa — novos nomes + compatibilidade com nomes antigos do template
    "LABEL_SERVICO": "label_servico",
    "TITULO": "titulo_curto",
    "NOME_DO_CLIENTE_OU_EMPRESA": "cliente_nome",
    "CLIENTE": "cliente_nome",
    "DATA": "data",
    "TIPO_DE_NEGOCIO": "tipo_negocio",
    "TIPO_NEGOCIO": "tipo_negocio",
    "FOCO_PRINCIPAL": "foco_principal",
    "FOCO": "foco_principal",
    # Resumo — novos + compatibilidade
    "DOR_PRINCIPAL_EM_2_A_4_FRASES": "dor_principal",
    "DOR": "dor_principal",
    "RESULTADO_ESPERADO_EM_2_A_4_FRASES": "resultado_esperado",
    "RESULTADO": "resultado_esperado",
    "FAIXA_HORAS_ex_4-7 h": "faixa_horas_semana",
    "HORAS": "faixa_horas_semana",
    "CITACAO_DOR_CENTRAL": "citacao_dor",
    "CITACAO": "citacao_dor",
    # Matriz — marcadores diretos para o template (formatação feita no render.py)
    "MATRIZ_GANHOS": "ganhos_rapidos_matriz",
    "MATRIZ_PROJETOS": "projetos_maiores_matriz",
    # Diagrama de fluxo atual — marcador direto (HTML gerado no render.py)
    "FLUXO_ATUAL": "fluxo_atual",

    # Bônus — novos + compatibilidade
    "CONTEXTO_1_2_FRASES_AMARRADO_AO_TRANSCRIPT": "bonus_processo.contexto",
    "BONUS_CTX": "bonus_processo.contexto",
    "TIPO_EXPERIMENTO": "bonus_processo.tipo_experimento",
    "BONUS_TIPO": "bonus_processo.tipo_experimento",
    "DESCRICAO_DO_EXPERIMENTO": "bonus_processo.descricao",
    "BONUS_DESC": "bonus_processo.descricao",
    "PERGUNTA_GUIA": "bonus_processo.pergunta_guia",
    "BONUS_PERGUNTA": "bonus_processo.pergunta_guia",
    # Plano
    "PLANO_LEAD": "plano_lead",
    # Dias — compatibilidade
    "DIA_1_TAREFA": "dias.0.tarefa",
    "DIA_1_FERRAMENTA": "dias.0.ferramenta",
    "DIA_1_FERR": "dias.0.ferramenta",
    "DIA_2_TAREFA": "dias.1.tarefa",
    "DIA_2_FERRAMENTA": "dias.1.ferramenta",
    "DIA_2_FERR": "dias.1.ferramenta",
    "DIA_3_TAREFA": "dias.2.tarefa",
    "DIA_3_FERRAMENTA": "dias.2.ferramenta",
    "DIA_3_FERR": "dias.2.ferramenta",
    "DIA_4_TAREFA": "dias.3.tarefa",
    "DIA_4_FERRAMENTA": "dias.3.ferramenta",
    "DIA_4_FERR": "dias.3.ferramenta",
    # Passos — compatibilidade
    "PASSO_PLANO_1_T": "passos_seguintes.0.titulo",
    "PASSO_1_T": "passos_seguintes.0.titulo",
    "PASSO_PLANO_1_D": "passos_seguintes.0.descricao",
    "PASSO_1_D": "passos_seguintes.0.descricao",
    "PASSO_PLANO_2_T": "passos_seguintes.1.titulo",
    "PASSO_2_T": "passos_seguintes.1.titulo",
    "PASSO_PLANO_2_D": "passos_seguintes.1.descricao",
    "PASSO_2_D": "passos_seguintes.1.descricao",
    "PASSO_PLANO_3_T": "passos_seguintes.2.titulo",
    "PASSO_3_T": "passos_seguintes.2.titulo",
    "PASSO_PLANO_3_D": "passos_seguintes.2.descricao",
    "PASSO_3_D": "passos_seguintes.2.descricao",
    # Depois — compatibilidade
    "MOVIMENTO_MAIOR": "depois.0.titulo",
    "DEPOIS_1_T": "depois.0.titulo",
    "MOVIMENTO_MAIOR_COMO": "depois.0.como",
    "DEPOIS_1_COMO": "depois.0.como",
    "FERRAMENTA_OU_ABORDAGEM": "depois.0.ferramenta_html",
    "DEPOIS_1_FERR": "depois.0.ferramenta_html",
    "MOVIMENTO_MAIOR_2": "depois.1.titulo",
    "DEPOIS_2_T": "depois.1.titulo",
    "MOVIMENTO_MAIOR_COMO_2": "depois.1.como",
    "DEPOIS_2_COMO": "depois.1.como",
    "FERRAMENTA_OU_ABORDAGEM_2": "depois.1.ferramenta_html",
    "DEPOIS_2_FERR": "depois.1.ferramenta_html",
    "MOVIMENTO_MAIOR_3": "depois.2.titulo",
    "DEPOIS_3_T": "depois.2.titulo",
    "MOVIMENTO_MAIOR_COMO_3": "depois.2.como",
    "DEPOIS_3_COMO": "depois.2.como",
    "FERRAMENTA_OU_ABORDAGEM_3": "depois.2.ferramenta_html",
    "DEPOIS_3_FERR": "depois.2.ferramenta_html",
    # Impacto financeiro — compatibilidade
    "FAIXA_ROI_ex_R$ 1.500–3.000": "impacto.roi_liquido",
    "ROI": "impacto.roi_liquido",
    "FAIXA_HORAS_ex_4–7 h": "impacto.horas_semana",
    "HORAS_IMPACTO": "impacto.horas_semana",
    "HORAS_SEMANA": "impacto.horas_semana",
    "HERO_ROI": "impacto.roi_liquido",
    "FAIXA_CUSTO_ex_R$ 0–200": "impacto.custo_ferramentas",
    "CUSTO_FERR": "impacto.custo_ferramentas",
    "VALOR_HORA": "impacto.valor_hora",
    "FONTE_VALOR_HORA": "impacto.fonte_valor_hora",
    "BASE_CALCULO": "impacto.base_calculo",
    # Data dinâmica: o render substitui com o mês/ano ATUAL (nunca hardcoded)
    "MES_ANO_ATUAL": "",
    # Toque humano (pode ser None nos dados → vira string vazia)
    "TOQUE_HUMANO": "",

    # Curadoria — compatibilidade
    "ESTIMATIVA_HORAS_PESQUISA": "curadoria.horas_pesquisa",
    "HORAS_PESQUISA": "curadoria.horas_pesquisa",
    "NUM_FERRAMENTAS_CURADAS": "curadoria.num_ferramentas",
    "NUM_FERR": "curadoria.num_ferramentas",
    "NUM_OPORTUNIDADES": "curadoria.num_oportunidades",
    "NUM_OPORT": "curadoria.num_oportunidades",
    "VALOR_HORAS_PESQUISA_EM_REAIS": "curadoria.valor_horas_reais",
    "VALOR_PESQUISA": "curadoria.valor_horas_reais",
    "BASE_HORAS_PESQUISA": "curadoria.base_horas_pesquisa",
}

# BLOCK_MAP_ENCORPADO: bloco repetível → lista de (marcador_template, sufixo_caminho)
# O array base é o nome do bloco (ex.: "oportunidades")
# O sufixo é anexado ao caminho base + idx (ex.: "oportunidades.0.dor")
# BLOCK_MAP_ENCORPADO: template_marker_name → (schema_array_name, [(marker_template, schema_suffix)])
# template_marker_name é o nome que aparece em <!-- REPETÍVEL: NOME -->
# schema_array_name é o campo no schema que contém a lista
BLOCK_MAP_ENCORPADO = {
    "opp": ("oportunidades", [
        ("OPP_NUM_{i}", ".num"),
        ("DOR_ATUAL_{i}", ".dor"),
        ("SOLUCAO_RECOMENDADA_{i}", ".solucao"),
        ("FERRAMENTA_RECOMENDADA_{i}", ".ferramenta"),
        ("CUSTO_REC_{i}", ".custo"),
        ("ECONOMIA_REC_{i}", ".economia"),
        ("SIMPLES_DESC_{i}", ".simples.descricao"),
        ("SIMPLES_CUSTO_{i}", ".simples.custo"),
        ("SIMPLES_URL_{i}", ".simples.url"),
        ("SIMPLES_TOOL_{i}", ".simples.tool_nome"),
        ("AVANCADA_DESC_{i}", ".avancada.descricao"),
        ("AVANCADA_CUSTO_{i}", ".avancada.custo"),
        ("AVANCADA_URL_{i}", ".avancada.url"),
        ("AVANCADA_TOOL_{i}", ".avancada.tool_nome"),
        ("FRONTEIRA_DESC_{i}", ".fronteira.descricao"),
        ("FRONTEIRA_CUSTO_{i}", ".fronteira.custo"),
        ("FRONTEIRA_URL_{i}", ".fronteira.url"),
        ("FRONTEIRA_TOOL_{i}", ".fronteira.tool_nome"),
        # Opção equivalente (ago/2026): 4º item das Alternativas. A row
        # inteira é removida pelo render quando opcao_equivalente é null
        # (mesma heurística dos outros slots: .opp-alt-desc vazio).
        ("EQ_DESC_{i}", ".opcao_equivalente.alternativa.descricao"),
        ("EQ_CUSTO_{i}", ".opcao_equivalente.alternativa.custo"),
        ("EQ_URL_{i}", ".opcao_equivalente.alternativa.url"),
        ("EQ_TOOL_{i}", ".opcao_equivalente.alternativa.tool_nome"),
        ("EQ_CRITERIO_{i}", ".opcao_equivalente.criterio_decisao"),
        ("ENCAIXE_BLOCO_{i}", ".encaixe_fluxo"),
        # Cross-array: "por que" e evidência vivem em detalhamento (paralelo a
        # oportunidades — MESMA ordem). O render.py resolve esses marcadores
        # lendo detalhamento.{idx}.*; o sufixo abaixo é só o placeholder.
        ("CONEXAO_CASO_OPP_{i}", ".x"),
        ("EVIDENCIA_OPP_{i}", ".x"),
    ]),
    "detail": ("detalhamento", [
        ("OPP_NUM_{i}", ".num"),
        ("NOME_FERRAMENTA_{i}", ".nome"),
        ("TIPO_{i}", ".tipo"),
        ("DICA_RAPIDA_{i}", ".dica_rapida"),
        ("CONFIGURACAO_PASSOS_{i}", ".configuracao_passos"),
        ("TOQUE_HUMANO_{i}", ".toque_humano"),
        ("ROTINA_QUANDO_{i}", ".rotina_quando"),
        ("ROTINA_PASSOS_{i}", ".rotina_passos"),
        ("LINKS_VERIFICADOS_{i}", ".links"),
        ("MES_ANO_VERIFICACAO_{i}", ".mes_ano_verificacao"),
    ]),
}


class TipoFerramenta(str, Enum):
    ia = "IA"
    automacao = "Automação"
    agente = "Agente"
    orquestrador = "Orquestrador"
    base = "Base"
    wiki = "Wiki"
    formulario = "Formulário"
    agenda = "Agenda"
    atendimento = "Atendimento"
    pensamento = "Pensamento"
    video = "Vídeo"
    transcricao = "Transcrição"
    seo = "SEO"
    cms = "CMS"
    gateway = "Gateway"
    pagamento = "Pagamento"
    dev = "Dev"
    site = "Site"
    ecommerce = "E-commerce"


class Alternativa(BaseModel):
    model_config = {"extra": "forbid"}

    descricao: str = Field(..., min_length=10, max_length=300)
    custo: str = Field(..., max_length=50)
    url: str = Field(..., max_length=200)
    tool_nome: str = Field(..., max_length=80)

    @field_validator("url")
    @classmethod
    def url_formato_valido(cls, v):
        if not v.startswith("http://") and not v.startswith("https://"):
            raise ValueError(f"URL deve começar com http:// ou https://: {v}")
        if "." not in v.split("//")[1].split("/")[0]:
            raise ValueError(f"URL com domínio inválido: {v}")
        return v


class OpcaoEquivalente(BaseModel):
    """Compensação equivalente à recomendação principal — outra opção viável
    com prós e contras em dimensões diferentes. Usada quando NENHUMA
    ferramenta domina em TODAS as dimensões relevantes; o cliente
    decide com base no que pesa mais.

    Diferente de:
    - `simples`: caminho mínimo (pode ser igual à recomendação).
    - `avancada`: MAIS potente na MESMA direção da recomendação.
    - `fronteira`: experimental/nicho/técnico.

    `criterio_decisao` é OBRIGATÓRIO e explícito — sem ele, o cliente
    não tem como decidir. Formato recomendado: "Escolha esta opção
    se X; escolha a recomendação principal se Y." Cada caminho deve
    ser concreto e amarrado ao caso do cliente (não genérico).
    """
    model_config = {"extra": "forbid"}

    alternativa: Alternativa
    criterio_decisao: str = Field(
        ...,
        min_length=20,
        max_length=400,
        description=(
            "Critério EXPLÍCITO de decisão para o cliente. Deve listar "
            "quando escolher a equivalente vs quando ficar com a "
            "recomendação principal, amarrado ao caso concreto do "
            "cliente. Ex.: 'Escolha Kiwify se priorizar popularidade "
            "e marketplace de afiliados ativo entre cursos e "
            "comunidades; escolha Eduzz se taxa menor (~4pp por venda) "
            "+ selo RA1000 (reputação máxima) pesarem mais.'"
        ),
    )

    @field_validator("alternativa")
    @classmethod
    def equivalente_descricao_menciona_ferramenta(cls, v):
        """A descrição da opção equivalente deve NOMEAR a ferramenta.

        O cabeçalho do item no relatório mostra '⚖️ Opção equivalente · [nome]'
        (render), mas a DESCRIÇÃO lida isoladamente precisa dizer de qual
        ferramenta se trata — sem o nome, o leitor não sabe o que está sendo
        comparado (ex.: 'Menor taxa entre as grandes plataformas BR...' sem
        dizer que é a Eduzz). Guardrail: tool_nome deve aparecer como
        substring (case/acento-insensitive) na descricao.
        """
        nome = v.tool_nome
        if nome and not _fold_substring(nome, v.descricao):
            raise ValueError(
                f"opcao_equivalente.alternativa.descricao não menciona a "
                f"ferramenta '{nome}'. A descrição da opção equivalente deve "
                f"NOMEAR a ferramenta (ex.: '{nome} tem a menor taxa...'), "
                f"senão o leitor não sabe qual é a opção comparada."
            )
        return v


class FerramentaDetalhe(BaseModel):
    model_config = {"extra": "forbid"}

    num: int = Field(..., ge=1, le=7)
    nome: str = Field(..., max_length=80)
    tipo: TipoFerramenta = Field(
        ...,
        description=(
            "Categoria da ferramenta NO USO REAL do cliente, não a classificação "
            "genérica do catálogo. Ex.: Notion usado como CRM/carômetro → 'Base' "
            "(rótulo 'Banco de dados'), NÃO 'Wiki' (rótulo 'Documentação'). "
            "O badge é o que o cliente lê — se ele não pediu documentação, não "
            "mostre 'Documentação'."
        ),
    )
    conexao_caso: str = Field(..., min_length=20, max_length=400)
    # custo/economia NÃO são exibidos no relatório (ago/2026): o cliente lê
    # custo e economia apenas na Oportunidade correspondente e no Impacto
    # financeiro — manter o dado financeiro em dois lugares do report é
    # verbosidade/overlap. Mantidos aqui como registro interno (opcionais).
    custo: Optional[str] = Field(
        None,
        max_length=100,
        description="Registro interno (NÃO é exibido no relatório). O custo exibido ao cliente é o da Oportunidade.",
    )
    economia: Optional[str] = Field(
        None,
        max_length=100,
        description="Registro interno (NÃO é exibido no relatório). A economia exibida ao cliente é a da Oportunidade.",
    )
    dica_rapida: str = Field(..., min_length=30, max_length=600)
    configuracao_passos: Optional[list[str]] = Field(
        None,
        min_length=2,
        max_length=10,
        description=(
            "Passos de CONFIGURAÇÃO da ferramenta (per-tool, 2-10 passos). É o "
            "GUIA DE SETUP que o cliente consulta quando vai montar a ferramenta. "
            "Cada passo é uma ação concreta (verbo + objeto), ex.: 'Acessar a "
            "página /pricing e clicar em Create account'. Renderizado no Mão "
            "na massa. NUNCA confunda com `dica_rapida` (que é taster/valor-rápido) "
            "nem com `rotina_passos` (que é uso diário). O Plano de ação dá a "
            "sequência de alto nível; este campo dá os passos detalhados."
        ),
    )
    toque_humano: Optional[str] = Field(
        None,
        max_length=300,
        description=(
            "O que continua HUMANO nesta recomendação — específico do contexto "
            "deste cliente (mencione algo que ele disse ou como trabalha). "
            "Varia de construção entre os cards: NÃO repita a fórmula 'X faz "
            "a parte mecânica; a conversa humana continua' (schema rejeita 3+ "
            "repetições)."
        ),
    )
    evidencia: Optional[list[str]] = Field(
        None,
        min_length=1,
        max_length=3,
        description=(
            "Citações LITERAIS do transcript que embasam esta recomendação "
            "(1–3 trechos). NUNCA invente: cada trecho deve aparecer como "
            "substring do transcript-*.md da conversa. Se não houver fala boa, "
            "deixe None — evidência é opcional, não obrigatória."
        ),
    )
    rotina_quando: str = Field(..., max_length=100)
    rotina_passos: list[str] = Field(..., min_length=3, max_length=6)
    links: list[str] = Field(..., min_length=1, max_length=3)
    mes_ano_verificacao: str = Field(
        default="",
        max_length=20,
        description=(
            "Mês/ano em que os links/preços foram verificados na web (ex.: "
            "'ago/2026'). O render preenche com o mês/ano ATUAL se vazio — "
            "o relatório nunca deve mostrar data hardcoded do template."
        ),
    )

    @field_validator("evidencia")
    @classmethod
    def evidencia_trechos_razoaveis(cls, v):
        if v is None:
            return v
        for i, trecho in enumerate(v, 1):
            trecho = trecho.strip()
            if len(trecho) < 10:
                raise ValueError(f"evidencia[{i}] muito curta ({len(trecho)} chars) — citação literal deve ter contexto")
            if len(trecho) > 300:
                raise ValueError(f"evidencia[{i}] muito longa ({len(trecho)} chars) — máx 300")
        return v
    @field_validator("conexao_caso")
    @classmethod
    def conexao_deve_ser_segunda_pessoa(cls, v):
        TERCEIRA_PESSOA = ["o cliente ", " do cliente", "O cliente ", " ele ", " dela ", " deles "]
        for padrao in TERCEIRA_PESSOA:
            if padrao in v.lower():
                raise ValueError(
                    f"Texto em terceira pessoa detectado em conexao_caso: '{padrao}'. "
                    f"Use 'você', 'seu', 'sua'."
                )
        return v

    @field_validator("configuracao_passos")
    @classmethod
    def configuracao_passos_nao_vazios(cls, v):
        """Cada passo de configuração é uma ação concreta (verbo + objeto).
        NUNCA vazio. Mín 10 chars por passo pra garantir utilidade."""
        if v is None:
            return v
        for i, passo in enumerate(v, 1):
            p = passo.strip() if passo else ""
            if not p:
                raise ValueError(f"configuracao_passos: passo {i} está vazio")
            if len(p) < 10:
                raise ValueError(
                    f"configuracao_passos: passo {i} muito curto ({len(p)} chars). "
                    f"Cada passo é uma ação concreta (verbo + objeto), ex.: 'Acessar /pricing e clicar em Create account'."
                )
        return v

    @field_validator("rotina_passos")
    @classmethod
    def passos_devem_ser_numerados(cls, v):
        for i, passo in enumerate(v, 1):
            if not passo.strip():
                raise ValueError(f"Passo {i} está vazio")
        return v


class DiaAcao(BaseModel):
    model_config = {"extra": "forbid"}

    dia: int = Field(..., ge=1, le=4)
    tarefa: str = Field(..., min_length=20, max_length=300)
    ferramenta: str = Field(..., max_length=80)


class PassoAcao(BaseModel):
    model_config = {"extra": "forbid"}

    titulo: str = Field(..., max_length=100)
    descricao: str = Field(..., min_length=20, max_length=400)

    @field_validator("descricao")
    @classmethod
    def descricao_deve_ser_segunda_pessoa(cls, v):
        TERCEIRA_PESSOA = ["o cliente ", " do cliente", "O cliente ", " ele ", " dela ", " deles "]
        for padrao in TERCEIRA_PESSOA:
            if padrao in v.lower():
                raise ValueError(
                    f"Texto em terceira pessoa detectado em PassoAcao.descricao: '{padrao}'. "
                    f"Use 'você', 'seu', 'sua'."
                )
        return v


class MovimentoMaior(BaseModel):
    model_config = {"extra": "forbid"}

    titulo: str = Field(..., max_length=100)
    como: str = Field(..., min_length=20, max_length=400)
    ferramenta_html: str = Field(..., max_length=300)

    @field_validator("como")
    @classmethod
    def como_deve_ser_segunda_pessoa(cls, v):
        TERCEIRA_PESSOA = ["o cliente ", " do cliente", "O cliente ", " ele ", " dela ", " deles "]
        for padrao in TERCEIRA_PESSOA:
            if padrao in v.lower():
                raise ValueError(
                    f"Texto em terceira pessoa detectado em MovimentoMaior.como: '{padrao}'. "
                    f"Use 'você', 'seu', 'sua'."
                )
        return v


class EncaixeFluxo(BaseModel):
    """Onde esta ferramenta entra no processo atual do cliente.

    Referencia etapas do `fluxo_atual` pelos TÍTULOS EXATOS (validação de
    substring contra o fluxo). Mostra um mini-diagrama na oportunidade:
    [etapa antes] → FERRAMENTA → [etapa depois].

    NUNCA invente etapa que não existe no fluxo_atual — o validator rejeita.
    Se não houver encaixe claro (ou fluxo_atual ausente), deixe None.

    Critério de REALISMO (não basta existir a etapa): o encaixe deve
    representar ONDE a ferramenta muda o fluxo de fato, com base no transcript.
      - Antes = o passo que EXISTE hoje e que a ferramenta transforma/substitui
        ou em que ela passa a atuar; Depois = o passo que VEM NA SEQUÊNCIA real.
      - A ferramenta deve ter RELAÇÃO com a dor descrita na oportunidade E com
        as etapas que escolheu. Se a ferramenta não se relaciona com nenhuma
        etapa específica (ex.: é a landing page que vem ANTES da compra, mas o
        fluxo começa na compra), NÃO force encaixe — deixe None.
      - Pergunta-guia da LLM: "se eu contasse essa história para o cliente, ele
        reconheceria este trecho do processo dele? A ferramenta realmente entra
        entre estas duas etapas, ou eu estou preenchendo um diagrama?"
    """
    model_config = {"extra": "forbid"}

    antes: str = Field(..., min_length=5, max_length=100)
    depois: str = Field(..., min_length=5, max_length=100)


class Oportunidade(BaseModel):
    model_config = {"extra": "forbid"}

    num: int = Field(..., ge=1, le=6)

    @field_validator("economia_evidencia")
    @classmethod
    def economia_evidencia_formato_valido(cls, v):
        """Aceita só 3 formatos prefixados; rejeita número solto.

        - 'transcript:...' — fala do cliente (substring do input)
        - 'benchmark:...' — referência web verificável
        - 'estimativa_curta:...' — cálculo explícito (mín 60 chars no conteúdo)
        """
        v_strip = (v or "").strip()
        if not v_strip:
            raise ValueError(
                "economia_evidencia é obrigatória. Use um dos formatos: "
                "'transcript:...', 'benchmark:...', 'estimativa_curta:...'"
            )
        prefixos = ("transcript:", "benchmark:", "estimativa_curta:")
        if not any(v_strip.startswith(p) for p in prefixos):
            raise ValueError(
                f"economia_evidencia deve começar com um dos prefixos "
                f"{prefixos}. Recebido: '{v_strip[:50]}...'"
            )
        # estimativa_curta precisa de cálculo explícito (mín 60 chars no corpo)
        if v_strip.startswith("estimativa_curta:"):
            corpo = v_strip[len("estimativa_curta:"):].strip()
            if len(corpo) < 60:
                raise ValueError(
                    f"economia_evidencia com 'estimativa_curta:' precisa ter "
                    f"cálculo explícito (mín 60 chars no conteúdo). "
                    f"Recebido ({len(corpo)} chars): '{corpo}'"
                )
        return v

    @field_validator("economia")
    @classmethod
    def economia_horas_deve_ser_faixa(cls, v):
        """Economia de TEMPO (h/semana) nunca é número único — sempre faixa.

        LLMs inventam '4 h/semana' como valor único; o relatório exige faixa
        conservadora ('3–5 h/semana'). Guardrail determinístico: se o valor
        menciona tempo (h/semana, horas/semana, min/dia), precisa ter dois
        números separados por –/~/-. Valores monetários (R$...) ficam de fora.
        """
        if not v:
            return v
        t = _sem_acento(v).lower()
        if not any(mar in t for mar in ("h/semana", "horas/semana",
                                        "h/dia", "horas/dia", "h/mes", "horas/mes",
                                        "min/dia", "minutos/dia")):
            return v
        if not re.search(r"\d\s*(?:\u2013|-|~)\s*\d", v):
            raise ValueError(
                f"economia de tempo deve ser uma FAIXA conservadora "
                f"(ex.: '3–5 h/semana', '1–2 h/dia'), nunca número único. "
                f"Recebido: '{v}'. LLM inventa hora solta; faixa + fator de "
                f"adoção é o padrão do relatório (ver Passo 4 / reviewer 5.15)."
            )
        return v

    @field_validator("dor")
    @classmethod
    def dor_interpretiva_sem_assertion_categorica(cls, v):
        """Afirmações categóricas sobre passado/futuro do workflow do cliente
        exigem linguagem interpretativa (hedge). A LLM infere passado/futuro
        do transcript — reporte como INTERPRETAÇÃO, nunca como fato categórico.
        Presente factual (do transcript) pode ficar direto; só passado/futuro
        do cliente exige hedge."""
        padrao = _prosa_tem_assertion_categorica_de_cliente_sem_hedge(v)
        if padrao:
            raise ValueError(
                f"dor contém afirmação categórica sobre passado/futuro do workflow "
                f"do cliente ('{padrao}') sem marcador de hedge. A LLM infere "
                f"passado/futuro do transcript; reporte como INTERPRETAÇÃO, não "
                f"como fato categórico. Use hedge: 'pelo que entendi', 'acho que', "
                f"'parece', 'pode', 'vale', 'provavelmente'. Ex.: 'Pelo que "
                f"entendi, acho que vocês já fizeram isso no MOL e vale configurar "
                f"no novo projeto.' Presente factual (do transcript) pode ficar direto; "
                f"só passado/futuro do cliente exige hedge."
            )
        return v
    dor: str = Field(..., min_length=10, max_length=200)
    solucao: str = Field(..., min_length=10, max_length=200)
    ferramenta: str = Field(..., max_length=100)
    custo: str = Field(..., max_length=100)
    economia: str = Field(..., max_length=100)
    economia_evidencia: str = Field(
        ...,
        min_length=20,
        max_length=400,
        description=(
            "OBRIGATÓRIO: justifica a economia estimada na oportunidade. "
            "Formatos aceitos (prefiixo obrigatório):\n"
            "  - 'transcript:<trecho exato do input>': fala do cliente.\n"
            "  - 'benchmark:<fonte web verificada>: <descrição>': benchmark "
            "publicado (cited no relatório).\n"
            "  - 'estimativa_curta: <cálculo>: tempo típico da tarefa × "
            "frequência, mín 60 chars no conteúdo após o prefixo.\n"
            "Toda estimativa SEM fala do cliente PRECISA ser explicitamente "
            "declarada como 'estimativa_curta' — não pode ser número solto. "
            "Regra do Passo 4 do workflow: 'LLMs são pessimas em prever horas."
        ),
    )
    justificativa_upgrade: Optional[str] = Field(
        None,
        max_length=300,
        description=(
            "Se a ferramenta principal tem custo > 0 E existe alternativa nível 1 "
            "gratuita da mesma tag no catálogo, este campo é OBRIGATÓRIO e deve "
            "explicar qual limite/requisito inviabilizou a opção gratuita. "
            "Regra em CORE/03-priorizacao.md: 'Suba de custo somente quando "
            "documentar qual limite ou requisito inviabilizou as opções anteriores.'"
        ),
    )
    encaixe_fluxo: Optional[EncaixeFluxo] = Field(
        None,
        description=(
            "Opcional: onde a ferramenta entra no processo atual do cliente. "
            "antes/depois = títulos EXATOS de etapas do fluxo_atual. Renderiza "
            "um mini-diagrama [antes] → ferramenta → [depois] na oportunidade. "
            "Sem fluxo_atual ou sem encaixe claro → None."
        ),
    )
    # Todos os slots alternativos são OPCIONAIS — se a LLM não encontra
    # uma alternativa genuinamente adequada que respeite a classificação
    # (ver SKILL.md "Slots alternativos são opcionais"), deixa null. É
    # OBRIGATÓRIO que pelo menos UM dos 4 (simples/avancada/fronteira/
    # opcao_equivalente) esteja preenchido — algum caminho tem que estar
    # documentado além da recomendação (verificadas no validator
    # `pelo_menos_uma_alternativa` mais abaixo).
    simples: Optional[Alternativa] = None
    avancada: Optional[Alternativa] = None
    # fronteira: se nenhuma alternativa atende os critérios estritos de
    # Experimental (nicho/técnico/risco), deixe null. NUNCA force
    # mainstream BR no slot só para preencher.
    fronteira: Optional[Alternativa] = None
    # opcao_equivalente: compensação equivalente à recomendação (quando
    # nenhuma ferramenta domina em TODAS as dimensões relevantes). O
    # `criterio_decisao` é obrigatório e explícito (cliente decide sem
    # consultar a Cali).
    opcao_equivalente: Optional["OpcaoEquivalente"] = None

    @field_validator("fronteira")
    @classmethod
    def fronteira_nao_mainstream_em_pagamento(cls, v, info):
        """🧪 Experimental NÃO pode ser plataforma mainstream.

        Os 3 critérios estritos de Experimental são: (a) nicho/experimental,
        (b) perfil técnico Avançado, (c) alto risco + alto potencial.
        Ferramenta mainstream (de qualquer tag) NUNCA qualifica como
        Experimental — é apenas outra opção mainstream do mesmo segmento.

        Safety net determinística: blocklist por nome. O Revisor Contextual
        (Passo 5.15) faz o julgamento qualitativo (nicho/técnico/risco).
        """
        if not v:
            return v  # null é permitido
        v_lower = v.tool_nome.lower().strip()
        MAINSTREAM_NAO_EXPERIMENTAL = {
            # [Pagamento] BR
            "kiwify", "hotmart", "eduzz", "monetizze", "braip",
            "mercado pago", "mercadopago", "pagseguro",
            "infinitepay", "asaas", "pagar.me", "pagarmes",
            # [Site/CMS]
            "carrd", "wix", "wordpress", "lovable",
            # [E-commerce]
            "shopify", "nuvemshop", "loja integrada", "yampi", "cartpanda",
            # [Pagamento] global
            "stripe",
            # [Base] mainstream global
            "notion", "airtable", "google sheets", "sheets",
            "obsidian", "coda", "clickup",
            # [Formulário] mainstream
            "google forms", "forms", "tally", "typeform",
            # [Automação] Make/Zapier são mainstream (Cloud, no-code).
            # n8n NÃO entra aqui: Cloud é mainstream, mas self-hosted
            # requer perfil técnico Avançado (critério (b) de Experimental).
            "make", "integromat", "zapier",
            # [Chat/Atendimento] mainstream
            "whatsapp", "whatsapp business",
            # [Reuniões] mainstream
            "zoom", "google meet", "meet", "teams",
            # [IA/LLM] mainstream
            "chatgpt", "openai", "claude", "anthropic", "gemini",
            "perplexity", "copilot",
            # [E-mail] mainstream
            "mailchimp", "brevo", "sendgrid",
        }
        if v_lower in MAINSTREAM_NAO_EXPERIMENTAL:
            raise ValueError(
                f"fronteira.tool_nome='{v.tool_nome}' é plataforma mainstream "
                f"e NÃO qualifica como 🧪 Experimental. Os "
                f"critérios estritos de Experimental são: (a) nicho ou "
                f"experimental, (b) requer perfil técnico Avançado, "
                f"(c) alto risco + alto potencial. Para alternativas "
                f"mainstream, use 🌱 Simples ou 📈 Avançada — "
                f"ou deixe `fronteira: null`."
            )
        return v

    @field_validator("solucao")
    @classmethod
    def solucao_nao_invocar_feature_inexistente(cls, v):
        """Recomendações não podem citar features que não existem na
        ferramenta.

        Use apenas features do CATÁLOGO (fonte única). Ex.: o WhatsApp
        Business oferece o **Catálogo de PRODUTOS** (foto + descrição +
        preço + link), NUNCA uma "biblioteca de URLs" ou "catálogo de
        links". A entry do catálogo
        (`references/ferramentas/nivel-1.md` → WhatsApp Business) é a
        fonte única dos nomes de features válidos.

        Detector genérico: se a recomendação citar uma feature cujo nome
        NUNCA aparece no nome canônico da ferramenta referenciada,
        rejeita. Aqui cobrimos o caso explícito conhecido (catalogo de
        links no WhatsApp) e deixamos o gancho para adicionar mais
        casos.
        """
        v_lower = v.lower()
        FORBIDDEN_FEATURES_POR_FERRAMENTA = {
            # chave = substring do nome da ferramenta na solucao
            # valor = lista de features que NÃO existem nessa ferramenta
            "whatsapp business": [
                "catálogo de links", "catalogo de links",
                "biblioteca de links", "lista de links",
                "links salvos", "atalhos de link", "atalho de link",
                "atalhos de links", "url curta", "urls curtas",
                "encurtador de link", "encurtador de url",
                "múltiplos atendentes", "multiplos atendentes",
                "chatbot", "bot", "automação com api", "automacao com api",
                "api whatsapp", "api do whatsapp",
                "mensagens em massa", "disparo em massa",
                "integração nativa", "integracao nativa",
                "agendamento de mensagem",
                "resposta automática", "respostas automaticas",
            ],
        }
        for chave, proibidas in FORBIDDEN_FEATURES_POR_FERRAMENTA.items():
            if chave in v_lower:
                for proibida in proibidas:
                    if proibida in v_lower:
                        raise ValueError(
                            f"solucao cita feature inexistente no {chave}: "
                            f"'{proibida}'. WhatsApp Business oferece apenas: "
                            f"Catálogo de PRODUTOS (foto + descrição + preço), "
                            f"Respostas Rápidas, Etiquetas, Estatísticas, "
                            f"Perfil comercial. Recursos como múltiplos "
                            f"atendentes, chatbot ou API exigem WhatsApp "
                            f"Business API (plano pago via integrador)."
                        )
        return v

    @field_validator("solucao")
    @classmethod
    def solucao_deve_ser_segunda_pessoa(cls, v):
        TERCEIRA_PESSOA = ["o cliente ", " do cliente", "O cliente ", " ele ", " dela ", " deles "]
        for padrao in TERCEIRA_PESSOA:
            if padrao in v.lower():
                raise ValueError(
                    f"Texto em terceira pessoa detectado em solucao: '{padrao}'. "
                    f"Use 'você', 'seu', 'sua'."
                )
        return v

    @field_validator("solucao")
    @classmethod
    def solucao_nao_menciana_alternativas(cls, v):
        """A solução é SÓ a recomendação — nunca menciona alternativas.

        Referenciar alternativas na solução ("existe uma opção equivalente
        abaixo", "ver alternativas") é metalinguagem verbosa: a seção de
        Alternativas logo abaixo já cumpre esse papel, e o cliente chega
        nela naturalmente. A solução deve dizer o que FAZER com a ferramenta
        recomendada, não apontar para outras seções do relatório.
        """
        v_lower = _sem_acento(v.lower())
        PADROES_META = [
            "opcao equivalente", "opção equivalente",
            "alternativa", "alternativas",
            "ver abaixo", "ver bloco", "ver mais abaixo",
            "nas alternativas", "nas secoes de alternativa",
            "citadas abaixo", "listadas abaixo",
        ]
        for padrao in PADROES_META:
            if padrao in v_lower:
                raise ValueError(
                    f"solucao menciona alternativa/metalinguagem: '{padrao}'. "
                    f"A solução é SÓ a recomendação ('Adotar X...'); a opção "
                    f"equivalente e as alternativas aparecem na própria seção "
                    f"de Alternativas, logo abaixo — não precisa (nem deve) "
                    f"apontar para elas."
                )
        return v

    @field_validator("solucao")
    @classmethod
    def solucao_comeca_com_infinitivo(cls, v, info: ValidationInfo):
        """A recomendação deve SEMPRE começar com verbo no **Infinitivo**
        (modo gramatical infinitivo: 'Criar', 'Substituir', 'Exportar') e
        NUNCA no **Imperativo** ('Crie', 'Substitua', 'Exporte').

        Detecção:
          - Verbo regular pt-br no infinitivo termina em **-ar**, **-er**,
            **-ir** ou **-or** (este último cobre 'Pôr').
          - O 2ª-pessoa-do-imperativo (tu/você) dos verbos regulares termina
            em **-a** (verbo -er/-ir) ou **-e** (verbo -ar) precedido pela
            vogal temática — nunca em -ar/-er/-ir/-or.
        Por isso, o primeiro token (após ignorar números e aspas) DEVE
        terminar em -ar/-er/-ir/-or, OU estar na allowlist de infinitivos
        irregulares (Pôr, Por, Ir, Vir, Ser, Ter, Haver, Crer, Dar, Fazer
        também passa por -er/-ir/-or — só Pôr/Por exigem allowlist).

        Por que rejeita gerúndio e particípio: 'Criando' / 'Criado' no
        início também destoam (proposta de ação, não descrição de estado).
        """
        # Reuso do helper compartilhado (report_sutil importa de cá).
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return v
        _validar_inicio_infinitivo(v, contexto="solucao")
        return v

    @model_validator(mode="after")
    def upgrade_precisa_de_justificativa(self) -> Self:
        """Se a ferramenta tem custo pago E existe alternativa nível 1 gratuita
        da mesma tag no catálogo (consulta index.json), o campo vira obrigatório.

        Caso contrário (custo zero OU sem alternativa gratuita da tag), campo
        permanece opcional e pode ser None.

        Implementado como model_validator porque field_validator em Pydantic v2
        NÃO dispara quando o valor é None (justificativa_upgrade é Optional[str]).
        """
        ferramenta = self.ferramenta
        custo = self.custo
        if not _custo_string_e_pago(custo):
            # Ferramenta principal é gratuita — campo não é necessário
            return self
        tags = _tags_para_ferramenta(ferramenta)
        if not tags:
            # Ferramenta não está no índice — não conseguimos checar.
            # Não bloqueia; aceita sem justificativa.
            return self
        alternativa = _tem_alternativa_gratis_nivel1(tags, ferramenta)
        if not alternativa:
            # Não tem alternativa gratuita nível 1 da mesma tag — não exige
            return self
        # Tem alternativa gratuita E custo > 0 → exige justificativa
        v = self.justificativa_upgrade
        if not v or len(v.strip()) < 20:
            raise ValueError(
                f"Oportunidade {self.num}: ferramenta '{ferramenta}' "
                f"tem custo pago e existe alternativa gratuita nível 1 da mesma tag "
                f"no catálogo: '{alternativa['nome']}' "
                f"(tags: {', '.join(tags)}; "
                f"url: {alternativa.get('url', '')}). "
                f"Preencha 'justificativa_upgrade' explicando qual limite/requisito "
                f"inviabilizou a opção gratuita. Regra em CORE/03-priorizacao.md: "
                f"'Suba de custo somente quando documentar qual limite ou requisito "
                f"inviabilizou as opções anteriores.'"
            )
        return self

    @model_validator(mode="after")
    def sem_conversao_cambial_inventada(self) -> Self:
        """Preço na moeda oficial — nunca conversão chutada para R$.

        Regra SKILL.md [Preços]: sem pricing BR, mostre a moeda oficial
        ("US$ 20/mês") e NUNCA converta por conta própria. Conversão
        inventada vem com hedge ("cerca de R$ 100") — é esse o sinal
        barrado aqui. R$ exato continua legítimo (pricing BR real,
        orçamento do cliente). Cobre custo/economia da oportunidade e o
        custo de cada alternativa (simples/avancada/fronteira/equivalente).
        """
        campos = [("custo", self.custo), ("economia", self.economia)]
        for alt, rotulo in (
            (self.simples, "simples"),
            (self.avancada, "avancada"),
            (self.fronteira, "fronteira"),
        ):
            if alt is not None:
                campos.append((f"{rotulo}.custo", alt.custo))
        if self.opcao_equivalente is not None:
            campos.append((
                "opcao_equivalente.custo",
                self.opcao_equivalente.alternativa.custo,
            ))
        for nome, valor in campos:
            trecho = _tem_conversao_cambial_inventada(valor or "")
            if trecho:
                raise ValueError(
                    f"Oportunidade {self.num}: '{nome}' contém conversão "
                    f"cambial inventada ('{trecho}...'). Mostre o preço na "
                    f"moeda oficial (ex.: 'US$ 20/mês'); NUNCA converta para "
                    f"R$ por conta própria (cotação oscila e desatualiza). "
                    f"R$ só quando for pricing BR real ou orçamento do cliente. "
                    f"Regra em SKILL.md [Preços]."
                )
        return self

    @model_validator(mode="after")
    def alternativas_devem_diferenciar_da_recomendacao(self) -> Self:
        """Anti-repetição: cada alternativa precisa DIFERENCIAR da recomendação.

        Regra do usuário (UX round 2): "as alternativas, todas, deveriam agregar
        e se diferenciar, seja sugerindo ferramenta diferente, ou configuração,
        estratégia ou integração diferente. isso não agrega em nada."

        Heurística determinística (sem LLM):
          - Tool diferente (tool_nome != ferramenta) → diferencia por ferramenta.
          - Mesmo tool + overlap alto de vocabulário com a solução → apenas
            repete a recomendação (não agrega). Ex.: recomendação "Airtable Free
            com view Kanban e template de CRM" vs alternativa "Airtable Free com
            view Kanban e formulários" — mesmo tool, mesmo vocabulário.
          - Mesmo tool + custo diferente (ex.: plano pago) → diferencia por
            configuração/estratégia (upgrade) — permitido.
        """
        sol_tokens = _tokens_significativos(self.solucao)
        sol_nome = _sem_acento(self.ferramenta).lower().strip()
        alts_filled = [
            ("Simples", self.simples),
            ("Avançada", self.avancada),
            ("Fronteira", self.fronteira),
            ("Equivalente", self.opcao_equivalente.alternativa
             if self.opcao_equivalente else None),
        ]
        for rotulo, alt in alts_filled:
            if alt is None:
                continue  # todos os slots são opcionais
            alt_nome = _sem_acento(alt.tool_nome).lower().strip()
            mesmo_tool = alt_nome and alt_nome == sol_nome
            if not mesmo_tool:
                continue
            # Mesmo tool: só é válido se diferenciar por custo (ex.: upgrade pago)
            # ou por vocabulário claramente distinto (estratégia/integração nova).
            overlap = _overlap_tokens(sol_tokens, _tokens_significativos(alt.descricao))
            mesmo_custo = _sem_acento(alt.custo).lower().strip() == _sem_acento(self.custo).lower().strip()
            if overlap >= 0.7 or (mesmo_custo and overlap >= 0.4):
                raise ValueError(
                    f"Oportunidade {self.num}: alternativa {rotulo} "
                    f"('{alt.tool_nome}: {alt.descricao}') apenas REPETE a "
                    f"recomendação ('{self.solucao}') com o mesmo tool. "
                    f"Alternativas devem agregar: ferramenta diferente, ou "
                    f"configuração/estratégia/integração claramente distinta "
                    f"(overlap de vocabulário {overlap:.0%})."
                )
        return self

    @model_validator(mode="after")
    def pelo_menos_uma_alternativa(self) -> Self:
        """Pelo menos 1 slot alternativo deve estar preenchido.

        Todos os slots (simples/avancada/fronteira/opcao_equivalente) são
        opcionais (cada um tem critérios próprios — ver SKILL.md). Mas o
        relatório não pode mostrar a recomendação sozinha: o cliente
        precisa ver pelo menos 1 caminho concreto além do recomendado.
        Caso contrário, ou a LLM esqueceu de pensar nas alternativas, ou
        o caso é tão simples que merece ser reavaliado.
        """
        if (self.simples is None and self.avancada is None
                and self.fronteira is None and self.opcao_equivalente is None):
            raise ValueError(
                f"Oportunidade {self.num}: todos os slots alternativos estão "
                f"vazios (simples/avancada/fronteira/opcao_equivalente = null). "
                f"Cada slot é OPCIONAL individualmente, mas pelo menos 1 deve "
                f"estar preenchido — o relatório precisa mostrar um caminho "
                f"concreto além da recomendação. Revise os critérios de cada "
                f"slot (SKILL.md) e veja se algum candidato genuinamente se "
                f"encaixa."
            )
        return self

    @model_validator(mode="after")
    def opcao_equivalente_deve_ser_diferente_das_outras(self) -> Self:
        """Se `opcao_equivalente` está preenchida, deve ser diferente da
        recomendação principal E das outras alternativas preenchidas.
        """
        if self.opcao_equivalente is None:
            return self
        eq_nome = _sem_acento(self.opcao_equivalente.alternativa.tool_nome).lower().strip()
        if eq_nome == _sem_acento(self.ferramenta).lower().strip():
            raise ValueError(
                f"Oportunidade {self.num}: opcao_equivalente não pode ser a "
                f"mesma ferramenta da recomendação ({self.ferramenta}). "
                f"Use um tool genuinamente diferente, com compensação real."
            )
        for rotulo, alt in (("simples", self.simples), ("avancada", self.avancada),
                            ("fronteira", self.fronteira)):
            if alt is None:
                continue
            if _sem_acento(alt.tool_nome).lower().strip() == eq_nome:
                raise ValueError(
                    f"Oportunidade {self.num}: opcao_equivalente não pode "
                    f"ser a mesma ferramenta que a alternativa '{rotulo}' "
                    f"({alt.tool_nome}). Escolha um slot apenas (ou "
                    f"redefina o critério)."
                )
        return self

    @model_validator(mode="after")
    def criterio_decisao_nao_duplica_descricao(self) -> Self:
        """Opção equivalente: `descricao` = fatos da ferramenta; `criterio_decisao`
        = regra de decisão. Um NÃO repete o outro (evita verbosidade).

        Separação de papéis: a `descricao` traz o que a ferramenta equivalente
        É (custo, reputação, compensações), sem frase de escolha; o
        `criterio_decisao` traz QUANDO escolher cada uma (equivalente vs
        recomendação principal), amarrado ao caso — sem repetir os fatos já
        ditos na descricao. Guardrail determinístico: overlap de vocabulário
        descricao→criterio >= 0.7 rejeita o JSON.
        """
        if self.opcao_equivalente is None:
            return self
        desc = self.opcao_equivalente.alternativa.descricao
        crit = self.opcao_equivalente.criterio_decisao
        ov = _overlap_tokens(_tokens_significativos(desc),
                             _tokens_significativos(crit))
        if ov >= 0.7:
            raise ValueError(
                f"Oportunidade {self.num}: criterio_decisao repete a descricao "
                f"da opção equivalente (overlap {ov:.0%}). Separe os papéis: "
                f"'descricao' = fatos da ferramenta (custo, reputação, "
                f"compensações); 'criterio_decisao' = QUANDO escolher cada uma, "
                f"amarrado ao caso, sem repetir os fatos já ditos."
            )
        return self


class BonusProcesso(BaseModel):
    model_config = {"extra": "forbid"}

    contexto: str = Field(..., min_length=20, max_length=400)
    tipo_experimento: str = Field(..., min_length=10, max_length=100)
    descricao: str = Field(..., min_length=20, max_length=500)
    pergunta_guia: str = Field(..., min_length=10, max_length=300)

    @field_validator("contexto", "descricao")
    @classmethod
    def bonus_deve_ser_segunda_pessoa(cls, v):
        TERCEIRA_PESSOA = ["o cliente ", " do cliente", "O cliente ", " ele ", " dela ", " deles "]
        for padrao in TERCEIRA_PESSOA:
            if padrao in v.lower():
                raise ValueError(
                    f"Texto em terceira pessoa detectado em BonusProcesso: '{padrao}'. "
                    f"Use 'você', 'seu', 'sua'."
                )
        return v

    @field_validator("descricao", "tipo_experimento")
    @classmethod
    def experimento_deve_ser_novo(cls, v):
        """O bônus é uma experiência NOVA, não algo já testado com sucesso.

        A experiência do bônus precisa ser uma hipótese genuinamente NOVA:
        algo que o cliente ainda não testou em nenhum contexto. Rejeita texto
        que sugira retomar, refazer, replicar, reativar algo já praticado.
        """
        v_lower = v.lower()
        # Frases que sinalizam "isso já foi feito":
        PADROES_JA_FEITO = [
            "já testaram", "já fizeram", "já testei", "já fizemos",
            "já fizeram antes", "já deu certo", "já funcionou",
            "já usado", "já usamos", "já utilizaram",
            "vocês já", "vocês já fizeram", "vocês já testaram",
            "reativar", "retomar", "refazer", "replicar",
            "voltar com", "trazer de volta", "trouxeram de volta",
            "que já funcionou", "que funcionou antes",
            "que deu certo antes", "que já deu certo",
            "no mol e deu certo", "no mol e funcionou",
            "que a gente já usou", "que a gente já testou",
        ]
        for padrao in PADROES_JA_FEITO:
            if padrao in v_lower:
                raise ValueError(
                    f"BonusProcesso.{v if v else 'descricao'} referencia algo "
                    f"já feito ('{padrao}'). O bônus precisa ser um "
                    f"experimento genuinamente NOVO — sem 'retomar', "
                    f"'reativar', 'trazer de volta', 'já deu certo'. "
                    f"Se não houver experimento novo, omita o bônus "
                    f"(bonus_processo: null)."
                )
        return v


class TipoFluxoEtapa(str, Enum):
    confirmado = "confirmado"
    lacuna = "lacuna"
    duvida = "duvida"


class FluxoEtapa(BaseModel):
    """Um passo do processo ATUAL do cliente (como as coisas funcionam hoje).

    **Princípio universal do sujeito:** o fluxo descreve o que acontece COM o
    cliente (sujeito = Visitante/Aluno) — nunca 'quem faz do lado de vocês'
    (isso é Oportunidade de automação/integração). Isso evita inventar
    nomes/relação (ex.: 'a dupla', 'o João') que não estão no transcript e
    produzem texto estranho ('Aluno entra no registro de cada aluno' → 'o
    aluno entrou no registro'). Use sempre o cliente como sujeito ou voz
    passiva neutra ('Mensagem de boas-vindas enviada', 'Dados cadastrados').

    NUNCA assuma passos que o cliente não disse no transcript:
      - confirmado: o cliente DESCREVEU este passo (tem fala que embasa).
      - lacuna: há indício de que algo existe entre os passos, mas o cliente
        não explicou — o campo `detalhe` deve dizer isso EXPLICITAMENTE com
        hipóteses e dúvidas (nunca inventar o passo).
      - duvida: o próprio passo é incerto — `detalhe` com hipóteses.
    """
    model_config = {"extra": "forbid"}

    titulo: str = Field(..., min_length=5, max_length=80)
    tipo: TipoFluxoEtapa
    detalhe: Optional[str] = Field(
        None,
        max_length=300,
        description=(
            "OBRIGATÓRIO para tipo 'lacuna'/'duvida': explique o que não ficou "
            "claro + hipóteses prováveis. Para 'confirmado' pode ser None."
        ),
    )
    ferramentas: Optional[list[str]] = Field(
        None,
        max_length=4,
        description=(
            "Ferramentas que o cliente USA ATUALMENTE ou JÁ USOU neste tipo "
            "de passo (do transcript, não do catálogo). Cobre tanto um "
            "processo existente quanto um greenfield onde o cliente "
            "mencionou ferramentas de projetos passados (ex.: 'no MOL a "
            "gente usava Notion'). NÃO coloque ferramentas que ele VAI USAR "
            "/ que são recomendação — essas vão na Oportunidade "
            "correspondente. A label no report ('Usa ou já usou nesse tipo "
            "de etapa') reflete esse escopo."
        ),
    )

    @model_validator(mode="after")
    def lacuna_ou_duvida_exige_detalhe(self) -> Self:
        if self.tipo in (TipoFluxoEtapa.lacuna, TipoFluxoEtapa.duvida):
            d = self.detalhe
            if not d or len(d.strip()) < 20:
                raise ValueError(
                    f"FluxoEtapa '{self.titulo}' (tipo={self.tipo.value}) exige 'detalhe' "
                    f"com hipóteses e dúvidas (mín 20 chars). Nunca assuma um passo "
                    f"que o cliente não descreveu — declare a lacuna/dúvida."
                )
        return self

class ImpactoFinanceiro(BaseModel):
    model_config = {"extra": "forbid"}

    roi_liquido: str = Field(..., max_length=50)
    horas_semana: str = Field(..., max_length=50)
    custo_ferramentas: str = Field(..., max_length=100)
    valor_hora: str = Field(..., max_length=50)
    fonte_valor_hora: str = Field(..., max_length=100)
    base_calculo: str = Field(..., min_length=20, max_length=500)

    @field_validator("base_calculo")
    @classmethod
    def base_calculo_sem_jargao_de_metodologia(cls, v):
        """O `base_calculo` é lido pelo cliente — use linguagem simples.

        Conceitos internos (fator de adoção, etc.) ficam nos references; no
        RELATÓRIO, o leitor precisa re-derivar o ROI do texto. Jargão de
        metodologia (fator de adoção, fator realista, multiplicador bruto × X%)
        confunde e quebra a transparência financeira. Aplica-se só ao texto
        de base_calculo (a seção onde o ROI é mostrado passo a passo).
        """
        v_norm = _sem_acento(v.lower())
        JAROES = [
            "fator de adocao", "fator adocao",
            "fator realista", "fator de realismo",
            "taxa de adocao", "taxa adocao",
            "multiplicador de adocao",
        ]
        for j in JAROES:
            if j in v_norm:
                raise ValueError(
                    f"impacto.base_calculo usa jargão de metodologia ('{j}'). "
                    f"Use linguagem simples no relatório: reflita o conservadorismo "
                    f"NO VALOR da faixa de horas (ex.: '6 a 10 h/semana devolvidas, "
                    f"estimativa que já considera a curva de aprendizado e o início "
                    f"em parte manual') e mostre a conta que fecha (horas × valor × "
                    f"semanas, abates). O leitor precisa re-derivar o ROI do texto. "
                    f"Conceitos internos de calibração ficam em references/calculo-roi.md."
                )
        return v

    @model_validator(mode="after")
    def sem_conversao_cambial_inventada(self) -> Self:
        """Preço na moeda oficial — nunca conversão chutada para R$.

        Mesmo contrato de `Oportunidade.sem_conversao_cambial_inventada`,
        aplicado aos campos monetários do impacto (roi, custo, valor/hora,
        base de cálculo). R$ exato continua legítimo.
        """
        campos = [
            ("roi_liquido", self.roi_liquido),
            ("custo_ferramentas", self.custo_ferramentas),
            ("valor_hora", self.valor_hora),
            ("base_calculo", self.base_calculo),
        ]
        for nome, valor in campos:
            trecho = _tem_conversao_cambial_inventada(valor or "")
            if trecho:
                raise ValueError(
                    f"impacto.{nome} contém conversão cambial inventada "
                    f"('{trecho}...'). Mostre o preço na moeda oficial; "
                    f"NUNCA converta para R$ por conta própria. "
                    f"Regra em SKILL.md [Preços]."
                )
        return self


class ValorCuradoria(BaseModel):
    model_config = {"extra": "forbid"}

    horas_pesquisa: str = Field(..., max_length=20)
    num_ferramentas: int = Field(..., ge=1, le=10)
    num_oportunidades: int = Field(..., ge=1, le=10)
    valor_horas_reais: str = Field(
        ...,
        max_length=60,
        description=(
            "Valor em REAIS das horas de pesquisa economizadas (ex.: 'R$ 400–880'). "
            "Apenas o valor monetário, SEM frase (o template compõe a frase). "
            "Usa o mesmo valor/hora do Impacto Financeiro."
        ),
    )
    base_horas_pesquisa: str = Field(
        ...,
        min_length=10,
        max_length=200,
        description=(
            "Base de cálculo das horas de pesquisa em formato curto "
            "(ex.: '20 min de leitura × 9 ferramentas'). SEM frase completa "
            "(o template compõe)."
        ),
    )


class ReportEncorpado(BaseModel):
    model_config = {"extra": "forbid"}

    """Schema completo para o relatório Encorpado (45 min, gratuito).

    Gera JSON validado que o render.py converte deterministicamente em HTML.
    Todos os campos com 'faixa' devem conter intervalo (ex.: '5–10 h').
    """
    model_config = {"extra": "forbid"}

    upsell_mode: Literal["nenhuma", "concierge", "projeto", "ambos"] = Field(
        default="nenhuma",
        description=(
            "Escolha explícita do operador antes do JSON final: nenhuma, concierge, "
            "projeto ou ambos. Controla apenas os convites de serviço no HTML, "
            "sem alterar o diagnóstico. Ausência omite os convites; novas gerações "
            "exigem resposta do operador, nunca inferência."
        ),
    )

    # Idioma da apresentação (BCP-47). default pt-BR; quando != pt-BR, as
    # regras de estilo pt-BR (anglicismo, 2ª pessoa, travessão, infinitivo,
    # registro) não se aplicam.
    idioma: Optional[str] = Field(None, max_length=35)

    # Qualidade do input (preenchido pela LLM no Passo 1)
    confianca_input: Optional[str] = Field(
        None,
        max_length=20,
        description="'alta' se transcript completo, 'media' se descrição detalhada, 'baixa' se frase curta.",
    )
    campos_inferidos: Optional[list[str]] = Field(
        None,
        description="Campos inferidos (não extraídos do input). Ex.: ['faixa_horas_semana', 'tipo_negocio']",
    )
    nota_sobre_input: Optional[str] = Field(
        None,
        max_length=300,
        description="Nota exibida no relatório sobre limitações do input.",
    )
    dores_mapeadas: list[str] = Field(
        ...,
        min_length=2,
        max_length=12,
        description=(
            "Mapa EXAUSTIVO das dores do transcript (Passo 1, sub-etapa 1.1). "
            "Liste TODAS as dores que o cliente mencionou, mesmo as que não "
            "virarão oportunidade. Cada item descreve a dor em 1 frase curta "
            "(ex.: 'saber quem participou de cada encontro online', 'página de "
            "vendas não converte'). Princípio MECE: as dores devem ser "
            "Mutuamente Exclusivas (sem sobreposição entre itens — cada dor "
            "trata de um aspecto distinto) e Coletivamente Exaustivas "
            "(juntas cobrem tudo o que o cliente mencionou). O validator "
            "garante cobertura nas oportunidades. Se uma dor ficou de fora "
            "de propósito, declare em nota_sobre_input por que."
        ),
    )

    # Capa
    titulo_curto: str = Field(..., max_length=80)
    cliente_nome: str = Field(..., max_length=100)
    data: str = Field(..., max_length=30)
    tipo_negocio: str = Field(default="", max_length=80)
    foco_principal: str = Field(default="", max_length=80)
    label_servico: str = Field(default="Curadoria Encorpada", max_length=30)

    # Resumo
    dor_principal: str = Field(..., min_length=40, max_length=600)
    resultado_esperado: str = Field(..., min_length=40, max_length=600)
    faixa_horas_semana: str = Field(..., max_length=20)
    citacao_dor: str = Field(..., min_length=10, max_length=300)

    # Matriz (só labels para os quadrantes)
    ganhos_rapidos_matriz: list[str] = Field(..., min_length=1, max_length=6)
    projetos_maiores_matriz: list[str] = Field(default_factory=list, max_length=3)

    # Oportunidades
    oportunidades: list[Oportunidade] = Field(..., min_length=3, max_length=6)

    # Bônus (opcional — null = remover seção)
    bonus_processo: Optional[BonusProcesso] = None

    # Fluxo atual (opcional — null = remover seção "Como você trabalha hoje")
    # Cada etapa é um passo do processo ATUAL do cliente, tirado do transcript.
    fluxo_atual: Optional[list[FluxoEtapa]] = Field(
        None,
        min_length=2,
        max_length=8,
        description=(
            "Processo atual do cliente em 2–8 etapas, cada uma com tipo "
            "confirmado/lacuna/duvida. NUNCA invente passos: lacuna/duvida "
            "exigem detalhe com hipóteses."
        ),
    )
    # Quando True, fluxo_atual descreve o processo DESEJADO/INTENDIDO pelo
    # cliente (greenfield) — o cliente ainda não construiu o sistema, mas
    # descreveu o fluxo que quer. Nesse caso, todas as etapas podem ser
    # 'lacuna'/'duvida' (com 'detalhe' explicando que ainda não foi construído),
    # e a regra de boundary (primeira/última = confirmado) é relaxada. Default
    # False: fluxo_atual é o processo atual confirmado (regra rígida).
    fluxo_atual_e_processo_desejado: Optional[bool] = Field(
        None,
        description=(
            "True quando o fluxo_atual descreve o processo DESEJADO/INTENDIDO "
            "pelo cliente (greenfield — ainda não construído). Sinais no "
            "transcript: 'ainda não desenhou', 'vai ser necessário', 'ainda não "
            "temos sistema', 'imagino que...'. Quando True, todas as etapas do "
            "fluxo_atual podem ser 'lacuna'/'duvida' com 'detalhe' explicando "
            "que é o fluxo planejado. Quando False/None, o boundary rule aplica "
            "(primeira e última etapa devem ser 'confirmado')."
        ),
    )

    # Detalhamento (MESMA ORDEM que oportunidades)
    detalhamento: list[FerramentaDetalhe] = Field(..., min_length=3, max_length=7)

    # Plano de ação
    plano_lead: str = Field(..., min_length=20, max_length=300)
    dias: list[DiaAcao] = Field(..., min_length=4, max_length=4)
    passos_seguintes: list[PassoAcao] = Field(..., min_length=3, max_length=3)

    # O que vem depois
    depois: list[MovimentoMaior] = Field(..., min_length=2, max_length=3)

    # Impacto financeiro
    impacto: ImpactoFinanceiro

    # Valor da curadoria
    curadoria: ValorCuradoria

    @model_validator(mode="after")
    def encaixes_devem_referenciar_fluxo_atual(self) -> Self:
        """Anti-alucinação: cada encaixe_fluxo da oportunidade deve referenciar
        etapas REAIS do fluxo_atual (validação cross-model — aqui ambos vivem).

        Comparação por substring (case/acento-insensitive): o título da etapa
        deve conter o valor, ou o valor deve conter o título.
        """
        # Encaixe sem fluxo é dado inconsistente (sem fluxo não há onde encaixar)
        encaixes = [o for o in self.oportunidades if o.encaixe_fluxo]
        if encaixes and not self.fluxo_atual:
            raise ValueError(
                "encaixe_fluxo exige fluxo_atual presente no relatório — "
                "sem fluxo_atual, deixe encaixe_fluxo null em todas as oportunidades "
                f"(encontrados em: {[o.num for o in encaixes]})."
            )
        if not self.fluxo_atual:
            return self
        titulos = [f.titulo for f in self.fluxo_atual]
        for o in self.oportunidades:
            if not o.encaixe_fluxo:
                continue
            for campo, valor in (
                ("antes", o.encaixe_fluxo.antes),
                ("depois", o.encaixe_fluxo.depois),
            ):
                if not any(_fold_substring(titulo, valor) for titulo in titulos):
                    raise ValueError(
                        f"Oportunidade {o.num}: encaixe_fluxo.{campo} = '{valor}' "
                        f"não corresponde a nenhuma etapa do fluxo_atual "
                        f"(títulos: {titulos}). Use título EXATO de uma etapa — "
                        f"nunca invente passo."
                    )
        return self

    @model_validator(mode="after")
    def encaixes_nao_devem_se_repetir(self) -> Self:
        """Anti-repetição: duas oportunidades NÃO podem ter o mesmo encaixe.

        Se o fluxo atual tem poucas etapas, várias ferramentas tendem a cair no
        mesmo trecho — repetir o mini-diagrama [antes] → FERRAMENTA → [depois]
        idêntico em oportunidades diferentes é ruído, não informação. Quando o
        encaixe não for DISTINTO, deixe null (a instrução manda preencher só
        quando o ponto é único).
        """
        vistos: dict[tuple[str, str], list[int]] = {}
        for o in self.oportunidades:
            if not o.encaixe_fluxo:
                continue
            chave = (_sem_acento(o.encaixe_fluxo.antes).lower().strip(),
                     _sem_acento(o.encaixe_fluxo.depois).lower().strip())
            vistos.setdefault(chave, []).append(o.num)
        duplicados = {k: v for k, v in vistos.items() if len(v) > 1}
        if duplicados:
            primeiro = next(iter(duplicados.items()))
            raise ValueError(
                f"encaixe_fluxo duplicado entre oportunidades "
                f"{primeiro[1]} (antes={primeiro[0][0]!r}, depois={primeiro[0][1]!r}). "
                f"Cada encaixe deve marcar um ponto DISTINTO do processo; para "
                f"ferramentas que entram no mesmo trecho do fluxo, deixe "
                f"encaixe_fluxo null nas demais."
            )
        return self

    @model_validator(mode="after")
    def lacunas_devem_estar_entre_confirmados(self) -> Self:
        """Posição de lacuna/duvida: nunca como primeira nem última etapa do fluxo_atual.

        Razão semântica:
          - Primeira etapa é o início do processo; lacuna/duvida representam
            INCERTEZA — não pode ser o ponto de partida.
          - Última etapa é o fim do processo; não há "depois" para comparar.
            Lacuna/duvida são "buracos entre X e Y" — sem Y posterior, não faz
            sentido. Uma lacuna/duvida no FIM do fluxo faria o leitor achar
            que é um passo real do processo.

        Regra: tipos[0] deve ser 'confirmado' E tipos[-1] deve ser 'confirmado'.
        Lacunas e dúvidas DEVEM estar ENTRE dois passos confirmados.

        Exceção: quando `fluxo_atual_e_processo_desejado=True`, o fluxo
        descreve o processo DESEJADO/INTENDIDO (greenfield) — o cliente
        ainda não construiu, e o cliente descreveram o fluxo planejado.
        Nesse caso, todas as etapas podem ser 'lacuna'/'duvida' (com
        'detalhe' explicando que é o fluxo desejado, ainda não construído) —
        a regra de boundary (primeira/última = confirmado) é relaxada. O
        campo `detalhe` continua obrigatório para 'lacuna'/'duvida' (regra
        `lacuna_ou_duvida_exige_detalhe`).
        """
        if not self.fluxo_atual:
            return self
        # Greenfield: processo desejado, ainda não construído — boundary relaxada.
        if self.fluxo_atual_e_processo_desejado:
            return self
        tipos = [e.tipo for e in self.fluxo_atual]
        if tipos[0] != TipoFluxoEtapa.confirmado:
            raise ValueError(
                f"fluxo_atual[0] tem tipo '{tipos[0].value}' — "
                f"a PRIMEIRA etapa deve ser 'confirmado' "
                f"(o fluxo começa com um passo conhecido, não com "
                f"uma lacuna/duvida)."
            )
        if tipos[-1] != TipoFluxoEtapa.confirmado:
            raise ValueError(
                f"fluxo_atual termina com tipo '{tipos[-1].value}' "
                f"('{self.fluxo_atual[-1].titulo}'). "
                f"Lacunas/duvidas devem estar ENTRE passos confirmados, "
                f"NUNCA no fim (sem 'depois' para comparar). "
                f"Se a incerteza é o final do processo, mova-a para o "
                f"campo 'detalhe' da ÚLTIMA etapa confirmada."
            )
        return self

    @model_validator(mode="after")
    def encaixes_devem_ser_sequenciais_e_nao_apontar_para_lacuna(self) -> Self:
        """Anti-semantic: encaixe [antes→ferramenta→depois] deve ser sequencial
        e nunca referenciar uma LACUNA (que é "buraco entre X e Y", não destino).

        Complementa `encaixes_devem_referenciar_fluxo_atual` (existência) e
        `encaixes_nao_devem_se_repetir` (unicidade): este aqui garante coerência
        SEMÂNTICA. O encaixe é um PONTO DE INSERÇÃO real, não decoração.

        Regras:
          1. antes.index < depois.index no fluxo_atual (sequência real).
          2. Tipo da etapa referenciada NUNCA pode ser `lacuna` (nem antes,
             nem depois) — a ferramenta entra em lugar que existe, não em buraco.

        Caso típico de falha (visto no report ago/2026):
          - Opp 1, 3, 4 usam a etapa "Quando falta, ninguem percebe" (lacuna)
            como destino do encaixe → bloqueado pela regra 2.
          - Opp 4 tem encaixe invertido (lacuna → ferramenta → Zoom confirmado)
            → bloqueado pela regra 1 (lacuna vem depois de Zoom no fluxo).
        """
        if not self.fluxo_atual:
            return self
        indices_por_titulo: dict[str, int] = {}
        tipos_por_titulo: dict[str, TipoFluxoEtapa] = {}
        for i, etapa in enumerate(self.fluxo_atual):
            indices_por_titulo[etapa.titulo] = i
            tipos_por_titulo[etapa.titulo] = etapa.tipo

        def _resolver_indice(valor: str) -> Optional[int]:
            """Resolve substring match (mesma regra do validator de existência)."""
            for titulo, idx in indices_por_titulo.items():
                if _fold_substring(titulo, valor):
                    return idx
            return None

        for o in self.oportunidades:
            if not o.encaixe_fluxo:
                continue
            antes_idx = _resolver_indice(o.encaixe_fluxo.antes)
            depois_idx = _resolver_indice(o.encaixe_fluxo.depois)
            # Se algum não resolveu, o validator de existência já reclamou;
            # pulamos para não duplicar mensagem.
            if antes_idx is None or depois_idx is None:
                continue
            # Regra 1: ordem sequencial (antes vem antes de depois no fluxo)
            if antes_idx >= depois_idx:
                raise ValueError(
                    f"Oportunidade {o.num}: encaixe_fluxo não é sequencial — "
                    f"'antes' (idx={antes_idx}) vem DEPOIS ou é IGUAL a "
                    f"'depois' (idx={depois_idx}) no fluxo_atual. "
                    f"O encaixe marca um PONTO DE INSERÇÃO: precisa haver "
                    f"passos confirmados entre 'antes' e 'depois'. "
                    f"Se não houver encaixe sequencial claro, deixe "
                    f"encaixe_fluxo=null."
                )
            # Regra 2: nenhum dos lados pode ser etapa do tipo lacuna/duvida
            # (passos incertos não podem ser âncora de um ponto de inserção)
            for campo, idx, valor in (
                ("antes", antes_idx, o.encaixe_fluxo.antes),
                ("depois", depois_idx, o.encaixe_fluxo.depois),
            ):
                titulo = self.fluxo_atual[idx].titulo
                tipo = tipos_por_titulo[titulo]
                if tipo in (TipoFluxoEtapa.lacuna, TipoFluxoEtapa.duvida):
                    raise ValueError(
                        f"Oportunidade {o.num}: encaixe_fluxo.{campo}="
                        f"{valor!r} aponta para etapa do tipo '{tipo.value}' "
                        f"('{titulo}'). Tipos 'lacuna' e 'duvida' são passos "
                        f"INCERTOS (buraco entre X e Y, ou hipótese) — não "
                        f"são etapas reais onde uma ferramenta entra. A "
                        f"ferramenta entra em etapa CONFIRMADA. Se não houver "
                        f"encaixe sequencial claro, deixe encaixe_fluxo=null."
                    )
        return self

    @model_validator(mode="after")
    def nome_cliente_nao_pode_aparecer_no_corpo(self) -> Self:
        """O nome próprio do cliente (extraído de cliente_nome) nunca pode
        aparecer no corpo do relatório — só na capa ('Preparado para').

        Pega os tokens com >= 3 chars de cliente_nome (ex.: 'Ana', 'João')
        e verifica com word boundary em todos os campos de texto do corpo.
        """
        if not self.cliente_nome:
            return self
        tokens = _tokens_nome_proprio(self.cliente_nome)
        if not tokens:
            return self

        campos = [self.dor_principal, self.resultado_esperado, self.plano_lead]
        for o in self.oportunidades:
            campos += [o.dor, o.solucao]
            for alt in (o.simples, o.avancada, o.fronteira):
                if alt is None:
                    continue
                campos += [alt.tool_nome, alt.descricao]
            if o.opcao_equivalente:
                campos += [o.opcao_equivalente.alternativa.tool_nome,
                           o.opcao_equivalente.alternativa.descricao,
                           o.opcao_equivalente.criterio_decisao]
        for d in self.detalhamento:
            campos += [d.conexao_caso, d.dica_rapida]
            if d.toque_humano:
                campos.append(d.toque_humano)
            campos += list(d.rotina_passos)
        campos += [m.como for m in self.depois]
        campos += [p.descricao for p in self.passos_seguintes]
        if self.bonus_processo:
            campos += [self.bonus_processo.contexto, self.bonus_processo.descricao, self.bonus_processo.pergunta_guia]

        for campo in campos:
            if not campo:
                continue
            lower = campo.lower()
            for token in tokens:
                if re.search(rf"\b{re.escape(token.lower())}\b", lower):
                    raise ValueError(
                        f"Nome próprio do cliente ('{token}') apareceu no corpo "
                        f"do relatório: '{campo[:80]}...'. Nomes próprios só na capa "
                        f"('Preparado para'); no corpo use 'você' (1 pessoa) ou "
                        f"'vocês' (2+ pessoas ou empresa)."
                    )
        return self

    def _campos_prosa(self) -> list[tuple[str, str]]:
        """Lista (label, texto) de TODOS os campos de prosa do corpo.

        Fonte única do walker de prosa: anglicismo, tempo de configuração,
        3ª pessoa, travessão e registro você/vocês rodam nos MESMOS campos.
        Citações literais (evidencia, citacao_dor) ficam fora de propósito —
        são fala do cliente e podem conter 3ª pessoa legitimamente.
        """
        campos: list[tuple[str, str]] = []
        campos += [("dor_principal", self.dor_principal),
                   ("resultado_esperado", self.resultado_esperado),
                   ("plano_lead", self.plano_lead)]
        for o in self.oportunidades:
            campos += [(f"Oportunidade {o.num}.solucao", o.solucao),
                       (f"Oportunidade {o.num}.dor", o.dor)]
            for rotulo, alt in (("simples", o.simples), ("avancada", o.avancada),
                                ("fronteira", o.fronteira)):
                if alt is None:
                    continue
                campos += [(f"Oportunidade {o.num}.{rotulo}.descricao", alt.descricao)]
            if o.opcao_equivalente:
                campos += [(f"Oportunidade {o.num}.opcao_equivalente.alternativa.descricao",
                            o.opcao_equivalente.alternativa.descricao),
                           (f"Oportunidade {o.num}.opcao_equivalente.criterio_decisao",
                            o.opcao_equivalente.criterio_decisao)]
            if o.encaixe_fluxo:
                campos += [(f"Oportunidade {o.num}.encaixe.antes", o.encaixe_fluxo.antes),
                           (f"Oportunidade {o.num}.encaixe.depois", o.encaixe_fluxo.depois)]
        for d in self.detalhamento:
            campos += [(f"detalhamento.{d.num}.conexao_caso", d.conexao_caso),
                       (f"detalhamento.{d.num}.dica_rapida", d.dica_rapida)]
            for i, p in enumerate(d.rotina_passos, 1):
                campos += [(f"detalhamento.{d.num}.rotina_passos[{i}]", p)]
            if d.toque_humano:
                campos += [(f"detalhamento.{d.num}.toque_humano", d.toque_humano)]
        for i, e in enumerate(self.fluxo_atual or [], 1):
            campos += [(f"fluxo_atual[{i}].titulo", e.titulo)]
            if e.detalhe:
                campos += [(f"fluxo_atual[{i}].detalhe", e.detalhe)]
        for i, dia in enumerate(self.dias, 1):
            campos += [(f"dias[{i}].tarefa", dia.tarefa)]
        for m in self.depois:
            campos += [("depois.como", m.como)]
        for p in self.passos_seguintes:
            campos += [("passos_seguintes.descricao", p.descricao)]
        if self.bonus_processo:
            campos += [("bonus.contexto", self.bonus_processo.contexto),
                       ("bonus.tipo_experimento", self.bonus_processo.tipo_experimento),
                       ("bonus.descricao", self.bonus_processo.descricao),
                       ("bonus.pergunta_guia", self.bonus_processo.pergunta_guia)]
        return campos

    # NOTA (ago/2026) — deduplicação dos validators de 2ª pessoa de campos
    # próprios do relatório (`dor_principal`, `resultado_esperado`,
    # `plano_lead`) e de `deve_ser_faixa`:
    #
    #   * `deve_ser_faixa` era cópia IDÊNTICA de
    #     `faixa_horas_deve_conter_em_dash` (mesmo campo, mesma condição).
    #   * os três de 2ª pessoa usavam uma lista de padrões MAIS ESTREITA que
    #     `PADROES_TERCEIRA_PESSOA` do walker de prosa abaixo — que cobre os
    #     MESMOS campos com um superconjunto ('a cliente', 'da cliente', 'ela',
    #     'dele', 'delas') e normaliza bordas com espaços.
    #
    # Nenhum dos quatro podia ser red-provado: desligá-los e a suíte seguir
    # verde (descoberto por `tests/validator-red-proof.py`). Regra sem teste é
    # afirmação não falseável — pior que nenhuma, porque parece defesa.
    # O walker abaixo é a fonte única do tom (documentado no docstring dele) e
    # continua aplicando todos esses campos.
    @model_validator(mode="after")
    def prosa_sem_anglicismos(self, info: ValidationInfo) -> Self:
        """Anti-anglicismo na PROSA do relatório (pt-br de uso corrente).

        UX round 2: 'self-host' → 'auto-hospedagem', 'Free' → 'Grátis' etc.
        Nomes de produto do catálogo (ex.: tool_nome 'n8n self-host') são
        permitidos — a checagem roda só nos campos de texto livre (descrição,
        solução, conexão, passos), nunca no tool_nome/ferramenta.

        Este é o validador central da PROSA: cobre anglicismo, tempo de
        configuração e 3ª pessoa nos MESMOS campos (lista única, sem duplicar
        em run-golden-reais.py). Citações literais (evidencia, citacao_dor)
        ficam de fora de propósito — são fala do cliente e podem conter 3ª
        pessoa legitimamente.
        """
        campos = self._campos_prosa()

        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            for label, texto in campos:
                motivo = _prosa_en_ruim(texto)
                if motivo:
                    raise ValueError(
                        f"Prosa ({label}): {motivo}. Escreva direto, sem jargão "
                        f"de IA; 'you' (não 'the client'); ponto ou vírgula, não travessão."
                    )
            return self

        for label, texto in campos:
            termo = _prosa_tem_anglicismo(texto)
            if termo:
                raise ValueError(
                    f"Anglicismo em {label}: '{termo}'. Use pt-br de uso corrente: "
                    f"'auto-hospedagem' (não 'self-host'), 'Grátis' (não 'Free'), "
                    f"'agendamento' (não 'scheduling'), 'visualização' (não "
                    f"'preview'). O relatório é para o cliente brasileiro."
                )
            # Acentuação NÃO é bloqueada no schema por design: regex de palavras
            # é frágil (impossível cobrir o pt-br) e densidade dá falso positivo
            # em texto curto/legítimo. A garantia é a instrução forte na SKILL
            # + o Revisor Contextual (Passo 5.15) que verifica ortografia.
            # `_prosa_sem_acentuacao` fica disponível para testes/auditoria.
            tempo_config = _prosa_tem_tempo_configuracao(texto)
            if tempo_config:
                raise ValueError(
                    f"Tempo de configuração em {label}: '{tempo_config}'. "
                    f"NUNCA estime tempo de configuração/implementação no relatório "
                    f"('configura em 1 dia', 'leva 2 horas', 'setup em 30 min') — "
                    f"LLMs erram estimativas. Economia de tempo (ROI) é outra "
                    f"coisa e continua permitida."
                )
            terceira = _prosa_tem_terceira_pessoa(texto)
            if terceira:
                raise ValueError(
                    f"Texto em terceira pessoa em {label}: '{terceira}'. "
                    f"O relatório fala COM o cliente ('você', 'seu', 'sua'), "
                    f"nunca DELE ('o cliente', 'ele', 'dela'). Citações literais "
                    f"do transcript (evidencia) são exceção e continuam válidas."
                )
        return self

    @model_validator(mode="after")
    def prosa_sem_travessao_e_registro_consistente(self, info: ValidationInfo) -> Self:
        """Anti-AI-slop: prosa sem travessão (—) e com registro você/vocês único.

        Travessão é marca de texto gerado por IA (regra da SKILL.md: ponto
        final ou vírgula; faixa numérica usa – en dash, que é permitido).
        Registro misturado ('você' E 'vocês' no mesmo relatório) também é
        marca de máquina — o relatório escolhe UM: 'você' por padrão;
        'vocês' só se o transcript tiver 2+ pessoas do cliente na conversa
        OU o diagnóstico for para uma empresa (mesmo com um representante
        no papo).
        """
        campos = self._campos_prosa()
        for label, texto in campos:
            trecho = _prosa_tem_travessao(texto)
            if trecho:
                raise ValueError(
                    f"Travessão (—) em {label}: '...{trecho}...'. "
                    f"Use ponto final ou vírgula; travessão é marca de texto "
                    f"gerado por IA. Faixa numérica usa – (en dash), permitida."
                )
        if (info.context or {}).get("idioma", "pt-BR") != "pt-BR":
            return self
        total_voce = 0
        total_voces = 0
        for _label, texto in campos:
            v, vs = _registro_pessoal(texto)
            total_voce += v
            total_voces += vs
        if total_voce >= 1 and total_voces >= 1:
            raise ValueError(
                f"Registro misturado: 'você' ({total_voce}x) e 'vocês' "
                f"({total_voces}x) no mesmo relatório. Escolha UM: 'você' por "
                f"padrão (1 pessoa); 'vocês' apenas se o transcript tiver 2+ "
                f"pessoas do cliente na conversa OU o diagnóstico for para "
                f"uma empresa (mesmo com só um representante no papo)."
            )
        return self

    @model_validator(mode="after")
    def toques_humanos_devem_variar(self) -> Self:
        """Anti-repetição: toque humano deve variar de construção entre cards.

        A regra 'gatilho vs acolhimento' tende a gerar a mesma silhueta em
        todos os cards ('X faz a parte mecânica; a conversa humana continua').
        Cada toque humano deve ser ESPECÍFICO do contexto do cliente e variar.
        Heurística determinística: overlap de vocabulário entre pares + padrão
        de fórmula repetida ('continua/sempre' + 'conversa/humana' em 3+ cards).
        """
        toques = [d.toque_humano for d in self.detalhamento if d.toque_humano]
        if len(toques) < 3:
            return self
        tokens_lista = [_tokens_significativos(t) for t in toques]
        for i in range(len(toques)):
            for j in range(i + 1, len(toques)):
                ov = _overlap_tokens(tokens_lista[i], tokens_lista[j])
                if ov >= 0.55:
                    raise ValueError(
                        f"toque_humano repetitivo entre detalhamento {i + 1} e "
                        f"{j + 1} (overlap {ov:.0%}). Cada toque humano deve ser "
                        f"específico do contexto do cliente e variar de construção "
                        f"— não repita a fórmula 'X; a conversa humana continua'."
                    )
        marcador = re.compile(
            r"(?=.*\b(continua|segue|permanece|sempre)\b)"
            r"(?=.*\b(conversa|humana|humano|acolhimento|retomada)\b)",
            re.IGNORECASE,
        )
        coincidencias = [t for t in toques if marcador.search(t)]
        if len(coincidencias) >= 3:
            raise ValueError(
                f"{len(coincidencias)} toques humanos usam a mesma construção "
                f"'...continua/sempre...conversa/humana...'. Varie: cada toque "
                f"humano deve ser específico (mencione algo que o cliente disse "
                f"ou como ele trabalha), não uma fórmula repetida."
            )
        return self

    @model_validator(mode="after")
    def conteudo_nao_repete_entre_secoes(self) -> Self:
        """Anti-repetição ENTRE seções: dor de oportunidade não pode ser um
        parágrafo-cópia da dor_principal, e o contexto do bônus não pode
        repetir a dor principal.

        A dor principal resume; cada oportunidade aprofunda UM aspecto
        específico com vocabulário próprio — nunca reescrever o mesmo
        parágrafo. Heurística determinística:
          - Só dispara quando a dor da oportunidade é LONGA (>= 12 tokens
            significativos) E overlap de vocabulário com dor_principal
            >= 0.50. Dores curtas (resumo específico, ex.: '7,5h/dia
            digitando leads') são legítimas mesmo com overlap alto — o
            golden volume-alto tem overlap 1.0 com 4-6 tokens.
          - Bônus: contexto com >= 12 tokens e overlap >= 0.50 com a
            dor_principal também é repetição.
        """
        dp_tokens = _tokens_significativos(self.dor_principal)
        if not dp_tokens:
            return self

        for o in self.oportunidades:
            dor_tokens = _tokens_significativos(o.dor)
            if len(dor_tokens) < 12:
                continue
            ov = _overlap_tokens(dor_tokens, dp_tokens)
            if ov >= 0.50:
                raise ValueError(
                    f"Oportunidade {o.num}.dor repete a dor_principal "
                    f"(overlap {ov:.0%} com {len(dor_tokens)} tokens). "
                    f"A dor principal resume; cada oportunidade deve "
                    f"aprofundar UM aspecto específico com vocabulário "
                    f"próprio, sem reescrever o mesmo parágrafo."
                )

        if self.bonus_processo and self.bonus_processo.contexto:
            ctx_tokens = _tokens_significativos(self.bonus_processo.contexto)
            if len(ctx_tokens) >= 12:
                ov = _overlap_tokens(ctx_tokens, dp_tokens)
                if ov >= 0.50:
                    raise ValueError(
                        f"bonus_processo.contexto repete a dor_principal "
                        f"(overlap {ov:.0%}). O contexto do bônus deve trazer "
                        f"um ângulo NOVO (cultura, processo, equipe), não "
                        f"repetir a dor que já foi dita na abertura."
                    )
        return self

    @model_validator(mode="after")
    def matriz_ganhos_deve_listar_apenas_recomendacoes(self) -> Self:
        """Anti-bullshit: itens dos 'Ganhos rápidos' da matriz devem mencionar
        ferramentas que são RECOMENDAÇÕES (slot principal de oportunidades),
        não apenas alternativas (Simples/Avançada/Experimental).

        Heurística: extrai o termo antes de ':' de cada item da matriz e
        verifica se aparece como ferramenta recomendada. Só avisa (não bloqueia)
        porque a extração é imperfeita (texto livre).
        """
        if not self.ganhos_rapidos_matriz:
            return self
        # Ferramentas recomendadas (slot principal)
        recs = {o.ferramenta.lower() for o in self.oportunidades if o.ferramenta}
        # Alternativas (todos os slots exceto fronteira)
        alts = set()
        for o in self.oportunidades:
            if o.simples and o.simples.tool_nome:
                alts.add(o.simples.tool_nome.lower())
            if o.avancada and o.avancada.tool_nome:
                alts.add(o.avancada.tool_nome.lower())
        for item in self.ganhos_rapidos_matriz:
            # Extrair nome antes de ':' (ex.: 'Notion: CRM de...' → 'Notion')
            termo = item.split(":")[0].strip().lower() if ":" in item else ""
            if not termo or len(termo) < 3:
                continue
            # Checar se o termo é uma alternativa e NÃO é recomendação
            if termo in alts and termo not in recs:
                raise ValueError(
                    f"Matriz 'Ganhos rápidos' contém '{item.split(':')[0].strip()}' "
                    f"que é alternativa (não recomendação). A matriz lista APENAS "
                    f"ferramentas recomendadas (slot principal das oportunidades). "
                    f"Recomendações: {sorted(recs)}. "
                    f"Se '{item.split(':')[0].strip()}' é complemento, mova para 'O Que Vem Depois'."
                )
        return self

    @field_validator("impacto")
    @classmethod
    def impacto_deve_ter_faixas(cls, v):
        if "–" not in v.roi_liquido and "~" not in v.roi_liquido:
            raise ValueError(f"ROI deve ser faixa: {v.roi_liquido}")
        if "–" not in v.horas_semana and "~" not in v.horas_semana:
            raise ValueError(f"Horas deve ser faixa: {v.horas_semana}")
        if "–" not in v.custo_ferramentas and "~" not in v.custo_ferramentas:
            raise ValueError(f"Custo ferramentas deve ser faixa: {v.custo_ferramentas}")
        if not v.valor_hora:
            raise ValueError("valor_hora é obrigatório para transparência financeira")
        if not v.base_calculo:
            raise ValueError("base_calculo é obrigatória para transparência financeira")
        return v

    @field_validator("oportunidades")
    @classmethod
    def num_oportunidades_deve_ser_unico(cls, v):
        nums = [o.num for o in v]
        if len(nums) != len(set(nums)):
            raise ValueError(f"Números de oportunidade duplicados: {nums}")
        return v

    @field_validator("detalhamento")
    @classmethod
    def detalhamento_deve_corresponder_oportunidades(cls, v, info):
        if "oportunidades" in info.data:
            opps = info.data["oportunidades"]
            if len(v) != len(opps):
                raise ValueError(
                    f"Detalhamento ({len(v)}) deve ter mesmo número que oportunidades ({len(opps)})"
                )
        return v

    @field_validator("dias")
    @classmethod
    def dias_devem_usar_ferramentas_do_detalhamento(cls, v, info):
        if "detalhamento" not in info.data:
            return v
        nomes_detalhe = {d.nome for d in info.data["detalhamento"]}
        for dia in v:
            # Permite "FerramentaA + FerramentaB" onde ambas existem
            partes = [p.strip() for p in dia.ferramenta.split("+")]
            for parte in partes:
                # Permite match parcial: "Google Agenda" encontra "Google Agenda (Agendamento de horários)"
                if not any(parte in nome for nome in nomes_detalhe):
                    raise ValueError(
                        f"Dia {dia.dia}: '{dia.ferramenta}' não encontrado no detalhamento "
                        f"(nomes disponíveis: {nomes_detalhe})"
                    )
        return v

    @field_validator("curadoria")
    @classmethod
    def curadoria_deve_ser_consistente(cls, v, info):
        if "detalhamento" in info.data:
            if v.num_ferramentas != len(info.data["detalhamento"]):
                raise ValueError(
                    f"Curadoria.num_ferramentas ({v.num_ferramentas}) deve ser "
                    f"{len(info.data['detalhamento'])} (len(detalhamento))"
                )
        if "oportunidades" in info.data:
            if v.num_oportunidades != len(info.data["oportunidades"]):
                raise ValueError(
                    f"Curadoria.num_oportunidades ({v.num_oportunidades}) deve ser "
                    f"{len(info.data['oportunidades'])} (len(oportunidades))"
                )
        return v

    @field_validator("faixa_horas_semana")
    @classmethod
    def faixa_horas_deve_conter_em_dash(cls, v):
        if "\u2013" not in v and "~" not in v:
            raise ValueError(f"faixa_horas_semana deve usar – (em dash): {v}")
        return v

    @field_validator("dor_principal")
    @classmethod
    def dor_principal_interpretiva_sem_assertion_categorica(cls, v):
        """Ver regra em `Oportunidade.dor` — mesma exigência de hedge para
        afirmações categóricas de passado/futuro do workflow do cliente."""
        padrao = _prosa_tem_assertion_categorica_de_cliente_sem_hedge(v)
        if padrao:
            raise ValueError(
                f"dor_principal contém afirmação categórica sobre passado/futuro "
                f"do cliente ('{padrao}') sem hedge. Reporte como INTERPRETAÇÃO "
                f"('pelo que entendi', 'acho que', 'parece', 'pode', 'vale', "
                f"'provavelmente'). Presente factual (do transcript) pode ficar "
                f"direto; só passado/futuro do cliente exige hedge."
            )
        return v

    @field_validator("resultado_esperado")
    @classmethod
    def resultado_esperado_interpretivo_sem_assertion_categorica(cls, v):
        """Ver regra em `Oportunidade.dor` — mesma exigência de hedge."""
        padrao = _prosa_tem_assertion_categorica_de_cliente_sem_hedge(v)
        if padrao:
            raise ValueError(
                f"resultado_esperado contém afirmação categórica sobre passado/futuro "
                f"do cliente ('{padrao}') sem hedge. Reporte como INTERPRETAÇÃO "
                f"('pelo que entendi', 'acho que', 'parece', 'pode', 'vale', "
                f"'provavelmente'). Presente factual pode ficar direto."
            )
        return v

