# herdr-taskflow

English | [简体中文](README.zh-CN.md)

**Multi-agent task orchestration for Herdr.**

## Philosophy: one task in, fan out, one report out

```
Manager  →  workers  →  Manager report
```

1. **Task**: the Manager tab takes one task and picks the workers/agents.
2. **Fan out**: each worker runs in its own tab, with its own working folder.
3. **Report**: the Manager collects all outputs and writes `report.md`.

## Two ways to use subagents

**1. Compete for quality (what this project does)** — the same task goes to several *different* agents.

```
same task → Claude Code, Codex, OpenCode, pi, DeepSeek Harness ...
```

Each agent works in its own **workspace** (its own working folder); the Manager compares the results by worker name, picks a winner, and writes a report for the user to decide. Good for new projects, architecture, research, and code review. Worktree isolation is a TODO.

**2. Parallel for speed (not this project's focus)** — different tasks go to several *same-kind* agents, each in its own worktree. Many coding agents already do this natively, so herdr-taskflow does not try to replace it.

herdr-taskflow focuses on #1: mixing different agents as competing workers, each in its own tab with its own working folder and outputs, with the Manager collecting and reporting. Works with Claude Code, Codex, OpenCode, pi, DeepSeek Harness, or any herdr-recognized agent.

Python stdlib only.

## Quick start

Install:

```bash
herdr plugin install zhenda-hub/herdr-taskflow
```

Add shortcuts to herdr `config.toml` (Windows: `%APPDATA%\herdr\config.toml`, Linux/macOS: `~/.config/herdr/config.toml`):

```toml
[[keys.command]]
key = "prefix+m"
type = "plugin_action"
command = "zhenda.taskflow.start-manager"
description = "Start Manager tab"

[[keys.command]]
key = "prefix+e"
type = "plugin_action"
command = "zhenda.taskflow.end-task"
description = "End task"
```

Run `herdr server reload-config`. `prefix` defaults to `ctrl+b`.

CLI equivalent:

```bash
herdr plugin action invoke zhenda.taskflow.start-manager
herdr plugin action invoke zhenda.taskflow.end-task
```

## Usage

1. Press `ctrl+b` then `m` to open a `Manager` tab.
2. Tell the Manager the task, which agents to use, and the thinking level, for example:
   > Task: design an architecture for a todo CLI tool. Let w-claude, w-codex, and w-pi compete. Thinking level: low.
3. The Manager will:
   - create `~/herdr-tasks/<task-name>-<YYYYMMDDHHMM>/`
   - write a shared brief in `task.md`
   - create one tab per worker, each with its own workspace `outbox/<worker>/`
   - have all workers write a plan first (`plan.md`) for you to review
   - if you have feedback, revise plans until you approve; only then execute and collect `result.md`
   - compare the outputs by worker name, pick a winner, and write `report.md`
4. Check the results:
   - report: `~/herdr-tasks/<task>/report.md`
   - worker plans/results: `outbox/<worker>/plan.md`, `outbox/<worker>/result.md`
   - `report.md` is for reference only — **you make the final decision**.
5. Press `ctrl+b` then `e` to end the task: worker tabs are closed, outputs are kept.

Current isolation is **workspace only** (each worker has its own folder). Worktree isolation is a TODO. Good first use cases: new projects, architecture, research, and code review competition. The Manager prompt is auto-selected by system locale (Chinese locale → `manager.md`, otherwise `manager.en.md`); set `TASKFLOW_LANG=zh` or `en` to override.

## Screenshots

A real run: one task, four different agents competing (3D seaside amusement park).

**1. Give the Manager one task and the worker agents**

![Task request](docs/screenshots/01-task-request.png)

**2. Manager and four worker tabs in Herdr**

![Agents tabs](docs/screenshots/02-agents-tabs.png)

**3. Workers write plans first; Manager summarizes them for approval**

![Plans summary](docs/screenshots/03-plans-summary.png)

**4. User approves the plans**

![User approval](docs/screenshots/04-user-approval.png)

**5. Manager dispatches the shared brief to all workers**

![Execution dispatch](docs/screenshots/05-execution-dispatch.png)

**6. Manager polls progress and worker status while they run**

![Progress polling](docs/screenshots/06-progress-polling.png)

**7. All results collected; Manager compares by worker name**

![Report comparison](docs/screenshots/07-report-compare.png)

**8. Manager writes `report.md` — reference only; the user makes the final decision**

![Report update](docs/screenshots/08-report-update.png)

## Config

`config.json` in the plugin root:

```json
{
  "rounds": 3,
  "output_dir": "~/herdr-tasks"
}
```

- `rounds`: default rounds for the optional group chat relay.
- `output_dir`: task output root.

## Output

```
~/herdr-tasks/
├── .current-task
└── <task-name>-<YYYYMMDDHHMM>/
    ├── task.md
    ├── meta.json              # status + worker tab bindings
    ├── report.md
    └── outbox/
        ├── w-claude/
        │   ├── plan.md
        │   └── result.md
        ├── w-codex/
        │   ├── plan.md
        │   └── result.md
        └── ...
```

Each worker writes into its own `outbox/<worker>/` folder. Task commands:

```bash
python groupchat.py task new "<task name>"
python groupchat.py task bind <task> <worker> <tab_id> <pane_id> <agent>
python groupchat.py task list
python groupchat.py task rm <task-dir-name>
```

## Group chat (optional)

`roster.json` defines `speakers` and `observers` (name + pane id). Each round, every speaker writes one line to `outbox/<name>.txt`; observers only read.

```bash
python groupchat.py init
python groupchat.py post "hello"
python groupchat.py round
python groupchat.py log -n 20
python groupchat.py status
```

## License

MIT
