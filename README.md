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

**1. Compete for quality** — the same task goes to several *different* agents.

```
same task → Claude Code, Codex, OpenCode, pi, DeepSeek Harness ...
```

Each agent works in its own **workspace**; the Manager compares the results, merges the best parts, or picks a winner. Good for design, architecture, tricky bugs, and high-stakes decisions.

**2. Parallel for speed** — different tasks go to several *same-kind* agents.

```
task A → pi worker 1 (worktree 1)
task B → pi worker 2 (worktree 2)
task C → pi worker 3 (worktree 3)
```

Each worker gets its own **git worktree**, so edits do not collide. Good for independent modules, tests, and large refactors.

herdr-taskflow supports both: every worker is a separate tab with its own workspace/working folder and outputs. Mix any agents — Claude Code, Codex, OpenCode, pi, DeepSeek Harness, or any herdr-recognized agent.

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

1. `ctrl+b` → `m`: open a `Manager` tab.
2. Tell the Manager the task and which agents to use.
3. `ctrl+b` → `e`: end the task — closes its worker tabs, keeps outputs.

CLI equivalent:

```bash
herdr plugin action invoke zhenda.taskflow.start-manager
herdr plugin action invoke zhenda.taskflow.end-task
```

## Config

`config.json` in the plugin root:

```json
{
  "rounds": 3,
  "output_dir": "~/herdr-tasks"
}
```

- `rounds`: default discussion rounds.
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
        │   ├── r1.md
        │   ├── r2.md
        │   └── r3.md
        ├── w-codex/
        │   └── r1.md ...
        ├── w-dsh/
        │   └── r1.md ...
        ├── w-opencode/
        │   └── r1.md ...
        └── w-pi/
            └── r1.md ...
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
