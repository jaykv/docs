# How omp works

> Understand how sessions, tools, approvals, context, models, subagents, and extensions fit together.

omp runs an interactive loop inside your working directory: you describe a goal, the model calls tools on your machine, reads the results, and repeats until the task is verified or it asks you a question. Knowing the six moving parts below lets you steer omp cleanly on both quick fixes and multi-hour changes.

## Sessions and turns

Every time you launch `omp`, it opens or resumes a **session** tied to your current project directory and saves every prompt, tool call, and reply automatically to disk.

A session is stored as a **tree**, not a flat log. If an approach does not pan out, you can jump back to any earlier turn with `/tree` and try a different branch without losing the original path, or split a branch into a separate session with `/fork` (even into a new terminal pane or git worktree with `/wt`).

While a turn is running, you stay in control:

- Press <kbd>Esc</kbd> to interrupt immediately.
- Send a message while omp is working to **steer** the current turn after its active tool call finishes.
- Press <kbd>Ctrl</kbd>+<kbd>Q</kbd> (or <kbd>Ctrl</kbd>+<kbd>Enter</kbd> where supported) to queue a **follow-up** message that runs only after the current turn completes.

- [Using omp](https://omp.sh/docs/using): The prompt, the transcript, and steering a running turn.
- [Sessions](https://omp.sh/docs/sessions): Resume, name, pin, move, share, and clean up sessions.
- [Session tree](https://omp.sh/docs/session-tree): Rewind to an earlier turn or fork a new path.

## Tools and approvals

Instead of asking you to copy code back and forth, omp acts through built-in tools:

| Category | Built-in tools |
|---|---|
| Read and edit files | `read` (files, folders, URLs, archives, databases, images, PDFs), `edit`, `write`, `ast_edit` |
| Search code | `grep` (regex), `glob` (filenames), `find` (behavior search when a judge model is available) |
| Run and inspect | `bash`, `eval` (persistent Python and JavaScript kernels, browser and desktop helpers), `lsp` (language servers), `debug` (DAP debuggers) |
| Web and external services | `web_search`, `github`, `gitlab` (optional), plus any connected MCP server tools |
| Coordinate work | `task` (subagents), `wait` (background jobs), `todo`, `ask` |

Before a tool runs, omp checks your **approval mode** (`tools.approvalMode`):

| Mode | Behavior |
|---|---|
| `yolo` (default) | Runs read, write, and execution tools automatically unless overridden by per-tool policies, restricted folders, or interceptor rules |
| `write` | Auto-approves reads and file edits; prompts before execution tools such as `bash`, `eval`, and `task` |
| `always-ask` | Auto-approves read-only tools; prompts before file writes and execution |
| `always-ask-cached` | Prompts before reads, writes, and execution, and lets you remember an approval for a file or folder for this session or permanently (`/forget-approvals` clears saved grants) |

> [!NOTE]
> Two extra safeguards apply in every mode, including `yolo`: `tools.restrictedFolders` forces explicit approval for any access inside sensitive directories, and `toolInterceptor` rules can block or require confirmation for matching tool calls before they run.

- [Built-in tools](https://omp.sh/docs/tools): What each tool does and how to turn it on or off.
- [Tool approvals](https://omp.sh/docs/approvals): Choose what runs on its own and what asks first.
- [Files & shell](https://omp.sh/docs/files): Read, search, and run commands in your project.
- [Editing code](https://omp.sh/docs/editing): How omp changes files, and how to undo it.

## Context and compaction

Everything the model sees on a turn sits in its **context window**: the system prompt, discovered project instructions (such as `AGENTS.md` and `RULES.md`), enabled tool definitions, conversation turns, and tool results.

As a session grows, two mechanisms keep context focused:

- **Output spilling:** Very long command or read outputs are summarized in context while the full text is saved to a session-local `local://` file that omp (or you, with `/local`) can inspect on demand.
- **Compaction:** Before the window fills, omp summarizes older turns into a compact checkpoint and keeps recent turns intact. By default, auto-compaction triggers at the model's window minus its reserve, capped at **690,000 tokens** on million-token models so latency and cost stay predictable.

You can also compact manually with `/compact`, move a distilled summary into a clean session with `/handoff`, or enable an optional cross-session [memory](https://omp.sh/docs/memory) backend (`memory.backend`, off by default) when you want omp to retain facts across sessions.

- [Context & compaction](https://omp.sh/docs/context): Keep long sessions sharp as the context fills.
- [Context files](https://omp.sh/docs/context-files): Give omp standing project instructions.
- [Memory](https://omp.sh/docs/memory): Let omp remember across sessions.

## Models and roles

omp does not lock you to one provider or one model. You can sign in to multiple providers (subscriptions, API keys, gateways, or local servers) and assign models to **roles**:

- `default` handles everyday turns.
- `smol` handles fast, low-cost background operations.
- `slow` handles deeper reasoning when toggled with `/slow`.
- `plan` handles architectural planning in [Plan mode](https://omp.sh/docs/plan) and [Prewalk](https://omp.sh/docs/prewalk).
- `task` handles delegated subagents.
- `commit` handles commit generation; `advisor` powers the inline reviewer model.
- Specialized roles (`web`, `image`, `speech`, `dictation`, `judge`, `memory`) route non-chat capabilities.

Switch models anytime with `/model` (persisted default) or `/switch` (current session only), adjust reasoning effort with `/effort` or <kbd>Shift</kbd>+<kbd>Tab</kbd>, save role combinations with `/modelpreset`, and configure fallback chains so rate limits or outages do not break a run.

- [Providers](https://omp.sh/docs/providers): Connect an account or API key.
- [Models & roles](https://omp.sh/docs/roles): Pick models, thinking levels, presets, and fallbacks.
- [Speed, usage & cost](https://omp.sh/docs/usage): Fast and slow modes, usage limits, and cost.
- [Prewalk](https://omp.sh/docs/prewalk): Plan with a strong model, build with a fast one.

## Subagents

When a task has independent parts — auditing several packages, investigating two bugs at once, or running a separate review — omp can spawn **subagents** through the `task` tool.

Each subagent runs in-process with its own fresh context window so exploratory reads do not bloat your main session, and returns its final result to the parent. By default, recursion depth is `1`, meaning subagents do not spawn further subagents unless you raise `task.maxRecursionDepth`.

Press <kbd>Alt</kbd>+<kbd>A</kbd> (or run `/hub`) to open **Agent Hub**, where you can inspect running subagents, read their live transcripts, send steering messages, or stop a worker without canceling your main session. For continuous second-opinion review on every turn, pair a reviewer model with [Advisor](https://omp.sh/docs/advisor).

- [Subagents](https://omp.sh/docs/subagents): Delegate work to parallel agents and background jobs.
- [Advisor](https://omp.sh/docs/advisor): Add a second model that reviews as you go.
- [Vibe mode](https://omp.sh/docs/vibe): Direct a team of persistent workers.

## Extensions and customization

Customize omp from lightest to deepest depending on what you need:

| Layer | Best for |
|---|---|
| [Context files](https://omp.sh/docs/context-files) (`AGENTS.md`, `RULES.md`) | Standing project conventions and hard rules loaded on every session |
| [Skills](https://omp.sh/docs/skills) | Reusable playbooks that stay out of context until a task matches |
| [Prompt templates & keywords](https://omp.sh/docs/prompt-templates) | Reusable `/commands` and one-word mode triggers such as `ultrathink` |
| [Stream rules](https://omp.sh/docs/ttsr) | Dormant guardrails that interrupt and correct the model mid-stream only if it makes a specific mistake |
| [MCP servers](https://omp.sh/docs/mcp) | Connecting external tools and data sources over the Model Context Protocol |
| [Plugins](https://omp.sh/docs/plugins) and [extensions](https://omp.sh/docs/extension-authoring) | Installing packaged capabilities or writing custom TypeScript tools, hooks, and UI components |

## Related

- [Using omp](https://omp.sh/docs/using): Day-to-day prompt controls, steering, and keyboard flow.
- [Plan mode](https://omp.sh/docs/plan): Review a plan before omp touches code.
- [Ways to extend omp](https://omp.sh/docs/extend): Choose the right customization layer for a rule or workflow.
- [Best practices](https://omp.sh/docs/best-practices): Habits that produce cleaner edits and shorter runs.
