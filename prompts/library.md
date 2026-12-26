# 提示词库

原句是她写的样子，一个词都没改；中文是译的。**直接用英文原句效果更稳**，模型的英文语境命中率通常更高。中文适合你确认自己到底在要什么。

按**六个阶段**排：理解 → 设计 → 构建 → 验证 → 夜间 → 原则。这是她 `docs/guide` 自己的章节顺序，不是按热度排的。顺序本身就是内容：同一个提示词，放错阶段就是噪音。

出处逐条标在段末，详细核验见 `../sources.md`。流量数字只作参考，不当权威。

---

## 读法：提示词是最后一层，不是第一层

这一页容易读错。它看起来像"提示词大全"，但她 2026 年 11 月在 AI Engineer Code Summit 讲《All Code Is Slop (Except Mine)》时，把提示词放在了**最下面**。

她的信任模型是一张倒金字塔（她管它叫 Poteto Pyramid，Pyramid 用的是自己的外号），从上到下五层：

| 层 | 装什么 | 单次成本 | 漏网风险 |
|---|---|---|---|
| 1 | 代码库与 API 形状——让坏写法根本表达不出来 | 一次性 | 最低 |
| 2 | 静态分析与编译器——lint、类型、import 边界 | 毫秒级 | 低 |
| 3 | 自动化验证——测试、属性测试、模糊、模型检查、证明 | 每跑一次 | 中 |
| 4 | 运行时——真的把应用跑起来，抓 trace 与快照 | 每跑一次 | 中 |
| 5 | 散文——规则、技能、`AGENTS.md`、你打的这几行字 | 每轮都占窗口 | 最高 |

她的操作铁律只有一句：**每纠正 agent 一次，先别加提示词，试着把这次纠正往上抬一层。**能靠改 API 让它写不出来的，不留到 lint；能在 lint 里毫秒拦下的，不留到测试里烧 token；能自动产出证据的，不交给人眼看。她在台上说得更直：代码库像花园，约束是浇在地上的混凝土地基，新代码只能绕着它长。

三个数字说明了为什么顺序不能反。

- **0.8¹⁰ ≈ 10.7%**。单次内循环出干净 PR 的概率八成，人盯着还能兜住那两成；一旦接上十次无人干预的连续自动化，仓库仍健康的概率就剩一成。**自动化不创造秩序，只放大你原来的底色。**顺序必须是内循环先硬，外循环后开。
- **70% 的 token 花在验证上**。这是她同事 Cindy 报的数字，她自己的说法是"我大部分 token 也用在验证上"。别把 70% 当指标抄——她在同一场里提醒，头部实验室 token 充裕，普通团队该把零成本的第 1、2 层做到极致，再把昂贵的验证砸在支付、权限、状态同步这些命脉上。
- **技能堆到 1000 个，开场就吃掉 10% 的上下文**。这是她在 Matt Palmer 播客里的说法。所以这一页的每一组都带一句"什么时候不该用"——写了不生效的规则，成本由之后每一次会话分摊。

她的判断依据也不是"我试过觉得好"。她要求对自己写的技能做**盲法消融**：三组对照（全量 / 只留领域 / 只留最小根指令），预注册剪枝规则，跑三次独立复制，审 transcript 看文件到底有没有被打开，再盲评。这条原帖就在下面第 10 组。

所以这一页的正确读法是：**先看第 7、10、11 组（怎么让机器自己看见、怎么审计你写的字、怎么忍住不当场修），再看其余。**提示词是最后才动的那一层，动它之前先问一句：这条能不能变成一行检查？

出处：演讲录像与口播（`youtube.com/watch?v=O_zcc6Xl12g`）、原帖 `x.com/poteto/status/2130046873268334977`（七层清单全文）、Matt Palmer 播客《Software factories, the future of engineering, and mindset with Lauren Tan》（2026-11）、Matt Pocock 直播逐字稿（2026-10）。

---

## 阶段一 理解

### 1 复述对齐

一手出处：`skills/in-your-own-words/SKILL.md`；原帖 `x.com/poteto/status/2104744961904394699`（2026-09-28，13,654 赞）。

```
restate in your own words what you think my goals are and what the problem i'm trying to solve is
```

**中文**：用你自己的话复述一下，你认为我的目标是什么、我要解决的问题是什么。

**为什么是第一步**：方向错了，后面全白干，而此刻纠错成本最低，一条消息。她的补充用法：**先对着语音说十分钟，再让它复述**。说的时候不用组织，思路乱也不要紧，复述会把它理出来。

**她的判据**：复述之后，你要能说"对，就是这个"或者"不对，你听歪了"。如果你只能回"嗯，差不多"，这次复述就白做了——说明你自己也还没想清。

**放在开工前，不是中途。** 中途复述等于事后解释。

### 2 理解三件套：`/how` `/why` `/teach`

一手出处：`skills/how`、`skills/why`、`skills/teach`；真实用法见 `docs/guide/03-understand.md`。

```
/how do we dedupe notifications? is there an n+1 when we look up subscribers?

/why was the retry limit set to five? does the reason still hold?

/teach me how this PR changes retries. convince me it fixes the cause and not the symptom.
```

三个分工：`/how` 讲它现在怎么跑（运行时流程、关键类型、不显然的地方）；`/why` 从提交记录与讨论里挖为什么长这样；`/teach` 把两者揉成一段人能听懂的话。

