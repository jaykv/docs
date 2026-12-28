---
title: "Data and privacy reference"
description: "Provider destinations, helper model fallbacks, credential storage, update timing, and masking rules for fx."
canonical_url: https://fx.sh/docs/using-fx/data-and-privacy/reference
markdown_url: https://fx.sh/docs/using-fx/data-and-privacy/reference.md
latest_stable: v0.0.21
---

# Data and privacy reference

[Data and privacy](https://fx.sh/docs/using-fx/data-and-privacy.md) / Data and privacy reference

Detailed rules for request payloads, helper model fallbacks, provider routing, credential and local storage paths, update check timing, and secret masking.

## Model request data

Every request sends your prompt, conversation history, applicable `AGENTS.md` files and skills, attached images, and any file or tool output loaded into context. Your workspace files, Git history, session files, traces, and recordings stay local unless loaded into context or sent by a networked tool.

[Compaction](https://fx.sh/docs/using-fx/context-compaction.md) sends older turns, tool calls, and tool results to your session model. On AI Gateway, compaction falls back to `anthropic/claude-sonnet-5`, or `openai/gpt-6-sol` for `anthropic/` models. When covered by Token Pass, compaction falls back to `deepseek/deepseek-v4.1-flash` for `zai/` models, and `zai/glm-5.3` otherwise.

Automatic session titles send up to `2 KiB` of your first prompt; set `session_titles` to `false` to disable them. Running bare `/rename` sends up to the last 12 messages (`4 KiB` total, `800` bytes each), even when `session_titles` is `false`.

Cache warming resends a waiting Claude request on AI Gateway for up to 30 minutes; set `cache_warming` to `false` to disable it. Auto-mode permission reviews and vision fallback run as separate model calls. Review [additional model requests](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#additional-model-requests) for the full list.

## Where requests go

| Connection | Destination |
| --- | --- |
| AI Gateway | AI Gateway (forwards to the provider), or your `gateway_endpoint` (`https://ai-gateway.vercel.sh` or loopback `http://127.0.0.1:port` or `http://[::1]:port`). |
| Google | Gemini API directly. [Google AI Ultra](https://fx.sh/docs/getting-started/authentication/reference.md#use-your-google-ai-ultra-plan) uses Google's Unpaid Services Terms (may improve products, including human review); read [fx privacy](https://fx.sh/privacy). |
| Codex and Grok | Your ChatGPT or Grok subscription service. |
| Custom | Your configured `base_url`. |

Remote requests follow each service's data controls and retention rules. MCP servers and web search contact their own services.

In `auto` mode, pending actions and conversation context go to the connection's reviewer. On AI Gateway with [`review_model`](https://fx.sh/docs/configure-fx/permissions/reference.md#auto-mode) set to `typesafeai/jev`, reviews go directly to TypeSafe when `TYPESAFE_API_KEY` is set, and through AI Gateway otherwise.

## Local credentials and sessions

Local state lives in `~/.fx/` (or `FX_HOME`, mode `0700`). Setting `FX_HOME` doesn't change macOS Keychain storage.

| Credential | macOS Keychain | Linux or file (`0600`, `~/.fx/`) |
| --- | --- | --- |
| Vercel sign-in | `FX_OAUTH_LOGIN_V2.<id>` | `credentials/<id>.json` |
| Vercel legacy | `FX_OAUTH_SESSION_V1` | `auth.json` (pre-existing or older fx) |
| Gateway API key | `FX_AI_GATEWAY_API_KEY` | `api-key` |
| Google AI Ultra | `FX_GOOGLE_SESSION_V1` | `google-auth.json` |
| Gemini API key | `FX_GEMINI_API_KEY` | `gemini-api-key` |
| ChatGPT and Grok | File only | `chatgpt-auth.json`, `grok-auth.json` |
| MCP OAuth | `FX_MCP_OAUTH_CREDENTIALS_V3` | `mcp-credentials/credentials-v3.json` ([OAuth](https://fx.sh/docs/capabilities/mcp/protocol.md#oauth-configuration)) |
| Slack bot | File only | `slack/installation.json` |
| `.key` files | File only | User-created `<name>.key` for `gateway_endpoint` or custom `auth.file` (native only) |

For Vercel sign-ins, `logins.json` (the index) and `logins/<key>.json` (non-secret metadata) always stay in `~/.fx/`. Setting `FX_DISABLE_KEYCHAIN=1` (or `true`, case-insensitive) applies on macOS only: it stores and reads the Keychain-backed items above, including `api-key` and pending sign-outs, in `0600` files under `~/.fx/` instead of Keychain. It is a no-op on Linux and doesn't disable stored API keys.

Configuration files in `~/.fx/` include `settings.json`, `mcp.json`, `skills/`, `vercel-team.json`, and `token-pass.json`. When the [Rex resume rule](https://fx.sh/docs/configure-fx/configuration/reference.md#rex-resume-rule) runs inside Rex, fx stores `init.lua` backups and state in `~/.fx/rex/` and writes `fx.lua` and updates `init.lua` inside `~/.config/rex/` (or `$XDG_CONFIG_HOME/rex/`).

Saved conversations and logs live in `sessions/`, `history.jsonl` (disable with `prompt_history.enabled` set to `false`), `diagnostics/last-crash.jsonl`, and opt-in `logs/` and `recordings/`. Skip saving a single request with [`fx ask --no-save`](https://fx.sh/docs/using-fx/fx-ask/reference.md#use-fx-ask-in-scripts).

Unsent drafts sit in `drafts/<name>/draft.json` and per-session `draft.json`. Drafts are stored unmasked with mode `0600`, kept for 30 days, and excluded from traces and logs.

Pending sign-outs are kept for 30 days in `auth-revocations.json`, `google-revocations.json`, `chatgpt-revocations.json`, `grok-revocations.json`, and `mcp-revocations.json`. On macOS, Vercel, Google, and MCP pending sign-outs can also live in Keychain with `*.keychain` markers.

Caches and opt-in review records live in `usage-cache/`, `model-catalog/`, `file-index/`, `mcp-tools/`, and `review-records/`.

## Product telemetry

fx sends no product telemetry or analytics to a separate fx service. `/usage` and `fx usage` read directly from your provider, and `/trace` runs locally.

## Update checks

Native fx fetches static metadata from `releases.fx.sh` 10 seconds after startup and every 30 minutes while open. Those checks continue even after an update is ready so newer releases replace it. Requests include no fx-generated machine or install ID. Disable checks by setting `auto_upgrade` to `false` or setting `FX_AUTO_UPGRADE=0` (or `false`).

Aside from your model connection, configured services such as MCP, and startup retries of pending sign-outs, update checks are the only unprompted network contact fx makes. Codex and Grok send a built-in client version without querying npm or x.ai.

## Sharing diagnostics

Running [`/trace`](https://fx.sh/docs/using-fx/share-feedback.md#create-a-private-diagnostic-trace) writes a local temporary file that includes any crash report from the past 24 hours, and copies the file to the clipboard on macOS. Running [`/feedback`](https://fx.sh/docs/using-fx/share-feedback.md#report-a-problem) uploads no diagnostics. fx masks passwords, cookies, and partial API keys in errors, traces, and `fx ask --json` or `--stream-events` output.

[fx.sh/share](https://fx.sh/share) redacts and encrypts traces in your browser before uploading ciphertext. The decryption key stays after `#` in the URL and never reaches `fx.sh`. Shared links expire after 48 hours or when deleted from the browser that created them. Review traces and recordings before sending them to anyone, as described in [sharing feedback](https://fx.sh/docs/using-fx/share-feedback.md).

## AI Gateway controls

Account and team policies, including [Zero Data Retention settings](https://vercel.com/docs/ai-gateway/security-and-compliance/zdr), apply to AI Gateway requests, not separate Google, Codex, or Grok connections.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
