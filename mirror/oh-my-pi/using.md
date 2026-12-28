# Using omp

> Write prompts, follow tool activity, steer a running turn, ask side questions, and stay in control of interactive sessions.

Running bare `omp` opens the interactive terminal UI. Use it for everyday coding: describe an outcome in plain language, watch omp inspect and edit your project, intervene whenever you want, and refine the result in the same conversation. If a script or CI job needs omp's output instead of a human at the keyboard, see [Headless & CI](https://omp.sh/docs/headless).

Start in a project directory and send one bounded request:

```sh
cd my-project
omp
```

```text
Find the refresh-token race, fix only the implementation and its focused tests, show me the diff, and run those tests. Do not commit.
```

Press <kbd>Enter</kbd>. Normal tasks need no slash command or special prompt format.

## A complete task, turn by turn

**1. State the outcome and boundaries**

Name the bug or feature, relevant paths, what must stay untouched, and the check that should pass.

**2. Let omp investigate**

It narrates progress and shows each read, search, shell command, or edit as a card in the transcript.

**3. Steer or answer as it works**

Send a correction mid-turn, answer a question dialog, or reject an action you do not want.

**4. Review the evidence**

Expand tool cards and diffs, or open `/git` for a full split diff viewer. Check changed files, command exit codes, and test results.

**5. Refine or commit**

Ask for follow-up fixes in the same session, or run `/commit` to commit only the changes omp and its subagents made.

Edits apply to your working tree as omp works and are not committed unless you ask.

## Read the screen

The interactive screen has three regions:

- **Transcript**: Your prompts, assistant replies, thinking blocks, notices, questions, and tool cards. New output appears at the bottom.
- **Composer**: The editor where you type your next prompt. Autocomplete menus, attachment chips, queued-message strips, and pickers appear around it.
- **Status line**: Shows the active model and thinking level, work mode, directory, Git state, context usage, cost, and session name. Narrow terminals shorten or omit segments.

Check the status line first whenever omp behaves unexpectedly—for example, if **Plan**, **Goal**, **Vibe**, or **Loop** is active.

By default (`tui.screen: inline`), settled output scrolls into your terminal's normal scrollback. Switch `tui.screen` to `fullscreen` to pin the composer to the bottom and scroll inside omp with <kbd>PageUp</kbd>/<kbd>PageDown</kbd>, <kbd>Alt</kbd>+<kbd>PageUp</kbd>/<kbd>Alt</kbd>+<kbd>PageDown</kbd> (previous/next prompt), <kbd>Alt</kbd>+<kbd>/</kbd> (search), and <kbd>Ctrl</kbd>+<kbd>Home</kbd>/<kbd>Ctrl</kbd>+<kbd>End</kbd>. If you run inside [Tern](https://omp.sh/docs/tern), Tern provides its own native scrollback, cards, and panes.

> **Live tool cards in inline mode.** While a tool is still running, its card is a live block: it has not settled yet, so it never moves into scrollback. If the card is taller than your terminal, inline mode shows its title and newest rows and hides the rows between until the tool finishes. When the tool completes, the card settles — usually collapsing to a short summary — and it is the settled form, not the full streamed block, that scrolls into scrollback. This is intended behavior: inline mode cannot scroll to the hidden rows of a live card, so switch to `tui.screen: fullscreen` if you need to scroll back through a running card's earlier output.

## Compose, attach, and submit

