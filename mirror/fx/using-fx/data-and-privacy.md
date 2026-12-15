---
title: "Data and privacy"
description: "Understand what leaves your machine and what fx stores locally."
canonical_url: https://fx.sh/docs/using-fx/data-and-privacy
markdown_url: https://fx.sh/docs/using-fx/data-and-privacy.md
latest_stable: v0.0.20
---

# Data and privacy

Conversations and settings are saved locally. To answer a request, fx sends the relevant context to your selected provider. Networked tools send data to the services they use.

## Model request data

Each model request includes your prompt and the context assembled for that turn. Context can include conversation history, applicable `AGENTS.md` and skill instructions, attached images, and file or tool content already loaded into the session.

fx does not automatically package or upload your workspace, Git history, session files, traces, or recordings. That data can still leave the machine when it is loaded into model context or sent by a networked tool.

[Context compaction](https://fx.sh/docs/using-fx/context-compaction.md) sends older prompts, responses, tool calls, and tool results to the current session model for summarization. On AI Gateway, when that model can't write the summary, fx can send the same request to a model from another provider family: `anthropic/claude-sonnet-5`, or `openai/gpt-6-sol` when the session uses an Anthropic model. Reviews in `auto` mode, vision fallback, and generated session titles can also make additional model requests. Titles use up to 2 KiB of the first prompt; disable them with `session_titles: false`. While a Claude conversation through AI Gateway waits, cache warming resends its last request for up to 30 minutes; disable it with `cache_warming: false`. See [Additional model requests](https://fx.sh/docs/using-fx/usage-and-costs.md#additional-model-requests).

<span id="inference-apis" />

## Where requests go

Your selected connection determines where model requests go:

| Connection | Where fx sends model context |
| --- | --- |
| AI Gateway | Gateway, which forwards the request to the selected model provider |
| Google | Google’s Gemini API, directly. Requests on a [Google AI Ultra plan](https://fx.sh/docs/getting-started/authentication.md#use-your-google-ai-ultra-plan) follow Google’s Unpaid Services Terms: Google may use them to improve its products, including through human review. See [fx privacy](https://fx.sh/privacy) |
| Codex | The service associated with your ChatGPT subscription |
| Grok | The service associated with your Grok subscription |
| Custom connection | The endpoint configured in `base_url` |

Remote requests are subject to the selected service’s data controls and retention policy. MCP servers and web search send requests to their own services.

Reviews in `auto` mode send the pending action and context from the conversation to the selected connection's reviewer. With an AI Gateway connection whose [`review_model`](https://fx.sh/docs/configure-fx/permissions.md#auto-mode) is `typesafeai/jev`, fx sends reviews to TypeSafe directly when `TYPESAFE_API_KEY` is set, and through Gateway otherwise.

## Local credentials and sessions

fx stores settings, saved sign-ins, conversations, prompt history, a cache of the usage your provider reports, MCP configuration, installed skills, and the last crash report under `~/.fx/`, or under the folder `FX_HOME` names when it is set. fx creates that folder with access for your user account only. Opt-in [debug logs](https://fx.sh/docs/using-fx/share-feedback.md#turn-on-a-debug-log) and [recordings](https://fx.sh/docs/using-fx/share-feedback.md#record-a-terminal-issue) also go there by default. To stop saving prompt history, set `prompt_history.enabled` to `false`.

On macOS, your Vercel sign-in, saved AI Gateway API key, Google AI Ultra plan sign-in, and saved Gemini API key live in Keychain, which `FX_HOME` does not change. On Linux, they are the files `~/.fx/auth.json`, `~/.fx/api-key`, `~/.fx/google-auth.json`, and `~/.fx/gemini-api-key`, with `0600` permissions. Setting `FX_DISABLE_KEYCHAIN=1` keeps the Vercel and Google credentials in those `0600` files on macOS too, and turns off stored AI Gateway API keys on every platform. ChatGPT and Grok sign-ins are always files: `~/.fx/chatgpt-auth.json` and `~/.fx/grok-auth.json`. MCP OAuth credentials also use Keychain on macOS when available; see [OAuth configuration](https://fx.sh/docs/capabilities/mcp/protocol.md#oauth-configuration) for the file fallback.

Session files remain local, but fx sends the relevant conversation context again when you continue a session. Use [`fx ask --no-save`](https://fx.sh/docs/using-fx/fx-ask.md#use-fx-ask-in-scripts) when a one-off request should not create a session.

## Product telemetry

fx does not send product telemetry or usage analytics to a separate fx service. `/usage` and `fx usage` read usage from your selected provider with your sign-in, and `/trace` assembles diagnostics locally.

## Update checks

Automatic updates are on by default. Native fx reads static release metadata from `releases.fx.sh` shortly after startup and every 30 minutes until an update is ready. The request contains no fx-generated machine or installation identifier. To turn automatic updates and their checks off, set `auto_upgrade` to `false` in `~/.fx/settings.json`, or set `FX_AUTO_UPGRADE=0`.

Apart from your selected connection and the services you configure, such as MCP servers, the update check is the only service fx contacts without a request from you. Codex and Grok connections send a client version that is built into each fx release, so fx never looks it up from npm or x.ai.

## Local inference

Use a [custom connection](https://fx.sh/docs/configure-fx/custom-model-connections.md) to send model requests to a local server such as Ollama. Update checks, web search, and remote MCP servers can still contact external services.

## Sharing diagnostics

[`/trace`](https://fx.sh/docs/using-fx/share-feedback.md#create-a-private-diagnostic-trace) writes a diagnostic report to a local temporary file, including a crash report that fx saved in the past 24 hours, and, on macOS, copies the file to your clipboard. [`/feedback`](https://fx.sh/docs/using-fx/share-feedback.md#report-a-problem) opens the feedback form without uploading diagnostic data.

To [share a trace as a link](https://fx.sh/docs/using-fx/share-feedback.md#share-a-trace-as-a-link), [fx.sh/share](https://fx.sh/share) redacts and encrypts it in your browser and uploads only the encrypted text. The decryption key stays in the part of the link after `#`, which your browser never sends to fx.sh. Anyone with the link can read the redacted trace until the link expires, 48 hours after you create it. The browser that created the link can delete it sooner.

Review and redact prompts, code, paths, commands, model output, and secrets before sharing a trace or recording. See [Share feedback](https://fx.sh/docs/using-fx/share-feedback.md) for details.

## AI Gateway controls

For a Gateway connection, account and team settings apply to requests from fx. See Gateway's [Zero Data Retention settings](https://vercel.com/docs/ai-gateway/security-and-compliance/zdr) for its routing and retention controls. Those settings apply to Gateway requests, not to separate Google, Codex, or Grok connections.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
