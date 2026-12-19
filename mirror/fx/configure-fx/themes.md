---
title: "Themes"
description: "Change the colors fx uses with a theme fx ships, a theme file of your own, a VS Code theme, or your terminal's own colors."
canonical_url: https://fx.sh/docs/configure-fx/themes
markdown_url: https://fx.sh/docs/configure-fx/themes.md
latest_stable: v0.0.21
---

# Themes

By default, fx draws its interface and code in shades of gray with blue links, and it shows diffs without green or red. A theme changes these colors, and a theme file can also set the terminal's background and default text color while fx runs. Choose a theme fx ships, use your terminal's own colors, or load a theme file that you write or take from VS Code.

fx's own colors come in a dark and a light version. fx also ships [four named themes](https://fx.sh/themes), `geist`, `breadbin`, `dotmatrix`, and `beige`, each with a dark and a light version. Every other theme comes from a file that you add, as described in [Add a theme](#add-a-theme), or from a mod you enabled.

## Choose a theme

In a session, type `/theme` and a space to see every theme you can pick: `off`, `fx`, the themes fx ships, your theme files, and your mods' themes, with the current one marked. Pick one, or type its name:

```bash
/theme geist
```

`/theme` applies the theme at once and saves it as the `theme` setting. You can also set `theme` in `~/.fx/settings.json`, or run `fx theme set` from a terminal:

```bash
fx theme set github-dark
```

`fx theme set` checks the name before it saves the theme in `~/.fx/settings.json` for every workspace. A name no theme has, or a theme file that doesn't load, exits with an error that lists the choices or says what is wrong, and changes nothing. `fx config set theme github-dark` does the same.

`theme` takes one of these values:

| Value | Result |
| --- | --- |
| Not set, or `"fx"` | fx's own colors. fx follows the terminal's light or dark mode and switches when the terminal does. |
| `"light"` or `"dark"` | fx's own light or dark colors, whatever the terminal's mode. |
| `"off"` | Your terminal's own colors: its text color and its 16 palette colors, with no fills. Your terminal's color scheme shows through. |
| A name, such as `"geist"` or `"github-dark"` | A theme fx ships, or `~/.fx/themes/github-dark.json`, a file you add. Leave off `.json`. |

A running fx follows a change that another terminal or an edit to `settings.json` makes within a few seconds, unless `FX_THEME` is set. Run `fx config unset theme` to return to the default. To try a theme for one run, set `FX_THEME`, which takes the same values and overrides the setting:

```bash
FX_THEME=github-dark fx
```

