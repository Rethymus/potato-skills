# 维护 potato-skills · 执行记忆

## 2026-12-16（首次有记录的执行）
- 结果：收 0 条，未改包，未发布。公开仓库 main 保持干净（HEAD 59b1c64）。
- pstack：fetch 后 origin/main 0a7e681→65f7ce6，变化全在 third_party 插件，pstack/ tree 与版本不变，drift 绿 → 跳过吸收。注意 drift.py 的 clone working tree 仍停在旧 commit，但它读 origin/main:pstack 比 tree，结论可信。
- X：从聚合页取到 12 个新 id，poteto 本人 4 条新帖 + 1 条被引旧帖，过门槛后全不收（判据已在 T-11-29/11-30/12-03）。skill compression、op spells 判为观察/玩笑不收。
- 门禁：track/drift/autopilot/harness_check 全绿（16/16）。
- 流水：_research/tracked/ledger.md 追加 12-16 一行。
- 未接源（长期）：直播/播客字幕、X 评论区批量抓取。

### 下次注意
- 降频计数从 12-14 起算，连续 4 周无「改变做法」内容才转每周一；目前累计约 1 周，暂不降频。
- 周一需给 3 行摘要 + 两周观察指标（tier1/tier2 改动数、revert 数）。
- 若某次确有新判据：tier1 只加条目/页面；tier2 必须在 autopilot/LOG.md 写当天行（evidence=gates，回滚点=git revert）；tier3 只进 autopilot/drafts/，严禁 approved=user。

## 2026-12-17
- 结果：收 1 条并发布。公开仓库 main 32bf559；提交后 autopilot -v 识别为 2026-12-17 tier 2，harness_check 16/16 绿，check workflow success。
- pstack：origin/main 65f7ce6→21fd23b，pstack tree/版本仍不变，drift 绿 → 跳过吸收。GitHub 三仓无新提交。
- X：新词手册反查到新 id 2132991639727849748（12-16 embrace the slop），fxtwitter 取全文；syndication 截断时照此换路。快照在 _research/tracked/2026-12-16-embrace-the-slop.md。
- 发布构成：tier1 条目 T-2026-12-16-01 + 追踪页 13 条；tier2 prompts/library.md 第3组、playbooks/prototype.md 第2/4步 + LOG 当天行。工作区 .workbuddy/ 未纳入公开提交（用显式 git add 而非 -A）。
- 跳过：无一手逐字的二手直播总结、no-spec 回复（旧判据）、泛化口号。降频计数仍约 1 周，不降频；今日周四，未出周一摘要。

## 2026-12-18
- 结果：收 0 条，未改包、未发布；公开仓库 main 仍 32bf559，工作区只有未跟踪的 .workbuddy/。
- pstack：origin/main 21fd23b→8519d08，变化只在 third_party/marketplace，pstack tree/版本不变，drift 绿 → 跳过吸收。GitHub 三仓无新提交。
- X：新通路 nitter.cf/poteto 时间线可直接列 status id（比聚合页全）；fxtwitter 取一手全文。新增 3 个 id：12-17 PR 计数代理指标（泛化管理判断，不收）、12-16 转发短评、12-18 "you should rewrite that code"，全不收。
- 门禁：track 13/13、drift 0、autopilot 0、harness_check 16/16 全绿。ledger 已记 12-18 一行。
- 降频：12-16 刚收过改变做法的内容，观察期重置，不降频。今日周五，未出周一摘要。
- 未接长期项：直播/播客逐字转录（Syntax #1064 仅有节目单）、评论区批量抓取。

