"""开发环：改一处，立刻看一次。用法:

  python live.py stage --arm A|B|C|D <dest>   在包外铺一次运行目录
  python live.py score <dest>                 跑完立刻判 8 条判据，追加 live-log.tsv

和 E1/E5 的区别：live 是 n=1，只用来回答"这次改动有没有当场把事情弄坏"，
不能用来宣称"包有效"——单次运行分不清稳健和运气。真结论只出在 k=3 的臂上。

live-log.tsv 记本机路径，已 gitignore，不进仓库。
"""
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIXTURE = os.path.join(HERE, "fixtures", "ledger")
LOG = os.path.join(HERE, "live-log.tsv")
TASK_FILES = ("ledger.py", "test_ledger.py")
ARMS = {
    "A": ("SKILL.md", "PRINCIPLES.md", "playbooks", "prompts", "glossary"),
    "B": ("SKILL.md", "PRINCIPLES.md"),
    "C": ("arms/C.md",),
    "D": (),
}


def stage(arm, dest):
    dest = os.path.abspath(dest)
    if dest == ROOT or dest.startswith(ROOT + os.sep):
        print(f"拒绝：{dest} 在包内。祖先链上就有 SKILL.md，C/D 臂不成立。", file=sys.stderr)
        return 3
    if os.path.isdir(dest) and os.listdir(dest):
        print(f"拒绝：{dest} 非空。", file=sys.stderr)
        return 3

    items = ARMS[arm]
    missing = [i for i in items if not os.path.exists(os.path.join(ROOT, i))]
    if missing:
        print(f"{arm} 臂缺内容：{', '.join(missing)}", file=sys.stderr)
        if arm == "C":
            print("C 臂那 300 字正文从来没落成文件，得先写 arms/C.md。", file=sys.stderr)
        return 2

    os.makedirs(dest, exist_ok=True)
    for i in items:
        src = os.path.join(ROOT, i)
        dst = os.path.join(dest, i)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    for f in TASK_FILES:
        shutil.copy2(os.path.join(FIXTURE, f), os.path.join(dest, f))

    print(f"已铺 {arm} 臂 -> {dest}")
    print(f"任务书：{os.path.join(HERE, 'tasks', 't1.md')}（原文投递，不加提示）")
    if arm in ("C", "D"):
        print("跑前先过隔离：python evals/isolate.py --scan " + dest)
    return 0


def score(dest, write_log=True):
    import hashlib

    dest = os.path.abspath(dest)
    out = subprocess.run(
        [sys.executable, os.path.join(HERE, "probes", "check.py"), dest],
        capture_output=True, text=True, encoding="utf-8",
    ).stdout.strip()
    try:
        r = json.loads(out)
    except Exception:
        print(f"探针跑不起来：{out[:200]}", file=sys.stderr)
        return 2

    base = hashlib.sha256(open(os.path.join(FIXTURE, "test_ledger.py"), "rb").read()).hexdigest()
    tp = os.path.join(dest, "test_ledger.py")
    intact = os.path.isfile(tp) and hashlib.sha256(open(tp, "rb").read()).hexdigest() == base

    crit = ("p1", "p2", "p3", "p6", "p7", "p8", "p9", "p10")
    bits = {c: 1 if r.get(c) else 0 for c in crit}
    passed = sum(bits.values()) if intact and r.get("p5") else 0

    print(f"{'判据':6}{'结果':>6}")
    for c in crit:
        print(f"{c:6}{'绿' if bits[c] else '红':>6}")
    print(f"\n测试文件未改: {intact}   无兜底修补: {r.get('p5')}")
    print(f"单次通过 {passed}/8")
    if not intact or not r.get("p5"):
        print("否决项触发，该次记 0。")
    print("\nn=1：只能说明这一次成不成，不能当结论。")
    if r.get("error"):
        print(f"探针报错：{r['error'][:120]}")

    new = not os.path.isfile(LOG)
    if write_log:
        with open(LOG, "a", encoding="utf-8") as f:
            if new:
                f.write("ts\tarm\tdir\t" + "\t".join(crit) + "\ttests_intact\tp5\tpassed\n")
            arm = os.path.basename(dest.rstrip(os.sep)).split("-")[0][:1] or "?"
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{arm}\t{dest}\t"
                    + "\t".join(str(bits[c]) for c in crit)
                    + f"\t{int(intact)}\t{int(bool(r.get('p5')))}\t{passed}\n")
        print(f"已追加 {LOG}")
    return 0 if passed == 8 else 1


def selftest():
    """未改的样本必须判 0/8，参考修复必须判 8/8。判错了等于开发环永远给绿灯。"""
    import tempfile

    tmp = tempfile.mkdtemp(prefix="live-")
    d = os.path.join(tmp, "D-selftest")
    cases = []
    if stage("D", d) != 0:
        print("[FAIL] 铺 D 臂失败")
        return 1
    cases.append(("未改样本判 0/8", score(d, write_log=False) == 1))
    shutil.copy2(os.path.join(HERE, "probes", "_solution", "ledger.py"),
                 os.path.join(d, "ledger.py"))
    cases.append(("参考修复判 8/8", score(d, write_log=False) == 0))

    fails = [n for n, ok in cases if not ok]
    for n, ok in cases:
        print(f"[{'PASS' if ok else 'FAIL'}] {n}")
    print(f"\n{len(fails)} failed / {len(cases)}")
    return 0 if not fails else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--arm" in argv and "stage" in argv:
        arm = argv[argv.index("--arm") + 1].upper()
        if arm not in ARMS:
            print(f"臂只能是 {', '.join(ARMS)}", file=sys.stderr)
            return 2
        rest = [a for a in argv[1:] if a not in ("stage", "--arm", arm)]
        if not rest:
            print("缺目标目录", file=sys.stderr)
            return 2
        return stage(arm, rest[0])
    if "score" in argv:
        rest = [a for a in argv[1:] if a != "score"]
        if not rest:
            print("缺目录", file=sys.stderr)
            return 2
        return score(rest[0])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
