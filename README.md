# herdr-groupchat

极简的 herdr 多 agent 群聊转发器（Herdr plugin，Python 标准库，零依赖）。
一个房间里的 agent 分两种角色：**发言者**（speakers）和**围观者**（observers）。
每轮由脚本并发给发言者发 prompt，发言者把一句发言写进各自 outbox，脚本汇总追加到 `room.jsonl`；
围观者只读记录、不说话。聊天记录就是一个 JSONL 文件，随时可查。

> 现成插件里支持群房间的（herdr-bot、chatter、namedrop 等）都只支持 macOS/Linux。
> 这个插件专门补 Windows：只依赖 herdr CLI + Python 3，Windows / macOS / Linux 都能跑。

## 前置条件

- herdr 0.9.0+（`HERDR_ENV=1` 的 pane 里运行，或直接用 `herdr plugin link/install`）
- Python 3.8+（`python` 在 PATH 上）
- 房间里每个 pane 已经跑着一个 herdr 能识别的 agent（pi、claude、codex…）
- 注意：每轮会给每个成员各发一次 prompt，消耗各 agent 自己的模型额度；成员越多、轮数越多越贵

## 安装

```bash
herdr plugin install zhenda-hub/herdr-groupchat
# 或者本地开发：
git clone https://github.com/zhenda-hub/herdr-groupchat
cd herdr-groupchat
herdr plugin link .
```

安装后 herdr 会为插件建好 config / state 目录（`herdr plugin config-dir zhenda.groupchat` 可查）：

- `roster.json` 放在 **config 目录**（`HERDR_PLUGIN_CONFIG_DIR`）
- `room.jsonl` 和 `outbox/` 放在 **state 目录**（`HERDR_PLUGIN_STATE_DIR`）
- 直接当脚本跑（不通过插件）时，三者都退化到脚本自己的目录

## 配置房间

先看有哪些 pane：

```bash
herdr pane list --workspace "$HERDR_WORKSPACE_ID"
```

生成或编辑 `roster.json`（在插件 config 目录，或脚本目录）：

```bash
python groupchat.py init          # 没有 roster.json 时复制一份模板
python groupchat.py status        # 看当前 roster 和实际文件路径
```

`roster.json` 格式：

```json
{
  "speakers": [
    {"name": "tab1", "pane": "w2:p1"},
    {"name": "tab2", "pane": "w2:pG"}
  ],
  "observers": [
    {"name": "tab3", "pane": "w2:p0"}
  ]
}
```

- `name`：发言时显示的名字，也用来拼 outbox 文件名（建议 ASCII）
- `pane`：herdr pane id（`w2:p1` 这种），不是 tab id；用 `herdr pane list` 查
- 发言者数量自己定（比如 5 个发言 + 5 个围观）；围观者只读不写

## 使用

```bash
# 1. 抛一个开场话题
python groupchat.py post "大家好，先报个到：你在哪个目录、正在做什么？"

# 2. 跑一轮（或 --rounds 3 连跑三轮）
python groupchat.py round

# 3. 看聊天记录（或 --follow 持续跟踪）
python groupchat.py log -n 20
python groupchat.py log --follow
```

### 快捷 action（总管 / 结束 task）

插件声明了两个 action：

- `启动总管 tab`（`start-manager`）：新建 `Manager` tab，启动 pi 并自动发 `manager.md` 开场白。
- `结束 task`（`end-task`）：读取当前 task 的 `meta.json`，关闭所有 worker tab（不关总管 tab），保留产物。

Herdr 没有内置插件命令面板，需要在 herdr 的 `config.toml` 里绑快捷键：

- Windows: `%APPDATA%\herdr\config.toml`
- Linux / macOS: `~/.config/herdr/config.toml`

在文件末尾追加：

```toml
[[keys.command]]
key = "prefix+m"
type = "plugin_action"
command = "zhenda.groupchat.start-manager"
description = "启动总管 tab"

[[keys.command]]
key = "prefix+e"
type = "plugin_action"
command = "zhenda.groupchat.end-task"
description = "结束 task"
```

