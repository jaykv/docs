---
title: "MCP protocol reference"
description: "Transports, protocol coverage, schema handling, and isolation for the fx MCP client."
canonical_url: https://fx.sh/docs/capabilities/mcp/protocol
markdown_url: https://fx.sh/docs/capabilities/mcp/protocol.md
latest_stable: v0.0.20
---

# MCP protocol reference

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

fx connects to MCP servers over stdio or Streamable HTTP. For setup commands and examples, see [MCP](https://fx.sh/docs/capabilities/mcp.md).

> **Core MCP client scope**
>
> fx is an MCP client for tools. It does not currently implement MCP resources, prompts, completion, sampling, or roots, or the MCP Tasks, MCP Apps, Skills over MCP, Client Credentials, or Enterprise-Managed Authorization extensions. fx does not connect to legacy HTTP+SSE servers, install servers from a registry, or expose itself as an MCP server.

## Protocol compatibility

| Transport | Supported versions |
| --- | --- |
| stdio | `2026-07-28`, `2025-11-25`, `2025-06-18`, `2025-03-26` |
| Streamable HTTP | `2026-07-28`, `2025-11-25`, `2025-06-18`, `2025-03-26` |

fx detects each server's version, so there is nothing to configure. It asks for [MCP `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28) first with `server/discover`. A server that doesn't answer it gets `initialize` with `2025-11-25` and may choose `2025-06-18` or `2025-03-26` instead.

With `2026-07-28` servers, fx uses stateless requests and `subscriptions/listen`. It accepts JSON and SSE responses and supports Multiple Round-Trip Requests (MRTR) for user input.

Legacy HTTP+SSE servers (`"type": "sse"`) are not supported, and `/mcp list` shows them as not supported. A server that speaks only `2024-11-05` fails to connect.

## Core protocol coverage

| Feature | Support |
| --- | --- |
| Tools | Discovery with pagination, calls, progress, and cancellation. |
| Updates | Tool list-change notifications, and `subscriptions/listen` with `2026-07-28` servers. |
| Elicitation | Forms and URLs that request user input. |
| Resources, prompts, and completion | Not supported. |
| Sampling and roots | Not supported. fx doesn't offer them, and answers a server's request for either with an error. |

<span id="elicitation-by-surface" />

## Requests for user input

An MCP server can ask you to fill in a form or open a URL; the protocol calls this elicitation. Interactive fx shows the form, or asks before opening the URL in your browser. fx does not fetch these URLs or see what the browser shows.

`fx ask` asks the same way when stdin, stdout, and stderr are terminals. `--json` and `--quiet` turn this off, and then a server's request for input ends that call. ACP forwards form and URL requests to the client when the client supports them.

A request for input can nest at most 32 levels deep, including the levels around the form, and fx refuses a deeper one. With `2026-07-28` servers, a form comes inside a call's result, so a form that nests too deep ends the call with a tool error, as a result deeper than 128 levels does.

## Tool schemas

A tool's input schema must be a JSON object with `"type": "object"`. fx accepts JSON Schema 2020-12 and Draft 7, up to 64 levels deep, 4,096 nodes, and 256 KiB. A tool outside these limits is left out of its server's tools.

The rest of a tool's listing, such as its `_meta`, `annotations`, and `icons`, and a tool's result can each nest at most 128 levels deep. fx leaves a deeper tool out of its server's tools and ends the call with a tool error for a deeper result.

Arguments must be a JSON object of at most 1 MiB. The server validates them against its schema, and fx reports the tool errors it returns. When a server explains a failed call in the details of its error, such as which arguments broke its schema, the model also gets up to 8 KiB of them after the server's message.

A tool's result can be up to 8 MiB. As with other [tools](https://fx.sh/docs/capabilities/tools.md), a large result in a saved conversation is stored whole for `read_tool_result`. Otherwise the model gets its first 64 KiB. Through [`fx mcp call`](https://fx.sh/docs/capabilities/mcp.md#large-results-in-shell-commands), a structured result can be up to 16 MiB, and it goes to the command instead of the model.

## Discovery and isolation

The agent [finds MCP tools when it needs them](https://fx.sh/docs/capabilities/tools.md#how-the-agent-finds-skills-and-mcp-tools): a menu lists each server, a search finds tools, an open returns a server's tools or one tool's schema, and a run calls a tool. MCP tool names include the server name to avoid collisions. [Context limits](https://fx.sh/docs/configure-fx/context-limits.md) bound server instructions, descriptions, search results, and schemas.

| Session | Available servers | Same-name entries |
| --- | --- | --- |
| Interactive fx and `fx ask` | Profile and approved project servers. | Profile wins. |
| ACP | Client-supplied and approved project servers; profile servers only with explicit client opt-in. | Client, then profile, then project. |
| [Subagent](https://fx.sh/docs/capabilities/subagents.md) | The servers its parent can use, checked again at each call, or the servers its [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md#profilejson) lists in `mcp_servers`. | Inherited from the parent. |

Pending and rejected project servers stay disconnected.

In ACP, the tools of a client-supplied server are offered to the model on every turn, without a search, unless the client sets `_meta.fx.alwaysLoaded` to `false` for that server. Their schemas share the `mcp_selected_schema_bytes` [context limit](https://fx.sh/docs/configure-fx/context-limits.md); tools past it stay available through a search of skills and tools.

## Trust and security

MCP content is external input, and it cannot grant permissions. MCP calls follow fx's [permission rules](https://fx.sh/docs/configure-fx/permissions.md).

`fx status` reads configuration without connecting. `fx mcp list` starts no server: it reads configuration and asks the background process that runs your shared servers how they are, for at most 500 ms, and it starts none if none is running. Use `fx mcp show <name>` to connect to a server and see its status, version, and tools. `fx doctor mcp` connects to each approved server the same way, each in its own `fx mcp show` process, and never starts an unapproved project server. `fx doctor` starts no server unless you name `mcp` or add `--all`. The server checks run in the order of your configuration, at most one per CPU at once, at least 4 and at most 16, so servers that hang hold their places until the 5 second limit of `fx doctor`, and servers queued behind them are reported as not checked.

<span id="conformance" />

## Stdio configuration details

Use a `command` array for the executable and arguments. A command string with a separate `args` array is also accepted.

Local servers get only `HOME`, `LOGNAME`, `PATH`, `SHELL`, `TERM`, and `USER` from the fx process environment, as in the MCP SDKs, so your AI Gateway key and other variables stay with fx. Pass anything else a server needs in `env`, such as `"GITHUB_TOKEN": "${GITHUB_TOKEN}"`. Values in `env` override inherited variables and must be strings; `environment` is also accepted and is used when both are present. Servers communicate through newline-delimited JSON-RPC on stdin and stdout.

A stdio server with no `cwd` starts in fx's working directory. A shared server starts in a fixed directory instead: its own `cwd` if it sets one, else your home folder for a profile server, the repository root for a `.mcp.json` server, and the editor's workspace for a server an ACP client provides. This keeps a global server out of any one repository's folder.

Each server runs in its own process group. For a server that is not shared, when fx exits, it sends the group `SIGTERM` without waiting; a server still running 2 seconds later gets `SIGKILL`, even if fx crashed. A shared server runs under the background process that runs your profile's shared servers, so it keeps running for your other sessions when fx exits. It gets `SIGTERM` when no session uses it any more, and `SIGKILL` if it is still running a moment later.

## Sharing and idle stop

A local server that has had no call for 10 minutes stops. fx keeps its tool list, so a search of skills and tools answers from it without starting the server. The next call starts the server again and waits for it to start. `/mcp` shows a stopped server as `idle`. An HTTP server never stops this way.

Sessions in one profile share a local server when its configuration resolves the same way. fx compares the server's name, its command, its arguments, the environment the server gets, the directory it starts in, and its timeouts; a difference in any of them runs another copy. That includes `TERM`, which a server gets from your terminal unless its `env` sets it: sessions in terminals with a different `TERM` run separate copies, and `fx mcp list` shows the copies for the terminal it runs in. One background fx process per profile runs the shared servers. It starts when a session first needs a shared server and exits when no fx session is connected, so a global server runs once for every session and a project server runs once for each repository. Each fx build runs its own, so a session of an upgraded fx never joins one an older fx started. While a session waits for it, the server shows as `connecting`.

To keep one copy of a server for each fx session, set `"shared": false` in its entry. That copy starts as it did before: with no `cwd`, it runs in fx's working directory. An ACP client opts a server out with `_meta.fx.shared` set to false. Remote servers are never shared.

A question from a shared server appears only in the session whose call asked it. For a server that uses the 2025 protocol, a question names no call, so fx declines the question when calls from more than one session are running on that server.

A shared server stops when the last session that uses it exits, or removes or changes it. When fx exits, its shared servers keep running for your other sessions. If the background process stops unexpectedly, each call in progress ends with "the server went away. The tool may have run.", and the session's servers leave `ready` at once. The session starts the process again by itself, at once and then after 1, 2, 4, 8, and 8 seconds, so servers that were ready come back with no call. If every try fails, the next call starts the server again.

When a session cannot reach the background process, such as when the profile folder's path is too long for a local socket, that session runs its own copy of the server.

## Profile fields

Put server entries under `mcpServers` in `~/.fx/mcp.json`. Older files that use the `mcp` key keep loading; don't use both keys in one file. Server names use letters, numbers, `_`, and `-`.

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

| Field | Description | Default |
| --- | --- | --- |
| `enabled` | Set to `false` to keep an entry without starting it. | `true` |
| `shared` | Set to `false` to keep one copy of a local server for each fx session. See [Sharing and idle stop](#sharing-and-idle-stop). | `true` |
| `startup_timeout_ms` | How long the server may take to start. | `30000` |
| `operation_timeout_ms` | How long a request may wait without an answer or a progress update before fx stops waiting and tells the model the server did not answer in time. Raise it for tools that run longer without reporting progress. | `300000` |

A request also ends after 10 minutes, or after `operation_timeout_ms` when that is longer, even while the server reports progress.

A line from a server that fx can't read, such as bytes that aren't UTF-8, doesn't count as an answer. If fx can still tell which request the line answers, for example when only its `jsonrpc` value is wrong, that request ends at once. Otherwise the line names no request. Over stdio, each tool call and tool list still waiting then gets 30 seconds to be answered or to report progress. Over Streamable HTTP, only the tool call or tool list on the stream that carried the event gets those 30 seconds, and other calls keep their own timers.

A call that gets neither an answer nor progress in those 30 seconds ends with a tool error, "the server's answer was malformed", and fx sends the server a cancellation.

Over Streamable HTTP, a JSON body that fx can't read ends its call at once as malformed when the response has a 2xx status. With an error status, the call ends with that HTTP failure instead.

A server that stops or fails to start is started again, up to 8 tries in a row, waiting from 1 to 30 seconds between tries. The count starts over once the server has stayed up for a minute. fx ignores `required` and `restart_limit`, and `/mcp list` notes an entry that sets them so you can remove them.

## Reload behavior

`/mcp add`, `/mcp remove`, `/mcp approve`, and `/mcp reject` take effect right away and touch only the servers they change. A server whose configuration stays the same keeps running, along with its connection, sign-in, and calls in progress. A removed server stops, and a call still running on it ends with an error saying the MCP config changed. An added or changed server that is not shared starts once its earlier process has exited, so only one copy runs at a time. A shared server stops when the last session that uses it removes or changes it, so a session that has not loaded the change yet keeps its copy running. A browser sign-in in progress continues unless the change removes or changes that server.

fx loads a change made outside these commands the same way, touching only the servers it changes. That includes your own edit to `~/.fx/mcp.json` or `.mcp.json`, `fx mcp add` or `fx mcp remove` in another terminal, and an approval made in another fx window. fx checks for it when you send a prompt and when you run a `/mcp` command. A prompt sent while a turn is still running keeps the current servers, and the next prompt after it loads the change.

## HTTP authentication fields

Use `"type": "http"` with a `url`. fx also reads `"streamable-http"` as `http`.

| Field | Description |
| --- | --- |
| `headers` | Static header names and values. |
| `header_env` | Maps header names to environment variables containing their values. |
| `bearer_token_env` | Environment variable containing the bearer token. |
| `oauth` | Browser sign-in configuration. |

fx reads these variables when it starts. If one is missing, `/mcp list` shows the server as needing it. If one holds a line break or another control character, which a header can't carry, `/mcp list` shows `can't use $NAME` and fx sends nothing to that server.

Profile entries reject a literal `Authorization` header, and `header_env` can't set one. Use `bearer_token_env` for that credential.

## OAuth configuration

fx discovers the server's sign-in endpoints, signs in with `fx mcp login <name>`, and refreshes saved tokens.

All `oauth` fields are optional:

| Field | Description |
| --- | --- |
| `client_id` | ID for a registered OAuth client. |
| `client_secret_env` | Environment variable holding the client secret; requires `client_id`. |
| `client_metadata_url` | Client ID Metadata Document URL, used when the server supports it and no `client_id` is set. Defaults to fx's own document, `https://fx.sh/oauth/client-metadata.json` (dev channel only, ships in v0.0.21). |
| `callback_port` | Port for localhost callbacks, from `1` to `65535`. Omit to use an available port. |
| `resource` | The protected resource to request tokens for, when it must be written differently from the server's own, such as with a trailing slash. |
| `scopes` | An array of scopes to ask for instead of the ones the server lists. Scopes the server requests when it rejects a token still take precedence. |

fx picks how it identifies itself to the server's authorization server in this order: your `client_id`, then a Client ID Metadata Document when the authorization server supports them, then Dynamic Client Registration. The metadata document is the one `client_metadata_url` names, or fx's own (dev channel only, ships in v0.0.21), whose URL is its client ID. An authorization server that accepts only clients it approved needs that URL on its list before the sign-in works. Without `scopes`, fx asks for the scopes the server lists or requests. If the server rejects a token refresh, the server needs a new sign-in: its row says `needs login · renewal refused`, and `fx mcp show` and its JSON `error` give the server's error code and the local time it happened. fx keeps that reason across restarts, in a file beside your saved logins that holds no tokens. Temporary refresh failures keep the saved login. When several fx windows use one server, one window refreshes its sign-in at a time and the others use the login it saved. If fx can't save a new login, it says so: the login keeps working in that window, and the server needs a new sign-in after fx restarts.

Slack uses fx's own Slack app unless you set `client_id`. Its sign-in returns to `http://localhost:3118/callback`, and fx asks for the scopes the app has. Slack renews this login without the app's secret while fx uses it; after 30 days without a renewal, sign in again.

On macOS, credentials use Keychain, with the private file `~/.fx/mcp-credentials/credentials-v3.json` as fallback when no default Keychain exists. Other platforms use the file. `FX_DISABLE_KEYCHAIN=1` selects file storage explicitly.

ACP sessions do not open sign-in. The ACP client can supply an `Authorization` header for its servers.

## Project configuration limits

Project `.mcp.json` files use a top-level `mcpServers` object. Servers require approval. Files must be regular files, not symlinks, and cannot exceed 1 MiB.

After approval, `${VAR}` and `${VAR:-default}` expand in commands, arguments, environment values, and HTTP header values. A missing variable without a default skips that server, and `/mcp list` explains why. Expanded values have a separate 1 MiB total limit.

`~/.fx/mcp.json` expands variables the same way in interactive fx and `fx ask`. ACP sessions read profile strings as written.

Project approvals are saved per workspace. Manage them with [`/mcp approve` and `/mcp reject`](https://fx.sh/docs/capabilities/mcp.md#project-configuration-and-trust). Unapproved servers stay disconnected.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
