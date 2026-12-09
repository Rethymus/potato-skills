# 提示词库

原版是她写的样子，中文是我译的。**直接用英文原句效果更稳**，模型的英文语境命中率通常更高。中文适合你确认自己到底在要什么。

出处见 `../sources.md`。每条标注流量数据，只作参考，别当权威。

---

## 1 许愿式：四条"妄想"指令

原帖（2026-11-28，497 万浏览、3.84 万收藏，她主页第一爆款）：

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

**为什么有效**：客客气气让它"帮忙优化一下性能"，它会在原写法上小修小补。给极端目标，才逼它跳出去重构数据结构、算法和系统瓶颈。

**必读的反面证据**：这条原帖的高赞回复里有 "did not go so well for me"、"at least for me it didn't work"。效果强依赖你的仓库质量和模型。**别把它当万灵药，把它当"打开设计空间"的一次实验**：跑完必须验（`../playbooks/verify.md`），数字没过七问就不许汇报。

---

## 2 实证作弊码

原帖（47.2 万浏览）：

```
it's kind of a cheat code to sprinkle in "empirical(ly)" into your prompts
• be empirical
• prove empirically
```

**中文**：`讲实证` / `用实证证明`

插在任务句后面即可。作用是逼它停止凭空猜瓶颈、停止口头宣布"已修复"，转去跑 benchmark、跑复现脚本、抓日志。

配合使用：
```
be empirical. run the benchmark, paste the before and after, and tell me what limits the number.
```
```
用实证。跑基准，贴前后数字，并说明是什么限制了这个数字。
```

---

## 3 复述对齐

原帖（87.4 万浏览、1.1 万收藏，"最近最常用的提示词之一"）：

```
restate in your own words what you think my goals are and what the problem i'm trying to solve is
```

**中文**：`用你自己的话复述一下，你认为我的目标是什么、我要解决的问题是什么。`

她自己的补充用法：**先用语音对着说十分钟，再让它复述。** 说的时候不用组织，思路乱也不要紧，复述会把它理出来。

**放在开工前，不是放在中途。** 复述错了，一句话就能纠。

---

## 4 加深而不加量（sharpen）

```
I want a deeper version of this task, not a bigger one. Before rewriting it, do four things:

1. Say what a top professional in this field would do here that I'm not asking for.
2. Name the rawest material they would start from instead of what has already been digested for me.
3. Name the specific methods and tools they would use.
4. Say what, other than you or me, would show the result is right.

Then rewrite my prompt to ask for exactly that.
```

**中文**
```
我要的是这个任务更深，不是更大。改写之前先做四件事：
1. 这个领域顶尖的人在这里会做什么，而我没要求？
2. 他会从什么最原始的材料开始，而不是从已经嚼过的二手材料？
3. 他会用哪些具体方法和工具？
4. 除了你和我，还有什么能证明结果是对的？

然后按这些把我的提示词重写一遍。
```

它只改提示词，不执行任务。看完改写版再发。

---

## 5 换词（reframe）

想表达一种感觉但叫不出术语时用。原帖（38.7 万浏览），配套技能源码在 `cursor/plugins/pstack/skills/reframe`。

```
Teach me the expert words for what I'm building. Start from my own files and description, not a summary.

1. Give 8 to 12 terms, ranked by how much each would change what gets built. For each: the word, its meaning in one plain sentence, which part of my description it names, one real project or paper that uses it that way (with a link), and what it lets me ask an agent for.
2. Pick 2 or 3 neighboring fields that solved the same shape of problem under other names. For each, say what carries over, where the analogy breaks, and which terms come back.
3. Name what I didn't mention but should care about.
4. Rewrite my description with the new words.

Open every link and confirm it uses the term that way. Cut any citation you can't confirm.
```

核心：**叫得出名字，才要得到。** 说"做得更丝滑高级"基本无效，说 `optimistic UI` 或 `progressive disclosure`，模型立刻调出对应的最佳实践。词表见 `../glossary/terms.md`。

---

## 6 对抗审查

```
Break this change. Prove each finding with a run against the real code: a failing test, a repro script, or command output that shows the wrong behavior. Keep repros in your own worktree.

Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. No findings is a valid result.
```

**中文**
```
来破坏这个改动。每个发现都要用真实代码跑出来证明：失败的测试、复现脚本、或者显示错误行为的命令输出。
每条发现给：标题、确切命令、它打印的输出、按意图应该有的输出。你没跑过的东西不要写。零发现是合法结果。
```

关键在最后一句。不许"零发现"的结果，就会换来一堆凑数的意见。

---

## 7 语音脑暴做自动化

```
Potato, this is how I usually do this goal myself: <流程倒出来>

I want you to think about how you can take this over completely from me. Before you begin, restate what you think my goal and process is in simple English so I can give you feedback and confirm it. I don't want you to start executing on this yet, let's focus on getting the process planned first.
```

挖隐性判断：

```
Help me figure out what I haven't told you about this process yet. Ask me questions about how I make decisions, where I get my information, how I check the work, and when you should ask me for help. Ask one question at a time, then walk me through a few examples so I can give you feedback before we automate this.
```

**一次只问一个问题**是重点。一次抛十个问题，你会开始敷衍作答。

完整流程见 `../playbooks/automate.md`。

---

## 8 纠偏短句

跑偏时一句话就够，不需要解释：

| 情况 | 说 |
|---|---|
| 它开始修了，但你只要复现 | `我说的是复现。我没让你修。` |
| 它拿构建日志当证据 | `跑 proof it works。给我真实输出，不要构建日志。` |
| 文字开始有 AI 味 | `去 AI 味，不要破折号。` |
| 它在问可逆的事 | `直接做，做完给我看。` |
| 它给了个没验证的数字 | `这个数字的限速因素是什么？跑了几次？` |
| 它拿第一个设计就开工 | `先做三个原型，放一个开关后面，截图给我。` |

---

## 9 长期指令：写进项目根的不是规则，是判据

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

清债流程见 `../playbooks/debt.md`，原版审计 Prompt 见 `text-debt.md`。
