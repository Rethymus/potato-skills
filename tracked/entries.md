# 追踪条目源

页面 `docs/tracked.html` 与本文件必须一一对应，`evals/track.py` 校验。
页面按月折叠：最新月份默认展开，其余收起；每条展开后是「她说的 / 我提炼的 / 可直接复制」。

收录门槛：换个人说还成立 → 不收。只收三类：新判据、新术语、新反例。

字段固定，顺序不限：
`date` 她的发布日期 · `source` x|github|live|podcast|reply · `quote` 短引（≤3 行、≤280 字符，必须是快照的子串）
`snapshot` 快照文件（相对 `_research/`）· `link` 原帖 · `said` 她的原话要点（只转述）· `mine` 我提炼的用法（不写「她说」）
`hits` 影响面 · `status` new|rewritten|corrected · `prompt` 可直接复制的一段

---

## T-2026-12-16-01 · 拥抱粗糙稿：先把默认做法全部排除

- date: 2026-12-16
- source: x
- quote: Build 5 rough throwaway prototypes as far from those defaults and from each other as possible
- zh: 做 5 个粗糙的一次性原型，离那些默认做法、也彼此离得尽量远。
- ctx: 拿速涂（speedpainting）打比方：先往画布上乱刷制造熵，再从涌现的形状里挑有意思的往下细化；原帖附 Design Cinema EP54 视频。
- snapshot: tracked/2026-12-16-embrace-the-slop.md
- link: https://x.com/poteto/status/2132991639727849748
- said: 把速涂搬给 agent：架构、角色设计、UI 布局这类事，先让一组原型和变体一起铺开；想最大化差异就先列 10 种最常见做法并全部避开，做 5 个彼此也拉开距离的一次性原型放进同一个切换器，再从怪的里面挑能长的细化。
- mine: 原型阶段的目标不是「先做一个好的」，而是先把搜索空间摊开：枚举默认值 → 明确排除 → 要求变体彼此最大距离 → 人只在开关后面挑形状。验收点是变体必须能被一眼区分；区分不出来就没产生新信息。
- hits: 六阶段 · 设计 / 提示词第 3 组 / playbooks/prototype.md（第 2、4 步）
- status: new
- prompt: |
    列出人们设计 [X] 最常见的 10 种做法，一种都不要用。
    做 5 个粗糙的一次性原型：离这些默认做法尽量远，彼此也尽量远。
    全部放在同一个切换器后面，每个带标签，不动生产代码，不写测试。
    我会从怪的里面挑，再把选中的那个细化成可用版本。

## T-2026-12-09-01 · 语言本身就是 harness 的一层

- date: 2026-12-09
- source: x
- quote: the language you choose is a form of agent harness
- zh: 你选的编程语言，本身就是 agent 的一种 harness。
- ctx: 12-07 回复 @johncrickett 时先说的，12-09 单独发帖展开，配一张手绘分层图：语言设计者 / 库作者 / 框架作者 / 产品工程师，右侧写「往上走才有杠杆」。
- snapshot: tracked/2026-12-09-language-harness.md
- link: https://x.com/poteto/status/2130810986537885779
- said: 换了套说法描述软件工程师的工作怎么变：语言、框架、库都是约束并放大 agent 的 harness，她因此在做一门新语言。8,953 赞、566 条回复。
- mine: 这把「选型」从口味问题变成约束设计：选语言 = 选 agent 能做什么、不能做什么。最小用法是先问「这个错误在新语言/新框架里能不能根本写不出来」，再谈 lint。
- hits: 六阶段 · 理解 + 设计 / 原则 5（从第一性重设计）
- status: new
- prompt: |
    我在选 [语言 / 框架 / 库]。把候选按「对 agent 的约束力」比较：

    - 哪些错误状态在类型或 API 上根本写不出来
    - 哪些能靠 lint / 编译器拦住
    - 哪些只能靠测试
    - 哪些只能靠人看

    给出每种选择的失败模式和迁移成本，最后推荐一个，并写清什么条件下应该放弃它。

## T-2026-12-08-01 · 把垃圾流程自动化，只会更快产出垃圾

