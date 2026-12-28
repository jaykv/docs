# Keybindings

> Learn the default shortcuts for each part of omp and remap the ones you want.

Shortcuts depend on what has focus: the prompt box, the transcript, a picker, or a dialog. This page lists the defaults by place, then shows how to change them.

Inside a session, `/hotkeys` shows the same list with your remaps applied and your platform's key names.

## The shortcuts to learn first

| Key | What it does |
|---|---|
| <kbd>Enter</kbd> | Send the prompt. |
| <kbd>Shift</kbd>+<kbd>Enter</kbd>, <kbd>Ctrl</kbd>+<kbd>J</kbd>, <kbd>Alt</kbd>+<kbd>Enter</kbd> | Insert a new line. |
| <kbd>Esc</kbd> | Close a menu, or interrupt omp while it works. |
| <kbd>Ctrl</kbd>+<kbd>Q</kbd>, <kbd>Ctrl</kbd>+<kbd>Enter</kbd> | Queue a follow-up message for after the current turn. |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | Expand or collapse tool output. |
| <kbd>Ctrl</kbd>+<kbd>R</kbd> | Search your prompt history. |
| <kbd>Shift</kbd>+<kbd>Tab</kbd> | Cycle the thinking level. |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Cycle between your role models. |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Clear the prompt. Press again to quit. |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Quit when the prompt is empty. |

## Prompt box

The **ID** column is the name you use to remap a shortcut. Rows marked *fixed* cannot be remapped.

### Send and steer

| Key | What it does | ID |
|---|---|---|
| <kbd>Enter</kbd> | Send the prompt. | *fixed* |
| <kbd>Shift</kbd>+<kbd>Enter</kbd>, <kbd>Ctrl</kbd>+<kbd>J</kbd> | Insert a new line. <kbd>Alt</kbd>+<kbd>Enter</kbd> also works and is fixed. | `tui.input.newLine` |
| <kbd>Ctrl</kbd>+<kbd>Q</kbd>, <kbd>Ctrl</kbd>+<kbd>Enter</kbd> | Queue a follow-up message. | `app.message.followUp` |
| <kbd>Alt</kbd>+<kbd>Up</kbd>, <kbd>Shift</kbd>+<kbd>Up</kbd> | Pull the last queued message back into the prompt. | `app.message.dequeue` |
| <kbd>Esc</kbd> | Close autocomplete, or interrupt the running turn. | `app.interrupt` |
| <kbd>Esc</kbd> <kbd>Esc</kbd> | With an empty prompt, rewind to an earlier message. Change it with the `doubleEscapeAction` setting (`rewind`, `tree`, or `none`). | *fixed* |
| <kbd>F5</kbd>, <kbd>Alt</kbd>+<kbd>R</kbd> | Retry the last failed turn. | `app.retry` |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Clear the prompt; press again to quit. Press <kbd>Up</kbd> after clearing to get the draft back. | `app.clear` |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Quit when the prompt is empty. With text in the prompt it deletes the next character. | `app.exit` |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> | Suspend omp to the background. Resume with `fg`. | `app.suspend` |

### Edit text

| Key | What it does | ID |
|---|---|---|
| <kbd>Up</kbd>, <kbd>Down</kbd> | Move the cursor. In an empty prompt, browse earlier prompts. | `tui.editor.cursorUp`, `tui.editor.cursorDown` |
| <kbd>Left</kbd>, <kbd>Right</kbd> (<kbd>Ctrl</kbd>+<kbd>B</kbd>, <kbd>Ctrl</kbd>+<kbd>F</kbd>) | Move one character. | `tui.editor.cursorLeft`, `tui.editor.cursorRight` |
| <kbd>Alt</kbd>+<kbd>Left</kbd>, <kbd>Alt</kbd>+<kbd>Right</kbd> (<kbd>Ctrl</kbd>+<kbd>Left</kbd>, <kbd>Ctrl</kbd>+<kbd>Right</kbd>, <kbd>Alt</kbd>+<kbd>B</kbd>, <kbd>Alt</kbd>+<kbd>F</kbd>) | Move one word. | `tui.editor.cursorWordLeft`, `tui.editor.cursorWordRight` |
| <kbd>Home</kbd>, <kbd>Ctrl</kbd>+<kbd>A</kbd> | Go to the start of the line. | `tui.editor.cursorLineStart` |
| <kbd>End</kbd>, <kbd>Ctrl</kbd>+<kbd>E</kbd> | Go to the end of the line. | `tui.editor.cursorLineEnd` |
| <kbd>Ctrl</kbd>+<kbd>W</kbd>, <kbd>Alt</kbd>+<kbd>Backspace</kbd>, <kbd>Ctrl</kbd>+<kbd>Backspace</kbd> | Delete the previous word. | `tui.editor.deleteWordBackward` |
| <kbd>Alt</kbd>+<kbd>D</kbd>, <kbd>Alt</kbd>+<kbd>Delete</kbd>, <kbd>Ctrl</kbd>+<kbd>Delete</kbd> | Delete the next word. | `tui.editor.deleteWordForward` |
| <kbd>Ctrl</kbd>+<kbd>U</kbd> | Delete to the start of the line. | `tui.editor.deleteToLineStart` |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> | Delete to the end of the line. | `tui.editor.deleteToLineEnd` |
| <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Paste back the last deleted text. <kbd>Alt</kbd>+<kbd>Y</kbd> cycles through older deletions. | `tui.editor.yank`, `tui.editor.yankPop` |
| <kbd>Ctrl</kbd>+<kbd>-</kbd> | Undo. | `tui.editor.undo` |
| <kbd>Ctrl</kbd>+<kbd>]</kbd> | Jump forward to the next character you type. <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>]</kbd> jumps backward. | `tui.editor.jumpForward`, `tui.editor.jumpBackward` |
| <kbd>Ctrl</kbd>+<kbd>.</kbd> | Show spelling suggestions. | `tui.editor.spellingSuggestions` |
| <kbd>Tab</kbd> | Complete a path or accept the highlighted suggestion. | `tui.input.tab` |
| <kbd>Ctrl</kbd>+<kbd>G</kbd> | Edit the draft in `$VISUAL` or `$EDITOR`. | `app.editor.external` |
| <kbd>Ctrl</kbd>+<kbd>R</kbd> | Search prompt history. | `app.history.search` |

