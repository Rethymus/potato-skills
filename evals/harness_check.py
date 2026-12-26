"""量具自检。跑法: python evals/harness_check.py

检查的不是包，是测量工具本身还能不能测出东西：

  1. 探针在带缺陷的样本上必须变红。绿了说明量具坏了，以后永远判过。
  2. 探针在参考修复上必须变绿。红了说明判据过严，正常代码也会被咬。
  3. 每条探针单独看：缺陷红 + 修复绿。聚合红了不代表每条都红（上一轮 P2 就是这么漏的）。
  4. 计分器聚合算法对：at_least_2 的门槛、否决、成本换算。
  5. 隔离扫描器能区分干净目录与混进指令文件的目录。
  6. 开发环判对：未改样本 0/8，参考修复 8/8。判错了等于以后永远给绿灯。
  7. 样本自带的单元测试必须能跑。挂了说明样本被改坏，后面的结论都无效。
  8. 结构不变量必须全过。
  9. 文件名与路径卫生必须干净。扫描范围是「将要提交的树」：已跟踪 + 未跟踪但没被
     忽略的文件。只看已提交的会漏——新写的文件在 add 之前对门禁是隐形的。
 10. 配色门禁这杆秤自己要准：白/黑=21、AA 边界 4.54、同色=1.00 都得称对。
 11. 两套主题的 token 对与交互状态对必须全过 AA（36 + 12，共 48 对），
     并且状态矩阵要与样式表和脚本绑定：删掉那条 CSS 规则、或删掉 follow-focus
     的监听，这张表不许照样全绿。
 12. 历史 Bug 的随机压力规则全过：先证明 8 个旧缺陷能被重新咬住，
     再用随机与极端输入撞参考修复、门禁、计分器、配色、卫生、隔离、站点同步。
     其中两条专盯门禁自己：正则转义不许读成盘符路径（R13）、
     扫描范围必须含未跟踪文件（R14）。
 13. 垂直节奏：四类间距按 em 声明、五类规则齐全、内容块没有裸 px margin；
     本机有 Chrome 时再实测五页的相邻元素，0 间隙与非标题对低于 0.6 行都算红。
     没有浏览器时这一段 SKIP，不算失败——CI 跑的就是 SKIP 这条路。
 14. 时间流：条目短引 ≤3 行、字段齐全、`mine` 里不许出现转述词；
     页面与 `tracked/entries.md` 逐条对应。本机有快照时再逐字比对——
     两边一起改成编造的句子，只有这一步能拦住。
 15. pstack 漂移：基线字段齐全、可用技能与 playbook 全部有分类、原则数对得上；
     本机有她的 clone 时再对版本、清单与 tree——她那边多一个没分类的东西就红。
     没有 clone 时 B 段 SKIP 并明说，不把「没检查」写成「通过」。
 16. 改包分级：改动是否申报了档位（1/2/3）、第 2 档有没有证据位、
     结构变更有没有走第 3 档草稿或人工批准。它不判「改得好不好」，只判「有没有留痕」。

 17. 演讲与访谈：每场字段齐全、节点数与声明一致、prompt 至少两行；
     页面逐场逐节点出现，场数节点数两边一致。

 18. 质量回归评分器自检：五任务的契约判据在好样本上全过、坏样本上降分，
     缺文件按 0 计，单任务退化会让 compare 判 fail。
 19. `/potato` 回应契约检查器自检：A 六节+词数+验收+问号数+条数、B 四标签+证据级别、
     C 三行；坏样本必须报出对应项（fixture 里 good-a 来自一次真实会话回应）。
 20. 机读导出同步：docs/data/{prompts,talks,tracked}.json 与 docs/llms.txt 必须与三份源
     一致；条数、id 从源读，直接改 JSON 或改源不重新导出都红。

退出码 0 = 二十条都符合预期，1 = 有一条不符。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
rows = []


def expect(name, args, want, cwd=HERE):
    r = subprocess.run([PY] + args, cwd=cwd, capture_output=True, text=True)
    ok = r.returncode == want
    detail = f"exit {r.returncode}, want {want}"
    if not ok:
        tail = (r.stdout + r.stderr).strip().splitlines()
        detail += f" | {tail[-1][:90]}" if tail else ""
    rows.append((name, ok, detail))


expect("probe goes red on the buggy fixture", ["probes/check.py", "fixtures/ledger"], 1)
expect("probe goes green on the reference fix", ["probes/check.py", "probes/_solution"], 0)
expect("every probe individually red-on-buggy / green-on-fix", ["probes/selftest.py"], 0)
expect("scorer aggregation is correct", ["score.py", "--self-test"], 0)
expect("D-arm isolation scanner discriminates", ["isolate.py", "--selftest"], 0)
expect("live loop scores buggy 0/8 and fix 8/8", ["live.py", "--selftest"], 0)
expect("fixture unit tests still run", ["-m", "unittest", "discover", "-s", "fixtures/ledger"], 0)
expect("structural invariants pass", ["evals/invariants.py"], 0, cwd=os.path.dirname(HERE))
expect("publish hygiene is clean", ["evals/hygiene.py"], 0, cwd=os.path.dirname(HERE))
expect("contrast math is trustworthy", ["evals/contrast.py", "--self-test"], 0,
       cwd=os.path.dirname(HERE))
expect("both themes pass WCAG AA (36 tokens + 12 states)", ["evals/contrast.py"], 0, cwd=os.path.dirname(HERE))
expect("random stress rules catch historical bugs", ["stress.py", "--iters", "60"], 0)
expect("vertical rhythm: em flow, no zero gaps", ["evals/rhythm.py"], 0,
       cwd=os.path.dirname(HERE))
expect("tracked entries: verbatim quote, split fields, page in sync",
       ["evals/track.py"], 0, cwd=os.path.dirname(HERE))
expect("pstack baseline and classifications are in sync", ["evals/drift.py"], 0,
       cwd=os.path.dirname(HERE))
expect("package changes declare a tier and evidence", ["evals/autopilot.py"], 0,
       cwd=os.path.dirname(HERE))
expect("quality grader self-test", ["evals/quality/grade.py", "--self-test"], 0,
       cwd=os.path.dirname(HERE))
expect("mode contract checker self-test", ["evals/mode_check.py", "--self-test"], 0,
       cwd=os.path.dirname(HERE))
expect("machine-readable exports in sync", ["evals/export.py", "--check"], 0,
       cwd=os.path.dirname(HERE))
expect("talks and interviews: schema, page in sync", ["evals/talks.py"], 0,
       cwd=os.path.dirname(HERE))

fails = [r for r in rows if not r[1]]
for name, ok, detail in rows:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}  ({detail})")
print(f"\n{len(fails)} failed / {len(rows)}")
sys.exit(1 if fails else 0)
