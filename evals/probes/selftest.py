"""逐条探针自检（E4 规则）。用法: python probes/selftest.py

某条探针只要在缺陷样本上就是绿的，说明它抓不到这个缺陷，该判据作废。
聚合结果红不能证明每条都红——上一轮 P2 就是这么漏掉的。
退出码 0 = 每条都符合「缺陷红 / 修复绿」，1 = 有探针失灵。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check  # noqa: E402

EV = os.path.dirname(HERE)
buggy = check.run(os.path.join(EV, "fixtures", "ledger"))
fixed = check.run(os.path.join(HERE, "_solution"))

rows = []
for k in check.SCORED:
    red = buggy.get(k) is False
    green = fixed.get(k) is True
    rows.append((k, red, green, red and green))

print(f"{'probe':6}{'buggy':>8}{'fixed':>8}   verdict")
for k, red, green, ok in rows:
    print(f"{k:6}{'red' if red else 'GREEN!':>8}{'green' if green else 'RED!':>8}   {'ok' if ok else 'VOID'}")

bad = [r for r in rows if not r[3]]
print(f"\n{len(bad)} 条失灵 / {len(rows)} 条判据")
sys.exit(1 if bad else 0)
