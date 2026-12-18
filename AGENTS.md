# AGENTS.md

## 项目定位

`herdr-taskflow` 是 herdr 多 agent 任务编排器。核心流程是「总分总 + 同题竞争」：

1. 总管给一个总 task，招多个**不同** agent 当 worker；
2. 统一 brief 并发派发，先让每个 worker 只列计划 `outbox/<worker>/plan.md`；用户审阅并提意见直到同意后，才执行并输出 `outbox/<worker>/result.md`；
3. 总管收集结果、实名对比、选赢家，写 `report.md`（仅供用户参考，最终由用户定夺）。

当前只做「同一项工作，多个不同 agent 竞争」，隔离方式只做 **workspace**（worktree 为 TODO）。「不同工作分给多个同类 agent」很多工具原生支持，本项目不做。

## 任务目录约定（Task）

```
<output_dir>/<简单任务名>-<YYYYMMDDHHMM>/
  task.md                 # 总管写的总任务
  meta.json               # 状态与 worker tab 绑定
  outbox/
    <worker>/             # 每个 worker 的工作目录（plan.md / result.md）
    w-pi/
    w-codex/
    ...
  report.md               # 总管汇总
```

`output_dir` 在 `config.json` 配置，默认 `~/herdr-tasks`。

- 任务目录名：简单任务名 + `-` + 年月日时分（如 `tasks/saas-review-202612182045/`）。
  - 简单任务名去掉空格和路径非法字符，保留中文。
- 每个 worker 在 `outbox/` 下有独立文件夹，既是输出目录也是该 worker 的工作目录。
  - 目录名用 roster 里的 name（如 `w-pi`、`w-codex`）。
  - 用户可按 worker 文件夹查看各自具体输出。
- `task new` 只建 task 目录和空的 `outbox/`；`outbox/<worker>/` 在 `task bind` 时按实际用到的 agent 创建，不按 roster 批量建。

## 清理

- 删除 task = 删除整个 `tasks/<目录名>/`，worker 输出随任务目录一并清除，不残留。
- `task rm` 删除前打印将删除的文件清单。

## 配置文件

仓库根目录 `config.json`：

```json
{
  "rounds": 3,
  "output_dir": "~/herdr-tasks"
}
```

- `rounds` 默认三轮。
- `output_dir` 任务输出目录，默认 `~/herdr-tasks`。
- `groupchat.py round` 默认读取 `config.json` 的 `rounds`；命令行 `--rounds N` 可临时覆盖。
- 配置文件缺失或非法时回退默认 3 轮。

## 命令

- `groupchat.py task new "<任务名>"` — 建 task 目录 + `task.md` + 各 worker 的 `outbox/<worker>/`
- `groupchat.py task list` — 列出 task（名字、时间、大小）
- `groupchat.py task rm <目录名>` — 删整个 task 目录（删前打印文件清单）
- 查看某 worker 输出：直接看 `tasks/<task>/outbox/<worker>/`

## 测试与 CI

- 单元测试在 `tests/`，使用 Python 标准库 `unittest`：`python -m unittest discover -s tests -v`。
- GitHub Actions 工作流 `.github/workflows/ci.yml` 在 push / PR 时运行测试与语法检查。

## 兼容

- 现有平铺的 `outbox/`、`room.jsonl` 保留不动。
