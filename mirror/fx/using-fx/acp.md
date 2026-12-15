---
title: "ACP server"
description: "Run fx from editors and clients that support Agent Client Protocol."
canonical_url: https://fx.sh/docs/using-fx/acp
markdown_url: https://fx.sh/docs/using-fx/acp.md
latest_stable: v0.0.20
---

# ACP server

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

`fx acp` connects fx to editors that support Agent Client Protocol (ACP). The editor sends prompts and displays replies and tool activity; fx runs the agent.

## Configure an ACP client

Configure your client to launch fx with the `acp` argument. Use the executable and arguments fields in its agent settings:

```json
{
  "command": "/absolute/path/to/fx",
  "args": ["acp"]
}
```

Set the server process's working directory to your project. Clients can supply an absolute `cwd` with `session/new`, `session/load`, or `session/resume` to bind that session to another workspace. File access, project instructions, project skills, project agent profiles, and project MCP servers follow that directory, and so does the current directory fx tells the model. Skills and profiles in your home folder come from your home folder, whatever the session's `cwd` is. [Where profiles live](https://fx.sh/docs/configure-fx/agent-profiles.md#where-profiles-live) says which profile fx uses when your home folder and the project both have the name.

`fx acp` accepts these options:

| Option | Description |
| --- | --- |
| `--permission-mode <mode>` | Set the mode new, loaded, and resumed sessions start in: `ask`, `auto`, or `full-access`. Overrides the saved mode for this process without saving it. `--ask`, `--auto`, and `--full-access` are shortcuts, and `--yolo` means `--full-access`. |
| `--provider <name>` | Use `gateway`, `google`, `codex`, `grok`, or a configured connection for this process. |
| `--model <id>` | Set the startup model, overriding the saved model when loading a session. |
| `--effort <level>` | Set the reasoning effort new sessions start with. A loaded or resumed session keeps its saved effort. |
| `--fast` / `--no-fast` | Enable or disable Fast mode for new sessions when the model supports it. A loaded or resumed session keeps its saved setting. |
| `--ultrafast` / `--no-ultrafast` | Request or disable the higher-priced [Ultrafast tier](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode) for this process. Overrides `FX_ULTRAFAST` and saved preferences. |
| `--log-file <path>` | Write ACP diagnostics to an absolute file path. |

These are the same flags `fx ask` takes, except `--provider-order` and `--provider-strict`: ACP sessions don't apply AI Gateway provider routing. If the startup model doesn't support the requested effort, Fast mode, or Ultrafast, the client's `initialize` request fails with error `-32602`.

Global workspace flags such as `--add-dir`, `--no-additional-dirs`, and `--context-limit` must appear before `acp`.

## Authentication and fx settings

[Connect a provider](https://fx.sh/docs/getting-started/authentication.md) before starting the client. ACP uses your fx provider settings and credentials.

For `fx acp --provider google`, clients that set `clientCapabilities.auth.terminal` to `true` can offer terminal sign-in (dev channel only, ships in v0.0.21). Read `authMethods` from `initialize`. If `session/new` returns `-32000`, run the selected terminal method in a separate terminal. Append its `args` to the configured launch command. After it exits successfully, retry `session/new` on the same connection. Don't send the API key or the browser callback URL over ACP.

Project instructions and personal settings also apply when you use fx through an editor. MCP servers follow the [client-specific rules](#mcp-servers) below.

## Supported ACP methods

The client must call `initialize` first. fx responds with ACP protocol version `1` and supports these methods:

| Method | Description |
| --- | --- |
| `initialize` | Negotiate protocol capabilities and initialize the connection. |
| `session/new` | Create and activate a saved session. |
| `session/load` | Load an exact session ID and replay its history. If prompts were accepted but not delivered before fx stopped, fx sends one notice that lists them. fx never sends them by itself. See [Recover interrupted work](https://fx.sh/docs/using-fx/sessions.md#recover-interrupted-work). |
| `session/resume` | Reconnect to a saved session without replaying its history. |
| `session/close` | Close the active session. |
| `session/list` | List saved sessions across workspaces, or filter by an absolute `cwd`. |
| `session/prompt` | Run one turn in the active session. |
| `session/cancel` | Cancel the active prompt. |
| `session/set_config_option` | Change provider, model, mode, supported reasoning effort, Fast mode, or eligible Ultrafast mode. |
| `session/set_mode` | Change the active mode. |

Each connection runs one session and one prompt at a time. Wait for the prompt response, including after cancellation, before sending another prompt. Until then, `session/list`, `session/set_config_option`, and a `session/prompt` that isn't a [steering message](#steering-and-instructions) fail with `-32600`. `session/new`, `session/load`, `session/resume`, and `session/close` cancel the running prompt first. Loading or resuming the session that is already active leaves its subagents working, except one that is waiting for an approval, and a report that arrives afterward runs as a turn after the turn of the next prompt. A subagent that is waiting for an approval when you load the session is stopped: its work ends as interrupted, and its report says so. `session/cancel` does not stop that wait. The load cancels the requests that fx is waiting on from the client, as `session/cancel` does. Reports and messages queued before the load stay queued, and each one runs once, in the order it was posted, as a turn after the turn of the next prompt. A request that names another `cwd` reopens the session instead, and its subagents stop. A `$/cancel_request` notification that names the prompt's request ID cancels it like `session/cancel`.

### Google plan usage

When `agentCapabilities._meta.fx.sessionUsage` is `true`, call `_fx/session/usage` (dev channel only, ships in v0.0.21) with the active Google AI Ultra session's `sessionId` between turns. The response uses the same format as [`fx usage --json`](https://fx.sh/docs/using-fx/usage-and-costs.md#check-your-google-ai-ultra-allowance). The standard `usage_update` notification measures conversation context, not your remaining allowance.

## Sessions, models, and permissions

Clients can select a provider, model, and mode. Models that support reasoning also expose an `effort` selector, and models with a Fast lane expose a `fast` selector. Supported OpenAI models through AI Gateway expose an `ultrafast` selector for the higher-priced inference tier. `fast` and `ultrafast` take the strings `"true"` and `"false"`, and turning one on turns the other off. Switching to a model or provider that doesn't support the current speed turns it off. Provider, model, effort, Fast, and Ultrafast choices are saved with the session and restored on load or resume. A change of provider or model made while a subagent works does not move that subagent: it keeps the provider and model it was created with, and a subagent created after the change uses the new ones.

| ACP mode | Permission mode |
| --- | --- |
| `auto` | [`auto`](https://fx.sh/docs/configure-fx/permissions.md#auto-mode): run routine work and review other actions. |
| `ask` | [`ask`](https://fx.sh/docs/configure-fx/permissions.md#modes): ask for approval. |
| `full-access` | [`full-access`](https://fx.sh/docs/configure-fx/permissions.md#modes): run every action without fx permission checks. |

A mode change applies to the active session and is saved as your permission mode in `~/.fx/settings.json`, so later CLI and ACP sessions start in it. Each new, loaded, or resumed session starts in the saved mode, or in the mode set by `--permission-mode` when the server was launched with it.

**Allow for this session** approvals last until the session closes and are not restored on load. They also apply to the session's subagents.

### Ultrafast per session

Ultrafast is a higher-priced OpenAI tier through AI Gateway. Select an eligible model before opting in. For a process-only launch request, set your client's arguments to `["acp", "--model", "openai/gpt-6-astra", "--ultrafast"]`. `FX_ULTRAFAST` and the profile's `ultrafast_mode` also apply to the server.

For eligible models, the returned `configOptions` include a select option with `id: "ultrafast"`. After `session/new`, use its returned session ID in `session/set_config_option`:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "session/set_config_option",
  "params": {
    "sessionId": "your-session-id",
    "configId": "ultrafast",
    "value": "true"
  }
}
```

Use the string `"false"` to disable it before the next prompt. JSON booleans and other values are rejected with `-32602`. Enabling it for an unsupported model is also rejected before a completion request.

Client changes are saved with the session and restored on load or resume. Launch flags and environment overrides remain process-local and can override that saved preference. An enabled option means the tier was requested, not that Gateway confirmed it was served. See [Ultrafast eligibility and confirmation](https://fx.sh/docs/configure-fx/models.md#eligibility-and-served-tier-confirmation).

## Prompt and MCP support

`session/prompt` accepts text, embedded resources, and inline images. Images use the selected model's image support or the [vision fallback](https://fx.sh/docs/capabilities/vision.md#how-vision-works) and are saved for history replay. Unsupported images return `-32602`. fx skips audio and `resource_link` blocks.

### Steering and instructions

Send a text `session/prompt` with `_meta.fx.steer: true` to guide an active turn without cancelling its current work. Check `agentCapabilities._meta.fx.steering` first. fx applies the message at the next safe model boundary; the steering request completes with the active turn. Steering takes text blocks only, up to 64 KiB. Its response reports `_meta.fx.steering: "absorbed"` when the turn took the message, or `"dropped"` when a cancellation ended the turn first. If the turn ends on its own before taking the message, the request fails with `-32600` so you can send it as a new prompt.

To add session instructions, supply `systemPrompt` as text content blocks with `session/new`. Only append mode is supported; instructions follow fx's own system prompt and are restored with the session. The combined text is limited to 64 KiB. `_meta.fx.systemPrompt` is accepted for clients that cannot send the standard field; do not send both.

### Compact context

fx lists the `compact` and `rename` (dev channel only, ships in v0.0.21) commands in `available_commands_update` when it opens a session: after the `session/new` response, and before the `session/load` and `session/resume` responses. `fx status --json` lists the same commands under `commands`, so a client can check for it before it opens a session. Embedded libfx and WebAssembly hosts list no commands.

Send a `session/prompt` whose only content is the text `/compact` to [compact the conversation](https://fx.sh/docs/using-fx/context-compaction.md) into a fresh context window right away. Unlike the terminal app, fx writes its own summary at once on every model, also on models whose provider writes the compaction in the terminal app. fx doesn't save `/compact` as a turn, and the response has `stopReason: "end_turn"` and, when fx asked the model for a summary, its token usage. On an OpenAI or Anthropic model, fx first says that compaction can drop the model's saved thinking, as a notice for clients that set `session.notices` and as message text for others.

A `/compact` with more text, another content block, or `freshOutput` or `rerun` in `_meta.fx` runs as an ordinary prompt. A `/compact` that finds nothing to compact, or that a `PreCompact` hook blocks, fails with `-32600`, and a summary request that fails ends it with `-32603`. In each case the history stays as it was. `PreCompact` and `PostCompact` hooks get `trigger: "manual"`. `/compact` can't steer a running turn, and a steering message sent while it runs fails with `-32600`. `session/cancel` stops it and leaves the history as it was.

### Rename a session (dev channel only, ships in v0.0.21)

Send a `session/prompt` whose only content is `/rename <title>` to name the session `title`, or `/rename` alone to have fx name it again from its newest messages with the session's title model, as in the [terminal app](https://fx.sh/docs/using-fx/sessions.md#session-titles). fx saves the title as your own, sends a `session_info_update` with it, and adds a short note, such as `Renamed to "Release checklist".`, as a notice for clients that set `session.notices` and as message text for others. fx doesn't save `/rename` as a turn, and the response has `stopReason: "end_turn"`. When `/rename` alone gets no title, the title stays and a warning note says why. A title that is empty, longer than 240 bytes, more than one line, or not printable text fails with `-32602`. `session/cancel` stops the title request. Embedded libfx and WebAssembly hosts run `/rename` as an ordinary prompt.

### Session updates

Clients receive streamed messages, tool activity, permission requests, session titles, retry status, and context usage.

| Update | Content |
| --- | --- |
| Message chunks | `agent_message_chunk` and `user_message_chunk` text with a stable `messageId`, also used during history replay. A delivered steering message appears as a user message chunk. |
| `agent_thought_chunk` | Reasoning text from the model. |
| `tool_call` | Tool name, kind, pending status, and redacted JSON arguments. |
| `tool_call_update` | Tool progress, completion, or failure. |
| `session_info_update` | Session title after a prompt or when loading history. While fx retries a model request, `_meta.fx.modelResponseRecovery` carries its `state`, `attempt`, the `cause` of the last failure fx retried or waited on, and status `message`; `null` clears it. |
| `usage_update` | Provider-confirmed context usage when the context window is known. |
| `available_commands_update` | The slash commands fx runs from a prompt, in `availableCommands`: `compact` and `rename` (dev channel only, ships in v0.0.21) in a native session, and none on embedded libfx and WebAssembly hosts. See [Compact context](#compact-context) and [Rename a session](#rename-a-session). |
| `notice` | Context notices, such as content left out to fit a [context limit](https://fx.sh/docs/configure-fx/context-limits.md), for clients that set `session.notices` in `clientCapabilities`. Other clients receive them as message text. The startup notes that fx shows at launch, such as an ignored proxy warning, come as warning or info notices once, on the first session, and only to clients that set `session.notices`. |

When the agent starts [subagents](https://fx.sh/docs/capabilities/subagents.md), the `session/prompt` response waits until each one reports. A report completes the subagent's tool call and then runs as another turn of the same prompt.

Cancellation also stops pending permission and MCP input requests, and stops waiting for subagent reports.

Switching to another session with `session/new`, `session/load`, or `session/resume`, or closing the active one with `session/close`, stops the work the session's subagents are running. That work ends as cancelled and sends no report, so the next session receives nothing from the one you left. The subagents stay in the session you left, and the session keeps their records. Load it again to find them listed with their last work cancelled. A report that a subagent finished before you switched, and that the session hadn't read, is posted again when you load the session, and runs as a turn after the turn of your next prompt. A message a subagent had sent that the session hadn't read is dropped. Loading the active session again under another `cwd` is not a switch. It stops the subagents, and each report they owe and each message they had sent still reaches the session once.

### MCP servers

Clients can supply stdio and HTTP servers through `mcpServers`. A stdio entry needs an absolute `command` path, and an HTTP entry needs an HTTPS or loopback HTTP `url`. An invalid entry, or two entries with the same name, fails the request with `-32602`. fx does not connect to SSE servers or `type: "acp"` servers, and its `initialize` response does not advertise them. fx combines client entries with approved servers from the project's `.mcp.json`; a client entry wins a same-name project entry.

The model sees a client-supplied server's tools on every turn, without searching for them, unless the client sets `_meta.fx.alwaysLoaded` to `false` on that entry. Those schemas share the `mcp_selected_schema_bytes` [context limit](https://fx.sh/docs/configure-fx/context-limits.md), and tools that don't fit stay available through a search of skills and tools.

ACP sessions do not open sign-in. The client can supply an `Authorization` header for its servers.

Profile servers from `~/.fx/mcp.json` are not inherited unless the client sets `_meta.fx.profileMcpServers: true` when creating, loading, or resuming a session. See [MCP protocol reference](https://fx.sh/docs/capabilities/mcp/protocol.md#discovery-and-isolation) for authentication and isolation details.

## Protocol limits

ACP uses newline-delimited JSON-RPC 2.0 over stdin and stdout. Input messages are limited to 8 MiB; a larger message gets error `-32000`. fx saves an inline image that is too large for the model request, such as one over 5 MiB encoded, but doesn't send it. The model gets the image's size and the saved original's path instead, so it can make a smaller copy.

Stdout carries ACP messages. Send diagnostics to `--log-file` or `FX_TRACE_LOG`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
