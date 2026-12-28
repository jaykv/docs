---
title: "ACP server"
description: "Run fx from editors and clients that support Agent Client Protocol."
canonical_url: https://fx.sh/docs/using-fx/acp
markdown_url: https://fx.sh/docs/using-fx/acp.md
latest_stable: v0.0.21
---

# ACP server

`fx acp` runs an Agent Client Protocol (ACP) v1 server over stdio so editors can talk to fx using your settings and project instructions.

Point your editor or client at the `fx` binary with `acp` as its argument, replacing `/path/to/fx` with the absolute path to your binary:

```json
{
  "command": "/path/to/fx",
  "args": ["acp"]
}
```

## Authentication

`fx acp` uses credentials saved when you [connect a provider](https://fx.sh/docs/getting-started/authentication.md) with `fx login`. Editors that support terminal authentication can launch `fx login` in another terminal when authentication is required, without sending API keys over ACP.

## Launch flags

Run `fx acp` in your project folder, or let the client pass an absolute `cwd` when opening a session. These flags configure startup without changing your saved settings:

| Flag | Purpose |
| --- | --- |
| `--permission-mode` | Startup mode (`ask`, `auto`, or `full-access`) for all sessions |
| `--provider` | Override the saved provider (`gateway`, `google`, `codex`, `grok`, or custom) |
| `--model` | Override the startup and saved model |
| `--effort` | Starting reasoning effort for new sessions |
| `--fast` / `--no-fast` | Toggle Fast mode when supported for new sessions |
| `--ultrafast` / `--no-ultrafast` | Toggle the higher-priced [Ultrafast tier](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) |
| `--log-file` | Write diagnostics to a file so stdout stays clean |

## Sessions, modes, and MCP

Each connection runs one active session and one prompt at a time, exposing selectors for `provider`, `model`, `mode`, `effort`, `fast`, and `ultrafast`. Changing `mode` saves to `permission_mode` in `~/.fx/settings.json`, and client-supplied `mcpServers` merge with approved project `.mcp.json` configurations.

Read the [ACP server reference](https://fx.sh/docs/using-fx/acp/reference.md) for the full launch option rules, JSON-RPC methods and notifications, concurrency and subagent behavior, steering, `/compact` and `/rename` rules, MCP transport fields, and error codes.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
