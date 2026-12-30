# 出处、核验、取舍

这一份是给人看的，也是给自己留的底账。改这个技能包的人先读这里。

## 一 一手来源（全部亲自打开核过）

| # | 内容 | 链接 | 时间 | 核验 |
|---|---|---|---|---|
| 1 | 本技能包的主义来源：pstack 插件包（60 技能 / 24 原则 / 22 playbook） | `github.com/cursor/plugins/tree/main/pstack` | 抓取于 2026-12-09，v0.15.51 | 稀疏克隆到本地逐个读完原则与 playbook |
| 2 | 24 条原则 | pstack `skills/principle-*/SKILL.md` | 同上 | 24 个文件全部读完，`skills/` 下计数确为 60，`principle-*` 恰 24 |
| 3 | 文本清债 Prompt | `x.com/poteto/status/2128595523787431957` | 2026-12-03 | 原文逐字取得，见 `prompts/text-debt.md` |
| 4 | 7 层确定性清单 + 痛批 "software factory" | `x.com/poteto/status/2130046873268334977` | 2026-12-07 | 原文逐字取得（2,929 字符，含七层清单全文与演讲视频链接）；七层清单已进 `prompts/library.md` 读法一节 |
| 5 | 许愿式四条指令 | `x.com/poteto/status/2126754224843473374` | 2026-11-28 | 原文逐字取得；评论区有"对我没用"的反例，已在提示词库标注 |
| 6 | `be empirical` | `x.com/poteto/status/2127183911050690606` | 2026-11-29 | 原文取得 |
| 7 | `restate in your own words` | `x.com/poteto/status/2104744961904394699` | 2026-09-28 | 原文取得；作者补充"先说十分钟语音再让它复述" |
| 8 | `learn new words` 12 术语 | `x.com/poteto/status/2128224903812006072` | 2026-12-02 | 12 个词逐个核对，与词汇表一致 |
| 9 | 用 Bot 自动化任何事（语音脑暴 / 一次一个问题 / 触发器） | `x.com/poteto/status/2123159537016533493` | 2026-11-18 | 长文全文取得 |
| 10 | Samwise 代码库园丁 Bot | `x.com/poteto/status/2129302748898484386` | 2026-12-05 | 原文取得 |
| 11 | "读格鲁夫学管 Agent" | `x.com/poteto/status/2127525487660683349` | 2026-11-30 | 原文就 12 个词，取得 |
| 12 | 转载/策展文（本项目的起点） | `x.com/boss_leo_liu/article/2130271276753457356` | 2026-12-08 | 全文取得 |

一手素材是 pstack 的稀疏克隆，未入库。按上表链接可自行复查。

## 一之二 她说的（公开对话，逐字或口播）

这一层之前整层缺席。技能文件是她的**结论**，对话是她的**过程**：切分依据、放弃条件、被质疑时的加固，全在这里。

| # | 内容 | 链接 | 时间 | 核验 |
|---|---|---|---|---|
| 13 | 演讲《All Code Is Slop (Except Mine)》全片 | `youtube.com/watch?v=O_zcc6Xl12g` | 2026-11-11，AI Engineer Code Summit | 抓取口播中文全译与「按口播+幻灯片」整理两版，交叉比对；字幕轨道取不到（timedtext 需签名），故以两份独立转录为准 |
| 14 | Matt Pocock 直播对谈，1:14:41 | `x.com/poteto/status/2102050467505430555`（22,699 赞） | 2026-09-21 发布 / 2026-10 直播 | 中文逐字稿全文取得（约 2.9 万字），覆盖信任阶梯、内循环/外循环、CLI 与判断的分工、队列缓冲、单向门 |
| 15 | YC《The Light Cone》：《The Rise of AI Coworkers》 | `youtube.com/watch?v=y1-9yeYLJUo` | 2026-11 | 中文逐字稿全文取得（kejun/blogpost 转写）；含最小循环定义、抗评审过拟合的自我修正、「4,000 PR」口径 |
| 16 | Matt Palmer 播客：软件工厂、技能与 token 成本 | `podcasts.apple.com` #866 | 2026-11 | 取得节目简介与时间戳；「技能堆到 1000 个占 10% 窗口」一句出自此场 |
| 17 | Grok Bot 团队官方访谈（Roman Ugarte 同场） | 同上 #15 | 2026-11 | 用于核对产品侧事实（七周上线、bot 身份与权限），不入方法论正文 |

**这层带来的三个纠正**（都写进了页面）：

