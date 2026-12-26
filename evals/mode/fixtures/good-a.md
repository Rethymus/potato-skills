## 你想要什么

把 principles.html 里 18 条原则的顺序调一下，让重要的排在前面。最小改动是只动顺序，正文、编号和页面内链接都不动。

## 我猜你其实要解决的是

现在 18 条平铺在一页上，读的人看不出该先抓哪条，也就分不出轻重。你要的是做决定时能按顺序找到该用的那条，重排只是手段。一个要你定的问题：这页主要是给人从头读，还是给 Agent 开工时当规则读？你不回，我就按「Agent 干活时先抓哪条」来排。

## 这句话的问题

- 「重要程度」没有判据。对谁重要、按什么排、怎么算排对了，都没说。
- 目标停在手段：只说了要重排 18 条，没说排完以后读者能多做什么。
- 缺边界：正文能不能改、编号和页内链接要不要跟着动，没说。

## 改写后的 prompt

```
Reorder the 18 principles in principles.html so a reader knows which ones to reach for first.

Rank them by when a working agent would reach for them.
Tier 1: governs the first decision of most tasks.
Tier 2: reached for in a specific situation.
Tier 3: last resort.
When two feel equally important, put the one you would apply earlier in a task first.

Do not rewrite, add or remove any principle text. Keep every existing id and anchor unchanged.
Edit the page using its existing layout: new order, plus one line per principle naming its trigger.

Acceptance: the file contains exactly the same 18 ids, no duplicates or omissions, in the new order.
Every principle has a tier and a non-empty trigger. The page's order of ids matches the ranking.
If two cannot be separated by a trigger, mark them tied. Do not guess.
```

## 为什么这么改

- 「重要程度」换成「什么时候会用到」。前者没法判，后者能拿一条具体任务去对照（动作顺序第 4 步：先定验收）。
- 只动顺序，不动正文和 id，改错了能一键还原（可逆的事不问，但不顺手扩大范围）。
- 先要一张带 tier 和触发的表再改页面，排得对不对能逐条核对（切成可验证单元）。

## 接下来

回一句这页给谁读（人，还是 Agent 开工读），或者说「按你的判据改」，我就动手重排 principles.html。
