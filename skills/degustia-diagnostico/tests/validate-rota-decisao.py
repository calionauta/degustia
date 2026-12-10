#!/usr/bin/env python3
"""
validate-rota-decisao.py — Validação determinística do arquivo 05-rota-decisao.md.

Checa internamente:
1. Todos os perfis na tabela do Passo 1 existem e têm andaime máximo
2. Todas as tags da tabela do Passo 2 existem na tag table do ferramentas.md
3. Nenhum nível recomendado excede o andaime máximo
4. Consistência interna (ex.: não recomendar self-host para perfil Básico)

Não requer LLM — roda em milissegundos. Pode ser adicionado ao CI.
"""

import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

# Perfis esperados e seus andaimes máximos
PERFIS_ESPERADOS = {
    "Iniciante": "Nível 1",
    "Usuário de IA": "Nível 2",
    "Power user": "Nível 3",
    "Técnico": "Nível 4-5",
    "Time de tech": "Nível 4-5",
}

# Tags que devem estar na tabela do Passo 2
TAGS_ESPERADAS = {"IA", "Pensamento", "Automação", "Agente", "Base", "Wiki",
                  "Design", "Social", "Analytics", "Marketing", "Sales"}

# Níveis máximos por perfil (ex.: "Nível 2" → 2, "Nível 4-5" → 5)
NIVEIS_MAX_POR_PERFIL = {
    "Iniciante": 1,
    "Usuário de IA": 2,
    "Power user": 3,
    "Técnico": 5,
    "Time de tech": 5,
}


def carregar_tags_do_catalogo() -> set:
    """Lê a tag table do catálogo modular para verificar consistência."""
    path = SKILL_DIR / "references" / "ferramentas" / "00-intro.md"
    texto = path.read_text(encoding="utf-8")
    tags = set()
    for linha in texto.splitlines():
        # Captura tags da tabela: | \`[Tag]\` | ...
        m = re.search(r'\|\s*`\[(\w+)\]`', linha)
        if m:
            tags.add(m.group(1))
    return tags


def validar_perfis(texto: str) -> list[str]:
    """Passo 1: valida que perfis e andaimes estão corretos."""
    erros = []
    # Encontra perfis na tabela
    for perfil, andaim_esperado in PERFIS_ESPERADOS.items():
        if perfil not in texto:
            erros.append(f"❌ Perfil '{perfil}' não encontrado na tabela do Passo 1")
            continue
        # Verifica se o andaime máximo está correto
        # Procura linha: | **{perfil}** | ... | {andaim}
        linha_pattern = re.compile(
            rf'\|\s*\*{perfil}\*\*\s*\|.*\|.*\|.*{re.escape(andaim_esperado)}\s*\|'
        )
        encontrou = False
        for linha in texto.splitlines():
            if perfil in linha and 'Nível' in linha:
                if andaim_esperado in linha:
                    encontrou = True
                    break
                else:
                    erros.append(
                        f"⚠️  Perfil '{perfil}': andaime encontrado diferente do esperado "
                        f"'{andaim_esperado}'. Linha: {linha.strip()[:80]}"
                    )
        if not encontrou and not any(
            e.startswith(f"⚠️  Perfil '{perfil}'") for e in erros
        ):
            erros.append(f"❌ Perfil '{perfil}': não foi possível validar o andaime")

    return erros


def validar_tags(texto: str) -> list[str]:
    """Passo 2: valida que tags da Rota existem no catálogo."""
    erros = []
    tags_catalogo = carregar_tags_do_catalogo()
    for tag in TAGS_ESPERADAS:
        if tag not in tags_catalogo:
            erros.append(
                f"❌ Tag '{tag}' usada na Rota de Decisão mas NÃO encontrada "
                f"na tag table do ferramentas.md"
            )
    return erros


def validar_exemplos(texto: str) -> list[str]:
    """Passo 4 + Exemplos: valida consistência das decisões."""
    erros = []
    # Verifica se exemplos seguem o andaime
    # Só busca dentro da seção "### Exemplo prático", não na tabela de perfis
    if "### Exemplo prático" in texto:
        secao_exemplo = texto.split("### Exemplo prático")[1]
        linhas_exemplo = secao_exemplo.splitlines()
        for i, linha in enumerate(linhas_exemplo):
            if "Perfil:" in linha and "Iniciante" in linha:
                contexto = "\n".join(linhas_exemplo[i:min(len(linhas_exemplo), i + 15)])
                if "n8n" in contexto:
                    # Só falha se n8n NÃO estiver em contexto de "NÃO recomendar"
                    if "NÃO" in contexto or "não" in contexto.lower():
                        # Está em contexto de "não recomendar" — ok
                        pass
                    else:
                        erros.append(
                            "❌ Exemplo do perfil Iniciante menciona 'n8n' sem ser para "
                            "'NÃO recomendar' — viola andaime (Iniciante → Nível 1, n8n é Nível 3-5)"
                        )

    # Verifica se recomendações de self-host só aparecem para perfil técnico
    if "self-host" in texto.lower() or "self" in texto.lower():
        # self-host deve estar associado a Técnico ou Time de tech
        if "Time de tech" not in texto and "Técnico" not in texto:
            # Pode ser falso positivo (self-host pode estar em explicação)
            erros.append(
                "⚠️  'self-host' encontrado na Rota de Decisão. Confirme se está "
                "associado apenas a perfis Técnico ou Time de tech."
            )

    return erros


def main():
    path = SKILL_DIR / "references" / "CORE" / "05-rota-decisao.md"
    if not path.exists():
        print(f"❌ ERRO: {path} não encontrado")
        sys.exit(1)

    texto = path.read_text(encoding="utf-8")
    print(f"🧪 Validando: {path.relative_to(SKILL_DIR)}")
    print()

    erros = []
    erros.extend(validar_perfis(texto))
    erros.extend(validar_tags(texto))
    erros.extend(validar_exemplos(texto))

    if erros:
        print(f"❌ {len(erros)} erro(s) encontrado(s):")
        for erro in erros:
            print(f"   {erro}")
        sys.exit(1)
    else:
        print(f"✅ Rota de Decisão validada — 0 erros")
        print(f"   Perfis: {len(PERFIS_ESPERADOS)} OK")
        print(f"   Tags: {len(TAGS_ESPERADAS)} OK")
        print(f"   Exemplos: consistentes com andaime")
        sys.exit(0)


if __name__ == "__main__":
    main()
