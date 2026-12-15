---
title: "Tools"
description: "Built-in tools available to the fx agent."
canonical_url: https://fx.sh/docs/capabilities/tools
markdown_url: https://fx.sh/docs/capabilities/tools.md
latest_stable: v0.0.20
---

# Tools

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

fx uses tools to read and edit files, run commands, and gather information. Describe what you need in your prompt; fx chooses the tools and shows their results in the conversation.

<span id="subagent-requests" />
<span id="vision" />

## Built-in tools

| Tools | Description |
| --- | --- |
| `glob_files`, `grep_files`, `read_file` | Find files, search their contents, and read them |
| `write_file`, `edit_file` | Create or update files |
| `shell` | Run commands, including interactive programs and development servers |
| [`web_search`](https://fx.sh/docs/capabilities/web-search.md), `web_fetch` | Search the web (AI Gateway) and read public URLs |
| [`vision`](https://fx.sh/docs/capabilities/vision.md#how-vision-works) | Analyze images for models without image input (AI Gateway) |
| [`install_skill`](https://fx.sh/docs/capabilities/skills.md) | Install skills |
| [`subagent`](https://fx.sh/docs/capabilities/subagents.md) | Delegate work to another agent |
| [`toolbox`](#how-the-agent-finds-skills-and-mcp-tools) | Search for and open skills and MCP tools, and run MCP tools and the built-in tools offered on demand |
| `ask_user_question` | Ask you for input |
| `read_tool_result` | Search or read a stored tool result, or search turns saved by compaction |

Models with image input analyze attached images directly. See [Vision](https://fx.sh/docs/capabilities/vision.md#how-vision-works).

The agent finds and opens skills and MCP tools when it needs them. By default, `install_skill` is offered the same way, on demand.

`glob_files` matches file paths with glob patterns. `grep_files` searches for literal text.

`write_file` and `edit_file` handle files up to 16 MiB. If an edit would exceed that limit, the tool returns an error so the agent can use a shell command instead. Saved sessions retain the edit's diff for Ctrl+O, with a notice when rows exceed the saved-text limit.

<span id="toolbox" />

## How the agent finds skills and MCP tools

fx sends the same tools with every request in a conversation, so the model provider can reuse the cached start of the prompt. Skills, MCP tools, and the built-in tools offered on demand aren't sent as tools of their own. One tool, `toolbox`, lists them in a short menu instead: each skill with a short description, each MCP server by name, and each built-in tool offered on demand. The agent uses it to:

- `open` a skill, an MCP server, or a tool. A skill returns its instructions and a tool its definition. A server with up to 10 tools returns each tool with its arguments when they fit in 8 KiB; otherwise it returns its tools' names and what each does, and the agent searches it for the ones it needs. When a name is under more than one heading, such as a skill and a server that are both called `kit`, `kind` says which one to open.
- `run` a tool by its exact name, with its arguments.
- `search` for skills and tools by what they do. Each tool comes with its arguments, so the agent can run it next. `server` searches one MCP server, so a server with many tools never fills the context, and with an empty search lists that server's tools; `limit` returns up to 20 matches, 5 by default, and `cursor` gets the next page of a server's.

The conversation shows each step in plain words. While a step runs, a search shows as `Searching skills and tools for review`, or `Searching fixture's tools for echo` for one server, an open as `Opening demo-review`, and a run as the tool it runs, such as `Reading notes.md`. When the steps are done, the conversation keeps them as `Searched skills and tools for review`, `Opened demo-review`, and `Read notes.md`, under one line for the group, such as `Opened a skill, searched skills and tools, read a file`.

A run goes through the same [permission checks](https://fx.sh/docs/configure-fx/permissions.md) as a direct call of that tool. Opening a skill follows your rules for `skill`. A search of skills and tools and an open of an MCP server or tool need no rule; see [Permissions](https://fx.sh/docs/configure-fx/permissions.md#persistent-rules) for rules written for their older names. An [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) works the same way: one that lists `toolbox` or `*` can search, open, and run, one that lists `skill` can only open skills, and one that lists a tool offered on demand gets `toolbox` to run it. If you deny `toolbox`, the agent can't use anything it offers, skills and MCP tools included.

The menu stays as fx first sent it for the rest of the conversation, for as long as fx runs. When you resume a conversation, fx builds the menu again. It's the same unless skills, MCP servers, or tool placement changed. When a skill or MCP server is added or removed, fx adds a note to the conversation that names what the menu holds now. If the menu would pass its [context limit](https://fx.sh/docs/configure-fx/context-limits.md), fx shortens its descriptions, then lists fewer entries; a search still finds the rest.

<span id="choose-which-tools-are-in-toolbox" />

### Choose which tools are offered on demand

By default, `install_skill` is offered on demand and the other built-in tools on this page are sent with every request. Use `tool_placement` in `~/.fx/settings.json` to change a tool: `always` (dev channel only, ships in v0.0.21) sends it with every request, and `on_demand` (dev channel only, ships in v0.0.21) leaves it in the menu, for the agent to find when it needs it:

```json
{
  "tool_placement": {
    "web_search": "on_demand",
    "install_skill": "always"
  }
}
```

Tools you don't name keep their default. You can move `glob_files`, `grep_files`, `read_file`, `write_file`, `edit_file`, `web_fetch`, `web_search`, `shell`, `install_skill`, `subagent`, `ask_user_question`, and `read_tool_result`. A [workspace entry](https://fx.sh/docs/configure-fx/configuration.md#workspace-entries) can set `tool_placement` for one project; a project `.fx.json` can't.

fx 0.0.20 and earlier write these values as `direct` and `toolbox`. fx still reads those words (dev channel only, ships in v0.0.21): in a settings file they keep working, with a note that names the newer word, and on the command line they work with a warning until fx 0.0.24. `fx config set` saves the word you type, so a file you share with an older fx stays readable there.

To change one tool from the command line (dev channel only, ships in v0.0.21):

```bash
fx config set tool_placement.web_search on_demand
```

`fx config unset tool_placement.web_search` restores the default, and `fx config get --show-origin tool_placement.web_search` shows how the tool is offered and which setting chose it. To change a tool for one run without saving it, put `--tool-placement` before the command, once for each tool (dev channel only, ships in v0.0.21):

```bash
fx --tool-placement web_search=on_demand --tool-placement shell=on_demand
```

fx reads the placement when it starts. If you resume a conversation with a different placement, fx sends a different tool list, so that conversation's next request can't reuse its cached prompt.

## Background commands

fx can keep a development server or file watcher running while it continues working. Ask it to check the output, send input to an interactive program, or stop a command:

```text
Start the development server and keep it running while you update the homepage.
```

The `shell` tool uses `run` to start a command, `interact` to read output or send input, and `stop` to end it. A running command remains available across prompts in the same conversation.

While a command runs, each result tells the agent how long the command has run and how long it has printed nothing. After 2 minutes with no output, the result asks the agent to check whether the command is still working or has hung, since a server or watcher can stay quiet while it works. A wait on the command, such as an `interact` call, runs for the `yield_time_ms` the agent asked for, up to 5 minutes, or until the command ends. Going quiet doesn't end it early. fx doesn't stop a quiet command; the agent decides whether to keep waiting, check on it, or stop it. A command running in a terminal, such as an interactive program, waits for input by design and gets no notice.

fx loads shell startup files once per process and reuses that configuration for later commands. Use `/shell reload` after changing your startup files; this also clears remembered command approvals. The agent can also reload them before a command, for example after it installs a tool. Terminals launched by the shell tool stop when fx exits and are not recovered on resume.

## Large tool results

In saved conversations, fx stores large tool results separately and gives the model a preview and a handle. The agent uses `read_tool_result` to search that output or read a specific range, including after you resume the conversation. After [context compaction](https://fx.sh/docs/using-fx/context-compaction.md#what-fx-keeps), it also searches the turns and tool calls fx saved.

[`max_tool_result_bytes`](https://fx.sh/docs/configure-fx/configuration.md#project-configuration) sets the tool output budget for model context. Results stored for later reads can exceed this budget.

## Scope and permissions

File and command tools start from the primary workspace. [Additional directories](https://fx.sh/docs/configure-fx/additional-workspaces.md) extend that scope. Tool actions follow your [permission mode and rules](https://fx.sh/docs/configure-fx/permissions.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