- date: 2026-12-08
- source: reply
- quote: just automating more slop to be written
- zh: 那只是把更多垃圾自动化出来。
- ctx: 回 @yairwein：自动化只是事件或定时，任何 harness 都能配；前提是 agent 的产出本身不垃圾，否则只是把垃圾按计划生产。
- snapshot: tracked/2026-12-08-automating-slop.md
- link: https://x.com/poteto/status/2130306877506679129
- said: 回「自动化怎么做」时说的：它只是自动化（事件或定时），任何 harness 都能配；但如果 agent 本来就在写垃圾，你只是把更多垃圾自动化出来。
- mine: 自动化的前置条件不是工具，是**产出已经干净**。先证明单次循环的出品质，再谈定时或事件触发；否则频率越高，债务越快。这和她「内循环先硬」是同一条判据。
- hits: 六阶段 · 夜间 / 提示词第 13 组（把流程交出去）
- status: new
- prompt: |
    我想把 [流程] 自动化。先别配定时器，回答三件事：

    1 这条流程最近 10 次的产出，哪几次需要人返工，为什么
    2 返工原因里，哪些能变成检查（lint / 测试 / 断言），哪些只能靠判断
    3 如果自动化后频率提高 5 倍，最坏会放大哪一个错误

    答不上第 3 条就先别自动化。

## T-2026-12-07-01 · 把「软件工厂」拆成七层可做的技术

- date: 2026-12-07
- source: x
- quote: a term that has been so semantically diffused to become a meaningless weasel word
- zh: 这个词已经被语义稀释到没有意义，成了套话。
- ctx: 她宣布这是最后一次谈 software factory，并附上从 AIE 演讲提炼的七层清单；前一天还发过「中心化工厂本质是计划经济」。
- snapshot: tracked/2026-12-07-seven-layers.md
- link: https://x.com/poteto/status/2130046873268334977
- said: 这是她对「software factory」说的最后一句话：这个词已被语义稀释成没有意义的套话，希望它快点死掉。她把 AIE 演讲里那张清单公开成可逐层落地的技术栈：代码库形态、静态分析、测试、形式化方法、运行时、反馈回路，最后才是规则/技能，且最后一小撮必须过 eval。
- mine: 这是一张**投资顺序表**，不是分类学。「这条规则要不要写」因此有了答案：先问上一层能不能拦住；能，就不写。多数团队把顺序用反了——先写几千字规则，类型检查和回归测试一个都没有。
- hits: 六阶段 · 理解 + 验证 / 提示词第 10、15 组
- status: new
- prompt: |
    针对这个反复出现的问题：[问题]，按七层给出拦截方案，从最上层开始：

    1 代码库形态 / 类型（让非法状态写不出来）
    2 静态分析（lint、边界检查）
    3 测试（单元、属性、回归）
    4 形式化方法（证明或反例）
    5 运行时（断言、可观测、灰度）
    6 反馈回路（CI 门禁、沙箱、evals）
    7 规则 / 技能（只剩机器判不了的灰度）

    每层写：能不能拦住、成本、为什么需要或不需要往下一层走。只实现最上面那层能拦住的做法。

## T-2026-12-07-02 · 规则和技能是模型行为的临时补丁

- date: 2026-12-07
- source: reply
- quote: i think of rules and skills as temporary bugfixes for model behavior
- zh: 我把规则和技能看成模型行为的临时补丁。
- ctx: 回 @itamar_mar 关于「harness 会不会被模型吸收」：她认为会，所以规则有生命周期，模型升级就该复核甚至删掉。
- snapshot: tracked/2026-12-07-rules-as-bugfixes.md
- link: https://x.com/poteto/status/2130075631274623336
- said: 回「harness 会不会被模型吸收」时补的：模型会吸收越来越多 harness 与工厂，所以规则和技能在某种意义上只是模型行为的临时补丁。
- mine: 这条把「写规则」的定位钉死了：补丁有生命周期，模型升级就该复核甚至删除。所以每条规则都该带一个失效条件——没有失效条件的规则会变成永久债务。
- hits: 六阶段 · 原则 / 第 15 组（写进结构）
- status: new
- prompt: |
    审这条规则：[粘贴规则]。给出：

    1 它修补的是模型的哪种具体行为（举一个会犯的例子）
    2 如果模型下个版本不再犯，怎么判断（可观察信号）
    3 能不能换成类型 / lint / 测试；能，就给最小实现
    4 六个月后复核时，删除它的条件是什么

