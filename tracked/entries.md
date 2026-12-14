# 追踪条目源

页面 `docs/tracked.html` 与本文件必须一一对应，`evals/track.py` 校验。

收录门槛：换个人说还成立 → 不收。只收三类：新判据、新术语、新反例。

字段固定，顺序不限：
`date` 她的发布日期 · `source` x|github|live|podcast|reply · `quote` 短引（≤3 行、≤280 字符，必须是快照的子串）
`snapshot` 快照文件（相对 `_research/`）· `link` 原帖 · `said` 她的原话要点（只转述）· `mine` 我提炼的用法（不写「她说」）
`hits` 影响面 · `status` new|rewritten|corrected · `prompt` 可直接复制的一段

---

## T-2026-02-27-01 · 纠正之后立刻写，不等收尾

- date: 2026-02-27
- source: github
- quote: Run this at the end of a session, or after Claude makes a mistake and you correct it.
- snapshot: tracked/2026-02-27-brainmaxxing-readme.md
- link: https://github.com/poteto/brainmaxxing/blob/main/README.md
- said: 她给 `/reflect` 两个触发点：会话结束，以及「Claude 出错、她纠正之后」。写进去的是「值得记住的东西」，不是会话摘要；她补一句，大脑里大部分内容都来自这个动作。
- mine: 项目里 `reflect` 一直是空白（`CONTENT.md` 那五条之一），因为被当成收尾动作。真正改变做法的是「纠正即写」：把触发点提前到纠正发生的当下，而不是等收尾再回忆。收尾时人已经懒了，只剩摘要冲动。
- hits: 六阶段 · 夜间 / CONTENT.md 空白条目 `reflect`
- status: rewritten
- prompt: |
    这次会话里我刚纠正过你一次。现在只做一件事：把那条纠正提炼成一条可复用的判据，写进项目记忆。

    写四行，不要写别的：
    1) 我当时说错了什么（我的原话）
    2) 你当时的做法
    3) 正确做法，一句话，祈使句
    4) 什么情况下这条不适用

    不要总结整个会话，不要写感想，不要补充建议。

## T-2026-02-27-02 · 计划只出计划，不落地

- date: 2026-02-27
- source: github
- quote: Planning only — it won't implement anything.
- snapshot: tracked/2026-02-27-brainmaxxing-readme.md
- link: https://github.com/poteto/brainmaxxing/blob/main/README.md
- said: `/plan` 只产出计划，落地不归它；计划写到 `brain/plans/`，用来处理跨多文件、或范围还看不清的中大型任务。
- mine: 与「先复述再动手」是同一件事的两面：计划是产物，不是过程。把实现从计划会话里**物理**移出，才谈得上「先拿第二个设计开工」——同一个会话里你迟早会顺手写完第一个想法。
- hits: 六阶段 · 理解 + 设计 / 提示词第 3 组「别拿第一个设计开工」
- status: new
- prompt: |
    把这件事拆成计划，不要动代码。写到 plans/<slug>.md，包含：

    - 阶段划分，每阶段的验收判据（怎么算这阶段过了）
    - 每阶段改哪些文件、阶段之间的依赖
    - 明确列出「本计划不包含实现」

    写完就停，等我确认后再进入实现。