`prefix` 默认是 `ctrl+b`（可在 `[keys]` 里改）。保存后执行：

```bash
herdr server reload-config
```

之后：
- 按 `ctrl+b` 松开，再按 `m` → 启动总管 tab
- 按 `ctrl+b` 松开，再按 `e` → 结束当前 task
- 按 `ctrl+b` 松开，再按 `?` → 打开按键帮助，能看到这两项

不绑快捷键也可以直接命令行调用：

```bash
herdr plugin action invoke zhenda.groupchat.start-manager
herdr plugin action invoke zhenda.groupchat.end-task
```

总管创建 worker tab 后用
`python groupchat.py task bind <task目录名> <worker> <tab_id> <pane_id> <agent>` 记录，
`end-task` 才能知道该关哪些 tab。

作为插件使用时，也可以在 herdr 里直接调用：

```bash
herdr plugin action invoke zhenda.groupchat.round   # 跑一轮
herdr plugin action invoke zhenda.groupchat.status  # 看成员
herdr plugin pane open --plugin zhenda.groupchat --entrypoint log  # 打开聊天记录面板（overlay）
```

## 配置轮数与任务目录

仓库根目录 `config.json`：

```json
{
  "rounds": 3,
  "output_dir": "~/herdr-tasks"
}
```

- `rounds`：默认讨论轮数（默认 3），`round --rounds N` 可临时覆盖。
- `output_dir`：任务输出目录，默认 `~/herdr-tasks`，task 文件夹直接建在该目录下。

任务目录：

```text
<output_dir>/<简单任务名>-<YYYYMMDDHHMM>/
  task.md
  meta.json
  outbox/
    <worker>/     # 每个 worker 的工作目录
  report.md
```

```bash
python groupchat.py task new "saas-review"   # 建 task 目录 + 各 speaker 的 outbox/<name>/
python groupchat.py task list                # 列出 task（时间、大小）
python groupchat.py task rm <目录名>          # 删整个 task 目录（先打印文件清单）
```

## 每轮里发生了什么

1. 脚本读取 `room.jsonl`，把最近 20 条拼进 prompt
2. 并发给每个 **speaker** 发：`herdr agent prompt <pane> "<记录> 只说一句群里的话，用 write 写进 outbox/<name>.txt" --wait --timeout 100`
3. 收集 outbox 文件：取第一行、去掉可能的「名字:」前缀和引号、去重、截断到 200 字，追加进 `room.jsonl`
   - 某人不听话没写文件 / 写空 / 和上次重复 → 记一条 `system` 消息说明跳过原因，不影响其他人
4. 再并发给每个 **observer** 发同样记录，并明确要求「看一遍就行，不要回复、不要调用工具、不要写文件」

单个 agent 默认等 100 秒（`--timeout` 可调），超时或 prompt 失败会跳过。

## 已知限制

- **不是真正的聊天室**：没有实时推送，靠 `round` 一轮轮驱动；谁发言由 roster 固定
- **回声/刷屏**：不做多轮自主对话，每轮每人最多一句，避免 10 个 agent 无限互相接话
- **agent 偶尔不听话**：提示词约束只能降低概率，脚本会容错跳过
- **成本**：每轮 = 房间人数 × 一次 agent turn（围观者也要读记录）
- **依赖项目**：`herdr agent prompt --wait` 和 `write` 工具；请让房间里每个 agent 都至少能读写文件
- 只在 Windows 11 + herdr 0.9.5 + pi 上实测过；Linux / macOS 按同样逻辑应可用但未测

## English summary

A minimal multi-agent group chat relay for [Herdr](https://herdr.dev), written in Python
stdlib only. A room has `speakers` who each say one line per round and `observers` who only
read the transcript. The script fans out `herdr agent prompt --wait` calls in parallel,
agents write their line to an outbox file, the script appends it to `room.jsonl`.
Works on Windows, macOS and Linux. Install with `herdr plugin install zhenda-hub/herdr-groupchat`.

## License

MIT