## T-2026-12-03-01 · 仓库里的非结构化文本是负债

- date: 2026-12-03
- source: x
- quote: most if not all of the unstructured text you have in your codebase is a liability
- zh: 仓库里大部分（如果不是全部）非结构化文本，都是负债。
- ctx: 同晚 21:01 补了那条审计提示词。她补一句：认真做 eval 会发现这些文本可能拉低模型表现，更好的做法是让代码里显而易见。
- snapshot: tracked/2026-12-03-text-liability.md
- link: https://x.com/poteto/status/2128593148456898836
- said: 越来越觉得仓库里面向 agent 的非结构化文本基本全是负债；认真做 eval 会发现它可能**拉低**模型表现。更好的做法是让代码里显而易见，不需要文字。九分钟后补了那条审计提示词（同日的 `/no-prose` 原帖）。
- mine: 判断标准不是「文档写得好不好」，是**删掉它 eval 会不会变差**。没有 eval 的仓库，删文档是赌博——先有用例，再谈清债。顺序不能反：先补检查，再删文字，否则空窗期里 agent 直接放飞。
- hits: 六阶段 · 验证 / 提示词第 10、15 组
- status: new
- prompt: |
    盘点本仓库所有面向 agent 的非结构化文本（AGENTS.md、skills、规则、架构与规格文档）。

    逐条分类，只出清单，不要删：
    1 复述代码或类型的（候选删除）
    2 可以转成 lint / 类型 / 测试的（给出最小实现）
    3 真正需要判断的（必须短）

    同时记录每份文件的字节数。然后用两三个真实任务跑一次删前 / 删后对比，
    把结果给我，再决定删哪些。

## T-2026-12-02-01 · 十二个词：叫不出名字就要不到

- date: 2026-12-02
- source: x
- quote: learn new words. you can only ask for what you can imagine
- zh: 去学新词。你只能要到你想象得到的东西。
- ctx: 随后列了十二个词，不解释：coyote time、hitstop、impact frame、perceived latency、optimistic UI…从游戏手感一路到线性一致性。
- snapshot: tracked/2026-12-02-new-words.md
- link: https://x.com/poteto/status/2128224903812006072
- said: 一句话带十二个跨领域术语：coyote time、hitstop、impact frame、perceived latency、optimistic UI、graceful degradation、progressive disclosure、information scent、liveness、deadlock freedom、linearizability、vacuously true。没有解释，只有词。
- mine: 词表的价值不在背，在**把验收标准写具体**。每个词都能翻成一句可观察的现象：optimistic UI = 先变再发请求、失败回滚并提示；progressive disclosure = 首屏只露三个动作。写不出这句，就说明还没真的懂这个词。
- hits: 六阶段 · 理解 / 提示词第 5 组（`/reframe`）
- status: new
- prompt: |
    我想做的效果是：[大白话，越具体越好]。

    先不要实现。挑 3 个最贴切的术语（可以跨领域借词），每个给出：
    - 一句定义（不超过 25 字）
    - 一个可观察的现象（用户看到什么）
    - 一条能写进验收标准的句子

    我选定一个后，你用它重写我的需求，再动手。

## T-2026-11-29-01 · 撒一个词：be empirical

- date: 2026-11-29
- source: x
- quote: |
    • be empirical
    • prove empirically
