# Google Antigravity Documentation

> Markdown-first documentation index for coding agents and LLM workflows covering the Google Antigravity Desktop App, CLI, Agentic IDE, IDE extensions, and Python SDK. Every documentation link below resolves directly to raw Markdown (`.md`); strip `.md` for the rendered HTML page.

## Machine-readable APIs

Prefer these structured endpoints over scraping HTML when indexing, diffing, or checking versions:

- [Learning index JSON](https://antigravity.google/api/learning-index.json): Structured manifest of every published doc with its Markdown URL, byte size, reading time, surface tags, sidebar section, and 16-hex SHA-256 content hash for incremental change detection.
- [Releases JSON](https://antigravity.google/api/releases.json): Latest versions and full release history across App, CLI, IDE, IDE extensions, SDK, and models.
- [Localized docs index](https://antigravity.google/api/i18n/de/docs-index.json): Translated doc titles and descriptions. Replace `de` with any of: en-US, id, de, en-CA, en-GB, es-ES, es-MX, fr-FR, it, pl, pt-BR, hi, th, ja, zh-CN, zh-TW, ko.
- [Marketplace catalog](https://antigravity.google/api/marketplace): Live JSON catalog of published Antigravity plugins and extensions.
- [API catalog](https://antigravity.google/.well-known/api-catalog): RFC 9727 Linkset mapping each JSON API to its JSON Schema under `/schemas/v1/`.
- [Full site index](https://antigravity.google/llms.txt): Site-wide index adding downloads, pricing, products, blog RSS, and use cases.

## Documentation

### Get started
- [Choose your Antigravity](https://antigravity.google/docs/overview.md): Compare Google Antigravity across desktop app, web, CLI, IDE extensions, and Python SDK, with reasoning controls and multi-agent workflows.
- [Get started](https://antigravity.google/docs/getting-started.md): Install Google Antigravity on desktop, web, CLI, IDE extensions, or Python SDK, sign in, create a project, and run your first agent task.
- [Authenticate](https://antigravity.google/docs/install.md): Authenticate and manage credentials across Antigravity App, Antigravity CLI, IDE extensions, and the Antigravity SDK.
- [Choose a model](https://antigravity.google/docs/models.md): Choose frontier Gemini and partner reasoning models, adjust thinking levels, configure Orchestrator handoffs, or add a personal Gemini API key.
- [Build with Google](https://antigravity.google/docs/build-with-google.md): The Antigravity App and Antigravity CLI make it straightforward to build with popular Google technology stacks.
- [Commands and keyboard shortcuts cheat sheet](https://antigravity.google/docs/cheatsheet.md): Quick reference for commands, CLI launch flags, keyboard shortcuts, prompt prefixes, slash commands, skills, rules, plugins, hooks, and MCP in the Google Antigravity App and Antigravity CLI.

### Antigravity App
- [Feature overview](https://antigravity.google/docs/features.md): See which Google Antigravity features work in both the Antigravity App and the Antigravity CLI, and which features are specific to the App or the CLI.
- [Mentions and quoting](https://antigravity.google/docs/at-mentions.md): Add context to your prompts in the Google Antigravity App and the Antigravity CLI: type @ to mention files, folders, rules, and past conversations, quote text you select, or send a message straight to a subagent.
- [Voice mode](https://antigravity.google/docs/voice-mode.md): Talk with the agent out loud in the Google Antigravity App and the Antigravity CLI. With voice mode in Antigravity, enabled by Gemini Live, you can give tasks, steer work while it runs, and answer permission prompts by voice, and hear the agent answer in real time.
- [Browser use](https://antigravity.google/docs/browser.md): Let browser subagents open, test, and inspect web pages live in the Google Antigravity App's built-in browser or across parallel tabs, pause and sign in when needed, configure site and download rules, and run Chrome DevTools browser tasks in the Antigravity CLI.
- [Projects](https://antigravity.google/docs/projects.md): Organize multi-folder workspaces, isolated agent settings, Git worktrees, and cloud resources in Antigravity projects across surfaces.
- [Fork conversations](https://antigravity.google/docs/fork.md): Branch a conversation at the latest response or an earlier turn in the Google Antigravity App and the Antigravity CLI to explore alternative approaches without losing your original thread.
- [Search and command palette](https://antigravity.google/docs/search.md): Search the full text of past conversations, find files, run commands, and switch projects from the command palette in the Google Antigravity App, and find past conversations and code in the Antigravity CLI.
- [Side panel and Overview panel](https://antigravity.google/docs/side-panel.md): Open artifacts, files, diffs, terminals, and web pages as tabs in the side panel of the Google Antigravity App, find everything a conversation produced in the Overview panel, and work in two conversations side by side.
- [Remote Agents](https://antigravity.google/docs/remote-agents.md): Run Google Antigravity agent sessions in an isolated, Google-managed cloud environment from the Antigravity App, the Antigravity CLI, or any web browser.
- [Remote Control](https://antigravity.google/docs/remote-control.md): Connect to and drive local Antigravity desktop and CLI sessions from any desktop or mobile browser while preserving your local workspace.
- [Connect over SSH](https://antigravity.google/docs/ssh.md): Connect the Google Antigravity App to a remote Linux machine over SSH so projects, agents, Git worktrees, and terminals run directly on the host.
- [Settings](https://antigravity.google/docs/settings.md): Configure global and project-level preferences, interface layouts, command permissions, and model settings across Antigravity surfaces.
- [Agent settings](https://antigravity.google/docs/agent-settings.md): Configure how the Antigravity agent executes terminal commands, modifies files, and uses the terminal sandbox across the desktop application and CLI.
- [Artifact review](https://antigravity.google/docs/artifact-review.md): When starting a new agent conversation, you can choose between two primary execution modes that determine how changes are proposed and reviewed: Planning…
- [Customization discovery](https://antigravity.google/docs/customization-discovery.md): Learn where Antigravity looks for rules, skills, custom agents, plugins, hooks, and MCP servers, and how to load customizations from other folders.
- [MCP](https://antigravity.google/docs/mcp.md): Connect local stdio and remote Streamable HTTP Model Context Protocol (MCP) servers with lazy or eager tool loading, OAuth, and access policies.
- [MCP Apps](https://antigravity.google/docs/mcp-apps.md): Run and build interactive MCP Apps in the Google Antigravity App inline in chat, in the side panel, full-page from the left sidebar, or as custom file viewers.
- [Agent skills](https://antigravity.google/docs/skills.md): Package reusable agent instructions, references, and scripts in SKILL.md bundles using progressive disclosure across App, CLI, and IDE surfaces.
- [Rules](https://antigravity.google/docs/rules.md): Define persistent workspace and global rules to enforce coding standards, architectural invariants, and constraints for every agent.
- [Slash commands overview](https://antigravity.google/docs/slash-commands.md): Find the right slash command in the Google Antigravity App and the Antigravity CLI, grouped by what you want to do: plan, delegate work, get help, manage sessions, customize the agent, configure the CLI, and check your account.
- [Marketplace](https://antigravity.google/docs/marketplace.md): Discover, install, and manage plugins across the Google Antigravity App and the Antigravity CLI using the Antigravity Marketplace.
- [Plugins](https://antigravity.google/docs/plugins.md): Install, configure, use, and manage Antigravity plugins that bundle reusable skills, MCP servers, custom agents, rules, and lifecycle hooks.
- [Hooks](https://antigravity.google/docs/hooks.md): Configure lifecycle hooks in hooks.json to run custom scripts and shell commands during agent execution for linting, checks, and logging.
- [Sidecars](https://antigravity.google/docs/sidecars.md): Sidecars are background processes that run alongside Antigravity.
- [Permissions](https://antigravity.google/docs/permissions.md): Control agent tool access with Deny, Ask, and Allow policy rules across local workspaces, CLI sessions, and Remote Agents in Antigravity.
- [Terminal sandbox](https://antigravity.google/docs/sandbox.md): Isolate agent shell commands inside OS-level terminal sandbox boundaries that protect sensitive local files and restrict network access.
- [Review changes](https://antigravity.google/docs/review-changes.md): Review the agent's code changes in the Google Antigravity App: compare diffs, stage or discard files, commit with a generated message, push, and send line comments back to the agent. In the Antigravity CLI, use /diff.
- [Jupyter notebooks](https://antigravity.google/docs/jupyter-notebooks.md): View rendered Jupyter notebooks (.ipynb) with Markdown, code cells, and outputs in the Google Antigravity App, toggle raw JSON, leave inline comments, and work with notebooks across Antigravity surfaces.
- [Custom subagents](https://antigravity.google/docs/subagents.md): Delegate parallel builds, research sweeps, and multi-file edits to concurrent background subagents with isolated context and workspaces.
- [Customizations command (/agy-customizations)](https://antigravity.google/docs/commands/agy-customizations.md): Use the /agy-customizations built-in skill in the Google Antigravity App, the Antigravity CLI, and the Antigravity IDE to load the customization reference into the agent's context before it creates, fixes, or explains rules, skills, plugins, hooks, and MCP server configuration.
- [Antigravity guide command (/antigravity-guide)](https://antigravity.google/docs/commands/antigravity-guide.md): Use the /antigravity-guide built-in skill in the Google Antigravity App and the Antigravity CLI to ask the agent how to use, configure, or troubleshoot Antigravity itself, with answers grounded in the official documentation.
- [Automation command (/automation)](https://antigravity.google/docs/commands/automation.md): Use the /automation slash command in the Google Antigravity App to set up a scheduled background automation with the agent's help.
- [Boost deep reasoning (/boost)](https://antigravity.google/docs/boost.md): Use the /boost slash command in Google Antigravity to solve complex coding tasks, tricky bugs, and algorithmic problems through deep multi-agent reasoning loops.
- [Browser command (/browser)](https://antigravity.google/docs/commands/browser.md): Use the /browser slash command in the Google Antigravity App and the Antigravity CLI to delegate web browsing, UI verification, and in-browser debugging to the browser subagent.
- [Side question command (/btw)](https://antigravity.google/docs/commands/btw.md): Use the /btw slash command in the Google Antigravity App and the Antigravity CLI to ask a side question in a fork of your conversation. The side question can read files and search your workspace without interrupting active work or adding to conversation history.
- [Compact command (/compact)](https://antigravity.google/docs/commands/compact.md): Use the /compact slash command in the Google Antigravity App and the Antigravity CLI to summarize conversation history into a checkpoint and free up space in the model's context window.
- [Generative UI command (/generative_ui)](https://antigravity.google/docs/commands/generative-ui.md): Use the /generative_ui slash command in the Google Antigravity App to have the agent build interactive HTML widgets, such as diagrams, charts, and explainers, as artifacts or inline in the conversation.
- [Goal command (/goal)](https://antigravity.google/docs/commands/goal.md): Use the /goal slash command in the Google Antigravity App, the Antigravity CLI, and the Antigravity IDE to run a long-horizon task autonomously until the agent verifies that the objective is complete.
- [Grill me command (/grill-me)](https://antigravity.google/docs/commands/grill-me.md): Use the /grill-me slash command in the Google Antigravity App and the Antigravity CLI to have the agent interview you one question at a time, with a recommended answer for each, before it starts work on a task.
- [Learn command (/learn)](https://antigravity.google/docs/commands/learn.md): Use the /learn slash command in the Google Antigravity App, the Antigravity CLI, and the Antigravity IDE to turn corrections and hard-won fixes from the current session into persistent rules and skills.
- [MCP Apps development command (/mcp-app-development)](https://antigravity.google/docs/commands/mcp-app-development.md): Use the /mcp-app-development built-in skill in the Google Antigravity App to scaffold, theme, package, and debug interactive MCP App plugins.
- [Plan (/plan)](https://antigravity.google/docs/plan.md): Use the /plan slash command in Google Antigravity to conduct structured planning, requirements discovery, and reviewable implementation plans before modifying code.
- [Dynamic Workflows (/run-workflow)](https://antigravity.google/docs/dynamic-workflows.md): Have the agent write and run a short Python script that orchestrates many agents across parallel and sequential phases in Google Antigravity, and follow each phase and agent as it runs.
- [Schedule command (/schedule)](https://antigravity.google/docs/commands/schedule.md): Use the /schedule slash command in the Google Antigravity App, the Antigravity CLI, and the Antigravity IDE to set one-shot timers or recurring cron schedules that wake the agent within the current conversation.
- [Swarm (/swarm)](https://antigravity.google/docs/swarm.md): Run a swarm of named agents in Google Antigravity that split a task, work in parallel, and coordinate on a shared message board, with a verifier that checks their work.
- [Teamwork agent teams (/teamwork)](https://antigravity.google/docs/teamwork.md): Deploy collaborative multi-agent teams in Google Antigravity to tackle large projects, multi-file refactors, and complex research.
- [Artifacts](https://antigravity.google/docs/artifacts.md): Review structured agent deliverables including implementation plans, walkthroughs, diffs, diagrams, and screenshots across App and CLI.
- [Plan](https://antigravity.google/docs/implementation-plan.md): The agent uses the implementation plan artifact to architect changes within your codebase to accomplish a task.
- [Walkthrough](https://antigravity.google/docs/walkthrough.md): A walkthrough is a Markdown artifact (walkthrough.md) that the agent writes after completing and verifying a task.
- [Screenshots](https://antigravity.google/docs/screenshots.md): The browser subagent can take a screenshot of the visible page or of a single element on it, for example to check how a page rendered.
- [Build plugins](https://antigravity.google/docs/build-plugins.md): Build, validate, and publish Antigravity plugins that bundle skills, MCP servers, custom agents, rules, and lifecycle hooks.

### Antigravity CLI
- [CLI settings and tips](https://antigravity.google/docs/cli/using.md): Antigravity CLI provides a flexible configuration system to customize workspace behavior, safety restrictions, editor preferences, visual style, and…
- [Migration](https://antigravity.google/docs/cli/gcli-migration.md): Convert your legacy configurations, import Gemini CLI extensions as native plugins, adapt custom skills paths, and reformat Model Context Protocol…
- [Prompting and interaction](https://antigravity.google/docs/cli/prompting.md): Master primary interaction patterns, multiline composition workflows, session interruption controls, and terminal media pasting.
- [Headless mode](https://antigravity.google/docs/cli/headless.md): Run Antigravity CLI non-interactively to script agent tasks, integrate with CI pipelines, and capture machine-readable output.
- [ACP server (agy acp)](https://antigravity.google/docs/cli/acp.md): Use Antigravity CLI as the coding agent inside your editor.
- [Reviewing artifacts](https://antigravity.google/docs/cli/artifacts.md): Audit generated code, review implementation proposals, attach line-level feedback comments, and verify visual media assets before applying edits to your…
- [Managing conversations](https://antigravity.google/docs/cli/conversations.md): Resume prior development threads, scope active histories to local workspaces, fork or compact sessions, and list, clean, or compact saved conversations from…
- [Choose an execution mode](https://antigravity.google/docs/cli/modes.md): Control whether Antigravity CLI pauses to ask before modifying files or executing commands during a session.
- [Vim editor mode](https://antigravity.google/docs/cli/vim-editor-mode.md): Edit prompts with modal Vim keybindings instead of the default flat text editor.
- [CLI AI credits](https://antigravity.google/docs/cli/credits.md): The Antigravity CLI integrates with your subscription to monitor and manage your AI Premium credits and usage quotas.
- [Status line customization](https://antigravity.google/docs/cli/statusline.md): Define custom scripting configurations and format dynamic JSON state payloads to customize your TUI status line.
- [Terminal title customization](https://antigravity.google/docs/cli/title.md): Configure dynamic window titles, map custom scripting configurations, and format JSON state outputs to customize terminal headers.
- [Agents command (/agents)](https://antigravity.google/docs/cli/commands/agents.md): Browse, select, and switch between custom agents, or monitor active and completed background subagents directly inside an interactive TUI panel.
- [Changelog command (/changelog)](https://antigravity.google/docs/cli/commands/changelog.md): View versioned Antigravity CLI release notes and changes in an interactive terminal viewer or print them in headless mode.
- [Code search command (/codesearch)](https://antigravity.google/docs/cli/commands/codesearch.md): The /codesearch command (and its aliases /cs and /search) has been removed from Antigravity CLI.
- [Context command (/context)](https://antigravity.google/docs/cli/commands/context.md): Visualize your active model context window capacity, token breakdown by category, checkpoints, and loaded files in the Antigravity CLI.
- [AI credits command (/credits)](https://antigravity.google/docs/cli/commands/credits.md): View and manage your AI Premium credits interactively. The /credits command opens a dedicated panel in the TUI that displays your current AI Premium credit…
- [Diff command (/diff)](https://antigravity.google/docs/cli/commands/diff.md): View and review workspace changes, commit history, and agent turn diffs interactively within the TUI.
- [Effort command (/effort)](https://antigravity.google/docs/cli/commands/effort.md): Configure the active model's reasoning effort level in the Antigravity CLI using the interactive timeline picker or direct inline arguments.
- [Permissions command (/permissions)](https://antigravity.google/docs/cli/commands/permissions.md): Manage your fine-grained agent permission rules interactively within the TUI.
- [Resume command (/resume)](https://antigravity.google/docs/cli/commands/resume.md): Browse, search, and resume past conversation threads, or recover your last session instantly from the command line.
- [Status line command (/statusline)](https://antigravity.google/docs/cli/commands/statusline.md): Toggle the TUI status line or configure a custom rendering command.
- [Window title command (/title)](https://antigravity.google/docs/cli/commands/title.md): Configure dynamic terminal window titles interactively. The /title command allows you to toggle the terminal window title feature on and off, or set its…
- [Model quotas (/usage)](https://antigravity.google/docs/cli/commands/usage.md): View your active model quota usage and refresh your configuration.
- [Voice mode and dictation (/voice)](https://antigravity.google/docs/cli/commands/voice.md): Talk with the agent out loud, or speak your prompt instead of typing it.
- [CLI best practices](https://antigravity.google/docs/cli/best-practices.md): Master the workflows, prompt architectures, and local configuration choices to maximize agent velocity while maintaining robust control.
- [CLI troubleshooting](https://antigravity.google/docs/cli/troubleshooting.md): Diagnose and resolve common anomalies with installation PATHs, local self-updating locks, keyring access permissions, and SSH clipboard forwarding.
- [CLI commands](https://antigravity.google/docs/cli/reference.md): Review tables listing all TUI slash commands, default keyboard shortcuts, command-line flags, command-line subcommands, and JSON configuration parameters.

### Learn
- [Learn overview](https://antigravity.google/docs/learn.md): Learn practical AI fundamentals, set up Antigravity for knowledge work or software engineering, compare workflows across surfaces, extensions, agent patterns, remote modes, and permissions, and apply them in build and Knowledge Work guides.
- [Prompting and instructions](https://antigravity.google/docs/learn/prompting.md): Write clear prompts and layered instructions that guide AI models and coding agents to produce accurate, verifiable results.
- [Context windows and tokens](https://antigravity.google/docs/learn/context-and-tokens.md): Learn how tokens and context windows work, why focused context outperforms dumping entire repositories, and how to keep long agent sessions sharp.
- [How AI agents work](https://antigravity.google/docs/learn/how-agents-work.md): Understand the agent loop, tool calling, Model Context Protocol (MCP), hooks, and when to use a single agent, Orchestrator, subagents, or parallel swarms.
- [Verification and guardrails](https://antigravity.google/docs/learn/verification-and-guardrails.md): Keep AI-generated code accurate and safe by combining fast unit tests, live browser checks, permission presets, terminal sandboxing, hooks, and diff review.
- [Choosing a surface](https://antigravity.google/docs/learn/choosing-a-surface.md): Compare the Antigravity App, Antigravity CLI, IDE extensions, and Python SDK so you can pick the right place to work and see what carries over when you switch.
- [Extending Antigravity](https://antigravity.google/docs/learn/extending-antigravity.md): Choose the lightest way to extend Antigravity across built-in tools, skills, external connections (MCP), interactive panels, background helpers, and plugins.
- [Choosing an agent pattern](https://antigravity.google/docs/learn/choosing-an-agent-pattern.md): Match your task to a single chat, Orchestrator, /boost for one tough problem, /swarm for collaborating helpers, or /run-workflow for repeatable multi-step scripts.
- [Working remotely](https://antigravity.google/docs/learn/working-remotely.md): Compare Connect over SSH, Remote Control, and Remote Agents by where you type, where Antigravity works, and what happens if your computer sleeps.
- [Permissions and unattended runs](https://antigravity.google/docs/learn/permissions-and-unattended-runs.md): Choose how much Antigravity can do without asking, and pick between live chat, /schedule, /automation, and one-shot agy -p terminal runs when you step away.
- [Getting started with Knowledge Work](https://antigravity.google/docs/learn/knowledge-work.md): Set up the Knowledge Work workspace in Google Antigravity, connect your files and Google Workspace tools, review drafts with inline comments, and share polished outputs safely with your team.
- [Build a playable 3D browser world](https://antigravity.google/docs/learn/build-3d-browser-world.md): Build a playable low-poly 3D browser world ("Skycrest Archipelago") from an empty folder in one /swarm prompt, then verify lighting and camera framing live with /browser.
- [Build a live bouncing-ball odds game](https://antigravity.google/docs/learn/build-live-bouncing-ball-odds-game.md): Build BounceOdds, a live bouncing-ball prediction market game in Node.js and HTML5 Canvas with zero npm dependencies, using /plan to lock down architecture and /browser for a targeted smoke check.
- [Build a 3D pop-out poster studio](https://antigravity.google/docs/learn/build-3d-pop-out-poster-studio.md): Build a zero-dependency Node.js and browser 3D Pop-Out Poster Studio powered by Nano Banana 3 layer splitting, using /rewind to snap visual experiments back cleanly and /copy btw to paste tailored layer-swap prompts.
- [Draft a launch brief from messy files](https://antigravity.google/docs/learn/draft-a-launch-brief.md): Turn four messy launch files into a polished one-page brief in the Antigravity App using side-by-side drafts, inline comments, and team-ready sharing.

### Antigravity SDK
- [Antigravity SDK overview](https://antigravity.google/docs/sdk/overview.md): Build autonomous Python agents with the Google Antigravity SDK, including local runtime orchestration, safety policies, tools, MCP, and subagents.
- [Quickstart](https://antigravity.google/docs/sdk/quickstart.md): Install the Google Antigravity Python SDK, configure credentials, and run your first multi-turn, streaming, workspace-scoped, and interactive agents.
- [Authentication](https://antigravity.google/docs/sdk/authentication.md): Authenticate the Google Antigravity Python SDK with the Gemini Developer API, Gemini Enterprise Agent Platform (Express and Standard ADC), or local models.
- [Models and configuration](https://antigravity.google/docs/sdk/models.md): Configure default and multi-model routing, Gemini thinking levels and service tiers, retry policies, fluent presets, and LocalAgentConfig options.
- [Local models](https://antigravity.google/docs/sdk/local-models.md): Run Google Antigravity SDK agents offline on local hardware with Gemma 4 and LiteRT (including on-device vision and prefix caching) or Ollama, LM Studio, and vLLM.
- [Personas and instructions](https://antigravity.google/docs/sdk/personas.md): Customize your agent's identity, system instructions, interaction mode, built-in slash commands, and human-in-the-loop question prompts.
- [Streaming and multimodal](https://antigravity.google/docs/sdk/streaming.md): Stream text tokens, reasoning thoughts, and tool calls with ChatResponse, send and generate multimodal content, and cancel active turns.
- [Structured output](https://antigravity.google/docs/sdk/structured-output.md): Enforce validated JSON responses from your agent using Pydantic models or JSON Schema, tune validation retries, and combine schemas with streaming and multimodal inputs.
- [Sessions and context](https://antigravity.google/docs/sdk/sessions.md): Inspect trajectories with the Conversation API, persist and resume sessions, isolate app data storage, compact long contexts, and enforce execution budgets.
- [Tools and skills](https://antigravity.google/docs/sdk/tools.md): Configure built-in tools, register typed custom Python tools with stateful ToolContext, and load filesystem or in-memory Agent Skills in the Antigravity SDK.
- [MCP](https://antigravity.google/docs/sdk/mcp.md): Connect local stdio and remote Streamable HTTP Model Context Protocol (MCP) servers, filter tools, tune payload limits, and enforce MCP safety policies in the Antigravity SDK.
- [Subagents](https://antigravity.google/docs/sdk/subagents.md): Delegate work to dynamic self-cloning or static specialist subagents with scoped tools, model overrides, skill isolation, and nested hierarchies in the Antigravity SDK.
- [Workflows](https://antigravity.google/docs/sdk/workflows.md): Author and execute code-driven multi-agent workflows with google.antigravity.beta.workflows, @workflows.define, parallel fan-out, sequential pipelines, and agent.beta.run_workflow().
- [Lifecycle hooks and triggers](https://antigravity.google/docs/sdk/lifecycle.md): Intercept, rewrite, and audit agent execution with the 10 lifecycle hooks in google.antigravity.hooks, and push proactive events with background triggers in google.antigravity.triggers.
- [Policies and sandboxing](https://antigravity.google/docs/sdk/policies.md): Control tool execution in the Antigravity Python SDK with declarative safety policies, automated safety assessment, interactive approvals, and OS-level command sandboxing.
- [Observability, evals, and errors](https://antigravity.google/docs/sdk/observability.md): Monitor token usage, export OpenTelemetry traces, enable debug logging, run standardized agent benchmarks, and handle exceptions in the Antigravity Python SDK.
- [API reference](https://antigravity.google/docs/sdk/reference.md): Module-by-module public API reference for the google-antigravity Python SDK, including Agent, configuration classes, models, streaming responses, types, policies, hooks, triggers, workflows, utilities, and environment variables.
- [Examples](https://antigravity.google/docs/sdk/examples.md): Browse and run every official getting-started and deep-dive Python example script from the google-antigravity SDK repository, and install the agent skill.

### Antigravity for IDEs
- [IDE extensions](https://antigravity.google/docs/ide/extensions.md): Antigravity IDE extensions bring Google's agentic development platform directly into your favorite editor.
- [Visual Studio Code](https://antigravity.google/docs/ide/extensions/vscode.md): The Antigravity for Visual Studio Code extension brings the full agentic capabilities of Google Antigravity into VS Code.
- [Visual Studio](https://antigravity.google/docs/ide/extensions/visual-studio.md): The Antigravity for Visual Studio extension brings Google's agentic engineering platform to Windows and .NET developers working with complex enterprise…
- [Eclipse](https://antigravity.google/docs/ide/extensions/eclipse.md): Install the Google Antigravity extension for Eclipse, open the Antigravity view, and sign in with a Google Account or Gemini Enterprise.
- [IntelliJ-based IDEs](https://antigravity.google/docs/ide/extensions/jetbrains.md): Antigravity supports the full suite of IntelliJ-based IDEs—including IntelliJ IDEA, PyCharm, WebStorm, GoLand, CLion, Rider, and more—starting with version…
- [Android Studio](https://antigravity.google/docs/ide/extensions/android-studio.md): In Android Studio, Antigravity is available directly from the ACP Registry.
- [Zed](https://antigravity.google/docs/ide/extensions/zed.md): Antigravity integrates directly into the Zed editor for high-performance, agentic editing within your native Rust-powered workflow.
- [Xcode](https://antigravity.google/docs/ide/extensions/xcode.md): You can access Antigravity directly inside Apple's Xcode to build across Apple platforms (including macOS, iOS, iPadOS, watchOS, and visionOS) without…
- [Agent Client Protocol (ACP)](https://antigravity.google/docs/ide/extensions/acp.md): Use Antigravity in any editor that supports the Agent Client Protocol (ACP).
- [Tab](https://antigravity.google/docs/ide/tab.md): This guide covers the core navigation and completion tools: Supercomplete and Tab-to-Jump.
- [Side panel](https://antigravity.google/docs/ide/agent-side-panel.md): Use the Agent side panel in the editor to work directly with the agent.
- [Review changes in the editor](https://antigravity.google/docs/ide/review-changes-editor.md): When the agent edits files in a conversation, its changes appear inline in your editor: new and changed lines are highlighted, and each change has Accept…
- [Browser recordings](https://antigravity.google/docs/ide/browser-recordings.md): In Antigravity IDE (v2.6.0+), the browser subagent runs when you type /browser in the Antigravity panel.
- [Overview](https://antigravity.google/docs/ide/browser.md): In the Antigravity IDE (v2.6.0+) and the Google Antigravity VS Code extension (v1.9.0+), the agent can open, read, and actuate a local Google Chrome browser…
- [Allowlist and denylist](https://antigravity.google/docs/ide/allowlist-denylist.md): Antigravity asks before the browser subagent opens a site or downloads a file from a domain that you haven't allowed.
- [Chrome profile](https://antigravity.google/docs/ide/separate-chrome-profile.md): Which browser profile the browser subagent uses depends on where it runs: Built-in browser in the Antigravity App (personal Google Accounts, v2.30.0+): The…
- [Workflows](https://antigravity.google/docs/ide/workflows.md): Workflows are deprecated, and a new workflows system is on the way. Your current workflows keep working for now.

### Migration
- [Migrate from Claude Code](https://antigravity.google/docs/migration/claude-code.md): Import your Claude Code MCP servers, skills, slash commands, subagents, CLAUDE.md instructions, and plugins into Google Antigravity in one reversible plugin.
- [Migrate from Codex](https://antigravity.google/docs/migration/codex.md): Import your Codex config.toml MCP servers, skills, custom prompts, and AGENTS.md instructions into Google Antigravity in one reversible plugin.
- [Migrate from Cursor](https://antigravity.google/docs/migration/cursor.md): Import your Cursor MCP servers and .cursor/rules/*.mdc files into Google Antigravity as one reversible plugin, or use Antigravity directly inside Cursor.
- [Firebase Studio migration](https://antigravity.google/docs/firebase-studio-migration.md): Antigravity is Google's next-generation, agent-first platform. It's designed to be the primary home for high-velocity, autonomous development workflows.
- [Workflows to skills migration](https://antigravity.google/docs/migration/workflows-to-skills.md): Learn how to migrate your legacy Antigravity workflows to modern, standard Agent skills.

### Enterprise
- [Enterprise](https://antigravity.google/docs/enterprise.md): Card, CardGrid, LinkCard, Steps, Tabs, TabItem, } from '@astrojs/starlight/components';

### Workspace
- [Google Workspace accounts](https://antigravity.google/docs/workspace.md): Options for using Google Antigravity with a Google Workspace work or school account, including a personal Google Account, your own Google Cloud project, or Gemini Enterprise.

### Pay as you go
- [Pay as you go](https://antigravity.google/docs/pay-as-you-go.md): Use Google Antigravity with your own Google Cloud project and pay per token through Gemini Enterprise Agent Platform, without a Gemini Enterprise license.

### Plans
- [Plans](https://antigravity.google/docs/plans.md): Google Antigravity is available to individual accounts under terms derived from Google's Terms of Service, and to teams under Google Cloud terms in Gemini…

### FAQ
- [FAQ](https://antigravity.google/docs/faq.md): Personal Google Accounts (such as @gmail.com addresses) can use Google Antigravity on any plan, including the free tier.

### Changelog
- [Changelog](https://antigravity.google/docs/changelog.md): Track new features, model releases, improvements, and bug fixes across the Antigravity App, CLI, IDE extensions, and SDK.
