---
title: "Keyboard shortcuts"
description: "Reference for keyboard shortcuts in the interactive shell."
canonical_url: https://fx.sh/docs/using-fx/keyboard-shortcuts
markdown_url: https://fx.sh/docs/using-fx/keyboard-shortcuts.md
latest_stable: v0.0.21
---

# Keyboard shortcuts

Use these shortcuts inside the interactive shell opened by `fx`. For commands starting with `/`, see [slash commands](https://fx.sh/docs/using-fx/slash-commands.md).

On Linux, press `alt` wherever this page lists `option`. Shortcuts using `cmd` work only in terminals that forward `cmd` key presses to fx; many terminals reserve keys such as `cmd+c` for their own copy and paste.

## Control fx

| Shortcut | Action |
| --- | --- |
| `escape` twice | Interrupt fx while it works or retries. File changes and commands that already ran stay in place. The footer shows `esc again to interrupt` after the first press. |
| `ctrl+c` | Clear your draft. With an empty draft, stop what fx is doing. |
| `ctrl+c` twice | Exit fx. The footer shows `press ctrl+c again to exit` for 3 seconds after the first press. |
| `ctrl+d` | Exit fx when your draft is empty and fx is idle. Otherwise, delete the character after the cursor. |
| `ctrl+z` | Suspend fx and return to your shell. Run `fg` to resume. |
| `ctrl+o` | Open or close [Full detail](#full-detail). |
| `ctrl+x` | Open the [agent list](https://fx.sh/docs/using-fx/instances.md#switch-between-instances) when another agent is open, even with a draft, to switch to a [subagent](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent) or another [instance](https://fx.sh/docs/using-fx/instances.md). Press again to return. |
| `ctrl+p` | Open or close the model picker without losing your draft. |
| `ctrl+t` | Cycle the current model's [reasoning effort](https://fx.sh/docs/configure-fx/models.md#reasoning-effort) from `default` through each level and back. |
| `shift+tab` | Cycle the [permission mode](https://fx.sh/docs/configure-fx/permissions.md) through `ask`, `auto`, and `full-access`. |
| `cmd+r` | Open saved sessions from every workspace. Send or clear your draft first. |
| `ctrl+g` | Reload fx when the footer shows `update ready: ctrl+g to reload`. If a turn is running, fx waits to restart; press `ctrl+g` again to cancel the waiting restart. fx also restarts once idle. |
| `ctrl+l` | Redraw the screen. |
| `escape` | End a request waiting on you, such as `Out of credits` or `Not sent: ... · Enter to send again, ↑ to edit, Esc to stop`. |
| `enter` | Resend a request when fx asks first, such as `Not sent: ... · Enter to send again, ↑ to edit, Esc to stop`. |

If a turn crashes fx three times, fx stops it automatically and prints `This turn crashed fx three times, so fx stopped it. Send a message to go on.` without waiting for `enter` or `escape`.

## Write a prompt

| Shortcut | Action |
| --- | --- |
| `enter` or `ctrl+enter` | Send your prompt. While fx works, the prompt [steers](https://fx.sh/docs/using-fx/working-with-fx.md#steering) the active task. |
| `shift+enter`, `option+enter`, or `ctrl+j` | Insert a newline. |
| `\`, then `enter` | Replace the backslash with a newline. Works in every terminal. |
| `@` | Choose a file or folder to include. On a folder, `tab` opens it to list its contents, and `enter` includes the folder itself. |
| `/` | Browse slash commands. |
| `$` | Choose a [skill](https://fx.sh/docs/capabilities/skills.md). |
| `tab` | Complete the highlighted file, command, model, or reasoning effort. |
| `up` or `down` | Move between lines. On the first or last line, move to the start or end of the draft, then browse earlier prompts. |
| `up` (empty draft) | Pull a waiting steering prompt back to edit before fx applies it. |
| `down` (empty draft) | Open the [agent list](https://fx.sh/docs/using-fx/instances.md#switch-between-instances) when another agent is open. |
| `ctrl+n` | Show the next prompt in history. |
| `ctrl+v` | Attach a clipboard image, matching `/paste`. Inside a list searched by typing (such as `/model` or `/skills`), paste clipboard text into the search field. |
| `escape` twice | Clear your draft while fx is idle. The footer shows `esc again to clear` after the first press. |

### Move the cursor

| Shortcut | Action |
| --- | --- |
| `left` or `right`, `ctrl+b` or `ctrl+f` | Move one character. |
| `option+left` or `option+right`, `ctrl+left` or `ctrl+right`, `option+b` or `option+f` | Move one word. |
| `home` or `end`, `ctrl+a` or `ctrl+e`, `cmd+left` or `cmd+right` | Move to the start or end of the line. |
| `option+up` or `option+down` | Move to the previous or next paragraph, separated by blank lines. |
| `ctrl+home` or `ctrl+end`, `cmd+up` or `cmd+down` | Move to the start or end of the draft. |
| `page up` or `page down` | Move through a long draft one page at a time. |

### Select and undo

| Shortcut | Action |
| --- | --- |
| `shift` with a movement key | Select text, such as `shift+left` or `shift+option+right`. Typing replaces the selection. |
| `cmd+a` | Select the whole draft. |
| `cmd+c` | Copy the selection. |
| `cmd+x` | Cut the selection. |
| `cmd+z` or `ctrl+_` | Undo. |
| `cmd+shift+z` | Redo. |

### Delete text

On a Mac keyboard, `backspace` is `delete` and `forward delete` is `fn+delete`.

| Shortcut | Action |
| --- | --- |
| `backspace` or `ctrl+h` | Delete the character before the cursor. |
| `forward delete` or `ctrl+d` | Delete the character after the cursor. |
| `option+backspace` or `ctrl+backspace` | Delete the word before the cursor. Terminals that don't report `ctrl+backspace` separately delete one character. |
| `ctrl+w` | Delete back to the previous space. |
| `option+d`, `option+forward delete`, or `ctrl+forward delete` | Delete the word after the cursor. |
| `ctrl+u` or `cmd+backspace` | Delete to the start of the line. At the start of a line, join it to the line above. |
| `ctrl+k` or `cmd+forward delete` | Delete to the end of the line. At the end of a line, join it to the line below. |
| `ctrl+y` | Paste the text last deleted with `ctrl+w`, `ctrl+u`, `ctrl+k`, `cmd+backspace`, or `cmd+forward delete`. |

## Menus and pickers

These keys apply in lists such as `/model`, `/resume`, `/help`, and `/settings`, and in the suggestion menus opened by `/`, `@`, or `$`.

| Shortcut | Action |
| --- | --- |
| `up` or `ctrl+k` | Move up. |
| `down` or `ctrl+j` | Move down. |
| `enter` | Choose the highlighted item. |
| typing | Filter a list that supports search. |
| `ctrl+v` | Paste clipboard text into the search field in a list searched by typing (such as `/model` or `/skills`). |
| `tab` or `shift+tab` | Switch the category in `/help` and `/settings`, the provider in `/model` and the model list under `/settings`, or the source in `/skills`. In `/resume`, switch between the current workspace and all workspaces. |
| `left` or `right` | Change the highlighted value in `/settings` and `/statusline`. |
| `escape` | Close the list. Inline suggestions for `/`, `@`, and `$`, and the `/model`, `/effort`, `/provider` (and `/login`), and `/copy` lists under the prompt, return when you edit the text. |

### `/usage`

| Shortcut | Action |
| --- | --- |
| `tab`, `shift+tab`, `left`, or `right` | Change the period. |
| `up` or `down` | Select a model. |
| typing | Search the list. |
| `enter` | Show details for the selected model. |
| `ctrl+r` | Refresh. |
| `escape` | Go back from model details and keep the search, or close `/usage` from the table and clear the search. |
| `ctrl+c` | Clear the search and keep the selected model. With an empty search, close `/usage`. |

### `/mcp`

| Shortcut | Action |
| --- | --- |
| typing | Filter servers, or filter tools on a server's screen. |
| `up` or `down` | Move through servers, or through a server's actions and tools. |
| `enter` or `right` | Open the highlighted server, or run the highlighted action (**Log in**, **Log out**, **Approve**, **Reject**, or **Remove**). |
| `left` | Go back a screen. |
| `escape` | Go back a screen, or close the menu from the server list. |
| `ctrl+c` | Close the menu from any screen. |

While a filter has text, `left` and `right` move the cursor inside it; at the end of the filter, `right` acts like `enter`.

Choosing **Remove** or **Reject** asks for confirmation on its own row: `left` picks yes, `right` picks no, `enter` confirms, and any other key answers no. Choosing **Approve** shows what the server connects to or runs; press `enter` to approve or `escape` to cancel.

## Approval prompts

These keys apply when fx asks before running a tool.

| Shortcut | Action |
| --- | --- |
| `1`, `2`, or `3` | Choose that option right away. Each prompt labels its numbers. |
| `up`, `down`, `left`, or `right` | Move between options. While typing a note, `left` and `right` move the cursor inside it. |
| `tab` | Add a note to a yes or no answer, or move to the next option when the prompt takes no note. |
| `enter` | Confirm the highlighted option. |
| `escape` | Cancel the request and stop fx's turn. |
| `ctrl+c` | Answer no without a note. |
| mouse wheel | Scroll a long file review. |

## Questions from fx

These keys apply when fx asks a question with options.

| Shortcut | Action |
| --- | --- |
| `1` to `9` | Choose that option. |
| `up` or `down` | Move between options. |
| `shift+up` or `shift+down` | Move between options while typing an answer. |
| `tab` | Go to the next question. |
| `left` | Go back to the previous question unless you're typing an answer. |
| `enter` | Submit the answer. |
| `escape` | Cancel the questions. If you've typed an answer, press `escape` twice to clear it first. |
| `ctrl+c` | Cancel the questions. |

## Full detail

Full detail displays the conversation with complete command output. Under each response, a gray line records the model call: finish time, model, duration, input and output tokens, and provider ID (such as AI Gateway's gen ID).

Failed calls appear inline with the error and retry wait. Compactions appear on their own line, and each tool shows its runtime. Resumed sessions keep these lines; turns saved by older versions of fx omit them.

Full detail opens on the latest turns. Scrolling up loads earlier turns from disk one context compaction at a time. If earlier turns fail to load, the footer says so and `page up` retries. If a damaged line hides earlier turns, the footer directs you to `fx doctor sessions`, which identifies the session and [recovery command](https://fx.sh/docs/using-fx/sessions/reference.md#recover-interrupted-work).

| Shortcut | Action |
| --- | --- |
| `ctrl+o`, `escape`, or `ctrl+c` | Close Full detail while fx keeps working. |
| `up` or `down`, mouse wheel | Scroll. |
| `page up` or `page down` | Scroll one page. |

## Custom shortcuts

Define personal shortcuts under top-level `shortcuts` in `~/.fx/settings.json` (up to 32 chords, each key at most 64 bytes; workspace entries and `.fx.json` ignore `shortcuts`). Add or remove a binding with `fx config set shortcuts.<chord> <value>` and `fx config unset shortcuts.<chord>`:

```sh
fx config set shortcuts.ctrl+f /fast
```

Chords join modifiers (`ctrl`, `alt`, `shift`, `super`) with `+` and a key; text keys require `ctrl`, `alt`, or `super`. Bound chords override composer editing keys (such as `ctrl+f`) while the composer has focus.

Each chord maps to either an allowed slash command string or a model preset JSON object:

- Allowed slash commands: `/fast`, `/effort`, `/ultrafast`, `/model`, `/status`, `/stats`, `/usage`, `/help`, `/version`, `/credits`, `/statusline`, or `/sound`. Read-only and toggle forms run immediately; others stage a preview, and commands outside this list (such as `/permissions` or `/shell`) are refused.
- Model preset object: JSON with `provider` (a built-in provider), `model`, `effort`, and `fast_mode` (boolean).

If any entry is invalid, fx ignores the entire `shortcuts` map while keeping other settings and any valid shortcuts already loaded in the running session.

Nine chords are reserved and cannot be bound: `ctrl+c`, `ctrl+d`, `ctrl+g`, `ctrl+o`, `ctrl+p`, `ctrl+t`, `ctrl+x`, `ctrl+enter` (submits a prompt), and `alt+enter` (inserts a newline; `option+enter` on macOS).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