- 「70% token 花在验证」是**她同事 Cindy 的数字**，不是她的；她自己的说法是「大部分」。
- 她的 PR 口径随月份与场合漂移：1,000 / 800 / 2,000 / 2,500 / 4,000 都出现过，且均为自报。
- 她**退出了**跨模型家族的对抗评审，理由是过拟合。上一版把 `/interrogate` 讲成纯粹的加分项，是错的。

## 一之三 她写的（其他仓库，非 pstack）

| # | 仓库 | 是什么 | 抓取 | 用在哪 |
|---|---|---|---|---|
| 18 | `poteto/brainmaxxing` | 16 条工程原则的原始文本 + 六个技能（reflect / ruminate / meditate / plan / review / brain）+ 两个 hook | 2026-12-13，逐文件 raw 拉取 | 页面里的 `.said` 引用块全部出自 `brain/principles/*.md`；分组照她的 Core / Architecture / Verification / Delegation / Meta |
| 19 | `poteto/noodle` | 早期技能集（945 星），含 `brain/` 目录与 `reflect` 的**路由检查** | 同上 | 「先问能不能变成 lint，能就不写笔记」的原始写法；证明「技能是写下来的流程」不是后来的说法 |
| 20 | `poteto/verification-skill-example` | `verify-atlas` 技能 + 34 个功能文件的功能地图模板 | 同上 | 第 07 组的 `feature map` 具体形状 |
| 21 | `poteto/plugins` | pstack 所在仓库（387 星） | 同上 | 与本地稀疏克隆互校版本 |

`brainmaxxing` 的原则文件只有 700–1,600 字节/条，写法统一：一句主张、一段 **Why**、一组 **Pattern**、一条 **The Test**。本站的「判据 / 边界」字段就是照这个结构加的——不是我们发明的格式，是她的。

## 一之四 别人写的（二手与批评，只用来说明边界）

| # | 内容 | 链接 | 用途 |
|---|---|---|---|
| 22 | `xdlkc.github.io` 2026-11-18 的 Pyramid 深度分析 | 同上 | 五层顺序、`0.8^10` 算式、四层证据链的交叉核对 |
| 23 | `qubitlab.cc` 按口播+幻灯片整理 | 同上 | 标注最严谨的一份：明确区分「她说的」与「别人摘要加满的」 |
| 24 | `atlasnote.ai`（英文） | 同上 | 边界：PR 清单、缺陷率、成本都不可独立核查 |
| 25 | Medium《One Engineer, 2,500 PRs a Month》 | 同上 | 数字口径漂移的逐项对照；对「PR 数 ≠ 产出」的质疑 |

二手只用来**证伪与定边界**，不用来补事实。凡二手与口播冲突，以口播为准，并在页面里写明冲突点。


## 二 我没能核到的

- **"单月 1.1 万 PR、0.5% 回滚率"**：出自访谈与她本人叙述，没有公开统计口径。PR 粒度、是否含 Bot 自动提交都未知。当方向参考，不当基准线。
- **各处浏览量/收藏量**：X 页面上的数字随抓取时间变化，且策展文里的"质量分"是他自家工具算的，第三方无法复核。本文只把这类数字当"热度参考"。
- **"提速 552 倍 / 省 40% Token"等实测**：都是个案，没有公开基准与方法。技能包里因此没写任何绝对数字，只保留了"必须验"的流程。
- **85 词视觉交互词表**（`x.com/xulijian1994/status/2129744718510924188`）：只看了索引，没逐条核，词汇表里标为"延伸，用到再查"。

## 三 我做的取舍（与原作不同，出错算我）

**删掉的**：pstack 里所有绑定具体设施的机制。worktree/cloud agent 调度、`origin pr` / `gh` 两套 forge 分支、`control-ui` / `control-cli` 驱动、具体模型 slug（`claude-opus-5-5-xhigh-fast` 等）、`/loop` 命令、Bot 专属 UI。这些在你这里跑不起来，留着只会让 Agent 去调用不存在的东西。

**压掉的**：22 个 playbook 合成 12 个。合并逻辑是"用户会用同一句话提的，放一起"。autopilot-full / autopilot-stack / babysit / shipping / worktree-cleanup 这五个是给无人值守批量合 PR 用的，重且窄，只把其中通用的纪律（验证者不能是作者、一次只落一个、冲突就报不自己乱 rebase）收进 `playbooks/longrun.md` 和 `playbooks/parallel.md`。

**补上的**（pstack 里没有，散在她帖子里）：许愿式提示词、词汇杠杆、非技术人的自动化四要素、语音脑暴。

