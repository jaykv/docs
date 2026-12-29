---
title: "Tools reference"
description: "Tool placement, toolbox discovery limits, file size caps, background shell behavior, and output limits for fx."
canonical_url: https://fx.sh/docs/capabilities/tools/reference
markdown_url: https://fx.sh/docs/capabilities/tools/reference.md
latest_stable: v0.0.21
---

# Tools reference

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

[Tools](https://fx.sh/docs/capabilities/tools.md) / Tools reference

Built-in tool availability, size caps, `toolbox` discovery, background `shell` waits, and output budgets in fx follow these rules.

## File and image tool limits

`glob_files` matches file paths with glob patterns, and `grep_files` searches for literal text. Models with image input inspect attached images directly; for custom connections without native image input, configure `vision_model` in `~/.fx/settings.json` as described in the [vision reference](https://fx.sh/docs/capabilities/vision/reference.md#how-vision-works).

`write_file` and `edit_file` support existing and resulting files up to 16 MiB (32 MiB combined old and new). `write_file` rejects `content` over 4 MiB, and `edit_file` rejects `old_string` or `new_string` over 4 MiB. When a call exceeds those limits, the tool returns an error so the agent can fall back to a shell command.

Calling `read_file` with `for_edit=true` returns an `edit_range` handle that `edit_file` accepts to restrict a replacement to those lines. Saved sessions keep each edit's diff for `ctrl+o`, showing a notice when rows exceed the saved-text limit.

## How the agent finds skills and MCP tools

fx sends the same tool list with every request in a conversation so the model provider can reuse the cached start of the prompt. Skills, MCP tools, and on-demand built-in tools are kept out of the top-level tool list. `toolbox` lists them in a compact menu: each skill with a short description, each MCP server by name, and each on-demand built-in tool. By default, `install_skill` is offered on demand the same way.

| Action | Behavior and limits |
| --- | --- |
| `open` | Opens a skill, an MCP server, or a tool. Skills return their instructions, and tools return their definitions. Servers with up to 10 tools return each tool and its arguments when they fit in 8 KiB; otherwise the server returns tool names and summaries so the agent can search for what it needs. When a name appears under more than one heading (such as a skill and a server both named `kit`), `kind` chooses which one to open. |
| `run` | Runs a tool by its exact name, with its arguments. |
| `search` | Searches skills and tools by what they do, returning each tool with its arguments so the agent can run it next. Passing `server` scopes the search to one MCP server (or lists its tools when the query is empty) so large servers don't fill the context. `limit` returns up to 20 matches (5 by default), and `cursor` fetches the next page of a server's tools. |

The conversation prints each step in plain words. While running, a search shows as `Searching skills and tools for review` (or `Searching fixture's tools for echo` for one server), an open as `Opening demo-review`, and a run as the tool itself, such as `Reading notes.md`. Once finished, fx groups completed steps under a summary line such as `Opened a skill, searched skills and tools, read a file`, keeping `Searched skills and tools for review`, `Opened demo-review`, and `Read notes.md`.

Running a tool through `toolbox` follows the same [permission checks](https://fx.sh/docs/configure-fx/permissions.md) as calling it directly, and opening a skill follows your rules for `skill`. Searching skills and tools or opening an MCP server or tool requires no rule; see [persistent rules](https://fx.sh/docs/configure-fx/permissions.md#persistent-rules) for rules using older names. If you deny `toolbox`, the agent can't use anything it offers, including skills and MCP tools.

[Agent profiles](https://fx.sh/docs/configure-fx/agent-profiles.md) follow the same contract. Profiles listing `toolbox` or `*` can search, open, and run; profiles listing `skill` can only open skills; profiles listing an on-demand tool gain `toolbox` to run it.

The menu stays unchanged for the rest of the conversation while fx runs. Resuming a conversation rebuilds the menu, which changes only if skills, MCP servers, or tool placement changed. When a skill or MCP server is added or removed, fx posts a note showing what the menu now holds. If the menu exceeds its [context limit](https://fx.sh/docs/configure-fx/context-limits.md), fx shortens descriptions and then drops entries, though `search` still finds the rest.

### Choose which tools are offered on demand

By default, `install_skill` is offered on demand and the remaining available built-in tools are sent with every request. `web_search` is available on AI Gateway, and `vision` is attached only when images are waiting for a model without native image input. Use `tool_placement` in `~/.fx/settings.json` to set a tool to `always` (sent with every request) or `on_demand` (kept in the menu until needed):

```json
{
  "tool_placement": {
    "web_search": "on_demand",
    "install_skill": "always"
  }
}
```

Tools you omit keep their default. You can move these 12 tools: `glob_files`, `grep_files`, `read_file`, `write_file`, `edit_file`, `web_fetch`, `web_search`, `shell`, `install_skill`, `subagent`, `ask_user_question`, and `read_tool_result`. [Workspace entries](https://fx.sh/docs/configure-fx/configuration/reference.md#workspace-entries) can set `tool_placement` for one project, while `.fx.json` cannot.

fx 0.0.20 and earlier wrote these values as `direct` and `toolbox`. fx still accepts those names: settings files continue to work with a note naming the newer value, and command-line flags work with a warning until fx 0.0.24. `fx config set` writes the word you supply so shared files remain readable on older fx releases.

Change one tool from the command line:

```bash
fx config set tool_placement.web_search on_demand
```

Run `fx config unset tool_placement.web_search` to restore the default, or `fx config get --show-origin tool_placement.web_search` to see how a tool is offered and which setting chose it. To override placement for a single run without saving it, pass `--tool-placement` before the command once per tool:

```bash
fx --tool-placement web_search=on_demand --tool-placement shell=on_demand
```

fx reads tool placement at startup. Resuming a conversation with a different placement sends a different tool list, so that conversation's next request can't reuse its cached prompt.

## Background commands

fx can keep a development server or file watcher running while continuing other work. Ask it to check output, send input to an interactive program, or stop a command:

```text
Start the development server and keep it running while you update the homepage.
```

The `shell` tool uses `run` to start a command, `interact` to read output or send input, and `stop` to end it. Running commands stay available across prompts in the same conversation.

While a command runs, each result reports how long it has been running and how long it has stayed silent. After 2 minutes without output, the result prompts the agent to check whether the command is still working or has hung, since servers and watchers can stay quiet during normal work. Commands running in a terminal, such as interactive programs, wait for input by design and receive no notice.

Wait calls such as `run` and `interact` wait for the requested `yield_time_ms` (defaulting to `30000` ms for `run` and `5000` ms for `interact`, up to 5 minutes in fx 0.0.21) or until the command exits. The cap is 2 minutes (dev channel only, ships in v0.0.22). Silence doesn't end a wait early, and fx never stops a quiet command on its own; the agent decides whether to wait, inspect, or stop it.

fx loads shell startup files once per process and reuses that environment for later commands. Run `/shell reload` after editing your startup files, which also clears remembered command approvals. The agent can also reload them before a command, such as after installing a tool. Terminals started by `shell` stop when fx exits and aren't recovered on resume.

### Shell environment

fx sets `AI_AGENT=fx` on every agent command and terminal it runs. It also strips any inherited `FX_SESSION_ID`, `FX_AGENT`, `FX_PARENT_SESSION_ID`, and `FX_BIN` variables.

## Large tool results

In saved conversations, fx stores large tool results separately and gives the model a preview and a handle. The agent calls `read_tool_result` to search that output or read a byte range (8 KiB by default, up to 64 KiB per read), including after resuming a conversation. After [context compaction](https://fx.sh/docs/using-fx/context-compaction/reference.md#what-fx-keeps), `read_tool_result` also searches saved turns and tool calls using 1 to 3 search phrases.

[`max_tool_result_bytes`](https://fx.sh/docs/configure-fx/configuration/reference.md#project-configuration) sets the tool output budget in model context. In fx 0.0.21, inline output for `shell` and MCP tools is capped at `min(max_tool_result_bytes, 16 KiB)`. Stored results can exceed this budget.

## Scope and permissions

File and command tools start in the primary workspace. [Additional directories](https://fx.sh/docs/configure-fx/additional-workspaces.md) extend that scope. Tool actions follow your [permission mode and rules](https://fx.sh/docs/configure-fx/permissions.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