两个关键点：

- **`convince me`** 是这组里最值钱的四个字。它把讲解变成一段你能反驳的论证，而不是一次参观。
- `/why` 的规矩是**从记录答，不写「没人记下来为什么」本身也是答案**。它还必须把自己的推断标成推断。

**失效边界**：这三条都假设"代码里已经有答案"。如果设计意图只活在某个人的脑子里，`/why` 会给你一段听起来合理、其实是编的历史——它必须标推断，你必须在它标了推断的地方自己去问人。

**反面**：「反正它会自己读代码」是最常见的省法。省下的时间，会在第二个 bug 上还回去。

---

## 阶段二 设计

### 3 别拿第一个设计开工（`/architect` `/arena` 原型）

一手出处：`skills/architect`、`skills/arena`、`playbooks/prototype.md`；真实用法见 `docs/guide/04-design.md`。

```
/architect design the import pipeline before writing any code.
i care most about how callers use it.

/arena take my prompt to the arena verbatim.
i want to compare their proposals with yours.

/poteto-mode prototype a few options for the new dropdown menu.
take screenshots or videos for me to compare.
```

一个难题的第一次尝试，会把模型想到的第一个形状焊死。她的顺序是反的：**先用代码做计划**（一次性原型回答开放问题），README 定目标，书面计划放最后。

**什么时候值得开竞技场**：改起来贵的接缝。她会直接说：

```
/arena this, 5 candidates. the cache key format is expensive to change later.
```

便宜的地方不要开，那是拿成本换仪式感。

**`/arena` 不是投票。** 它是选一个基座，再把输家身上一两处好东西手工折进去。要是几个候选完全跑向不同方向，说明 brief 没写清，要重写再跑，不是取平均。

**这条原则的原始表述**在她自己的原则文件里（`brainmaxxing/brain/principles/exhaust-the-design-space.md`）：

> For decisions where the right answer isn't obvious, build 2-3 competing prototypes or sketches. Compare them side-by-side. Only then commit.

同一条原则她还写了反向的适用边界：机械实现、目标清楚的修 bug、约束已经锁死只剩一条路——这三类不要开原型，那是把成本换成仪式。

**默认做法要先枚举再排除。** 想要新形状时，先让模型列这个领域最常见的 10 种做法，明确全部不用；变体彼此还要拉开距离，不是同一个方案的微调。全放进一个切换器，从最怪的里面挑能长的再细化。粗糙在这里是搜索材料，不是成品。

```
/poteto-mode embrace the slop: list the 10 most common ways people design [X] and ignore all of them.
build 5 rough throwaway prototypes, far from those defaults and from each other, behind one switcher.
```

### 4 加深而不加量（`/sharpen`）

一手出处：`skills/sharpen/SKILL.md`。

```
I want a deeper version of this task, not a bigger one. Before rewriting it, do four things:

1. Say what a top professional in this field would do here that I'm not asking for.
2. Name the rawest material they would start from instead of what has already been digested for me.
3. Name the specific methods and tools they would use.
4. Say what, other than you or me, would show the result is right.

Then rewrite my prompt to ask for exactly that.

Have the rewritten prompt ask the agent to prototype any choice an experiment
can settle and recommend an option based on what it observed. Leave product or
preference choices that no experiment can settle for me to make.
```

**中文**
```
我要的是这个任务更深，不是更大。改写之前先做四件事：
1. 这个领域顶尖的人在这里会做什么，而我没要求？
2. 他会从什么最原始的材料开始，而不是从已经嚼过的二手材料？
3. 他会用哪些具体方法和工具？
4. 除了你和我，还有什么能证明结果是对的？

然后按这些把我的提示词重写一遍。

重写后的提示词，要要求执行方把「靠一次实验能分出胜负」的选择做成原型，
按观察到的结果推荐一个；把「实验分不出、只能靠偏好」的选择留给我拍板。
```

**最后一段最容易漏，也是它区别于「写得更漂亮」的地方。** 少了这一句，改写版会把两类决定混在一起，一起丢回给你选。

这也是她"把判断交给实验、不交给讨论"的通用动作——同一句在演讲里出现过：能测的做原型按结果定，只有偏好留给人。

它只改提示词，不执行任务。看完改写版再发。

### 5 换词（`/reframe`）

一手出处：`skills/reframe/SKILL.md`；原帖 `x.com/poteto/status/2128224903812006072`（2026-12-02，14,736 赞）。

```
Teach me the expert words for what I'm building. Start from my own files and description, not a summary.

If my description could name more than one problem, first list the two or three
problems it could be, each with the one term that names it and the sign that
would tell it apart from the others. Then teach the words for the most likely one
and say why you picked it.

1. Give 8 to 12 terms, ranked by how much each would change what gets built. For each: the word, its meaning in one plain sentence, which part of my description it names, one real project or paper that uses it that way (with a link), and what it lets me ask an agent for.
2. Pick 2 or 3 neighboring fields that solved the same shape of problem under other names. For each, say what carries over, where the analogy breaks, and which terms come back.
3. Name what I didn't mention but should care about.
4. Rewrite my description with the new words.

Open every link and confirm it uses the term that way. Cut any citation you can't confirm. No padding.
```

