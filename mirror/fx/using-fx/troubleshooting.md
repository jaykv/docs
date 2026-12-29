---
title: "Troubleshooting"
description: "Diagnose install, authentication, model, permission, session, and terminal problems."
canonical_url: https://fx.sh/docs/using-fx/troubleshooting
markdown_url: https://fx.sh/docs/using-fx/troubleshooting.md
latest_stable: v0.0.21
---

# Troubleshooting

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Run `fx doctor --all` to check your install, configuration, authentication, MCP servers, sessions, Git setup, skills, and themes. Pass area names such as `fx doctor mcp sessions` to inspect only what failed.

```bash
fx doctor --all
```

| Area | Checks | Reaches |
| --- | --- | --- |
| `install` | This fx and other fx copies on `PATH` | `local` |
| `config` | Settings, `.fx.json`, env values; hooks in dev builds (dev channel only) | `local` |
| `auth` | Credential and provider model list | `network` |
| `mcp` | MCP config and approved servers' tools | `starts servers` |
| `sessions` | 64 newest saved sessions | `local` |
| `git` | `git`, and `gh` for `fx pr` and `fx issue` | `network` |
| `skills` | Skill files that fail to load | `local` |
| `themes` | Theme files that fail to load, ignored keys | `local` |

`fx doctor` changes nothing unless you pass `--fix`, and exits `0` when no check fails.

## Common problems

Use the fixes below for everyday issues, then check the [troubleshooting reference](https://fx.sh/docs/using-fx/troubleshooting/reference.md) for full diagnostics.

| Problem | Fix |
| --- | --- |
| `fx: command not found` | Open a new terminal or add `~/.local/bin` (or `FX_INSTALL_DIR`) to `PATH`. |
| Sign-in or auth error | Run `fx status`, reconnect with `fx login` for your provider, or switch with `/provider`. |
| Proxy `407` or TLS error | Use an `http://` `HTTPS_PROXY` URL with percent-encoded credentials, and set `SSL_CERT_FILE` for a private CA. |
| Out of credits or limit | Add credits, switch models or providers from the pause prompt, or press `esc` once to cancel. |
| macOS Keychain error | Set `FX_DISABLE_KEYCHAIN=1` (macOS-only) to read and store keys in `0600` `~/.fx/api-key`, or set `AI_GATEWAY_API_KEY`. |
| Crash or interrupted turn | Reopen with `/resume` or `fx -c`, or copy readable history with `fx session recover your-session-id`. |
| MCP `command not found` | Install the missing stdio command or fix `command`, then run `fx mcp show server-name`. |
| `AGENTS.md` ignored | Verify `context` isn't `false` in `.fx.json` or your profile, and keep files in the primary workspace within [context limits](https://fx.sh/docs/configure-fx/context-limits.md). |
| `fx ask` permissions | Add `--prompt-permissions` in a TTY with `--json`, `--stream-events`, or `--quiet`, or add a rule for piped input. |
| Custom endpoint fails | Inspect `fx status --json`, define connections under top-level `providers` in `~/.fx/settings.json`, and check the prefix, model ID, and `auth`. |

See the [troubleshooting reference](https://fx.sh/docs/using-fx/troubleshooting/reference.md) for exact status strings, output-token cutoffs, the full MCP table, terminal recording, diagnostic commands, and `fx doctor` flags and JSON output. For other issues, [report them](https://fx.sh/docs/using-fx/share-feedback.md) with reproduction steps.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