| You want to… | Do this |
| --- | --- |
| Send a prompt | Press <kbd>Enter</kbd>. |
| Insert a newline | Press <kbd>Shift</kbd>+<kbd>Enter</kbd>, <kbd>Ctrl</kbd>+<kbd>J</kbd>, or <kbd>Alt</kbd>+<kbd>Enter</kbd> (prefer <kbd>Alt</kbd>+<kbd>Enter</kbd> in Windows Terminal). |
| Attach a project file | Type `@` and fuzzy-search, then select a path. omp reads `@path` mentions into the turn automatically. |
| Tag a model for delegation | Type `^` followed by a model selector (such as `^opus` or `^provider/id:high`) to reference a model when asking omp to delegate work. |
| Complete a file path | Type part of a path and press <kbd>Tab</kbd> to accept the highlighted match. |
| Attach an image | Paste with <kbd>Ctrl</kbd>+<kbd>V</kbd> (<kbd>Super</kbd>+<kbd>V</kbd> on macOS, <kbd>Alt</kbd>+<kbd>V</kbd> on Windows), drag or paste an image path, or mention `@path/to/image.png`. |
| Paste large text | Paste normally to collapse large text into a numbered chip, or press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> / <kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> to paste raw editable text. |
| Accept a ghost-text prediction | Press <kbd>Tab</kbd> or <kbd>Right</kbd> to insert the suggested next message into the composer without sending it. |
| Edit a long draft in your editor | Press <kbd>Ctrl</kbd>+<kbd>G</kbd> to open `$VISUAL` (or `$EDITOR`); save and close to return the text. |
| Search prompt history | Press <kbd>Ctrl</kbd>+<kbd>R</kbd>. Press <kbd>Delete</kbd> on a match to remove it from history. |
| Recall a cleared draft | Press <kbd>Up</kbd> after clearing with <kbd>Ctrl</kbd>+<kbd>C</kbd> (controlled by `composer.recallClearedDrafts`, default `true`). |

You can mix prose, `@file` mentions, pasted text, and images in one prompt. State what each attachment is for:

```text
Compare @src/auth/refresh.ts with @test/auth/refresh.test.ts. The attached screenshot is the production error. Fix the race without changing the token format, then run the focused test.
```

**Images.** Vision-capable models receive attached images directly. Text-only models receive reusable descriptions, and omp can answer targeted questions on an image through the `read` tool (`read path/to/image.png?q=...`). Control which model answers image questions with `images.questionRouting`: `auto` (default) uses your `vision` role, `default` role, active model, or any available vision model; `active` restricts image questions to the active model only and never sends images to another provider.

> **Composer predictions and Vim mode.** Next-message ghost-text predictions (`composer.predictions`) are on by default and send one extra request after each completed turn; disable them in `/settings` under **Interaction → Input** if you want zero extra calls. You can also enable modal Vim editing in the composer with `tui.vimMode: true`.

## Tool activity and transcript display

Tool cards are the audit trail between your prompt and the final answer.

- Press <kbd>Ctrl</kbd>+<kbd>O</kbd> to expand or collapse tool output and full diffs.
- Press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> to cycle `display.toolActivity` through three modes:
  - `detailed` (default): full tool cards with arguments and output previews.
  - `concise`: one status row per call showing time, status, tool, and intent.
  - `hidden`: hides model tool calls and results for a prose-only transcript.
- Press <kbd>Ctrl</kbd>+<kbd>T</kbd> to show or hide thinking blocks. This changes display only, not reasoning effort.
- Press <kbd>Alt</kbd>+<kbd>O</kbd> to pick an on-screen link by hint tag, or press <kbd>Alt</kbd>+<kbd>O</kbd> twice to open the fullscreen link browser. Run `/open` to open the last link from the conversation in your browser.
- Run `/git` to inspect repository diffs and stage changes, or `/hub` (<kbd>Alt</kbd>+<kbd>A</kbd>) to watch live subagents.

## Answer approvals and questions

When your approval policy requires confirmation, omp pauses before the action and displays the command, path, or diff preview.

- Press <kbd>Ctrl</kbd>+<kbd>Enter</kbd> or <kbd>Ctrl</kbd>+<kbd>Q</kbd> to approve, or use the on-screen picker choices to approve or reject.
- Press <kbd>Escape</kbd> to cancel without approving.
- The composer stays usable while an approval prompt is pending.

