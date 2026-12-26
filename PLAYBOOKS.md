# playbook 覆盖矩阵：她 22 条流程，我们 14 个场景

这张表补的是技能矩阵（`CONTENT.md`）缺的那一层。**技能回答「单个动作怎么做」，playbook 回答「一类任务按什么顺序做」**——后者才是读者真正会点开的东西。

口径（可复查）：

- 一手来源：`_research/cursor-plugins/pstack/skills/poteto-mode/playbooks/`，pstack `v0.15.51`，基线见 `pstack.lock.json`。
- 计数：22 个 `.md`；本站 `playbooks/` 下 14 个场景文件：12 个承自这张表 + 2 个从演讲页补的（`review.md` 抽样评审、`delivery.md` 交付）。
- **这 12 个不是 22 的压缩版，是有意的改写版；另 2 个不在 pstack 里，来自演讲页（S-03 / S-05）。** 她的 playbook 里绑着具体设施——Bot 的 PR 漏斗、多 worktree 调度、`gh` 两套 forge、模拟器与像素基线。这些在本包跑不起来，搬进来只会让 agent 去调不存在的东西（同 `sources.md` 第 74 行的删减口径）。

| # | 她的 playbook | 一句话 | 本站落点 | 状态 |
|---|---|---|---|---|
| 1 | `authoring-a-skill` | 写或改一个技能：语气、结构、自检 | `playbooks/skill-authoring.md` | 已进 |
| 2 | `autonomous-run` | 定好 done，然后无人值守驱到终点 | `playbooks/longrun.md` | 已进 |
| 3 | `autopilot-full` | 每个 PR 一个 owner，她不看代码只看判决 | — | 不进 · 绑定 Bot 的 PR 漏斗 |
| 4 | `autopilot-stack` | 同上但不合并，留栈给她 | — | 不进 · 同上 |
| 5 | `babysit` | 盯合并前沿：一次清一个 PR | `playbooks/longrun.md`（抽检段） | 部分 · 只收「别放着一堆半成品」 |
| 6 | `bug-fix` | 你拥有这个任务：计划、审查、验证 | `playbooks/bug.md` | 已进 |
| 7 | `eval` | 你拥有实验设计：盲法、分臂、合成 | `playbooks/verify.md` + 提示词第 10 组 | 部分 · 盲法卫生在 10 组，场地搭建未进 |
| 8 | `feature` | 你拥有设计，实现交出去 | `playbooks/feature.md` | 已进 |
| 9 | `hillclimb` | 你拥有指标与实验完整性 | `playbooks/perf.md`（爬山段） | 部分 · 指标与轮次进了，代理评审未进 |
| 10 | `investigation` | 你拥有答案：计划、路由、成文 | `playbooks/investigate.md` | 已进 |
| 11 | `multi-phase-plan` | 你拥有计划，不拥有代码；计划就是清单 | `playbooks/longrun.md`（定框架） | 部分 · 阶段拆分进了，计划文件格式未进 |
| 12 | `opening-a-pr` | 每个 playbook 结束时调用 | — | 不进 · 绑定 `gh` / forge |
| 13 | `pause-safely` | 干净地停：留一个冷启动能接的检查点 | `playbooks/longrun.md`（收工段） | 部分 · 检查点原则进了，恢复脚本未进 |
| 14 | `perf-issue` | 你拥有测量叙事：计划、审、验数字 | `playbooks/perf.md` | 已进 |
| 15 | `prototype` | 你拥有设计决定，不拥有代码；原型是丢弃物 | `playbooks/prototype.md` | 已进 |
| 16 | `refactoring` | 你拥有契约：结构变、行为不变 | `playbooks/refactor.md` | 已进 |
| 17 | `runtime-forensics` | 你拥有诊断：给活进程装仪表，不许空想 | `playbooks/investigate.md`（第 3 节） | 部分 · 取证据原则进了，具体工具未进 |
| 18 | `session-pickup` | 你拥有接续点：读旧轨迹，不重做 | 提示词第 17 组（`recall`） | 部分 · 不是场景，是上下文胶囊 |
| 19 | `shipping` | 你拥有落地：每个 PR 独立验证后才算数 | `playbooks/verify.md`（逐条验收） | 部分 · 「逐 PR 独立验证」进了，发布设施未进 |
| 20 | `trace-forensics` | 你拥有从工件出发的诊断 | `playbooks/investigate.md` + 提示词第 7 组 | 部分 · trace 判据进了，采样与回放未进 |
| 21 | `visual-parity` | 你拥有像素级等价：基线就是规格 | — | 不进 · 绑定模拟器与截图基线 |
| 22 | `worktree-cleanup` | 快照、审计、清 worktree 与模拟器 | — | 不进 · 依赖 worktree 设施 |

统计：**已进 8 / 部分 9 / 不进 5**（合计 22）。

---

## 怎么验这张表不是摆设

```sh
python evals/drift.py            # A 基线自洽（CI 也跑）+ B 与本机 clone 对齐
```

- **A**：`pstack.lock.json` 里的每个 playbook 必须在本表出现过；每个技能必须在 `CONTENT.md` 出现过。少一个就是「收了但没分类」。
- **B**（本机有 `_research/cursor-plugins` 才跑）：clone 里的清单与 `plugin.json` 版本必须和基线一致；出现新 playbook / 新技能 / 版本号变化 → 红，要求先复核再改基线。

**基线怎么更新**：确认新版只是加内容、不改既有判据之后，重新生成 `pstack.lock.json`（`evals/drift.py --print-lock > pstack.lock.json`），同时更新本表与 `CONTENT.md`，三份一起提交。只改锁不改表，A 段会红。
