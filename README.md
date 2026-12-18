# herdr-taskflow

English | [简体中文](README.zh-CN.md)

**Multi-agent task orchestration for Herdr.** One Manager, many workers, one report.

Python stdlib only.

## Core architecture: one task in, fan out, one report out

```
Manager  →  workers  →  Manager report
```

1. **Task**: the Manager tab takes one task and picks the workers/agents.
2. **Fan out**: each worker runs in its own tab, with its own output folder.
3. **Report**: the Manager collects all outputs and writes `report.md`.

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
