"""Guards that used to compare a mirror against its source, now single-repo.

There is one repository. What remains worth asserting is what the old mirror
tests were really protecting: the manifest a host reads is valid, its version
matches the code it ships, and the MCP it points at is the real server. Those
had subjects; the tests comparing two copies did not survive the merge, by
design — there is no second copy to drift.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
MCP = RAIZ / "plugin" / "degustia-mcp.py"
MANIFESTS = (RAIZ / "plugin" / "plugin.json", RAIZ / "plugin" / ".codex-plugin" / "plugin.json")


def test_a_versao_do_manifesto_acompanha_o_mcp():
    v = re.search(r'^VERSAO = "([^"]+)"', MCP.read_text(), re.M).group(1)
    for arq in MANIFESTS:
        assert json.loads(arq.read_text())["version"] == v, (
            f"{arq} não acompanha VERSAO={v}; um host não saberia o que instalou"
        )


def test_o_manifesto_e_valido_e_nomeia_o_repo():
    man = json.loads(MANIFESTS[0].read_text())
    assert man["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert man["name"] == "degustia"

    # `additionalProperties: false` no schema real: chave inventada reprova.
    permitidas = {
        "$schema", "name", "version", "description", "author", "homepage",
        "repository", "license", "keywords", "extensions",
    }
    assert set(man) <= permitidas, f"chave fora do schema: {set(man) - permitidas}"


def test_o_mcp_aponta_o_servidor_real():
    cfg = json.loads((RAIZ / "plugin" / "mcp.remote.json").read_text())
    servidores = cfg["mcpServers"]
    assert "degustia" in servidores
    assert servidores["degustia"]["url"].endswith("/mcp")
    assert servidores["degustia"]["type"] == "streamable-http"


def test_o_bundle_do_plugin_nao_deriva_da_skill_do_repo():
    """Duas cópias da skill existem por necessidade; silêncio entre elas, não.

    O host instala o bundle (`plugin/`), o repo tem a skill em `skills/`. É o
    mesmo arquivo em dois lugares — exatamente o arranjo que já apodreceu antes
    neste projeto. A cópia é aceita; divergir sem avisar, não.
    """
    fonte = RAIZ / "skills" / "degustia" / "SKILL.md"
    bundle = RAIZ / "plugin" / "skills" / "degustia" / "SKILL.md"
    assert fonte.is_file() and bundle.is_file(), "uma das cópias desapareceu"
    assert fonte.read_bytes() == bundle.read_bytes(), (
        "plugin/skills/degustia/SKILL.md divergiu de skills/degustia/SKILL.md — "
        "copie a fonte para o bundle no mesmo commit"
    )
