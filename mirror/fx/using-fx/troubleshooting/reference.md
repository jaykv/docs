---
title: "Troubleshooting reference"
description: "Detailed symptom guides, status strings, MCP errors, diagnostic commands, and fx doctor behavior."
canonical_url: https://fx.sh/docs/using-fx/troubleshooting/reference
markdown_url: https://fx.sh/docs/using-fx/troubleshooting/reference.md
latest_stable: v0.0.21
---

# Troubleshooting reference

[Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md) / Troubleshooting reference

Detailed per-symptom fixes, exact status strings, MCP error tables, diagnostic commands, and `fx doctor` behavior.

| Symptom | Section |
| --- | --- |
| `fx: command not found` | [Add fx to `PATH`](#fx-command-not-found) |
| Missing or expired sign-in, wrong account | [Sign-in](#sign-in-is-missing-or-expired) |
| Stored API key or Keychain error | [AI Gateway](#fx-cannot-reach-ai-gateway) |
| Proxy `407`, TLS, or private CA | [Proxy or CA](#fx-cannot-connect-through-a-proxy-or-private-ca) |
| Paused turn, credits, limit, or crash guard | [Act during a response](#fx-asks-you-to-act-during-a-response) |
| Custom `providers` failure | [Custom connections](#a-custom-model-connection-fails) |
| Wrong or missing model | [Wrong](#the-model-is-not-the-one-i-chose) / [Missing](#a-model-is-missing-from-the-catalog) |
| Tool blocked or held | [Permissions](#fx-stops-before-running-a-tool) |
| Cut-off reply or `output_limit` | [Output tokens](#a-reply-runs-out-of-output-tokens) |
| `AGENTS.md` ignored | [`AGENTS.md`](#fx-ignores-my-agentsmd) |
| Session won't open or resume | [Sessions](#a-session-will-not-open-or-resume) |
| Missing or failing MCP server | [MCP](#an-mcp-server-is-missing) |
| Missing skill | [Skills](#a-skill-is-missing) |
| Embedded Node or Wasm load error | [Embedded agent](#an-embedded-agent-cannot-load) |
| Garbled terminal rendering | [Terminal](#the-terminal-renders-incorrectly) |
| Unexpected usage or cost | [Costs](#costs-are-higher-than-expected) |
| Flags, exit codes, and JSON output | [Run fx doctor](#run-fx-doctor) |

## `fx: command not found`

Open a new terminal or run the `PATH` line the installer printed. The [installation guide](https://fx.sh/docs/getting-started/installation.md#install) lists the startup file for each shell. For bash or zsh, or fish (replace `~/.local/bin` if you set `FX_INSTALL_DIR`):

```bash
export PATH="$HOME/.local/bin:$PATH"
```

```bash
set -gx PATH "$HOME/.local/bin" $PATH
```

## Sign-in is missing or expired

Check your active provider and credential source with `fx status`, then reconnect using `fx login vercel`, `fx login google`, `fx login codex`, or `fx login grok`. Switch providers inside fx with `/provider`.

Environment variables (`VERCEL_OIDC_TOKEN` and `AI_GATEWAY_API_KEY`) take precedence over saved logins only when no credential source is saved. `gateway_endpoint` overrides every other AI Gateway source. Read [credential selection](https://fx.sh/docs/getting-started/authentication/reference.md#credential-selection) for the full order.

Google AI Ultra sign-ins expire after 7 days under Google's policy. If a sign-in expires mid-response, see [acting during a response](#fx-asks-you-to-act-during-a-response). On headless or remote machines, open the printed authorization URL manually when the browser doesn't launch; for `fx login google` when `127.0.0.1` isn't reachable, paste the full callback URL back into fx.

## fx cannot reach AI Gateway

Seeing `fx needs access to Vercel AI Gateway` means the selected AI Gateway credential isn't available. Run `fx login vercel`, run `fx login vercel --api-key`, or set `AI_GATEWAY_API_KEY`.

If fx prints `fx could not read the stored API key`, re-save it with `fx login vercel --api-key`, tighten its permissions with `chmod 600 ~/.fx/api-key` if it is group- or world-readable, or pick another source in `/provider`. Set `FX_TRACE_LOG` to capture the failing step in a [debug log](https://fx.sh/docs/using-fx/share-feedback.md#turn-on-a-debug-log).

On macOS Keychain errors, set `FX_DISABLE_KEYCHAIN=1` (or `true`, case-insensitive). That variable is macOS-only and tells fx to store and read keys in `0600` `~/.fx/api-key` instead of Keychain (also needed for keys over 128 bytes). It doesn't disable stored API keys. Match the setting you used when saving, or set `AI_GATEWAY_API_KEY`.

See [authentication](https://fx.sh/docs/getting-started/authentication.md) for other providers.

## fx cannot connect through a proxy or private CA

| Error or symptom | Fix |
| --- | --- |
| `the proxy rejected its credentials (407); check the user and password in HTTPS_PROXY` | Check your credentials and percent-encode `@`, `:`, `/`, and `%` (for example, `http://dev%40corp:p%3Ass@proxy.example.com:8080`). |
| `the proxy refused the connection` | Allow `CONNECT` tunneling to the model's host and port. |
| `couldn't make a secure connection` (or custom `Connection lost` retries) behind TLS inspection | Set `SSL_CERT_FILE` to a PEM file containing the proxy CA certificate. |
| `SSL_CERT_FILE is set but could not be read or has no certificate` | Fix the file path or supply a PEM file with at least one certificate. |
| `HTTPS_PROXY` names `socks5` or `https` | fx supports only `http://` proxies and connects directly otherwise; switch to an `http://` proxy URL. |

Bypass the proxy for specific hosts with `NO_PROXY`. See [proxies and trusted certificates](https://fx.sh/docs/configure-fx/configuration/reference.md#proxies-and-trusted-certificates).

## fx asks you to act during a response

When a request can't continue alone, fx pauses it. Press `esc` once to cancel any paused request below.

| Status line | Action |
| --- | --- |
| `Sign-in expired · waiting 1m 05s · next try in 1m 55s` | Finish signing in and pick your team. Signing in from another session also resumes and closes this prompt. fx retries every 3 minutes; if expired, press `enter` to retry or run `/login`. |
| `Out of credits` | Pick `I added credits, retry`, `Switch to another model`, `Switch provider` (main conversation only; omitted in subagents), or `Cancel this turn`. Switching restores your prompt. |
| `Usage limit reached` | On Google AI Ultra (shared monthly allowance across Gemini): `Use a Gemini API key`, `Switch provider` (main only), or `Cancel this turn`. With a Gemini API key: `Switch to another model`, `Switch provider`, or `Cancel this turn`. Switching keeps your prompt. |
| `Not sent: <reason> · Enter to send again, ↑ to edit, Esc to stop` | The request couldn't be sent. Press `enter` to retry, `up` to edit, or `esc` to stop. |
| `Blocked by the content filter · press Esc and rephrase` | Blocked after three tries. Rephrase, or press `enter` on an empty composer for three more tries unchanged. |
| `The provider rejected this request · press Esc` | Change the request. |
| `Still too long after compacting · press Esc and shorten your message` | Shorten your message. |

After three abrupt deaths (crashes or kills) of one turn, fx stops it with `This turn crashed fx three times, so fx stopped it. Send a message to go on.` Clean exits from `SIGTERM` and `SIGHUP` don't count toward this guard.

If AI Gateway refuses a refreshed login, fx prints the reason and Vercel team once, shows `Gateway refused the login · retrying in 8s (try 4)`, and refreshes on each retry (asking you to sign in only if refresh fails). Press `esc` twice to stop. If the team is wrong, stop, run `/login`, pick another team, and resend.

Noninteractive commands (`fx ask` and ACP) don't wait for input; `fx ask` exits `1`. See [`fx ask` retry behavior](https://fx.sh/docs/using-fx/fx-ask/reference.md#retries-and-requests-that-need-you).

## A custom model connection fails

Run `fx status --json` and inspect `provider_endpoint` and `model`.

Define custom connections under top-level `providers` in `~/.fx/settings.json` (not `.fx.json`). Verify the API prefix, exact served model ID, and `auth` (`none`, `bearer` with `env` or a private `.key` `file` in `~/.fx/`, or `command` as an argv array). Running `fx login vercel --api-key` stores only an AI Gateway key with no fallback.

If tools fail while plain text works, verify function-tool support and the server's tool-call parser. If resuming reports that the connection changed or vanished, restore `protocol`, `base_url`, or `auth`, or start a new session. Read [custom connection compatibility](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md#compatibility) for server requirements.

For slow cold loads, raise [`timeouts.first_response_ms`](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md#timeouts). If `fx models` lists only your configured models, fetching the server list failed and the reason appears on that line. Add missing effort levels to [`reasoning_efforts`](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md#effort-levels).

## The model is not the one I chose

Check `/status`. `--model` and `FX_MODEL` override your saved profile choice. Check workspace overrides in `~/.fx/settings.json` by running `fx config list --show-origin`. See [model selection order](https://fx.sh/docs/configure-fx/models.md#selection-order).

## A model is missing from the catalog

Run `fx models` and `fx status`, and switch providers with `/provider` if needed. For Vercel logins, your active team filters the catalog: run `fx teams` and check `Team` in `/status`. If a model becomes unavailable mid-session, picking another model in `/model` resumes without a new prompt.

## fx stops before running a tool

Open `/permissions` to check your mode and rules; deny rules block matching actions. In `auto` mode, a review can hold an action with guidance. Switch to `/permissions ask` to approve actions interactively.

With `fx ask --json`, `--stream-events`, or `--quiet`, add `--prompt-permissions` when running from a TTY terminal. For piped input, add a permission rule or run interactively. See [permissions](https://fx.sh/docs/configure-fx/permissions.md).

## A reply runs out of output tokens

fx never runs a cut-off tool call or finishes a cut turn as complete. It continues inside the same turn based on what arrived:

| What arrived | How fx continues |
| --- | --- |
| Tool calls | Runs complete calls and asks for the rest in smaller steps. |
| Text | Keeps the text, asks to continue, and joins the parts. |
| Neither | Asks for a smaller step, using `low` effort when offered and current effort is higher or default. |

If the catalog's output limit reaches or exceeds the context window, fx requests `65,536` tokens or one-eighth of the window, whichever is smaller. Without an explicit limit, the first cutoff raises the provider default for the rest of the turn while catalog and metadata limits remain.

fx prints notices such as `The reply reached the output limit of 65536 tokens and was cut off. Asking the model to continue from where it stopped.` After three consecutive cutoffs, fx stops with `The reply reached the output limit of 65536 tokens 3 times in a row before it was complete, so fx stopped the turn.` Subagent parents receive `output_limit`. Resend the prompt or ask for smaller steps.

## fx ignores my `AGENTS.md`

Check that `context` isn't set to `false` in `.fx.json` or your user profile, which disables project instructions. Nested `AGENTS.md` files override parent directory instructions, and [additional workspaces](https://fx.sh/docs/configure-fx/additional-workspaces.md) don't contribute project instructions. Files exceeding per-file or combined [context limits](https://fx.sh/docs/configure-fx/context-limits.md) are truncated or omitted.

## A session will not open or resume

Run `fx doctor sessions` to see damage and recovery commands. Copy readable history into a new session without altering the original, or inspect a session without starting a turn:

```bash
fx session recover your-session-id
```

```bash
fx session --id your-session-id --json
```

fx retries provider and network failures automatically; press `esc` twice to stop. After a mid-response exit, fx shows `Interrupted turn · /resume to continue`.

Reopen with `/resume` or `fx -c` to resend. Undelivered prompts return to the composer, and unanswered questions restore their choices. If compaction fails and a chat can't reopen in full, fx loads the newest 20 MiB of turns and keeps the rest on disk.

For noninteractive recovery, run:

```bash
fx ask --resume last "continue"
```

The [sessions guide](https://fx.sh/docs/using-fx/sessions/reference.md#recover-interrupted-work) covers recovery and checkpoints.

## An MCP server is missing

```bash
fx mcp list
```

`fx mcp list` starts no servers. Run `fx mcp show server-name` to connect and view errors, open `/mcp`, or inspect the status line.

| Symptom | Fix |
| --- | --- |
| Waiting for approval (project) | Approve with `/mcp approve server-name`. |
| `idle · command not found` | The stdio command isn't on `PATH` (detected without starting). Install it or fix `command`. |
| Needs login | Run `/mcp login server-name`, or open `/mcp` and press `enter` twice. The row shows the reason (such as `needs login · renewal refused`); `fx mcp show` adds the error and refusal time. |
| Refused login | The status line reads `<name> needs login · login refused · /mcp`, and `fx mcp show` quotes the error (such as `invalid_token: "No authorization provided"`). Re-run `/mcp login server-name`. If fx prints `<name> refused the new login`, nothing is saved; check server setup. |
| `Signed in to <name>, but fx couldn't check the login with it` | Login was saved, but the server returned no reply or a non-auth error. Run `fx mcp show server-name` when reachable. |
| Missing environment variable | Set it before launching fx, or use `${VAR:-default}`. |
| Local server exits immediately | fx passes only `HOME`, `LOGNAME`, `PATH`, `SHELL`, `TERM`, and `USER`. Add others in `env`. |
| Server unsupported | Legacy HTTP+SSE isn't supported; use Streamable HTTP. |
| Server failed | Run `fx mcp show server-name` and verify the command or URL. |
| Skipped entry in `fx mcp list` | Fix the noted issue (such as plain `http` to a public host, or an `Authorization` header in `~/.fx/mcp.json`, which is allowed only in `.mcp.json`). `fx mcp add` refuses these. |
| Misspelled `mcpServers` or `mcp` key | Move entries to the real key and delete the typo; `fx mcp add` and `remove` refuse until fixed. |
| Saved logins unreadable | `fx mcp show` names the file or Keychain item. Fix or delete it if damaged or created by a newer fx; retry if Keychain was slow. |
| Config edit ignored | Run `/mcp list` or send a prompt to reload `mcp.json` or `.mcp.json`. |
| Wrong server for name | Profile entries override same-name project entries. |
| Profile server missing in editor | ACP uses client-supplied and approved project servers unless the client opts in. |

See [MCP](https://fx.sh/docs/capabilities/mcp.md) for setup.

## A skill is missing

Open `/skills` and check that the skill lives in a supported [discovery location](https://fx.sh/docs/capabilities/skills.md#discovery-roots) (your primary project or user directory; additional workspaces don't contribute skills). Verify its `SKILL.md` frontmatter is valid by pressing `ctrl+o` ([Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail)) to list unread or unparsed skills. Symlinked folders must target an allowed [discovery root](https://fx.sh/docs/capabilities/skills.md#discovery-roots).

## An embedded agent cannot load

Run the Node SDK [backend diagnostic](https://fx.sh/docs/lib/node/reference.md#handle-a-missing-backend) to distinguish a missing native addon from Wasm without JSPI. Embedded agents skip your CLI profile, so pass credentials and tools explicitly.

## The terminal renders incorrectly

Disable synchronized updates first:

```bash
FX_SYNC_UPDATES=off fx
```

If rendering is still wrong, capture and replay a recording:

```bash
FX_RECORD=./repro.fxtape fx
```

```bash
fx replay ./repro.fxtape
```

`fx replay` also accepts `--frames`, `--cells`, `--json`, `--golden golden-path`, and `--frames-dir frames-dir`. See [recording a terminal issue](https://fx.sh/docs/using-fx/share-feedback.md#record-a-terminal-issue) to attach tapes.

## Costs are higher than expected

`fx usage` reports provider-side account usage across devices and apps, so recent requests can lag. Auto-mode reviews, subagents, compaction, vision fallback, session titles, cache warming, resent replies, and web search all add requests or cost. See [additional model requests](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#additional-model-requests).

## Diagnostic commands

| Command | Purpose |
| --- | --- |
| `fx status` / `--json` | Provider, model, credential source, and `fx_home`. |
| `fx permissions --json` | Active permission mode and rules. |
| `fx workspace --json` | Accessible directories. |
| `fx models --json` | Available models. |
| `fx config list --show-origin` | Settings values and origins. |
| `/trace` | [Private diagnostic trace](https://fx.sh/docs/using-fx/share-feedback.md#create-a-private-diagnostic-trace). |

## Run fx doctor

`fx doctor` inspects the current folder and changes nothing unless you pass `--fix`.

| Area | Details |
| --- | --- |
| `auth` | Fetches the model list from AI Gateway, Google (Gemini API key), ChatGPT, or Grok with no prompt. Google AI Ultra checks the built-in list instead and can't verify sign-in. Rejected Gemini keys still show the built-in list in `fx models`; run `fx login google --api-key` or check `GEMINI_API_KEY`. Skips custom `providers`. |
| `mcp` | Runs `fx mcp show` per approved server in config order, 1 per CPU (minimum `4`, maximum `16`), starting the next as one ends. Hanging servers hold slots; queued servers that can't start report as not checked. Unapproved project servers never start. |
| `git` | Inside a Git repository, runs `gh repo view` using `GH_HOST` and `GH_REPO` (matching `fx pr --create` and `fx issue --create`). Missing `gh` sign-in suggests `gh auth login`; otherwise run `gh repo view`. |
| `sessions` | Checks each log and verifies referenced files exist, counting any left unchecked. `--deep` checks every saved file's contents with no time limit (slower on large profiles). `--fix` removes orphaned terminal and side folders whose session is gone. Either flag alone checks `sessions`. |

```bash
fx doctor --deep
```

```bash
fx doctor --fix
```

### Deadlines, exit codes, and JSON output

`auth`, `mcp`, `git`, and `sessions` run concurrently under one shared 5-second deadline. Timed-out providers or servers fail on their own line (servers report elapsed time or that they didn't start). Queued MCP checks start only with at least 1 second left. `gh` timeouts warn only, because `gh` is optional.

In a terminal, `stderr` displays live progress and clears it before printing the report. Pressing `ctrl+c` stops `fx doctor` and its child checks, including MCP servers; after `kill -9`, children keep running until their own timeouts.

Text reports open with a 6-line header (`Workspace`, `Model`, `Auth`, `Permissions`, `Step limit`, and `MCP`), followed by area headings in the order of the [area table](https://fx.sh/docs/using-fx/troubleshooting.md) (`Install`, `Config`, `Auth and model`, `MCP servers`, `Sessions`, `Git`, `Skills`, and `Themes`). Marks indicate status: `✓` ok, `!` warning, and `✗` failure (colored unless `NO_COLOR` is set; long lines wrap under their column), followed by totals. Every problem prints a `fix:` line naming the area to re-check (such as `run fx doctor mcp again`). Server names are shell-quoted; names starting with `-` always advise renaming in config because `fx mcp` parses them as flags.

| Code | Meaning |
| --- | --- |
| `0` | No check failed (warnings allowed). |
| `1` | One or more checks failed. |
| `2` | Usage error: no area without `--all`, `--deep`, or `--fix`, unknown area, or unknown flag. Nothing runs; `stderr` prints the area list and typo hints. |

```text
fx doctor: unknown area mpc (did you mean mcp?)
```

Pass `--json` to print the report on `stdout`, including `ok_count`, `warn_count`, `fail_count`, `areas`, `checks` (each with `name`, `area`, `status`, `detail`, and optional `fix`), and `mcp`. Missing or unknown areas exit `2` and emit a JSON error `code` (`DoctorAreaMissing` or `DoctorAreaUnknown`) with the `areas` list (`name`, `summary`, and `reaches`: `local`, `network`, or `servers`) on `stdout`. Unknown flags also exit `2` and emit a JSON error with `code` `InvalidLocalSurfaceArgs` on `stdout`.

Example `fx doctor themes --json` output (exit `0`):

```json
{"kind":"doctor","ok_count":1,"warn_count":0,"fail_count":0,"version":"0.0.21","workspace":"/Users/example/project","model":"google/gemini-4-neon","auth":"missing","auth_refreshable":false,"permission_mode":"auto","agent_step_limit":0,"areas":["themes"],"checks":[{"name":"themes","area":"themes","status":"ok","detail":"every theme file loads"}],"mcp":{"connection_check":"not_checked","servers":[],"configuration_issues":[],"inspection_error":null}}
```

For other issues, [report them](https://fx.sh/docs/using-fx/share-feedback.md) with reproduction steps.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