- zh: 往提示词里撒 empirical(ly)，有点像开挂：be empirical / prove empirically。
- ctx: 紧接 11-28 那条「妄想」帖。两条合起来才是完整判据：目标可以夸张，落地必须实证；跑不动的环境里，这个词会变成编造的实证。
- snapshot: tracked/2026-11-30-empirical.md
- link: https://x.com/poteto/status/2127183911050690606
- said: 往提示词里撒「empirical(ly)」有点像开挂：`be empirical`、`prove empirically`。九千多赞，三百多条回复。
- mine: 这个词只在**能跑**的环境里生效；跑不了的时候，模型会编一段「看起来很实证」的推理。所以它不是咒语，是一份证据契约：每个结论后面必须跟命令、输出或文件行号。
- hits: 六阶段 · 验证 / 提示词第 7 组
- status: new
- prompt: |
    就这条结论：[填写]，只接受实证。

    每条判断后面跟上证据：跑过的命令与原始输出、文件路径与行号、或可复现的步骤。
    分三栏写：已验证 / 只是推测 / 当前环境无法验证。

    第三栏不许用「应该」「大概」补齐；说明需要什么条件才能验证。

## T-2026-11-28-01 · 提示词要带一点妄想

- date: 2026-11-28
- source: x
- quote: your prompts should feel a little delusional
- zh: 你的提示词应该带一点妄想。
- ctx: 四条示例：快 100 倍 / 删一半代码不坏功能 / 每个修过的 bug 变属性测试 / 找出隐式不变量并证明或找反例。次日补了实证作弊码。
- snapshot: tracked/2026-11-28-delusional.md
- link: https://x.com/poteto/status/2126754224843473374
- said: 四句原话：`make this 100x faster`、`delete half the codebase without breaking anything`、`turn every bug we've ever fixed into a property test`、`find all implicit invariants, formally prove them or find counterexamples`。四万多赞、一千一百多条回复。
- mine: 大数字的作用是**逼它换路**，不是验收标准。四句里只有后两句自带验收；前两句必须接基线，否则你得到的是「快了 30%」的自报。目标可以妄想，落地必须实证——这两条帖子要合起来读。
- hits: 六阶段 · 设计 + 验证 / 提示词第 6、7 组
- status: new
- prompt: |
    把这件事按「快 100 倍」来做，但先给我基线：同一批输入下，现在的耗时 / 体积 / 请求数各是多少。

    然后列两条可能达到数量级提升的路线，说明各自会动到哪一层（数据结构、算法、调用边界）。
    筛选、排序、翻页、导出必须照常工作。

    做完给同条件的前后对照；到不了 100 倍就直说卡在哪、实际是多少。

## T-2026-11-08-01 · 缺词汇就说缺词汇，然后先要中间产物

- date: 2026-11-08
- source: x
- quote: i lack the vocabulary to describe what i want
- zh: 我缺描述我想要的东西的词汇。
- ctx: 给 tibo.dog 做音乐，零经验；先笨拙描述 Game Boy 风与变奏无缝切换，再说这句话，走 /sharpen 与 /in-your-own-words。做讲解视频时同样先要故事板与动态分镜。
- snapshot: tracked/2026-11-08-music-reframe.md
- link: https://x.com/poteto/status/2119313621188849806
- said: 给 tibo.dog 做音乐时零经验，先笨拙描述想要的效果（Game Boy 风、主旋律变奏无缝切换）。说一句「我缺词汇描述我要什么」再走 `/sharpen`，然后靠 `/in-your-own-words` 确认对方听懂了；做讲解视频时同样先让 agent 交故事板与动态分镜，再做成片。
- mine: 「缺词汇」是一句**可执行的输入**，不是自谦。更值钱的是后半段：先要便宜的中间产物（分镜、线框、样例），确认方向再付全款。成品贵，中间产物便宜。
- hits: 六阶段 · 理解 + 设计 / 提示词第 5 组
- status: new
- prompt: |
    我要做[东西]，但我说不清专业叫法，只能描述效果：[大白话]。

    先指出我缺哪些词，列 8–12 个领域术语，每个一句话说明它会改变成品的哪一处。
    然后用这些词重写我的需求，并先交一份便宜的中间产物（分镜 / 线框 / 样例）。

    我确认方向后，再做完整版。

## T-2026-09-29-01 · 复述目标：她自己最常用的一句

