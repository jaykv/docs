---
title: "Models"
description: "Choose a model and adjust its reasoning effort."
canonical_url: https://fx.sh/docs/configure-fx/models
markdown_url: https://fx.sh/docs/configure-fx/models.md
latest_stable: v0.0.21
---

# Models

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Use `/model` to switch models. fx remembers your choice for each provider.

## Browse and select

Run `/model` to search by name, or press `ctrl+p` to switch without losing the prompt you're typing. If fx is already replying, the new model takes over on the next turn.

List available model IDs from your terminal:

```bash
fx models ls
```

Available models depend on your [provider](https://fx.sh/docs/getting-started/authentication.md#model-providers). Use `/provider` to switch, or connect your own endpoint with [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md).

| Provider | Default model |
| --- | --- |
| AI Gateway | `google/gemini-4-neon`, or `deepseek/deepseek-v4.1-flash` with [Token Pass](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models) |
| Google | `gemini-helium` (dev channel only, ships in v0.0.22). In fx 0.0.21, `gemini-4-hydrogen` |
| Codex, Grok, custom | None built in; pick one when you switch |

If your settings already name a Google model, fx keeps it. Running `fx provider codex` or `fx provider grok` selects your last-used model, or the first one in its catalog. In the model picker, **Fast** labels models that always run fast, while `⚡︎` marks an optional speed mode (plain for Fast, yellow when [Ultrafast](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) is available).

## Reasoning effort

Run `/effort` to pick a reasoning level for the current model, or pass one directly. Press `ctrl+t` to cycle through levels without opening a menu.

```bash
/effort high
```

Higher effort gives the model more room to think and can take longer. Pick `default` to use the model's own level; fx stores that choice as `auto` in settings.

fx saves your effort preference, and mid-reply changes apply on the next turn. You can also set a separate model and effort for each [subagent](https://fx.sh/docs/capabilities/subagents/reference.md#choose-a-model).

## Fast mode

Use `/fast` to toggle faster inference on supported models, or `/fast on` and `/fast off` to set it directly. fx saves your preference for future sessions.

While fx runs a model chosen with `--model`, `--provider`, or `FX_MODEL`, the change applies only to that run. Switching models turns Fast mode off unless you select **fast** during the picker's speed step.

## Temporary overrides

Override the provider, model, effort, or speed for one run without changing saved defaults:

```sh
fx --provider gateway --model your-model-id --effort high
fx ask --model your-model-id --fast "Review this change"
```

With `fx ask`, `fx pr`, `fx issue`, and `fx acp`, put these flags after the subcommand. Command-line flags persist on the saved session when you resume it later, unless you pass `--no-save` with `fx ask`.

## Selection order

When fx starts a new session, the highest source wins:

1. Flags (`--model`, `--provider`).
2. Environment variables (`FX_MODEL`, `FX_PROVIDER`).
3. [Agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) (`--profile`).
4. Workspace settings in `~/.fx/settings.json`.
5. Global settings in `~/.fx/settings.json`.
6. Provider default model.

Run `/status` to check the active model. For `.fx.json` and one-request overrides, read the [configuration precedence rules](https://fx.sh/docs/configure-fx/configuration.md#files-and-precedence).

## Provider and mode details

See the [models reference](https://fx.sh/docs/configure-fx/models/reference.md) for the built-in [Google models](https://fx.sh/docs/configure-fx/models/reference.md#google-models) table and thinking levels.

[Token Pass models](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models) cover subscription-backed models and balance checks. [Ultrafast mode](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) covers OpenAI's higher-priced tier, environment variables, and pricing warnings.

[AI Gateway routing](https://fx.sh/docs/configure-fx/models/reference.md#ai-gateway-routing) documents `provider_order`, `provider_strict`, `gateway_endpoint`, virtual models, and retrying with another provider when credits run out.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
