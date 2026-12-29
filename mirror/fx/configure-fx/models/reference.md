---
title: "Models reference"
description: "Google thinking levels, Token Pass, Ultrafast mode, and AI Gateway routing for fx models."
canonical_url: https://fx.sh/docs/configure-fx/models/reference
markdown_url: https://fx.sh/docs/configure-fx/models/reference.md
latest_stable: v0.0.21
---

# Models reference

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

[Models](https://fx.sh/docs/configure-fx/models.md) / Models reference

Configure Google thinking levels, Token Pass billing, Ultrafast flags, AI Gateway routing, and provider retries with the rules below.

## Model picker selection

When you run `/model`, the effort and speed steps start highlighted on your current reasoning level and speed when the chosen model supports them, so pressing `enter` keeps them. If the chosen model doesn't support them, fx highlights the first row.

## Google models

With `--provider google`, pass a bare model ID such as `gemini-4-neon`. The `google/` prefix applies only when routing through AI Gateway.

On a Google AI Ultra plan, or when fx can't reach Google's live model list with a Gemini API key, fx uses this built-in list:

| Model | Model ID | Thinking levels |
| --- | --- | --- |
| Gemini Helium (default) (dev channel only, ships in v0.0.22) | `gemini-helium` | minimal, low, medium, high, xhigh |
| Gemini 4 Hydrogen (default in fx 0.0.21) | `gemini-4-hydrogen` | low, medium, high, xhigh |
| Gemini 4 Neon | `gemini-4-neon` | low, medium, high, xhigh |
| Gemini 4 Carbon | `gemini-4-carbon` | low, medium, high |
| Gemini 3.5 Flash-Lite | `gemini-3.5-flash-lite` | minimal, low, medium, high |

fx rejects an unlisted level before sending a request. The alias `gemini-flash-lite-latest` maps to Gemini 3.5 Flash-Lite. Other models from Google's live list use their own default thinking level.

## Token Pass models

[Token Pass](https://vercel.com/docs/ai-gateway/token-pass) is a monthly Vercel subscription that covers a set of [featured models](https://vercel.com/docs/ai-gateway/token-pass/models-and-routing#featured-models) through AI Gateway. When you sign in with `fx login` or use an AI Gateway API key on a subscribed team, requests to those models draw from your team's Token Pass balance until it runs out.

New sessions on a Token Pass team start on `deepseek/deepseek-v4.1-flash` until you pick another model. Covered models appear first under **Token Pass** in the model picker.

Token Pass uses a separate balance from AI Gateway credits and doesn't cover Fast mode. Check your balance with `/credits` or `fx credits`, and press `ctrl+o` to confirm a reply shows `via token-pass`.

## Ultrafast mode

Ultrafast requests OpenAI's higher-priced service tier through AI Gateway. It's off by default and works only on OpenAI models whose AI Gateway catalog lists Ultrafast pricing.

> **Check pricing before enabling Ultrafast**
>
> Ultrafast costs more than the standard tier. Check [AI Gateway pricing](https://vercel.com/ai-gateway/models) before enabling Ultrafast, because eligible subagents can inherit the setting.

Select an eligible model, then control Ultrafast from the prompt:

```text
/ultrafast on
/ultrafast off
/ultrafast status
```

Running `/ultrafast` with no argument only shows the current status, while `/fast` toggles. You can also choose **ultrafast** in the model picker or pass `--ultrafast` at launch. To turn off a saved setting, pass `--no-ultrafast`.

Pass provider, model, and Ultrafast settings through environment variables for one process; fx doesn't save them to the session:

```sh
FX_PROVIDER=gateway FX_MODEL=openai/gpt-6-astra FX_ULTRAFAST=1 fx
```

Fast and Ultrafast can't run together. Switching models without choosing Ultrafast clears the setting. Ultrafast isn't available on Google, Codex, Grok, or custom connections.

fx rejects unsupported models before sending a request, with no local downgrade. The footer, `/status`, and `ultrafast_requested` in `fx status --json` record what fx asked for; they don't guarantee what AI Gateway served. If AI Gateway doesn't confirm Ultrafast, fx warns you.

Save Ultrafast as your default and apply it on the next restart:

```bash
fx config set ultrafast_mode true
```

Project settings can't enable Ultrafast, and session titles, permission reviews, and compaction never inherit it. Check [Ultrafast pricing and spend](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#ultrafast-pricing) for billing details and plan limits.

## AI Gateway routing

Some AI Gateway models run on more than one inference provider. Set `provider_order` to prefer specific providers, and `provider_strict` to block fallback outside that list.

Both settings work in `.fx.json` and `~/.fx/settings.json`, or at launch with `--provider-order` and `--provider-strict`. On native macOS and Linux, `~/.fx/settings.json` also accepts a top-level `gateway_endpoint` to send traffic through a local loopback proxy or authenticate with a private key file in `~/.fx/`. Include only the keys you need:

```json
{
  "provider_order": ["bedrock", "anthropic"],
  "provider_strict": true,
  "gateway_endpoint": {
    "base_url": "http://127.0.0.1:8787",
    "auth": { "type": "bearer", "file": "gateway.key" }
  }
}
```

Use provider slugs from the [AI Gateway model catalog](https://vercel.com/ai-gateway/models). Strict routing also applies to helper requests such as session titles, vision fallback, and auto-mode reviews, without limiting web search engines.

The `gateway_endpoint` setting accepts `https://ai-gateway.vercel.sh` or a loopback address for `base_url`. Its key replaces all other AI Gateway credentials with no fallback.

The [configuration reference](https://fx.sh/docs/configure-fx/configuration.md) lists the full schema, environment variables, and key-file rules.

## Virtual models and provider retries

AI Gateway also lists your team's virtual models and routers such as `vercel/auto`. For aliases, the status line and `ctrl+o` show which model served the reply. To browse another team's catalog, [change teams](https://fx.sh/docs/getting-started/authentication.md#change-vercel-team).

If you run out of AI Gateway credits or hit your Google AI Ultra monthly limit during a session, you can retry the same prompt with another provider.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
