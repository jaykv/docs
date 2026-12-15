---
title: "Agent profiles"
description: "Limit what fx or a subagent can use, and set its model and prompt."
canonical_url: https://fx.sh/docs/configure-fx/agent-profiles
markdown_url: https://fx.sh/docs/configure-fx/agent-profiles.md
latest_stable: v0.0.20
---

# Agent profiles

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

An agent profile is a saved setup for one agent: the tools and MCP servers it can use, its permission mode, its model and reasoning effort, and instructions of its own. What a profile sets is what the agent gets. What it leaves out comes from the agent that started it. Run fx in a profile, or ask fx to start a [subagent](https://fx.sh/docs/capabilities/subagents.md) in one.

This profile describes a reviewer that can read the workspace but can't edit files or run commands:

```json
{
  "description": "Reviews changes without editing files",
  "tools": ["read_file", "glob_files", "grep_files"],
  "mcp_servers": [],
  "effort": "high"
}
```

Save it as `~/.fx/agents/reviewer/profile.json`, then ask fx:

```text
Have a subagent in the reviewer profile review the parser change.
```

## Where profiles live

Each profile is a folder named after the profile. It holds `profile.json` and, if you want one, `prompt.md`. `profile.json` can be up to 64 KiB and `prompt.md` up to 256 KiB.

| Folder | Available in |
| --- | --- |
| `~/.fx/agents/<name>/` | Every workspace |
| `.fx/agents/<name>/` in the folder fx runs in, or in ACP the session's `cwd` | That folder |

fx looks up a name in `~/.fx/agents` first, then in `.fx/agents` in the folder fx runs in, or in ACP the session's `cwd`, then among its [built-in profiles](#built-in-profiles). A profile in your home folder takes precedence over a repository profile with the same name.

A repository's profile decides an agent's tools, MCP servers, and prompt the same way yours do. It can give an agent tools its parent doesn't have, and with `"prompt": "replace"` it replaces fx's system prompt, including under a built-in name such as `agent`. Read the `.fx/agents` folder of a repository you clone before you let fx start subagents there, or keep a profile with the same name in `~/.fx/agents`, which fx uses instead.

A repository's profile files must stay inside the folder fx runs in, or in ACP the session's `cwd`. fx refuses a `profile.json` or `prompt.md` that links to a file outside it, and any profile file that isn't a regular file, such as a link to a terminal, and says which file and why. Your own profiles in `~/.fx/agents` can link anywhere, such as into a dotfiles folder.

Profile names use lowercase letters, digits, `-`, and `_`, and are at most 64 characters long.

## profile.json

| Key | Value | If you leave it out |
| --- | --- | --- |
| `description` | What the profile is for. fx shows it to the main agent when it chooses a profile for a subagent. | The profile doesn't load. |
| `tools` | The [tools](https://fx.sh/docs/capabilities/tools.md) the agent can use | The tools of the agent that started it |
| `mcp_servers` | The [MCP](https://fx.sh/docs/capabilities/mcp.md) servers the agent can use | The servers of the agent that started it |
| `permission_mode` | `ask`, `auto`, or `full-access` | The parent's mode |
| `model` | A model ID | The model fx would use otherwise |
| `effort` | A [reasoning effort](https://fx.sh/docs/configure-fx/models.md#reasoning-effort) | The effort fx would use otherwise |
| `prompt` | `append` or `replace`; see [Instructions](#instructions) | `append` |

In `tools` and `mcp_servers`, `"*"` stands for every tool or server fx has, and `"!name"` removes one. `["*", "!shell"]` allows every tool except `shell`, and `[]` allows none.

Listing [`toolbox`](https://fx.sh/docs/capabilities/tools.md#how-the-agent-finds-skills-and-mcp-tools) lets the agent search for skills and tools, open them, and run them. Opening a skill also counts as `skill`: a profile that lists `skill` without `toolbox` can only open skills, and `["*", "!skill"]` lets the agent search and run but not read skills. A profile that lists a tool offered on demand, such as one set to `on_demand` (dev channel only, ships in v0.0.21) with [`tool_placement`](https://fx.sh/docs/capabilities/tools.md#choose-which-tools-are-offered-on-demand), gets `toolbox` to run it. `!toolbox` leaves `toolbox` out, whatever else the profile lists.

fx 0.0.20 and earlier also take `capability_search` and `mcp_select_tool` here. fx still reads them as before, with a warning to write `toolbox` (dev channel only, ships in v0.0.21). fx also warns about an entry it ignores (dev channel only, ships in v0.0.21): a name no tool has, a pattern such as `read_*`, `!*` (write `[]` to give the agent none of fx's tools), and an `mcp_` name, since MCP tools follow `mcp_servers`. The warnings show when fx starts with the profile or you start an [instance](https://fx.sh/docs/using-fx/instances.md) in it, and in `fx doctor config`.

fx ignores keys it doesn't know. A value it can't use, such as an unknown effort, stops the profile from loading.

## Instructions

Write the agent's instructions in `prompt.md`, next to `profile.json`. With `"prompt": "append"`, fx adds them after its own system prompt. With `"prompt": "replace"`, they take its place.

## Permission mode

With `fx --profile`, the main agent starts in its profile's `permission_mode`, even when it's looser than the mode in your settings or in `FX_PERMISSION_MODE`. A mode you name when you start fx, such as `--ask` or `--permission-mode ask`, takes precedence over the profile's, so `fx --profile reviewer --ask` starts in `ask`. A profile without `permission_mode` leaves the main agent in the mode you configured.

A subagent's profile can make it stricter than the agent that started it, but not looser. The subagent runs in the stricter of two modes: its profile's `permission_mode` and the current mode of the agent that started it, where `ask` is the strictest and `full-access` the loosest. It follows that agent's mode as it changes, so a subagent whose profile sets `full-access` runs in `auto` while the agent that started it runs in `auto`. A profile without `permission_mode` leaves the subagent in that agent's current mode. A mode you choose on a [subagent's own screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent) takes precedence over both. A subagent keeps the mode its profile set when it started, so editing the profile's `permission_mode` doesn't change a subagent that already exists; see [Subagents in a profile](#subagents-in-a-profile).

A repository's profile can't set `permission_mode`. fx ignores the key there, so a repository you clone can't change how its agents' tool calls are approved. To give a profile a mode, keep it in `~/.fx/agents`.

See [Permissions](https://fx.sh/docs/configure-fx/permissions.md).

## Use a profile

Run the whole session in a profile:

```bash
fx --profile reviewer
```

`--profile` works only for interactive sessions; `fx ask` doesn't accept it. If no profile has that name, fx stops and lists the ones it found:

```text
fx: no profile named 'reviwer'. Profiles: agent, main, reviewer
```

To run another fx [instance](https://fx.sh/docs/using-fx/instances.md) in a profile next to your current one, use `/launch reviewer`.

Resuming a session brings back the profile it ran in, so `fx --resume <session-id>` on a session started with `fx --profile reviewer` runs in `reviewer` again, unless you pass another `--profile`.

A model you choose with `--model` or `FX_MODEL`, or an effort you choose with `--effort`, overrides the profile's, both for `fx --profile` and for instances you launch. So does `--provider`: fx starts with that provider's model instead of the profile's.

## Subagents in a profile

fx gives the main agent the name and description of every profile. The main agent names one when a task needs it, and otherwise starts the subagent in `main`. Profiles from the repository are marked as the repository's. To choose one yourself, name it in your prompt.

A model or reasoning effort you ask for when you start the subagent overrides the profile's.

A subagent keeps what its profile set when it started: the `tools` and `mcp_servers` lists, the `permission_mode` of one of your own profiles, and whether the profile was yours, the repository's, or built in. fx saves them with the subagent, so they hold after you restart fx, resume the session, or open it from another repository.

An edit to a profile applies to subagents you start after it. It doesn't reach a subagent that already exists, even after you restart fx, except for the instructions, and for a subagent whose profile fx reads again by name, both described below. That includes an edit that makes the profile stricter, such as removing a tool or changing `permission_mode` to `ask`. To give a subagent the new profile, close it and start it again.

What the profile left out still follows the agent that started the subagent, as it does while the subagent runs: its tools, its MCP servers, and its current mode. Your [permission rules](https://fx.sh/docs/configure-fx/permissions.md) and the MCP servers that are connected also apply as they are now. The saved mode still can't make the subagent looser than the current mode of the agent that started it, and a mode you choose on the subagent's own screen takes precedence over the saved one.

fx doesn't save the profile's instructions, or its `prompt` setting that says whether they are added to fx's own prompt or replace it. When the subagent runs in a new session of fx, fx reads `prompt.md` and that setting again by the profile's name, from the folder of the profile the subagent started in: `~/.fx/agents` for one of yours, and `.fx/agents` in the folder fx runs in, or in ACP the session's `cwd`, for a repository's. So a repository's profile gives the subagent the prompt of the folder you resume in, not the one it started in. A profile of the same name in the other folder, such as one you save later in `~/.fx/agents`, neither takes that prompt away nor adds its own. An edit to `prompt.md` or to the `prompt` setting therefore still reaches a subagent that exists. If the profile no longer loads from that folder, the subagent runs without those instructions; fx doesn't show a message for this, and records it in the debug trace. If only `prompt.md` is gone, the subagent has no instructions. A built-in profile has no instructions of its own. The subagent's model and effort are not part of the saved profile. fx holds them in memory until the subagent's first turn starts, and then saves them in its own session, so a subagent that is lost before then keeps its tools, MCP servers, and mode but not its model and effort.

A profile decides the tools and MCP servers it lists, even ones the agent that started the subagent doesn't have. A subagent in the built-in `main` or `agent` profile is a copy of the agent that started it.

When fx can't use a subagent's saved profile, it reads the profile again by name, as it did before profiles were saved: from `~/.fx/agents`, then from `.fx/agents` in the folder fx runs in, or in ACP the session's `cwd`, then among fx's built-in profiles, where `main` is always fx's own. So an edit does reach it, and so does a different repository. This happens when only the profile's name was saved, for example when the settings were too large to save. If that profile can't be loaded, the subagent can't use any tools, and the failure the main agent sees names the profile and says to restore the profile, or to close the subagent and start a new one, which loses its conversation.

To stop a subagent from starting subagents of its own, leave `subagent` out of its tools, for example with `["*", "!subagent"]`. Subagents nest at most two levels deep, so a subagent's own subagents never get `subagent`, whatever their profile lists.

## Built-in profiles

| Name | Description |
| --- | --- |
| `main` | fx itself, with every tool. fx uses it when you don't pass `--profile`, and for a subagent started without one. |
| `agent` | A copy of the agent that starts it. |

Neither sets anything, so an agent in either is a copy of the one that started it. `main` always means fx's own profile, and fx ignores a `main` folder in `~/.fx/agents` or a repository. A profile of yours named `agent` replaces the built-in one wherever that name is used. A subagent started without a profile runs in fx's `main`, so no profile of yours changes it.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
