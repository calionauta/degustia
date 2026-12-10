# DegustIA

Guided AI tool curation. An interview, then a short list: three or four tools,
each one tied to a pain the person recognised as theirs.

This is not a tool directory and not a recommendation chat. The judgement comes
from a deterministic MCP server — a curated catalog, real prices, ranking by pain
and budget. Without the server the recommendation would be a guess, so the skill
refuses to improvise.

By [Cali](https://github.com/calionauta).

---

## Install

Two pieces: the **MCP server** (the judgement) and the **skill** (the interview).

The server is the short path: no clone, no Python, nothing to keep up to date.
This repository also ships the whole engine — the 105-tool catalogue with prices
and caveats, the deterministic renderer and the schemas — so a diagnosis can run
entirely on your machine, offline, with no server at all.

### 1. The MCP server

One command, pick your host:

```bash
claude mcp add --transport http degustia https://degustia-mcp.calionauta.com/mcp
```

```bash
pi mcp add degustia --url https://degustia-mcp.calionauta.com/mcp
opencode mcp add degustia --url https://degustia-mcp.calionauta.com/mcp --global
codex mcp add degustia --url https://degustia-mcp.calionauta.com/mcp
```

ChatGPT, Claude Desktop and Cursor install through **Settings → Connectors** with
the same URL. Per-host detail: [`plugin/INSTALL.md`](plugin/INSTALL.md).

### 2. The skill

```bash
npx skills add calionauta/degustia
```

Installs to `./skills/degustia` (add `-g` for global). Works with any
host that reads the skills pattern — Claude Code, Codex, opencode, pi.

### 3. Verify

Ask the agent to call a tool from the server:

```
call the degustia quick_tip tool with the question "how do I organise sales follow-up?"
```

If a recommendation comes back, everything is in place. If you get a connection
error, the problem is step 1, not the skill.

### Or run it offline

```bash
git clone https://github.com/calionauta/degustia && cd degustia
python3 -m venv .venv && .venv/bin/pip install pydantic pyyaml
```

The engine lives in `skills/degustia-diagnostico/`. Reports are written wherever
you point the renderer — never into this repository, which carries no client
data and has a test that keeps it that way.

---

## Use

The skill runs the interview on its own. Phrases that trigger it:

- "give me an AI diagnosis"
- "which tools make sense for my case?"
- "do the curation"

It asks **one thing at a time**, in your language, and at the end produces a
self-contained HTML report: the pains it recognised, the recommended tool for each
one, real price, what to swap and why.

### Without the server

The interview still happens, but the skill will tell you the result is
**indicative** — it cannot claim a tool is the right one or estimate price. The
product is the catalog; without it, all that is left is conversation.

---

## What this repository does not contain

The catalog, the prices and the ranking **are not here**. This repository
distributes what is needed to *ask well* — how the interview is run and how to
reach the server that decides. The curation asset stays on the server.

## License

Proprietary. See [`plugin.json`](plugin.json).
