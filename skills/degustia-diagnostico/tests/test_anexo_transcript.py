"""Anexo do transcript ao relatório (--transcript no render.py).

O anexo é o único ponto do relatório que contém fala crua do entrevistado, por
isso ele fica FORA da validação do corpo (o validador rejeita padrões proibidos
em qualquer lugar do HTML). Estes testes garantem que:

  1. sem transcript o render é byte a byte o de antes (goldens não driftam);
  2. com transcript o corpo validado não muda e a conversa entra verbatim;
  3. o payload de metadados é seguro (nada quebra o HTML/atributo);
  4. o documento continua fechado e válido.

Os oráculos são estruturais (presença/igualdade), não de prosa — sobrevivem a
edições de texto no relatório.
"""

import html as html_mod
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
RENDER = SKILL_DIR / "scripts" / "render.py"

CONVERSA = """TRANSCRIPT DE ENTREVISTA — Sommelier de IA
Participante: Ana
Data: 2026-08-14

[Contexto]
E: Como você faz hoje quando um cliente pede um orçamento?
P: Eu pego no WhatsApp, copio pro Excel e monto o PDF na mão -- sempre do mesmo jeito.

Tem um trecho com "aspas", <tags> e & (e comercial) pra testar o escape.
"""


def _payload_minimo():
    """Payload Encorpado válido: o stub do app (fonte única, sem LLM)."""
    return json.loads((SKILL_DIR / "tests" / "fixtures" / "stub-encorpado.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def renders(tmp_path_factory):
    """Renderiza o mesmo payload com e sem transcript, uma vez por módulo."""
    tmp = tmp_path_factory.mktemp("anexo")
    json_path = tmp / "r.json"
    json_path.write_text(json.dumps(_payload_minimo(), ensure_ascii=False), encoding="utf-8")
    tr_path = tmp / "conversa.md"
    tr_path.write_text(CONVERSA, encoding="utf-8")

    sem = tmp / "sem.html"
    com = tmp / "com.html"
    for destino, extra in ((sem, []), (com, ["--transcript", str(tr_path)])):
        r = subprocess.run(
            [sys.executable, str(RENDER), "encorpado", str(json_path), str(destino), *extra],
            capture_output=True, text=True, cwd=str(SKILL_DIR),
        )
        assert r.returncode == 0, r.stderr[-800:]
    return sem.read_text(encoding="utf-8"), com.read_text(encoding="utf-8")


def _pre(html: str) -> str:
    m = re.search(r'<pre id="transcript-conteudo"[^>]*>(.*?)</pre>', html, re.S)
    assert m, "seção da conversa ausente do relatório"
    return html_mod.unescape(m.group(1)).strip()


class TestSemTranscript:
    def test_render_intacto(self, renders):
        """Sem --transcript nada é injetado: o golden segue idêntico."""
        sem, _ = renders
        assert "degustia:transcript" not in sem
        assert "id=\"sec-conversa\"" not in sem
        assert "window.print()" not in sem
        assert "#sec-conversa" not in sem

    def test_fecha_o_documento(self, renders):
        sem, _ = renders
        assert sem.rstrip().endswith("</html>")
        assert sem.count("</html>") == 1


class TestComTranscript:
    def test_corpo_validado_nao_muda(self, renders):
        """O anexo só acrescenta: o relatório validado sai idêntico.

        Desconta exatamente as três adições do anexo (meta/style no <head>,
        linha no sumário e a seção final). Se sobrar qualquer diferença, o
        anexo mexeu no corpo que o validador audita — e aí o `ok` do relatório
        passaria a depender de haver conversa anexada ou não.
        """

        def sem_anexo(h):
            h = re.sub(r'<meta name="degustia:transcript"[^\n]*\n<style>.*?</style>\n', "", h, count=1, flags=re.S)
            h = re.sub(r'\s*<li><a href="#sec-conversa">[^<]*</a></li>', "", h)
            if '<div class="conversa-wrap">' in h:
                # O anexo reabre `.page`: devolve o fechamento que ele consumiu.
                h = h[:h.index('<div class="conversa-wrap">')]
                if not h.endswith("</div>"):
                    h += "</div>"
            return h.replace("</body>\n</html>", "").rstrip()

        sem, com = renders
        assert "<style>" in com[com.index("degustia:transcript"):]
        assert sem_anexo(sem) == sem_anexo(com)

    def test_conversa_verbatim(self, renders):
        """A conversa sai literal — é a fonte das citações do relatório."""
        _, com = renders
        assert _pre(com) == CONVERSA.strip()

    def test_escape_de_html(self, renders):
        """Fala com < > & " não pode virar markup nem quebrar o documento."""
        _, com = renders
        pre = _pre(com)
        assert '"aspas"' in pre and "<tags>" in pre and "& (e comercial)" in pre
        assert com.count("</html>") == 1
        assert com.rstrip().endswith("</html>")

    def test_metadados_seguros(self, renders):
        """O payload vive em atributo: nada de `--` cru nem `"` solto."""
        _, com = renders
        m = re.search(r'<meta name="degustia:transcript" content="([^"]*)"', com)
        assert m, "payload de metadados ausente"
        assert m.group(1).startswith("anchor:")
        assert "--" not in m.group(1)

    def test_ancora_e_pdf(self, renders):
        """Usuário acha a conversa (link + TOC) e consegue salvar em PDF."""
        _, com = renders
        assert '<li><a href="#sec-conversa">' in com
        assert 'class="conversa-wrap"' in com
        assert "window.print()" in com
        assert "@media print{.pdf-wrap,.conversa-wrap{display:none;}}" in com

    def test_validacao_do_anexo_nao_quebra(self, renders, tmp_path):
        """O relatório anexado continua passando no validador do corpo."""
        _, com = renders
        alvo = tmp_path / "anexado.html"
        alvo.write_text(com, encoding="utf-8")
        r = subprocess.run(
            [sys.executable, str(SKILL_DIR / "scripts" / "validate_report.py"),
             str(alvo), "--tipo", "encorpado"],
            capture_output=True, text=True, cwd=str(SKILL_DIR),
        )
        # 0 = ok, 2 = ok com avisos; 1 = falha de verdade.
        assert r.returncode in (0, 2), (r.stdout + r.stderr)[-800:]


class TestTetoDeTamanho:
    """O anexo não passa pela validação do corpo: precisa de teto próprio."""

    def _render(self, tmp_path, conversa, limite=None):
        json_path = tmp_path / "r.json"
        json_path.write_text(json.dumps(_payload_minimo(), ensure_ascii=False), encoding="utf-8")
        tr = tmp_path / "c.md"
        tr.write_text(conversa, encoding="utf-8")
        saida = tmp_path / "out.html"
        env = dict(os.environ)
        if limite is not None:
            env["DEGUSTIA_MAX_TRANSCRIPT_BYTES"] = str(limite)
        subprocess.run(
            [sys.executable, str(RENDER), "encorpado", str(json_path), str(saida),
             "--transcript", str(tr)],
            check=True, capture_output=True, text=True, cwd=str(SKILL_DIR), env=env,
        )
        return saida.read_text(encoding="utf-8")

    def test_transcript_grande_e_truncado_com_aviso(self, tmp_path):
        # 40 linhas, teto de 400 bytes → corta pela frente e avisa.
        linhas = "\n".join(f"P: fala numero {i} do entrevistado" for i in range(40))
        doc = self._render(tmp_path, "E: inicio\n" + linhas + "\nP: consentimento final\n",
                           limite=400)
        assert "conversa-aviso" in doc
        assert "O início da conversa foi omitido" in doc
        corpo = _pre(doc)
        # O fim (consentimento) é preservado; o começo some.
        assert "consentimento final" in corpo
        assert "fala numero 0 " not in corpo
        # A conversa preservada começa numa linha inteira, não no meio de uma.
        assert '<span class="conversa-aviso">' in corpo
        primeira_fala = corpo.split("</span>")[1].strip().splitlines()[0]
        assert primeira_fala.startswith("P: fala numero "), primeira_fala

    def test_sem_teto_o_transcript_inteiro_entra(self, tmp_path):
        conversa = "E: pergunta\nP: resposta curta\n"
        doc = self._render(tmp_path, conversa, limite=200000)
        # Sem truncagem não há aviso dentro da conversa.
        assert "conversa-aviso" not in _pre(doc)
        assert _pre(doc) == conversa.strip()


class TestIdioma:
    def test_idioma_vem_do_relatorio(self, tmp_path):
        """A seção fala a língua do relatório, não a que o texto sugerir."""
        payload = _payload_minimo()
        payload["idioma"] = "en-US"
        json_path = tmp_path / "r.json"
        json_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tr = tmp_path / "c.md"
        # Conversa em pt-BR, relatório em en-US: vale o relatório.
        tr.write_text("E: How do you work today?\nP: I copy everything by hand.\n", encoding="utf-8")
        saida = tmp_path / "out.html"
        subprocess.run(
            [sys.executable, str(RENDER), "encorpado", str(json_path), str(saida),
             "--transcript", str(tr)],
            check=True, capture_output=True, text=True, cwd=str(SKILL_DIR),
        )
        doc = saida.read_text(encoding="utf-8")
        assert 'lang="en"' in doc
        assert "Read the full conversation" in doc
        assert "Save as PDF" in doc


class TestFrontmatter:
    def test_frontmatter_nao_vaza_para_a_conversa(self, tmp_path):
        json_path = tmp_path / "r.json"
        json_path.write_text(json.dumps(_payload_minimo(), ensure_ascii=False), encoding="utf-8")
        tr = tmp_path / "c.md"
        tr.write_text("---\ncliente: Ana\ndata: 2026-08-14\n---\nE: oi\nP: olá\n", encoding="utf-8")
        saida = tmp_path / "out.html"
        subprocess.run(
            [sys.executable, str(RENDER), "encorpado", str(json_path), str(saida),
             "--transcript", str(tr)],
            check=True, capture_output=True, text=True, cwd=str(SKILL_DIR),
        )
        pre = _pre(saida.read_text(encoding="utf-8"))
        assert pre.startswith("E: oi")
        assert "cliente: Ana" not in pre

    def test_transcript_vazio_nao_anexa(self, tmp_path):
        json_path = tmp_path / "r.json"
        json_path.write_text(json.dumps(_payload_minimo(), ensure_ascii=False), encoding="utf-8")
        tr = tmp_path / "vazio.md"
        tr.write_text("   \n", encoding="utf-8")
        saida = tmp_path / "out.html"
        subprocess.run(
            [sys.executable, str(RENDER), "encorpado", str(json_path), str(saida),
             "--transcript", str(tr)],
            check=True, capture_output=True, text=True, cwd=str(SKILL_DIR),
        )
        doc = saida.read_text(encoding="utf-8")
        assert "id=\"sec-conversa\"" not in doc
        assert doc.rstrip().endswith("</html>")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
