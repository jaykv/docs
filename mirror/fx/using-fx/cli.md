---
title: "CLI commands"
description: "Reference for top-level fx commands and global flags."
canonical_url: https://fx.sh/docs/using-fx/cli
markdown_url: https://fx.sh/docs/using-fx/cli.md
latest_stable: v0.0.20
---

# CLI commands

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Run `fx` to start an interactive session, or `fx "<prompt>"` to start one with a first prompt. Use `fx <command> --help` for command options, or see [Slash commands](https://fx.sh/docs/using-fx/slash-commands.md) for commands inside fx.

Add `--json` after the command for machine-readable output with `ask`, `status`, `doctor`, `permissions`, `models`, `workspace`, `config`, `session`, `sessions`, `usage`, `credits`, `upgrade`, `slack`, `mcp list`, `mcp show`, `theme list`, `theme show`, `theme check`, and `theme set`. `theme schema` prints JSON already.

## Run fx

| Command | Description |
| --- | --- |
| `fx` | Start a fresh interactive session. |
| `fx "<prompt>"` | Start an interactive session and send the prompt as the first message. Quote the prompt so the shell passes it as one argument. |
| `fx ask <prompt>` | Run one noninteractive request. See [`fx ask`](https://fx.sh/docs/using-fx/fx-ask.md). |
| `fx pr [context]` | Draft a pull request; add `--create` to publish with `gh`. |
| `fx issue [context]` | Draft an issue; add `--create` to publish with `gh`. |
| `fx acp` | Start an ACP server over stdio. See [ACP server](https://fx.sh/docs/using-fx/acp.md). |

`fx pr` requires a Git repository. Use `--create` to publish through an authenticated GitHub CLI (`gh`), or omit it to print the draft. Both commands take the same model and permission flags as `fx ask`, such as `fx pr --model <id> --auto`. A flag they don't take is an error, so context that starts with a dash goes after `--`.

## Sessions and local records

| Command | Description |
| --- | --- |
| `fx sessions` | List sessions in this workspace. Add `--all` for every workspace. |
| `fx sessions --live` | List only the sessions an fx process has open now, with their subagents. Add `--all` for every workspace; see [See what's running](https://fx.sh/docs/using-fx/sessions.md#see-whats-running). |
| `fx sessions convert` | Convert every session saved by an earlier fx version. Add `--json` for the conversion report; see [Sessions from earlier versions](https://fx.sh/docs/using-fx/sessions.md#sessions-from-earlier-versions). |
| `fx session <last\|id>` | Inspect one session. `--id <id>` forces an exact ID, `<id>/<agent>` reads one of its subagents by name, and `--tail <1-1000>` shows only the last turns. |
| `fx session recover <id>` | Copy a recoverable corrupt session without changing the source. |
| `fx usage [--period <today\|7d\|month>]` | Show your provider's usage and spend. Add `--json` for structured output. |

Use `--limit <1-100>` and `--cursor <cursor>` to paginate `fx sessions`. `fx sessions --live` doesn't take them, since it lists every live session at once.

| Command | Description |
| --- | --- |
| `fx -c` | Continue the conversation remembered for this workspace. |
| `fx -r` | Choose a saved conversation. |
| `fx -r last` / `fx -r <id>` | Resume the latest workspace session or a session by ID. |
| `fx session resume [last\|<id>]` | Resume the latest workspace session or a session by ID. |

Add a quoted prompt to send it as the first message after resuming: `fx -c "<prompt>"` or `fx -r <id> "<prompt>"`.

See [Sessions](https://fx.sh/docs/using-fx/sessions.md) for resuming and recovery.

## Account and configuration

| Command | Description |
| --- | --- |
| `fx login [vercel\|google\|codex\|grok]` | Connect the named account or your Google AI Ultra plan. Without an argument, fx asks which provider to use, or selects Vercel in a script. |
| `fx login vercel --api-key` / `fx login google --api-key` | Save an AI Gateway or Gemini API key instead of signing in through the browser. Replaces `fx setup`, which works with a warning until fx 0.0.18. |
| `fx logout [vercel\|google\|codex\|grok] [--disconnect]` | Sign out of the named account or plan. Omitting the argument selects Vercel. With `google`, `--disconnect` also disconnects your Google Account from fx. |
| `fx provider <name>` | Choose a built-in provider (`gateway`, `google`, `codex`, `grok`) or configured model connection. |
| `fx teams` | Choose the Vercel team used by AI Gateway. |
| `fx credits` / `fx balance` | Show the AI Gateway credit balance. |
| `fx models` | List the models of the active provider. |
| `fx permissions` | Show the permission mode and rules. |
| `fx config [list\|get <key>]` | Show the values set in the settings files. Add `--show-origin` to see where each one is set, `--global` or `--workspace` to read only the profile's global settings or this workspace's entry, or `--json` for scripts. |
| `fx config schema [--project]` | Print the JSON Schema for `~/.fx/settings.json`, or with `--project` for `.fx.json`. See [Check settings in your editor](https://fx.sh/docs/configure-fx/configuration.md#check-settings-in-your-editor). |
| `fx config set <key> <value>` / `fx config unset <key>` | Save or remove a preference in `~/.fx/settings.json`, such as `fx config set fast_mode on`. |
| `fx theme [list]` | List the themes `/theme` offers, with the one in use marked and why a theme file doesn't load. Add `--json` for scripts. |
| `fx theme show` | Show the theme in use, where it is set, and its light or dark mode with how fx knows it. Add `--json` for scripts. |
| `fx theme check <name\|path>` | Check a theme's files and list every value fx can't use and every key it ignores. Exits with status 1 when the theme doesn't load. See [Check a theme](https://fx.sh/docs/configure-fx/themes.md#check-a-theme). |
| `fx theme set <name>` | Check a theme and save it as the `theme` setting in `~/.fx/settings.json`. A theme that doesn't load is refused, and nothing changes. Add `--json` for scripts. See [Choose a theme](https://fx.sh/docs/configure-fx/themes.md#choose-a-theme). |
| `fx theme schema` | Print the JSON Schema for a theme file. See [Check a theme](https://fx.sh/docs/configure-fx/themes.md#check-a-theme). |
| `fx workspace [list\|add PATH\|remove PATH\|clear]` | Manage additional workspace directories. |
| `fx slack <install\|status\|refresh>` | Manage the workspace Slack bot's credentials on this computer. `install` authorizes the bot through fx.sh and saves its credentials in `~/.fx/slack/installation.json`, `status` shows the saved installation, and `refresh` renews its tokens without the browser. This is separate from Slack's MCP server, which `fx mcp add slack` sets up. |

Selecting Codex or Grok with `fx provider` starts sign-in when credentials are missing. `fx provider gateway` requires a Gateway credential first, such as from `fx login vercel` or `AI_GATEWAY_API_KEY`. `fx provider google` requires a Google credential first from `fx login google`, `fx login google --api-key`, or `GEMINI_API_KEY`. See [Authentication](https://fx.sh/docs/getting-started/authentication.md).

## MCP management

Manage MCP servers from your terminal without starting a model request:

| Command | Description |
| --- | --- |
| `fx mcp add <name> <url>` | Save a remote server in your profile. If it asks for a login, fx opens your browser and waits for the sign-in; without a browser, it prints the `fx mcp login` command to run. Add `--no-login` to save the server without contacting it. |
| `fx mcp add <name> -- <command> [args...]` | Save a local server in your profile. |
| `fx mcp add slack` | Save Slack's server in your profile and sign in to it. |
| `fx mcp list` | List servers, the file that defines each one, and their status. Starts no server. |
| `fx mcp show <name>` | Connect to a server and show its status, version, and tools. |
| `fx mcp login <name>` | Sign in to a remote server through your browser. |
| `fx mcp login --no-browser <name>` | Print the sign-in address and take the returned address pasted back. |
| `fx mcp logout <name>` | Sign out, revoking the login where the server supports it. |
| `fx mcp remove <name>` | Remove a server and its saved login. |
| `fx mcp approve <name>` | Approve a project server for the current workspace. |
| `fx mcp approve --all` | Approve every server now in the current workspace's `.mcp.json`. A server added later still waits for approval. |
| `fx mcp reject <name>` | Reject a project server for the current workspace. |
| `fx mcp call <tool> [<json>]` | Run an MCP tool from a command fx's shell tool runs, and print only its data. Pass `-` instead of `<json>` to read the arguments from standard input. |
| `fx mcp call list <server>` | From such a command, list a server's MCP tools, one per line. |
| `fx mcp call search <query>` | From such a command, list the MCP tools that best match a query. |
| `fx mcp call help <tool>` | From such a command, print an MCP tool's description and arguments. |

`add` takes `--header KEY=VALUE` for a remote server and `--env KEY=VALUE` for a local one; repeat either flag for more values. Add `--project` to `add` or `remove` to use the project's `.mcp.json`, and `--json` to `list` or `show` for machine-readable output; with `--json`, a usage mistake is reported as JSON too. `add` and `remove` don't change a config file that's a link; they name what it points to, so you can edit that file instead. Commands exit `0` on success, `1` on failure, and `2` for a usage mistake; `show` exits `1` when the server isn't ready. `call` has more exit codes; see [Large results in shell commands](https://fx.sh/docs/capabilities/mcp.md#large-results-in-shell-commands).

See [MCP](https://fx.sh/docs/capabilities/mcp.md) for setup, authentication, and project configuration.

## Diagnostics and maintenance

| Command | Description |
| --- | --- |
| `fx status` | Show configuration and runtime information. |
| `fx doctor <area>...` | Check that fx can work here, in only the areas you name, such as `fx doctor mcp sessions`. Exits with status 1 when a check fails. |
| `fx doctor --all` | Check every area. |
| `fx doctor --fix` | Check sessions, and remove old terminal and side folders whose session is gone. |
| `fx doctor --deep` | Check sessions, and read every saved file of each one, with no time limit. |
| `fx upgrade [--channel <stable\|dev>]` | Upgrade fx and optionally remember a release channel. `fx update` is an alias. |
| `fx completion bash\|zsh\|fish` | Print a shell completion script. See [Shell completion](#shell-completion). |
| `fx help` | Show top-level help. `-h` and `--help` are aliases. |

`fx doctor` checks these areas:

| Area | Checks | Reaches |
| --- | --- | --- |
| `install` | This fx and any other fx on `PATH` | Local files |
| `config` | Settings, `.fx.json`, environment values, and hooks | Local files |
| `auth` | Your credential, and the provider's model list | Network |
| `mcp` | MCP configuration, and each approved server's tools | Starts each approved MCP server |
| `sessions` | Your 64 newest saved sessions | Local files |
| `git` | git, and `gh` for `fx pr` and `fx issue` | Network |
| `skills` | Skill files that don't load | Local files |
| `themes` | Theme files that don't load, and keys in them that fx ignores | Local files |

`fx doctor` waits only on the areas you name, so `fx doctor sessions` starts no MCP server and asks no provider. `--fix` and `--deep` change only the session check, so either one checks sessions when you name no area: `fx doctor --fix` is the same as `fx doctor sessions --fix`. With no area and no `--all`, `fx doctor` checks nothing, lists the areas, and exits with status 2. An area it doesn't know also exits with status 2 and suggests the closest one, as in `fx doctor: unknown area mpc (did you mean mcp?)`. See [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md) for what each check reports.

<span id="global-flags" />

## Launch options

### Model and routing

These options apply when starting or resuming an interactive session. Put them before or after a first prompt, as in `fx --model <id> "<prompt>"`, and before or after `-c`, `-r`, or `fx session resume` and the session they resume, as in `fx -c --model <id>` or `fx -r <id> --fast`.

| Flag | Description |
| --- | --- |
| `--provider <name>` | Choose a built-in provider or configured connection. |
| `--model <id>` | Choose a model. |
| `--effort <level>` | Set reasoning effort. |
| `--fast` / `--no-fast` | Enable or disable fast mode. |
| `--ultrafast` / `--no-ultrafast` | Request or disable the higher-priced [Ultrafast tier](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode) for an eligible AI Gateway model. Process-only; also supported after `ask` or `acp`. |
| `--provider-order <a,b>` | Prefer these AI Gateway providers in order. |
| `--provider-strict` / `--no-provider-strict` | Restrict routing to that list or allow fallback. |
| `--permission-mode <ask\|auto\|full-access>` | Set the permission mode for this session without saving it. |
| `--ask` / `--auto` / `--full-access` | Shortcuts for each permission mode. `--yolo` means `--full-access`. |

`fx ask`, `fx pr`, `fx issue`, and `fx acp` take the same options after the command, such as `fx ask --model <id> "your prompt"`. `fx acp` leaves out the two provider-routing flags. See [`fx ask`](https://fx.sh/docs/using-fx/fx-ask.md) for its options, including `--auto` and `--full-access`.

Placed on the wrong side of a command, these flags fail with a message that says where they go:

```sh
$ fx --model <id> ask "your prompt"
fx: put agent-run flags after the command, as in fx ask --model <id>
```

### Agents and instances

These options apply to interactive sessions, including resumed ones, and go in the same places as the model and routing flags, as in `fx -c --profile <name>`. Before `ask`, `pr`, `issue`, or `acp`, they're an error.

| Flag | Description |
| --- | --- |
| `--profile <name>` | Run the session in an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md). |
| `--instances <n>` | Start `n` [instances](https://fx.sh/docs/using-fx/instances.md), each with its own conversation. |

### Workspace and context

Place these flags before the command. When you start or resume an interactive session, they go in the same places as the model and routing flags:

| Flag | Description |
| --- | --- |
| `--add-dir <path>` | Add a directory for this run. Repeat for more directories. |
| `--no-additional-dirs` | Ignore saved additional directories for this run. |
| `--context-limit <name=bytes\|off>` | Override a context limit. Repeat for more limits. |
| `--tool-placement <tool=always\|on_demand>` (dev channel only, ships in v0.0.21) | Send a built-in tool with every request, or [offer it on demand](https://fx.sh/docs/capabilities/tools.md#choose-which-tools-are-offered-on-demand), for this run. Repeat for more tools. The older `direct` and `toolbox` work with a warning until fx 0.0.24. |

These flags work with interactive sessions, `ask`, `pr`, `issue`, and `acp`. See [Additional workspaces](https://fx.sh/docs/configure-fx/additional-workspaces.md) and [Context limits](https://fx.sh/docs/configure-fx/context-limits.md).

### Session and help aliases

`--continue` is equivalent to `-c`, and `-r` is short for `--resume`. With no value, `-r` or `--resume` opens the session picker; `last` resumes the latest workspace session, and an ID resumes that session. `--resume=<id>` also works. The older spellings `--resume-last`, `--resume-<id>`, and `fx resume` were removed. Use `fx --resume last`, `fx --resume <id>`, or `fx session resume [last|<id>]` instead; each old spelling's error names its replacement.

Use `-h` or `--help` for help, and `-v` or `--version` for the installed version.

## Flags and errors

Flags accept `--flag value` or `--flag=value`. When a flag repeats or conflicts with another, the last one wins, so `fx --fast --no-fast` runs with Fast mode off.

When fx can't use the command line, it exits with status 2 and says what's wrong:

- A typo gets the closest match: `fx stauts` suggests `status`, and `fx --modle` suggests `--model`.
- Several unquoted words, such as `fx fix the login bug`, ask you to quote the prompt.
- `fx -p` and `fx --print` point to `fx ask` for a one-shot request.

Other failures exit with status 1.

## Shell completion

`fx completion <shell>` prints a completion script for bash, zsh, or fish. Tab then completes commands, subcommands, flags, setting keys after `fx config get`, `set`, and `unset`, and fixed values such as `--permission-mode ask|auto|full-access`. The script comes from the fx that prints it, so it matches the installed version, and it never runs fx while you type.

To load it in every new shell, add one line to your shell's startup file:

| Shell | File | Line |
| --- | --- | --- |
| bash | `~/.bashrc` | `eval "$(fx completion bash)"` |
| zsh | `~/.zshrc`, after `compinit` | `source <(fx completion zsh)` |
| fish | `~/.config/fish/config.fish` | `fx completion fish \| source` |

## Environment overrides

See [Configuration](https://fx.sh/docs/configure-fx/configuration.md#environment-variables) for `FX_PROVIDER`, `FX_MODEL`, `FX_PERMISSION_MODE`, and other environment variables.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
