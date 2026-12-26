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

还没有第一批真实两臂产出（需要子代理或外部模型，CI 不跑）。所以 `results/` 里现在是空的；
在这之前任何第 2 档「改既有」都应该算阻塞，不许写 `verdict` 糊过去。
