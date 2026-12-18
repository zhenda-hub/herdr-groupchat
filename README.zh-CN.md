# herdr-taskflow

[English](README.md) | 简体中文

**Multi-agent task orchestration for Herdr.** 一个 Manager，多个 worker，一份 report。

只依赖 Python 标准库。

## 核心架构：总-分-总

```
Manager（总）  →  workers（分）  →  Manager 汇总（总）
```

1. **总**：Manager tab 接一个总任务，决定用哪些 worker / agent。
2. **分**：每个 worker 一个 tab，在自己的输出目录里干活。
3. **总**：Manager 收齐所有产出，写 `report.md`。

## 快速开始

安装：

```bash
herdr plugin install zhenda-hub/herdr-taskflow
```

在 herdr 的 `config.toml` 末尾追加（Windows：`%APPDATA%\herdr\config.toml`，Linux/macOS：`~/.config/herdr/config.toml`）：

```toml
[[keys.command]]
key = "prefix+m"
type = "plugin_action"
command = "zhenda.taskflow.start-manager"
description = "启动 Manager tab"

[[keys.command]]
key = "prefix+e"
type = "plugin_action"
command = "zhenda.taskflow.end-task"
description = "结束 task"
```

执行 `herdr server reload-config`。`prefix` 默认是 `ctrl+b`。

1. 按 `ctrl+b` 松开，再按 `m`：打开 `Manager` tab。
2. 告诉 Manager 任务是什么、要用哪些 agent。
3. 按 `ctrl+b` 松开，再按 `e`：结束 task，关闭 worker tab，保留输出。

命令行等价：

```bash
herdr plugin action invoke zhenda.taskflow.start-manager
herdr plugin action invoke zhenda.taskflow.end-task
```

## 配置

插件根目录 `config.json`：

```json
{
  "rounds": 3,
  "output_dir": "~/herdr-tasks"
}
```

- `rounds`：默认讨论轮数。
- `output_dir`：任务输出根目录。

## 输出

```
~/herdr-tasks/
├── .current-task
└── <任务名>-<YYYYMMDDHHMM>/
    ├── task.md
    ├── meta.json              # 状态 + worker tab 绑定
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

每个 worker 写自己的 `outbox/<worker>/` 目录。task 命令：

```bash
python groupchat.py task new "<任务名>"
python groupchat.py task bind <task> <worker> <tab_id> <pane_id> <agent>
python groupchat.py task list
python groupchat.py task rm <task目录名>
```

## 群聊（可选）

`roster.json` 定义 `speakers` 和 `observers`（name + pane id）。每轮每个 speaker 写一句到 `outbox/<name>.txt`，observer 只读。

```bash
python groupchat.py init
python groupchat.py post "大家好"
python groupchat.py round
python groupchat.py log -n 20
python groupchat.py status
```

## License

MIT