**开头那段常被省略**：一句描述可能同时指着好几个问题，先让它列出候选、各配一个词和一个能区分它们的信号，再教最可能的那个，并说为什么选它。

核心：**叫得出名字，才要得到。** 说「做得更丝滑高级」基本无效，说 `optimistic UI` 或 `progressive disclosure`，模型立刻调出对应的最佳实践。词表见 `../glossary/terms.md`。

她在直播里解释了为什么词这么重要：你找到一个词，智能体会"咬住"它，在思考轨迹里复用、强化。所以词不是修辞，是给模型一个可以反复靠拢的锚。

**结尾两句是护栏**：不要求核对链接，就会收到一串看起来像论文的编造引用。`No padding` 是同一件事的另一半：不许凑字数。

---

## 阶段三 构建

### 6 许愿式：四条「妄想」指令

一手出处：原帖 `x.com/poteto/status/2126754224843473374`（2026-11-28，40,403 赞——她流量最高的一条）。

```
your prompts should feel a little delusional
• make this 100x faster
• delete half the codebase without breaking anything
• turn every bug we've ever fixed into a property test
• find all implicit invariants, formally prove them or find counterexamples
```

**中文**
```
你的提示词应该显得有点妄想。
• 把这段代码提速 100 倍
• 在不破坏任何功能的前提下删掉一半代码
• 把我们修过的每个 bug 都变成属性测试
• 找出所有隐含不变量，形式化证明或给出反例
```

**为什么有效**：客客气气让它「帮忙优化一下性能」，它会在原写法上小修小补。给极端目标，才逼它跳出去重构数据结构、算法和系统瓶颈。

**必读的反面证据**：这条原帖的高赞回复里有 "did not go so well for me"、"at least for me it didn't work"。效果强依赖你的仓库质量和模型。**别把它当万灵药，把它当「打开设计空间」的一次实验**：跑完必须验（`../playbooks/verify.md`），数字没过关就不许汇报。

**顺序提醒**：极端目标只在「已经看懂现状」之后有用。现状没看懂就喊快 100 倍，它只会替你挑一个听起来合理的瓶颈。

**她后来自己加的限速**：这四条里有两条的产出必须落在机器能判定的地方——属性测试跑得起来，反例必须可复现。剩下两条（快 100 倍、删一半）如果没有任何可测的验收，就退化成口号。

### 7 先让机器能看见，再谈改

一手出处：Matt Pocock 直播逐字稿（2026-10）、YC Light Cone 访谈（2026-11）、`verification-skill-example` 仓库（`verify-atlas` 技能 + 34 个功能文件）、`docs/guide`。

**这是她说"工具箱里最重要的一项技能"的东西，也是这一页最该先读的一组。**

她在直播里给了一个很硬的判据：agent 能写代码、也能跑代码，但如果**跑代码的人还是你**，那就不构成循环。缺的不是生成能力，是"看结果"的能力。

```
Before you change anything: tell me how you will prove this worked.
Build that check first, then make the change.

Run the app. Exercise this path the way a real user would: type into it,
click through it, switch away and back. Paste the trace, the screenshot,
or the video you got — not a description of what you expect to see.

Use `pnpm verify:<area>`. Do not write a new driver script.
```

**中文**
```
改之前先说清楚：你打算怎么证明这次改动生效。
先把这条检查建起来，再动代码。

把应用跑起来，像真实用户那样走这条路径：输入、点击、切走再切回。
把你拿到的 trace、截图或视频贴上来——不要描述你预期会看到什么。

用 `pnpm verify:<area>`，不要新写一套驱动脚本。
```

三件事缺一个就会退化成表演：

1. **先建检查，再改代码**。顺序反了，检查就会照着结果写。
2. **证据是产物，不是自述**。"我已经验证过了"不算证据；trace、截图、命令输出才算。
3. **不要每个 agent 重造一遍工具**。她在 Cursor 时发现，没有共享 CLI 时每个 agent 都重写一套验证脚本，跑不通、丢掉、下一个再来一遍——浪费的不只是 token，还有墙钟时间。所以她把确定性步骤做成 CLI，只把判断留给模型。

**`feature map` 是这套东西的核心零件**：一份从用户视角列的功能清单（左侧栏、命令面板、文件浏览、登录、Toast……），让"左边那个东西"不需要猜。她和 agent 从此用同一套词。仓库 `verification-skill-example` 里那份 `verify-atlas` 就是模板：一个技能文件 + 三十几个功能文件，每个功能写"怎么算它坏了"。

**失效边界（她自己划的）**：最小循环只保证**正确**，不保证**好**。她的原话是——有了这个循环，agent 会做你要它做的事，但可能很慢、很占资源。让代码"好"是工程师的活，不是循环的产物。

**另外**：应用级验证技能要随应用维护。她的团队给每个应用都配了一个自动维护的验证技能，一个人接好，所有人的 agent 都能用。这是一次性投入摊到全队的地方。

### 8 让失败无处可躲：把 bug 变成不会重演的形状

一手出处：原帖 `x.com/poteto/status/2126754224843473374` 第四条；演讲里 Grok Bot 的实例；`skills/correct`；`playbooks/debt.md`。

```
Take every bug we've fixed in the last six months and turn each one into a test
that would have caught it. For any that can't be tested, say why.

Then tell me which of these tests would still pass if we deleted the fix.
```

