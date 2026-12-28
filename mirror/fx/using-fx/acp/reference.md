---
title: "ACP server reference"
description: "Launch flags, JSON-RPC methods, session lifecycle, MCP transport fields, limits, and error codes for fx acp."
canonical_url: https://fx.sh/docs/using-fx/acp/reference
markdown_url: https://fx.sh/docs/using-fx/acp/reference.md
latest_stable: v0.0.21
---

# ACP server reference

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

[ACP server](https://fx.sh/docs/using-fx/acp.md) / ACP server reference

`fx acp` runs fx as an Agent Client Protocol (ACP) v1 server over newline-delimited JSON-RPC 2.0 on stdin and stdout, using your personal settings and project instructions.

## Authentication

[Connect a provider](https://fx.sh/docs/getting-started/authentication.md) first, or enable terminal sign-in for any local provider with `clientCapabilities.auth.terminal: true` (legacy `clientCapabilities._meta["terminal-auth"]: true` also works).

| Launch | `authMethods` `id` and `args` |
| --- | --- |
| Default or other providers | `terminal-login` (`["login"]`) |
| `--provider google` | `google` (`["login","google"]`, when OAuth is configured); `google-api-key` (`["login","google","--api-key"]`) |

When `session/new`, `session/load`, `session/resume`, `session/prompt`, `session/set_config_option`, or `authenticate` returns `-32000`, append the chosen `args` to your launch command in another terminal. After it exits with code 0, retry on the same connection or call `authenticate`. Never send API keys or callback URLs over ACP.

## Launch options

`fx acp` accepts only these arguments. It rejects AI Gateway routing flags (`--provider-order`, `--provider-strict`, `--no-provider-strict`) and `fx ask`-only flags (`--image`, `--system`, `--json`, `--stream-events`, `--quiet`, `--prompt-permissions`, `--timeout`, `--config`, `--no-save`, `--no-color`, `--resume`).

| Argument | Behavior |
| --- | --- |
| `--permission-mode <mode>` | Unsaved process-only startup mode (`ask`, `auto`, `full-access`) for all sessions. Shortcuts: `--ask`, `--auto`, `--full-access`, `--yolo`. |
| `--provider <name>` | Process-only provider (`gateway`, `google`, `codex`, `grok`, or a configured connection); overrides the saved provider. |
| `--model <id>` | Overrides startup and saved model. |
| `--effort <level>` | Starting reasoning effort for new sessions; load and resume keep the saved value. |
| `--fast` / `--no-fast` | Toggle Fast mode when supported for new sessions; load and resume keep the saved value. |
| `--ultrafast` / `--no-ultrafast` | Toggle the higher-priced [Ultrafast tier](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode); overrides `FX_ULTRAFAST` and the saved preference for this process. |
| `--log-file <path>` | Write diagnostics to an absolute or relative path (from server `cwd`). |
| `login` | Positional subcommand run by terminal auth; signs in and exits. |

Place global flags (`--add-dir`, `--no-additional-dirs`, `--context-limit`, and `--tool-placement`) before `acp`.

Run `fx acp` in your project or pass an absolute `cwd` to `session/new`, `session/load`, or `session/resume`. File access, project instructions, skills, profiles, MCP servers, and the model's working directory follow `cwd`. Personal skills and profiles always load from your home folder (see [where profiles live](https://fx.sh/docs/configure-fx/agent-profiles.md#where-profiles-live)).

For `session/load` and `session/resume` on a saved session whose `cwd` is missing or points to a file, fx opens the session in `fx acp`'s own launch directory (ignoring any directory bound by a different session) and sends `<cwd> no longer exists · this session now works in <directory>` as an agent message after history. fx refuses with `-32602` when the launch folder is gone, when `cwd` is unreadable, when the session ID isn't saved, or on `session/new`.

While signed in, unsupported `--effort`, `--fast`, or `--ultrafast` values fail `initialize` with `-32602`; when signed out, checks defer until sign-in. Passing `--provider <name>` without `--model` fails `initialize` with `-32600` if no model is saved for that provider.

## Sessions, models, and permissions

ACP exposes six selectors: `provider`, `model`, `mode`, `effort` (reasoning), `fast` (Fast lane), and `ultrafast` (eligible OpenAI models via AI Gateway). Both `fast` and `ultrafast` take `"true"` or `"false"`, exclude each other, and reset when unsupported.

`provider`, `model`, `effort`, `fast`, and `ultrafast` save per session and restore on load or resume. Provider and model changes leave running subagents untouched, and new subagents inherit them.

Mode saves to `permission_mode` in `~/.fx/settings.json` for later CLI and ACP sessions. Sessions start in the saved mode or `--permission-mode`: [`auto`](https://fx.sh/docs/configure-fx/permissions/reference.md#auto-mode) runs routine work and reviews the rest, [`ask`](https://fx.sh/docs/configure-fx/permissions.md#modes) prompts, and [`full-access`](https://fx.sh/docs/configure-fx/permissions.md#modes) skips persistent rules (including `deny`) except protected control-file edits via file tools.

### Ultrafast per session

Pick an eligible model first. For a process-only launch, pass `["acp","--model","openai/gpt-6-astra","--ultrafast"]`. `FX_ULTRAFAST` and `ultrafast_mode` also apply (flags and environment variables stay process-local). Eligible models expose `configOptions` `id: "ultrafast"`:

```json
{"jsonrpc":"2.0","id":3,"method":"session/set_config_option","params":{"sessionId":"your-session-id","configId":"ultrafast","value":"true"}}
```

Use the string `"false"` to disable before the next prompt. Booleans and other values return `-32602`, and unsupported models fail before completion. Enabled means requested, not confirmed served (see [eligibility and confirmation](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode)).

## Capabilities and methods

Call `initialize` first with `protocolVersion: 1`. You can test `initialize` from a terminal without signing in:

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":1,"clientCapabilities":{"auth":{"terminal":true},"session":{"notices":{}}}}}\n' | fx acp
```

Optional `params._meta.fx.terminal` (default `true`) chooses the terminal system prompt over the embedded prompt.

In `clientCapabilities`, `session.notices` **must** be an object (`{}`). Passing `true` silently disables notices, downgrading them to `agent_message_chunk` and dropping startup notices. `auth.terminal: true` enables terminal auth, and `_meta.fx.configOptionUpdates: true` enables `config_option_update`. `elicitation.form` and `elicitation.url` take any non-`null` value (empty `elicitation: {}` doesn't enable forms, unlike MCP).

`agentCapabilities` returns `loadSession: true`, `promptCapabilities` (`image: true`, `audio: false`, `embeddedContext: true`), `mcpCapabilities` (`http: true`, `sse: false`, `acp: false`), `sessionCapabilities` (`list`, `resume`, `close`, `systemPrompt`), and `_meta.fx` (`steering`, `sessionUsage`, `historyPages`).

### Client-to-server methods

| Method (if busy) | Behavior |
| --- | --- |
| `initialize` (OK) | Returns `protocolVersion: 1`, `agentCapabilities`, `agentInfo`, `authMethods`. |
| `authenticate` (`-32600`) | `{methodId}` returns `{}`. Adopts credentials saved since `initialize`. |
| `session/new` (cancels) | `{cwd, mcpServers, systemPrompt?}`. On v2 storage, stays in memory until the first prompt. |
| `session/load` (cancels) | Exact ID; replays history. Lists undelivered prompts in one notice without sending (see [recover interrupted work](https://fx.sh/docs/using-fx/sessions/reference.md#recover-interrupted-work)). |
| `session/resume` (cancels) | Reconnects without replaying history. |
| `session/close` (cancels) | Closes the active session. |
| `session/list` (`-32600`) | Lists saved sessions across workspaces, or filters by absolute `cwd`. |
| `session/remove` (`-32600`) | WebAssembly host only. |
| `session/prompt` (`-32600`) | Runs one turn (`{stopReason, usage?}`); steering is exempted. |
| `session/cancel` (cancels) | Cancels the active prompt; notification or request (returns `null`). |
| `$/cancel_request` (cancels) | Notification cancelling a prompt by request ID. |
| `session/set_config_option` (`-32600`) | Updates a config option; `configId: "mode"` is allowed mid-turn (takes effect on the next tool step). |
| `session/set_mode` (OK) | Updates the active mode (next tool step). |
| `_fx/session/history` (OK) | `{sessionId, cursor}` returns `{updates, cursor, damaged, continues}`. Pages older history when `session/load` passes `_meta.fx.historyPages: true` (ends with `_meta.fx.historyNewestEnd: true`, returns `_meta.fx.historyCursor`). |
| `_fx/session/usage` (`-32600`) | Google AI Ultra allowance for the active `sessionId`; matches [`fx usage --json`](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#check-your-google-ai-ultra-allowance) when `_meta.fx.sessionUsage` is `true`. |

`session/prompt` returns `stopReason` (`end_turn`, `max_tokens`, `max_turn_requests`, `refusal`, `cancelled`, `yielded`) and optional `usage`: `totalTokens`, `inputTokens`, `outputTokens`, plus optional `cachedReadTokens`, `cachedWriteTokens`, and `thoughtTokens` (renamed in `v0.0.21` from `cacheReadTokens`, `cacheWriteTokens`, and `reasoningTokens`). Omitted when `inputTokens` or `outputTokens` is missing.

### Server-to-client requests

| Method | Kind | Behavior |
| --- | --- | --- |
| `session/request_permission` | Request | Tool approval prompt. **Allow for this session** ends on session close, doesn't restore on load, and applies to subagents. |
| `elicitation/create` | Request | MCP input prompt, or (with non-`null` `elicitation.form` on native hosts) one `ask_user_question` form accepting custom answers. Caps: 15-minute (900,000 ms) timeout, 4,096-byte message, and 1,024-byte title or label. |
| `elicitation/complete` | Notification | Sends `{ elicitationId }` when an accepted URL elicitation finishes. |
| `session/update` | Notification | Streams session updates. |
| `$/cancel_request` | Notification | Cancels pending outbound requests. |

## Concurrency and subagents

One session and one prompt run per connection; wait for the prompt response (including after cancel) before sending another. With [subagents](https://fx.sh/docs/capabilities/subagents.md), `session/prompt` waits until each reports; each report completes its tool call and runs as another turn of that prompt.

| Event | Subagents | Queued items |
| --- | --- | --- |
| `session/cancel` / `$/cancel_request` | Stops waiting for reports; keeps approval-waiting subagent. | Cancels pending permission and elicitation requests. |
| Reload or resume, same `cwd` | Working subagents continue; approval-waiting subagent stops (interrupted report). Cancels pending client requests. | Pre-load and later reports and messages stay queued; each runs once, in order, as its own turn after the next prompt's turn. |
| Reload or resume, new `cwd` | Reopens the session (treating it as a reopen, never a switch) and stops subagents. | Owed reports and sent messages reach the session once. |
| Switch session / `session/close` | Stops subagents (cancelled, no report to the next session; records stay in the old session as cancelled). | Unread finished reports repost on reload (run after the next prompt's turn); unread messages drop. |

### Shutdown signals and recovery

When standalone `fx acp` receives `SIGTERM`, `SIGHUP`, `SIGINT`, or `stdin` EOF while a prompt runs, fx saves the turn cleanly and exits with status `0` on EOF or exits by the signal otherwise. If the client cancelled the prompt with `session/cancel` first, that prompt stays cancelled.

To continue an interrupted turn after restarting `fx acp`, call `session/load` and send `session/prompt` with `prompt: []` and `_meta.fx.continueRecovery: true`.

## Prompts, commands, and updates

`session/prompt` accepts text, embedded resources, and inline images (model support or [vision fallback](https://fx.sh/docs/capabilities/vision/reference.md#how-vision-works); saved for replay, and unsupported images return `-32602`). Audio and `resource_link` are skipped.

### Steering and instructions

Steering requires `agentCapabilities._meta.fx.steering: true`. Send a text-only `session/prompt` with `_meta.fx.steer: true` (up to 64 KiB; queue limit is 64 messages or 1 MiB, returning `-32600` when full and `-32602` for empty or non-text input). fx applies it at the next safe boundary and resolves it with the turn as `_meta.fx.steering: "absorbed"` or `"dropped"` (cancelled). If a steering prompt is already queued when the turn ends on its own, fx returns `-32600`. One arriving after steering input closes while the turn finishes starts as the next turn.

Pass `systemPrompt` text blocks on `session/new` (or `_meta.fx.systemPrompt`; never both), up to 64 KiB combined. Optional `systemPromptMode` allows `"append"` only; it appends after fx's prompt and restores with the session.

### Compact context

Native sessions advertise `compact` and `rename` in `available_commands_update` (after `session/new`, before `session/load` or `session/resume`) and `fx status --json` `commands`. Embedded `libfx` and WebAssembly hosts advertise none and run `/rename` as a normal prompt.

Send only `/compact` to [compact](https://fx.sh/docs/using-fx/context-compaction.md) right away. In `v0.0.21`, fx writes its own summary on every model, even those using provider compaction in the terminal app. It isn't saved as a turn and returns `stopReason: "end_turn"` plus `usage` if summarized. On OpenAI or Anthropic models, fx sends a notice or text warning that saved thinking may be dropped.

Extra text, another block, or `_meta.fx` `freshOutput`, `rerun`, or `continueRecovery: true` runs `/compact` or `/rename` as a normal prompt. When there's nothing to compact, fx returns `-32600`; summary failure returns `-32603`; `session/cancel` aborts with history unchanged. Steering during `/compact` returns `-32600`.

`PreCompact` (dev channel only, ships in v0.0.22) and `PostCompact` (dev channel only, ships in v0.0.22) hooks get `trigger: "manual"` and may block with `-32600` (compiled out of stable `v0.0.21`).

### Rename a session

Send only `/rename <title>` for a custom title, or bare or whitespace-only `/rename` to regenerate from newest messages via the session's title model (see [session titles](https://fx.sh/docs/using-fx/sessions.md#session-titles)). fx emits `session_info_update` plus a note (such as `Renamed to "Release checklist".`), and bare `/rename` with no result keeps the title and warns. `/rename` isn't saved as a turn and returns `stopReason: "end_turn"`.

fx strips one matching outer quote pair. Quoted empty titles (`""`), titles over 240 bytes, multi-line text, or non-printable text return `-32602`. Steering during `/rename` returns `-32600`, and `session/cancel` stops the title request.

### Session updates

| `sessionUpdate` | Payload |
| --- | --- |
| `agent_message_chunk` / `user_message_chunk` | Text with stable `messageId` (also replay). Delivered steering and replayed images (`content.type: "image"`) use `user_message_chunk`. |
| `agent_thought_chunk` | Model reasoning text. |
| `tool_call` / `tool_call_update` | Name, kind, pending status, redacted JSON args; then progress, completion, failure. |
| `session_info_update` | `title`, `updatedAt`, optional `_meta.fx.modelResponseRecovery` (`null` clears): `state` (`waiting`, `retrying`, `need_user`, `recovered`, `failed`, `interrupted`), `attempt`, plus optional (omitted when `null`) `cause`, `need`, `message`. |
| `usage_update` | `{used, size}` provider-confirmed context usage when the window is known (excludes allowance). |
| `available_commands_update` | `availableCommands` (`compact`, `rename` on native hosts). |
| `config_option_update` | Updated `configOptions` (opt-in via `configOptionUpdates: true`). |
| `notice` | Context notices (such as [context limit](https://fx.sh/docs/configure-fx/context-limits.md) omissions) and once-per-first-session warning or info startup notes (such as an ignored proxy warning) when `session.notices: {}`. |

Hosts may pass `_meta.fx.hooks` on `session/new`, `session/load`, or `session/resume` for `libfx/hook` observer events.

## MCP servers

Pass `mcpServers` on `session/new`, `session/load`, or `session/resume`. Missing fields, invalid values, or duplicate names return `-32602`.

| Transport | Required fields |
| --- | --- |
| stdio (default) | `name`, absolute `command`, `args` (`string[]`), `env` (`{name,value}[]`) |
| `http` | `name`, `type:"http"`, HTTPS or loopback HTTP `url`, `headers` (unique `{name,value}[]`; pass `Authorization` directly, since no sign-in opens) |
| `sse` / `acp` | `name`, `type` (`url` and `headers` for `sse`; `serverId` for `acp`). Parsed as unsupported; never connected or advertised. |

Servers merge with approved project `.mcp.json`, and the client wins collisions. `~/.fx/mcp.json` requires `_meta.fx.profileMcpServers: true` (see [MCP protocol](https://fx.sh/docs/capabilities/mcp/protocol.md#discovery-and-isolation)).

`_meta.fx.alwaysLoaded` (default `true`) exposes tools every turn within `mcp_selected_schema_bytes`; overflow stays searchable. `_meta.fx.shared` (default `true`) shares across matching configs.

## Protocol limits

Input frames larger than **8 MiB** return `-32600` (`Request frame too large`, `id: null`).

In native `fx acp`, when a decodable non-interlaced inline PNG exceeds `5 MiB` encoded or `8,000 px` per side while staying within `16,384 px` per side and `64` million pixels, fx saves it and sends a baseline JPEG copy (`<= 2,000 px` per side, `<= 3.75 MiB`). Other oversized formats and PNGs fx can't shrink are saved without being sent; the model gets the size and saved path (see [vision](https://fx.sh/docs/capabilities/vision/reference.md#supported-inputs)).

fx strips ANSI escape sequences from tool previews and replayed messages. Send diagnostics to `--log-file` or `FX_TRACE_LOG` so stdout stays clean for JSON-RPC frames.

| Code | Name and common causes |
| --- | --- |
| `-32700` | `parse_error`: malformed JSON. |
| `-32600` | `invalid_request`: frame over 8 MiB, busy session, missing `--provider` model, full steer queue, nothing to compact. |
| `-32601` | `method_not_found`: unknown or host-only method. |
| `-32602` | `invalid_params`: bad `mcpServers`, boolean `fast` or `ultrafast`, unsupported image or flag (signed in), invalid `/rename`. |
| `-32603` | `internal_error`: summary failure; `Session is busy` (may include `data._meta.fx.holderPid`). |
| `-32000` | `authentication_required`: missing or damaged credentials. |
| `-32001` | `crash_loop`: crash-loop guard triggered. |
| `-32800` | `request_cancelled`: cancelled before completion. |

---

[Browse all fx documentation](https://fx.sh/llms.txt)
