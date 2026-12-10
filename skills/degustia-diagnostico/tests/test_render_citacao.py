"""Citação no Sutil: renderiza quando presente; remove o bloco quando ausente.

Regressão do gap achado no teste ponta-a-ponta (2026-10): o template Sutil tinha
o CSS `.quote` e o MARKER_MAP `CITACAO`, mas não o bloco no markup — a citação
era extraída e descartada.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


def _render(citacao):
    d = {
        "confianca_input": "alta", "campos_inferidos": [], "nota_sobre_input": None,
        "dores_mapeadas": ["a", "b"], "titulo_curto": "t", "cliente_nome": "Ana",
        "data": "outubro/2026", "label_servico": "Curadoria Sutil",
        "resumo_dor": ("Você recebe pedidos e anota à mão, então alguns ficam sem retorno "
                       "e você não sabe o combinado."),
        "citacao_literal": citacao,
        "ganhos": [{"dor_atual": "Cada pedido chega e você responde um por um anotando à mão.",
                    "solucao_simples": "Separar o atendimento em um canal só.",
                    "ferramenta": "WhatsApp Business",
                    "contraste_simples": "Um toque mostra os pendentes.",
                    "primeiro_passo": "Instale o WhatsApp Business e crie as etiquetas."}],
        "suposicao": "Você tem um tempo curto para organizar.",
        "primeirissimo_passo": "Comece pelo WhatsApp Business e marque os pedidos.",
    }
    with tempfile.TemporaryDirectory() as t:
        j = Path(t) / "r.json"
        h = Path(t) / "r.html"
        j.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "render.py"), "sutil", str(j), str(h)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-400:]
        return h.read_text(encoding="utf-8")


def test_citacao_renderiza_quando_presente():
    html = _render("Acontece umas 15 a 20 vezes por dia.")
    assert "<blockquote" in html and "Acontece umas 15 a 20 vezes por dia." in html


def test_citacao_ausente_remove_bloco():
    html = _render(None)
    assert 'class="quote"' not in html  # sem caixa vazia
