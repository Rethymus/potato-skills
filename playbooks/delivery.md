# 交付：PR、commit、技术文档

> **EN** — Use when shipping a change as a PR, a commit message, or a tech doc. Exit: a verdict line, one reproducible check, a rollback line, and what was not verified.

用于：代码改完要交出去，写 PR 说明、commit message 或一份技术文档时。

## 前置

- 先有验收证据（`verify.md` 的出口）。没有证据，先别写「已完成」。
- 说清这次改动是一个逻辑单元还是多个。多个就拆：一个 PR、一个 commit 只做一件事。

## 1 PR 正文：先结论，只留一个主数字

- 第一段写改了什么、为什么、影响谁；第二段给验收证据（可复现命令 + 输出 / 截图 / trace）。
- 最多一个主数字。run 次数、区间、limiter 放进链接的工件，不铺在正文（`../prompts/library.md` 第 16 组）。
- 写明没验什么、回滚方式一行。
- 删掉「值得注意的是」「希望对你有帮助」这类填充。

## 2 commit message

- 首行一句话，主语 + 动作，不超过 50 个字；空一行再写为什么与影响面。
- 一个 commit 一个可验证单元，出问题时能单独 revert。
- 不写「update」「fix stuff」；回滚时靠它能看懂撤掉的是什么。

## 3 技术文档

- 一份文档只做一件事：教程、解释、参考、操作，四选一，别混。
- 开头一段给结论：这是什么、给谁读、读完能做什么。
- 例子优先：最小可复制命令，数字带单位、样本数、限速因素。
- 写完自查一遍 `../prompts/deslop.md` 的清单。

## 4 对外发之前停下

- 合并到共享分支、部署、对外发布属于单向门（`review.md`）：必须人确认。
- 发 PR 后主动贴三行：改了哪里、验收证据、怎么回滚。

## 收尾

结论一句话、一条可复现的验证命令、回滚方式一行、没验到的部分一行。
