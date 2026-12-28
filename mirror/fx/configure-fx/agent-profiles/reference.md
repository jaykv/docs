---
title: "Agent profiles reference"
description: "Fields, lookup order, permission precedence, and subagent reload rules for fx agent profiles."
canonical_url: https://fx.sh/docs/configure-fx/agent-profiles/reference
markdown_url: https://fx.sh/docs/configure-fx/agent-profiles/reference.md
latest_stable: v0.0.21
---

# Agent profiles reference

[Agent profiles](https://fx.sh/docs/configure-fx/agent-profiles.md) / Agent profiles reference

Agent profiles accept seven keys, resolve across three lookup tiers, and snapshot tool settings when a subagent starts.

## Lookup order and trust

Each profile directory contains `profile.json` (up to 64 KiB) and an optional `prompt.md` (up to 256 KiB). Profile names use lowercase letters, digits, `-`, and `_`, up to 64 characters.

| Folder | Scope |
| --- | --- |
| `~/.fx/agents/name/` | Every workspace (personal) |
| `.fx/agents/name/` | The project folder only: the directory fx runs in, or the session's `cwd` in ACP |

fx searches `~/.fx/agents` first, then `.fx/agents` in the project folder, then its [built-in profiles](https://fx.sh/docs/configure-fx/agent-profiles.md#built-in-profiles). Personal profiles take precedence over repository profiles with the same name.

### Repository trust and symlinks

Repository profiles control an agent's tools, MCP servers, and prompt the same way personal ones do. They can grant tools the parent lacks, and `"prompt": "replace"` replaces fx's system prompt, including under built-in names such as `agent`. Inspect `.fx/agents` in a cloned repository before allowing subagents there, or shadow a name in `~/.fx/agents`.

Repository profile files must stay inside the project folder. fx rejects a `profile.json` or `prompt.md` symlink pointing outside it, or any non-regular file such as a terminal device, naming the file and reason. Personal profiles in `~/.fx/agents` can symlink anywhere, such as into a dotfiles folder.

Personal profile files (`~/.fx/agents/name/profile.json` and `prompt.md`, including their symlink targets) are [protected control files](https://fx.sh/docs/configure-fx/permissions/reference.md#protected-control-files). File tools require explicit user approval to edit them, even in `full-access` mode, and fx refuses those edits when no person can answer.

## profile.json

| Key | Type | Description | If omitted |
| --- | --- | --- | --- |
| `description` | `string` | What the profile is for. Shown to the main agent when picking a profile for a subagent. | Required; the profile fails to load. |
| `tools` | `string[]` | Allowed [tools](https://fx.sh/docs/capabilities/tools.md). | Parent agent's tools. |
| `mcp_servers` | `string[]` | Allowed [MCP](https://fx.sh/docs/capabilities/mcp.md) servers. | Parent agent's servers. |
| `permission_mode` | `string` | `ask`, `auto`, or `full-access`. | Parent agent's mode. |
| `model` | `string` | Model ID. | Model fx would select otherwise. |
| `effort` | `string` | [Reasoning effort](https://fx.sh/docs/configure-fx/models.md#reasoning-effort). | Effort fx would select otherwise. |
| `prompt` | `string` | `append` or `replace`. See [instructions](#instructions). | `append`. |

In `tools` and `mcp_servers`, `"*"` matches every tool or server fx has, and `"!name"` excludes one. For example, `["*", "!shell"]` allows every tool except `shell`, and `[]` allows none.

Listing [`toolbox`](https://fx.sh/docs/capabilities/tools/reference.md#how-the-agent-finds-skills-and-mcp-tools) lets the agent search, open, and run skills and tools. Opening a skill also counts as `skill`: listing `skill` without `toolbox` lets the agent only open skills, while `["*", "!skill"]` lets it search and run without reading skills. Profiles listing a tool set to `on_demand` with [`tool_placement`](https://fx.sh/docs/capabilities/tools/reference.md#choose-which-tools-are-offered-on-demand) automatically get `toolbox` to invoke it, unless `!toolbox` is listed.

### Warnings and validation

For compatibility with fx 0.0.20 and earlier, `capability_search` and `mcp_select_tool` still load with a warning to use `toolbox`. fx also warns when it ignores an entry: unknown tool names, wildcard patterns such as `read_*`, `!*` (use `[]` for no tools), and `mcp_` names (MCP tools follow `mcp_servers`). Warnings appear when launching fx or an [instance](https://fx.sh/docs/using-fx/instances.md) in the profile, and in `fx doctor config`.

fx ignores unknown keys. Invalid values stop the profile from loading, such as a malformed `effort` (for example, containing spaces or exceeding 64 bytes) or an unknown `permission_mode` or `prompt` value.

## Instructions

Write custom instructions in `prompt.md` next to `profile.json`. With `"prompt": "append"`, fx appends them after its built-in system prompt. With `"prompt": "replace"`, they replace fx's built-in system prompt.

If `prompt.md` is missing or whitespace-only, fx keeps its own system prompt.

## Permission mode

When you run `fx --profile`, the main agent starts in the profile's `permission_mode`, even if it is looser than your settings or `FX_PERMISSION_MODE`. Passing a startup flag such as `--ask` or `--permission-mode ask` overrides the profile, so `fx --profile reviewer --ask` starts in `ask`. Startup permission flags also apply to the resumed session's profile, `--instances`, resumed groups, and `/launch` with no profile, excluding `/launch your-profile`. Omitting `permission_mode` leaves the main agent in your configured mode.

Subagent profiles can only tighten permissions. Each subagent runs in the stricter of its profile's `permission_mode` and its parent's current mode (`ask` is strictest, `full-access` is loosest). It tracks changes to the parent's mode, so a subagent with `full-access` runs in `auto` while its parent is in `auto`. Choosing a mode directly on a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent) overrides both. Omitting `permission_mode` inherits the parent's current mode.

Repository profiles can't set `permission_mode`. fx ignores the key there so a cloned repository can't alter tool approval. Move a profile to `~/.fx/agents` to assign it a permission mode. See [permissions](https://fx.sh/docs/configure-fx/permissions.md) for mode behavior.

## Launching and overrides

`--profile` works only in interactive sessions; `fx ask` doesn't accept it. If the name doesn't match any profile, fx exits and lists the available names:

```text
fx: no profile named 'reviwer'. Profiles: agent, main, reviewer
```

To open another [instance](https://fx.sh/docs/using-fx/instances.md) in a profile alongside your current one, run `/launch reviewer`.

Resuming a session restores its profile, so `fx --resume session-id` keeps `reviewer` unless you pass a different `--profile`. Passing `--model`, `FX_MODEL`, `--effort`, or `--provider` overrides the profile's model or effort for both `fx --profile` and launched instances (with `--provider`, fx selects that provider's model).

## Subagent snapshots and reloading

fx shares every profile's name and description with the main agent, marking repository profiles clearly. The main agent chooses one when a task fits, or defaults to `main`. Name a profile in your prompt to pick it yourself. Specifying a model or effort when starting a subagent overrides the profile's value.

Profiles list the tools and MCP servers the subagent receives, even if the parent doesn't have them. To stop a subagent from spawning its own subagents, exclude `subagent` (such as `["*", "!subagent"]`). Subagents nest at most two levels deep, so second-level subagents never receive `subagent` regardless of their profile.

When a subagent starts, fx snapshots parts of its profile and reloads others later:

| Field | Saved with subagent | When edits take effect |
| --- | --- | --- |
| `tools`, `mcp_servers`, `permission_mode` (personal only), source tier | Yes | New subagents only. |
| `prompt.md` and `prompt` (`append` or `replace`) | No | Next reload in a new fx session. |
| `model` and `effort` | Saved to the subagent's session on its first turn (held in memory before that) | New subagents only; if the subagent is lost before its first turn, neither value is retained. |

Saved `tools`, `mcp_servers`, `permission_mode`, and source tier (personal, repository, or built-in) persist across restarts, resumes, and other repositories. Edits to those fields don't update existing subagents, even stricter edits such as removing a tool or switching to `ask`. Close and restart a subagent to apply them.

Omitted fields keep following the parent agent's current tools, MCP servers, and mode. Current [permission rules](https://fx.sh/docs/configure-fx/permissions.md) and connected MCP servers also apply. The saved mode still can't be looser than the parent's current mode, and a mode set on the subagent's screen overrides both.

### Prompt reloading and fallback

When a resumed subagent runs in a new fx session, fx reloads `prompt.md` and `prompt` by name from the same source tier it started in: `~/.fx/agents` for personal profiles, or `.fx/agents` in the active project folder for repository profiles. Each repository subagent reads the prompt from the folder you resume in, and adding a same-named profile in the other tier doesn't override or remove it.

If that profile no longer loads from its original folder, the subagent runs without custom instructions; fx prints no message and records the event in the debug trace. When `prompt.md` is absent or blank, the subagent falls back to fx's built-in system prompt, even with `"prompt": "replace"`. Built-in profiles have no custom instructions.

If fx can't load a subagent's saved snapshot (for example, only the name was saved because the settings exceeded the save limit), fx resolves the profile by name again using the standard lookup order (`~/.fx/agents`, then `.fx/agents`, then built-in, where `main` stays fx's own). Edits and repository changes then apply. If resolution fails, the subagent gets no tools, and fx tells the main agent to restore the profile or close and restart the subagent, losing its conversation.

## Built-in profile notes

Neither `main` nor `agent` sets any fields, so an agent using either copies the agent that started it. `main` always refers to fx's built-in profile; fx ignores any `main` directory in `~/.fx/agents` or a repository. Personal or repository profiles named `agent` replace the built-in one wherever `agent` is requested, while subagents started without a profile always use `main`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
