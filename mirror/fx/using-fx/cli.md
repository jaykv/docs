---
title: "CLI commands"
description: "Reference for top-level fx commands and global flags."
canonical_url: https://fx.sh/docs/using-fx/cli
markdown_url: https://fx.sh/docs/using-fx/cli.md
latest_stable: v0.0.21
---

# CLI commands

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Run `fx` to start an interactive session, or `fx "<prompt>"` to send a first prompt right away. Use `fx <command> --help` for one command's options, or see [slash commands](https://fx.sh/docs/using-fx/slash-commands.md) for commands inside fx.

Pass `--json` after the command for machine-readable output with `ask`, `status`, `doctor`, `permissions`, `models`, `workspace`, `config` (except `config schema`), `session` (except `session resume`), `sessions`, `usage`, `credits`, `upgrade`, `mcp list`, `mcp show`, `theme list`, `theme show`, `theme check`, and `theme set`. `config schema` and `theme schema` always print JSON and exit `2` with `--json`; `session resume --json` also exits `2`.

## Run fx

| Command | Description |
| --- | --- |
| `fx` | Start a fresh interactive session. |
| `fx "<prompt>"` | Start an interactive session and send the prompt as the first message. Quote the prompt so the shell passes one argument. |
| `fx ask <prompt>` | Run one noninteractive request. See [`fx ask`](https://fx.sh/docs/using-fx/fx-ask.md). |
| `fx pr [context]` | Draft a pull request. Add `--create` to publish with `gh`. |
| `fx issue [context]` | Draft an issue. Add `--create` to publish with `gh`. |
| `fx acp [login]` | Start an ACP server over stdio, or sign in with `login`. Accepts `--log-file <path>`. See [ACP server](https://fx.sh/docs/using-fx/acp.md). |

`fx pr` requires a Git repository. Add `--create` to publish through an authenticated GitHub CLI (`gh`), or omit it to print the draft. Both `fx pr` and `fx issue` accept the same model and permission flags as `fx ask`, such as `fx pr --model <id> --auto`. Unsupported flags fail with an error, so place context starting with a dash after `--`.

## Sessions and local records

| Command | Description |
| --- | --- |
| `fx sessions` | List sessions in this workspace. Add `--all` for every workspace. Alias: `fx sessions ls`. |
| `fx sessions --live` | List only sessions an fx process has open now, with their subagents. Add `--all` for every workspace. |
| `fx sessions convert` | Convert sessions saved by earlier fx versions. Add `--json` for the conversion report. |
| `fx session <last\|id>` | Inspect one session. Use `--id <id>` for an exact ID, `<id>/<agent>` (or nested `<id>/<agent>/<agent>`) for a subagent, and `--tail <1-1000>` for the last turns. |
| `fx session fork <last\|id>` | Copy a saved or live session into a new session. Accepts `--id <id>` and `--json`. |
| `fx session recover <id>` | Copy a recoverable corrupt session without changing the source. Accepts `--id <id>` and `--json`. |
| `fx usage [--period <today\|7d\|month>]` | Show your provider's usage and spend. Add `--json` for structured output. |

Use `--limit <1-100>` and `--cursor <cursor>` to paginate `fx sessions`. `fx sessions --live` lists every live session at once and doesn't accept those flags.

To resume a saved conversation:

| Command | Description |
| --- | --- |
| `fx -c` | Continue the last conversation remembered for this workspace. |
| `fx -r` | Pick a saved conversation interactively. |
| `fx -r last` / `fx -r <id>` / `fx -r <folder>` | Resume the latest workspace session, a session by ID, or a session folder. |
| `fx session resume [last\|<id>\|<folder>]` | Resume the latest workspace session, a session by ID, or a session folder. |

Append a quoted prompt to send it as the first message after resuming, such as `fx -c "<prompt>"` or `fx -r <id> "<prompt>"`. Read [sessions](https://fx.sh/docs/using-fx/sessions.md) for details on [live sessions](https://fx.sh/docs/using-fx/sessions/reference.md#see-whats-running), [conversion](https://fx.sh/docs/using-fx/sessions/reference.md#sessions-from-earlier-versions), and recovery.

## Account and configuration

| Command | Description |
| --- | --- |
| `fx login [vercel\|google\|codex\|grok]` | Connect the named account or your Google AI Ultra plan. With no argument, fx prompts interactively or selects Vercel in a script. |
| `fx login vercel --api-key` / `fx login google --api-key` | Save an AI Gateway or Gemini API key to skip browser sign-in. Replaces `fx setup`, which was removed and exits `2` (`fx: fx setup was removed; use fx login vercel --api-key`). |
| `fx logout [vercel\|google\|codex\|grok] [--disconnect]` | Sign out of the named account or plan (defaults to Vercel). With `google`, `--disconnect` also disconnects your Google Account from fx. |
| `fx provider <name>` | Choose a built-in provider (`gateway`, `google`, `codex`, `grok`) or a custom model connection. |
| `fx teams` | Choose the Vercel team used by AI Gateway. |
| `fx credits` / `fx balance` | Show your AI Gateway credit balance. |
| `fx models` | List models for the active provider. Alias: `fx models ls`. |
| `fx permissions` | Show the active permission mode and rules. |
| `fx config [list\|get <key>]` | Print values from your settings files. Add `--show-origin` to see each source, `--global` or `--workspace` to scope output, or `--json` for scripts. |
| `fx config schema [--project]` | Print the JSON Schema for `~/.fx/settings.json`, or for `.fx.json` with `--project`. See [check settings in your editor](https://fx.sh/docs/configure-fx/configuration/reference.md#check-settings-in-your-editor). |
| `fx config set <key> <value>` / `fx config unset <key>` | Save or remove a preference in `~/.fx/settings.json`, such as `fx config set fast_mode on`. |
| `fx theme [list]` | List themes offered by `/theme`, marking the active theme and any file that fails to load. Alias: `fx theme ls`. |
| `fx theme show` | Show the active theme, where it is set, and how fx detected light or dark mode. |
| `fx theme check <name\|path>` | Validate a theme's files and report unusable values or ignored keys. Exits `1` when the theme can't load. See [check a theme](https://fx.sh/docs/configure-fx/themes/reference.md#check-a-theme). |
| `fx theme set <name>` | Validate a theme and save it to `theme` in `~/.fx/settings.json`. Invalid themes are rejected without changing settings. See [choose a theme](https://fx.sh/docs/configure-fx/themes.md#choose-a-theme). |
| `fx theme schema` | Print the JSON Schema for a theme file. |
| `fx workspace [list\|add PATH\|remove PATH\|clear]` | Manage additional workspace directories. |

Selecting `codex` or `grok` with `fx provider` starts sign-in when credentials are missing. `fx provider gateway` requires an existing AI Gateway credential from `fx login vercel` or `AI_GATEWAY_API_KEY`. `fx provider google` requires an existing Google credential from `fx login google`, `fx login google --api-key`, or `GEMINI_API_KEY`. See [authentication](https://fx.sh/docs/getting-started/authentication.md) for setup details.

## MCP management

Manage MCP servers from your terminal without starting a model request:

| Command | Description |
| --- | --- |
| `fx mcp add <name> <url>` | Save a remote server. If it asks to sign in, fx opens your browser and waits; without a browser, it prints the `fx mcp login` command. Add `--no-login` to save without connecting. |
| `fx mcp add <name> -- <command> [args...]` | Save a local server. |
| `fx mcp add slack` | Save Slack's server and sign in to it. |
| `fx mcp list` | List servers, the defining file, and status without starting any server. |
| `fx mcp show <name>` | Connect to a server and print its status, version, and tools. |
| `fx mcp login <name>` | Sign in to a remote server in your browser. |
| `fx mcp login --no-browser <name>` | Print the sign-in URL and accept the pasted callback URL. |
| `fx mcp logout <name>` | Sign out, revoking the token when the server supports it. |
| `fx mcp remove <name>` | Remove a server and its saved login. |
| `fx mcp approve <name>` | Approve a project server for the current workspace. |
| `fx mcp approve --all` | Approve every server currently in the workspace's `.mcp.json`. Servers added later still wait for approval. |
| `fx mcp reject <name>` | Reject a project server for the current workspace. |
| `fx mcp call <tool> [<json>]` | Run an MCP tool from a command started by fx's shell tool and print only its data. Pass `-` for `<json>` to read arguments from stdin. |
| `fx mcp call list <server>` | List a server's MCP tools, one per line, from a shell-tool command. |
| `fx mcp call search <query>` | List MCP tools that match a query from a shell-tool command. |
| `fx mcp call help <tool>` | Print an MCP tool's description and arguments from a shell-tool command. |

With `fx mcp add`, pass `--header KEY=VALUE` for remote servers or `--env KEY=VALUE` for local ones; repeat either flag as needed. Both `add` and `remove` default to `--global` and accept `--project` to target the repository's `.mcp.json`. Neither modifies a symlinked config file; fx prints the symlink target so you can edit it directly.

Add `--json` to `list` or `show` for structured output. With `--json`, usage errors also print JSON and exit `2`, while `fx mcp show <missing> --json` prints plain text to stderr and exits `1`.

MCP commands exit `0` on success, `1` on failure (including `show` when the server isn't ready), and `2` on usage errors. `fx mcp call` defines additional exit codes in [large results in shell commands](https://fx.sh/docs/capabilities/mcp/protocol.md#large-results-in-shell-commands). See [MCP](https://fx.sh/docs/capabilities/mcp.md) for setup and authentication.

## Diagnostics and maintenance

| Command | Description |
| --- | --- |
| `fx status` | Show configuration and runtime details. |
| `fx doctor <area>...` | Run checks for the named areas only, such as `fx doctor mcp sessions`. Exits `1` when a check fails. |
| `fx doctor --all` | Check every area. |
| `fx doctor --fix` | Check sessions and remove stale terminal and side folders whose session is gone. |
| `fx doctor --deep` | Check sessions and read every saved file of each one, with no time limit. |
| `fx upgrade [--channel <stable\|dev>]` | Upgrade fx and optionally save a release channel. Alias: `fx update`. |
| `fx completion bash\|zsh\|fish` | Print a shell completion script. See [shell completion](#shell-completion). |
| `fx help` | Show top-level help (ignores extra arguments; use `fx <command> --help` for one command). Aliases: `-h`, `--help`. |

`fx doctor` checks these areas:

| Area | Checks | Reaches |
| --- | --- | --- |
| `install` | This fx and any other fx on `PATH` | Local files |
| `config` | Settings, `.fx.json`, environment values, and hooks (dev channel only) | Local files |
| `auth` | Your credential and the provider's model list | Network |
| `mcp` | MCP configuration and each approved server's tools | Starts each approved MCP server |
| `sessions` | Your 64 newest saved sessions | Local files |
| `git` | `git`, and `gh` for `fx pr` and `fx issue` | Network |
| `skills` | Skill files that fail to load | Local files |
| `themes` | Theme files that fail to load and ignored keys | Local files |

`fx doctor` runs only the areas you name, so `fx doctor sessions` starts no MCP server and makes no network calls. Because `--fix` and `--deep` apply only to sessions, passing either with no area runs `fx doctor sessions --fix` or `fx doctor sessions --deep`.

Running `fx doctor` with no area and no `--all` prints the area list and exits `2`. Unknown areas also exit `2` with a suggestion, such as `fx doctor: unknown area mpc (did you mean mcp?)`. See [troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md) for what each check reports.

## Launch options

### Model and routing

These flags apply when starting or resuming an interactive session. Put them before or after a first prompt (`fx --model <id> "<prompt>"`), or before or after `-c`, `-r`, or `fx session resume` (`fx -c --model <id>`, `fx -r <id> --fast`).

| Flag | Description |
| --- | --- |
| `--provider <name>` | Choose a built-in provider or custom model connection. |
| `--model <id>` | Choose a model. |
| `--effort <level>` | Set reasoning effort. |
| `--fast` / `--no-fast` | Enable or disable Fast mode. |
| `--ultrafast` / `--no-ultrafast` | Request or disable the higher-priced [Ultrafast tier](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) on an eligible AI Gateway model. Persists on the saved session for later runs (unless `--no-save` is passed to `fx ask`). Also supported after `ask`, `pr`, `issue`, or `acp`. |
| `--provider-order <a,b>` | Prefer these AI Gateway providers in order. |
| `--provider-strict` / `--no-provider-strict` | Restrict routing to that list or allow fallback. |
| `--permission-mode <ask\|auto\|full-access>` | Set the permission mode for this session without saving it. |
| `--ask` / `--auto` / `--full-access` | Shortcuts for each permission mode. `--yolo` is an alias for `--full-access`. |

`fx ask`, `fx pr`, `fx issue`, and `fx acp` accept these flags after the subcommand, such as `fx ask --model <id> "your prompt"`. `fx acp` omits `--provider-order` and `--provider-strict`.

Putting one of these flags before the subcommand fails and tells you where it belongs:

```sh
fx --model model-id ask "your prompt"
```

```text
fx: put agent-run flags after the command, as in fx ask --model <id>
```

### Agents and instances

These flags apply to interactive sessions, including resumed ones, in the same positions as model and routing flags (such as `fx -c --profile <name>`). Passing them before `ask`, `pr`, `issue`, or `acp` is an error.

| Flag | Description |
| --- | --- |
| `--profile <name>` | Run the session in an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md). |
| `--instances <n>` | Start `n` [instances](https://fx.sh/docs/using-fx/instances.md), each with its own conversation (`n` must be at least `1`). |

### Workspace and context

Place these flags before a subcommand. For interactive sessions, including resumed ones, they work in the same positions as model and routing flags.

| Flag | Description |
| --- | --- |
| `--add-dir <path>` | Add a directory for this run. Repeat for more directories. |
| `--no-additional-dirs` | Ignore saved additional directories for this run. |
| `--context-limit <name=bytes\|off>` | Override a context limit. Repeat for more limits. |
| `--tool-placement <tool=always\|on_demand>` | Send a built-in tool on every request, or [offer it on demand](https://fx.sh/docs/capabilities/tools/reference.md#choose-which-tools-are-offered-on-demand), for this run. Repeat for more tools. Older `direct` and `toolbox` values work with a warning until fx 0.0.24. |

These flags work with interactive sessions, `ask`, `pr`, `issue`, and `acp`. See [additional workspaces](https://fx.sh/docs/configure-fx/additional-workspaces.md) and [context limits](https://fx.sh/docs/configure-fx/context-limits.md).

### Session and help aliases

`--continue` is equivalent to `-c`, and `-r` is short for `--resume`. With no value, `-r` or `--resume` opens the session picker. Pass `last` for the latest workspace session, an ID for that session, or `<folder>` for a session folder; `--resume=<id>` also works.

The older spellings `--resume-last`, `--resume-<id>`, and `fx resume` were removed; each fails with an error naming its replacement. Use `fx --resume last`, `fx --resume <id>`, `fx --resume <folder>`, or `fx session resume [last|<id>|<folder>]`.

Use `-h` or `--help` for help, and `-v` or `--version` for the installed version.

## Flags and errors

Flags accept `--flag value` or `--flag=value`. When a flag repeats or conflicts, the last one wins, so `fx --fast --no-fast` starts with Fast mode off.

Invalid command lines exit `2` with a message explaining what failed:

- Typos suggest the closest match: `fx stauts` suggests `status`, and `fx --modle` suggests `--model`.
- Unquoted multi-word prompts, such as `fx fix the login bug`, ask you to quote the prompt.
- `fx -p` and `fx --print` direct you to `fx ask` for a one-shot request.

Other failures exit `1`. Interrupted runs exit `130` (`SIGINT`) or `143` (`SIGTERM`).

## Shell completion

`fx completion <shell>` prints a completion script for bash, zsh, or fish. Tab completes commands, subcommands, flags, setting keys after `fx config get`, `set`, and `unset`, and fixed values such as `--permission-mode ask|auto|full-access`. The script matches the installed fx binary and never invokes fx while you type.

Add one line to your shell's startup file to load completions in every new shell:

| Shell | File | Line |
| --- | --- | --- |
| bash | `~/.bashrc` (or `~/.bash_profile` / `~/.profile` for macOS login shells) | `eval "$(fx completion bash)"` |
| zsh | `~/.zshrc`, after `compinit` | `source <(fx completion zsh)` |
| fish | `~/.config/fish/config.fish` | `fx completion fish \| source` |

## Environment overrides

See [environment variables](https://fx.sh/docs/configure-fx/configuration/reference.md#environment-variables) for `FX_PROVIDER`, `FX_MODEL`, `FX_PERMISSION_MODE`, and other overrides.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
