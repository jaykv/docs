---
title: "Authentication"
description: "Connect an account or API key for model requests."
canonical_url: https://fx.sh/docs/getting-started/authentication
markdown_url: https://fx.sh/docs/getting-started/authentication.md
latest_stable: v0.0.20
---

# Authentication

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Connect the account or API key fx should use for model requests.

## Model providers

Open fx and run `/provider` to choose where fx sends model requests and how you connect. `/login` opens the same picker.

| Provider | Connect with | In `/provider` | Terminal command |
| --- | --- | --- | --- |
| [AI Gateway](https://vercel.com/ai-gateway) | Vercel account or API key | `vercel`, then `oauth` for an account or `api-key` for a key | `fx login vercel` for an account, or `fx login vercel --api-key` for a key |
| Google | [Google AI Ultra plan](#use-your-google-ai-ultra-plan) or Gemini API key | `google`, then `plan` or `api-key` | `fx login google` for your plan, or `fx login google --api-key` to save a key |
| Codex | [ChatGPT Plus, Pro, Business, Enterprise, or Edu subscription](#use-your-chatgpt-subscription) | `codex` | `fx login codex` |
| Grok | [SuperGrok or X Premium subscription](#use-your-grok-subscription) | `grok` | `fx login grok` |

`fx login vercel`, `fx login google`, `fx login codex`, and `fx login grok` also make that provider active. Without a provider name, `fx login` asks which provider to sign in to. In a script, or with `--api-key`, it signs in to Vercel.

Your provider determines the available models and where usage is billed. fx remembers the model you selected for each provider. Use `/model` to choose another one, or [learn more about models](https://fx.sh/docs/configure-fx/models.md).

To switch providers from your terminal, run `fx provider gateway`, `fx provider google`, `fx provider codex`, or `fx provider grok`. If you haven't connected Codex or Grok yet, `fx provider` signs you in first. For Gateway and Google, sign in with `fx login` first.

<span id="google-ai-ultra" />

## Use your Google AI Ultra plan

fx lets you sign in with your Google Account to run Gemini models from Google with your Google AI Ultra plan. Google runs this as a pilot. You can run Gemini models from Google on your plan's included monthly allowance, without a Gemini API key or a Google Cloud project. The pilot works with personal Google Accounts, not Google Workspace accounts. To learn more, see [Google's guide to using your plan in other apps](https://ai.dev/connect).

In fx, run `/provider google` and choose `plan`, which reads `Sign in with Google (AI Ultra)`. Select `Continue with Google` and sign in in your browser. fx shows `Google AI Ultra plan connected` with your email and switches to Google. If the browser can't reach fx, such as on a remote machine, paste the callback URL into fx. If `fx login --help` doesn't list `google`, [update fx](https://fx.sh/docs/getting-started/installation.md#upgrade). Google ends the sign-in after 7 days, so fx asks you to sign in again each week.

Google checks your plan when you sign in. If your plan ends later, fx says that your Google Account needs an active Google AI Ultra subscription and links to [`Upgrade to Google AI Ultra`](https://ai.dev/ultra).

All Gemini models share your plan's monthly allowance. When you use it up, fx stops the turn and shows when the allowance resets, if Google says. Another Gemini model doesn't help until then. To keep working, switch to a Gemini API key with `/provider google api-key`.

To check your remaining [monthly allowance](https://fx.sh/docs/using-fx/usage-and-costs.md#check-your-google-ai-ultra-allowance), open `/usage` (dev channel only, ships in v0.0.21). Earlier versions only tell you when you reach the limit.

fx's [privacy policy](https://fx.sh/privacy) doesn't change: fx sends requests directly from your computer to Google, not through Vercel, and collects no telemetry. What Google does with your requests is covered by its [Gemini API Unpaid Services Terms](https://ai.google.dev/gemini-api/terms#unpaid-services), including how long it keeps them and how it uses them. Google may use prompts and responses to improve its products, and human reviewers may read them, so this connection doesn't offer zero data retention.

## Use your ChatGPT subscription

Run `/provider codex` and sign in with your ChatGPT account in your browser. fx then runs Codex models on your plan's usage limits. Run `/usage` to see them and when they reset.

## Use your Grok subscription

Run `/provider grok` and sign in with your xAI account in your browser. fx then runs Grok models on your plan's allowance. Run `/usage` to see it and when it resets.

## Custom endpoints

You can also connect Ollama, vLLM, OpenRouter, or another compatible Chat Completions endpoint. Define it in `~/.fx/settings.json`, then select it with `fx provider <name>` or `FX_PROVIDER`.

Custom connections can run without authentication or read a bearer key from an environment variable. See [Custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) for examples and supported fields.

## Use an AI Gateway API key

Create an [AI Gateway API key](https://vercel.com/docs/ai-gateway/authentication-and-byok/api-keys), then save it with:

```bash
fx login vercel --api-key
```

fx saves the key in the macOS Keychain, or in `~/.fx/api-key` on Linux.

In fx, you can instead choose `vercel`, then `api-key` in `/provider` and paste the key, choosing `new` first if fx already has one. fx checks the key with AI Gateway before saving it, then makes it active.

For a script or CI job, set `AI_GATEWAY_API_KEY` and select Gateway:

```sh
export AI_GATEWAY_API_KEY="your-api-key"
fx provider gateway
fx ask "Summarize this repository"
```

## Credential selection

Use `/provider` to choose which AI Gateway credential fx should use. Choose `vercel`, then `oauth` for your Vercel login, or `api-key` and then `env` for `AI_GATEWAY_API_KEY`, `saved` for the key fx saved, or `new` to paste another. fx lists `env` and `saved` only when it finds that key.

Choosing a source saves that exact source for later runs. `fx login vercel` and `fx teams` save your Vercel login the same way. A saved source takes priority over `VERCEL_OIDC_TOKEN` and `AI_GATEWAY_API_KEY`. If the chosen source is unavailable, fx reports it instead of switching accounts. `fx logout vercel` clears the saved source.

When no Gateway credential source is saved, fx checks credentials in this order:

| Source | Selected when |
| --- | --- |
| `VERCEL_OIDC_TOKEN` | The environment contains a non-empty OIDC token. |
| `AI_GATEWAY_API_KEY` | The environment contains a non-empty API key but no OIDC token. |
| Vercel login | Neither environment credential resolves, and the saved login can be loaded or refreshed. |
| Saved API key | The key is available and none of the earlier sources resolves. |

Environment values apply to fx processes started with them. `fx login vercel --api-key` saves a key but does not select it. Without a saved choice, fx reaches that key through the order above. Use `/provider` to select it explicitly.

## Manage connections

Run `fx status` or `/status` to see the active provider, model, and credential source.

To sign out from your terminal:

| Provider | Command |
| --- | --- |
| Vercel login | `fx logout vercel` |
| Google | `fx logout google` |
| ChatGPT subscription | `fx logout codex` |
| Grok subscription | `fx logout grok` |

Without a provider name, `fx logout` signs out of Vercel. Signing out of Vercel doesn't remove a saved API key.

To sign out on this device, run `fx logout google`. It also removes a saved Gemini API key. To disconnect your Google Account, run `fx logout google --disconnect`, which also revokes fx's access. You can review that access in [your Google Account connections](https://myaccount.google.com/connections).

For Vercel, `fx logout google --disconnect`, Codex, and Grok, signing out also ends the login at its provider, so a copy of its tokens stops working. If the provider doesn't confirm that, fx tells you, and still removes the login from this computer.

fx then keeps the tokens where the login was saved and tries again later: at the next `fx login` or `fx logout` for that provider, and each time you start fx. It deletes them once the provider confirms the sign-out, or after 30 days. When a retry can't help, such as when the provider has no way to end a login, fx says so and keeps nothing.

In fx, `/logout` signs out of the active provider, or of the one you name, such as `/logout codex`. If you sign out of the subscription you're using, fx switches to another connected provider when one is available.

## Change Vercel team

`fx teams` chooses the AI Gateway team for your saved Vercel login, selects that login for Gateway requests, and switches fx to AI Gateway. Once you're signed in, choosing `vercel`, then `oauth` in `/provider` lists the same teams. The chosen team determines the models and credits available to fx. API keys and environment credentials do not use this team selection.

When you sign in to Vercel again, fx starts on the team you used before, so pressing Enter keeps it. This also holds in another fx session or after a restart: when fx removes a login that has expired, it keeps that login's team, without its tokens, in `~/.fx/vercel-team.json`. `fx logout vercel` forgets it. If your account no longer has that team, fx starts on the first team in the list. In `fx login` and `fx teams`, `(current)` marks the team your login uses now.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
