---
title: "MCP"
description: "Connect fx to MCP servers, sign in, and use their tools."
canonical_url: https://fx.sh/docs/capabilities/mcp
markdown_url: https://fx.sh/docs/capabilities/mcp.md
latest_stable: v0.0.21
---

# MCP

MCP connects fx to tools and data from other services. Add a server, then describe what you need in your prompt. fx finds relevant tools as it works.

## Add a remote server

Open fx and add the server's name and URL. For example, to connect [Prisma](https://www.prisma.io/docs/ai/tools/mcp-server#fx):

```bash
/mcp add prisma https://mcp.prisma.io/mcp
```

fx saves the server in `~/.fx/mcp.json` and starts it. A URL means a remote server, so there is no transport to choose. If the server asks you to sign in, fx opens your browser right away, as in the [sign-in steps](#sign-in-to-a-remote-server) below. To add a server without signing in, put `--no-login` before its name.

## Connect Slack

Add Slack. fx knows Slack's server address, so you don't need to give one, and it opens your browser to sign in once the server asks for a login:

```bash
/mcp add slack
```

To sign in again later, run `/mcp login slack`. fx signs in with its own Slack app. Approve access in your browser, then return to fx. Your browser comes back to fx at `http://localhost:3118/callback`, the one address fx's Slack app allows, so port 3118 must be free while you sign in. To use your own Slack app instead, set its client ID in the [OAuth options](https://fx.sh/docs/capabilities/mcp/protocol.md#oauth-configuration).

## Add a local stdio server

Local servers run as a process on your machine. Put the command and its arguments after `--`. For example, with Node.js and npm installed, you can try the [MCP Everything test server](https://github.com/modelcontextprotocol/servers/tree/main/src/everything):

```bash
/mcp add local-tools -- npx -y @modelcontextprotocol/server-everything
```

Everything after `--` is passed to the command as written. To set environment variables, add `--env KEY=VALUE` before the name. For other options, see [stdio configuration](https://fx.sh/docs/capabilities/mcp/protocol.md#stdio-configuration-details).

## Sign in to a remote server

### Browser sign-in

fx starts this sign-in when you add a server that asks for one. To sign in later, or again, run:

```bash
/mcp login prisma
```

Replace `prisma` with the name you used when adding the server. fx opens your browser. If it didn't open, select **Open the sign-in page** in the transcript or on the server's screen in `/mcp`. Approve access, and fx finishes signing in while you keep working. fx saves the login once the server accepts it, and renews it when needed. If the server refuses the new login, fx says so, with the server's error, and saves nothing.

On a machine without a browser, such as over SSH, run `fx mcp login --no-browser prisma`. fx prints the address to open on any device, and you paste back the address your browser ends up on.

Use `/mcp logout <name>` to sign out. fx also revokes the login when the server supports it. When the server takes no revocation, or doesn't confirm it, fx says so: the login's tokens may keep working there until they expire. After you log out, the server shows `needs login` again the next time it refuses fx. Servers that need a client ID or a fixed callback port have additional [OAuth options](https://fx.sh/docs/capabilities/mcp/protocol.md#oauth-configuration).

### API tokens

For a server that accepts a bearer token, add `bearer_token_env` to its entry in `~/.fx/mcp.json`:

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

Replace the URL with your server's endpoint. Set `MCP_TOKEN` to the token issued by that service, then start fx from the same terminal:

```sh
export MCP_TOKEN="your-token"
fx
```

For servers that require custom headers, see [HTTP authentication fields](https://fx.sh/docs/capabilities/mcp/protocol.md#http-authentication-fields).

## Manage servers

```bash
/mcp
```

Select a server to see its status and tools, and type to filter them. Its actions, such as **Log in**, **Approve**, or **Remove**, are listed with the command each one runs, its next step first. Servers that need attention come first, and the menu opens on them, so to log in again, run `/mcp` and press Enter twice. Press Esc to go back, or Ctrl+C to close the menu.

Servers start in the background when fx opens, so their tools are ready when you need them. While they work, the status line says nothing about them. It names a server that needs you, such as `linear needs login · /mcp`, with the reason when fx knows it, such as `linear needs login · renewal refused · /mcp`. The hint stays until you fix it. When a login drops while you work, fx says so once in the transcript, with why and `/mcp login linear`, and doesn't open your browser by itself. That holds too for a login that had asked for more access, and for one another fx window dropped: fx finds out when you run `/mcp list`, open the server in `/mcp`, or call one of its tools.

If a server stops working, fx restarts it on its own, waiting longer between tries. After 8 tries in a row it gives up, and the status line shows `linear failed · /mcp`. A server that stays up for a minute starts its count over.

| Command | Description |
| --- | --- |
| `/mcp list` | List servers with the file that defines each one and its status. |
| `/mcp show <name>` | Connect to a server and list its tools. |
| `/mcp remove <name>` | Remove a server and its saved login. |

In a terminal, `fx mcp list --json` prints your servers as JSON for scripts. Each server's `status` is a word such as `ready`, `idle`, or `needs_login`, and `login` is `"saved"` when fx holds a login for it. A usage mistake, such as an unknown flag, prints `{"kind": "mcp_list", "error": ..., "code": ...}` instead and exits 2.

See the [MCP command reference](https://fx.sh/docs/using-fx/slash-commands.md#interactive-mcp-commands) for all commands, or [CLI commands](https://fx.sh/docs/using-fx/cli.md#mcp-management) to manage servers from your terminal.

## Idle and shared servers

A local server that has had no call for 10 minutes stops. The next call starts it again and waits for it to start. While it is stopped, fx still knows its tools, so a search of skills and tools does not start it. Remote servers never stop this way, and `/mcp` shows a stopped server as idle.

fx sessions in one profile share a local server when its configuration resolves the same way: the same name, command, arguments, environment, working directory, and timeouts. A server in `~/.fx/mcp.json` then runs once for every session, and a project server runs once for each repository. One background fx process per profile runs the shared servers, and each fx build has its own, so an upgraded fx never joins one an older fx started. It starts when a session first needs a shared server, and it exits when no fx session is connected. While a session waits for it, `/mcp` shows the servers as `connecting`. A server gets `TERM` from your terminal unless its `env` sets it, so sessions in terminals with a different `TERM` run separate copies, and `fx mcp list` shows the copies for the terminal it runs in.

A shared server that sets no `cwd` starts in your home directory. A project server from `.mcp.json` starts in that repository, and a server an editor provides over ACP starts in the editor's workspace. A server that sets `cwd` starts there. A global server therefore never runs inside one repository's folder.

A shared server stops when the last session that uses it exits, or removes or changes it. When fx exits, your other sessions keep their shared servers. If the background process stops on its own, a call in progress ends and says the tool may have run. Its servers leave `ready` at once, and fx starts the process again by itself, so the ones that were ready come back with no call.

To keep one copy of a server for each fx session, set `"shared": false` in its entry. An ACP client does the same with `_meta.fx.shared` set to false. Remote servers are never shared.

See the [protocol reference](https://fx.sh/docs/capabilities/mcp/protocol.md#sharing-and-idle-stop) for details.

## Servers with fx setup guides

These providers maintain setup instructions for connecting their servers to fx:

| Server | Guide |
| --- | --- |
| AWS | [Getting Started with fx](https://github.com/awslabs/mcp#getting-started-with-fx) |
| Brave Search | [Usage with fx](https://github.com/brave/brave-search-mcp-server#usage-with-fx) |
| Cal.com | [Cal.com MCP server](https://cal.com/docs/mcp-server) |
| Clerk | [Use Clerk's MCP server](https://clerk.com/docs/guides/ai/mcp/clerk-mcp-server#connecting-fx-to-clerks-mcp-server) |
| Exa | [fx by Vercel Labs](https://exa.ai/docs/integrations/fx) |
| Hugging Face | [MCP Server Settings](https://huggingface.co/mcp) |
| Kernel | [fx MCP client setup](https://www.kernel.sh/docs/reference/mcp-server/clients/fx) |
| Knock | [Knock MCP server](https://docs.knock.app/ai/mcp-server#fx) |
| MongoDB | [Get started with the MongoDB MCP Server](https://www.mongodb.com/docs/mcp-server/get-started/?ai-client=fx) |
| Neon | [Connect MCP clients to Neon](https://neon.com/docs/ai/connect-mcp-clients-to-neon) |
| Notion | [Connect to Notion MCP](https://developers.notion.com/guides/mcp/get-started-with-mcp#fx) |
| Plain | [Plain MCP server](https://www.plain.com/docs/agents/mcp-server#fx) |
| Prisma | [Prisma MCP server](https://www.prisma.io/docs/ai/tools/mcp-server#fx) |
| Resend | [Resend MCP server](https://resend.com/docs/mcp-server) |
| Sentry | [Sentry MCP](https://mcp.sentry.dev/?ide=fx) |
| Stagehand | [fx integration](https://docs.stagehand.dev/v4/integrations/fx) |
| Supabase | [Supabase MCP server](https://supabase.com/docs/guides/ai-tools/mcp) |
| Upstash | [Install by agent](https://upstash.com/docs/agent-resources/clients#fx) |

## Profile configuration

Servers added with `/mcp add` are saved in `~/.fx/mcp.json` and available across projects. A name that's already in the file is refused, so remove the old entry first.

`/mcp add` also refuses a server that fx wouldn't load, and says why, such as plain `http` to any host but `localhost`, `127.0.0.1` or `[::1]`, or an `Authorization` header in the profile (`--project` allows it). It refuses to change a profile that holds a misspelled servers key such as `mcp_servers`: the message names the key and the fix. `/mcp remove` refuses the same profile.

Edit this file to set headers and environment variables, or to turn a server off with `"enabled": false`. Changes made with `/mcp` apply right away. A running fx loads changes made any other way, such as your own edit or `fx mcp add` in another terminal, when you send your next prompt or run a `/mcp` command. See the [profile reference](https://fx.sh/docs/capabilities/mcp/protocol.md#profile-fields) for available options.

## Project configuration and trust

To share server configuration with your project, create `.mcp.json` in its root, or run `/mcp add --project`. Define servers under `mcpServers`:

```json
{
  "mcpServers": {
    "prisma": {
      "type": "http",
      "url": "https://mcp.prisma.io/mcp"
    }
  }
}
```

fx doesn't start a project server until you approve it, and the status line names the servers waiting. To approve one:

```bash
/mcp approve prisma
```

fx shows exactly what you're trusting: the command it will run, or the URL it will connect to. Approvals are saved per workspace. A project server you sign in to keeps its login for that project only: it never uses a login from another project or from your own servers. Use `/mcp approve --all` to approve every server in the project, or `/mcp reject <name>` to keep one from starting. For `fx ask`, approve the server first with `fx mcp approve prisma`.

When a project has servers waiting, fx shows `This repo contains .mcp.json – it's ignored until you trust this folder. Run /trust.` once at startup, without blocking. To approve every server in the project's `.mcp.json`, now and when more are added, run:

```bash
/trust
```

`/trust` starts those servers right away, and a server added to `.mcp.json` later starts without asking the next time fx starts. fx saves the choice per workspace as `enableAllProjectMcpServers` in `~/.fx/settings.json`, and a server you rejected with `/mcp reject` stays rejected. To undo it, reject a server with `/mcp reject <name>`, or remove `enableAllProjectMcpServers` from that folder's entry. `/trust` doesn't trust `/`, the folders above your home folder, or the fx profile folder, and it trusts your home folder only for sessions started there.

A server added with `/mcp add --project` waits for approval too, so fx doesn't sign in to it when you add it. If it needs a login, run `/mcp login <name>` after you approve it.

If your profile and project define the same name, the profile entry takes precedence. Project configuration also supports environment variables; see [project configuration details](https://fx.sh/docs/capabilities/mcp/protocol.md#project-configuration-limits).

## How tools reach the model

The agent [finds a server's tools](https://fx.sh/docs/capabilities/tools.md#how-the-agent-finds-skills-and-mcp-tools) when it needs them: fx lists your servers, and the agent opens or searches one for a tool's arguments. A search of one server returns only the tools that match, so a server with many tools never fills the context. MCP calls follow your [permission mode and rules](https://fx.sh/docs/configure-fx/permissions.md).

Each MCP tool gets a name of the form `mcp_<server>_<tool>`, such as `mcp_linear_list_issues`. Use this name in permission rules and with `fx mcp call`. Characters other than letters, digits, `_`, and `-` become `_`, names are cut to 64 characters, and a name that would repeat another gets a suffix such as `_2`.

See the [protocol reference](https://fx.sh/docs/capabilities/mcp/protocol.md#discovery-and-isolation) for discovery and context limits, or [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md#an-mcp-server-is-missing) if a server does not appear.

## Large results in shell commands

When a tool's result is large, such as a long list of Linear issues, a command can run the tool and save the result to a file instead of sending it to the model:

```sh
fx mcp call mcp_linear_list_issues '{"team":"ENG"}' > issues.json
jq '[.issues[] | select(.state == "open")] | length' issues.json
```

Only what the command prints reaches the model. fx tells the model to use `fx mcp call` for large or filtered results.

`fx mcp call` takes the tool's full name, as a search of skills and tools returns it, and its arguments as one JSON object, or `-` to read them from standard input. It prints the tool's structured content as JSON when the tool returns some, and its text otherwise. Structured content that is only a `result` string, as some servers wrap a tool's text, prints as that text.

When standard output goes to a file or a pipe, `fx mcp call` also prints one line on standard error with the result's size and shape: its field names, the length of each list, and the values of short text fields that repeat, such as a status. The model sees that line, so it can filter the file without reading it first. Unique values, such as titles and IDs, never appear in it.

```text
fx mcp call: wrote 18342 bytes of JSON: {issues: [120 × {id, title, statusType: "started"|"completed"}], hasNextPage: boolean}
```

A command can also look up tools. `list` prints every tool of a server, and `search` the tools that best match a query, one per line: the name, a tab, and a description. `help` prints a tool's description and the arguments it takes, with `?` after an optional one.

```sh
fx mcp call list linear
fx mcp call search open issues
fx mcp call help mcp_linear_list_issues
```

These need no permission, like the model's own tool search, and they show only the tools the agent may use.

- It works only in a command that fx's shell tool runs, including one it runs in an interactive terminal (`tty: true`), and until that command ends. From your own terminal it exits `3`.
- A command can keep running after the `run` call that started it returns, for example when the call reaches the `yield_time_ms` the agent asked for, or when you type a message while the agent works. Its calls go on running all the same, and the agent doesn't need to check on the command for them.
- Each call meets the same permission rules, prompt, and automatic review as a direct call of the tool by the agent or subagent that ran the command, with that agent's mode, rules, and approvals at the moment of the call. When a call needs your approval, the command waits for your answer:
  - In the terminal UI, fx asks at once, also when the agent isn't working on a prompt.
  - In an editor, fx asks only while a prompt runs, as editors show permission requests only then. A call that comes between prompts waits up to 2 minutes for your next prompt, and fx asks then. With no prompt in 2 minutes, the call doesn't run and exits `3`. A prompt that ends while a call's request is open takes the request back, and fx asks again in the next prompt.
  - In `fx ask`, fx asks on the terminal when it may ask there, and otherwise the call doesn't run and exits `5`, as a direct call would.
  - A subagent outside the terminal UI asks its parent, as its own calls do, while its run goes on. After that run ends, its command's calls don't run and exit `3`.
- Up to 16 calls run at once in an fx process. More wait their turn, first in first out, and a call that waits 2 minutes for room doesn't run and exits `4`. A call whose MCP server already runs as many calls as it takes waits for room on that server the same way.
- In the terminal UI, a call made while the agent's `run` or `interact` call on the command is still open shows as its own tool row beside the command, the row a direct call of the tool gets.
- A result comes whole, up to 16 MiB. A larger one doesn't come at all: the call exits `7`, nothing is saved, and the message says to ask the tool for less, such as one page.
- It's available on macOS and Linux.

| Exit code | Meaning |
| --- | --- |
| `0` | The tool ran, and standard output has its data. |
| `1` | The call failed, or the connection to fx was lost. |
| `2` | A usage mistake, such as arguments that aren't a JSON object. |
| `3` | No running fx command to reach, the command or the session or run that started it has ended, a call that needs your approval got no prompt to ask in within 2 minutes, the command or session ended while the call waited, or the session runs a different fx version. |
| `4` | The call waited 2 minutes for room: 16 calls already ran in the fx process, or the tool's MCP server already ran as many calls as it takes. The message names the limit. Nothing ran. |
| `5` | Permission wasn't granted. Nothing ran. The message says why and what to change, such as a call too large for the automatic review to see in full. |
| `6` | The tool returned an error, printed on standard error. |
| `7` | The tool ran and returned more than 16 MiB. None of it came, so nothing was saved. |

---

[Browse all fx documentation](https://fx.sh/llms.txt)
