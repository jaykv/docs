---
title: "Themes reference"
description: "Theme CLI commands, schema keys, interface and code slots, VS Code mapping, terminal mode detection, and troubleshooting."
canonical_url: https://fx.sh/docs/configure-fx/themes/reference
markdown_url: https://fx.sh/docs/configure-fx/themes/reference.md
latest_stable: v0.0.21
---

# Themes reference

[Themes](https://fx.sh/docs/configure-fx/themes.md) / Themes reference

Customize fx colors through JSON files in `~/.fx/themes/`, VS Code themes, or environment overrides. For interactive selection and shipped themes, see [themes](https://fx.sh/docs/configure-fx/themes.md).

## See themes from a terminal

Use `fx theme` to inspect, validate, or switch themes without opening a session:

| Command | Result |
| --- | --- |
| `fx theme`, `fx theme list`, or `fx theme ls` | Lists every available theme with the active one marked. Broken files appear with the reason they failed. |
| `fx theme show` | Prints the active `theme` value, its source (`FX_THEME`, `~/.fx/settings.json`, or default), resolved file, mode, background, and how fx detected the terminal's mode. |
| `fx theme check name-or-path` | Reports every error and ignored key in a theme's files. |
| `fx theme set theme-name` | Validates and saves `theme` to `~/.fx/settings.json`. |
| `fx theme schema` | Prints the JSON Schema for an fx theme file. |

Pass `--json` to `list`, `ls`, `show`, `check`, or `set` for machine-readable output. `fx theme schema` already prints JSON and takes no `--json` flag.

Both `fx theme set` and `fx config set theme` validate the theme before saving. If a name is unknown or its file fails to load, fx exits with an error and leaves your settings unchanged.

Running sessions pick up changes to `~/.fx/settings.json` within a few seconds unless `FX_THEME` overrides them. Run `fx config unset theme` to return to the default, or set `FX_THEME` for a single run:

```bash
FX_THEME=geist fx
```

Project `.fx.json` files can't set `theme`. Setting `NO_COLOR` disables all color regardless of theme; `/theme` displays a notice when it's active. See [environment variables](https://fx.sh/docs/configure-fx/configuration/reference.md#environment-variables) for details.

## Add a theme

Save theme files as `~/.fx/themes/name.json` without the `.json` suffix when selecting them (symlinks work too). Each folder scans up to 500 files, each file can be up to 1 MiB, and names accept 1 to 64 letters, digits, hyphens, underscores, or periods.

The reserved names `off`, `fx`, `light`, and `dark` can't be overridden. Saving a file with the same name as a shipped theme, such as `geist.json`, replaces that shipped theme.

fx automatically detects whether a file uses [fx's theme format](#write-a-theme) or the [VS Code theme format](#use-a-vs-code-theme). New files appear in `/theme` with no restart, and edits to the active theme redraw within a few seconds.

## Write a theme

Save this example as `~/.fx/themes/midnight.json` to customize links, inline code, warnings, diffs, and code highlighting:

```json
{
  "$schema": "https://fx.sh/schemas/theme.json",
  "type": "dark",
  "colors": {
    "link": "#58A6FF",
    "inline_code": "#A5D6FF",
    "warning": "#D29922",
    "diff_added": "#3FB950",
    "diff_removed": "#F85149",
    "diff_added_marker": "#3FB950",
    "diff_removed_marker": "#F85149"
  },
  "syntax": {
    "keyword": "#FF7B72",
    "string": "#A5D6FF",
    "number": "#79C0FF",
    "comment": { "fg": "#8B949E", "italic": true },
    "function": "#D2A8FF",
    "variable": "#FFA657",
    "operator": "#FF7B72"
  }
}
```

Apply it with `fx theme set midnight`.

Every key is optional, and omitted slots inherit the built-in color for the file's `type`. Unknown or misspelled keys don't block loading; fx ignores them and [`fx theme check`](#check-a-theme) flags them with suggested fixes.

| Key | Value |
| --- | --- |
| `$schema` | `"https://fx.sh/schemas/theme.json"` for editor validation. Ignored by fx at runtime. |
| `type` | `"dark"` or `"light"` (case-insensitive). Default: `"dark"`. Selects the base palette and target terminal mode. See [Light and dark variants](#light-and-dark-variants). |
| `name` | Non-empty display name. `/theme` and the `theme` setting match the filename, ignoring this field. |
| `background` | Terminal background color while the theme is active, as `"#RGB"` or `"#RRGGBB"`. See [Background and text color](#background-and-text-color). |
| `colors` | Object mapping interface slots to colors. |
| `syntax` | Object mapping code slots to colors, or `false` to disable syntax highlighting (`true` keeps it on). |

### Colors

Each color value is a hex string such as `"#58A6FF"` or `"#5AF"`, or an object specifying at least `fg` or `bg`:

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `fg` | string | None | Text color as a hex string. |
| `bg` | string | None | Background color as a hex string. |
| `bold` | boolean | `false` | Enables bold text. |
| `italic` | boolean | `false` | Enables italic text. |

fx theme files reject semi-transparent alpha values such as `"#58A6FFCC"`. Fully opaque `"#58A6FFFF"` behaves like `"#58A6FF"`. On terminals without 24-bit color, fx maps colors to the nearest 256-color entry.

Plain hex strings set only the color and clear any built-in bold weight. To keep a slot bold, pass an object such as `{ "fg": "#58A6FF", "bold": true }`. The `foreground`, `diff_added_marker`, and `diff_removed_marker` slots accept only one color (a hex string or an object with `fg` alone).

### Interface slots

Place these keys inside `colors`:

| Slot | Description |
| --- | --- |
| `link` | Links in replies. |
| `inline_code` | Inline code in replies. |
| `heading` | Markdown headings in replies. When omitted, keeps the text color with each level's bold, underline, or dim styling. |
| `quote` | Rail beside blockquotes in replies. |
| `list_marker` | List markers in replies. |
| `rule` | Horizontal rules in replies. |
| `task_completed` | Marker on completed task-list items in replies. |
| `dim` | Secondary text, such as unchanged diff lines. |
| `hint` | Hint text, such as the welcome message and notes after cancelled tool calls. |
| `statusline` | Status line and detail rows in approval panels. |
| `divider` | Rules and separators in menus and review screens. |
| `tag` | Titles in approval panels. Bold by default. |
| `subtitle` | Subtitles in menus. Bold by default. |
| `selected_completion` | Selected entry in a menu. Bold by default. |
| `approval_button_inactive` | Highlight behind the selected row in pickers, such as the `@` file finder. |
| `system_notice_label` | Label of an information or neutral system notice (drawn without bold on notices), and labels in menu and info panel rows. Bold by default. |
| `system_notice_text` | Text of a system notice. |
| `warning` | Warnings, plus cancelled or deferred tool calls. |
| `green` | Success notices. |
| `red` | Error notices. |
| `diff_added`, `diff_removed` | Text of added and removed diff lines. |
| `diff_added_word`, `diff_removed_word` | Changed spans inside paired added and removed lines. When omitted, the whole line keeps its diff color. |
| `diff_added_marker`, `diff_removed_marker` | Line numbers and signs of added and removed lines. One color each. Shown only when a theme is selected. |
| `permission_auto` | The `auto` permission mode indicator in the status line. |
| `accent` | Activity marker while fx works. Inherits `permission_auto` when set and `accent` is omitted. |
| `user_card_marker` | Rail beside your prompts in the transcript. |
| `user_card_accent` | Accents in your prompt cards. |
| `agent_1`, `agent_2`, `agent_3`, `agent_4`, `agent_5`, `agent_6` | Six colors for distinguishing agents, picked by agent name. |
| `tool_stdout`, `tool_stderr` | Standard output and standard error lines in expanded command output. |
| `foreground` | Terminal default text color while active (reply text and unstyled output). One color. See [Background and text color](#background-and-text-color). |

### Code slots

Place these keys inside `syntax`. They color code blocks in replies and shell commands in tool calls:

| Slot | Description |
| --- | --- |
| `keyword` | Language keywords. |
| `string` | Strings. |
| `number` | Numbers. |
| `constant` | Literals such as `true`, `null`, and `None`. Inherits `number` when set and `constant` is omitted. |
| `comment` | Comments. |
| `function` | Command names in shell commands, and called names in code. |
| `variable` | `$VAR`, `${VAR}`, and `~` in shell commands. |
| `operator` | `&&`, redirects, pipes, and glob stars in shell commands. |
| `type` | PascalCase names in code. |
| `punctuation` | Brackets, commas, semicolons, dots, and colons in code. |

## Check a theme

Run `fx theme check` to validate a theme the same way fx loads it. Each output line names the key, value, problem, and closest matching slot:

```bash
fx theme check midnight
```

```text
~/.fx/themes/midnight.json
  error    type "dusk" must be "dark" or "light"
  warning  colors.lnk is not a key fx reads, so fx ignores it; did you mean link?
  error    colors.warning "#D29922CC" has an alpha part, which fx's own format does not take
midnight does not load: 2 errors, 1 warning
```

Pass a theme name to check `~/.fx/themes/name.json` along with its `-dark` or `-light` sibling. Pass a path containing `/` or ending in `.json` to check a single file anywhere.

Errors prevent loading; unknown keys produce warnings only. `fx theme check` exits `0` when the theme loads (including with warnings, shipped themes, or `light`/`dark`), `1` when loading fails or the theme doesn't exist, and `2` on invalid arguments. Add `--json` for JSON output.

For inline editor completion and validation, add `"$schema": "https://fx.sh/schemas/theme.json"` to your file. Run `fx theme schema` to print the exact schema for your installed version.

## Background and text color

Set top-level `background` and `colors.foreground` to override the terminal's own window background and default text color while fx runs. This example (`~/.fx/themes/xmas.json`) uses a dark green background with cream text:

```json
{
  "$schema": "https://fx.sh/schemas/theme.json",
  "type": "dark",
  "background": "#0B3D0B",
  "colors": {
    "foreground": "#F5F5DC",
    "link": "#FFD700",
    "accent": "#E53935"
  }
}
```

fx sends OSC 11 (background) and OSC 10 (foreground) while the theme is active, then restores your terminal with OSC 111 and OSC 110 when you switch away, suspend with **Ctrl+Z**, or exit cleanly in interactive fx or `fx ask`. If fx is killed without cleanup (for example, `kill -9`), run `reset` to restore your terminal colors.

When a theme sets `background`, its `type` controls the active mode. fx tints prompt cards from that background, sets [`COLORFGBG`](#the-mode-for-programs) for child programs to match, and displays single-mode themes in terminals of either mode (paired `-dark` and `-light` files still follow the terminal).

fx ignores its own background when detecting terminal mode, including tmux light/dark reports emitted from the pane background, and resumes detection once it restores the terminal. `fx theme show` displays the active background, such as `mode dark, with background #0b3d0b`.

## Light and dark variants

fx applies a named theme only when its `type` matches the terminal's mode, without inverting or adjusting mismatched themes. When modes differ and the name ends in `-dark`, `-light`, `_dark`, or `_light`, fx looks for the opposite sibling (for example, `github-dark` pairs with `github-light`).

If no sibling matches, a theme that sets `background` still loads using its own `type`. Otherwise, fx falls back to the built-in palette for the terminal's mode. Paired files switch automatically when your terminal changes mode; `light` and `dark` stay fixed.

### How fx knows the terminal's mode

When `theme` is `fx` or a theme name, fx queries the terminal's background color at startup. If the terminal doesn't respond, fx reads `COLORFGBG`, defaulting to dark when it's unset. Setting `light` or `dark` skips the query.

`fx theme show` never queries the terminal. It reports the terminal mode only when `light` or `dark` fixes it or `COLORFGBG` is set.

### The mode for programs

Child programs that the agent runs receive `COLORFGBG=15;0` on dark backgrounds and `COLORFGBG=0;15` on light backgrounds. When a theme sets `background`, its `type` determines that value; otherwise the terminal's mode does. If fx doesn't know the terminal's mode (or skipped querying because `theme` or `FX_THEME` is `light` or `dark`), child programs inherit their existing `COLORFGBG`.

## Your terminal's theme and fx's theme

Your terminal's theme (in Ghostty, iTerm2, or another emulator) colors your shell and every program inside it. In the fx app, that terminal theme lives in `~/.fx/app/themes` and `~/.fx/app/config`.

Your fx `theme` setting layers on top only while fx runs, and clears when fx exits or suspends with **Ctrl+Z**. Set `theme` to `off` to let your terminal's theme show through fx as well.

## Use a VS Code theme

Save a VS Code color theme in `~/.fx/themes/` (for example, `github-dark.json`) and activate it with `fx theme set github-dark`. fx detects VS Code themes when a file has a `tokenColors` array or a `colors` key containing a period, such as `editor.background`.

Strip comments and trailing commas before saving, because fx parses strict JSON. fx also doesn't follow `include`, so save a merged copy for inherited themes.

fx maps VS Code workbench colors using the first defined key in each row. Below, "editor foreground" means `editor.foreground`, then `foreground`.

| fx slots | VS Code colors |
| --- | --- |
| `link` | `textLink.foreground` only. Without it, links keep the built-in color. |
| `inline_code` | `terminal.ansiCyan`, then editor foreground. |
| `green`, `red` | `terminal.ansiGreen` and `terminal.ansiRed`. |
| `task_completed` | `terminal.ansiGreen`, then editor foreground. |
| `diff_added`, `diff_added_marker` | `editorGutter.addedBackground`, then `terminal.ansiGreen`. |
| `diff_removed`, `diff_removed_marker` | `editorGutter.deletedBackground`, then `terminal.ansiRed`. |
| `diff_added_word` | Background of `diffEditor.insertedTextBackground`, then `diffEditor.insertedLineBackground`. |
| `diff_removed_word` | Background of `diffEditor.removedTextBackground`, then `diffEditor.removedLineBackground`. |
| `warning` | `editorWarning.foreground`, then `terminal.ansiYellow`. |
| `divider` | `editorLineNumber.foreground`, then `panel.border`. |
| `dim` | `editorLineNumber.foreground`, then editor foreground. |
| `statusline` | `statusBar.foreground`, then editor foreground. |
| `tool_stdout` | `terminal.foreground`, then editor foreground. |
| `tool_stderr` | `editorWarning.foreground`, `terminal.foreground`, then `editor.foreground` (no fallback to `foreground`). |
| `approval_button_inactive` | `editor.lineHighlightBackground` behind editor foreground. |
| `accent` | `focusBorder`, then `button.background`. Without either, inherits `permission_auto`. |
| `agent_1` to `agent_6` | `terminal.ansiBlue`, `terminal.ansiMagenta`, `terminal.ansiCyan`, `terminal.ansiYellow`, `terminal.ansiGreen`, `terminal.ansiRed`. |
| `hint`, `tag`, `subtitle`, `selected_completion`, `system_notice_label`, `system_notice_text`, `permission_auto`, `user_card_marker`, `user_card_accent` | Editor foreground. |

VS Code themes never set `background`, `foreground`, or `rule`, so your terminal keeps its own window background and default text color.

Code slots and three Markdown slots come from `tokenColors`:

| Slot | Scope |
| --- | --- |
| `keyword` | `keyword` |
| `string` | `string` |
| `number` | `constant.numeric` |
| `constant` | `constant.language` |
| `comment` | `comment` |
| `function` | `entity.name.function` |
| `variable` | `variable` |
| `operator` | `keyword.operator` |
| `type` | `entity.name.type` |
| `punctuation` | `punctuation` |
| `heading` | `markup.heading` |
| `quote` | `markup.quote` |
| `list_marker` | `punctuation.definition.list` |

Exact scope matches beat prefix matches, and later entries win ties. fx skips compound scopes (containing a space), preserves bold and italic from `fontStyle`, and blends alpha colors over `editor.background`.

Unmapped slots keep the built-in color, so some parts stay gray. Add a `colors` entry for a missing slot, or write an fx theme file. VS Code `type` accepts `light`, `dark`, `hc`, or `hc-light` (any other value is invalid). When `type` is omitted, fx checks the brightness of `editor.background`, defaulting to dark if absent.

## Troubleshoot a theme

Start with `fx theme check theme-name` to see every error by key. When fx can't load a theme, it explains why and preserves your current colors:

| Surface | Behavior |
| --- | --- |
| Startup (`settings.json` or `FX_THEME`) | Falls back to the built-in palette and prints the reason once. |
| `/theme` picker | Lists broken files at the end with the reason (such as `your file is not valid JSON`). Selecting one keeps the active theme. |
| Live edit to active file | Keeps the active theme and names the file to fix. |
| `fx theme set` | Exits without saving on error (printing the first problem), and warns about ignored keys when saving succeeds. |
| `fx doctor themes` | Lists every broken theme file and every file with ignored keys. |
| `fx ask` | Prints the load failure reason as a notice in its output. |

If fx shows its built-in palette with no message, the theme's `type` doesn't match your terminal's mode, no `-dark`/`-light` sibling fits, and the file sets no `background`. Remember that fx theme files without `type` default to `dark`. Run `fx theme show` to confirm the detected mode.

To log theme resolution decisions and fallbacks, enable the `theme` trace scope:

```bash
FX_TRACE_LOG=/tmp/fx-theme.log FX_TRACE_SCOPES=theme fx
```

Each line starts with a timestamp and `[theme]`. Clean loads produce no startup trace lines.

| Trace line | Meaning |
| --- | --- |
| `custom_theme_load_failed name=<name> err=ThemeNotFound` | No theme with that name exists. |
| `custom_theme_load_failed name=<name> err=InvalidName` | Name contains a disallowed character or exceeds 64 characters. |
| `custom_theme_load_failed name=<name> problem=<problem>` | File failed to load (`not_json`, `not_a_theme`, `too_large`, `not_a_file`, `unreadable`, or `dangling_link`). |
| `theme_variant_fallback name=<name> terminal_light=<true\|false>` | Theme `type` didn't match terminal mode, no sibling fit, and no `background` was set. |
| `theme_variant_swapped from=<name> to=<sibling>` | Switched to the matching sibling file. Not a failure. |
| `theme_variant_kept name=<name> reason=own_background` | Loaded despite a mode mismatch because the file sets `background`. Not a failure. |

---

[Browse all fx documentation](https://fx.sh/llms.txt)
