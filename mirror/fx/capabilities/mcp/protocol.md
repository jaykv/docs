---
title: "MCP protocol reference"
description: "Transports, protocol coverage, schema handling, and isolation for the fx MCP client."
canonical_url: https://fx.sh/docs/capabilities/mcp/protocol
markdown_url: https://fx.sh/docs/capabilities/mcp/protocol.md
latest_stable: v0.0.21
---

# MCP protocol reference

fx connects to MCP servers over stdio or Streamable HTTP. For setup commands and examples, see [MCP](https://fx.sh/docs/capabilities/mcp.md).

> **Core MCP client scope**
>
> fx is an MCP client for tools. It doesn't implement MCP resources, prompts, completion, sampling, or roots, nor the MCP Tasks, MCP Apps, Skills over MCP, Client Credentials, or Enterprise-Managed Authorization extensions. fx doesn't connect to legacy HTTP+SSE servers, install servers from a registry, or expose itself as an MCP server.

## Protocol compatibility

| Transport | Supported versions |
| --- | --- |
| stdio | `2026-07-28`, `2025-11-25`, `2025-06-18`, `2025-03-26` |
| Streamable HTTP | `2026-07-28`, `2025-11-25`, `2025-06-18`, `2025-03-26` |

fx negotiates each server's version automatically. It tries [MCP `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28) first with `server/discover`. Servers that don't support it receive `initialize` with `2025-11-25` and can negotiate `2025-06-18` or `2025-03-26`.

With `2026-07-28` servers, fx uses stateless requests, `subscriptions/listen`, JSON or SSE responses, and Multiple Round-Trip Requests (MRTR) for user input. Entries with `"type": "sse"` appear as unsupported in `/mcp list`, and servers speaking only `2024-11-05` fail to connect.

## Core protocol coverage

| Feature | Support |
| --- | --- |
| Tools | Discovery with pagination, calls, progress, and cancellation. |
| Updates | Tool list-change notifications, and `subscriptions/listen` on `2026-07-28` servers. |
| Elicitation | Forms and URLs that request user input. |
| Resources, prompts, and completion | Not supported. |
| Sampling and roots | Not supported. fx doesn't advertise them and rejects server requests with an error. |

## Requests for user input

MCP servers can ask you to complete a form or open a URL (called elicitation). Interactive fx displays the form or asks before opening the URL in your browser. fx doesn't fetch those URLs or read browser output.

`fx ask` prompts the same way when stdin, stdout, and stderr are terminals. Passing `--json` or `--quiet` disables prompts, causing elicitation requests to end the call. ACP forwards form and URL requests when the client supports them.

Elicitation payloads can nest up to 32 levels deep (including wrapper fields); fx rejects deeper payloads. On `2026-07-28` servers, forms arrive inside call results, so exceeding the depth limit ends the call with a tool error.

## Tool schemas

Input schemas must be JSON objects with `"type": "object"` using JSON Schema 2020-12 or Draft 7. Servers validate call arguments against their own schemas, and fx forwards returned errors to the model.

| Limit | Maximum | When exceeded |
| --- | --- | --- |
| Input schema | 64 levels, 4,096 nodes, 256 KiB | Tool is omitted from the server's list. |
| Tool listing metadata (`_meta`, `annotations`, `icons`) | 128 levels deep | Tool is omitted from the server's list. |
| Call arguments | 1 MiB JSON object | Rejected before sending. |
| Error detail payload | 8 KiB | Truncated after the server's error message. |
| Tool result depth | 128 levels deep | Call ends with a tool error. |
| Tool result size (direct call) | 8 MiB | Call ends with an error. |
| Inline result sent to model | `min(max_tool_result_bytes, 16 KiB)` | Model receives a head-and-tail preview with an omission marker; saved conversations store the full result for `read_tool_result`. |
| [`fx mcp call`](#large-results-in-shell-commands) result (any format) | 16 MiB | Command exits `7` and writes nothing. |

As with other [tools](https://fx.sh/docs/capabilities/tools.md), saved conversations keep full results up to 8 MiB for `read_tool_result`. Through `fx mcp call`, all result types (text, structured JSON, or fallback JSON) share the 16 MiB limit and stream straight to the calling command.

## Discovery and isolation

The agent [discovers MCP tools on demand](https://fx.sh/docs/capabilities/tools/reference.md#how-the-agent-finds-skills-and-mcp-tools): a menu lists configured servers, search finds matching tools, open retrieves a server's tools or a single schema, and run invokes a tool. [Context limits](https://fx.sh/docs/configure-fx/context-limits.md) bound server instructions, descriptions, search results, and schemas.

| Session | Available servers | Same-name precedence |
| --- | --- | --- |
| Interactive fx and `fx ask` | Profile and approved project servers. | Profile wins. |
| ACP | Client-supplied and approved project servers; profile servers require explicit client opt-in. | Client, profile, project. |
| [Subagent](https://fx.sh/docs/capabilities/subagents.md) | Parent's available servers (rechecked on each call), or the servers listed under `mcp_servers` in its [agent profile](https://fx.sh/docs/configure-fx/agent-profiles/reference.md#profilejson). | Inherited from parent. |

Pending and rejected project servers stay disconnected.

In ACP, tools from client-supplied servers are exposed on every turn without searching unless the client sets `_meta.fx.alwaysLoaded` to `false`. Their schemas share the `mcp_selected_schema_bytes` [context limit](https://fx.sh/docs/configure-fx/context-limits.md); tools past that limit remain searchable.

### Tool alias naming and permission matching

Tools keep the plain name `mcp_<server>_<tool>` (such as `mcp_linear_list_issues`) only when all of these hold: both names use only letters, digits, `_`, and `-`; the full name is at most 64 bytes (measured by byte length, independent of character count); it doesn't end like a hashed alias; it doesn't match a built-in tool; and no other configured server name overlaps with it.

Otherwise, fx replaces disallowed characters with `_` and assigns a deterministic alias in the form `<up to 47 bytes>_<16 lowercase hex SHA-256 digits>` derived from the server and tool identity. Pass the advertised name to `fx mcp call`.

Permission rules handle aliases strictly: `deny` and `ask` rules match the tool's alias, its uncut `mcp_<server>_<tool>` permission name, or an older cut or numbered (`_2`) alias as an exact name. Exact `allow` rules must match the alias, wildcard `allow` rules must match both the alias and the uncut permission name, and older cut or numbered aliases never match `allow`. See [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting/reference.md#an-mcp-server-is-missing) if a server doesn't appear.

## Trust and security

MCP content is untrusted external input and can't grant permissions. Every call follows your [permission rules](https://fx.sh/docs/configure-fx/permissions.md).

| Command | Connects to servers | Behavior |
| --- | --- | --- |
| `fx status` | No | Reads configuration only. |
| `fx mcp list` | No | Reads configuration and queries the running shared-server process for up to 500 ms without starting one. |
| `fx mcp show server-name` | Yes | Connects to the named server and prints its status, version, and tools. |
| `fx doctor` | No | Skips MCP checks unless you specify `mcp` or pass `--all`. |
| `fx doctor mcp` | Approved only | Runs `fx mcp show` per approved server in a separate process; never starts unapproved project servers. |

`fx doctor mcp` checks servers in configuration order, running at most one check per CPU (clamped to between 4 and 16 at once). Hanging servers hold their slots until the 5-second `fx doctor` timeout, leaving queued servers unchecked.

## Stdio configuration details

Specify the executable and arguments as a `command` array, or as a `command` string paired with an `args` array. With `/mcp add` or `fx mcp add`, fx passes everything after `--` verbatim; add `--env KEY=VALUE` before the server name to pass environment variables. Stdio servers communicate using newline-delimited JSON-RPC over stdin and stdout.

Local servers inherit only `HOME`, `LOGNAME`, `PATH`, `SHELL`, `TERM`, and `USER` from fx, keeping credentials such as your AI Gateway key isolated. Pass additional string values in `env` (such as `"GITHUB_TOKEN": "${GITHUB_TOKEN}"`), which overrides inherited variables. fx also accepts `environment` and prefers it when both keys are set.

| Server mode | Default working directory when `cwd` is omitted |
| --- | --- |
| Non-shared (`"shared": false`) | Current fx working directory. |
| Shared profile server (`~/.fx/mcp.json`) | Your home directory. |
| Shared project server (`.mcp.json`) | Repository root. |
| Shared ACP server | Editor workspace directory. |

When `cwd` is set, the server starts in that directory. Using fixed defaults keeps shared profile servers out of individual repository folders.

Each server runs in its own process group. For non-shared servers, fx sends `SIGTERM` on exit without waiting and escalates to `SIGKILL` after 2 seconds (even if fx crashed). Shared servers run under the profile's shared-server process, stay alive for other sessions, and receive `SIGTERM` followed shortly by `SIGKILL` once no session uses them.

## Sharing and idle stop

On launch, fx starts no MCP servers. It loads cached tool names from `~/.fx/mcp-tools/<sha256>.json` (up to 1 MiB and 4,096 names per launch config) so the menu lists them before connecting.

On your first prompt or `/mcp` command, fx starts only servers without in-memory or cached names. Because only names are cached on disk, a search or call after restart still starts an idle server. fx also checks each local stdio executable on disk without spawning it, showing `idle · command not found` when missing.

Local servers stop after 10 minutes with no call and appear as `idle` in `/mcp`. Within the same session, fx keeps the tool list in memory so tool searches don't restart the server; the next call restarts it and waits. HTTP servers never stop for inactivity.

Sessions in one profile share a local server when its resolved name, command, arguments, environment, working directory, and timeouts all match. Because `TERM` is inherited unless overridden in `env`, terminals with different `TERM` values run separate copies, and `fx mcp list` reflects the terminal it runs in.

One background fx process per profile manages shared servers, starting when a session first needs one and exiting once no session remains connected. Each fx build runs its own owner process so upgraded builds never join older ones. While waiting to join, servers show as `connecting`. If a session can't reach the owner process (for example, when the profile path exceeds the local socket length limit), it runs its own copy.

Set `"shared": false` (or `_meta.fx.shared` to `false` in ACP) to keep one copy per session. Remote servers are never shared. Elicitation requests from shared servers route only to the session whose call triggered them; on `2025-*` servers (where requests name no call), fx declines the request whenever multiple sessions have concurrent calls on that server.

Shared servers stop when the last session using them exits, removes them, or changes their config. If the background owner process stops unexpectedly, in-flight calls fail with `"the server went away. The tool may have run."` and servers leave `ready` immediately. Each session restarts the owner immediately, then retries after 1, 2, 4, 8, and 8 seconds to restore previously ready servers; if all attempts fail, the next call starts the server again.

## Profile fields

Define servers under `mcpServers` in `~/.fx/mcp.json`; entries apply across all projects. Legacy files using `mcp` still load; don't include both keys in one file. Server names accept letters, digits, `_`, and `-`.

Servers added with `/mcp add` save to `~/.fx/mcp.json`, and passing `--no-login` before the name skips browser sign-in. Adding a duplicate name fails until you remove the existing entry. `/mcp add` rejects entries fx can't load, such as plain `http` URLs outside `localhost`, `127.0.0.1`, or `[::1]`, or a literal `Authorization` header in a profile (`--project` allows it). Both `/mcp add` and `/mcp remove` refuse to modify a file with a misspelled servers key such as `mcp_servers`. File tools require your approval before editing `~/.fx/mcp.json`, even in `full-access` mode.

```json
{
  "mcpServers": {
    "local-tools": {
      "type": "stdio",
      "command": ["npx", "-y", "@modelcontextprotocol/server-everything"],
      "env": {
        "LOG_LEVEL": "warn"
      }
    },
    "remote-tools": {
      "type": "http",
      "url": "https://mcp.example.com/mcp"
    }
  }
}
```

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `enabled` | boolean | `true` | Set to `false` to keep an entry without starting it. |
| `shared` | boolean | `true` | Set to `false` to keep one copy of a local server per fx session. See [Sharing and idle stop](#sharing-and-idle-stop). |
| `startup_timeout_ms` | integer (ms) | `30000` | Maximum time allowed for the server to start. |
| `operation_timeout_ms` | integer (ms) | `300000` | Maximum wait without a response or progress update before timing out. |

Requests also time out after 10 minutes (or `operation_timeout_ms`, whichever is longer) even while progress updates continue. fx ignores `required` and `restart_limit`, and `/mcp list` flags entries that set them.

### Malformed responses and retries

Unreadable lines (such as invalid UTF-8) never count as responses. If fx can identify the target request (for example, an invalid `jsonrpc` version), that request fails immediately. Otherwise, waiting tool calls and tool lists receive 30 seconds to answer or report progress: all waiting requests on stdio, or only the request sharing that stream on Streamable HTTP.

If neither arrives within 30 seconds, fx ends the call with `"the server's answer was malformed"` and sends a cancellation. On Streamable HTTP, an unreadable JSON body on a 2xx response fails immediately as malformed; error statuses return the HTTP failure.

When a server stops or fails to start, fx retries up to 8 consecutive times, waiting 1 to 30 seconds between attempts. Staying up for 1 minute resets the count. After 8 consecutive failures, fx stops automatic retries and shows `linear failed · /mcp` (using the server name); each new call still gives the server one more try.

## Reload behavior

`/mcp add`, `/mcp remove`, `/mcp approve`, and `/mcp reject` apply immediately and affect only changed servers. Unchanged servers keep their connection, sign-in, and in-flight calls. Removed servers stop, and their in-flight calls fail with a config-change error.

Changed or added non-shared servers start only after their previous process exits. Shared servers stay running for other sessions until the last session using the old config reloads or exits. Browser sign-ins continue unless the reload removes or modifies that server.

External edits to `~/.fx/mcp.json` or `.mcp.json`, CLI changes from another terminal, and approvals in another window reload the same way when you send your next prompt or run `/mcp`. Prompts sent during an active turn keep the current servers until the next turn.

## Server management

In `/mcp`, select a server to view its status and filter its tools. Available actions (**Log in**, **Approve**, **Remove**) list the matching command with the next step first. Servers needing attention appear at the top and start selected, so pressing **Enter** twice after `/mcp` starts sign-in. Press **Esc** to go back, or **Ctrl+C** to close.

Healthy servers stay hidden from the status line. Servers that need action appear there with a reason when available, such as `linear needs login · renewal refused · /mcp`, until resolved. If a login drops mid-session (including when extra scopes are requested or another fx window drops it, detected on `/mcp list`, opening the server in `/mcp`, or calling its tools), fx notifies you once in the transcript with `/mcp login linear` without opening your browser automatically.

| Command | Description |
| --- | --- |
| `/mcp list` | Lists servers, their defining file, and current status. |
| `/mcp show server-name` | Connects to a server and lists its tools. |
| `/mcp remove [--global \| --project] server-name` | Removes a server and its saved login. In `/mcp`, **Remove** targets the selected entry when both profile and project define the same name. |

From a terminal, `fx mcp list --json` prints machine-readable server state, with `status` values such as `ready`, `idle`, or `needs_login` and `login` set to `"saved"` when credentials exist. Invalid arguments print `{"kind": "mcp_list", "error": ..., "code": ...}` and exit `2`. See the [interactive MCP commands](https://fx.sh/docs/using-fx/slash-commands.md#interactive-mcp-commands) and [CLI MCP commands](https://fx.sh/docs/using-fx/cli.md#mcp-management) for the full command lists.

## HTTP authentication fields

Set `"type": "http"` with a `url`. fx also accepts `"streamable-http"` as an alias for `"http"`.

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `headers` | object | None | Static header names and string values. |
| `header_env` | object | None | Maps header names to environment variables holding their values. |
| `bearer_token_env` | string | None | Environment variable holding the bearer token. |
| `oauth` | object | None | Browser sign-in configuration. |

fx reads these variables at startup. Missing variables cause `/mcp list` to mark the server as needing them. Variables containing line breaks or other control characters display `can't use $NAME` in `/mcp list`, and fx sends no requests to that server.

Profile entries reject literal `Authorization` headers, and `header_env` can't set `Authorization`. Use `bearer_token_env` for bearer credentials, such as in `~/.fx/mcp.json`:

```json
{
  "mcpServers": {
    "protected": {
      "type": "http",
      "url": "https://mcp.example.com/mcp",
      "bearer_token_env": "MCP_TOKEN"
    }
  }
}
```

Export `MCP_TOKEN` in the same terminal before starting fx:

```sh
export MCP_TOKEN="your-token"
fx
```

## OAuth configuration

fx discovers OAuth endpoints automatically, signs in with `fx mcp login server-name`, and refreshes saved tokens. All `oauth` fields are optional:

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `client_id` | string | None | Registered OAuth client ID. |
| `client_secret_env` | string | None | Environment variable holding the client secret. Requires `client_id`. |
| `client_metadata_url` | string | `https://fx.sh/oauth/client-metadata.json` | Client ID Metadata Document URL used when supported and `client_id` is unset. |
| `callback_port` | integer | None | Port (`1` to `65535`) for `http://127.0.0.1:<port>/callback`. Uses an available port when omitted. |
| `resource` | string | None | Protected resource identifier to request tokens for, such as adding a trailing slash. |
| `scopes` | string[] | None | OAuth scopes to request in place of the server's defaults. Scopes requested when rejecting a token still take precedence. |

fx identifies itself to the authorization server in this order:

1. Your configured `client_id`.
2. Client ID Metadata Document (using `client_metadata_url` or fx's default) when the authorization server supports it; servers restricting clients to an allowlist must include that URL.
3. Dynamic Client Registration.

fx starts browser sign-in automatically when you add a server that requires it; to sign in later, run `/mcp login server-name`. If your browser doesn't open, select **Open the sign-in page** in the transcript or on the server's screen in `/mcp`. Approve access to let fx finish signing in while you keep working. fx saves tokens once the server accepts them and renews them as needed; if the server rejects a login, fx reports the error and saves nothing.

On a headless machine such as SSH, run `fx mcp login --no-browser server-name`. Open the printed URL on another device, then paste the final callback URL back into your terminal. Run `/mcp logout server-name` to sign out. fx revokes the login when the server supports revocation; otherwise fx warns you that existing tokens may keep working until they expire.

When a token refresh is rejected, the server switches to `needs login · renewal refused`. `fx mcp show` and its JSON `error` field display the server's error code and local timestamp, persisted without tokens alongside your saved logins. Temporary refresh errors keep the saved login.

When multiple fx windows share a server, one window refreshes at a time and the others adopt the saved login. If fx can't persist a new login, it warns you; the login works for the current window and expires after restart.

Slack (`fx mcp add slack` or `/mcp add slack`) uses fx's built-in Slack app unless you set `client_id`, returning to `http://localhost:3118/callback` (port 3118 must be free while you sign in) and requesting the app's scopes. Run `/mcp login slack` to sign in again later. Slack renews the login without a client secret while fx uses it; after 30 days without renewal, sign in again.

On macOS, credentials use Keychain, falling back to `~/.fx/mcp-credentials/credentials-v3.json` when no default Keychain exists. Other platforms use the file directly. Set `FX_DISABLE_KEYCHAIN=1` to force file storage. ACP sessions never open browser sign-in; clients can supply an `Authorization` header for their servers.

## Project configuration limits

Project `.mcp.json` files define servers under a top-level `mcpServers` object. Files must be regular files (no symlinks) and at most 1 MiB.

After approval, `${VAR}` and `${VAR:-default}` expand in commands, arguments, environment values, and HTTP header values, with a separate 1 MiB limit on expanded values. Missing variables without a default skip that server, and `/mcp list` reports why. `~/.fx/mcp.json` expands variables the same way in interactive fx and `fx ask`; ACP reads profile strings verbatim.

Approvals are saved per workspace and managed with [`/mcp approve` and `/mcp reject`](https://fx.sh/docs/capabilities/mcp.md#project-configuration-and-trust). Unapproved servers stay disconnected and appear in the status line. When a project has pending servers, fx prints `This repo contains .mcp.json – it's ignored until you trust this folder. Run /trust.` once at startup without blocking.

`/mcp approve server-name` displays the exact command or URL before approving. Approvals and sign-ins are saved per workspace, so a project server never reuses a login from another project or your profile. Use `/mcp approve --all` to approve all servers in the project, `/mcp reject server-name` to block one, or `fx mcp approve server-name` before running `fx ask`.

`/trust` starts pending servers right away and saves `enableAllProjectMcpServers` for that workspace in `~/.fx/settings.json`; previously rejected servers stay rejected. To undo it, reject a server with `/mcp reject server-name` or remove `enableAllProjectMcpServers` from that workspace entry. `/trust` never trusts `/`, folders above your home directory, or the fx profile directory, and trusts your home directory only for sessions started there. Servers added with `/mcp add --project` also wait for approval before sign-in; run `/mcp login server-name` after approving.

## Large results in shell commands

When a tool returns a large payload, a shell command can call it directly and redirect output to a file so only what the command prints reaches the model. fx instructs the model to use `fx mcp call` for large or filtered results:

```sh
fx mcp call mcp_linear_list_issues '{"team":"ENG"}' > issues.json
jq '[.issues[] | select(.state == "open")] | length' issues.json
```

Pass the tool's advertised name and a JSON object of arguments (or `-` to read arguments from stdin). fx prints structured content as JSON when returned, or plain text otherwise; structured content containing only a `result` string prints as that text.

When stdout is redirected to a file or pipe, `fx mcp call` writes one summary line to stderr with the payload's byte size, field names, list lengths, and repeated short string values (omitting unique values such as titles and IDs):

```text
fx mcp call: wrote 18342 bytes of JSON: {issues: [120 × {id, title, statusType: "started"|"completed"}], hasNextPage: boolean}
```

Commands can also inspect the tools available to the agent without triggering a permission prompt:

```sh
fx mcp call list linear
fx mcp call search open issues
fx mcp call help mcp_linear_list_issues
```

`list` and `search` print tab-separated names and descriptions, and `help` prints a tool's description and arguments (marking optional ones with `?`).

### Runtime rules and exit codes

`fx mcp call` works on macOS and Linux inside commands started by fx's `shell` tool (including `tty: true`) until the command ends. Commands that keep running after `run` returns (for example, after `yield_time_ms` or while you steer the agent) can keep calling tools without polling. In the terminal UI, calls made while `run` or `interact` is open render as their own tool rows beside the command.

Up to 16 calls run concurrently per fx process; extra calls wait FIFO, and calls also queue when a target MCP server hits its own concurrency limit. Every result arrives whole up to 16 MiB.

Each call uses the active permission rules, prompt, and automatic review of the agent or subagent that launched the command:

| Environment | When approval is required |
| --- | --- |
| Terminal UI | Prompts immediately, even while idle between turns. |
| Editor (ACP) | Prompts only during an active turn. Calls between turns wait up to 2 minutes for the next turn; ending a turn withdraws an open prompt and retries on the next turn. |
| `fx ask` | Prompts on the terminal when interactive; otherwise refuses the call. |
| Subagent (outside terminal UI) | Asks its parent while the subagent's run is active; refuses calls after the run ends. |

| Exit code | Meaning |
| --- | --- |
| `0` | Tool succeeded; stdout holds its output. |
| `1` | Call failed, or connection to fx was lost. |
| `2` | Invalid usage, such as arguments that aren't a JSON object. |
| `3` | Called outside an fx shell command, the command/session/run ended, an editor approval timed out after 2 minutes with no prompt, or the session runs a different fx version. |
| `4` | Waited 2 minutes for a slot (16 concurrent calls in fx, or the server's own limit). Nothing ran. |
| `5` | Permission denied (or `fx ask` couldn't prompt). Nothing ran. The message states why, such as a payload too large for automatic review. |
| `6` | Tool returned an error, printed to stderr. |
| `7` | Tool returned more than 16 MiB. Nothing was written or saved. |

---

[Browse all fx documentation](https://fx.sh/llms.txt)
