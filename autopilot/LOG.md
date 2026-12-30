# 自动改包流水账

自动流水线改这个包之前，先在这里写一行。`evals/autopilot.py` 会按这一行判能不能发布。

**三档**（定于 2026-12-14）：

| 档 | 改什么 | 发布方式 |
|---|---|---|
| 1 | 只加：新追踪条目、新索引行、新 playbook 落点 | 全自动 |
| 2 | 改既有：提示词组正文、判据、术语、场景步骤 | 全自动，但**必须带证据**（同任务改前/改后对照，或引用未破的检查记录） |
| 3 | 结构：编号、路由表、原则重排 | **只出草稿**，`autopilot/drafts/` 里等人点头，绝不直接进 main |

判据（机器读，别改列）：
- `tier` 只能是 1 / 2 / 3。
- 改到 `prompts/library.md` / `PRINCIPLES.md` / `playbooks/*.md` / `glossary/terms.md` 就是第 2 档起步；只碰 `tracked/` 与 `docs/` 算第 1 档。
- 第 2 档的 `evidence` 必须有内容：写 `gates`（引用与结构检查全绿）或指向一份对照记录。
- 第 3 档的 `approved` 必须是 `user`，并且改动只在 `autopilot/drafts/` 里。
- 改了受保护文件却没有当天的行 → 门禁红，不许发布。

---

| 日期 | 档 | 改了什么 | 证据 | 回滚点 | commit |
|---|---|---|---|---|---|
| 2026-12-14 | 0 | 建基线、playbook 矩阵、漂移门禁（只加尺子，不改内容） | gates | — | c7e16a3 |
| 2026-12-14 | 0 | 建改包分级门禁（第 16 项）与三档规则，未改内容 | gates | — | c40e95f |
| 2026-12-14 | 1 | 追踪改卡片：中文直译在前、双列、展开跨列；条目加 zh/ctx 两字段 | gates | git revert 本提交 | pending |
| 2026-12-15 | 1 | 追踪页手机适配：月份默认收起、卡片压紧、底部说明改折叠 | gates | git revert 本提交 | pending |
| 2026-12-17 | 2 | 吸收 embrace the slop：原型先枚举并排除默认、变体彼此拉远、开关后从怪的里挑；改 prompts/library.md 第 3 组与 playbooks/prototype.md 第 2/4 步 | gates | git revert 本提交 | pending |
| 2026-12-18 | 1 | 新增 /potato 模式：PERSONA.md + POTATO-MODE.md，SKILL 路由与 description 接触发，I9 门禁 | gates | git revert 本提交 | pending |
| 2026-12-18 | 1 | /potato 从改写器升为扮法模式：公理、三个深度、三种回声、失控症状、/potato off；I9 重写 | gates | git revert 本提交 | pending |
| 2026-12-18 | 1 | 提示词页顶部加任务索引（8 条任务直链组号）；I7 增索引形状检查（必在、≤8 条、锚点存在） | gates | git revert 本提交 | pending |
| 2026-12-18 | 1 | README 双语重写 /potato 一节：扮演法四点对应表 + 三种回声 + 四问，语感贴近《诡秘之主》；未改行为与契约 | gates | git revert 本提交 | pending |
| 2026-12-18 | 2 | 修 /potato 四处缺陷：SKILL description/路由行改成模式口径；提问上限统一为一个；I9 逐项锁 B/C 回声标签、三深度、四症状、四问、边界并活验 description；补例子四 C 回声 | gates | git revert 本提交 | pending |
| 2026-12-18 | 2 | /potato 触发条件改成不依赖消息里留没留 /potato 字样（宿主吃掉命令时也能进模式）；空会话只发 /potato 直说在等任务 | gates | git revert 本提交 | pending |
| 2026-12-18 | 1 | 重写中英 README：安装改成一段可交给任意 agent 的 prompt + 各 harness 目录表；站点/门禁/来源/许可全部重写；/potato 一节换成扮演法口吻 | gates | git revert 本提交 | pending |
| 2026-12-24 | 2 | 新增演讲与访谈页（6 场 31 节点，talks/entries.md + docs/talks.html + 第 17 项门禁）；提示词库加第 18 组「先修循环，再接触发器」；导航与计数同步 | gates | git revert 本提交 | pending |
| 2026-12-26 | 1 | 信誉三修：.workbuddy 移出公开仓库（gitignore + 门禁）；公开 last_scanned 状态与 7 天新鲜度门禁；旧实验加时效标注 | gates | git revert 本提交 | pending |
| 2026-12-26 | 1 | 检具三件：质量回归评分器 + autopilot 改既有必须有 quality 记录；/potato 回应契约检查器；机读导出与 llms.txt（门禁 17→20） | gates | git revert 本提交 | pending |
| 2026-12-26 | 2 | 新增 playbook review.md（抽样评审/单向门）与 delivery.md（交付），SKILL 路由加两行 + 提示词按任务索引，站内 12→14 场景，README 不覆盖段更新 | gates | git revert 本提交 | pending |
| 2026-12-26 | 2 | 英文入口 SKILL.en.md（I10 对齐门禁）+ 14 个 playbook 各加英文用途行；scripts/doctor.py 安装体检；README 实测口径；S-03 补 2,500 PR | gates | git revert 本提交 | pending |
| 2026-12-26 | 2 | 补第 7 场访谈 S-07（7 节点）+ 术语 Productivity Theater；prompts/library.md 第 11 组追加「对抗评审 ≠ 评分判官」，跑了 Tier-2 改前/改后盲评 r1/r2（均 PASS 18→18） | quality:q-20261226-tier2-crossfamily-r1 | git revert 本提交 | pending |
| 2026-12-27 | 1 | 例行扫描新鲜度同步：status.json last_scanned=2026-12-27，x 源抓取失败如实记 fail，tracking 页同步 1/3 源失败；未改受保护文件 | gates | git revert 本提交 | pending |

