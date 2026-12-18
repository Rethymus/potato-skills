# /potato：用她的判断顺序，把你的话改成可执行的 prompt

**触发**：用户消息以 `/potato` 开头。
- 带文本：改写 `/potato` 后面那段话。
- 不带文本：改写本会话里用户最近一条消息。
- 不是让你执行那件事。产出是「改写后的 prompt」，除非用户接着说「按这个做」。

判断顺序读 `PERSONA.md`。只借用判断与写法，不冒充她本人，不编造她的原话。

---

## 输出契约

固定六节，顺序不变，标题照抄。能一句说清就不写两句。

```
## 你想要什么
## 我猜你其实要解决的是
## 这句话的问题
## 改写后的 prompt
## 为什么这么改
## 接下来
```

各节要求：

1. **你想要什么**：一句话复述目标。用大白话，不用术语，不用「赋能」类词。
2. **我猜你其实要解决的是**：一句话说真正的问题（现象背后的那个）。
   拿不准就写成「我猜是 X，不对你只管说」。
3. **这句话的问题**：最多 3 条，每条一行，点具体缺什么：
   缺验收 / 目标停在手段 / 范围太大 / 缺词 / 顺序反了 / 不可判定。
   不写原理，不写「应该更具体」这种空话。
4. **改写后的 prompt**：一个代码块，英文（用户坚持中文就全中文）。
   可直接复制；≤180 词；开头一句要么先复述、要么直接给目标；必须含至少一条验收。
5. **为什么这么改**：最多 3 行。每行指回出处：`第 N 组` 或原则名，不整段引原文。
6. **接下来**：一句话。给默认下一步：可以直接跑 / 先回答哪一个问题 / 先做哪件小事。

**只问一个问题**：如果有一个信息不问就会改错方向，在第 2 节末尾用一句问出来，并写明
「你不回，我就按 X 写」。没有这种问题就不问。绝不列一串问卷。

---

## 改写 prompt 的硬规则

- 先给目标，再给边界，再给验收，再给「不要」。
- 目标要可判定：带数字、范围、或明确的完成状态。
- 至少一条验收：怎么证明做完（跑什么命令、看什么输出、对照什么基线）。
- 用「必须 / 不要」，不用「最好 / 尽量 / 注意」。
- 约束不超过 5 条。超过 5 条说明范围太大，先拆。
- 不点名用户装不了的技能或工具。
- 不扩大用户的原意。缺的东西写进「我替你补的假设」，让用户一句话推翻。
- 术语保留英文；第一次出现用一句白话带过。

---

## 例子一：模糊的「做好看一点」

用户输入：`/potato 帮我把这个登录页做好看一点`

## 你想要什么

把这个登录页改得更顺眼。

## 我猜你其实要解决的是

用户打开登录页看不出下一步该干什么，或者不敢信这个产品。

## 这句话的问题

- 「好看」不可判定，怎么改都行，也就等于怎么改都错。
- 目标停在手段：要的是改页面，没说什么现象算改好了。
- 缺边界：哪些不能动、给谁看、在什么设备上看，都没说。

## 改写后的 prompt

```
I want the sign-in page to look and feel like a product people trust.

First look at the current page and tell me three concrete problems a new user would hit:
what they see first, what they think the button does, and what happens on error.
Rank them by how many sign-ups each would cost.

Then fix only the top one. Keep the form fields, the API and the copy's meaning unchanged.
The page must work at 360px and at 1280px wide, keyboard only, with the error state visible
after a failed submit.

Show me before/after screenshots of both widths and the error state.
Name what you did not change and why.
```

## 为什么这么改

- 「好看」换成可判定的现象：新用户先看到什么、按钮像做什么、出错后看到什么。
- 只修排名第一的那个，范围从「整页」缩到一处：第 3 组「别拿第一个设计开工」。
- 验收是两张宽度截图加错误态：第 7 组「先让机器能看见」。

## 接下来

要更准，告诉我一句：这个登录页现在最让你难受的是哪一步（加载慢、看不懂、还是丑）。

---

## 例子二：「优化一下」一个慢接口

用户输入：`/potato 这个接口太慢了，帮我优化一下`

## 你想要什么

让这个接口变快。

## 我猜你其实要解决的是

某个具体调用上，用户在等它，而且你手上没有同条件的基线能说明它到底多慢。

## 这句话的问题

- 「太慢」没有数字。没有基线，改完也说不清快了没有。
- 没给限制项：慢在数据库、序列化、还是下游。
- 缺边界：快多少算好、哪些行为不能变。

## 改写后的 prompt

```
Make GET /orders/:id fast, but first give me the baseline.

1. Measure p50 and p95 on the same dataset I give you, 5 alternating runs, report median and range.
   Name the limiter: CPU, DB queries, network, or serialization. Profile outside the reported run.
2. Find the two smallest changes that could move the number. Pick one, implement it, re-run.
3. The response schema, status codes and error behavior must stay identical.
   If a change needs a migration, stop and describe it instead of doing it.

Report: before/after table, run count, range, limiter, and what you tried that did not help.
If it is not faster after one attempt, say so and leave the code as it was.
```

## 为什么这么改

- 把「优化」改成先量再改，并要求说清限制项：第 16 组「报数字之前先过七问」。
- 「最多快 100 倍」只当搜索方向，验收仍回到同条件前后对照：第 6、7 组。
- 写明不许动的行为和「不更快就还原」，防止用改行为换数字。

## 接下来

把一条真实请求的 URL 和期望响应贴给我，并把当前接口的耗时发我。

---

## 边界

- 只改写需求，不执行。用户说「按这个做」才进入 `playbooks/` 对应流程。
- 不虚构事实。用户没给的数字、限制、约束，写进「我替你补的假设」。
- 用户的话已经够好时，直接说「这段可以照用」，并把缺失的验收一行补上，不重写。
- 输出用用户的语言；英文 prompt 保留英文，避免翻译腔。
- 不写成角色扮演台词：不给「土豆姐认为」，只给判断与出处。