The default **Yolo** mode runs ordinary reads, edits, and shell commands without asking. See [Tool approvals](https://omp.sh/docs/approvals) to switch to **Always ask** or **Ask and remember**.

When omp asks a clarifying question in an interactive form:

- Use <kbd>Up</kbd>/<kbd>Down</kbd> and <kbd>Enter</kbd> for single-choice questions, or <kbd>Space</kbd> to toggle multi-select choices before <kbd>Enter</kbd>.
- Select **Other** to type a custom answer. To note an option without choosing it, press <kbd>n</kbd> (<kbd>Alt</kbd>+<kbd>N</kbd> in dropdowns) or click **＋ Add note** or the saved note underneath it in Tern. Press <kbd>Shift</kbd>+<kbd>Enter</kbd> for a new line, <kbd>Enter</kbd> or click away to save, or <kbd>Escape</kbd> to discard your edit. Saving a blank note removes it.
- Move between multiple question tabs with <kbd>Tab</kbd>, <kbd>Shift</kbd>+<kbd>Tab</kbd>, or <kbd>Left</kbd>/<kbd>Right</kbd>.
- Press <kbd>Alt</kbd>+<kbd>H</kbd> to temporarily hide or show the dialog so you can read the transcript behind it.
- Press <kbd>Escape</kbd> to cancel and explain your constraint in the composer instead.

## Steer, queue, pause, and stop

You can keep typing while omp is working. How you submit decides whether your message changes the current turn or waits until the turn finishes.

| Action | Default key or command | Use it when… |
| --- | --- | --- |
| Steer the active turn | <kbd>Enter</kbd> | You want to correct the current approach immediately: “Keep the public signature.” |
| Queue a follow-up | <kbd>Ctrl</kbd>+<kbd>Q</kbd>, <kbd>Ctrl</kbd>+<kbd>Enter</kbd>, or `/queue <message>` | You want the current turn to finish first, then run the next instruction. |
| Pull queued text back to composer | <kbd>Alt</kbd>+<kbd>Up</kbd> or <kbd>Shift</kbd>+<kbd>Up</kbd> | You want to edit or cancel a queued message. |
| Interrupt the active turn | <kbd>Escape</kbd> | You want to stop the current response, tool call, retry, or local `!`/`$` command. |
| Pause all agents | `/pause` | You want to freeze the main session, subagents, and advisors until you resume. |
| Continue after an interrupt | Send `.` or `c` | You stopped at a good checkpoint and want omp to pick up where it left off. |
| Retry a failed turn | <kbd>F5</kbd>, <kbd>Alt</kbd>+<kbd>R</kbd>, or `/retry` | A provider or tool turn failed and you want to run it again in place. |

By default, queued steering and follow-up messages drain one at a time (`steeringMode: one-at-a-time`, `followUpMode: one-at-a-time`), and steering interrupts tool execution immediately (`interruptMode: immediate`). Change `interruptMode` to `wait` if you want running tool calls to finish before steering takes effect.

<kbd>Escape</kbd> is focus-sensitive: if a picker, autocomplete menu, or dialog is open, the first press closes that surface rather than interrupting the turn. It never exits omp.

## Ask side questions and spin off tangents

Sometimes you want to ask a quick question or spin off unrelated work without derailing the main conversation.

### Side questions with `/btw` or `?`

Prefix a prompt with `/btw` or a single `?` to ask a side question against the current conversation context. It runs without adding noise to the main transcript and works even while the main turn is streaming:

```text
? Why did we pick Postgres over SQLite for the queue earlier?
```

In the `/btw` answer panel:

- <kbd>c</kbd> copies the answer.
- <kbd>f</kbd> asks a follow-up in the same side thread.
- <kbd>b</kbd> branches the side answer into the main chat.
- <kbd>Alt</kbd>+<kbd>I</kbd> injects a drafted steering prompt into the main session when `btw.inject` is enabled (default `false`).
- <kbd>Escape</kbd> closes the panel.

Run bare `/btw` with no question to browse this session's side-question history.

### Background tangents with `/tan`

Run `/tan <work>` to spin off a full background agent on tangential work—such as fixing a flaky test you just spotted—with the current conversation as context and an automatically generated agent name:

```text
/tan Investigate why test/retry.test.ts failed in the last run and fix it
```

Your main session stays focused while the tangent works in the background. Open `/hub` (<kbd>Alt</kbd>+<kbd>A</kbd>) to inspect or interact with it.

## Switch models, effort, and one-shot overrides

Use your defaults until a task calls for a change. The status line always shows the active model and effort.

| Control | What it does |
| --- | --- |
| `/model` or <kbd>Alt</kbd>+<kbd>M</kbd> | Open the model hub to inspect or update persistent role assignments. |
| `/switch [model]` or <kbd>Alt</kbd>+<kbd>P</kbd> | Temporarily switch models for this session without changing saved roles (accepts `provider/id`, fuzzy names, `@role`, `:level`). |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> | Cycle forward or backward through your configured model cycle order. |
| `/effort [level]` or <kbd>Shift</kbd>+<kbd>Tab</kbd> | Set or cycle thinking effort for this session. |
| `/modelpreset [save\|switch\|delete\|list] [name]` | Save or apply a named bundle of role models and thinking level. |
| `/force <tool-name> [prompt]` | Pin the next model call to one active tool from `/tools`, then return to normal turns. |

`/force` also accepts `/force:<tool-name> [prompt]`. With no inline prompt, it applies to the next prompt you send. It fails rather than guessing if the named tool is inactive—for example, write tools in [Plan mode](https://omp.sh/docs/plan).

For service-tier controls (`/fast`, `/ultrafast`, `/slow`), see [Speed, usage & cost](https://omp.sh/docs/usage). For persistent role setup, see [Models & roles](https://omp.sh/docs/roles).

## Run a local command yourself

Leading escape prefixes run directly from the composer without asking the model:

| Prefix | What it does |
| --- | --- |
| `! <command>` | Run in your shell, stream output in the transcript, and include the output in model context. |
| `!! <command>` | Run and display output without adding it to model context. |
| `$ <code>` | Run Python in the session's shared Python kernel and include output in model context (space after `$` is required so `$HOME` stays prose). |
| `$$ <code>` | Run Python and display output without adding it to model context. |

A successful `! cd <path>` also updates omp's working directory. Press <kbd>Escape</kbd> to cancel a running escape command. `!!` and `$$` omit output from model context, but they still execute locally with your user permissions.

## Exit, restart, and recover

- **Exit cleanly**: `/exit`, `/quit`, `/q`, or <kbd>Ctrl</kbd>+<kbd>D</kbd>. <kbd>Ctrl</kbd>+<kbd>D</kbd> saves any unsent draft in the composer and restores it when you resume. On a brand-new empty session, typing bare `exit`, `quit`, or `q` also exits (`input.bareExitOnEmptySession`, default `true`).
- **Clear or double-press exit**: <kbd>Ctrl</kbd>+<kbd>C</kbd> clears the composer; pressing it again within half a second exits.
- **Restart in place**: `/restart` relaunches omp with the same launch flags and resumes the current session and its running subagents.
- **Record the screen**: `/record` starts or stops recording to a replayable file you can play back with `omp play`.
- **Return later**: Run `omp -c` in the same project directory to continue the latest session, or `omp -r` to open the session picker.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Keystrokes move a list instead of typing | A picker, autocomplete menu, or dialog has focus. Press <kbd>Escape</kbd> to close it. |
| A queued message is wrong | Press <kbd>Alt</kbd>+<kbd>Up</kbd> or <kbd>Shift</kbd>+<kbd>Up</kbd> to pull it back into the composer, edit, and resubmit. |
| Tool output or a diff is truncated | Press <kbd>Ctrl</kbd>+<kbd>O</kbd> to expand it, or <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> if tool activity is set to `concise` or `hidden`. |
| The terminal display looks garbled after resize or reconnect | Press <kbd>Alt</kbd>+<kbd>L</kbd> to reset and repaint the display. |
| omp reads files but refuses to edit | Check the status line for **Plan** mode or a pending approval prompt. Leave Plan with `/plan` or approve the action. |
| A response failed mid-turn | Read the error card, then press <kbd>F5</kbd> or <kbd>Alt</kbd>+<kbd>R</kbd> (or run `/retry`) to retry. |
| Context usage is near 100% | Run `/compact` or `/handoff`. See [Context & compaction](https://omp.sh/docs/context). |
| You forgot a shortcut | Run `/hotkeys`, or check [Keybindings](https://omp.sh/docs/keybindings). |

## Related

- [Plan mode](https://omp.sh/docs/plan): Explore a change read-only and approve a plan before editing files.
- [Goals & loops](https://omp.sh/docs/goal): Let omp work autonomously across turns toward an objective or metric.
- [Sessions](https://omp.sh/docs/sessions): Resume, name, pin, move, schedule, and share sessions.
- [Keybindings](https://omp.sh/docs/keybindings): Full shortcut reference and how to remap keys.
