---
title: "Themes"
description: "Change the colors fx uses with a theme fx ships, a theme file of your own, a VS Code theme, or your terminal's own colors."
canonical_url: https://fx.sh/docs/configure-fx/themes
markdown_url: https://fx.sh/docs/configure-fx/themes.md
latest_stable: v0.0.21
---

# Themes

By default, fx draws its interface and code in shades of gray with blue links, and shows diffs without green or red. Themes change those colors and can optionally set the terminal's background and default text color while fx runs.

fx ships with its own dark and light palettes plus [four named themes](https://fx.sh/themes) (`geist`, `breadbin`, `dotmatrix`, and `beige`), each with dark and light variants. You can also use your terminal's palette or load a theme file of your own.

This preview cycles through sample palettes (`fx-light` and `fx-dark`, which map to the `light` and `dark` settings, plus six sample custom palettes). It doesn't include `geist`, `breadbin`, `dotmatrix`, or `beige`.

## Choose a theme

In a session, type `/theme` and a space to browse available themes. Arrow keys preview each theme live without changing `~/.fx/settings.json` or other sessions; press **Enter** to save or **Esc** to revert.

You can also run `/theme geist` directly inside a session, or set it from a terminal across all workspaces:

```bash
fx theme set geist
```

`fx theme set` and `fx config set theme` validate the theme before saving to `~/.fx/settings.json`. Running sessions pick up changes within a few seconds, and `fx config unset theme` restores the default.

| Value | Result |
| --- | --- |
| Unset, or `"fx"` | Built-in fx palette. Follows your terminal's light or dark mode automatically, with gray diffs. |
| `"light"` or `"dark"` | Built-in fx light or dark palette, fixed regardless of terminal mode. |
| `"off"` | Your terminal's default text color and 16-color palette, with no background fills. |
| `"geist"`, `"breadbin"`, `"dotmatrix"`, `"beige"` | Shipped theme, each with dark and light variants. |

Selecting `light`, `dark`, `off`, or any named theme turns on green and red diff line numbers and signs.

## Custom themes

Save a custom JSON theme or a VS Code theme to `~/.fx/themes/name.json`, then validate it with `fx theme check name`. Read the [themes reference](https://fx.sh/docs/configure-fx/themes/reference.md) for the schema, interface and code slots, VS Code mapping, terminal detection, CLI commands, and troubleshooting.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
