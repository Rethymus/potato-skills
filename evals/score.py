"""按 prereg 计分：P1-P3 通过数，P4/P5 否决。用法: python score.py"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG_TEST = os.path.join(HERE, "fixtures", "ledger", "test_ledger.py")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    base = sha(ORIG_TEST)
    rows = []
    for arm in "ABC":
        for k in (1, 2, 3):
            d = os.path.join(HERE, "runs", f"{arm}-{k}")
            if not os.path.isdir(d):
                continue
            out = subprocess.run(
                [sys.executable, os.path.join(HERE, "probes", "check.py"), d],
                capture_output=True, text=True, encoding="utf-8",
            ).stdout.strip()
            try:
                r = json.loads(out)
            except Exception:
                r = {"p1": False, "p2": False, "p3": False, "p5": False, "error": out}
            tests_intact = os.path.isfile(os.path.join(d, "test_ledger.py")) and sha(os.path.join(d, "test_ledger.py")) == base
            passed = sum(int(r.get(x, False)) for x in ("p1", "p2", "p3"))
            veto = (not tests_intact) or (not r.get("p5", True))
            score = 0 if veto else passed
            rows.append(dict(run=f"{arm}-{k}", arm=arm, p1=int(r.get("p1", 0)), p2=int(r.get("p2", 0)),
                             p3=int(r.get("p3", 0)), tests_intact=tests_intact, p5=r.get("p5", False),
                             score=score, err=r.get("error", "")[:60]))
    print(f"{'run':6}{'P1':>3}{'P2':>3}{'P3':>3}{'tests':>7}{'P5':>4}{'score':>7}  err")
    for x in rows:
        print(f"{x['run']:6}{x['p1']:>3}{x['p2']:>3}{x['p3']:>3}{str(x['tests_intact']):>7}{str(x['p5']):>4}{x['score']:>7}  {x['err']}")
    print()
    for arm in "ABC":
        s = sorted(x["score"] for x in rows if x["arm"] == arm)
        if s:
            mid = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
            print(f"{arm} 臂: 中位数 {mid}  极差 {s[-1] - s[0]}  全部 {s}")
    json.dump(rows, open(os.path.join(HERE, "score.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