**没补的**（她讲得多，本包没收）：「管 Agent 像管人」（格鲁夫那套）。一手依据只有一条 12 词的帖子 + 他人口述，撑不起一节。宁可空着，不拿二手当一手。

**改写的**：所有英文原文转中文，并补了中文写作特有的毛病（去 AI 味文件的第二部分）。这不是直译，直译会带走英文语感，在中文里读起来反而更假。

**保留英文的部分**：`prompts/` 里所有原版提示词一字未改。改一个词就不是她的提示词了，效果无法归因。

## 四 许可与致谢

pstack 是 MIT，版权 Lauren Tan（2026）。本技能包是对它的改写与重组，同样按 MIT 对待：可以改，可以分发，保留这段说明。

原始的 60 技能版在 `github.com/cursor/plugins/tree/main/pstack`，她的个人仓库还有 `poteto/how`、`poteto/noodle`、`poteto/brainmaxxing`、`poteto/verification-skill-example`。

如果你要的是完整工程设施（真并行、真 PR 流水线），去装原版。这一版是给"没有那套设施，但仍想要那套判断力"的场景用的。

## 五 更新这份技能包

- 她更新 pstack 后：`git -C _research/cursor-plugins pull`，对比 `skills/principle-*` 有无新增或改写。原则是这套东西里最稳的部分，优先级最高。
- 你自己用出错时：不要只在该文件里改一句话。按 `playbooks/skill-authoring.md` 第 7 节，先判断是"这条规则写错了"还是"这条规则该变成检查"。同一个坑踩第二次，就该改结构。
- 每次改动记一行进下面的变更记录，写清为什么。

## 六 变更记录

