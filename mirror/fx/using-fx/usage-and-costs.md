---
title: "Usage and costs"
description: "Check usage, spend, and plan limits from your provider."
canonical_url: https://fx.sh/docs/using-fx/usage-and-costs
markdown_url: https://fx.sh/docs/using-fx/usage-and-costs.md
latest_stable: v0.0.21
---

# Usage and costs

Check provider-reported usage for your active account with `/usage` inside a session or `fx usage` from a terminal. Because totals come from your provider, they include requests from other devices and apps sharing the same account; Gemini API keys and [custom connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) have no usage report.

## Check spend and credits

By default, `fx usage` prints the calendar month. Pass `--period today`, `7d`, or `month` to narrow the range, or add `--json` for structured output; AI Gateway reports in UTC and can take a few minutes to include new requests.

```bash
fx usage --period today
```

With AI Gateway selected, run `/credits` inside a session or `fx credits` from a terminal to check your active balance (`/balance` and `fx balance` are aliases). Use your provider's dashboard for invoices, payment methods, and plan changes; requests not yet shown may still be billed.

```bash
fx credits
```

## Plans and Ultrafast

When your team has [Token Pass](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models), `/usage`, `fx usage`, and `fx credits` display remaining monthly credit and its reset time as a separate balance. With a [Google AI Ultra plan](https://fx.sh/docs/getting-started/authentication/reference.md#use-your-google-ai-ultra-plan), `/usage` and `fx usage` report how much of the shared monthly allowance you've used, what remains, and each model's share; Codex and Grok display their own plan limits and credits.

[Ultrafast](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) is an opt-in to a higher-priced OpenAI tier through AI Gateway for the main agent and eligible subagents. Check the model's [current pricing](https://vercel.com/ai-gateway/models) before enabling it.

## Extra model requests

Session titles, context compaction, auto-mode permission reviews, and vision fallback can send separate model requests outside your main conversation. Subagents, Claude prompt cache warming, resent replies, and web search can also add requests or provider charges.

Read the [usage and costs reference](https://fx.sh/docs/using-fx/usage-and-costs/reference.md) for interactive `/usage` navigation, `--json` fields, `~/.fx/usage-cache/` refresh behavior, cache warming, Ultrafast billing checks, and the full additional-request breakdown.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
