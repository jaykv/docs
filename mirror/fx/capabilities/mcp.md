---
title: "MCP"
description: "Connect fx to MCP servers, sign in, and use their tools."
canonical_url: https://fx.sh/docs/capabilities/mcp
markdown_url: https://fx.sh/docs/capabilities/mcp.md
latest_stable: v0.0.21
---

# MCP

Connect remote Streamable HTTP or local stdio MCP servers to give fx external tools and data. Add a server, then describe what you need; fx discovers relevant tools on demand.

## Add and manage servers

Run `/mcp` commands inside a session, or `fx mcp` from a terminal. Passing a URL selects Streamable HTTP automatically, and `fx mcp add slack` uses fx's built-in Slack OAuth app on port 3118 with no URL needed.

```sh
fx mcp add prisma https://mcp.prisma.io/mcp
fx mcp add slack
fx mcp add local-tools -- npx -y @modelcontextprotocol/server-everything
fx mcp login prisma
fx mcp list
```

Place local stdio commands and arguments after `--`, and pass `--no-login` before a server name to skip browser sign-in. Open the interactive menu inside a session to inspect status, filter tools, and run the next action (**Log in**, **Approve**, or **Remove**):

```bash
/mcp
```

## Configuration

Profile servers live in `~/.fx/mcp.json` and apply across all projects, while repository servers live in `.mcp.json` at the project root (or via `/mcp add --project`). When both files define the same name, the profile entry wins.

```json
{
  "mcpServers": {
    "prisma": {
      "type": "http",
      "url": "https://mcp.prisma.io/mcp"
    },
    "local-tools": {
      "type": "stdio",
      "command": ["npx", "-y", "@modelcontextprotocol/server-everything"]
    }
  }
}
```

## Project configuration and trust

fx ignores project servers in `.mcp.json` until you approve them with `/mcp approve server-name` or `/mcp approve --all`, printing `This repo contains .mcp.json – it's ignored until you trust this folder. Run /trust.` once at startup. Run `/trust` to approve all current and future servers in that project's `.mcp.json`; previously rejected servers stay rejected.

## Sign in and large results

fx opens your browser when an added server requires OAuth, or you can run `fx mcp login server-name` (`--no-browser` over SSH) and `/mcp logout server-name` to sign out. For API tokens, set `bearer_token_env` to an exported environment variable name in `~/.fx/mcp.json`.

For large or filtered payloads, shell commands started by fx can run `fx mcp call` and redirect output to a file so only what the command prints reaches the model. See [large results in shell commands](https://fx.sh/docs/capabilities/mcp/protocol.md#large-results-in-shell-commands) for `list`, `search`, `help`, approval timing, and exit codes.

## Servers with fx setup guides

These providers maintain setup instructions for fx:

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

Read the [MCP protocol reference](https://fx.sh/docs/capabilities/mcp/protocol.md) for quiet startup, cached tool names, idle stop, sharing, server management, tool alias naming and permission matching, OAuth and stdio fields, and `fx mcp call` runtime rules. For full command lists, see [interactive MCP commands](https://fx.sh/docs/using-fx/slash-commands.md#interactive-mcp-commands) and [CLI MCP commands](https://fx.sh/docs/using-fx/cli.md#mcp-management).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
