# 文本清债审计 Prompt（原版）

原帖 2026-12-03，29.3 万浏览、2.31 万赞、5.86 万收藏，她主页单帖收藏最高。

下面是原帖正文一字未改。英文原名保住，改动会破坏它的结构。

---

## 英文原版（直接复制）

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
   - Grade blinded diffs + built artifacts only (strip branch names, SHAs, and notes) using a separate judge model + automated probe tests.

4. Report the scorecard, which docs/skills were never opened, where extra text hurt or helped, and delete everything that fails the pre-registered prune rule. Turn any recurring failure modes into tests or lints, not new prose.
```

## 中文对照（理解用，不建议直接发）

```
审计本仓库里所有面向 Agent 的非结构化文本（AGENTS.md、skills、cursor rules、架构与 spec 文档），把它们尽可能替换成可执行代码、类型、lint 和测试。然后用实证证明哪些文字真的配得上它占的上下文窗口。

1. 盘点：列出每份文档、规则、技能文件及其字节数，并把每一条主张分类为：
   - 复述代码或类型（删）
   - 可机器强制（转成 linter、编译器检查、带类型的 API、或测试，然后删掉散文）
   - 不可约的判断（候选保留，且必须简短）

2. 收敛与强制：先把可强制的规则搬进 CI/lint/测试，删掉死文字，把根指令压缩到只剩自动检查抓不到的东西。

3. 保留任何指令或技能之前，先跑一次盲测消融：
   - 从本仓库挑 1-2 个有代表性的真实任务，配客观评分标准与压力测试。
   - 跑之前先注册淘汰规则（例如：除非大文本组的中位数比小文本组高出至少 2 分，否则砍掉大文本组）。
   - 每档跑 3 次全新的隔离重复，commit 之间只差被测文字：
     - A：当前完整指令与技能
     - B：只有领域指令
     - C：只有最小根指令（零技能、零额外文档）
   - 审计运行记录，查污染（确认哪些文件真的被打开，哪些只是躺在系统提示里）。
   - 只对盲化后的 diff 和构建产物打分（剥掉分支名、SHA、备注），用一个独立判分模型加自动化探针。

4. 报出记分卡、哪些文档和技能从未被打开、多写的文字在哪里有害或有益，并按预先注册的规则删掉所有不达标的东西。凡是反复出现的失败模式，改成测试或 lint，而不是新的散文。
```

---

## 三处容易被忽略、但决定成败的细节

1. **"分类对象是每一条主张，不是每个文件。"** 一个文件里可能三条该删、一条该留。按文件分类会一刀切。
2. **"先搬进 lint 再删原文。"** 顺序反了就是丢信息。而且新检查必须在一个真实违规上验证它会红，否则你删掉的可能是唯一还在起作用的护栏。
3. **"跑之前注册淘汰规则。"** 跑完再定标准，一定会为想留的那份文字找理由。

## 配套

- 流程说明与踩坑：`../playbooks/debt.md`
- 盲评规则：`../playbooks/verify.md` 第五节
- 她仓库里对应的技能实现：`cursor/plugins/pstack/skills/no-prose`（四步几乎逐条对应，多了"操作/安全类规则不许凭设想删除"一条）
