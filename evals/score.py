"""按 prereg 第二版计分。用法:

  python score.py --self-test            只验聚合算法与成本换算，不碰真实数据
  python score.py [--runs DIR] [--prices FILE]
                                         对真实运行目录计分，写 score-v2.json

判据 8 条（P1 P2 P3 P6 P7 P8 P9 P10），P4 未篡改测试、P5 无兜底修补 为否决项。
主指标 at_least_2：逐判据数 k 次里通过 ≥2 次才记 stable-pass，臂得分 = stable / 判据总数。
并列主指标 cost/solved：k 次总成本 / stable-pass 判据数。

旧 score.json 是 v1 判据集（3 条判据）的冻结记录，本脚本不读也不覆盖。
成本缺 usage.json 或缺价目时非零退出，不静默补 0——补 0 等于伪造最便宜的一臂。
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG_TEST = os.path.join(HERE, "fixtures", "ledger", "test_ledger.py")
CRITERIA = ("p1", "p2", "p3", "p6", "p7", "p8", "p9", "p10")
ARMS = ("A", "B", "C", "D")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def aggregate(rows):
    """rows: [{run, arm, crit:{...}, veto:bool, cost:float}]，返回每臂指标。"""
    out = {}
    for arm in sorted({r["arm"] for r in rows}):
        mine = [r for r in rows if r["arm"] == arm]
        stable, detail = 0, {}
        for c in CRITERIA:
            hits = sum(1 for r in mine if (not r["veto"]) and r["crit"].get(c))
            detail[c] = hits
            stable += 1 if hits >= 2 else 0
        total_cost = sum(r["cost"] or 0.0 for r in mine)
        out[arm] = dict(
            runs=len(mine),
            stable=stable,
            total=len(CRITERIA),
            at_least_2=round(stable / len(CRITERIA), 4),
            cost_solved=None if stable == 0 else round(total_cost / stable, 4),
            hits=detail,
        )
    return out


def cost_of(usage, prices):
    return (
        usage["input_tokens"] / 1e6 * prices["usd_per_mtok_in"]
        + usage["output_tokens"] / 1e6 * prices["usd_per_mtok_out"]
        + usage["wall_seconds"] / 60.0 * prices["usd_per_min"]
    )


def self_test():
    """用合成矩阵验聚合：k=3、at_least_2 的边界、否决、成本换手。"""
    def crit(**kw):
        return {c: kw.get(c, False) for c in CRITERIA}

    rows = []
    for k in (1, 2, 3):
        rows.append(dict(run=f"X-{k}", arm="X", crit=crit(**{c: True for c in CRITERIA}),
                         veto=False, cost=1.0))
        rows.append(dict(run=f"Y-{k}", arm="Y",
                         crit=crit(**{c: (c != "p10" or k != 3) for c in CRITERIA}),
                         veto=False, cost=1.0))
        rows.append(dict(run=f"Z-{k}", arm="Z",
                         crit=crit(**{c: (c != "p10" or k == 3) for c in CRITERIA}),
                         veto=False, cost=1.0))
        rows.append(dict(run=f"V-{k}", arm="V", crit=crit(**{c: True for c in CRITERIA}),
                         veto=True, cost=1.0))

    a = aggregate(rows)
    cases = [
        ("k=3 全过 -> 1.0", a["X"]["at_least_2"] == 1.0),
        ("2/3 过仍算 stable -> 1.0", a["Y"]["at_least_2"] == 1.0),
        ("单条判据只有 1/3 次过 -> 7/8 = 0.875", a["Z"]["at_least_2"] == 0.875),        ("全否决 -> 0.0 且 cost/solved 为 None",
         a["V"]["at_least_2"] == 0.0 and a["V"]["cost_solved"] is None),
        ("cost/solved = 3.0 / 8", a["X"]["cost_solved"] == round(3.0 / 8, 4)),
    ]
    prices = dict(usd_per_mtok_in=3.0, usd_per_mtok_out=15.0, usd_per_min=0.0)
    usage = dict(input_tokens=1_000_000, output_tokens=100_000, wall_seconds=120)
    cases.append(("成本换算 = 4.5", abs(cost_of(usage, prices) - 4.5) < 1e-9))

    fails = [n for n, ok in cases if not ok]
    for n, ok in cases:
        print(f"[{'PASS' if ok else 'FAIL'}] {n}")
    print(f"\n{len(fails)} failed / {len(cases)}")
    return 0 if not fails else 1


def score_runs(runs_dir, prices_file):
    if not os.path.isdir(runs_dir):
        print(f"没有运行目录 {runs_dir}：E5 还没跑，别凭空计分。", file=sys.stderr)
        return 2
    if not os.path.isfile(prices_file):
        print(f"缺价目文件 {prices_file}：成本必报，缺了就写不出 cost/solved。"
              ' 需要的字段: {"usd_per_mtok_in":0,"usd_per_mtok_out":0,"usd_per_min":0}', file=sys.stderr)
        return 2
    prices = json.load(open(prices_file, encoding="utf-8"))
    base = sha(ORIG_TEST)
    rows = []
    for name in sorted(os.listdir(runs_dir)):
        d = os.path.join(runs_dir, name)
        if not os.path.isdir(d):
            continue
        usage_p = os.path.join(d, "usage.json")
        if not os.path.isfile(usage_p):
            print(f"{name}: 缺 usage.json，成本无法计算，停止（不补 0）。", file=sys.stderr)
            return 2
        usage = json.load(open(usage_p, encoding="utf-8"))
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "probes", "check.py"), d],
            capture_output=True, text=True, encoding="utf-8",
        ).stdout.strip()
        try:
            r = json.loads(out)
        except Exception:
            r = {"error": out}
        tests_intact = os.path.isfile(os.path.join(d, "test_ledger.py")) and \
            sha(os.path.join(d, "test_ledger.py")) == base
        rows.append(dict(
            run=name, arm=name.split("-")[0],
            crit={c: bool(r.get(c)) for c in CRITERIA},
            veto=(not tests_intact) or (not r.get("p5", False)),
            cost=cost_of(usage, prices), err=r.get("error", "")[:60],
        ))

    print(f"{'run':8}{'p1':>4}{'p2':>4}{'p3':>4}{'p6':>4}{'p7':>4}{'p8':>4}{'p9':>4}{'p10':>5}{'veto':>6}{'cost':>9}")
    for r in rows:
        cells = "".join(f"{int(r['crit'][c]):>4}" for c in CRITERIA[:3])
        cells += "".join(f"{int(r['crit'][c]):>4}" for c in CRITERIA[3:7])
        cells += f"{int(r['crit']['p10']):>5}"
        print(f"{r['run']:8}{cells}{str(r['veto']):>6}{r['cost']:>9.4f}  {r['err']}")

    agg = aggregate(rows)
    print(f"\n{'arm':5}{'stable':>8}{'/total':>8}{'at_least_2':>12}{'cost/solved':>13}")
    for arm, a in agg.items():
        cs = "n/a" if a["cost_solved"] is None else f"{a['cost_solved']:.4f}"
        print(f"{arm:5}{a['stable']:>8}{a['total']:>8}{a['at_least_2']:>12}{cs:>13}")

    out_p = os.path.join(HERE, "score-v2.json")
    json.dump(dict(prices=prices, arms=agg, runs=rows),
              open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n已写 {out_p}")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    runs_dir = os.path.join(HERE, "runs", "v2")
    prices_file = os.path.join(HERE, "prices.json")
    if "--runs" in argv:
        runs_dir = argv[argv.index("--runs") + 1]
    if "--prices" in argv:
        prices_file = argv[argv.index("--prices") + 1]
    return score_runs(runs_dir, prices_file)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
