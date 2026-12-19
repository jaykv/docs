---
title: "Troubleshooting"
description: "Diagnose install, authentication, model, permission, session, and terminal problems."
canonical_url: https://fx.sh/docs/using-fx/troubleshooting
markdown_url: https://fx.sh/docs/using-fx/troubleshooting.md
latest_stable: v0.0.21
---

# Troubleshooting

If fx cannot start, sign in, or resume a conversation, check every area of your setup:

```bash
fx doctor --all
```

`fx doctor` checks that fx can work in the current folder. When you know which part fails, name its area instead, and `fx doctor` runs only that area's checks, so it waits only on what you asked about. You can name more than one, as in `fx doctor mcp sessions`.

| Area | What it checks | What it reaches |
| --- | --- | --- |
| `install` | This fx, and any other fx on your `PATH` that a shell might run instead | Local files |
| `config` | Your settings files, `.fx.json`, environment values, and hooks | Local files |
| `auth` | Your credential, and that the provider lists your model | Network |
| `mcp` | Your MCP configuration, and that each approved server starts and lists its tools | Starts each approved MCP server |
| `sessions` | Your 64 newest saved sessions | Local files |
| `git` | git, and that `gh` can use the repository for `fx pr` and `fx issue` | Network |
| `skills` | Skill files that don't load | Local files |
| `themes` | Theme files that don't load, and keys in them that fx ignores | Local files |

`fx doctor` with no area and no `--all` checks nothing and starts nothing. It prints the same list and exits with status 2. An area it doesn't know also exits with status 2, and the message suggests the closest one:

```text
fx doctor: unknown area mpc (did you mean mcp?)
```

The `auth`, `mcp`, and `git` areas check beyond the files on this computer:

- `auth` asks AI Gateway, Google (with a Gemini API key), ChatGPT, or Grok for its model list without sending a prompt. On a Google AI Ultra plan, fx checks the model against its built-in list instead. That check can't verify your sign-in. If Google rejects your API key, `fx models` can still show the built-in list. Run `fx login google --api-key` to replace a saved key, or check `GEMINI_API_KEY` if you set it. fx doesn't contact providers configured under `providers` in your settings.
- `mcp` checks that each approved MCP server starts and lists its tools. Each server is checked in its own `fx mcp show` process. Checks run in the order of your configuration, at most one per CPU at once, at least 4 and at most 16, and the next starts as one ends. So servers that hang hold their places until the limit, and servers queued behind them are reported as not checked. An unapproved project server is never started.
- `git` checks that the GitHub CLI can use the repository, when the folder is in a git repository. `fx doctor git` runs `gh repo view` there, so `gh` picks the remote, host, and account, and reads `GH_HOST` and `GH_REPO`, as it does for `fx pr --create` and `fx issue --create`, which need it. A `gh` that needs a sign-in gets the fix `gh auth login`. For any other problem, run `gh repo view` to see what `gh` says.

These checks share one 5 second limit. A provider or MCP server that does not answer in time fails with its own line, which for a server says how long its check ran, and so does a server whose check had not started. A check starts only while enough of the limit is left for it to answer. A `gh` that does not answer only warns, since `gh` is optional.

`fx doctor sessions` checks your 64 newest saved sessions within the same 5 second limit, at the same time as any `auth`, `mcp`, or `git` checks. It reads each session's log and checks that every file the log names is there. Sessions it could not check to the end before the limit are counted in the report. To also read every saved file and check its contents, with no time limit, add `--deep`. On a profile with large sessions this can take minutes. `--deep` and `--fix` change only the session check, so either one checks sessions when you name no area: `fx doctor --deep` is the same as `fx doctor sessions --deep`.

```bash
fx doctor --deep
```

In a terminal, `fx doctor` says on stderr what it is checking and clears those lines before its report. Ctrl-C stops `fx doctor` together with every check it started, MCP servers included. If `fx doctor` itself is killed with `kill -9`, its checks run until their own timeouts end.

The report starts with the workspace, model, credential, and permission mode `fx doctor` ran with. Then it shows one heading for each area it checked, such as Config, Sessions, or MCP servers, in the order of the table above. Under each heading, every check is marked ✓ when it is ok, `!` for a warning, or ✗ for a failure, and the report ends with the totals. In a terminal the marks are in color, unless `NO_COLOR` is set, and a long line wraps under its own column. Every problem has a `fix:` line under it with the command or change that solves it, and a fix that asks you to check again names the area, as in `run fx doctor mcp again`. A server name from a configuration file is quoted, so the line is safe to paste into a shell. For a server whose name starts with `-`, the fix is always to rename it in the file it comes from, whatever else is wrong with it, since `fx mcp` commands read such a name as an option.

