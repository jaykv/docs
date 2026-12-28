---
title: "Data and privacy"
description: "Understand what leaves your machine and what fx stores locally."
canonical_url: https://fx.sh/docs/using-fx/data-and-privacy
markdown_url: https://fx.sh/docs/using-fx/data-and-privacy.md
latest_stable: v0.0.21
---

# Data and privacy

Conversations, settings, and local caches stay on your machine under `~/.fx/`. fx sends no product telemetry or analytics to a separate fx service.

## What leaves your machine

Each turn sends your prompt, conversation history, active `AGENTS.md` files and skills, attached images, and any file or tool output loaded into context to your chosen provider. Your repository files, Git history, session files, traces, and recordings stay local unless loaded into context or sent by a networked tool.

Separate helper requests run for compaction, automatic session titles, Claude cache warming on AI Gateway, auto-mode permission reviews, and vision fallback. Remote requests follow each provider's own retention rules; see [fx privacy](https://fx.sh/privacy) for details, including Google AI Ultra.

## Update checks

Native fx fetches static release metadata from `releases.fx.sh` without sending any fx-generated machine or install ID. Opt out by setting `FX_AUTO_UPGRADE=0` or `auto_upgrade` to `false`.

## Local inference

Use a [custom connection](https://fx.sh/docs/configure-fx/custom-model-connections.md) for local servers such as Ollama. `web_search` is disabled on custom connections because it requires AI Gateway, while update checks, `web_fetch` for requested URLs, and remote MCP servers can still reach external services.

## Sharing diagnostics

Running [`/feedback`](https://fx.sh/docs/using-fx/share-feedback.md#report-a-problem) uploads nothing, and [`/trace`](https://fx.sh/docs/using-fx/share-feedback.md#create-a-private-diagnostic-trace) writes a local file only your user can read. When you share a trace through [fx.sh/share](https://fx.sh/share), your browser redacts and encrypts it before upload, keeps the decryption key after `#` in the URL, and expires the link after 48 hours.

Read the [data and privacy reference](https://fx.sh/docs/using-fx/data-and-privacy/reference.md) for provider destinations, helper model fallbacks, exact credential and Keychain paths, update check timing, and AI Gateway Zero Data Retention controls.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
