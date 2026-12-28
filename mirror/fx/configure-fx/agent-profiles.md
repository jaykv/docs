---
title: "Agent profiles"
description: "Limit what fx or a subagent can use, and set its model and prompt."
canonical_url: https://fx.sh/docs/configure-fx/agent-profiles
markdown_url: https://fx.sh/docs/configure-fx/agent-profiles.md
latest_stable: v0.0.21
---

# Agent profiles

An agent profile stores a reusable setup for one agent: allowed tools, MCP servers, permission mode, model, reasoning effort, and instructions. Fields set in the profile apply directly, while omitted fields inherit from the agent that started it.

Launch fx in a profile, or start a [subagent](https://fx.sh/docs/capabilities/subagents.md) in one.

## Where profiles live

Each profile is a directory holding `profile.json` and an optional `prompt.md`. Save personal profiles in `~/.fx/agents/name/` to use them across every workspace, or in `.fx/agents/name/` for one project folder.

Personal profiles take precedence over repository profiles with the same name. See the [lookup order and trust rules](https://fx.sh/docs/configure-fx/agent-profiles/reference.md#lookup-order-and-trust) for file limits, symlinks, and repository profile safeguards.

## Create a profile

Save `~/.fx/agents/reviewer/profile.json` to define an agent that reads files without editing them or running commands:

```json
{
  "description": "Reviews changes without editing files",
  "tools": ["read_file", "glob_files", "grep_files"],
  "mcp_servers": [],
  "effort": "high"
}
```

Add optional instructions in `~/.fx/agents/reviewer/prompt.md`:

```markdown
Focus on correctness, edge cases, and missing tests.
```

Prompt fx to start a subagent in that profile:

```text
Have a subagent in the reviewer profile review the parser change.
```

## Run a profile

Start an interactive session in a profile:

```bash
fx --profile reviewer
```

`--profile` works only in interactive sessions; `fx ask` doesn't accept it. Run `/launch reviewer` to open another [instance](https://fx.sh/docs/using-fx/instances.md) alongside your current one, or `fx --resume session-id` to keep the same profile when resuming.

CLI flags such as `--model`, `--effort`, and `--provider` override the profile for that run.

## Built-in profiles

`main` is fx's default profile with every tool, used when `--profile` is omitted and for subagents started without a profile; fx ignores any `main` directory you create.

`agent` copies the agent that starts it. Personal or repository profiles named `agent` replace the built-in one wherever `agent` is requested, while subagents started without a profile always use `main`.

## Subagents

Subagents keep the tools, MCP servers, and permission mode they started with; restart one to pick up edits. `prompt.md` reloads from disk when you resume.

Read the [agent profiles reference](https://fx.sh/docs/configure-fx/agent-profiles/reference.md) for the full `profile.json` schema, instruction modes, permission precedence, and subagent reload rules.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
