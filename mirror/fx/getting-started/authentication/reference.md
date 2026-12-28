---
title: "Authentication reference"
description: "Credential precedence, storage, provider sign-in details, custom endpoints, and logout behavior for fx."
canonical_url: https://fx.sh/docs/getting-started/authentication/reference
markdown_url: https://fx.sh/docs/getting-started/authentication/reference.md
latest_stable: v0.0.21
---

# Authentication reference

[Authentication](https://fx.sh/docs/getting-started/authentication.md) / Authentication reference

## Sign-in and switching commands

Running `/provider` inside fx chooses where model requests go and how to authenticate, and `/login` opens the same picker.

| Provider | In `/provider` | Terminal sign-in | Terminal switch |
| --- | --- | --- | --- |
| [AI Gateway](https://vercel.com/ai-gateway) | `vercel`, then `oauth` or `api-key` | `fx login vercel` or `fx login vercel --api-key` | `fx provider gateway` |
| Google | `google`, then `plan` or `api-key` | `fx login google` or `fx login google --api-key` | `fx provider google` |
| Codex | `codex` | `fx login codex` | `fx provider codex` |
| Grok | `grok` | `fx login grok` | `fx provider grok` |

Running `fx login vercel`, `fx login google`, `fx login codex`, or `fx login grok` makes that provider active. Passing `--api-key` to `fx login vercel` or `fx login google` saves the key without activating the provider or saving a credential source. Without a provider name, `fx login` asks you to pick one; in a script or with `--api-key`, it defaults to Vercel.

If Codex or Grok is not connected yet, `fx provider` starts sign-in first. For AI Gateway and Google, sign in with `fx login` beforehand.

Set `FX_NO_OPEN_BROWSER` to any value to stop fx from prompting to open a browser during sign-in. When set, fx prints the sign-in URL in the terminal.

Your active provider determines the available models and where usage is billed. On a team with [Token Pass](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models), signing in with `fx login` or using a team AI Gateway API key draws from that team's Token Pass balance for covered models.

## Use your Google AI Ultra plan

Sign in with a personal Google Account to run Gemini models through your Google AI Ultra plan's included monthly allowance, with no Gemini API key or Google Cloud project. Google runs this connection as a pilot, and Google Workspace accounts are not supported. See [Google's guide to using your plan in other apps](https://ai.dev/connect) for details.

1. Run `/provider google` and select `plan` (`Sign in with Google (AI Ultra)`).
2. Select `Continue with Google` and finish signing in in your browser. If the browser cannot reach fx, such as on a remote machine, paste the callback URL back into fx.
3. Confirm fx displays `Google AI Ultra plan connected` with your email and switches to Google.

If `fx login --help` does not list `google`, [update fx](https://fx.sh/docs/getting-started/installation.md#upgrade). Sign-ins expire after 7 days by default when Google omits a shorter or longer lifetime, and fx asks you to sign in again when yours expires.

Google verifies your plan at sign-in. If the plan ends later, fx notifies you that your Google Account needs an active Google AI Ultra subscription and links to [`Upgrade to Google AI Ultra`](https://ai.dev/ultra).

All Gemini models share the plan's monthly allowance. When it runs out, fx stops the turn and shows the reset time if Google reports one. Switching to another Gemini model does not restore capacity; switch to a Gemini API key with `/provider google api-key` to keep working. Check your remaining [monthly allowance](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#check-your-google-ai-ultra-allowance) with `/usage` or `fx usage`.

Under fx's [privacy policy](https://fx.sh/privacy), requests go directly from your computer to Google without routing through Vercel, and fx collects no telemetry. Google handles those requests under its [Gemini API Unpaid Services Terms](https://ai.google.dev/gemini-api/terms#unpaid-services). Because Google may use prompts and responses to improve its products and human reviewers may read them, this connection does not provide zero data retention.

### Use a Gemini API key

Save a Gemini API key from your terminal:

```bash
fx login google --api-key
```

fx stores the key in the macOS Keychain, or in `~/.fx/gemini-api-key` on Linux and when `FX_DISABLE_KEYCHAIN` is set on macOS. You can also set `GEMINI_API_KEY` in the environment, which takes priority over the saved key, or choose `google`, then `api-key` in `/provider`.

Because `fx login google --api-key` does not activate Google or save a credential source, run `fx provider google` or select `google` in `/provider` afterward.

## Use your ChatGPT subscription

Run `/provider codex` and sign in with your ChatGPT account in your browser. fx runs Codex models against your ChatGPT Plus, Pro, Business, Enterprise, or Edu plan's usage limits; open `/usage` to see those limits and when they reset.

## Use your Grok subscription

Run `/provider grok` and sign in with your xAI account in your browser. fx runs Grok models against your SuperGrok or X Premium plan's allowance; open `/usage` to check it and see when it resets.

## Custom endpoints

Connect Ollama, vLLM, OpenRouter, or any server that speaks OpenAI Chat Completions (`openai-chat-completions`), OpenAI Responses (`openai-responses`), or Anthropic Messages (`anthropic-messages`). Define the connection in `~/.fx/settings.json`, then select it with `fx provider connection-name` or `FX_PROVIDER`.

| Auth mode | Behavior |
| --- | --- |
| `none` | Connects to endpoints without authentication. |
| `bearer` with `env` | Reads a token from an environment variable. |
| `bearer` with `file` | Reads a token from a private `.key` file in `~/.fx/`. |
| `command` | Fetches a token from an executable argv array without invoking a shell. |

See [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) for full configuration examples and fields.

## AI Gateway API key storage

Create an [AI Gateway API key](https://vercel.com/docs/ai-gateway/authentication-and-byok/api-keys), then save it with `fx login vercel --api-key`.

fx stores the key in the macOS Keychain, or in `~/.fx/api-key` on Linux. On macOS, set `FX_DISABLE_KEYCHAIN=1` (or `true`, case-insensitive) to store credentials as private `0600` files in `~/.fx/` instead of the Keychain.

Inside fx, you can also open `/provider`, pick `vercel`, then `api-key`, and paste the key (choosing `new` first if one is already saved). fx verifies the key with AI Gateway, saves it, and makes it active.

## Credential selection

For AI Gateway, `gateway_endpoint` in `~/.fx/settings.json` (on native macOS and Linux) takes priority over every other credential source, including a saved source from `/provider`. When configured, fx reads its private `.key` file in `~/.fx/` and stops with an error if the file cannot be read, with no fallback. See [AI Gateway routing](https://fx.sh/docs/configure-fx/models/reference.md#ai-gateway-routing) for setup details.

Otherwise, open `/provider` to choose a saved AI Gateway credential source. Pick `vercel`, then `oauth` for your Vercel login, or `api-key` followed by `env` (`AI_GATEWAY_API_KEY`), `saved` (the stored key), or `new` (paste another key). fx lists `env` and `saved` only when it detects that key.

Choosing a source saves that exact choice for future runs; `fx login vercel` and `fx teams` save your Vercel login the same way. Once saved, that source takes priority over `VERCEL_OIDC_TOKEN` and `AI_GATEWAY_API_KEY`. If the chosen source is unavailable, fx reports an error and does not switch accounts. `fx logout vercel` clears the saved source.

When neither `gateway_endpoint` nor a saved source is set, the fx CLI checks AI Gateway credentials in this order:

| Source | Selected when |
| --- | --- |
| `VERCEL_OIDC_TOKEN` | The environment contains a non-empty OIDC token. |
| `AI_GATEWAY_API_KEY` | The environment contains a non-empty API key and no OIDC token. |
| Vercel login | Neither environment variable resolves, and the saved login loads or refreshes. |
| Saved API key | Earlier sources do not resolve and a stored key exists. |

When embedding fx with [libfx](https://fx.sh/docs/lib/providers.md), the environment variable order is reversed: libfx checks `AI_GATEWAY_API_KEY` before `VERCEL_OIDC_TOKEN`.

Environment variables apply only to fx processes started with them. Because `fx login vercel --api-key` saves a key without selecting it, fx reaches that key through the order above unless you have a saved choice. Use `/provider` to select it explicitly.

For Google, when no credential source is saved, fx prefers your Google AI Ultra plan login (stored in the macOS Keychain, or `~/.fx/google-auth.json` on Linux and when `FX_DISABLE_KEYCHAIN` is set on macOS) over a Gemini API key, checking `GEMINI_API_KEY` before a saved key. If the plan login fails, fx reports the error without falling back to the API key.

## Manage connections

Run `fx status` or `/status` to check the active model and credential source. For Google, Codex, Grok, and custom connections, `fx status` also prints `model_source`; it omits that field when AI Gateway is active.

| Provider | Command |
| --- | --- |
| Vercel login | `fx logout vercel` |
| Google | `fx logout google` |
| ChatGPT subscription | `fx logout codex` |
| Grok subscription | `fx logout grok` |

Without a provider name, `fx logout` signs out of Vercel. Signing out of Vercel leaves any saved API key intact.

Running `fx logout google` signs out on this device and removes any saved Gemini API key. Run `fx logout google --disconnect` to also revoke fx's access on your Google Account; review active access in [your Google Account connections](https://myaccount.google.com/connections).

For Vercel, `fx logout google --disconnect`, Codex, and Grok, signing out also ends the login with the provider so copied tokens stop working. If the provider does not confirm revocation, fx tells you and still deletes the local login.

fx keeps those unrevoked tokens in the same credential store and retries revocation on the next `fx login` or `fx logout` for that provider, and whenever fx starts. It deletes them once the provider confirms, or after 30 days. When a retry cannot succeed, such as when the provider has no revocation endpoint, fx says so and keeps nothing.

Inside fx, `/logout` signs out of the active provider, or the provider you name (such as `/logout codex`). Signing out of the active subscription switches fx to another connected provider when one is available.

## Team selection and isolation

`fx teams` picks the AI Gateway team for your saved Vercel login, selects that login for Gateway requests, and switches fx to AI Gateway. After signing in, picking `vercel`, then `oauth` in `/provider` lists the same teams. The chosen team controls which models and credits are available. API keys and environment credentials do not use this team selection.

fx stores each Vercel account and team login separately, and each running process keeps reading the login its sessions use. Switching Vercel accounts or teams updates the current terminal and future terminals, leaving other running terminals unchanged.

When you sign in to Vercel again, fx highlights the team you used previously so pressing `enter` keeps it. That behavior also carries across sessions and restarts: when fx removes an expired login, it saves the team (without tokens) in `~/.fx/vercel-team.json`. `fx logout vercel` removes that file. If your account no longer has access to that team, fx selects the first team in the list. In `fx login` and `fx teams`, `(current)` marks the team your login uses now.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
