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

**1. 同一项工作，多个不同 agent 竞争（本项目做这个）** —— 提高质量。

```
同一个任务 → Claude Code、Codex、OpenCode、pi、DeepSeek Harness ...
```

每个 agent 在自己的 **workspace**（独立工作目录）里完成；Manager 按 worker 实名对比、选出赢家，写一份 report 供用户定夺。适合新项目、架构、调研、代码评审类竞争。worktree 隔离暂为 TODO。

**2. 不同工作，多个同类 agent 并行（本项目不做）** —— 提高速度，使用 worktree。很多 agent 已经原生做了这个，所以 herdr-taskflow 不重复造。

herdr-taskflow 专注第 1 种：把不同 agent 当竞争 worker，每个 worker 独立 tab、独立工作目录和产出，由 Manager 收齐并汇总。支持 Claude Code、Codex、OpenCode、pi、DeepSeek Harness 或任何 herdr 能识别的 agent。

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

命令行等价：

```bash
herdr plugin action invoke zhenda.taskflow.start-manager
herdr plugin action invoke zhenda.taskflow.end-task
```

## 使用说明

1. 按 `ctrl+b` 松开，再按 `m`：打开 `Manager` tab。
2. 告诉 Manager 任务是什么、要用哪些 agent、思考级别，例如：
   > 任务：给一个待办事项 CLI 工具写架构方案。用 w-claude、w-codex、w-pi 三个 agent 竞争。思考级别：low。
3. Manager 会：
   - 创建 `~/herdr-tasks/<任务名>-<YYYYMMDDHHMM>/`
   - 写统一 brief 到 `task.md`
   - 给每个 worker 开一个 tab，工作目录（workspace）为 `outbox/<worker>/`
   - 先让所有 worker 列出计划（`plan.md`）给你看
   - 你有修改意见就继续改计划，直到你同意才执行并收 `result.md`
   - 实名对比、选出赢家，写 `report.md`
4. 看结果：
   - 汇总：`~/herdr-tasks/<task>/report.md`
   - 各 worker 计划/结果：`outbox/<worker>/plan.md`、`outbox/<worker>/result.md`
   - `report.md` 只供参考，**最终由你定夺**。
5. 按 `ctrl+b` 松开，再按 `e`：结束 task，关闭 worker tab，保留输出。

当前隔离方式是 **workspace only**（每个 worker 自己的文件夹）；worktree 隔离为 TODO。适合先从新项目、架构、调研、代码评审类竞争开始用。Manager 提示词按系统语言自动选择（中文环境用 `manager.md`，其他用 `manager.en.md`）；可用 `TASKFLOW_LANG=zh` 或 `en` 强制指定。

## 截图

一次真实运行：一个任务，四个不同 agent 同题竞争（3D 海滨游乐园）。

**1. 给 Manager 一个任务和要用的 worker agent**

![任务输入](docs/screenshots/01-task-request.png)

**2. Manager 和四个 worker tab**

![Agents 列表](docs/screenshots/02-agents-tabs.png)

**3. worker 先写计划，Manager 汇总给用户确认**

![计划汇总](docs/screenshots/03-plans-summary.png)

**4. 用户确认计划**

![用户确认](docs/screenshots/04-user-approval.png)

**5. Manager 并发派发执行任务**

![派发执行](docs/screenshots/05-execution-dispatch.png)

**6. Manager 轮询进度和 worker 状态**

![进度轮询](docs/screenshots/06-progress-polling.png)

**7. 收齐结果后，Manager 按 worker 实名对比**

![报告对比](docs/screenshots/07-report-compare.png)

**8. Manager 写 `report.md`：仅供参考，最终由用户定夺**

![报告更新](docs/screenshots/08-report-update.png)

## 配置

插件根目录 `config.json`：

```json
{
  "rounds": 3,
  "output_dir": "~/herdr-tasks"
}
```

- `rounds`：可选群聊功能的默认讨论轮数。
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
        │   ├── plan.md
        │   └── result.md
        ├── w-codex/
        │   ├── plan.md
        │   └── result.md
        └── ...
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