A project's `.fx.json` can't set a theme. Setting `NO_COLOR` turns color off whatever the theme says, and `/theme` says so; see [environment variables](https://fx.sh/docs/configure-fx/configuration.md#environment-variables).

Setting `light`, `dark`, or `off`, or naming a theme, also turns on green and red line numbers and signs in diffs. With no theme set, fx draws diffs in gray.

## See themes from a terminal

`fx theme` shows and chooses themes from a terminal or a script, with no session:

| Command | Result |
| --- | --- |
| `fx theme` or `fx theme list` | Every theme `/theme` offers, with the one in use marked. A theme file that doesn't load is listed with why. |
| `fx theme show` | The `theme` value and where it is set (`FX_THEME`, `~/.fx/settings.json`, or the default), the theme whose colors show and its file, the theme's light or dark mode and its background, and the terminal's mode with how fx knows it. |
| `fx theme check <name\|path>` | Every problem in a theme's files. See [Check a theme](#check-a-theme). |
| `fx theme set <name>` | Checks the theme and saves it as the `theme` setting. See [Choose a theme](#choose-a-theme). |
| `fx theme schema` | The JSON Schema for a theme file. See [Check a theme](#check-a-theme). |

Add `--json` to `list`, `show`, `check`, or `set` for output a script can read. `fx theme schema` prints JSON already, so it doesn't take `--json`.

## Add a theme

fx loads named themes from `~/.fx/themes/`. Save a theme file there as `<name>.json`, then pick it in `/theme` or set `theme` to `<name>`. A name has 1 to 64 letters, digits, hyphens, underscores, or periods, and the file can be up to 1 MiB. `off`, `fx`, `light`, and `dark` are not names you can use. A file with the name of a theme fx ships, such as `geist.json`, replaces that theme.

fx reads two file formats and detects which one a file uses:

- fx's own format, described in [Write a theme](#write-a-theme).
- VS Code color themes, described in [Use a VS Code theme](#use-a-vs-code-theme).

A file you add shows in `/theme` the next time you type it, with no restart. When you edit the file of the theme fx is showing, fx draws it again within a few seconds. A file can be a link to a theme file somewhere else.

## Write a theme

This file, saved as `~/.fx/themes/midnight.json`, changes links, inline code, warnings, diffs, and code colors:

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

Select it with `fx theme set midnight`.

Every key is optional. A slot that the file leaves out keeps the built-in color for the file's `type`, so a short file changes only what it names. A key fx doesn't read, such as a misspelled slot, doesn't stop the file from loading: fx ignores it, and [`fx theme check`](#check-a-theme) names it with the slot you may have meant.

| Key | Value |
| --- | --- |
| `$schema` | `"https://fx.sh/schemas/theme.json"`, so your editor can check the file. fx doesn't read it. |
| `type` | `"dark"` or `"light"`, in any case. Default: `"dark"`. Selects the built-in theme that supplies omitted slots and the terminal mode the theme is for. See [Light and dark variants](#light-and-dark-variants). |
| `name` | A name for the theme, as a string that isn't empty. `/theme` and the `theme` setting use the file's name, not this one. |
| `background` | The terminal's background while the theme shows, as `"#RGB"` or `"#RRGGBB"`. See [Background and text color](#background-and-text-color). |
| `colors` | An object that maps interface slots to colors. |
| `syntax` | An object that maps code slots to colors, or `false` to turn syntax highlighting off. |

### Colors

A color is a hex string such as `"#58A6FF"` or `"#5AF"`, or an object with these fields:

| Field | Value |
| --- | --- |
| `fg` | Text color as a hex string. |
| `bg` | Background color as a hex string. |
| `bold` | `true` or `false`. |
| `italic` | `true` or `false`. |

An object needs `fg` or `bg`. An fx theme file can't use hex colors with an alpha channel, such as `"#58A6FFCC"`. A fully opaque `"#58A6FFFF"` is the same as `"#58A6FF"`. In a terminal without 24-bit color, fx uses the nearest of the 256 standard terminal colors.

Several slots are bold in the built-in themes. A plain hex string sets only the color and drops the bold, so write `{ "fg": "#58A6FF", "bold": true }` to keep it.

`foreground`, `diff_added_marker`, and `diff_removed_marker` each take one color: a hex string, or an object with only `fg`.

### Interface slots

Put these in `colors`.

| Slot | Colors |
| --- | --- |
| `link` | Links in replies. |
| `inline_code` | Inline code in replies. |
| `heading` | Markdown headings in replies. Without it, headings keep the text color, with the bold, underline, or dim of their level. |
| `quote` | The rail of a quote in replies. |
| `list_marker` | List markers in replies. |
| `rule` | Horizontal rules in replies. |
| `task_completed` | The marker on completed task-list items in replies. |
| `dim` | Secondary text, such as unchanged lines in a diff. |
| `hint` | Hint text, such as the welcome message and the note after a cancelled tool call. |
| `statusline` | The status line and detail rows in approval panels. |
| `divider` | Rules and separators in menus and review screens. |
| `tag` | Titles in approval panels. Bold by default. |
| `subtitle` | Subtitles in menus. Bold by default. |
| `selected_completion` | The selected entry in a menu. Bold by default. |
| `approval_button_inactive` | The highlight behind the selected row in pickers, such as the `@` file finder. |
| `system_notice_label` | The label of a system notice. Bold by default. |
| `system_notice_text` | The text of a system notice. |
| `warning` | Warnings, and cancelled or deferred tool calls. |
| `green` | Success notices. |
| `red` | Error notices. |
| `diff_added`, `diff_removed` | The text of added and removed lines in a diff. |
| `diff_added_word`, `diff_removed_word` | The changed part of an added or removed line that pairs with a line of the other kind. Without them, the whole line keeps its diff color. |
| `diff_added_marker`, `diff_removed_marker` | The line numbers and signs of added and removed lines. Each takes one color. Shown only when a theme is selected. |
| `permission_auto` | The `auto` permission mode in the status line. |
| `accent` | The activity marker while fx works. A theme that sets `permission_auto` and not `accent` gives the marker the `permission_auto` color. |
| `user_card_marker` | The rail beside your prompts in the transcript. |
| `user_card_accent` | Accents in your prompt cards. |
| `agent_1`, `agent_2`, `agent_3`, `agent_4`, `agent_5`, `agent_6` | Six colors that tell agents apart. fx picks one by the agent's name. |
| `tool_stdout`, `tool_stderr` | Standard output and standard error lines in expanded command output. |
| `foreground` | The terminal's default text color while the theme shows: reply text, and all other text fx writes with no color of its own. Takes one color. See [Background and text color](#background-and-text-color). |

### Code slots

Put these in `syntax`. They color code blocks in replies and shell commands in tool calls.

| Slot | Colors |
| --- | --- |
| `keyword` | Language keywords. |
| `string` | Strings. |
| `number` | Numbers. |
| `constant` | Literals such as `true`, `null`, and `None`. A theme that sets `number` and not `constant` gives them the `number` color. |
| `comment` | Comments. |
| `function` | Command names in shell commands, and names called in code. |
| `variable` | `$VAR`, `${VAR}`, and `~` in shell commands. |
| `operator` | `&&`, redirects, pipes, and glob stars in shell commands. |
| `type` | PascalCase names in code, which most languages use for types. |
| `punctuation` | Brackets, commas, semicolons, dots, and colons in code. |

## Check a theme

`fx theme check` reads a theme the way fx loads it and lists every problem in its files. Each line names the key, the value, why fx can't use it, and the slot you may have meant:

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

Give a name to check `~/.fx/themes/<name>.json`, or a mod's theme of that name, together with its `-dark` or `-light` sibling. Give a path, which contains a `/` or ends in `.json`, to check one file anywhere. An error stops the file from loading. A key fx doesn't read is a warning, and the file loads without it.

`fx theme check` exits with status 0 when the theme loads, even with warnings, and for a theme fx ships or a value such as `light`, which has no file to check. It exits with status 1 when the theme doesn't load or no theme has that name, and with status 2 when the command is used wrongly. Add `--json` for the same report as JSON.

To check a file as you write it, add `"$schema": "https://fx.sh/schemas/theme.json"` at the top. An editor that reads JSON Schema then completes slot names and marks a key or a color fx can't use. `fx theme schema` prints the same schema for the fx you run.

## Background and text color

A theme file can set the two colors the terminal draws by itself: `background` at the top level, and `foreground`, the default text color, in `colors`. This file, `~/.fx/themes/xmas.json`, gives fx a dark green background with cream text:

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

While the theme shows, fx sets the terminal's background with the OSC 11 escape sequence and its text color with OSC 10, so the whole window takes the theme's colors. fx gives the terminal its own colors back, with OSC 111 and OSC 110, when you switch to a theme without them, when you press Ctrl+Z, and on every exit that fx handles, in an interactive session and in `fx ask`. A process that ends with no chance to clean up, such as after `kill -9`, leaves the theme's colors until the terminal's next reset, such as the one the `reset` command sends.

While fx shows its own background, the theme's `type` is the mode. fx shades the fill behind your messages from the theme's background, and the programs the agent runs get the theme's mode, as described in [The mode for programs](#the-mode-for-programs). A file for one mode that sets a background shows in a terminal of either mode, so `xmas.json`, a dark theme, also shows in a light terminal. A `-dark` and `-light` pair still picks the file for the terminal's mode.

fx doesn't read its own background as the terminal's. Inside tmux, which reports a light or dark change from the pane's background, fx ignores those reports while it shows its own background. When fx gives the background back, it reads the terminal's mode again.

`fx theme show` names the background of the theme that shows, as in `mode dark, with background #0b3d0b`.

## Light and dark variants

fx applies a named theme only when the theme's `type` matches the terminal's current mode. A dark theme in a light terminal is not adjusted or inverted. If the types differ, fx looks for a sibling file. For a name that ends in `-dark`, `-light`, `_dark`, or `_light`, fx tries the same name with the opposite ending, so `github-dark` pairs with `github-light`. When no sibling matches, a file that sets `background` still shows, with its own `type` as the mode. Otherwise fx uses the built-in theme for the terminal's mode.

fx checks again when the terminal switches between light and dark, so a pair of files follows your terminal. A theme set to `light` or `dark` doesn't follow it.

### How fx knows the terminal's mode

When `theme` is `fx` or a theme name, fx asks the terminal for its background color at startup to learn whether it is light or dark. If the terminal doesn't answer, fx reads `COLORFGBG` when it is set, and otherwise shows dark colors. `light` and `dark` fix the mode, so fx doesn't ask.

`fx theme show` says which mode the theme shows in and how fx knows the terminal's mode. It runs without asking the terminal, so it knows the terminal's mode only when `light` or `dark` fixes it or `COLORFGBG` gives it.

### The mode for programs

Programs that the agent runs, such as shell commands, get `COLORFGBG` set to `15;0` when the background you see is dark and `0;15` when it is light, so a program that reads it can choose matching colors. The background you see is the theme's while a theme sets `background`, and the terminal's otherwise. When fx doesn't know the terminal's mode, because the terminal didn't answer and `COLORFGBG` isn't set, or because the `theme` setting or `FX_THEME` is `light` or `dark` and fx didn't ask, programs keep the `COLORFGBG` they inherit.

## Your terminal's theme and fx's theme

Two themes color what you see. Your terminal's own theme, such as the colors you set in Ghostty or iTerm2, colors your shell and every program in the terminal. In the fx app, that terminal theme is in `~/.fx/app/themes` and `~/.fx/app/config`. fx's theme, the `theme` setting and the files in `~/.fx/themes/`, colors only what fx draws, and it sits on top of the terminal's theme while fx runs. When fx exits or you press Ctrl+Z, the terminal shows its own theme again.

To change the colors of your shell and other programs, change the terminal's theme. To change how fx looks, including its background, use an fx theme. Set `theme` to `off` to let the terminal's theme show through fx too.

## Use a VS Code theme

fx reads a VS Code color theme as it is. Save the theme's JSON file in `~/.fx/themes/`, for example as `github-dark.json`, and set `theme` to its name. fx treats a file as a VS Code theme when it has a `tokenColors` array, or a `colors` object with a key that contains a period, such as `editor.background`.

Before you save the file, remove any comments and trailing commas. fx reads strict JSON. fx doesn't follow `include`, so if a theme inherits from another file, save a merged copy.

fx maps the theme's workbench colors onto its own slots. In this table, the editor foreground is `editor.foreground`, then `foreground`. Each row uses the first key that the theme defines.

| fx slots | VS Code colors |
| --- | --- |
| `link` | `textLink.foreground` only. Without it, links keep the built-in color. |
| `inline_code` | `terminal.ansiCyan`, then the editor foreground. |
| `green`, `red` | `terminal.ansiGreen` and `terminal.ansiRed`. |
| `task_completed` | `terminal.ansiGreen`, then the editor foreground. |
| `diff_added`, `diff_added_marker` | `editorGutter.addedBackground`, then `terminal.ansiGreen`. |
| `diff_removed`, `diff_removed_marker` | `editorGutter.deletedBackground`, then `terminal.ansiRed`. |
| `diff_added_word` | A background of `diffEditor.insertedTextBackground`, then `diffEditor.insertedLineBackground`. |
| `diff_removed_word` | A background of `diffEditor.removedTextBackground`, then `diffEditor.removedLineBackground`. |
| `warning` | `editorWarning.foreground`, then `terminal.ansiYellow`. |
| `divider` | `editorLineNumber.foreground`, then `panel.border`. |
| `dim` | `editorLineNumber.foreground`, then the editor foreground. |
| `statusline` | `statusBar.foreground`, then the editor foreground. |
| `tool_stdout` | `terminal.foreground`, then the editor foreground. |
| `tool_stderr` | `editorWarning.foreground`, then `terminal.foreground`. |
| `approval_button_inactive` | `editor.lineHighlightBackground` behind the editor foreground. |
| `accent` | `focusBorder`, then `button.background`. Without either, the `permission_auto` color. |
| `agent_1` to `agent_6` | `terminal.ansiBlue`, `terminal.ansiMagenta`, `terminal.ansiCyan`, `terminal.ansiYellow`, `terminal.ansiGreen`, and `terminal.ansiRed`. |
| `hint`, `tag`, `subtitle`, `selected_completion`, `system_notice_label`, `system_notice_text`, `permission_auto`, `user_card_marker`, `user_card_accent` | The editor foreground. |

A VS Code theme doesn't set `background`, `foreground`, or `rule`, so fx leaves the terminal's own background and text color as they are.

Code colors and three Markdown slots come from the theme's `tokenColors`. For each slot, fx picks the best matching entry for these scopes:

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

An exact scope beats a prefix match, and a later entry beats an earlier one with the same match. fx skips compound scopes, which contain a space, and it keeps bold and italic from `fontStyle`. Colors with an alpha channel are blended over `editor.background`.

A slot that the theme doesn't map keeps the built-in color, so parts of fx stay gray. To change one, copy the file and add a `colors` entry for it, or write a fx theme file instead.

The theme's `type` can be `light`, `dark`, `hc`, or `hc-light`, and any other value makes the theme invalid. Without `type`, fx reads the brightness of `editor.background`, and treats the theme as dark when that color is missing.

## Troubleshoot a theme

Start with `fx theme check <name>`, which names every problem by its key, as described in [Check a theme](#check-a-theme). When fx can't use the theme you chose, it also says why and keeps your colors:

- At startup, when `settings.json` or `FX_THEME` names a theme this fx doesn't have, or one whose file doesn't load, fx shows its own colors and says so once.
- `/theme` lists a file that doesn't load at the end, with why, such as `your file is not valid JSON`. Picking it keeps the theme you have.
- When an edit breaks the file of the theme fx is showing, fx keeps that theme's colors and says which file to fix.
- `fx theme set` refuses a theme whose file doesn't load, with its first problem, and says when a theme it saves has keys fx ignores.
- `fx doctor themes` lists every theme file that doesn't load, every file with keys fx ignores, and every theme name that two mods both define.
- `fx ask` shows the same reason as a notice in its output.

If fx shows its own colors with no message, the theme's `type` doesn't match your terminal's mode, no `-dark` and `-light` pair fits, and the file sets no `background`. An fx theme file without `type` counts as dark. `fx theme show` names the mode fx sees.

To see why fx skipped a theme, write the theme trace to a file and read it:

```bash
FX_TRACE_LOG=/tmp/fx-theme.log FX_TRACE_SCOPES=theme fx
```

Each line starts with a timestamp and `[theme]`. At startup, fx writes nothing when it uses the theme as it is. These lines explain a fallback or a switch:

| Trace line | Meaning |
| --- | --- |
| `custom_theme_load_failed name=<name> err=ThemeNotFound` | No theme by that name exists. |
| `custom_theme_load_failed name=<name> err=InvalidName` | The name has a character that fx doesn't allow, or is longer than 64 characters. |
| `custom_theme_load_failed name=<name> problem=<problem>` | The file doesn't load. `<problem>` is `not_json`, `not_a_theme`, `too_large`, `not_a_file`, `unreadable`, or `dangling_link`. |
| `theme_variant_fallback name=<name> terminal_light=<true or false>` | The theme's `type` doesn't match the terminal's mode, no sibling file fits, and the file sets no `background`. |
| `theme_variant_swapped from=<name> to=<sibling>` | fx switched to the sibling file for the terminal's mode. This isn't a failure. |
| `theme_variant_kept name=<name> reason=own_background` | The theme's `type` doesn't match the terminal's mode, and fx shows it anyway because it sets `background`. This isn't a failure. |

---

[Browse all fx documentation](https://fx.sh/llms.txt)
