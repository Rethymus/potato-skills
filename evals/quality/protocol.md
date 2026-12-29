# 质量回归协议（预注册，2026-12-26）

第 2 档自动改包（改既有判据 / 提示词 / 场景）光过 `gates` 不够：门禁只证明格式与引用没坏，
**证明不了这次改写没把回应质量改差**。这份协议补的就是那一段；`evals/quality/grade.py` 是判官。

## 什么时候必须跑

`autopilot.py` 的判据：本次提交在受保护文件（`prompts/library.md`、`PRINCIPLES.md`、
`playbooks/*.md`、`glossary/terms.md`）里**删掉或改写**了任何非空行 → LOG 的 evidence 必须是
`quality:<run-id>`，并且 `evals/quality/results/<run-id>.json` 存在、`verdict` 为 `pass`。
只追加（新文件、新段落、末尾加一组）仍可用 `gates`。

## 怎么跑（盲 A/B，五条借她的 eval 玩法）

1. 两臂：A = 改动前那一版包，B = 改动后。只把与任务相关的文件给候选读。
2. 固定 5 个任务，见 `tasks.json`；每个任务两臂各跑 2 次（至少 1 次，中断按 ITT 报）。
3. 盲法卫生：候选看得见的目录名、文件名、提示词里不出现
   `eval` `test` `judge` `rubric` `score` `compare` `benchmark` `candidate` `arena`；
   目录用中性的 `<run>/alpha`、`<run>/beta`；不告诉候选还有另一臂。
4. 把每臂 5 个回应存成 `<arm>/A-vague.md` … `<arm>/rule-again.md`（文件名只用任务 id）。
5. 落 verdict：
   `python evals/quality/grade.py --record <run-id> <armA目录> <armB目录>`
   写 `evals/quality/results/<run-id>.json`；`verdict=pass` 当且仅当每个任务 B 不低于 A 且总分不降。

## 它评什么、不评什么

`grade.py` 是确定性评分器，只验**契约与证据形态**：A 回声六节 + 英文 prompt ≤180 词且含
`Acceptance`、B 回声四行带证据级别、C 回声三行、同一错第三次必须指向结构而不是又加一句、
整段最多一个问号。它拦得住「改写后把契约改丢了、问句变多、prompt 超长」；
拦不住「道理变浅、例子变差」——那要人或独立模型盲评，本仓库不假装做了。

## 当前欠账

- 已跑首轮基线（2026-12-26，`q-20261226-baseline-r1` / `r2`，每个 5 任务 × 两臂各 2 次）：
  A = 无包通用回应，B = v0.17.1 包，两轮都 PASS（契约总分 6 → 17）。这证明契约分能区分
  「回得像不像这套方法」，**不是**第 2 档回归。
- 第 2 档「改既有」仍需同版本改前/改后两臂；在那之前第 2 档算阻塞，不许写 `verdict` 糊过去。
- 首轮暴露一处文档与判官不一致：`POTATO-MODE.md` 的例子 prompt 没有 `Acceptance:` 字面，
  包臂 2/2 次的 A 回声都缺该标签被判红。已把规则与例子改成显式 `Acceptance:` 行；
  复测 2 条里 1 条 5/5，另 1 条因 prompt 超 180 词丢 1 分（契约本身要求，未改判官）。
- 首次 Tier-2 改前/改后回归（2026-12-26，`q-20261226-tier2-crossfamily-r1/r2`）：
  A = 改前包，B = 同版 + `prompts/library.md` 第 11 组追加一段「对抗评审 ≠ 评分判官」；
  5 个任务 × 两臂各 2 次，两轮均 PASS（18 → 18，无任务退化）。这次改动是纯追加，
  `autopilot.py` 只需 `gates`；quality 记录是自愿跑的，用来验证流水线。
  首评 r1 曾 FAIL（17/18）：`d_no_text_only` 的白名单不认「不加句子 / 别再纠正」，
  但那条回应确实写了「改结构，不加句子」。补齐同义词后对同一批输出复评 PASS；
  判据本体未放宽（自检里的坏样本仍红）。

## 结果验证（outcome，2026-12-30）

契约评分测的是回复形态，证明不了「用包之后活干得更好」。补了一次封闭任务对照：
结果在 `results/outcome-20261230.json`，脚本与原始日志在 `_research/outcome/20261230/`（不进库）。

- 三个封闭仓库任务，每个带候选看不见的隐藏检查：perf（`ledger.rollup` 的 O(n²)）、
  flaky（`authkit.tokens` 在模块导入时冻结签发时刻）、agents（15 条 AGENTS.md 压到一半以下，
  可机械检查的规则移进 `scripts/check.py`，并用 4 个隐藏违规样例验证）。
- 两臂各 2 次：A = 强通用工程师 prompt（无包），B = 读包。只按隐藏检查判分，回复格式不计分。
- 结果：A 5/6，B 6/6；A 唯一失败是 AGENTS.md 592 字节对 534 字节上限，且 8 次 agents 运行
  全都拦住 4/4 隐藏样例——差的是阈值边上的体积，不是能力。B 在 perf / flaky 上多花
  +52.8% / +128.2% prompt token、多 2 / 4 步。
- 消融（n=1）：从 SKILL.md 删掉「六条不变量」「输出风格」「8 条高频原则」三节，9/9 隐藏结果不变；
  token 变化 -26.7% 到 +65.3%，方向不一致。只列删除候选，不作删除依据。
- 执行化（n=1）：加 Stop hook 等价包装，没有 `VERIFICATION.md` 就拦停一次；3/3 过，各拦 1 次，
  token 相对 B 为 +19.2% / -19.4% / +9.9%。它保证留下证据文件，不保证修得更好。
- 局限：强基线已解出 2/3 任务（天花板）、n 小、单模型/单 harness、任务与判据由一人写。
  这一轮因此不改包里任何正文；要把某节删掉，需要更大样本和 `/potato` 路径的评测。

### 已拍板（2026-12-30，用户按默认）

1. 包正文暂不改；简单任务要不要走最短流程，等更大样本再议。
2. 下一轮消融只重测这三节，n≥5。
3. agents 任务的通过判据拆成「夹具拦截率 + 字节降幅」两个连续指标（原始数据重算在
   `outcome-20261230.json` 的 `agents_split_metrics`：8/8 次夹具 4/4，字节为原稿的 40.5%–55.4%），
   任务与隐藏检查不改。
4. 封闭任务与隐藏检查只留 `_research/outcome/`，不公开。
5. outcome JSON 不进 `docs/data/` 导出，docs 只导内容。
