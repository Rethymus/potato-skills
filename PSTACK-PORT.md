# pstack 通用化移植：把 Cursor 插件变成任意 harness 能读的 skill

pstack 是 Lauren Tan 写给 Cursor 的插件：60 个技能、22 个 playbook、一套指南。
这个文件说明本包怎么把它**编译**成不依赖 Cursor 的 portable skills，而不是把 60 份原文一次性倒进上下文。

- 上游基线：`cursor/plugins` 的 `pstack`，版本 `0.15.51`（commit `0a7e681e52d4`，MIT，Lauren Tan），锁在 `pstack.lock.json`。
- 清单：`pstack.port.json`（60 条，一条不漏）。
- 生成物：`portable/pstack/`（54 个技能目录 + 一份 README）。
- 工具：`python scripts/pstack_port.py`（`list` / `sync` / `emit` / `check`）。
- 一处总检：`python evals/drift.py` 会调用 `pstack_port.py check`。

## 为什么不是全量照搬

照抄 60 个技能进 active context 会同时踩三个坑：

1. **Cursor 的设施词在别家是死指令**：`.cursor/skills` 路径、`AskQuestion`、`Task` / `subagent_type`、`~/.cursor/rules/pstack-models.mdc`、`plugins/cache`。别的 harness 读到只会照字面执行或卡住。
2. **她自己的约束**：技能总数约 100 个就挤爆上下文，模型变强后 pstack 本身也会缩。全量常驻和她的做法相反。
3. **漂移**：复制一份就多一个会过期的手抄本。上游改动应该靠锁 + 重生成追，不靠手改。

所以这里只传输**可迁移的做法**：正文保留，头部补能力要求与缺席时的退路；真正的设施绑定不硬改，标成 `manual` / `excluded` 并写明原因。

## 60 个技能的去向

| 分类 | 数量 | 说明 |
|---|---|---|
| 直接可用（`as-is`） | 40 | 原文不含 Cursor 路径或工具绑定；只加头部与出处，并把斜杠触发词改写成技能名 |
| 需适配（`adapt`） | 14 | 原文含 `.cursor` 路径、子 agent、worktree、`gh`、会话记录或模型配置；工具绑定句已替换成通用说法，头部列出能力退路 |
| 人工重写（`manual`） | 4 | `poteto-mode`（本包 PERSONA / POTATO-MODE 已改写）、`poteto-help`（路由由 SKILL.md 承担）、`automate-me`（绑 Cursor 会话与 create-skill）、`statechart`（自带 497 个脚本与参考文件 4.1MB） |
| 不移植（`excluded`） | 2 | `setup-pstack`（Cursor 插件安装器与 `~/.cursor` 规则）、`make-bot-ui`（绑 Grok Bot webhook 与本地 UI） |

完整逐条状态见 `pstack.port.json`；`python scripts/pstack_port.py list --port adapt` 可只看需适配的。

## 能力契约

生成的 SKILL.md 使用两个占位符：

- `<skills-dir>`：当前 harness 的项目级 skill 目录（如 `.agents/skills`、`.claude/skills`、`.cursor/skills`）。
- `<user-skills-dir>`：当前 harness 的用户级 skill 目录。

能力缺席时按头部退路执行，不假装存在：

| 能力 | 缺席时 |
|---|---|
| subagents | 每个委派步骤自己串行做完，保持同样的产出契约与证据 |
| worktree / 并行工作树 | 每个 worker 用独立 git 分支或临时副本，不共享工作区 |
| `gh` / forge CLI | 停在 PR / issue 步骤，把确切命令或文本交给人 |
| 结构化提问工具 | 用纯文本一次问一个带编号选项的问题 |
| 会话记录目录 | 说明读不到，请用户补记录；不编历史 |
| 每角色模型配置 | 用 harness 默认模型，并说明哪些角色没能分模型 |

## 怎么用

生成物就在仓库里，任意 harness 都能直接读：

```sh
# 只看清单
python scripts/pstack_port.py list
python scripts/pstack_port.py list --port adapt

# 把某个技能复制进当前 harness 的 skill 目录（示例）
cp -r portable/pstack/interrogate <skills-dir>/pstack-interrogate

# 从本机 pstack 源码重新生成全部可移植技能（版本必须与清单一致）
python scripts/pstack_port.py sync --src <pstack-checkout>/pstack --out portable/pstack

# 只生成一个到别处
python scripts/pstack_port.py emit arena --out out/portable
```

已随包发布的技能不需要安装器；如果你的 harness 会扫描一个 skill 目录，把 `portable/pstack/` 里的目录链过去或复制过去即可。

## 改写规则（`scripts/pstack_port.py` 里编码）

- 路径：`.cursor/skills` → `<skills-dir>`；`~/.cursor/skills` → `<user-skills-dir>`。
- 模型配置：`~/.cursor/rules/pstack-models.mdc` → 各 harness 的 per-role 模型配置说明；没有就用默认强模型，并在结果里说明。
- subagent 类型：`Task`、`subagent_type`、`readonly` 等 Cursor 参数 → 通用「子 agent」说法；没有子 agent 就串行。
- 其他：`AskQuestion` → 通用提问；`gh` → forge CLI；会话记录路径 → harness transcript store；`/loop`、`Grok Bot`、`plugins/cache` 等设施词换成通用说法或直接标 `manual` / `excluded`。
- 斜杠命令：description 里的 `/reframe` 等触发词、正文里的 `/create-verification-skill` 等引用 → 普通技能名（把 `/name` 写成 the skill name，例如 the reframe skill）；`/visualize` → harness 自带的图表工具。指向未收录技能的相对链接（如 `../statechart/SKILL.md`）改成文字说明，不留死链。
- 生成后用 `BLOCKERS` 扫一遍，再扫技能斜杠命令与全部相对链接；命中即失败：不允许把未处理的 Cursor 词、命令或死链悄悄发出去。

## 更新 pstack 时

1. 在 `pstack.lock.json` 与 `CONTENT.md` / `PLAYBOOKS.md` 复核新版本（见 `evals/drift.py`）。
2. 改 `pstack.port.json`：新技能补条目、改分类；`manual` / `excluded` 必须有 `note`。
3. 对新改写的技能补 `SKILL_FIXES` 或通用替换，再 `python scripts/pstack_port.py sync --src <pstack-checkout>/pstack --out portable/pstack`。
4. `python scripts/pstack_port.py check` + `python evals/harness_check.py` 全绿才算完。

## 边界

- 这不是把 pstack 的全部 playbook 搬过来；playbook 的落点见 `PLAYBOOKS.md`。
- 生成物是给 agent 读的操作说明，不是教程；拿不准哪个技能该用，先看 `SKILL.md` 路由或 `pstack.port.json` 的 `note`。
- 许可证：pstack 是 MIT；每个生成文件开头的 `pstack-port` 注释保留来源、commit 与作者；改写只做去设施化，不改变原意。
