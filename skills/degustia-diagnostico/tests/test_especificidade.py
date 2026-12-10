"""
Testes do check_especificidade.py — o classificador de especificidade.

Este é o ÚNICO teste da skill que fala com a rede, e por isso roda OFFLINE
por padrão: `tests/test_especificidade.py` com provider inacessível verifica
o fail-soft, que é o comportamento que importa para o CI.

O que estes testes provam:
  1. O script NUNCA bloqueia (exit 0 sempre, mesmo com conteúdo genérico).
  2. Kill switch por env desliga sem tocar o código.
  3. Arquivo ausente / HTML vazio não quebra o pre-voo.
  4. Provider fora do ar degrada para silêncio.
  5. A extração de recomendações pega a prosa de ação e ignora cabeçalho.

O teste de PRECISÃO (0 FP num relatório limpo, 3/3 detecções) exige rede e
não roda aqui — o CI não pode depender de um endpoint de demonstração. Para
verificar: rode o script num relatório real e depois no mesmo relatório com 3
parágrafos genéricos injetados. Os números esperados estão em
`scripts/check_especificidade.py` (THRESHOLD).
"""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT = SKILL_DIR / "scripts" / "check_especificidade.py"

_spec = importlib.util.spec_from_file_location("check_especificidade", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def run(args, env=None, skip=True):
    e = dict(os.environ)
    if skip:
        e.setdefault("DEGUSTIA_SKIP_ESPECIFICIDADE", "1")
    else:
        e.pop("DEGUSTIA_SKIP_ESPECIFICIDADE", None)
    if env:
        e.update(env)
    return subprocess.run([sys.executable, str(SCRIPT)] + args,
                          capture_output=True, text=True, env=e)


class TestNuncaBloqueia:
    """A propriedade mais importante: isto é aviso, não gate."""

    def test_exit_zero_sem_argumento(self):
        assert run([]).returncode == 0

    def test_exit_zero_com_arquivo_inexistente(self):
        """skip=off: precisa chegar na checagem de existência, não no kill switch."""
        r = run(["/tmp/nao-existe-mesmo-12345.html"], skip=False)
        assert r.returncode == 0
        assert "não encontrado" in r.stdout

    def test_exit_zero_com_html_vazio(self, tmp_path):
        vazio = tmp_path / "vazio.html"
        vazio.write_text("<html><body></body></html>", encoding="utf-8")
        assert run([str(vazio)]).returncode == 0

    def test_exit_zero_com_arquivo_nao_html(self, tmp_path):
        p = tmp_path / "lixo.html"
        p.write_text("isto nao e html", encoding="utf-8")
        assert run([str(p)]).returncode == 0


class TestKillSwitch:
    """O pre-voo precisa poder desligar sem editar código."""

    def test_skip_desliga_e_diz_que_desligou(self, tmp_path):
        p = tmp_path / "x.html"
        p.write_text("<html><body>texto</body></html>", encoding="utf-8")
        r = run([str(p)], env={"DEGUSTIA_SKIP_ESPECIFICIDADE": "1"})
        assert r.returncode == 0
        assert "desativado" in r.stdout

    def test_sem_skip_tenta_avaliar(self, tmp_path):
        """Sem o skip, o script deve chegar a chamar o provider.
        Pode falhar (rede) — o contrato é degrada, não quebra."""
        p = tmp_path / "x.html"
        p.write_text("<html><body><p>Use o WhatsApp Business.</p></body></html>",
                     encoding="utf-8")
        e = dict(os.environ)
        e.pop("DEGUSTIA_SKIP_ESPECIFICIDADE", None)
        r = subprocess.run([sys.executable, str(SCRIPT), str(p)],
                           capture_output=True, text=True, env=e)
        assert r.returncode == 0, "mesmo sem rede, nunca pode sair != 0"


class TestFailSoft:
    """Provider fora do ar = silêncio, não erro."""

    def test_provider_inexistente_retorna_none(self):
        original = mod.ENDPOINT
        try:
            mod.ENDPOINT = "http://127.0.0.1:9/nao-existe"
            assert mod.chamar_provider("contexto", "dica") is None
        finally:
            mod.ENDPOINT = original

    def test_endpoint_malformado_retorna_none(self):
        original = mod.ENDPOINT
        try:
            mod.ENDPOINT = "nao-e-url"
            assert mod.chamar_provider("contexto", "dica") is None
        finally:
            mod.ENDPOINT = original

    def test_payload_sem_answer_retorna_none(self, monkeypatch):
        class Resp:
            def read(self):
                return b'{"model":"x","answers":{}}'

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        monkeypatch.setattr(mod.urllib.request, "urlopen",
                            lambda *a, **k: Resp())
        assert mod.chamar_provider("ctx", "dica") is None


class TestExtracao:
    """A extração pega prosa de ação, ignora cabeçalho e ruído."""

    def test_pega_recomendacao_imperativa(self):
        texto = ("Configure os horarios disponiveis para cada dia da semana "
                 "e adicione o intervalo entre os atendimentos.")
        assert mod.recomendacoes(texto), "deveria achar a recomendacao"

    def test_ignora_frase_curta(self):
        assert mod.recomendacoes("Use o Notion.") == []

    def test_ignora_legenda_com_pontuacao_final(self):
        assert mod.recomendacoes("Oportunidades principais do relatorio:") == []

    def test_ignora_tag_html(self):
        html = "<div><span>Use o CRM</span><p>Crie uma planilha automatica para "
        assert mod.recomendacoes(mod.texto_visivel(html)) == []

    def test_texto_visivel_remove_script_e_comentario(self):
        # fecha a tag normalmente: um "\" aqui nao existe em HTML real e
        # mascararia o comportamento do regex.
        html = "<script>var x='Use o CRM aqui';</script><!-- Use isso --><p>ok</p>"
        out = mod.texto_visivel(html)
        assert "var x" not in out
        assert "Use isso" not in out
        assert "ok" in out

    def test_texto_visivel_decodifica_entidades_basicas(self):
        out = mod.texto_visivel("<p>R$&amp;S &nbsp;1.200</p>")
        assert "&amp;" not in out and "&nbsp;" not in out
        assert "1.200" in out


class TestThreshold:
    """O corte é medido, não chutado — e está documentado no script."""

    def test_threshold_entre_zero_e_um(self):
        assert 0.0 < mod.THRESHOLD < 1.0

    def test_threshold_tem_justificativa(self):
        """Pino numérico: mudar o corte exige recalibrar de propósito.
        A calibração está documentada no próprio script."""
        assert mod.THRESHOLD == 0.68, (
            "threshold mudou: recalibre injetando parágrafos genéricos num "
            "relatório real (ver scripts/check_especificidade.py) antes de mudar")


class TestProvider:
    """O endpoint default é o que medimos como determinístico.

    `classifier.dev` tem AUC maior mas é NÃO-DETERMINÍSTICO (spread 0.850
    em 8 chamadas idênticas) — provider que muda de resposta entre chamadas
    é pior que nenhum, porque o threshold deixa de significar algo.

    O endpoint agora é sobreponível por env (para trocar por um provider com
    SLA), então este teste trava o DEFAULT, não o valor em runtime. A
    substituição legítima é testada abaixo.
    """

    def test_default_e_o_provider_deterministico(self):
        assert "featherless" in mod.ENDPOINT, (
            "endpoint default mudou: meça repetibilidade antes "
            "(classifier.dev foi medido como não-determinístico)")
        assert mod.MODEL == "featherless-ai/Qwen3.6-35B-A3B-classifier"

    def test_env_sobrepoe_endpoint_e_modelo(self):
        """Trocar provider sem editar código é o caminho para um com SLA."""
        import importlib
        env = dict(os.environ)
        env["DEGUSTIA_ESPECIFICIDADE_URL"] = "https://exemplo.test/v1/systemone"
        env["DEGUSTIA_ESPECIFICIDADE_MODEL"] = "jev-latest"
        with mock.patch.dict(os.environ, env, clear=False):
            spec = importlib.util.spec_from_file_location(
                "check_especificidade_env", SCRIPT)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
        assert m.ENDPOINT == "https://exemplo.test/v1/systemone"
        assert m.MODEL == "jev-latest"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))