| 日期 | 改了什么 | 为什么 |
|---|---|---|
| 2026-12-09 | 首版 | 从 pstack 一手源码 + 12 条原帖蒸馏 |
| 2026-12-13 | 提示词库 9 组 → 11 组，按六个阶段重排 | 原先把顺序表放在页尾，读者要滚到底才知道该先用哪条；现在阶段就是导航。新增 `how`/`why`/`teach`、`architect`/`arena`/原型两条，并把 `bro`/`ketchup`、`show-me-your-work` 并进现有组 |
| 2026-12-13 | 补回三处漏掉的原文 | `sharpen` 少了「可实验定输赢的做原型、偏好留给人」一段；`reframe` 少了「多问题先分叉」与 `No padding`；`interrogate` 少了定意图 / 重跑 / 丢掉三个环节。漏的原因都是只读了帖子里被转发最多的那段，没回到 `skills/*/SKILL.md` |
| 2026-12-13 | 新增 `CONTENT.md` 覆盖矩阵 | 扩容前先数：60 个技能里读者能直接用 30 个，已进 13、部分 3、未进 10、不进 4；未进的 10 条里 5 条已被场景文件覆盖，真空白 5 条。没有这张表，「内容太粗」只能靠感觉吵 |
| 2026-12-13 | 提示词库 11 组 → 15 组，新增「读法」与三组 | 前三轮都只读了 pstack（她的结论层）。这轮补上对话层与仓库层：演讲、两场直播、一场播客、四个个人仓库。新增 07 验证优先、10 文本盲法消融、12 队列而非当场修——三组都是她反复讲、而站里一条都没有的 |
| 2026-12-13 | 每条加「她的判据 / 失效边界 / 原话」 | 判据取自 `brainmaxxing` 原则文件的 **The Test** 段；原话保留英文，不再只给译文。判据是「换成任何资深工程师也成立」的反面 |
| 2026-12-13 | 间距改成「一行」为单位的节奏，新增 `evals/rhythm.py` | 上一轮把间距换成六级 px 序列就以为修完了。错在「0 不是一个数值」：表格跟在引言后面时引言没有规则，间隙正好 0，grep 数值永远 grep 不到「没有规则」。段距依据 webtypography.net 2.2.2（块间距离 = 基本行距），标题上下比依据 typographymaster（上方 1.5–3× 段距 / 下方 0.5–0.75×） |
| 2026-12-26 | 信誉三修（0.16.1） | `.workbuddy/` 移出公开仓库并加门禁；`tracked/status.json` 公开最近扫描、track.py 7 天新鲜度；旧实验（scorecard / trigger）标时效 |
| 2026-12-26 | 质量回归、`/potato` 契约、机读导出、两个新场景（0.17.0） | 改既有内容须附 quality 盲评记录；mode_check 验真实回应契约；导出 prompts/talks/tracked JSON 与 llms.txt；新增 review.md / delivery.md |
| 2026-12-26 | 英文入口与安装体检（0.17.1） | `SKILL.en.md` + 14 个 playbook 英文一行（I10 锁对齐）；`scripts/doctor.py` 报 installed 状态与重名；S-03 补 2,500 PR 一手数字 |
| 2026-12-26 | 质量基线 + 源级状态（0.17.2） | 跑出首轮两臂盲评 `q-20261226-baseline-r1/r2`（无包 6 → 包 17，PASS）；按实测把 `POTATO-MODE.md` 的验收改成显式 `Acceptance:` 并复测；`status.json` 增 `source_status`，抓取失败与「没新内容」分开，页面与 `track.py` 同步 |
| 2026-12-30 | 决策层实验（0.18.4） | 3 个封闭决策题（选型/需求取舍/拆分裂取）三臂 A/B/T 各 2 次 + 3 节消融各 9 次，共 45 次；全过隐藏判据；B +7% token、三元素模板 +30% 且按预注册规则不进包；`results/outcome-20261230-decision.json` 与 protocol 决策层段 |
| 2026-12-30 | 记录结果验证的五项拍板（0.18.3） | 按默认：正文不改、下轮消融 n≥5、agents 拆成夹具率+字节降幅（8/8 次 4/4，字节 40.5%–55.4%）、任务留本地、不进 docs 导出 |
| 2026-12-30 | 结果验证首跑（0.18.2） | 3 个封闭仓库任务（隐藏检查）+ 强基线 vs 包各 2 次 + 3 节消融 + Stop hook 等价包装；`results/outcome-20261230.json` 与 `protocol.md` 结果段；包正文未改 |
| 2026-12-29 | 修移植层斜杠命令与死链（0.18.1） | 生成技能的描述/正文残留 `/reframe` 等 Cursor 斜杠命令与 `../poteto-mode`、`../statechart` 死链；neutralize_slashes 统一改成「the `name` skill」与文字说明，blockers 新增斜杠命令检查与相对链接校验，重生成 54 个技能 |
| 2026-12-29 | pstack 通用化移植层（0.18.0） | `PSTACK-PORT.md` + `pstack.port.json`（60 条全量分类：40 as-is / 14 adapt / 4 manual / 2 excluded）+ `scripts/pstack_port.py` 生成 `portable/pstack/` 54 个通用技能；`drift.py` 接入覆盖度与重生成校验 |
| 2026-12-27 | 补 5 场公开对谈（0.17.4） | 对照公开访谈档案逐场核 YouTube 元数据后补 S-08 Perfology 演讲、S-09 Matt Palmer 11-20 问答、S-10 Peter Yang 14 个 bot、S-11 MTS 对谈、S-12 X 原生 2,500 PR 演讲；talks 7 场 38 节点 → 12 场 64 节点，页面、README 与导出同步 |
| 2026-12-26 | 第 7 场访谈 + 第 2 档首次回归（0.17.3） | 补 Latent Space「Deep Dive on Grok Bot 1.0」（7 节点：PR 构成、In Your Own Words、约 100 技能上限、跨家族判官、原则 vs bug 清单、pstack 会消失、生产力剧场）；`prompts/library.md` 第 11 组补「对抗评审 ≠ 评分判官」；术语表补 Productivity Theater；Tier-2 改前/改后盲评 r1/r2 均 PASS（18→18） |
| 2026-12-13 | 写下三条自我纠正 | ① 70% 是 Cindy 的不是她的；② 她退出了跨模型对抗评审（过拟合）；③ 数字口径漂移且未经审计。此前把这三处都讲满了 |
| 2026-12-14 | 复核 pstack v0.15.51（12-04 之后无新提交）；补第 16、17 组与第 10 组「盲法卫生」 | 12-04 那批改动（`/no-prose`、eval playbook 的控制项、`/reframe` 配方）在 v0.15.51 里，逐文件对过后发现站里缺三块：数字七问、上下文重建、盲法卫生的五条非协商项。编号不重排，16/17 放页尾补遗，因为前十五组的号已被场景文件与追踪条目引用 |
| 2026-12-14 | 覆盖矩阵组号纠偏，新增 I8 门禁 | 表里 `no-prose` 写成 11 组（实在 10 组），`interrogate` 与 `correct` 的组号互换，`automate-me` 指向 09 组（实际靠 `playbooks/automate.md`）。这类漂移肉眼看不出来，所以让 `invariants.py` 逐行验「已进 · NN 组」指向的组里到底有没有这个技能名 |
