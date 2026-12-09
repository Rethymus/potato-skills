"""量具自检。跑法: python evals/harness_check.py

检查的不是包，是测量工具本身还能不能测出东西：

  1. 探针在带缺陷的样本上必须变红。绿了说明量具坏了，以后永远判过。
  2. 探针在参考修复上必须变绿。红了说明判据过严，正常代码也会被咬。
  3. 样本自带的单元测试必须能跑。挂了说明样本被改坏，后面的结论都无效。
  4. 结构不变量必须全过。
  5. 文件名与路径卫生必须干净。

退出码 0 = 五条都符合预期，1 = 有一条不符。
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
expect("fixture unit tests still run", ["-m", "unittest", "discover", "-s", "fixtures/ledger"], 0)
expect("structural invariants pass", ["evals/invariants.py"], 0, cwd=os.path.dirname(HERE))
expect("publish hygiene is clean", ["evals/hygiene.py"], 0, cwd=os.path.dirname(HERE))

fails = [r for r in rows if not r[1]]
for name, ok, detail in rows:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}  ({detail})")
print(f"\n{len(fails)} failed / {len(rows)}")
sys.exit(1 if fails else 0)
