"""
Testes de "teste do teste": as regras de curadoria realmente rejeitam lixo?

Por que existe (dez/2026):
  A Regra 52 (entries auditáveis) foi escrita porque se MEDIU que uma
  ferramenta inventada passava por tudo: URL inexistente,
  `quando_usar: ["a"]`, `descricao_curta: "curta"`, prosa vazia — build-index,
  check-drift, Regras 16–51, pre-commit inteiro e CI, todos verdes.

  Um gate que nunca foi visto rejeitando não é um gate, é uma esperança. Estes
  testes plantam uma entry deliberadamente ruim NUNCA no repo real (copiam a
  skill para um tmp), rodam o validador e exigem exit != 0 com a mensagem certa.

Roda: python3 -m pytest tests/test_gates_catalogo.py -v
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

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

REPO_ROOT = _repo_root(SKILL_DIR)

ENTRY_RUIM = """---

nome: Ferramenta Inventada
tag: [Dev]
nivel: 5
custo_min: 5
custo_max: 999
{moeda}
{periodo}
plano_free: true
plano_free_limitacao: "x"
url: "{url}"
descricao_curta: "{desc}"
perfil_minimo: Avancado
tags_secundarios: [Analytics]
quando_usar:
{quando_usar}
quando_nao:
  - "b"
complementa: [{relacao}]
substitui: []
substituido_por: []
features:
{features}
licenca: "MIT"
regiao: [Global]
---
- **[Dev] Ferramenta Inventada** — sem prosa.

### DICA_RAPIDA — Nível 5"""


def _copia_da_skill(tmp_path: Path) -> Path:
    """Copia o REPO inteiro para um tmp — os testes NUNCA tocam o repo real.

    Não basta copiar a skill: os validadores resolvem a raiz do repo e leem
    arquivos fora da skill. Copiar só a skill dá FileNotFoundError em vez de
    validar — por isso a cópia é da raiz inteira.
    """
    dst = tmp_path / "repo"
    shutil.copytree(
        REPO_ROOT,
        dst,
        ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", ".pytest_cache", ".git", "node_modules",
            "degustia-output",
        ),
    )
    # Mirror wherever the skill lives relative to the repo root, so this keeps
    # working whether the repo keeps it under `skills/` or `skills/`.
    return dst / SKILL_DIR.relative_to(REPO_ROOT)


def _plantar_e_validar(tmp_path: Path, **kw) -> subprocess.CompletedProcess:
    skill = _copia_da_skill(tmp_path)
    params = dict(
        moeda="moeda: USD",
        periodo="periodo: mes",
        url="https://nao-existe-mesmo-12345.example",
        desc="curta",
        quando_usar='  - "a"',
        relacao="Ferramenta Que Nao Existe",
        features='  - "x"',
    )
    params.update(kw)
    alvo = skill / "references" / "ferramentas" / "nivel-5.md"
    alvo.write_text(
        alvo.read_text(encoding="utf-8").replace(
            "### DICA_RAPIDA — Nível 5", ENTRY_RUIM.format(**params)
        ),
        encoding="utf-8",
    )
    # o índice precisa refletir a entrada plantada para o validador vê-la
    subprocess.run(
        [sys.executable, "scripts/build-index.py"],
        cwd=skill,
        capture_output=True,
        check=False,
    )
    return subprocess.run(
        [sys.executable, "tests/validate-recommendation-policy.py"],
        cwd=skill,
        capture_output=True,
        text=True,
        check=False,
    )


def test_entry_inventada_e_rejeitada(tmp_path):
    """A entry que passava em tudo antes da Regra 52 agora falha."""
    r = _plantar_e_validar(tmp_path)
    assert r.returncode != 0, (
        "entry com URL inexistente, descricao_curta de 5 chars, itens de 1 char "
        "e relações inexistentes PASSOU no validador — a Regra 52 regrediu"
    )
    assert "Regra 52" in r.stdout + r.stderr
    assert "Ferramenta Inventada" in r.stdout + r.stderr