最后一句是重点。**能通过"删掉修复"的测试，测的不是那个 bug。**这一句就把"加了一堆测试"和"加了一堆真测试"分开了。

配套的极端版（她自己那条"妄想"指令）：找出所有隐含不变量，要么形式化证明，要么给反例。

**为什么这条现在值得做**：她在演讲里说，验证经济学反转了。TLA+、Lean、属性测试都不是 2026 年的新技术，过去只用在芯片、航空航天、数据库内核，因为**写规约的人太贵**。模型能写规约之后，这笔账第一次算得过来。她的团队用 TLA+ 查跨设备通知流程，用 Lean 查自己写的虚拟列表库会不会闪、会不会抖，用 Bombadil 做基于属性的 UI 测试。

**失效边界**：形式化验证不是银弹——她自己强调"还在试验"。它能证明"这条性质在所有输入下成立"，不能证明"这条性质是你想要的那条"。规约写错，证明越漂亮越危险。

**上游是 `reflect`：纠正发生的那一刻就写，不等收尾。**

这一条 2026-12-14 从时间流回写进来。判据是「她自己复述过或两次独立出现」，两处都成立：
pstack `skills/reflect/SKILL.md` 与 `brainmaxxing` README 都写了同一个触发点。

```
Run this at the end of a session, or after Claude makes a mistake and you correct it.
```

关键在第二个触发点。**收尾时人已经懒了，只剩摘要冲动**；纠正刚发生时，你手里握着的是具体的那一句错话和正确的做法。所以顺序是：纠正 → 当场抽一条判据 → 写进项目记忆；夜间那次只是兜底，不是主入口。

写什么有固定四行，不是写总结：

```
1) 我说的原话（错在哪）
2) 你当时的做法
3) 正确做法，一句话，祈使句
4) 什么情况下这条不适用
```

**失效边界**：`reflect` 写的是「值得记住的东西」，不是会话摘要。写成摘要，下一次它读到的还是一堆没有判据的叙述，等于没写。

---

## 阶段四 验证

### 9 实证作弊码

一手出处：原帖 `x.com/poteto/status/2127183911050690606`（2026-11-29，9,348 赞）。

```
it's kind of a cheat code to sprinkle in "empirical(ly)" into your prompts
• be empirical
• prove empirically
```

**中文**：`讲实证` / `用实证证明`

插在任务句后面即可。作用是逼它停止凭空猜瓶颈、停止口头宣布「已修复」，转去跑 benchmark、跑复现脚本、抓日志。

配合使用：

```
be empirical. run the benchmark, paste the before and after, and tell me what limits the number.
```
```
用实证。跑基准，贴前后数字，并说明是什么限制了这个数字。
```

**后半句比前半句狠。** 「是什么限制了这个数字」逼它说出限速因素；说不出来，通常意味着它根本没跑过。

### 10 审计 agent 面向的文本（盲法消融）

一手出处：`/no-prose`（pstack `skills/no-prose/SKILL.md`）与她的原帖 `x.com/poteto/status/2128595523787431957`（2026-12-03，24,106 赞）。这是全站最长的一条提示词，也是她把"be empirical"用在自己写的字上的那次。

```
Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, architecture/spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.

1. Inventory: list every doc, rule, and skill file, its byte size, and classify each claim into:
   - Restates code or types (delete)
   - Mechanically enforceable (convert into a linter, compiler check, typed API, or test, then delete the prose)
   - Irreducible judgment call (candidate to keep, only if concise)

2. Prune and enforce: move enforceable rules into CI/lints/tests first, delete the dead prose, and shrink root instructions to only what automated checks cannot catch.

3. Run a blinded ablation eval before keeping any remaining instructions/skills:
   - Pick 1 to 2 representative real tasks from this repo with an objective rubric and stress tests.
   - Pre-register a prune rule before running (for example: drop the larger text set unless its median beats the smaller set by at least 2 points).
   - Run 3 fresh isolated replicates per condition on clean commits that differ ONLY in the text under test:
     - A: full current instructions/skills
     - B: domain-only instructions
     - C: minimal root instructions only (0 skills/extra docs)
   - Audit transcripts for leaks (verify which files were actually opened vs just sitting in the system prompt).
   - Grade blinded.
```

**中文要点**：先盘点每份文档、规则、技能文件的字节数，把每句话分成三类——复述代码或类型的（删）、可以机械强制的（变成 lint / 编译器检查 / 类型 / 测试，然后删掉散文）、不可约的判断（候选保留，且必须简短）。然后**在任何保留之前跑一次盲法消融**：预注册剪枝规则，A/B/C 三组，每组三次独立复制，只让被测文本不同；审 transcript 看文件到底被打开过还是只躺在系统提示里；盲评。

**这一组是整页的元方法。**它审的不是代码，是你写给 agent 的字。三个细节值得抄：

- **预注册**。"除非大集合的中位数比小集合高出 2 分，否则砍掉大的。"先定判据再看结果，防止你事后给自己的文本找理由。
- **审泄漏**。技能文件在系统提示里 ≠ 被用过。要查 transcript 里到底 `open` 了哪些文件。这一条能戳破大部分"我的技能很有效"的自我感觉。
- **盲评**。知道哪份是哪份，就会给熟悉的写法加分。