- date: 2026-09-29
- source: x
- quote: restate in your own words what you think my goals are and what the problem i'm trying to solve is
- zh: 用你自己的话复述：你理解我的目标是什么，我要解决的问题是什么。
- ctx: 她说这已成了最近最常用的一句；习惯是先开语音讲十分钟，把碎片全倒出来，最后补这一句，让模型动第一行之前先把嘈杂对话压成一句问题陈述。
- snapshot: tracked/2026-09-29-restate.md
- link: https://x.com/poteto/status/2104744961904394699
- said: 这已经成了她最近用得最多的一条提示词。习惯是先开语音讲十分钟，把脑子里的碎片全倒出来，最后补这一句；模型动第一行之前先把嘈杂对话压成一句问题陈述。一万三千多赞。
- mine: 复述不是礼貌确认，是**把成本从返工挪到十秒**。还要加一道：让它分开列「我明确说的」与「它自己补的假设」——后者才是你要审的东西，也是模型最容易悄悄塞进去的部分。
- hits: 六阶段 · 理解 / 提示词第 1 组
- status: new
- prompt: |
    先别动手。下面是我刚口述的一堆背景：[粘贴，或直接贴语音转写]。

    用你自己的话复述三件事：我要解决的问题、我要交给谁什么、对方拿到后做什么。
    再把「我明确说过的」和「你自己补的假设」分两栏列出来。
    假设超过三条就先问我，不要开始做。

## T-2026-02-27-02 · 计划只出计划，不落地

- date: 2026-02-27
- source: github
- quote: Planning only — it won't implement anything.
- zh: 只做计划，不实现任何东西。
- ctx: brainmaxxing README 对 /plan 的定义：计划写到 brain/plans/，用于跨多文件、或范围还看不清的中大型任务。
- snapshot: tracked/2026-02-27-brainmaxxing-readme.md
- link: https://github.com/poteto/brainmaxxing/blob/main/README.md
- said: `/plan` 只产出计划，落地不归它；计划写到 `brain/plans/`，用来处理跨多文件、或范围还看不清的中大型任务。
- mine: 与「先复述再动手」是同一件事的两面：计划是产物，不是过程。把实现从计划会话里**物理**移出，才谈得上「先拿第二个设计开工」——同一个会话里你迟早会顺手写完第一个想法。
- hits: 六阶段 · 理解 + 设计 / 提示词第 3 组
- status: new
- prompt: |
    把这件事拆成计划，不要动代码。写到 plans/<slug>.md，包含：

    - 阶段划分，每阶段的验收判据（怎么算这阶段过了）
    - 每阶段改哪些文件、阶段之间的依赖
    - 明确列出「本计划不包含实现」

    写完就停，等我确认后再进入实现。

## T-2026-02-27-01 · 纠正之后立刻写，不等收尾

- date: 2026-02-27
- source: github
- quote: Run this at the end of a session, or after Claude makes a mistake and you correct it.
- zh: 在会话结束时跑，或者在 Claude 出错、你纠正之后跑。
- ctx: README 对 /reflect 的两个触发点；她补一句，大脑里大部分内容都来自这个动作，写进去的是值得记住的东西，不是会话摘要。
- snapshot: tracked/2026-02-27-brainmaxxing-readme.md
- link: https://github.com/poteto/brainmaxxing/blob/main/README.md
- said: 她给 `/reflect` 两个触发点：会话结束，以及「Claude 出错、她纠正之后」。写进去的是「值得记住的东西」，不是会话摘要；她补一句，大脑里大部分内容都来自这个动作。
- mine: 项目里 `reflect` 曾是空白，因为被当成收尾动作。真正改变做法的是「纠正即写」：触发点提前到纠正发生的当下。收尾时人已经懒了，只剩摘要冲动。这条已回写进第 8 组。
- hits: 六阶段 · 夜间 / 第 8 组（`correct` 的上游）
- status: rewritten
- prompt: |
    这次会话里我刚纠正过你一次。现在只做一件事：把那条纠正提炼成一条可复用的判据，写进项目记忆。

    写四行，不要写别的：
    1 我当时说错了什么（我的原话）
    2 你当时的做法
    3 正确做法，一句话，祈使句
    4 什么情况下这条不适用

    不要总结整个会话，不要写感想，不要补充建议。
