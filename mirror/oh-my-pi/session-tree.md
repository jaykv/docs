# Session tree

> Rewind to an earlier turn, switch branches inside a session, or fork into a separate session without losing prior work.

Every omp session is a tree, not a flat transcript. When you step back to an earlier message and take a different direction, omp keeps the original path intact beside the new one so you can experiment without losing prior work.

To inspect and jump anywhere inside the current session file, run:

```text
/tree
```

## Rewind, branch, tree, or fork?

`/rewind` and `/tree` stay in this session and keep the path you leave as a branch. `/fork` copies the session into a new one:

| You want to… | Use | What happens |
| --- | --- | --- |
| Go back to an earlier turn **in this session** | `/rewind` (alias `/branch`), or <kbd>Escape</kbd> twice on an empty composer | Opens the fullscreen transcript rewind selector; moves back to your pick, keeps the path you leave as a branch, and restores a picked user prompt to the editor. |
| Jump to any entry on any branch **in this session** | `/tree` | Opens the tree navigator; makes the same move as `/rewind` from a map of every branch. |
| Clone the entire current session right now as a checkpoint | `/fork` | Duplicates the current session (tree and artifacts) into a new session and switches to it immediately. |
| Open a fork side by side in a new terminal pane or window | `/fork pane`, `/fork window`, or `/fork tab` | Forks the current session and launches the copy in a new multiplexer or [Tern](https://omp.sh/docs/tern) pane/window. |

Pressing <kbd>Escape</kbd> twice on an empty composer follows `doubleEscapeAction`: `rewind` (default), `tree`, or `none`. Change it in `/settings` under **Interaction → Input**.

## Rewind a transcript (`/rewind` or `/branch`)

Run `/rewind` (or `/branch`), or press <kbd>Escape</kbd> twice with an empty composer. The rewind selector displays your branch with its real transcript cards so you can see exactly where things went sideways.

- <kbd>Up</kbd> / <kbd>Down</kbd>: step through user prompts and assistant replies.
- <kbd>Left</kbd> / <kbd>Right</kbd>: jump between user turns, or step into sibling-branch columns when a turn has a fork.
- <kbd>Ctrl</kbd>+<kbd>O</kbd>: expand or collapse tool cards in place.
- <kbd>f</kbd>: filter turns by keyword (loads full branch history).
- <kbd>a</kbd>: load all earlier history (long branches open on the newest ~600 entries).
- <kbd>Enter</kbd>: rewind this session to the highlighted point.

Selecting a **user prompt** rewinds to just before that prompt and restores the prompt (with its image attachments) into the composer so you can revise and resend it. Selecting an **assistant reply** lands right after that reply with an empty composer.

Rewinding does not start a new session. The path you leave stays in this session as a branch; use `/tree` to revisit it. If omp is still working when you rewind, it stops first.

## Navigate branches in place (`/tree`)

`/tree` shows the entire session as a tree of parent-to-child entries.

```text
• You: Investigate the failing build
  • Assistant: The failure starts in authentication
    ├─ • You: Patch the token refresh path
    │    • Assistant: Tests now pass
    └─ [baseline] You: First check whether the cache is stale
         Assistant: The cache is healthy
```

- A bullet (`•`) marks every entry on the **currently active path**.
- Labels (`[baseline]`) act as bookmarks you can jump to later.
- Very deep indentation compresses automatically so message text stays readable.

### What pressing `Enter` does

- **User message**: moves the active endpoint to just before that message and restores its text and image attachments into an empty composer. Submitting creates a new sibling branch beside the original turn.
- **Assistant message or other entry**: lands immediately on that entry with an empty composer so your next prompt continues from there.
- **Past `ask` question answer**: reopens the original question form; submitting a new answer creates a sibling branch while keeping the old answer intact.
- **Current endpoint**: closes the navigator with **Already at this point** (except a current-leaf `ask` answer, which can still be re-answered).

### Carry context across a branch switch

When `branchSummary.enabled` is `true` (default `false`), switching to another point with <kbd>Enter</kbd> in `/tree` or the rewind selector asks how to handle the path you are leaving:

- **No summary**: continue with only the context on the selected path.
- **Summarize**: attach a generated recap of the abandoned path to the new branch.
- **Summarize with custom prompt**: tell omp what the recap should preserve.

In `/tree`, press <kbd>Shift</kbd>+<kbd>Enter</kbd> to summarize and switch immediately without waiting for the prompt (works even when `branchSummary.enabled` is `false`). Press <kbd>Escape</kbd> while summarization runs to cancel and return to the picker.

### Tree navigation keys and filters

| Key | What it does |
| --- | --- |
| <kbd>Up</kbd> / <kbd>Down</kbd> | Move one visible row (wraps at ends). |
| <kbd>Alt</kbd>+<kbd>Up</kbd> / <kbd>Alt</kbd>+<kbd>Down</kbd> | Jump to the previous or next user/assistant turn. |
| <kbd>PageUp</kbd> / <kbd>PageDown</kbd>, or <kbd>Left</kbd> / <kbd>Right</kbd> | Move one page. |
| <kbd>Home</kbd> / <kbd>End</kbd> | Jump to the first or last visible row. |
| Type text (<kbd>Backspace</kbd> deletes) | Fuzzy-search visible messages, labels, roles, and tool snippets. |
| <kbd>Enter</kbd> | Switch to the highlighted entry. |
| <kbd>Shift</kbd>+<kbd>Enter</kbd> | Summarize the path being left, then switch. |
| <kbd>Shift</kbd>+<kbd>L</kbd> | Add, edit, or clear a label on the highlighted entry (when search is empty). |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> | Cycle filters forward or backward. |
| <kbd>Alt</kbd>+<kbd>D</kbd>, <kbd>Alt</kbd>+<kbd>T</kbd>, <kbd>Alt</kbd>+<kbd>U</kbd>, <kbd>Alt</kbd>+<kbd>L</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> | Jump directly to `default`, `no-tools`, `user-only`, `labeled-only`, or `all`. |
| <kbd>Escape</kbd> / <kbd>Ctrl</kbd>+<kbd>C</kbd> | Clear an active search first, otherwise close `/tree`. |

You can also bind `app.tree.previousBranch` and `app.tree.nextBranch` in `keybindings.yml` (unbound by default) to jump directly between visible branches. Set the initial filter with `treeFilterMode` (default `default`).

## Fork into an independent session (`/fork`)

Run `/fork` to duplicate the entire current session—its tree, history, and artifacts—into a new saved session and switch to it immediately. Unlike `/rewind`, `/fork` does not ask you to pick an earlier turn; it snapshots where you are right now.

- `/fork`: clone and switch in this terminal.
- `/fork pane`: clone and open in a new pane.
- `/fork window` (or `/fork tab`): clone and open in a new window or tab.
- `omp --fork <session-id-or-jsonl>`: fork a saved session from the shell into your current project.

`/fork` requires a saved session (unavailable with `--no-session`) and cannot run while a response is streaming.

## Compaction and recovering from a wrong move

[Compaction](https://omp.sh/docs/context) summarizes what gets sent to the model on one path—it does not flatten the tree or delete the original turns. Navigating to a point before a compaction boundary lets you continue from the uncompacted history.

If you jump to the wrong point in `/tree`, nothing is lost:

**1. Run /tree again**

```text
/tree
```

**2. Find your original path**

Search for distinctive text, or press <kbd>Alt</kbd>+<kbd>L</kbd> to jump to a label you set earlier.

**3. Switch back**

Highlight the endpoint of your original path and press <kbd>Enter</kbd>.

## Settings

| Setting | Default | What it does |
| --- | --- | --- |
| `doubleEscapeAction` | `rewind` | What pressing <kbd>Escape</kbd> twice on an empty composer opens: `rewind`, `tree`, or `none`. |
| `treeFilterMode` | `default` | Initial filter when opening `/tree` (`default`, `no-tools`, `user-only`, `labeled-only`, `all`). |
| `branchSummary.enabled` | `false` | Prompts whether to summarize the abandoned branch when switching with <kbd>Enter</kbd> in `/tree` or the rewind selector. |

## Related

- [Sessions](https://omp.sh/docs/sessions): Resume, rename, pin, move, export, and share saved sessions.
- [Context & compaction](https://omp.sh/docs/context): How compaction summaries differ from branch summaries.
- [Using omp](https://omp.sh/docs/using): Everyday steering, queueing, and side questions.
- [Keybindings](https://omp.sh/docs/keybindings): Bind `app.tree.previousBranch`, `app.tree.nextBranch`, and session shortcuts.