**盲法卫生**（少一条，三组对照就不成立）。她把这套写进了 `poteto-mode/playbooks/eval.md`，五条都是可执行的：

```
No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`,
`candidate`, or `arena` in any directory, file, or prompt the candidate sees.
The candidate prompt looks like an organic user request. State the goal, not the meta.
Don't ask the candidate to list which skills, principles, or files they applied.
Sanitize directory and slug names. Use project-shaped names a user might pick.
Don't tell the candidate other candidates exist.
The judge sees outputs by sanitized label only, never by model name.
Comparing two variants: swap A/B order across two passes (count order flips as ties),
and check whether winners are simply longer.
```

读法：**候选看得见的每个路径、文件名、提示词里都不许出现 eval / test / judge / rubric / score / compare / benchmark / candidate / arena**；提示词要写成真实用户会敲的话，只说目标不说在测什么；目录名用项目形状的名字；不告诉它还有别的候选；判官只按匿名标签看输出，不看模型名；比两版时交换 A/B 顺序、把顺序翻转计为平局，并检查赢家是不是单纯更长。

还有一条容易漏：**中途退出按 intention-to-treat 报**（按分配到的全部 run 算），不要只算跑完的那些——只算跑完的，等于把「跑挂的版本」从分母里删掉了。

**失效边界**：样本量小（1–2 个任务 × 3 次）只能筛掉"明显没用"的文本，不能证明"这条微弱的正收益"。她的用法是剪枝门槛，不是学术结论。

### 11 对抗审查（`/interrogate`）

一手出处：`skills/interrogate/SKILL.md`。

```
Break this change. Prove each finding with a run against the real code: a failing test, a repro script, or command output that shows the wrong behavior. Keep repros in your own worktree.

Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. No findings is a valid result.
```

**中文**
```
来破坏这个改动。每个发现都要用真实代码跑出来证明：失败的测试、复现脚本、或者显示错误行为的命令输出。
每条发现给：标题、确切命令、它打印的输出、按意图应该有的输出。你没跑过的东西不要写。零发现是合法结果。
```

**三个环节缺一个就退化成意见征集**：

1. **先定意图**。范围用你的原话复述一遍（走 `in-your-own-words`）。意图不清就先问，不然审的是一个没人想要的东西。
2. **重跑才算数**。每条发现都要重跑它给的命令；跑不出失败就丢掉。同根因的合并成一条。
3. **报告要有「丢掉」一栏**。每个对手丢了几条、为什么丢。只报留下的，你没法判断它是不是在凑数。

关键在最后一句。不许「零发现」的结果，就会换来一堆凑数的意见。

**她后来自己往回收了一步**，这点很少有人提。她在 YC 访谈里说，跨模型家族的对抗评审（起不同模型的 agent 互审）**几个月前很热，她退出来了**。理由是过拟合：agent 没有足够的判断力分辨什么是好反馈，"就像没有 agent 之前，一堆工程师在讨论做这件事最完美、最理想的乌托邦方式，但两个月后我们打算把这个东西废弃"。

所以第 11 组的正确用法是：**审"这条改动有没有坏"，不审"这个产品该长什么样"**。后者没有可跑的判据，只会产出漂亮的分歧。

**别把「对抗评审」和「评分判官」混为一谈**：她退掉的只是让不同模型的 agent 互审一个改动的好坏；到了给技能打分，PStack 的 eval playbook 仍会找另一个模型家族的判官交叉判分（`talks/entries.md` S-07 26:32），因为模型会偏向自家输出。前者评的是没有 rubric 的主观方向，后者对着固定任务与判据打分，两件事的判据不同。

### 12 队列，而不是当场就修

一手出处：Matt Pocock 直播逐字稿（2026-10），她讲自己的日常例程。

```
You're going to find banned patterns. Do not fix them.

Append each finding to `docs/pattern-scan.md` with: the pattern, where it appears,
and one line on what it looks like the agent was trying to do.
Every few days I'll read the file and decide what becomes a rule.
```

**中文**
```
你会找到被禁的模式。先不要修。

把每条发现追加到 `docs/pattern-scan.md`：模式是什么、出现在哪、
一行说明 agent 当时想干什么。
过几天我来读这份文件，决定哪些值得变成一条规则。
```

**为什么反直觉**：她原话是——她有个 agent 一直在找 React 里的坏模式，但**发现之后先追加到文档，不立刻修**。隔几天看，常常发现"其实这些都是同一件事"。这时候一次改规则或改结构，胜过逐个修二十处。

这个缓冲区解决的是另一个问题：**处在纯执行模式时，你会丢掉全局视野。**一批 bug 涌进来，逐个修看起来最勤快，实际上是在给同一个根因交二十次学费。

同一套逻辑在评审上：上了规模之后，你不可能把厨房端出的每道菜都尝一遍。她做的是**抽样**——每天挑几个 PR 严格看，看的不是"这一份对不对"，是"agent 普遍在犯什么错"。单个偶发不改规则；好几个 agent 走同一条捷径，才说明该改厨房。

**失效边界**：单向门（会造成数据丢失、不可回退的操作）不能进队列等几天，也不能抽样放行。她自己划的线是：可逆的先做后看，不可逆的留在环里。

---

## 阶段五 夜间

### 13 把流程交出去：语音脑暴 + 决策账

一手出处：原帖 `x.com/poteto/status/2123159537016533493`（2026-11-18，20,018 赞）；决策账见 `skills/show-me-your-work/SKILL.md`；流程见 `../playbooks/automate.md`。

先倒流程：

```
Potato, this is how I usually do this goal myself: <流程倒出来>

