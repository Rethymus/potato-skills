# potato

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.15.1-lightgrey.svg)](SKILL.md)
[![check](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml/badge.svg)](https://github.com/Rethymus/potato-skills/actions/workflows/check.yml)

[English](README.md) | **简体中文**

给编码 Agent 用的技能包。把 Lauren Tan（[@poteto](https://github.com/poteto)）公开发布的 Agent 工程笔记，改写成 Agent 能照着做的工作流，再逐条过一遍预注册的测试。

> [!IMPORTANT]
> 仅供学习参考。与 Lauren Tan 无隶属关系，未经她本人审阅或背书。动手之前先读 `sources.md`：里面标了哪段是从一手材料翻过来的，哪段是我自己改的。

## 里面有什么

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 入口。六条不变量、路由表、五层确定性、输出风格。 |
| `PRINCIPLES.md` | 18 条原则。每条含触发时机、规则、一个自检问题。 |
| `playbooks/` | 12 个任务文件：修 bug、性能、重构、加功能、调查、原型、清债、验收、并行、长跑、自动化、写技能。 |
| `prompts/` | 原版提示词原文、文本清债流程、去 AI 味清单。 |
| `glossary/` | 12 个能把需求说准的术语。 |
| `evals/` | 预注册实验、测试素材、探针、计分脚本、不变量检查器、配色门禁、记分卡，以及每个历史 Bug 类别的定种子随机压力规则。 |
| `DESIGN.md` | 站点为什么长这样：配色与逐对实算、卡片与阴影配方、字号阶梯、土豆的素材从哪来（以及为什么不自己画）、只留下的七种动效、以及不做什么。 |
| `docs/` | 站点源码，手写 HTML + 一份 CSS + 一份 JS，无框架、无 CDN、不下载字体。 |

## 怎么路由

`SKILL.md` 把一种任务形态映射到唯一一个 playbook。六条不变量在全部 playbook 之上，任何 playbook 都覆盖不了它们。请求装不进任何一行时，包会直说装不下，而不是硬套一个最接近的。

## `/potato`：按她的扮法工作

装好之后，输入 `/potato` 加一句话（或单独 `/potato` 指上一条消息）进入模式，整段会话按她的判断顺序与语气工作；`/potato off` 退出。

- 进模式后按你在干嘛选回声：丢来模糊需求 → 六节改写（想要什么 / 我猜真正的问题 / 这句话的问题 / 英文 prompt / 为什么这么改 / 接下来）；问「要不要」→ 判断四行（结论 / 依据 / 如果是我 / 什么会让我改主意）；要动手 → 走 playbook，先复述目标与验收。
- 扮法有三个深度：台词级（禁止停在这）、判断级（及格）、人格级（会反驳、会说「不做」）。
- 判断顺序与四条公理在 `PERSONA.md`；模式契约、三种回声与三个例子在 `POTATO-MODE.md`。

## 实测结果

数字来自 `evals/scorecard.md`。全部运行只用一个模型家族、一个 200 行的 Python 模块、三个已知缺陷。

| 测试 | 运行次数 | 结果 |
|---|---|---|
| 三臂消融：全量包 / 只留原则 / 300 字通用纪律 | 9 | 三臂都是 3/3 满分。任务太简单，分不出差别，所以这项测试证明不了包有用。 |
| 触发准确率：40 条混合请求，跑三轮 | 120 | precision 1.00，recall 0.90 到 0.95，误触发 0 次。 |
| 结构不变量 | 每次一轮 | 6/6 通过，退出码 0。 |

> [!WARNING]
> 别把消融那一行当成利好。在唯一测过的任务上，这个包没有任何可测优势。recall 的缺口是真的，已经改了 description，但那只说明触发词修对了，说明不了 playbook 能改善产出。

## 不覆盖什么

交付环节（PR、commit、技术文档）、前端像素级还原、多个 Agent 的排班。负载、堆、调用链取证的流程也没有。这些缺口写在 `SKILL.md` 的「失效条件」里，不靠暗示全都能干。

## 安装

```sh
git clone https://github.com/Rethymus/potato-skills.git
cp -r potato-skills ~/.workbuddy/skills/potato
```

只给单个项目用，把文件夹放到项目的 `.workbuddy/skills/potato` 下。

改这个包本身时用链接、别用拷贝，改完立刻生效，不用重装一遍：

```sh
ln -s /path/to/potato-skills ~/.workbuddy/skills/potato   # Windows: mklink /J <链接> <目标>
```

拷贝从你动源文件那一刻起就开始漂，链接不会。

## 当站点读

https://rethymus.github.io/potato-skills/ —— 由 `main` 的 `docs/` 目录提供（Pages 源选 *Deploy from a branch*，`main` / `/docs`；不加第二个工作流，这是故意的）。

页面是手写 HTML，会和 Markdown 源漂。第七项结构检查就是拦这个：每个页脚的版本号、每条原则标题、每份场景名、每组提示词、每条站内链接，对不上 CI 就红。

提示词页是全站唯一有左栏的一页：17 组（15 组按她自己的六个阶段排——理解、设计、构建、验证、夜间、原则——加页尾两组补遗），不按热度。每个条目在悬停或键盘聚焦时展开三行——痛在哪、什么时候用、原话长什么样；触摸设备没有悬停，所以那边常显。配色分两层验：36 对 token 加 12 对交互状态。第二层必须有，因为第一层看不见一个没人声明过的组合：导航的悬停项是 `--ink` 压在 `--ink` 上，两套主题都算出 1.00:1，任何 token 对都抓不到它。

## 检查这个包

```sh
cd potato-skills
python evals/harness_check.py
```

一条命令，十六项断言：探针在带缺陷的样本上变红、在参考修复上变绿；8 条判据逐条如此（聚合红了不代表每条都还能咬人）；计分器的 `at_least_2` 聚合与成本换算算得对；隔离扫描器分得清干净目录和混进指令文件的目录；开发环把未改样本判 0/8、参考修复判 8/8；样本单测仍能跑；七项结构不变量全过，其中一项盯站点与 Markdown 是否同步；文件名与路径卫生干净；配色门禁先用两个已知砝码验秤，再拿两套主题的 36 对 token 加 12 对交互状态实算，全部过 AA；节奏门禁在真浏览器里量出每一对相邻元素的空隙，出现 0 间隙、或非标题对小于 0.6 行就红（没有浏览器时它自己跳过，CI 跑的就是跳过这条路）；定种子的压力规则先让八个旧缺陷逐个复活，再用随机和极端输入撞修复本身与当初漏掉它们的门禁；时间流门禁逐条对本地快照验短引，并在页面与条目源之间对编号；pstack 漂移门禁验基线字段、可用技能与 playbook 的分类完整性，有她的 clone 时再对版本、清单与 tree；改包分级门禁验每次改动有没有申报档位、第 2 档有没有证据位、结构变更有没有走草稿。同样的检查在每次推送到 `main` 和每次 PR 时由 CI 跑，见 `.github/workflows/check.yml`。

永远绿的探针分不清修坏了还是修好了。接 CI 的时候它就是这个状态，这条检查就是为了抓这个。

## 改编自 pstack

[pstack](https://github.com/cursor/plugins/tree/main/pstack)，作者 Lauren Tan，MIT 许可。这一版的改动：

- 24 条原则全保留，18 条放主文件，6 条移到用到它的 playbook 里。
- 22 个 playbook 合成 12 个。
- 去掉 Cursor 专有设施：worktree、cloud agent 调度、control-ui、模型 slug、斜杠命令循环。

## 许可

MIT，见 [LICENSE](LICENSE)。原文版权归 Lauren Tan。改写与重组由 Rethymus 完成，改写里的错算我的。