@pytest.mark.parametrize(
    "campo,valor,esperado",
    [
        ("desc", "curta", "descricao_curta"),
        ("quando_usar", '  - "a"', "quando_usar"),
        ("features", '  - "x"', "features"),
        ("relacao", "Ferramenta Que Nao Existe", "complementa"),
    ],
)
def test_cada_campo_raso_e_apontado(tmp_path, campo, valor, esperado):
    """A mensagem diz QUAL campo está errado, não só que algo está."""
    r = _plantar_e_validar(tmp_path, **{campo: valor})
    assert r.returncode != 0
    assert esperado in r.stdout + r.stderr


def test_moeda_invalida_e_rejeitada(tmp_path):
    """`moeda` nunca era validada antes da Regra 52."""
    r = _plantar_e_validar(
        tmp_path,
        moeda="moeda: XYZ",
        desc="Descrição longa o suficiente para passar no limite de quarenta.",
        quando_usar='  - "cenário real que decide a recomendação"',
        relacao="LiteLLM",
        features='  - "um"\n  - "dois"\n  - "três"',
    )
    assert r.returncode != 0
    assert "moeda" in r.stdout + r.stderr


def test_periodo_invalido_e_rejeitado(tmp_path):
    """`periodo` nunca era validada antes da Regra 52."""
    r = _plantar_e_validar(
        tmp_path,
        periodo="periodo: semana",
        desc="Descrição longa o suficiente para passar no limite de quarenta.",
        quando_usar='  - "cenário real que decide a recomendação"',
        relacao="LiteLLM",
        features='  - "um"\n  - "dois"\n  - "três"',
    )
    assert r.returncode != 0
    assert "periodo" in r.stdout + r.stderr


def test_relacao_externa_nao_conferida_e_rejeitada(tmp_path):
    """Nome externo fora de _EXTERNOS_OK exige conferência humana."""
    r = _plantar_e_validar(
        tmp_path,
        desc="Descrição longa o suficiente para passar no limite de quarenta.",
        quando_usar='  - "cenário real que decide a recomendação"',
        relacao="Ferramenta Externa Nunca Conferida",
        features='  - "um"\n  - "dois"\n  - "três"',
    )
    assert r.returncode != 0
    assert "_EXTERNOS_OK" in r.stdout + r.stderr


def test_relacao_externa_conferida_passa(tmp_path):
    """Contraprova: LiteLLM está em _EXTERNOS_OK e não pode ser bloqueado."""
    r = _plantar_e_validar(
        tmp_path,
        desc="Descrição longa o suficiente para passar no limite de quarenta.",
        quando_usar='  - "cenário real que decide a recomendação"',
        relacao="LiteLLM",
        features='  - "um"\n  - "dois"\n  - "três"',
    )
    saida = r.stdout + r.stderr
    if r.returncode != 0:
        assert "_EXTERNOS_OK" not in saida, (
            "LiteLLM está na lista de externos conferidos e foi rejeitado — "
            "a Regra 52 está com falso positivo"
        )


def test_nome_duplicado_e_rejeitado(tmp_path):
    """Regra 51: `nome` repetido — o build-index engole em silêncio."""
    skill = _copia_da_skill(tmp_path)
    alvo = skill / "references" / "ferramentas" / "nivel-5.md"
    dup = """---

nome: Bifrost
tag: [Gateway]
nivel: 5
custo_min: 0
custo_max: 0
moeda: USD
periodo: mes
plano_free: true
plano_free_limitacao: "x"
url: "https://duplicata.example"
descricao_curta: "Duplicata de teste com descrição longa o suficiente para passar."
perfil_minimo: Avancado
tags_secundarios: [Dev]
quando_usar:
  - "cenário de teste longo o suficiente para passar no limite"
quando_nao:
  - "outro cenário de teste longo o suficiente para passar"
complementa: []
substitui: []
substituido_por: []
features:
  - "um"
  - "dois"
  - "três"
licenca: "MIT"
regiao: [Global]
---
- **[Gateway] Bifrost duplicado** — teste.

### DICA_RAPIDA — Nível 5"""
    alvo.write_text(
        alvo.read_text(encoding="utf-8").replace("### DICA_RAPIDA — Nível 5", dup),
        encoding="utf-8",
    )
    subprocess.run(
        [sys.executable, "scripts/build-index.py"],
        cwd=skill,
        capture_output=True,
        check=False,
    )
    r = subprocess.run(
        [sys.executable, "tests/validate-recommendation-policy.py"],
        cwd=skill,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode != 0
    assert "Regra 51" in r.stdout + r.stderr
