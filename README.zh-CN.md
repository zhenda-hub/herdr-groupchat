# herdr-taskflow

[English](README.md) | 简体中文

**Multi-agent task orchestration for Herdr.**

## 理念：总-分-总

一个任务进去，分给 worker，收回来一份 report。

```
Manager（总）  →  workers（分）  →  Manager 汇总（总）
```

1. **总**：Manager tab 接一个总任务，决定用哪些 worker / agent。
2. **分**：每个 worker 一个 tab，在自己的工作目录里干活。
3. **总**：Manager 收齐所有产出，写 `report.md`。

## subagent 的两种用法

**1. 同一项工作，多个不同 agent 竞争** —— 提高质量。

```
同一个任务 → Claude Code、Codex、OpenCode、pi、DeepSeek Harness ...
```

每个 agent 在自己的 **workspace** 里独立完成；Manager 对比结果、合并最好的部分或选出赢家。适合设计、架构、疑难 bug、高风险决策。

**2. 不同工作，多个同类 agent 并行** —— 提高速度。

```
任务 A → pi worker 1（worktree 1）
任务 B → pi worker 2（worktree 2）
任务 C → pi worker 3（worktree 3）
```

每个 worker 用独立的 **git worktree**，互不冲突。适合独立模块、测试、大重构。

herdr-taskflow 两种都支持：每个 worker 是独立 tab，有自己的 workspace/工作目录和产出；也可以把 Claude Code、Codex、OpenCode、pi、DeepSeek Harness 或任何 herdr 能识别的 agent 混着用。

只依赖 Python 标准库。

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
