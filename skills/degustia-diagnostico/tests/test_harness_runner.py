"""
Testes do runner de regressão com LLM (tests/harness/run-regressao-opencode.py).

Por que existe (nov/2026):
  O runner tinha como default `opencode/deepseek-v4-flash-free`, id que saiu
  do catálogo do provedor. O sintoma era caro e opaco: cada fixture queimava
  3 tentativas × 25min de timeout para receber "Model unavailable" — que não
  é rate limit e não passa com backoff. Quem rodasse a suite achava que era
  instabilidade do provider.

  Agora o runner tem PREFLIGHT (checa `opencode models` antes de qualquer
  chamada) e quebra na hora em "model unavailable". Estes testes travam as
  duas garantias com um `opencode models` falso — determinístico, sem LLM,
  sem rede, sem CLI instalado.

Roda: python3 -m pytest tests/test_harness_runner.py -v
"""
import importlib.util
import subprocess
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
RUNNER_PATH = SKILL_DIR / "tests" / "harness" / "run-regressao-opencode.py"


@pytest.fixture(scope="module")
def runner():
    """Carrega o runner (nome com hífen → importlib)."""
    spec = importlib.util.spec_from_file_location("run_regressao_opencode", RUNNER_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FakeResult:
    def __init__(self, stdout: str = "", returncode: int = 0, stderr: str = ""):
        self.stdout = stdout
        self.returncode = returncode
        self.stderr = stderr


def _patch_models(monkeypatch, stdout: str, returncode: int = 0):
    """Faz `opencode models` devolver stdout fixo."""
    calls = []

    def _fake_run(cmd, *args, **kwargs):
        calls.append(cmd)
        return _FakeResult(stdout=stdout, returncode=returncode)

    monkeypatch.setattr(subprocess, "run", _fake_run)
    return calls


class TestPreflightDeModelo:
    def test_modelo_padrao_existe_no_catalogo(self, runner, monkeypatch):
        """O default do runner tem que estar no catálogo do opencode CLI.

        Este é o teste que pega a regressão real: o id do modelo saiu de
        linha e ninguém avisou porque o runner só descobria 75min depois.
        """
        _patch_models(monkeypatch, "opencode/deepseek-v4.1-flash-free\n")
        ok, msg = runner._model_disponivel()
        assert ok, (
            f"O modelo default do runner não existe mais no catálogo: {msg}. "
            "Atualize a constante MODEL (ou o env REGRESSAO_OPENCODE_MODEL)."
        )

    def test_modelo_retirado_e_rejeitado_rapido(self, runner, monkeypatch):
        """Modelo fora do catálogo → recusa imediata, com pista de candidatos."""
        _patch_models(monkeypatch, "opencode/deepseek-v4.1-flash-free\n")
        monkeypatch.setattr(runner, "MODEL", "opencode/deepseek-v4-flash-free")
        ok, msg = runner._model_disponivel()
        assert not ok, "Um modelo inexistente não pode passar no preflight."
        assert "deepseek-v4.1-flash-free" in msg, (
            f"A mensagem deve sugerir o modelo mais próximo. Obtida: {msg!r}"
        )
        assert "REGRESSAO_OPENCODE_MODEL" in msg, (
            f"A mensagem deve dizer como corrigir. Obtida: {msg!r}"
        )

    def test_aceita_id_com_ou_sem_prefixo_de_provider(self, runner, monkeypatch):
        """O CLI lista 'provider/modelo'; versões antigas listavam só o id."""
        _patch_models(monkeypatch, "deepseek-v4.1-flash-free\n")
        ok, _ = runner._model_disponivel()
        assert ok, "O preflight deve aceitar o id sem prefixo de provider."

    def test_cli_quebrado_nao_derruba_o_runner(self, runner, monkeypatch):
        """`opencode models` fora do ar → recusa clara, não traceback."""
        _patch_models(monkeypatch, "", returncode=1)
        ok, msg = runner._model_disponivel()
        assert not ok, "Se o CLI falha, o preflight deve recusar (não assumir ok)."
        assert "opencode models" in msg, f"Mensagem deve citar o comando. Obtida: {msg!r}"

    def test_cli_inexistente_nao_derruba_o_runner(self, runner, monkeypatch):
        """Sem o binário opencode → recusa clara, não traceback."""

        def _boom(cmd, *args, **kwargs):
            raise FileNotFoundError("opencode não encontrado")

        monkeypatch.setattr(subprocess, "run", _boom)
        ok, msg = runner._model_disponivel()
        assert not ok
        assert "opencode models" in msg, f"Mensagem deve citar o comando. Obtida: {msg!r}"


class TestModelUnavailableNaoRepete:
    def test_erro_de_modelo_aborta_as_tentativas(self, runner):
        """'Model unavailable' não é rate limit: não pode entrar no backoff."""
        assert runner.MODEL_UNAVAILABLE_RE.search("Error: Model unavailable: opencode/x")
        assert not runner.MODEL_UNAVAILABLE_RE.search("Rate limit exceeded")

    def test_rate_limit_ainda_e_detectado(self, runner):
        """O backoff de rate limit continua existindo (não regrediu)."""
        assert runner.RATE_LIMIT_RE.search("Rate limit exceeded")
        assert runner.RATE_LIMIT_RE.search("HTTP 429")


class TestCotaDoProvedorAbortaORun:
    """Cota esgotada é condição do provedor inteiro, não da fixture.

    Regressão real (nov/2026): o free tier do opencode esgotou e o runner
    tentou 3× cada uma das 7 fixtures de `[Automação]`, recebendo o mesmo
    "Free usage limit reached" — 21 tentativas para um erro que só se resolve
    trocando de provedor.
    """

    @pytest.mark.parametrize(
        "saida",
        [
            "Error: Free usage limit reached. Connect a provider or subscribe.",
            "The Token Plan usage limit has been reached. (2067)",
            "You exceeded your current quota, please check your plan",
            "Error: Model access is disabled.",
        ],
    )
    def test_reconhece_cota_esgotada(self, runner, saida):
        assert runner.PROVIDER_QUOTA_RE.search(saida), (
            f"Cota esgotada não detectada em: {saida!r} — o runner vai repetir "
            "a mesma falha em todas as fixtures."
        )

    @pytest.mark.parametrize(
        "saida",
        ["Rate limit exceeded", "HTTP 429 Too Many Requests", "timeout após 1500s"],
    )
    def test_nao_confunde_com_rate_limit_ou_timeout(self, runner, saida):
        assert not runner.PROVIDER_QUOTA_RE.search(saida), (
            f"{saida!r} é transitório (ou não é cota) e não pode abortar o run."
        )

    def test_aborta_o_run_na_primeira_ocorrencia(self, runner, monkeypatch, tmp_path):
        """Sai com 3 na primeira fixture, sem retry, backoff nem ir para a próxima."""
        golden = tmp_path / "golden"
        golden.mkdir()
        (golden / "regressao-alpha.txt").write_text("transcript")
        (golden / "regressao-beta.txt").write_text("transcript")
        output = tmp_path / "output"
        output.mkdir()

        class _FakeHarness:
            def carregar_transcript(self, t):
                return {"tipo": "encorpado", "vcard": {}}

            def montar_prompt_subagente(self, tr):
                return "prompt"

            def validar_html(self, *a):
                return True

        class _FakeBatch:
            def ja_validado(self, nome):
                return False

            def marcar_validado(self, nome):
                raise AssertionError("nada deveria ser marcado com cota esgotada")

        chamadas = []

        def _fake_opencode(prompt, nome):
            chamadas.append(nome)
            return False, "Error: Free usage limit reached. Connect a provider."

        def _sem_sleep(s):
            raise AssertionError("cota esgotada não é rate limit: não pode dormir")

        monkeypatch.setattr(runner, "_load_harness", lambda: _FakeHarness())
        monkeypatch.setattr(runner, "_load_done", lambda: _FakeBatch())
        monkeypatch.setattr(runner, "_model_disponivel", lambda: (True, runner.MODEL))
        monkeypatch.setattr(runner, "GOLDEN_DIR", golden)
        monkeypatch.setattr(runner, "OUTPUT_DIR", output)
        monkeypatch.setattr(runner, "DONE", tmp_path / ".regressao-done")
        monkeypatch.setattr(runner, "rodar_opencode", _fake_opencode)
        monkeypatch.setattr(runner.time, "sleep", _sem_sleep)
        monkeypatch.setattr("sys.argv", ["runner"])

        assert runner.main() == 3, "A cota esgotada deve sair com código 3."
        assert chamadas == ["regressao-alpha"], (
            f"Deve parar na primeira fixture, sem retry nem próxima. Chamadas: {chamadas}"
        )