`fx doctor` exits with status 0 when no check fails, 1 when one fails, and 2 for a usage error: no area, an area it doesn't know, or a flag it doesn't know. Add `--json` for the same report as JSON. It lists the areas it checked in `areas`, and each check has its `area`, a `status` of `ok`, `warn`, or `fail`, and a `fix` when it found a problem. With `--json`, a missing or unknown area is reported as JSON on stdout, with a `code` of `DoctorAreaMissing` or `DoctorAreaUnknown` and the list of `areas`, each with its `name`, `summary`, and what it `reaches`: `local`, `network`, or `servers`.

`fx doctor` changes nothing unless you add `--fix`. `fx doctor sessions` counts old terminal and side folders whose session is gone, and `fx doctor --fix` removes them.

```bash
fx doctor --fix
```

## Diagnostic commands

| Command | Description |
| --- | --- |
| `fx status` | Check the provider, model, and credential source. |
| `fx permissions --json` | List active permission rules. |
| `fx workspace --json` | List accessible directories. |
| `fx models --json` | List available models. |
| `fx config list --show-origin` | List the values in each settings file and where each one is set. |
| `/trace` | Create a [private diagnostic trace](https://fx.sh/docs/using-fx/share-feedback.md#create-a-private-diagnostic-trace). |

## `fx: command not found`

Open a new terminal to pick up the installer's `PATH` change, or run the command the installer printed in the terminal you have open. The installer also says which startup file it changed; [Installation](https://fx.sh/docs/getting-started/installation.md#install) lists the file for each shell. If fx is still missing, add its default install directory. For bash and zsh:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

For fish:

```bash
set -gx PATH "$HOME/.local/bin" $PATH
```

If you chose a different `FX_INSTALL_DIR`, use that path instead of `~/.local/bin`.

## Sign-in is missing or expired

Run `fx status` to check the provider and credential source, then reconnect:

| Provider | Command |
| --- | --- |
| Vercel | `fx login vercel` |
| Google | `fx login google` |
| ChatGPT | `fx login codex` |
| Grok | `fx login grok` |

To change providers, use `/provider` in fx. Environment credentials can take precedence over saved logins; check [Credential selection](https://fx.sh/docs/getting-started/authentication.md#credential-selection) if reconnecting does not change the account. A Google AI Ultra plan sign-in stays valid for 7 days before fx asks you to sign in again.

If the browser does not open, use the authorization URL printed by the login command. With `fx login google` on a remote host or when the browser cannot reach `127.0.0.1`, paste the full callback URL back into fx.

If your sign-in expires while fx is responding, fx opens sign-in for you and continues the request once you finish. Signing in from another fx session continues it too. See [fx asks you to act during a response](#fx-asks-you-to-act-during-a-response).

## fx cannot reach AI Gateway

`fx needs access to Vercel AI Gateway` means the selected Gateway credential is unavailable. Run `fx login vercel` to sign in, `fx login vercel --api-key` to save an API key, or set `AI_GATEWAY_API_KEY`.

For stored-key errors:

- **`fx could not read the stored API key`:** save the key again with `fx login vercel --api-key`, or select another credential source in `/provider`. To see which step failed, [turn on a debug log](https://fx.sh/docs/using-fx/share-feedback.md#turn-on-a-debug-log) and retry.
- **`fx login` reports that stored API keys are disabled:** unset `FX_DISABLE_KEYCHAIN` and retry, or use `AI_GATEWAY_API_KEY`.

To use a different provider, follow [Authentication](https://fx.sh/docs/getting-started/authentication.md).

## fx cannot connect through a proxy or private CA

Check the message fx gives:

- **`the proxy rejected its credentials (407); check the user and password in HTTPS_PROXY`:** fix the user or password in the proxy URL. Percent-encode `@`, `:`, `/`, and `%` in them, for example `http://dev%40corp:p%3Ass@proxy.example.com:8080`.
- **`the proxy refused the connection`:** the proxy answered the tunnel request with an error. Check that it allows connections to the model's host and port.
- **`couldn't make a secure connection`, or a custom connection that keeps retrying as `Connection lost`,** behind a proxy that inspects TLS: set `SSL_CERT_FILE` to a PEM file with the proxy's CA certificate.
- **`SSL_CERT_FILE is set but could not be read or has no certificate`:** fix the path, or point it at a PEM file that holds at least one certificate.
- **A warning that `HTTPS_PROXY` names a `socks5` or `https` proxy:** fx supports only `http://` proxy URLs, so it connects directly. Use an `http://` URL for the proxy.

If a host should skip the proxy, add it to `NO_PROXY`. See [Proxies and trusted certificates](https://fx.sh/docs/configure-fx/configuration.md#proxies-and-trusted-certificates).

## fx asks you to act during a response

When a request can't continue without you, fx pauses it and the status line says what it needs. Press `escape` at any of these to end the request.

| Status line | What to do |
| --- | --- |
| `Sign-in expired · waiting 1m 05s · next try in 1m 55s` | Finish signing in in the sign-in fx opens. The request continues on its own, with the team you choose there. If you sign in from another fx session instead, this request continues with that login within a second or two and closes its own sign-in. While it waits, fx tries your current login again every 3 minutes, so a login that works again also continues it. If the sign-in code expires, press `enter` to retry with your current login, or run `/login` to sign in again. |
| `Out of credits` | Choose `I added credits, retry`, `Switch to another model`, or `Cancel this turn`. Switching puts your message back in the composer. |
| `Usage limit reached` | On a Google AI Ultra plan, every Gemini model shares the monthly allowance, so choose `Use a Gemini API key` or `Cancel this turn`. With a Gemini API key, choose `Switch to another model` or `Cancel this turn`. Switching or choosing an API key keeps your message in the composer. |
| `Blocked by the content filter · press Esc and rephrase` | fx already sent the request again three times, and the content filter blocked each reply. Press `escape`, then rephrase your message. To send it unchanged, press `enter` on an empty composer, and fx gives it three more tries. |
| `The provider rejected this request · press Esc` | Press `escape`, then change the request. |
| `Still too long after compacting · press Esc and shorten your message` | Press `escape`, then shorten your message. |
| `This request crashed fx twice · Enter to retry, Esc to cancel` | Press `enter` to send the request again. |
| `Interrupted more than a day ago · Enter to resume, Esc to cancel` | Press `enter` to send the request again. |

When AI Gateway refuses a login that fx has just refreshed, the login itself still works, so fx doesn't ask you to sign in again. It shows the gateway's reason once with the Vercel team it sent the request for, the status line reads `Gateway refused the login · retrying in 8s (try 4)`, and fx retries with the same login until the gateway accepts it. Each retry refreshes the login again, and if that refresh fails, fx asks you to sign in. Press `escape` twice to stop it, as for any retry. If the gateway refuses the login because the team is wrong, stop the request, run `/login`, choose another team, and send your message again.

`fx ask` and ACP clients don't wait: fx ends the request with a message instead. `fx ask` exits with status `1`; see [Retries and requests that need you](https://fx.sh/docs/using-fx/fx-ask.md#retries-and-requests-that-need-you).

## A custom model connection fails

Run `fx status --json` and check `provider_endpoint` and the selected model.

Connection definitions belong under top-level `providers` in `~/.fx/settings.json`, not project `.fx.json`. Check the API prefix, the exact served model ID, and the environment variable named by `auth.env`. `fx login vercel --api-key` saves only an AI Gateway key, not a custom-provider key, and fx does not fall back to a Gateway key for that connection.

If text works but tools fail, check the model's function-tool support and the server's tool-call parser. If resuming a session says its custom connection changed or is no longer in `~/.fx/settings.json`, change the connection's `protocol`, `base_url`, or `auth` back, or start a new session. See [custom connection troubleshooting](https://fx.sh/docs/configure-fx/custom-model-connections.md#compatibility) for these cases and the adapter's limits.

A local model that loads on its first request can take longer than fx waits for a response to start; raise [`timeouts.first_response_ms`](https://fx.sh/docs/configure-fx/custom-model-connections.md#timeouts). If `fx models` says it is showing the models in settings, the server's model list request failed, and the same line says why. If fx says an effort is not available for a model, add that level to the model's [`reasoning_efforts`](https://fx.sh/docs/configure-fx/custom-model-connections.md#effort-levels).

## The model is not the one I chose

Check the model and account with `/status`. The `--model` flag and `FX_MODEL` override the choice saved in your profile; remove them if you want the picker selection to apply.

Also check workspace overrides in `~/.fx/settings.json`; `fx config list --show-origin` shows which file sets each value. See [Model selection order](https://fx.sh/docs/configure-fx/models.md#selection-order).

## A model is missing from the catalog

Run `fx models` to see the current catalog and `fx status` to check the provider and account. Use `/provider` to change them.

With a Vercel login, the selected team also affects the catalog. Run `fx teams` to choose it; the Team line of `/status` shows it.

## fx stops before running a tool

Open `/permissions` to check the mode and rules. A deny rule blocks the matching action.

In `auto` mode, a review may hold an action and return guidance to the agent. To use approval prompts, switch to `/permissions ask`.

For `fx ask --json` or `--quiet`, add `--prompt-permissions` and run from a terminal to answer approvals. With piped input, configure a rule for the action or run it interactively. See [Permissions](https://fx.sh/docs/configure-fx/permissions.md).

## A reply runs out of output tokens

A model can use its whole output limit before it finishes a reply, for example by reasoning for a long time, by writing a long answer, or by writing a very large tool call. fx never runs a tool call that the limit cut off, and it never ends the turn as if the reply were complete. In the same turn, it tells the model what was cut and asks it to go on:

- When the reply had tool calls, fx runs the calls that were complete before the cut and asks the model to do the rest in smaller steps.
- When the reply was writing its answer, fx keeps the text and asks the model to continue from where it stopped. The final answer joins the parts.
- When the reply ran out before any text or tool call, fx asks the model to take a smaller step. For that step, it asks for `low` effort when the model offers `low` and you selected a higher effort or the default.

When the model list gives an output limit as large as the whole context window, fx asks for 65,536 tokens, or an eighth of the window when that is smaller. When a request set no output limit and the provider's own default ran out, the first cut in a turn raises the limit for the rest of the turn. A limit from the model list or a model's metadata stays. fx prints what it does, such as `The reply reached the output limit of 65536 tokens and was cut off. Asking the model to continue from where it stopped.`

After the third cut reply in a row, fx stops the turn and says why, such as `The reply reached the output limit of 65536 tokens 3 times in a row before it was complete, so fx stopped the turn.` A subagent's parent sees `output_limit` as the reason. Send your message again, or ask for a smaller step, such as writing a large file in parts.

## fx ignores my AGENTS.md

Check these settings and locations:

- `context: false` in `.fx.json` or your profile disables project instructions.
- A nested `AGENTS.md` can override instructions from its parent directory.
- An [additional workspace](https://fx.sh/docs/configure-fx/additional-workspaces.md) does not contribute project instructions.
- Files that exceed the per-file or combined [context limit](https://fx.sh/docs/configure-fx/context-limits.md) may be truncated or omitted. Shorten the file or increase the relevant limit.

## A session will not open or resume

`fx doctor sessions` reports session damage and suggests recovery commands. To recover readable history into a separate session, preserving the original:

```bash
fx session recover <session-id>
```

To inspect one session without starting a turn:

```bash
fx session --id <session-id> --json
```

fx retries provider and network failures until the request goes through. Press `escape` twice to stop. If fx exits during a response, the next `fx` you start in that workspace shows `Interrupted turn · /resume to continue`. Reopen the session with `/resume` or `fx -c`, and fx sends the interrupted request again on its own. If fx stops before it delivers a prompt you sent during that response, it comes back in the composer when you resume. For a noninteractive run, use `fx ask --resume last "continue"`. See [Sessions](https://fx.sh/docs/using-fx/sessions.md#recover-interrupted-work).

## An MCP server is missing

```bash
fx mcp list
```

This lists configured servers and their status, and starts none. Run `fx mcp show <name>` to connect to one and see why it isn't ready, or open `/mcp` inside fx. The status line also names a server that needs you.

| What you see | What to check |
| --- | --- |
| A project server is waiting for approval | Approve it with `/mcp approve <name>`. |
| A server needs login | Sign in with `/mcp login <name>`, or run `/mcp` and press Enter twice. The row's reason, such as `needs login · renewal refused`, says why, and `fx mcp show <name>` gives the server's error, and for a refused renewal, when it happened. |
| A server refused the login | The status line says `<name> needs login · login refused · /mcp`, and `fx mcp show <name>` says `<name> refused the saved login`, with the server's own error when it gave one. The server's words are in quotes, as in `<name> refused the saved login (invalid_token: "No authorization provided")`. Sign in again with `/mcp login <name>`. If that says `<name> refused the new login`, the server turned down the token it just issued, and nothing is saved. Try again, and if it keeps refusing, check the server's setup or contact whoever runs it. |
| `Signed in to <name>, but fx couldn't check the login with it` | The login is saved, but fx couldn't tell whether the server takes it: the server gave no answer, or answered with an error that wasn't about the login. Run `fx mcp show <name>` once the server is reachable. |
| A server needs an environment variable | Set that variable before starting fx, or provide a default with `${VAR:-default}`. |
| A local server stops as soon as it starts | Local servers get only `HOME`, `LOGNAME`, `PATH`, `SHELL`, `TERM`, and `USER` from fx. Add any other variable the command needs to the server's `env`. |
| A server is not supported | fx doesn't connect to legacy HTTP+SSE servers. Use the server's Streamable HTTP URL. |
| A server failed | Run `fx mcp show <name>` to see its error, then check its command or URL. |
| `fx mcp list` skips an entry | The note gives the reason, such as plain `http` to a public host or an `Authorization` header in `~/.fx/mcp.json`, which `.mcp.json` allows. Fix the entry. `fx mcp add` now refuses these. |
| `fx mcp list` says a key looks like a misspelling of `mcpServers` (or `mcp`, if the file uses it) | fx doesn't read the servers under that key. Move them into the servers key the file uses, delete the misspelled key, then run the command again. `fx mcp add` and `remove` refuse until you do. |
| A server failed because its saved logins couldn't be read | `fx mcp show <name>` names the file or Keychain item. A newer fx may have saved it, or it's damaged: fix or delete it. If the Keychain was only slow, run `fx mcp show <name>` again. |
| A manual config edit has not taken effect | Run `/mcp list`. fx loads a changed `mcp.json` or `.mcp.json` when you send your next prompt or run a `/mcp` command. |
| The wrong server appears under a name | Profile entries take precedence over same-name project entries. |
| A profile server is missing in an editor | ACP uses client-supplied and approved project servers. Profile servers need the client to opt in. |

See [MCP](https://fx.sh/docs/capabilities/mcp.md) for setup and configuration.

## A skill is missing

Open `/skills` and check:

- The skill is in a supported [discovery location](https://fx.sh/docs/capabilities/skills.md#discovery-roots).
- Its `SKILL.md` has valid frontmatter. [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail), which `ctrl+o` opens, lists skills fx couldn't read or parse.
- If the skill folder is a symbolic link, its target is in a place fx [loads links from](https://fx.sh/docs/capabilities/skills.md#discovery-roots).
- It is in the primary project or a user skill directory. Additional workspaces do not contribute skills.

## An embedded agent cannot load

Check the Node SDK's [backend diagnostic](https://fx.sh/docs/lib/node.md#handle-a-missing-backend). It distinguishes a missing native addon from a WebAssembly runtime without JSPI. The embedded agent needs explicit credentials and tools; it does not load your fx CLI profile.

## The terminal renders incorrectly

Try disabling synchronized terminal updates:

```bash
FX_SYNC_UPDATES=off fx
```

If the problem persists, capture it so it can be reproduced:

```bash
FX_RECORD=./repro.fxtape fx
```

After reproducing the issue, exit fx and replay the recording:

```bash
fx replay ./repro.fxtape
```

See [Share feedback](https://fx.sh/docs/using-fx/share-feedback.md#record-a-terminal-issue) for attaching the recording to a report.

## Costs are higher than expected

`fx usage` shows what your provider reports for the account, including other devices and applications, and the latest requests can take a few minutes to appear. Auto reviews, subagents, context compaction, vision fallback, session titles, cache warming, and resent replies can add model requests. Web search can also add costs. See [Additional model requests](https://fx.sh/docs/using-fx/usage-and-costs.md#additional-model-requests).

For a problem not covered here, [report it](https://fx.sh/docs/using-fx/share-feedback.md) with the steps to reproduce it.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
