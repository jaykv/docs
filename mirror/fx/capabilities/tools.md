---
title: "Tools"
description: "Built-in tools available to the fx agent."
canonical_url: https://fx.sh/docs/capabilities/tools
markdown_url: https://fx.sh/docs/capabilities/tools.md
latest_stable: v0.0.21
---

# Tools

fx uses tools to read and edit files, run commands, and gather information. Describe what you need in your prompt; fx picks the tools and prints their results in the conversation.

## Built-in tools

| Tools | Description |
| --- | --- |
| `glob_files`, `grep_files`, `read_file` | Find files, search their contents, and read them |
| `write_file`, `edit_file` | Create or update files |
| `shell` | Run commands, including interactive programs and development servers |
| [`web_search`](https://fx.sh/docs/capabilities/web-search.md), `web_fetch` | Search the web (AI Gateway) and read public URLs |
| [`vision`](https://fx.sh/docs/capabilities/vision/reference.md#how-vision-works) | Analyze images for models without image input (AI Gateway, or custom connections with a configured vision model) |
| [`install_skill`](https://fx.sh/docs/capabilities/skills.md) | Install skills |
| [`subagent`](https://fx.sh/docs/capabilities/subagents.md) | Delegate work to another agent |
| [`toolbox`](https://fx.sh/docs/capabilities/tools/reference.md#how-the-agent-finds-skills-and-mcp-tools) | Search for and open skills and MCP tools, and run MCP tools and the built-in tools offered on demand |
| `ask_user_question` | Ask you for input |
| `read_tool_result` | Search or read a stored tool result, or search turns saved by compaction |

## On-demand loading

fx sends the same tool list on every request so your model provider can reuse the cached start of the prompt. Skills, MCP tools, and `install_skill` stay inside a compact `toolbox` menu until needed, and you can move other built-in tools between `always` and `on_demand` with `tool_placement`.

## Output limits

In saved conversations, fx stores large tool results separately and gives the model a preview and a handle that `read_tool_result` can search or read in chunks. Saved sessions keep each edit's diff for `ctrl+o`, and [`max_tool_result_bytes`](https://fx.sh/docs/configure-fx/configuration/reference.md#project-configuration) sets the inline output budget in model context.

## Scope and reference

File and command tools start in the primary workspace, extended by [additional directories](https://fx.sh/docs/configure-fx/additional-workspaces.md), and follow your [permission mode and rules](https://fx.sh/docs/configure-fx/permissions.md). For `tool_placement` options, `toolbox` search limits, file size caps, `shell` background jobs, and inline output caps, read the [tools reference](https://fx.sh/docs/capabilities/tools/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