I want you to think about how you can take this over completely from me. Before you begin, restate what you think my goal and process is in simple English so I can give you feedback and confirm it. I don't want you to start executing on this yet, let's focus on getting the process planned first.
```

再挖隐性判断：

```
Help me figure out what I haven't told you about this process yet. Ask me questions about how I make decisions, where I get my information, how I check the work, and when you should ask me for help. Ask one question at a time, then walk me through a few examples so I can give you feedback before we automate this.
```

**一次只问一个问题**是重点。一次抛十个，你会开始敷衍作答，而敷衍出来的答案会被写进流程里。

跑起来之后要一本账：

```
Keep one decision log: one TSV row per decision.
Columns: what, why, evidence, result.

A row is only valid if the evidence column points at something rerunnable.
When you step away, I audit the log, not your summary.
```

一行一个决定，TSV 就够，本地留着；需要别人信的时候再提交。**有了这本账，「它为什么这么选」才不是事后编的故事。**

**她自己在用的两个循环**，可以直接照抄结构：

- **内循环**：Cursor（或任何编码 agent）里的协调者——它不亲手写，它拆任务、分给子 agent、收结果。
- **外循环**：一个能订阅 Slack / X / 邮件的外部 bot，把"用户报了什么、需求变了什么"送进内循环。她的原话是，没有这个连接器，人就得当那个中转，把上下文一趟趟搬过去。

两头接上之后才谈得上"夜间"。她的黑灯工厂不是"让 agent 一直跑"，是**验证足够硬，才敢让它自己合**。

**失效边界**：她说得很直——"我不想把它包装成用 pstack 就能轻松做到"。到这一步要投入大量时间：观察 agent 在哪里失败、搭护栏、设约束。跳到夜间这一步之前，先把第 7 组做扎实。

---

## 阶段六 原则

### 14 纠偏短句（含 `/bro` `/ketchup`）

一手出处：本项目整理；`/bro`、`/ketchup` 见 `skills/bro`、`skills/ketchup`。

跑偏时一句话就够，不需要解释：

| 情况 | 说 |
|---|---|
| 它开始修了，但你只要复现 | `我说的是复现。我没让你修。` |
| 它拿构建日志当证据 | `跑 proof it works。给我真实输出，不要构建日志。` |
| 文字开始有 AI 味 | `去 AI 味，不要破折号。` |
| 它在问可逆的事 | `直接做，做完给我看。` |
| 它给了个没验证的数字 | `这个数字的限速因素是什么？跑了几次？` |
| 它拿第一个设计就开工 | `先做三个原型，放一个开关后面，截图给我。` |
| 它在说黑话，你听不懂 | `用大白话重说一遍，不用术语。` |
| 它给了三段总结，你还是不知道改了啥 | `只说对我有什么变化，说「测试过了」，别说「CI 绿了」。` |

最后两行来自两个专门技能：

- `/bro` 只管把上一句说人话，不管任务。
- `/ketchup` 管「从我上条消息之后都变了什么，哪些决定在等我」。**最容易漏的是后半句**：等你的决定，要能只看回复就拍板。

**"直接做，做完给我看"有边界**，这条边界写在她自己的原则文件里（`never-block-on-the-human.md`）：

> Irreversible actions (force-push, delete production data, send external messages) still require confirmation. Reversible actions should proceed without blocking.

可逆的别问，不可逆的必须问。分不清可逆不可逆，就问这一句。

### 15 写进项目根的不是规则，是判据与强制手段

一手出处：`skills/no-prose`、`skills/correct`；原版审计 Prompt 见 `text-debt.md`；原则原文 `brainmaxxing/brain/principles/encode-lessons-in-structure.md`。

反面写法（真实存在的典型）：
```
请编写高质量代码，注重可读性和可维护性，遵循最佳实践，注意边界情况。
```
这段文字抓不到任何具体行为，只占窗口。

正面写法：
```
新增代码必须通过 `pnpm typecheck` 和 `pnpm test:unit`。
禁止在 `src/features/**` 里直接调用 `fetch`，用 `src/lib/http.ts` 的 `request()`。这条由 eslint 规则 `no-raw-fetch` 强制。
```
判据 + 强制手段。后者是 lint 名字，不是形容词。

**这条原则的原始判据**，她写得很干脆：

> When you catch yourself writing the same instruction a second time:
> 1. Ask: can this be a lint rule, a metadata flag, a runtime check, or a script?
> 2. If yes, encode it. **Delete the instruction.**
> 3. If no (genuinely requires judgment), make the instruction more prominent and add an example of the failure mode.

> **Corollary:** Don't paper over symptoms. If the fix is structural, ONLY use the structural fix. **The instruction IS the symptom.**

所以她管这条叫"把教训写进结构"，而不是"把教训写得更清楚"。同一个错犯第三遍，就不要再加一句话了，改结构。她的顺序是固定的：

```
Assume every contributor is an agent that sees only the files it opened,
copies the nearest example, and takes the shortest path that compiles.

