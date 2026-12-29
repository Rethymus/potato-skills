# potato

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.18.1-lightgrey.svg)](SKILL.md)
[![check](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml/badge.svg)](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml)

[English](README.md) | **简体中文**

一个给编码 agent 用的技能包。把 Lauren Tan（[@poteto](https://github.com/poteto)）公开发表的 agent 工程笔记，整理成 agent 照着就能做的工作流；能测的放进预注册实验里跑过，测不了的写明为什么。

> 非官方整理。与 Lauren Tan 无隶属关系，也未经她审阅或背书。哪段是一手转述、哪段是我改写，`sources.md` 逐条标了出处。

## 里面有什么

| 路径 | 内容 |
|---|---|
| `SKILL.md` · `SKILL.en.md` | 入口：何时加载、六条不变量、路由表；英文入口与中文同结构（playbook 正文仍中文，每个开头有英文一行） |
| `PRINCIPLES.md` | 18 条原则，每条带触发时机、规则、一个自检问题 |
| `playbooks/` | 14 个场景：修 bug、性能、重构、加功能、调查、原型、清债、验收、并行、长跑、自动化、写技能、抽样评审、交付（PR/commit/文档） |
| `prompts/` | 18 组可复制的提示词（英文原句 + 中文说明），另有文本清债流程与去 AI 味清单 |
| `glossary/` | 她列过的 12 个词，外加工程里的高频词 |
| `PERSONA.md` · `POTATO-MODE.md` | `/potato` 模式：判断顺序、四条公理、三种回声 |
| `tracked/` · `CONTENT.md` · `PLAYBOOKS.md` · `pstack.lock.json` | 追踪她的公开更新；60 个技能、22 条 playbook 各自落在哪；对账到 pstack 哪一版 |
| `PSTACK-PORT.md` · `pstack.port.json` · `portable/pstack/` | pstack 的通用化移植：54 个可移植技能从锁定上游生成，4 个人工重写、2 个不移植；带能力契约与缺席退路，用 `scripts/pstack_port.py` 重建 |
| `talks/` · `docs/talks.html` | 十二场公开演讲、播客与访谈：逐场拆成带时间戳的节点，配解读、核心观点与可复用 prompt |
| `evals/` | 20 项门禁：预注册实验、探针、记分器、配色与排版实测、压力规则、演讲页同步、质量回归与 `/potato` 契约自检、机读导出 |
| `scripts/` | `doctor.py` 安装体检：各家 harness 是否装了、是不是同一份、有没有重名 |；`pstack_port.py` 编译并校验 pstack 通用层 |
| `docs/` · `DESIGN.md` | 站点源码（手写 HTML / CSS / JS）与设计说明 |

## 安装

### 把这段丢给任意 agent

能跑命令的 agent（Claude Code、Codex、Cursor、WorkBuddy、dsh、OpenClaw、Hermes 都行）会自己找对目录装好；纯聊天窗口会回你几条命令，自己贴进终端跑。

```
Install the agent skill pack from https://github.com/Rethymus/potato-skills so every coding agent on this machine can load it as a skill named potato.

1. Clone the repo once to ~/.agents/skills/potato (Windows: %USERPROFILE%\.agents\skills\potato). If it is already there, run git pull instead. Keep this folder as the only copy.
2. For each harness below that I have installed, link that folder into its skill directory with a directory symlink (Windows: mklink /J); copy only if links fail. Skip harnesses that are not installed. If a target exists and is not this pack, stop and tell me.
   - Claude Code: ~/.claude/skills/potato
   - WorkBuddy:   ~/.workbuddy/skills/potato
   - OpenClaw:    ~/.openclaw/skills/potato
   - Hermes:      ~/.hermes/skills/potato
   Codex, Cursor, dsh, OpenCode and other tools that follow the Agent Skills standard read ~/.agents/skills already. For any other harness that loads SKILL.md from its own folder, find that folder in its docs and link there too.
   Do not also create a project-level copy in a workspace that already holds this repo: with both user-level and project-level present, some hosts list the same skill twice.
3. Verify that SKILL.md exists in the installed folder and its YAML frontmatter has name: potato.
4. Reply with the paths you created and how to invoke the skill in each harness.
```

### 各家去哪找

| 工具 | 用户级目录 | 项目级目录 | 怎么调 |
|---|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/potato/` | `.workbuddy/skills/potato/` | 对话里发 `/potato <任务>` |
| Claude Code | `~/.claude/skills/potato/` | `.claude/skills/potato/` | `/potato <任务>` |
| Codex | `~/.agents/skills/potato/`（也读 `~/.codex/skills/`） | `.agents/skills/potato/` | `/skills` 里选，或 `$potato` |
| Cursor | `~/.cursor/skills/potato/`（也读 `~/.agents/skills/`） | `.cursor/skills/potato/` | `/potato` 或 `@potato` |
| dsh | `~/.dsh/skills/potato/` 或 `~/.agents/skills/potato/` | `.dsh/skills/potato/` | `/potato <任务>` |
| OpenClaw | `~/.openclaw/skills/potato/` | `<workspace>/skills/potato/` | 重启 gateway |
| Hermes | `~/.hermes/skills/potato/` | — | `/potato`（每个已装技能就是斜杠命令） |

仓库本身就是一个技能目录：`SKILL.md` 在根上。克隆时目标目录直接起名 `potato`，别再多套一层 `potato-skills/`。

**这份目录表查到哪一步**：WorkBuddy 在本机实装并验过（2026-12-26，`python scripts/doctor.py`）；Claude Code 的链接在本机存在，但没启动该工具实测过；其余五家的目录来自各家 2026-12-18 的文档，未在本机装过。装完跑一次 `python scripts/doctor.py`：它逐家报 `linked` / `copy` / `missing`，并指出当前工作区里有没有会重名的项目级副本。

### 手动装

```sh
git clone https://github.com/Rethymus/potato-skills.git ~/.agents/skills/potato
ln -s ~/.agents/skills/potato ~/.claude/skills/potato   # 按你用的工具挑几行
# Windows: mklink /J "%USERPROFILE%\.claude\skills\potato" "%USERPROFILE%\.agents\skills\potato"
python scripts/doctor.py   # 体检：哪家装了、是不是同一份、有没有重名
```

只给单个项目用，就把同一份文件夹放到对应工具的项目目录（`.agents/skills/potato`、`.claude/skills/potato` 等）并提交。

也可以走社区 CLI：`npx skills add Rethymus/potato-skills -g`，它认得几十种工具的目录。

改这个包本身时用链接，别用拷贝：拷贝从你动源文件那一刻起就开始漂。

## `/potato`：服下魔药，然后扮演

> 非凡者喝下魔药，得照着序列名称所指的那种逻辑去活，药力才会慢慢消化。
> 只背台词不算扮演；入戏太深、忘了「你只是在扮演」，那是失控的前兆。

这个包把她的工作方式当作一瓶魔药。装好之后，在会话里发一句 `/potato`（后面跟你的请求；单独发就取你上一条消息），整段会话进入扮演状态；`/potato off` 退出。它不学她的口头禅，也不搬她的原句，只按她判断事情的顺序来想，按她说话的规矩来写，守住她不肯越的那条线。

**扮演守则**

- **贴逻辑，不背台词。** 从四条公理往下推，遇到没见过的题不查表。原则的名字是事后给结论起的名字，不是开口先贴的标签。
- **消化有三层。** 换口吻、换格式，那是台词级，停在这儿只是 cosplay；每个结论标清证据级别，每个方案说清放弃了什么，才算及格；会反驳你，会说「不做」，会先花十分钟弄个原型再回答，才算把这瓶药消化下去。
- **会反噬。** 失控有四种样子：教条化（满嘴原则名）、装腔（学口癖、自称土豆）、编造（替她表态）、揽活（从改写需求一路滑到替你全干完）。每一样都配了刹车。
- **你只是在扮演。** 不声称自己是 Lauren，不写「她一定会这么想」，不署她的名。被问「你是她吗」，直接说不是，这是她的方法模式。

**三种回声。** 进了模式，她看你递过来的是什么，给的回声不一样：

| 你发来的 | 她回什么 |
|---|---|
| 一段含糊的需求 | 六节改写：你想要什么 / 我猜你其实要解决的是 / 这句话的问题 / 改写后的 prompt / 为什么这么改 / 接下来 |
| 一个「要不要」「选哪个」 | 判断四行：结论 / 依据（哪句跑过、读过、猜的） / 如果是我 / 什么会让我改主意 |
| 一件要动手的事 | 走对应 playbook，开口先三行：目标复述 / 最小一步 / 验收 |

每次开口前，她还要过四个问题：答的是问题还是那句话；哪句跑过、读过、猜的；有没有更省一步；是不是在讨好。

判断顺序与四条公理在 `PERSONA.md`；模式的完整契约、三个深度、四问、失控症状、三种回声与四个例子在 `POTATO-MODE.md`。

## 怎么路由

`SKILL.md` 把一种任务形态对到唯一一个 playbook。六条不变量在全部 playbook 之上，谁都不能覆盖。装不进去的请求，包会直说装不下，不硬塞给最接近的一个。

## 实测结果

数字来自 `evals/scorecard.md`，跑在 2026-12-09 的初版（20 文件 / 90KB）上；之后没重跑，当历史记录看，不是现行指标。全部只用一个模型家族、一个 200 行的 Python 模块、三个已知缺陷。

| 测试 | 次数 | 结果 |
|---|---|---|
| 三臂消融：全量包 / 只留原则 / 300 字通用纪律 | 9 | 三臂都是 3/3。任务太简单，分不出差别，这项测不出包有没有用。 |
| 触发准确率：40 条混合请求 × 3 轮 | 120 | precision 1.00，recall 0.90 到 0.95，误触发 0 次。 |
| 结构不变量 | 每轮 | 9 项全过，退出码 0。 |

消融那一行别当利好读：在唯一测过的任务上，这个包没有任何可测优势。recall 的缺口是真的，后来改了 description，但那只能说明触发词修对了，说明不了 playbook 能改善产出。

## 不覆盖什么

前端像素级还原、多个 agent 的排班没有完整流程；`review.md` 与 `delivery.md` 只给抽样评审与交付的流程，不含回滚脚本与 PR 模板。负载、堆、调用链取证的流程也没有。这些缺口写在 `SKILL.md` 的「失效条件」里，不靠暗示全都能干。

## 站点

<https://rethymus.github.io/potato-skills/> 是同一份内容的网页版。Pages 直接取 `main` 的 `docs/`，没有第二个工作流；手写 HTML，配一份 CSS、一份 JS，没有框架、CDN，也不下载字体。

手写页面容易和 Markdown 文稿走散，所以结构不变量逐项对：页脚版本号、每条原则标题、每个场景名、每组提示词、每条站内链接。对不上 CI 就红。

提示词页左边有一列阶段索引：18 组按她排的六个阶段分组（理解、设计、构建、验证、夜间、原则），页尾另补三组。鼠标悬停或键盘聚焦某一项会展开三行：痛在哪、什么时候用、原话长什么样；触屏没有悬停，三行常显。

配色分两层实算，48 对前景/背景全过 WCAG AA：36 对色板 token，12 对交互状态。第二层是后加的，因为第一层看不见没人声明过的组合。导航悬停项曾是 `--ink` 压 `--ink`，两种主题都只有 1.00:1。

版式为什么长这样，写在 [DESIGN.md](DESIGN.md)。

## 检查这个包

```sh
python evals/harness_check.py   # 20 项，全过退出码 0
```

需要 Python 3。装了 Chrome 会多跑一段真实浏览器测量；没有就跳过并注明。

它查的是量具本身还准不准，不是内容看着像不像：

- **探针还咬人吗。** 缺陷样本上必须红，参考修复上必须绿；每条判据单独验，不只看聚合。计分器、隔离扫描器、开发环、样本单测各有自检。
- **十项结构不变量。** 站点与文稿同步；覆盖矩阵写的组号真存在、正文里真有那个技能名；`/potato` 契约齐全；引用的条目与组号能落回真实位置；`SKILL.en.md` 与中文入口的路由目标一致、14 个 playbook 都有英文一行。
- **发布卫生。** 文件名全 ASCII，正文没有本机绝对路径；扫的是「将要提交的树」，未跟踪的新文件也算。
- **配色 48 对、间距实测。** 秤先称准再去量；节奏检查在真浏览器里量相邻元素的空隙，出现 0 间隙、或非标题对不足 0.6 行就红。
- **14 条历史压力规则。** 先让 8 个旧 bug 逐个复活，再拿随机与极端输入撞修复和门禁本身。
- **三份后加的账。** 追踪条目的短引逐字对快照；pstack 基线、技能与 playbook 分类是否完整；每次改包有没有申报档位与证据位。
- **改包的质量回归。** 第 2 档改既有受保护内容（删/改非空行）时，必须附 `quality:<run-id>` 盲评记录且 verdict=pass；只写 `gates` 会红。评分器自检好样本全过、坏样本降分。
- **`/potato` 回应契约。** 读一份真实回应判它是 A/B/C 哪种回声并验契约：六节、英文 prompt 12–180 词且含 Acceptance、B 四标签带证据级别、C 三行、整段 ≤1 问号。只锁说明书文本的那种检查不再算数。
- **机读导出。** `docs/data/{prompts,talks,tracked}.json` 与 `docs/llms.txt` 必须与三份源一致；每个提示词/节点/条目有稳定 id，改源不重新导出就红。

同样的检查在每次 push 和每次 PR 时由 GitHub Actions 跑，见 `.github/workflows/check.yml`。永远绿的探针分不清修好还是修坏；CI 第一次接通时就是这个状态，第 1 项为它而设。

## 来源与改编

规则和大部分提示词来自她的 [pstack](https://github.com/cursor/plugins/tree/main/pstack)（MIT）。这一版保留 24 条原则（18 条放主文件，6 条并进用到它的 playbook），把 22 条 playbook 压成 14 个场景（12 个承自她，2 个从演讲页补的评审与交付），去掉只在她那套 Cursor 设施里成立的东西：worktree、云端 agent 调度、control-ui、模型 slug、斜杠命令循环。

pstack 之外还从她公开的帖子、回复和仓库里补了三样：许愿式提示词、用词杠杆、非技术人的自动化四要素。每一条的出处都在 [sources.md](sources.md)。

## 许可

MIT，见 [LICENSE](LICENSE)。原文版权归 Lauren Tan，重写与重新组织由 Rethymus 完成。与 Lauren Tan 无隶属关系，未经她审阅或背书；改写里出的错由我负责。
