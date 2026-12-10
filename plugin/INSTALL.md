# Install the MCP on each host

One server, five hosts. The address is the same:

```
https://degustia-mcp.calionauta.com/mcp
```

Transport is **streamable-http**. No token for public use (anonymous read-only,
guarded by rate limit + allowlist). With `DEGUSTIA_MCP_TOKEN` set on the server,
the host must send `Authorization: Bearer …`.

Copy the line for your host. None of them installs the skill: the server itself
serves the interview script through the `guide` tool and the
`skill://degustia/SKILL.md` resource.

## pi

```bash
pi mcp add degustia --url https://degustia-mcp.calionauta.com/mcp
```

Written to `~/.pi/agent/mcp.json`. Check with `pi mcp list`; inside the session,
`/reload`.

## opencode

```bash
opencode mcp add degustia --url https://degustia-mcp.calionauta.com/mcp --global
```

Or straight into `~/.config/opencode/opencode.json`:

```json
{ "mcp": { "degustia": {
    "type": "remote",
    "url": "https://degustia-mcp.calionauta.com/mcp",
    "enabled": true
} } }
```

`--global` is required: without it the command writes to the **project** config
and the server only appears in that directory. Quit and reopen opencode — the
config is only read at startup.

## Codex (CLI)

```bash
codex mcp add degustia --url https://degustia-mcp.calionauta.com/mcp
```

Written to `~/.codex/config.toml`. Verify with `codex mcp list`.

## Claude Code

```bash
claude mcp add --transport http degustia https://degustia-mcp.calionauta.com/mcp
```

## Claude Desktop / claude.ai

Settings → Connectors → **Add custom connector** → paste the URL.

## ChatGPT

Settings → Connectors → **Advanced** → enable **Developer mode** (paid plan) →
**Add connector** → paste the URL.

## Cursor / Copilot

`mcp.json` (Cursor) or the VS Code MCP settings: add an `http` server with the
URL above.

## After installing

In all five cases the first message is the same — and it starts the interview:

> I want an AI diagnosis

Without the tools available, the public skill tells the agent to **ask for the
install before improvising**: catalog, price and ranking do not exist outside the
MCP, and a recommendation from memory is not curation.