Make this mistake impossible for the next agent. Try, in order:
architecture, then types, then a lint whose error names the fix,
then a test. Write docs last.

Prove each check fails on a real past mistake.
```

**最后一句是整段的重点。** 没这一步，你加的检查和那个错没关系，只是让你安心。

**为什么注释也被她划进"散文"**：Grok Bot 直接禁了 99% 的注释。她的理由有三条——注释最快腐烂；没人读；**注释是模型的逃生舱**：做对的事太难，它就写一段漂亮的理由解释自己为什么没做对。所以她把"为什么"和"怎么改"搬进了 lint 的报错文案里，让检查在拦下的那一刻就把正确做法递过去。

**失效边界**：她说得很清楚——这些约束是"我们项目里的做法"，不是对所有代码库的通用建议。禁用 `useEffect` 成立，是因为他们有自己的框架 Dune 承接；没有那层承接，一刀切只会把问题赶到别处。

---

## 补遗 后加的两组

这两组是 2026-12-14 复核 pstack `v0.15.51` 后补的。**编号不重排**：前十五组的编号已被
`CONTENT.md`、场景文件与站点互相引用，重排会把引用指错。所以它们放在页尾，按阶段归位
写在标题里。

### 16 报数字之前，先过七问（`benchmark-checklist`）

一手出处：pstack `skills/benchmark-checklist/SKILL.md`（v0.15.51）。

```
Before you report a performance number, answer these with evidence from a run,
not a guess about the code.

1. Why not double? Name the limiter. Profile in a run you do not report.
2. Was it tuned? Both sides run the way production runs: release build, production flags,
   warm caches, same versions and data. If one side runs on defaults, you compared settings.
3. Did it break limits? Do the arithmetic: bytes/s against bandwidth, ops/s times cost
   against your cores, time saved against the time the changed piece took.
4. Did it error? Count failures and non-success responses, and check outputs are correct,
   not just present. Rejections are fast; timeouts and retries are slow.
5. Does it reproduce? At least 5 alternating runs per side. Report median and range.
   A gap smaller than run-to-run variation is no measurable difference.
6. Does it matter? Measure the end-to-end path next to any micro result,
   and report the micro result as a share of the whole.
7. Did it even happen? Confirm the work ran inside the timed region: rows written,
   bytes read, the code used the result. Lazy code and timeouts produce numbers
   for work that never happened.

Lead with the verdict: faster, slower, no measurable difference, or inconclusive.
Give the number with its unit, run count, range, and limiter.
```

**中文**
```
报任何一个性能数字之前，用这次 run 里的证据回答下面七问，不要凭对代码的猜测回答。

1 为什么不是两倍？说出限制项（limiter）。在一次你不对外报的 run 里做 profile。
2 它被调过了吗？两边都按生产的方式跑：release 构建、生产配置、热缓存、同版本同数据。
  一边跑在默认值上，你比的是配置，不是实现。
3 撞上限了吗？做算术：字节/秒 对带宽，操作/秒 × 单次成本 对核数，省下的时间 对 被改那段占总时长的比例。
4 它报错了吗？数失败与非成功响应，检查输出是对的而不只是存在。拒绝通常很快；超时和重试很慢。
5 它可复现吗？每边至少 5 次，交替跑。报中位数与区间。差距小于 run 间波动 = 无可测差异。
6 它重要吗？任何微基准旁边都要量端到端路径，并把微基准报成整条路径的占比。
7 它到底发生了吗？确认工作发生在计时区间内：行写进去了、字节读到了、结果被用了。
  没人迭代的 generator、没人 await 的 promise，量到的是没发生的工作。

先说结论：更快 / 更慢 / 无可测差异 / 不确定。
数字带单位、次数、区间、限制项。
```

**判据**：说不出 limiter，就不许给结论；差距落在波动里，就报「无可测差异」，不许报「小幅提升」。
她给的理由很硬——**去掉一段只占 10% 的运行，最多也就快 11%**。快过这个数的，量到的是缓存、no-op 或 bug。

**三个细节值得抄**

- **先找 limiter，再谈优化**。改动没推动数字，先解释 limiter，别急着判定「这个改动没用」。
- **快测也要守两条**。单次快测只查第 4、7 问，并明说「只有一次」；**选项对比永远不是快测**。
- **报告只留一个主数字**。PR 正文一个数，run 数、区间、limiter 放进链接的工件。

**失效边界**：样本小只能否证「明显没用」，证不了 1–2% 的真实收益。要证明小收益，需要更多次、更多机器，或直接上端到端指标。

### 17 换手之前，先重建上下文（`recall`）

一手出处：pstack `skills/recall/SKILL.md`（v0.15.51）。

```
Reconstruct my recent working context before we start, then hand back a tight brief.

