# 提示词库

原句是她写的样子，一个词都没改；中文是译的。**直接用英文原句效果更稳**，模型的英文语境命中率通常更高。中文适合你确认自己到底在要什么。

按**六个阶段**排：理解 → 设计 → 构建 → 验证 → 夜间 → 原则。这是她 `docs/guide` 自己的章节顺序，不是按热度排的。顺序本身就是内容：同一个提示词，放错阶段就是噪音。

出处逐条标在段末，详细核验见 `../sources.md`。流量数字只作参考，不当权威。

---

## 阶段一 理解

### 1 复述对齐

一手出处：`skills/in-your-own-words/SKILL.md`；原帖 `x.com/poteto/status/2104744961904394699`（2026-09-28）。

```
restate in your own words what you think my goals are and what the problem i'm trying to solve is
```

**中文**：用你自己的话复述一下，你认为我的目标是什么、我要解决的问题是什么。

**为什么是第一步**：方向错了，后面全白干，而此刻纠错成本最低，一条消息。她的补充用法：**先对着语音说十分钟，再让它复述**。说的时候不用组织，思路乱也不要紧，复述会把它理出来。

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

它只改提示词，不执行任务。看完改写版再发。

### 5 换词（`/reframe`）

一手出处：`skills/reframe/SKILL.md`；原帖 `x.com/poteto/status/2128224903812006072`（2026-12-02）。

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

**结尾两句是护栏**：不要求核对链接，就会收到一串看起来像论文的编造引用。`No padding` 是同一件事的另一半：不许凑字数。

---

## 阶段三 构建

### 6 许愿式：四条「妄想」指令

一手出处：原帖 `x.com/poteto/status/2126754224843473374`（2026-11-28）。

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

---

## 阶段四 验证

### 7 实证作弊码

一手出处：原帖 `x.com/poteto/status/2127183911050690606`（2026-11-29）。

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

### 8 对抗审查（`/interrogate`）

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

---

## 阶段五 夜间

### 9 把流程交出去：语音脑暴 + 决策账

一手出处：原帖 `x.com/poteto/status/2123159537016533493`（2026-11-18）；决策账见 `skills/show-me-your-work/SKILL.md`；流程见 `../playbooks/automate.md`。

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

---

## 阶段六 原则

### 10 纠偏短句（含 `/bro` `/ketchup`）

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

### 11 写进项目根的不是规则，是判据与强制手段

一手出处：`skills/no-prose`、`skills/correct`；清债流程见 `../playbooks/debt.md`，原版审计 Prompt 见 `text-debt.md`。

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

同一个错犯第三遍，就不要再加一句话了，改结构。她的顺序是固定的：

```
Assume every contributor is an agent that sees only the files it opened,
copies the nearest example, and takes the shortest path that compiles.

Make this mistake impossible for the next agent. Try, in order:
architecture, then types, then a lint whose error names the fix,
then a test. Write docs last.

Prove each check fails on a real past mistake.
```

**最后一句是整段的重点。** 没这一步，你加的检查和那个错没关系，只是让你安心。