### Copy and paste

| Key | What it does | ID |
|---|---|---|
| <kbd>Ctrl</kbd>+<kbd>V</kbd> | Paste from the clipboard. An image is attached; otherwise text is pasted. Also <kbd>Cmd</kbd>+<kbd>V</kbd> on macOS and <kbd>Alt</kbd>+<kbd>V</kbd> on Windows. | `app.clipboard.pasteImage` |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>, <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> | Paste text as is, without collapsing a large paste. | `app.clipboard.pasteTextRaw` |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>L</kbd> | Copy the current line of the prompt. | `app.clipboard.copyLine` |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> | Copy the whole prompt. | `app.clipboard.copyPrompt` |

### Characters that start something

These are typed as the first character of the prompt, or inline where noted.

| Type | What it does |
|---|---|
| `/` | Open the [slash command](https://omp.sh/docs/slash) menu. |
| `!` | Run a shell command. `!!` runs it without adding the output to the conversation. |
| `$` | Run Python in the shared kernel. `$$` runs it without adding the output to the conversation. |
| `#` | Open prompt actions: copy, undo, or move the cursor. |
| `#123` | Reference a GitHub issue or pull request by number. |

## Models, thinking, and modes

| Key | What it does | ID |
|---|---|---|
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Cycle forward through your role models (`slow`, `default`, `smol`). | `app.model.cycleForward` |
| <kbd>Shift</kbd>+<kbd>Ctrl</kbd>+<kbd>P</kbd> | Cycle backward. | `app.model.cycleBackward` |
| <kbd>Alt</kbd>+<kbd>P</kbd> | Pick a model for this session only. | `app.model.selectTemporary` |
| <kbd>Alt</kbd>+<kbd>M</kbd> | Open the model picker and assign roles. | `app.model.select` |
| <kbd>Shift</kbd>+<kbd>Tab</kbd> | Cycle the thinking level. | `app.thinking.cycle` |
| <kbd>Ctrl</kbd>+<kbd>T</kbd> | Show or hide thinking blocks. | `app.thinking.toggle` |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> | Toggle plan mode. | `app.plan.toggle` |

## Transcript

| Key | What it does | ID |
|---|---|---|
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | Expand or collapse tool output. | `app.tools.expand` |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> | Cycle how much tool activity is shown: detailed, concise, hidden. | `app.tools.toggleVisibility` |
| <kbd>Alt</kbd>+<kbd>O</kbd> | Tag the links on screen so you can pick one by typing its tag. Press again to browse every link in the transcript. | `app.links.hint` |
| <kbd>Alt</kbd>+<kbd>L</kbd> | Redraw the screen. | `app.display.reset` |

> [!NOTE]
> The keys below work in fullscreen mode (`tui.screen: fullscreen`). In the default inline mode your terminal scrolls the transcript, and these keys go to the prompt box.

| Key | What it does | ID |
|---|---|---|
| <kbd>PageUp</kbd>, <kbd>PageDown</kbd> | Scroll one page. | `app.transcript.pageUp`, `app.transcript.pageDown` |
| <kbd>Ctrl</kbd>+<kbd>Up</kbd>, <kbd>Ctrl</kbd>+<kbd>Down</kbd> | Scroll one line. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Up</kbd> and <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Down</kbd> also work. | `app.transcript.lineUp`, `app.transcript.lineDown` |
| <kbd>Ctrl</kbd>+<kbd>Home</kbd>, <kbd>Ctrl</kbd>+<kbd>End</kbd> | Jump to the start, or to the end and follow new output. | `app.transcript.top`, `app.transcript.bottom` |
| <kbd>Alt</kbd>+<kbd>PageUp</kbd>, <kbd>Alt</kbd>+<kbd>PageDown</kbd> | Jump to the previous or next prompt you sent. | `app.transcript.previousPrompt`, `app.transcript.nextPrompt` |
| <kbd>Alt</kbd>+<kbd>/</kbd> | Find text in the transcript. | `app.transcript.search` |
| <kbd>Alt</kbd>+<kbd>C</kbd>, <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd>, <kbd>Cmd</kbd>+<kbd>C</kbd> | Copy the selected text. | `app.transcript.copySelection` |

## Pickers and menus

Every list uses the same keys: the command menu, model picker, settings, and dialogs.

| Key | What it does | ID |
|---|---|---|
| <kbd>Up</kbd>, <kbd>Down</kbd> | Move the selection. | `tui.select.up`, `tui.select.down` |
| <kbd>PageUp</kbd>, <kbd>PageDown</kbd> | Move one page. | `tui.select.pageUp`, `tui.select.pageDown` |
| <kbd>Enter</kbd> | Confirm. | `tui.select.confirm` |
| <kbd>Esc</kbd>, <kbd>Ctrl</kbd>+<kbd>C</kbd> | Cancel. | `tui.select.cancel` |

Typing filters most lists.

## Resume picker

These keys apply in the session list that `/resume` and `omp --resume` open.

| Key | What it does | ID |
|---|---|---|
| <kbd>Enter</kbd> | Open the selected session. | `tui.select.confirm` |
| <kbd>Tab</kbd> | Switch between sessions for this folder and all projects. | *fixed* |
| <kbd>F2</kbd> | Rename the selected session. | *fixed* |
| <kbd>Alt</kbd>+<kbd>K</kbd> | Pin the selected session to the top. | `app.session.pin` |
| <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>K</kbd> | Unpin it. | `app.session.unpin` |
| <kbd>Backspace</kbd>, <kbd>Delete</kbd> | Delete the selected session, after a confirmation. While you are typing a search, <kbd>Backspace</kbd> edits the search instead. | `app.session.delete` |
| <kbd>Esc</kbd> | Close the picker. | `app.interrupt` |

In the session tree (`/tree`), <kbd>Alt</kbd>+<kbd>Up</kbd> and <kbd>Alt</kbd>+<kbd>Down</kbd> jump between turns, and <kbd>Ctrl</kbd>+<kbd>O</kbd> cycles the filter. See [Session tree](https://omp.sh/docs/session-tree).

## Questions and approvals

| Key | What it does | ID |
|---|---|---|
| <kbd>Ctrl</kbd>+<kbd>Enter</kbd>, <kbd>Ctrl</kbd>+<kbd>Q</kbd> | Approve a pending tool call. <kbd>Esc</kbd> denies it. | `app.approval.approve` |
| <kbd>Alt</kbd>+<kbd>H</kbd> | Shrink a pending question from omp to one line, or bring it back. | `app.ask.hide` |
| <kbd>N</kbd>, <kbd>Alt</kbd>+<kbd>N</kbd> | Add a note to the highlighted answer. | `app.ask.note` |

## Agents

| Key | What it does | ID |
|---|---|---|
| <kbd>Alt</kbd>+<kbd>A</kbd>, <kbd>Ctrl</kbd>+<kbd>S</kbd> | Open the Agent Hub, the view of your subagents. | `app.agents.hub`, `app.session.observe` |
| <kbd>Left</kbd> <kbd>Left</kbd> | With an empty prompt, also opens the Agent Hub. | *fixed* |
| <kbd>Alt</kbd>+<kbd>G</kbd> | Pick one of the session's `local://` scratch files and open it in your editor. | `app.local.open` |
| <kbd>Alt</kbd>+<kbd>I</kbd> | Send the suggested follow-up from a `/btw` answer to the main session. Needs the `btw.inject` setting. | `app.btw.inject` |
| <kbd>Alt</kbd>+<kbd>S</kbd> | Minimize the latest mid-turn aside or, in Tern, `/btw` note to one line, or expand it again. | `app.btw.fold` |

## Voice

| Key | What it does | ID |
|---|---|---|
| Hold <kbd>Space</kbd> | Record while held, transcribe on release. Works when `stt.enabled` is on. A quick tap still types a space. | `app.stt.pushToTalk` |
| Unbound | Start or stop dictation with one press. | `app.stt.toggle` |
| <kbd>Ctrl</kbd>+<kbd>L</kbd> | Start or stop live voice mode, like `/live`. | `app.live.toggle` |

See [Voice](https://omp.sh/docs/voice).

## Change a shortcut

Shortcuts live in their own file, not in your settings file:

```text
~/.omp/agent/keybindings.yml
```

Each line maps an ID from the tables above to one key, a list of keys, or an empty list:

```yaml
# One key
app.plan.toggle: f7

# Several keys
app.message.followUp: [ctrl+q, f6]

# Turn a shortcut off
app.history.search: []
```

Restart omp, then run `/hotkeys` to check the result.

- **A remap replaces the defaults.** List every key you want to keep.
- **Key names are not case-sensitive.** Join keys with `+`: `ctrl+p`, `alt+shift+p`, `shift+enter`. Modifier order does not matter.
- **Modifiers** are `ctrl`, `shift`, `alt`, and `super`. On macOS, `alt` is <kbd>Option</kbd> and `super` is <kbd>Command</kbd>.
- **Named keys** include `enter`, `escape`, `tab`, `space`, `backspace`, `delete`, `home`, `end`, `pageUp`, `pageDown`, the arrows `up` `down` `left` `right`, and `f1` to `f12`. `esc` and `return` also work.
- **Key sequences are not supported.** A shortcut is one key press with modifiers.
- **A named profile** reads the default profile's file first, then its own, which wins line by line.

### Shortcuts with no default key

These actions do nothing until you give them a key.

| ID | What it does |
|---|---|
| `app.session.new` | Start a new session. |
| `app.session.resume` | Open the resume picker. |
| `app.session.tree` | Open the session tree. |
| `app.session.fork` | Fork the session. |
| `app.tree.previousBranch`, `app.tree.nextBranch` | Jump between branches in `/tree`. |
| `app.stt.toggle` | Start or stop dictation. |
| `app.transcript.halfPageUp`, `app.transcript.halfPageDown` | Scroll the fullscreen transcript half a page. |
| `app.transcript.selectLeft`, `selectRight`, `selectUp`, `selectDown`, `selectLineStart`, `selectLineEnd`, `clearSelection` | Change or clear the fullscreen text selection from the keyboard. Each ID starts with `app.transcript.`. |

Example: dictate with a toggle instead of holding <kbd>Space</kbd>.

```yaml
app.stt.pushToTalk: []
app.stt.toggle: ctrl+shift+s
```

## Use Vim keys in the prompt

Vim editing is off by default. Turn on **Vim Editing Mode** in `/settings`, or set `tui.vimMode: true`. The prompt then starts in Insert mode, and <kbd>Esc</kbd> switches to Normal mode. <kbd>Ctrl</kbd> shortcuts, <kbd>Enter</kbd>, and <kbd>Tab</kbd> keep working in every mode.

## Fix a shortcut that does not work

| Symptom | Fix |
|---|---|
| <kbd>Shift</kbd>+<kbd>Enter</kbd> sends instead of adding a line | Your terminal does not report the key. Use <kbd>Ctrl</kbd>+<kbd>J</kbd> or <kbd>Alt</kbd>+<kbd>Enter</kbd>. |
| <kbd>Ctrl</kbd>+<kbd>Enter</kbd> does nothing in Windows Terminal | Use <kbd>Ctrl</kbd>+<kbd>Q</kbd>. |
| <kbd>Ctrl</kbd>+<kbd>V</kbd> does not paste an image on Windows | The terminal takes the key. Use <kbd>Alt</kbd>+<kbd>V</kbd>. |
| <kbd>Alt</kbd>+<kbd>Up</kbd> does nothing in macOS Terminal | Terminal uses <kbd>Option</kbd> to type special characters. Use <kbd>Shift</kbd>+<kbd>Up</kbd>. |
| A remap has no effect | Check that the file is `keybindings.yml` in `~/.omp/agent`, that the ID matches a table above exactly, and that you restarted omp. |
| A key does something else | Another surface has focus. Press <kbd>Esc</kbd> to close it and try again. |
| The key never reaches omp | Your terminal, multiplexer, or desktop uses it. Change that binding or pick another key in omp. |

## Related

- [Slash commands](https://omp.sh/docs/slash): Commands for the same actions
- [Using omp](https://omp.sh/docs/using): The prompt, the transcript, and steering a turn
- [Settings](https://omp.sh/docs/settings): Settings mentioned here, such as `tui.screen` and `tui.vimMode`
- [Voice](https://omp.sh/docs/voice): Set up dictation and live voice