- Capsule: at most 5 bullets — what this work is and where it stands overall.
- Threads: one line each, each prefixed with exactly one tag: [merged #N] [open PR #N]
  [in flight <branch>] [verified, uncommitted] [reverted #N] [planned, not started].
- Problems: at most 5 recurring ones, including any fix that shipped and was reverted,
  so the next attempt starts where the last one failed.
- Next move: the single most useful next action, concrete.

Pin the window (default last 7 days), the topic, and the workspace before searching.
Read my chat history and the shared record (PRs, tickets, errors) — a long bug tail keeps
most of its story there, so don't reconstruct it from transcripts alone.
Cite chat findings by id and record findings by source. An untagged thread is not done — tag it.
```

**中文**
```
开工或接着干之前，先重建我最近的工作上下文，然后交回一份紧凑的简报。

- 胶囊：最多 5 条——这项工作是什么、整体到哪了。
- 线程：各一行，每行开头必须正好一个状态标签：[merged #N] [open PR #N] [in flight <分支>]
  [verified, uncommitted] [reverted #N] [planned, not started]。
- 问题：最多 5 条反复出现的，包括「上线过又被回滚的修复」，让下一次从上次失败的地方开始。
- 下一步：一个最有用、具体的动作。

搜索前先锁三样：时间窗（默认最近 7 天）、主题、workspace。
读我的对话历史**和**共享记录（PR、工单、线上错误）——长 bug 尾巴大部分记在后者，别只靠 transcript 重建。
对话里的发现按 id 引，记录里的发现按来源引。没打标签的线程就是没做完。
```

**判据只有一条，但它是硬的**：**每条线程必须带一个状态标签**。没标签 = 没做完，不许混进简报。胶囊超过 5 条就是没压缩。

**三个细节值得抄**

- **两类记录缺一不可**。自己的对话记「做过什么、定了什么」；共享记录记「别人还在报什么、哪次修复又被回滚」。只读前者，你会把一条回滚过的路当成已完成。
- **范围先锁再搜**。「最近」是真实区间，默认 7 天；**「全部」不许悄悄变成「最近 N」**，反过来也不许。
- **不跨项目**。默认只读当前 workspace 的 transcript；没有明确要求，不读别的项目。

**失效边界**：只给一个具体会话要「接着上次」时，走 `session-pickup`，不是 recall——那要恢复的是一个会话，不是一片工作。纯「我这周干了啥」的 activity recall 可以跳过共享记录那一遍。

---


### 18 别急着盖工厂：工厂 = 触发器 + 循环（`factory`）

一手出处：她 2026-11/12 的三场对谈——AI Engineer Code Summit 演讲（`docs/talks.html` S-01）、
Matt Pocock 直播（S-03）、Matt Palmer 直播（S-05）。提示词按她的判据整理，不是她的原句。

```
Before you automate this flow, answer with evidence, not opinion:
1. Loop: who writes, who verifies, who fixes? From the last 10 runs,
   how many needed a human rework?
2. Trigger: what event starts it? What does one bad run produce?
3. Cost of prose: which rules, skills or AGENTS.md lines would you delete
   once a lint, type or script enforces them?
4. Sampling: after auto-merge, who samples how many PRs, looking for what?
5. Rollback: what fires it, and which single metric says stop?

If 1 fails, fix the loop first. Do not wire the trigger.
```

**中文**
```
给这个流程加自动触发之前，拿证据回答，别凭感觉：
1 循环：谁写、谁验证、谁修？拿最近 10 次产出说：几次需要人返工？
2 触发器：什么事件启动它？坏的一轮会产出什么？
3 散文的成本：哪些规则、skill 或 AGENTS.md 一旦有 lint、类型或脚本能拦住，就该删掉？
4 抽样：自动合入之后，谁抽多少条，看什么？
5 回滚：靠什么触发，哪一个指标说停？
第 1 条答不上来，先修循环，别接触发器。
```

**判据**：**先修循环，再接触发器。** 工厂只有两个零件：触发器（邮件、webhook、告警、cron）和循环（写 → 验证 → 修）。循环还产不出可信的货，接上触发器只会批量制造返工。

**三个细节值得抄**

- **散文按次收费，检查一次性付费。** 每条规则、每个 skill 每次会话都会注入；堆到一千个 skill 约吃掉 10% 上下文，换模型还要重跑 eval。能搬去 lint、类型、CI 的，就搬。
- **追问「瓶颈在我」的每一步。** 哪一步是你手工复制粘贴上下文？那就是外环，该交给订阅、webhook、bot 或队列。
- **先发 85%，再谈自动化。** 没有用户时你已经有工厂：就是你自己。手动修 5 次 bug 比接一条 webhook 更值钱。

**失效边界**：自动化不等于放弃判断；不可逆变更（数据迁移、部署、对外发布）仍要人点。没有可靠验证或回滚手段的领域，别自动合。

---


## 这一页没写的

- **她的数字口径会漂**。同一件事她报过 1,000 / 800 / 2,000 / 2,500 / 4,000（不同月份、不同场合），且都是自报、未经外部审计。用这些数字说明"这条路走得通"可以，用它定 KPI 不行。
- **回滚率 ≠ 逃逸缺陷率**。0.5% 统计的是"被发现并撤回的改动"，不是"漏到线上没被发现的缺陷"。她自己团队另配了线上错误监控。
- **PR 数受拆分粒度影响**。把一个重构拆成二十个小 PR，数字立刻翻倍，和质量无关。
- **她的方法有前置条件**：充足的 token 预算、能改框架的权限、一个有验证设施可复用的代码库。这三样缺一样，照抄顺序会卡在第 3 层。

出处：演讲口播、Matt Pocock 直播、YC Light Cone 访谈、Matt Palmer 播客；数字与边界的批评性核对见 `atlasnote.ai` 与 Medium 上对 PR 数字的质疑文（2026-12）。