| 2026-12-27 | 1 | 补 5 场公开访谈 S-08..S-12（Perfology、Matt Palmer Q&A、Peter Yang、MTS、X 原生演讲），26 个节点：talks 7 场 38 → 12 场 64；页面、README、导出于版本同步 | gates | git revert 本提交 | pending |
| 2026-12-28 | 1 | 例行扫描新鲜度同步：status.json last_scanned=2026-12-28，X 通路恢复记 x:ok，tracking 页同步 3/3 源正常；未改受保护文件、未收条目 | gates | git revert 本提交 | pending |
| 2026-12-29 | 1 | 例行扫描新鲜度同步：status.json last_scanned=2026-12-29，x/github/pstack 三源 ok，tracking 页同步 3/3 源正常；新帖 2137630422595231887 过门槛拒收进 queue.md，未改受保护文件 | gates | git revert 本提交 | pending |
| 2026-12-29 | 1 | 加 pstack 通用化移植层：PSTACK-PORT.md、pstack.port.json（60 条分类）、scripts/pstack_port.py、portable/pstack/（54 个通用技能）；drift.py 接入覆盖与重生成校验；SKILL 路由与 README 同步 | gates | git revert 本提交 | pending |
| 2026-12-29 | 1 | 修 pstack 通用层：斜杠命令（/reframe 等）改写成技能名，清掉两处死链，check 增加斜杠命令与相对链接断言；重生成 54 个 portable 技能 | gates | git revert 本提交 | pending |
| 2026-12-30 | 1 | 结果验证首跑 outcome-20261230：3 封闭任务 × A/B × 2 轮（A 5/6，B 6/6；B 多花 53%/128% token on perf/flaky）、3 节消融（9/9 隐藏结果不变，不动正文）、Stop hook 等价包装 3/3 且各拦 1 次；只加结果与协议记录 | gates | git revert 本提交 | pending |
| 2026-12-30 | 1 | 记录 outcome 实验五项拍板（按默认）：正文不改、下轮消融 n≥5、agents 判据拆分并重算、任务留本地、不进 docs 导出；JSON 补 decisions 与 agents_split_metrics | gates | git revert 本提交 | pending |
| 2026-12-30 | 1 | 例行扫描新鲜度同步：status.json last_scanned=2026-12-30，x/github/pstack 三源 ok，tracking 页同步 3/3 源正常；新帖 2137749795133354178 过门槛拒收进 queue.md，未改受保护文件 | gates | git revert 本提交 | pending |
| 2026-12-30 | 1 | 决策层实验 outcome-20261230-decision：3 封闭决策题 × A/B/T 各 2 次（全 6/6；token A 202k、B 216k、T 264k）+ 3 节消融各 9 次（27/27 过）；三元素模板按预注册规则不进包；只加结果与协议记录 | gates | git revert 本提交 | pending |
| 2026-12-30 | 1 | 证据页补 E5 两轮结果并移除「第二轮还没跑」过期文案 | gates | git revert 本提交 | pending |
