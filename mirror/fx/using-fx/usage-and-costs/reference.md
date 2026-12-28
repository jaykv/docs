---
title: "Usage and costs reference"
description: "Interactive /usage controls, JSON fields, plan allowances, cache warming, Ultrafast pricing, and additional requests."
canonical_url: https://fx.sh/docs/using-fx/usage-and-costs/reference
markdown_url: https://fx.sh/docs/using-fx/usage-and-costs/reference.md
latest_stable: v0.0.21
---

# Usage and costs reference

[Usage and costs](https://fx.sh/docs/using-fx/usage-and-costs.md) / Usage and costs reference

Interactive `/usage` controls, JSON output fields, provider allowances, cache refresh behavior, cache warming, Ultrafast billing, and additional model requests. Gemini API keys and [custom connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) have no usage report.

## Check AI Gateway usage

With AI Gateway selected, `/usage` shows spend, requests, and tokens for `today`, `7d`, and `month` in UTC, broken down by model. Because totals come from the provider, they include requests from other devices and apps sharing the same account. What appears depends on how you sign in:

| Sign-in | What `/usage` shows |
| --- | --- |
| `fx login` | Your spend on the selected team, and your user budget when the team sets one. |
| API key | The spend of that key. |

The header displays `Usage`, the count of matching models, and the period tabs. Dim text on the right shows the account name (shortened first at narrow widths) and when the numbers last updated.

Type to filter the model list; filtering also works on Codex models and Grok products. Press `tab` or the left and right arrow keys to switch periods, and the up and down arrow keys to select a model.

Press `enter` to view a model's spend, share, requests, token types, cache hit rate, 90th-percentile time to first token, output speed, and error rate, then use the up and down arrow keys to step between models. Press `ctrl+r` to refresh. On the model details, Esc goes back to the table and keeps the search. On the table, Esc closes `/usage` and clears the search.

When your team has [Token Pass](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models), `/usage` and `fx usage` show your remaining monthly credit and reset time above the table, along with the 5-hour window limit when your plan includes one. Token Pass details still appear when the team cannot read usage reports. In `fx usage --json`, the `token_pass` field holds those values, or `null` when no pass is active or reported.

AI Gateway can take a few minutes to include new requests in its reports.

## Check your Google AI Ultra allowance

With your [Google AI Ultra plan](https://fx.sh/docs/getting-started/authentication/reference.md#use-your-google-ai-ultra-plan) selected, run `/usage` or `fx usage` to see how much of the shared monthly allowance you've used, how much remains, and when it resets (when Google provides a reset time). Each model's percentage is its share of your used allowance. For example, if you've used 20% and Hydrogen accounts for half of that usage, Hydrogen used 10% of the total allowance.

For scripts, `fx usage --json` sets `source` to `google` and populates `google.used_percent`, `google.remaining_percent`, `google.reset_time`, and `google.models`. Check `status` before reading those fields, because an unavailable report doesn't mean your allowance is exhausted. Gemini API keys use separate billing.

## Check Codex and Grok plan usage

With Codex selected, `/usage` reads your ChatGPT plan limits, reset times, credits, and spend limit through your Codex sign-in. It also shows token activity by model and surface, along with records such as your longest chat.

With Grok selected, `/usage` shows your plan allowance for the current period and its reset time, usage by product when Grok reports it, bought credits, and pay-as-you-go spend. For team-managed accounts, `/usage` links to the team's usage page instead.

## How fx refreshes usage

`/usage` opens with the numbers fx already cached and refreshes in the background without blocking on the network. While `/usage` stays open, fx refreshes every 15 minutes. Press `ctrl+r` to refresh immediately, unless a refresh is already running.

Reopening `/usage` within a minute of a refresh (or a failed refresh) in the same fx process and for the same sign-in shows cached numbers without fetching again. Switching providers or sign-ins triggers an immediate refresh on the next `/usage`.

fx caches numbers in `~/.fx/usage-cache/` and shares that directory across every fx process on the machine, so a refresh in one window appears within a minute in other open `/usage` views. For AI Gateway, each refresh reads today's totals and fetches finished days for `7d` and `month` only when the cache lacks them for the current UTC day.

## Check usage from the terminal

Print the calendar month's usage tables from your terminal:

```bash
fx usage
```

Choose a period or request JSON output:

```bash
fx usage --period today --json
```

Valid periods are `today`, `7d`, and `month`. Each run fetches current numbers from your provider and reuses finished days stored in `~/.fx/usage-cache/`. JSON output uses `schema_version` `2` and sets `source` to `ai_gateway`, `chatgpt`, `grok`, or `google`. `fx usage` exits nonzero when it can't read usage, such as when you aren't signed in to AI Gateway.

To inspect the tokens a single `fx ask` run used, including cached-read and cache-write counts when reported, read `usage` in [`fx ask --json`](https://fx.sh/docs/using-fx/fx-ask/reference.md#use-fx-ask-in-scripts).

## Account billing

Use your provider's dashboard for invoices, payment methods, and plan changes. Requests that `/usage` doesn't show yet may still be billed.

## Ultrafast pricing

[Ultrafast](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) is an explicit opt-in to a higher-priced OpenAI tier through AI Gateway. Check the selected model's [current pricing](https://vercel.com/ai-gateway/models) before enabling it, because both the main agent and eligible subagents can use it.

The footer's single yellow lightning marker and `ultrafast_requested` reflect what fx requested, without guaranteeing the billed tier. When AI Gateway doesn't confirm that it served Ultrafast, fx warns that the response may have run on a standard or lower tier. Check AI Gateway's billed usage for the actual charge; missing confirmation doesn't mean the request was free.

Session titles, permission reviews, and context compaction never inherit Ultrafast.

## Prompt caching

On supported models, fx reuses shared instructions across workspaces and worktrees. Branch changes, permission changes, newly loaded folder rules, and resumed conversations keep earlier conversation content intact for prompt caching. Named skills send their full instructions in the turn that invokes them instead of altering shared instructions, so later requests read that turn from the cache. Cache hits and savings depend on the model and provider.

### Cache warming

Claude's prompt cache holds a conversation for 5 minutes after the last request that read or wrote it. While a Claude conversation through AI Gateway waits for your next message or a long tool run in the terminal or `fx acp`, fx keeps the cache warm by resending the last request with a one-token reply limit, reading the cached prefix and resetting the 5-minute timer.

The first resend fires 4.5 minutes after the request, followed by another every 4.5 minutes (at most six resends per pause). Each resend reads the conversation at Anthropic's cache-read price, one-tenth of the input price, instead of rewriting it at the cache-write price of 1.25 times the input price. Those tokens count toward your session usage.

Warming stops when any of these occur:

- You send your next message, start a new conversation with `/new` or `/clear`, or quit fx.
- 30 minutes pass since the last request.
- The resend fails, or writes the cache instead of reading it because the provider dropped the entry.
- Your computer sleeps through a scheduled resend, since resends more than 15 seconds late can arrive after the cache expires and trigger a full write.

In the terminal, fx also warms idle subagent conversations the same way. Warming is skipped for subagents in `fx acp`, all `fx ask` runs, requests through Google, Codex, Grok, or custom connections, and requests using a credential supplied by the host application. fx also skips Claude models that use a fixed thinking budget instead of effort levels when thinking is on, because a one-token limit doesn't stop them from thinking.

To disable cache warming, run `fx config set cache_warming false`, or set `cache_warming: false` in your [profile](https://fx.sh/docs/configure-fx/configuration/reference.md#agent-and-model-settings).

## Additional model requests

These features can send model requests outside your main conversation:

| Feature | When it runs |
| --- | --- |
| [Auto mode](https://fx.sh/docs/configure-fx/permissions/reference.md#auto-mode) | When a tool action requires a model review. |
| [Subagents](https://fx.sh/docs/capabilities/subagents.md) | Each subagent makes its own model requests. |
| [Vision fallback](https://fx.sh/docs/capabilities/vision/reference.md#how-vision-works) | AI Gateway or a custom connection with `vision_model` analyzes images for a model without image input. |
| [Context compaction](https://fx.sh/docs/using-fx/context-compaction.md) | fx summarizes older context automatically or through `/compact`. |
| [Session titles](https://fx.sh/docs/using-fx/sessions.md#session-titles) | fx generates a title from the first prompt, and again when you run `/rename` without a title. |
| [Cache warming](#cache-warming) | When a Claude conversation through AI Gateway waits for your next message or a long tool run. |
| [Resent replies](https://fx.sh/docs/using-fx/troubleshooting/reference.md#a-reply-runs-out-of-output-tokens) | When a reply hits the output-token limit and fx asks the model to continue, or the provider stops early before any text or tool call and fx retries once. |

To turn off session titles, set `session_titles: false` in your profile or change it in `/settings`. [Web search](https://fx.sh/docs/capabilities/web-search.md) can also incur provider charges.

## Check your AI Gateway balance

With AI Gateway selected, check the balance for the active credential:

```bash
fx credits
```

`fx balance` is an alias, and `--json` returns structured output. Inside a session, run `/credits` or `/balance`. When your team has an active [Token Pass](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models), these commands also display its remaining credit and reset time as a separate balance.

For billing details, open your [AI Gateway dashboard](https://vercel.com/ai-gateway).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
