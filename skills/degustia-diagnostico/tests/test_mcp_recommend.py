"""Testes do recommend() do MCP: escala de nível, aviso localizado e sem_correspondencia.

A escala de nível é difícil de exercitar com o catálogo real (quase toda dor tem
algo no nível iniciante), então o teste injeta um stub de busca — o que valida a
MECÂNICA (subir um nível, marcar e avisar) sem depender de dados.
"""
import importlib.util
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent

def _repo_root(start: Path) -> Path:
    """Walk up to the directory holding .git — resilient to where the skill sits.

    A hardcoded `parents[N]` broke silently when the skill moved out of
    `skills/`; the depth changed and the tests started copying `/tmp`.
    """
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            return p
    return start.parents[-1]

MCP_PATH = _repo_root(SKILL) / "plugin" / "degustia-mcp.py"


@pytest.fixture(scope="module")
def mcp():
    if not MCP_PATH.exists():
        pytest.skip("plugin do MCP não encontrado")
    spec = importlib.util.spec_from_file_location("degustia_mcp_test", MCP_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _registro(nome="Ferramenta X", perfil="Intermediario"):
    return {"nome": nome, "score": 20.0, "perfil_minimo": perfil, "nivel": 2,
            "tag": ["Gateway"], "tags_secundarios": [], "custo_min": 0,
            "custo_max": 0, "plano_free": True, "regiao": ["Global"],
            "matched_tokens": [], "justificativa": "stub"}


def test_escala_um_nivel_com_aviso_pt(mcp, monkeypatch):
    monkeypatch.setattr(mcp, "_buscar",
                        lambda *a, **k: [] if k.get("profile") == "Iniciante" or a[3] == "Iniciante" else [_registro()])
    out = mcp.tool_recommend(pains=[{"pain": "dor qualquer"}], profile="Iniciante", language="pt-BR")
    op = out["opportunities"][0]
    assert op.get("nivel_acima") is True
    assert op.get("perfil_requerido") == "Intermediario"
    assert "exige nível" in op["aviso"]
    assert op["recommended"]["nome"] == "Ferramenta X"


def test_escala_um_nivel_com_aviso_en(mcp, monkeypatch):
    monkeypatch.setattr(mcp, "_buscar",
                        lambda *a, **k: [] if k.get("profile") == "Iniciante" or a[3] == "Iniciante" else [_registro()])
    out = mcp.tool_recommend(pains=[{"pain": "any pain"}], profile="Iniciante", language="en-US")
    op = out["opportunities"][0]
    assert op.get("nivel_acima") is True
    assert "requires" in op["aviso"] and "level" in op["aviso"]


def test_sem_correspondencia_localizado(mcp, monkeypatch):
    monkeypatch.setattr(mcp, "_buscar", lambda *a, **k: [])
    pt = mcp.tool_recommend(pains=[{"pain": "x"}], profile="Iniciante", language="pt-BR")["opportunities"][0]
    en = mcp.tool_recommend(pains=[{"pain": "x"}], profile="Iniciante", language="en-US")["opportunities"][0]
    assert pt.get("sem_correspondencia") and "Nenhuma ferramenta" in pt["hint"]
    assert en.get("sem_correspondencia") and "No catalog tool" in en["hint"]


def test_avancado_nao_escala(mcp, monkeypatch):
    """Não há nível acima de Avancado: a resposta é sem_correspondencia, não escala."""
    monkeypatch.setattr(mcp, "_buscar", lambda *a, **k: [])
    op = mcp.tool_recommend(pains=[{"pain": "x"}], profile="Avancado", language="pt-BR")["opportunities"][0]
    assert op.get("sem_correspondencia") is True
    assert "nivel_acima" not in op
