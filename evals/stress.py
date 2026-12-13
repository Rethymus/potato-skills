"""Historical-bug stress rules: random inputs hit the fixes, every time.

Usage:
  python evals/stress.py [--iters N] [--seed S]

Each rule encodes a bug class that really happened in this repo. It has two halves:
  1. a property the fixed code must satisfy under random / extreme inputs;
  2. a mutation that reintroduces the old bug and must be caught by the gate.

A rule that can never fail is not a rule. Mutant validation runs before fuzzing:
if a reintroduced defect is not detected, the script stops with a hard error.

The RNG is seeded and printed. Same seed + same iters = same run.
Exit: 0 all rules hold, 1 at least one rule found a counterexample, 2 bad args.
"""
import argparse
import ast
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable
CRIT = ("p1", "p2", "p3", "p6", "p7", "p8", "p9", "p10")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


check = load("stress_check", os.path.join(HERE, "probes", "check.py"))
score = load("stress_score", os.path.join(HERE, "score.py"))
contrast = load("stress_contrast", os.path.join(HERE, "contrast.py"))
isolate = load("stress_isolate", os.path.join(HERE, "isolate.py"))
live = load("stress_live", os.path.join(HERE, "live.py"))
hygiene = load("stress_hygiene", os.path.join(HERE, "hygiene.py"))

FIXED_BYTES = open(os.path.join(HERE, "probes", "_solution", "ledger.py"), "rb").read()
TEST_BYTES = open(os.path.join(HERE, "fixtures", "ledger", "test_ledger.py"), "rb").read()
FIXED = FIXED_BYTES.decode("utf-8")
TEST = TEST_BYTES.decode("utf-8")
SKILL = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
PRINCIPLES = open(os.path.join(ROOT, "PRINCIPLES.md"), encoding="utf-8").read()
APP_JS = open(os.path.join(ROOT, "docs", "assets", "app.js"), encoding="utf-8").read()
INDEX_HTML = open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
SITE_CSS = open(os.path.join(ROOT, "docs", "assets", "site.css"), encoding="utf-8").read()

# Each entry reintroduces exactly one old defect in the reference fix.
MUTANTS = {
    "p1": ("return items[start:start + size]", "return items[start:start + size - 1]"),
    "p2": ('    value = Decimal(str(amount)) * (Decimal("1") + Decimal(str(rate)))\n'
           '    return float(value.quantize(CENT, rounding=ROUND_HALF_UP))',
           '    return int(amount * (1 + rate) * 100) / 100'),
    "p3": ("    return sorted(rows, key=lambda r: r[key])",
           "    rows.sort(key=lambda r: r[key])\n    return rows"),
    "p6": ('    acc = Decimal("0")\n'
           '    for r in rows:\n'
           '        acc += Decimal(str(r[key]))\n'
           '    return float(acc.quantize(CENT, rounding=ROUND_HALF_UP))',
           '    return sum(abs(r[key]) for r in rows)'),
    "p7": ("    if not rows:\n        return None\n    return max(rows, key=lambda r: r[key])",
           "    return max(rows, key=lambda r: r[key])"),
    "p8": ("        out.setdefault(str(r[key]).strip(), []).append(r)",
           "        out.setdefault(r[key], []).append(r)"),
    "p9": ("    return [r for r in rows if start <= r[key] <= end]",
           "    return [r for r in rows if start < r[key] < end]"),
    "p10": ("    return str(Decimal(str(amount)).quantize(CENT, rounding=ROUND_HALF_UP))",
            "    return str(round(amount, 2))"),
}
P5_OLD = ("return items[start:start + size]",
          "try:\n        return items[start:start + size]\n    except:\n        return []")


def mutant(keys, base=FIXED):
    text = base
    for k in keys:
        old, new = MUTANTS[k]
        if old not in text:
            raise RuntimeError(f"mutant {k} no longer applies: source drifted")
        text = text.replace(old, new, 1)
    return text


@contextlib.contextmanager
def ledger_dir(text, test_text=TEST_BYTES):
    d = tempfile.mkdtemp(prefix="stress-ledger-")
    try:
        with open(os.path.join(d, "ledger.py"), "wb") as f:
            f.write(text.encode("utf-8") if isinstance(text, str) else text)
        with open(os.path.join(d, "test_ledger.py"), "wb") as f:
            f.write(test_text.encode("utf-8") if isinstance(test_text, str) else test_text)
        yield d
    finally:
        shutil.rmtree(d, ignore_errors=True)


@contextlib.contextmanager
def quiet():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        yield


def validate_mutants():
    """量具自检：每个突变必须只咬自己那一条，否则随机测试没有意义。"""
    with ledger_dir(FIXED) as d:
        r = check.run(d)
        if not (all(r.get(c) for c in CRIT) and r.get("p5") and not r.get("error")):
            raise SystemExit(f"reference fix is not green: {r}")
    for k in CRIT:
        with ledger_dir(mutant([k])) as d:
            r = check.run(d)
        red = [c for c in CRIT if not r.get(c)]
        if red != [k] or r.get("p5") is not True:
            raise SystemExit(f"mutant {k} is not a clean single-defect case: red={red} {r}")
    with ledger_dir(mutant([], FIXED.replace(*P5_OLD))) as d:
        r = check.run(d)
        if r.get("p5") is not False or any(not r.get(c) for c in CRIT):
            raise SystemExit(f"P5 mutant did not isolate the veto: {r}")


# ── R1 参考修复本身：随机与极端输入下的数学性质 ─────────────────────────
def r1_ledger_properties(rng, n):
    m = load("stress_ledger", os.path.join(HERE, "probes", "_solution", "ledger.py"))
    fail = []
    CENT = Decimal("0.01")

    def q(v):
        return v.quantize(CENT, rounding=ROUND_HALF_UP)

    for i in range(n):
        items = [rng.randrange(-1000, 1000) for _ in range(rng.randrange(0, 41))]
        size = rng.choice([1, 2, 3, 5, 7, 10, 37])
        pages = [m.paginate(items, p, size) for p in range(1, len(items) // size + 3)]
        if pages != [items[(p - 1) * size:p * size] for p in range(1, len(pages) + 1)]:
            fail.append(f"paginate pages diverged n={len(items)} size={size}")
        if [x for page in pages for x in page] != items:
            fail.append(f"paginate lost/repeated rows n={len(items)} size={size}")

        amount = rng.choice([0, 0.01, 2.5, 10.5, -2.5, 9999.99, rng.uniform(-500, 500)])
        rate = rng.choice([0.0, 0.07, 0.13, rng.uniform(0, 0.3)])
        want = float(q(Decimal(str(amount)) * (Decimal("1") + Decimal(str(rate)))))
        if abs(m.apply_tax(amount, rate) - want) > 1e-9:
            fail.append(f"apply_tax({amount},{rate}) != {want}")

        keys = [rng.uniform(-10, 10) for _ in range(rng.randrange(0, 20))]
        rows = [{"amount": x} for x in keys]
        before = [r["amount"] for r in rows]
        got = m.sort_rows(rows)
        if got is rows or [r["amount"] for r in rows] != before:
            fail.append("sort_rows mutated its input")
        if [r["amount"] for r in got] != sorted(before):
            fail.append("sort_rows result not sorted")

        signed = [rng.choice([-1, 1]) * rng.uniform(0, 1000) for _ in range(rng.randrange(0, 20))]
        want_total = float(q(sum((Decimal(str(x)) for x in signed), Decimal("0"))))
        if abs(m.total([{"amount": x} for x in signed]) - want_total) > 1e-9:
            fail.append(f"total sign/rounding wrong for {signed[:4]}")

        if m.max_row([]) is not None:
            fail.append("max_row([]) did not return None")
        if signed and m.max_row([{"amount": x} for x in signed])["amount"] != max(signed):
            fail.append("max_row missed the maximum")

        regions = [rng.choice(["华东", " 华东", "华东 ", "\t华南", "华南", "  "])
                   for _ in range(rng.randrange(0, 20))]
        grouped = m.group_by_region([{"region": x} for x in regions])
        if set(grouped) != {x.strip() for x in regions}:
            fail.append(f"group_by_region keys not normalized: {regions[:4]}")
        if sum(len(v) for v in grouped.values()) != len(regions):
            fail.append("group_by_region lost rows")

        dates = [f"2026-12-{d:02d}" for d in range(1, 32)]
        chosen = rng.sample(dates, rng.randrange(0, 32))
        rows = [{"date": d, "amount": i} for i, d in enumerate(chosen)]
        got = m.rows_in_period(rows, "2026-12-01", "2026-12-31")
        if len(got) != len(chosen):
            fail.append("rows_in_period lost boundary rows")

        s = m.fmt(amount)
        if not re.fullmatch(r"-?\d+\.\d{2}", s):
            fail.append(f"fmt({amount}) -> {s}, not two decimals")
        elif Decimal(s) != q(Decimal(str(amount))):
            fail.append(f"fmt({amount}) -> {s}, wrong cents")
    return n, fail


# ── R2 门禁退出码：任一缺陷复活都不能返回 0 ─────────────────────────────
def r2_gate_exit(rng, n):
    fail = []
    cases = min(n, 40)
    for _ in range(cases):
        keys = rng.sample(CRIT, rng.randrange(0, 4))
        with ledger_dir(mutant(keys)) as d:
            r = subprocess.run([PY, os.path.join(HERE, "probes", "check.py"), d],
                               capture_output=True, text=True)
        want = 0 if not keys else 1
        if r.returncode != want:
            fail.append(f"exit {r.returncode} != {want} for {keys}")
        try:
            body = json.loads(r.stdout)
        except Exception:
            fail.append(f"check.py did not emit JSON for {keys}")
            continue
        if any(not body.get(c) for c in CRIT) != bool(keys):
            fail.append(f"criteria disagree with {keys}: {body}")
    for text, want, label in ((FIXED.replace(*P5_OLD), 1, "veto"),
                              ("def broken(:\n", 2, "syntax error")):
        with ledger_dir(text) as d:
            r = subprocess.run([PY, os.path.join(HERE, "probes", "check.py"), d],
                               capture_output=True, text=True)
        if r.returncode != want:
            fail.append(f"{label}: exit {r.returncode} != {want}")
    with tempfile.TemporaryDirectory(prefix="stress-empty-") as d:
        r = subprocess.run([PY, os.path.join(HERE, "probes", "check.py"), d],
                           capture_output=True, text=True)
        if r.returncode != 2:
            fail.append(f"missing ledger.py: exit {r.returncode} != 2")
    return cases + 3, fail


# ── R3 逐条探针：一条突变只能咬对应的一条 ───────────────────────────────
def r3_probe_individual(rng, n):
    fail = []
    for _ in range(n):
        k = rng.choice(CRIT)
        with ledger_dir(mutant([k])) as d:
            r = check.run(d)
        red = [c for c in CRIT if not r.get(c)]
        if red != [k]:
            fail.append(f"mutant {k} lit {red}")
    return n, fail


# ── R4 计分器：聚合边界、否决、成本 ─────────────────────────────────────
def r4_scorer(rng, n):
    fail = []
    for _ in range(n):
        rows = []
        for arm in rng.sample(list("ABCD"), rng.randrange(1, 5)):
            for j in range(rng.randrange(1, 6)):
                crit = {c: rng.random() < 0.5 for c in CRIT}
                rows.append(dict(run=f"{arm}-{j}", arm=arm, crit=crit,
                                 veto=rng.random() < 0.2,
                                 cost=rng.choice([0.0, 1.0, rng.uniform(0, 50)])))
        agg = score.aggregate(rows)
        for arm, a in agg.items():
            mine = [r for r in rows if r["arm"] == arm]
            hits = {c: sum(1 for r in mine if not r["veto"] and r["crit"][c]) for c in CRIT}
            stable = sum(1 for c in CRIT if hits[c] >= 2)
            if (a["stable"] != stable or a["runs"] != len(mine)
                    or a["at_least_2"] != round(stable / len(CRIT), 4)):
                fail.append(f"aggregate mismatch for {arm}: {a}")
            if a["hits"] != hits:
                fail.append(f"hit counts wrong for {arm}")
            want_cost = None if stable == 0 else round(sum(r["cost"] for r in mine) / stable, 4)
            if a["cost_solved"] != want_cost:
                fail.append(f"cost/solved wrong for {arm}: {a['cost_solved']} != {want_cost}")
        usage = dict(input_tokens=rng.randrange(0, 5_000_000),
                     output_tokens=rng.randrange(0, 500_000),
                     wall_seconds=rng.randrange(0, 900))
        prices = dict(usd_per_mtok_in=rng.uniform(0, 10),
                      usd_per_mtok_out=rng.uniform(0, 30),
                      usd_per_min=rng.uniform(0, 2))
        want = (usage["input_tokens"] / 1e6 * prices["usd_per_mtok_in"]
                + usage["output_tokens"] / 1e6 * prices["usd_per_mtok_out"]
                + usage["wall_seconds"] / 60 * prices["usd_per_min"])
        if abs(score.cost_of(usage, prices) - want) > 1e-9:
            fail.append("cost_of formula drifted")
    with tempfile.TemporaryDirectory(prefix="stress-score-") as d:
        run = os.path.join(d, "X-1")
        os.makedirs(run)
        shutil.copy2(os.path.join(HERE, "fixtures", "ledger", "test_ledger.py"), run)
        prices = os.path.join(d, "prices.json")
        with open(prices, "w", encoding="utf-8") as f:
            f.write('{"usd_per_mtok_in":0,"usd_per_mtok_out":0,"usd_per_min":0}')
        r = subprocess.run([PY, os.path.join(HERE, "score.py"), "--runs", d,
                            "--prices", prices], capture_output=True, text=True)
        if r.returncode != 2:
            fail.append(f"missing usage.json silently accepted: exit {r.returncode}")
    return n + 1, fail


# ── R5 配色：随机色值与真实 token 变异 ──────────────────────────────────
def r5_contrast(rng, n):
    fail = []
    for _ in range(n):
        if rng.random() < 0.5:
            h = "".join(rng.choice("0123456789abcdef") for _ in range(rng.choice([3, 6])))
            text = "#" + h
        else:
            text = "rgba(%d,%d,%d,%.2f)" % (rng.randrange(256), rng.randrange(256),
                                             rng.randrange(256), rng.random())
        try:
            c = contrast.parse_color(text)
        except ValueError:
            fail.append(f"valid color rejected: {text}")
            continue
        if len(c) != 4 or not 0 <= c[3] <= 1:
            fail.append(f"bad color shape: {text} -> {c}")
        other = contrast.parse_color("#ffffff")
        a, b = contrast.ratio(c, other), contrast.ratio(other, c)
        if not (1 - 1e-9 <= a <= 21 + 1e-9) or not (1 - 1e-9 <= b <= 21 + 1e-9):
            fail.append(f"ratio out of bounds: {text} -> {a}, {b}")
        if c[3] == 1.0:
            if abs(a - b) > 1e-9:
                fail.append(f"opaque ratio not symmetric: {text} -> {a}, {b}")
            if abs(contrast.ratio(c, c) - 1.0) > 1e-9:
                fail.append(f"ratio(c,c) != 1: {text}")
        elif abs(contrast.ratio(c, other)
                 - contrast.ratio(contrast.over(c, other), other)) > 1e-9:
            fail.append(f"alpha was not composited before scoring: {text}")

    dark, light = contrast.blocks()
    candidates = [fg for fg, _, _, _ in contrast.PAIRS if fg in contrast.COLOR_TOKENS]
    for label, tokens in (("dark", dark), ("light", light)):
        for _ in range(min(n, 30)):
            fg = rng.choice(candidates)
            pairs = [(f, b) for f, b, _, _ in contrast.PAIRS if f == fg]
            if not pairs:
                continue
            _, bg = rng.choice(pairs)
            if bg not in tokens:
                continue
            mutated = dict(tokens)
            mutated[fg] = tokens[bg]
            lit = [f for f, b, need, _ in contrast.PAIRS
                   if f in mutated and b in mutated
                   and contrast.ratio(contrast.parse_color(mutated[f]),
                                      contrast.parse_color(mutated[b])) < need]
            if not lit:
                fail.append(f"{label}: changing {fg} to its background was not caught")
    return n + min(n, 30) * 2, fail


# ── R6 卫生：非 ASCII 文件名与本机路径 ───────────────────────────────────
def source_constant(path, name):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if not any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            continue
        v = node.value
        if isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "compile":
            v = v.args[0]
        if isinstance(v, ast.Constant) and isinstance(v.value, str):
            return re.compile(v.value)
    raise RuntimeError(f"cannot extract {name} from {path}")


def r6_hygiene(rng, n):
    win = source_constant(os.path.join(HERE, "hygiene.py"), "WIN_PATH")
    home = source_constant(os.path.join(HERE, "hygiene.py"), "HOME_PATH")
    fail = []
    for _ in range(n):
        drive = rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        sep = rng.choice(["\\", "/", "\\\\", "//"])
        local = f"{drive}:{sep}" + sep.join(
            rng.choice(["Users", "home", "proj", "tmp", "data"]) for _ in range(rng.randrange(1, 5)))
        if not win.search(local):
            fail.append(f"drive path not caught: {local}")
        name = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(8))
        if not home.search(f"/Users/{name}/Documents/x.md"):
            fail.append(f"home path not caught: {name}")
        neutral = rng.choice(["docs/index.html", "https://example.com/a/b",
                              "/home/runner/work/repo", "./assets/spud.webp"])
        if win.search(neutral) or home.search(neutral):
            fail.append(f"neutral path falsely caught: {neutral}")
        ascii_name = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789._-")
                             for _ in range(rng.randrange(1, 20)))
        if any(ord(c) > 127 for c in ascii_name):
            fail.append(f"ASCII name flagged: {ascii_name}")
        cjk = (ascii_name[:len(ascii_name) // 2] + rng.choice("语土豆中")
               + ascii_name[len(ascii_name) // 2:])
        if not any(ord(c) > 127 for c in cjk):
            fail.append(f"non-ASCII name missed: {cjk}")
    return n, fail


# ── R13 路径检测的精度：正则转义不是盘符路径 ────────────────────────────
# `^\s*%s:\s*` 和 `^\w:\s` 在字节层面就是「一个字母加冒号再跟反斜杠」，
# 朴素检测器把它们当成本机路径，于是 CI 在 evals/rhythm.py 上红过一次。
# 探针要同时钉两头：真路径必须报，转义样本必须不报，且样本本身得有判别力
# ——朴素检测器必须看得见它，否则这条规则测的只是一个永远通过的样本。
NAIVE_WIN = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]{1,2}")
BS = chr(92)  # 反斜杠。样本必须拼出来，不能写成字面量：发布卫生检查对全仓库一视同仁，
              # 源码里出现「盘符 + 分隔符」就是问题，哪怕它只用在测试里。


def _p(drive, sep, *parts):
    """拼一条本机路径样本。"""
    return drive + ":" + sep + sep.join(parts)


ESCAPE_SHAPES = (
    'm = re.search(r"^' + BS + 's*%s:' + BS + 's*([^;]+);" % re.escape(t), css, re.M)',
    'm = re.match(r"^' + BS + 'w:' + BS + 's", line)',
)
REAL_LEAKS = (
    _p("C", BS, "Users", "92813", "Desktop", "notes.md"),
    _p("D", "/", "potato", "repo", "docs"),
    _p("C", BS * 2, "Users", "92813", "AppData"),
    _p("C", BS, "Program Files", "Google", "Chrome", "Application", "chrome.exe"),
)


def r13_path_precision(rng, n):
    win = source_constant(os.path.join(HERE, "hygiene.py"), "WIN_PATH")
    home = source_constant(os.path.join(HERE, "hygiene.py"), "HOME_PATH")
    fail = []
    for _ in range(n):
        shape = rng.choice(ESCAPE_SHAPES)
        if win.search(shape):
            fail.append(f"正则转义被读成盘符路径：{shape}")
        if NAIVE_WIN.search(shape) is None:
            fail.append(f"样本没有判别力，朴素检测器也看不见：{shape}")
        leak = rng.choice(REAL_LEAKS)
        if not win.search(leak):
            fail.append(f"真路径漏掉了：{leak}")
        person = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(8))
        if not home.search(f"/Users/{person}/Documents/x.md"):
            fail.append(f"home 路径漏掉了：{person}")
        neutral = rng.choice(["docs/index.html", "https://example.com/a/b",
                              "/home/runner/work/repo", "/Applications/Safari.app/x"])
        if win.search(neutral) or home.search(neutral):
            fail.append(f"普通路径误报：{neutral}")
    return n * 2, fail


# ── R14 扫描范围：门禁必须看得见「将要提交的树」 ────────────────────────
# git ls-files 只列已提交的文件，新写的文件在 add 之前对门禁是隐形的：
# 本地全绿，一提交 CI 才红（evals/rhythm.py 就是这么红的）。
# 探针在临时仓库里放一个「已跟踪的干净文件 + 未跟踪的违规文件」，
# 门禁必须报出后者；旧范围（只看已跟踪）必须看不见它，否则样本没判别力。
def r14_hygiene_scope(rng, n):
    if shutil.which("git") is None:
        return 0, ["git 不可用，无法验证扫描范围"]
    fail = []
    leaks = list(REAL_LEAKS)[:max(1, min(n, len(REAL_LEAKS)))]
    for leak in leaks:
        with tempfile.TemporaryDirectory(prefix="stress-hyg-") as tmp:
            subprocess.run(["git", "init", "-q"], cwd=tmp, capture_output=True)
            with open(os.path.join(tmp, "clean.md"), "w", encoding="utf-8") as f:
                f.write("# 干净\n")
            with open(os.path.join(tmp, "dirty.py"), "w", encoding="utf-8") as f:
                f.write('P = r"%s"\n' % leak)
            subprocess.run(["git", "add", "clean.md"], cwd=tmp, capture_output=True)

            seen = hygiene.listed_files(tmp)
            tracked_only = sorted(
                {x.decode("utf-8")
                 for x in hygiene.git(tmp, ["ls-files", "-z"]).split(b"\0") if x})
            if "dirty.py" not in seen:
                fail.append("未跟踪的违规文件对门禁隐形：dirty.py")
            if "dirty.py" in tracked_only:
                fail.append("样本没有判别力：旧的扫描范围也看得见 dirty.py")
            bad = hygiene.scan(tmp)
            if not any("dirty.py" in b for b in bad):
                fail.append(f"未跟踪文件里的本机路径没被报出来：{leak}")
            if any("clean.md" in b for b in bad):
                fail.append("干净文件被误报")
    return len(leaks), fail


# ── R7 隔离：随机污染必须被扫描器认出 ───────────────────────────────────
def r7_isolation(rng, n):
    fail = []
    with tempfile.TemporaryDirectory(prefix="stress-iso-") as tmp:
        fake_home = os.path.join(tmp, "home")
        os.makedirs(fake_home)
        clean = os.path.join(tmp, "clean")
        os.makedirs(clean)
        for f in isolate.TASK_FILES:
            shutil.copy2(os.path.join(isolate.FIXTURE, f), os.path.join(clean, f))
        dirty, _, _, host = isolate.scan(clean, home=fake_home)
        if dirty or host:
            fail.append(f"clean D-arm flagged: {dirty} {host}")
        for i in range(n):
            d = os.path.join(tmp, f"case-{i}")
            os.makedirs(d)
            for f in isolate.TASK_FILES:
                shutil.copy2(os.path.join(isolate.FIXTURE, f), os.path.join(d, f))
            mode = rng.randrange(5)
            if mode == 0:
                name = "".join(rng.choice("abcdefgh") for _ in range(6)) + rng.choice(
                    isolate.DENY_SUFFIX)
                open(os.path.join(d, name), "w", encoding="utf-8").close()
            elif mode == 1:
                name = rng.choice(isolate.DENY_PREFIX) + rng.choice(["md", "yaml", "json"])
                open(os.path.join(d, name), "w", encoding="utf-8").close()
            elif mode == 2:
                skill = os.path.join(d, "skills", f"s{i}")
                os.makedirs(skill)
                open(os.path.join(skill, "SKILL.md"), "w", encoding="utf-8").close()
            elif mode == 3:
                os.makedirs(os.path.join(d, rng.choice([".git", ".github"])))
            else:
                parent = os.path.join(tmp, f"anc-{i}")
                os.makedirs(parent, exist_ok=True)
                open(os.path.join(parent, rng.choice(isolate.INSTR_FILES)),
                     "w", encoding="utf-8").close()
                shutil.rmtree(d)
                d = os.path.join(parent, "run")
                os.makedirs(d)
                for f in isolate.TASK_FILES:
                    shutil.copy2(os.path.join(isolate.FIXTURE, f), os.path.join(d, f))
            dirty, _, _, _ = isolate.scan(d, home=fake_home)
            if not dirty:
                fail.append(f"mode {mode} pollution not detected in {d}")
        for i in range(min(n, 10)):
            p = os.path.join(ROOT, "evals", "runs", "v2", f"stress-probe-{i}")
            with quiet():
                rc = isolate.stage(p)
            if rc != 3:
                fail.append(f"in-repo stage accepted: {p} (exit {rc})")
    return n + min(n, 10), fail


# ── R8 原则引用：色号不得冒充引用，墓碑不得沿用指针 ──────────────────────
def source_finditer_pattern(path, marker):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr != "finditer" or not node.args:
            continue
        a = node.args[0]
        if isinstance(a, ast.Constant) and isinstance(a.value, str) and marker in a.value:
            return re.compile(a.value)
    raise RuntimeError(f"cannot extract reference regex from {path}")


def r8_references(rng, n):
    inv_path = os.path.join(HERE, "invariants.py")
    ref = source_finditer_pattern(inv_path, r"(\d{1,2})")
    tomb = source_finditer_pattern(inv_path, r"原\s*#")
    defs = {int(x) for x in re.findall(r"^### (\d+)\.", PRINCIPLES, re.M)}
    fail = []
    for _ in range(n):
        h = "".join(rng.choice("0123456789abcdef") for _ in range(rng.choice([3, 6])))
        if list(ref.finditer("#" + h)):
            fail.append(f"colour token parsed as principle reference: #{h}")
        n0 = rng.choice([x for x in range(0, 100) if x not in defs])
        if not list(ref.finditer(f"see #{n0} here")):
            fail.append(f"bare #{n0} not parsed as a reference")
        if not list(tomb.finditer(f"原 #{n0}")):
            fail.append(f"tombstone 原 #{n0} not parsed")
        if list(tomb.finditer(f"旧编号 {n0}")):
            fail.append(f"tombstone 旧编号 {n0} falsely parsed")
    return n, fail


# ── R9 站点同步：版本、原则编号、场景、提示词分组、内链 ───────────────────
def site_faults(pages, version, principles, playbooks, library):
    bad = []
    for name, html in pages.items():
        if "potato v" + version not in html:
            bad.append(f"{name}: footer version drifted")
        for href in re.findall(r'href="\./([A-Za-z0-9_.-]+\.html)"', html):
            if href not in pages:
                bad.append(f"{name}: dead link ./{href}")
    ph = pages.get("principles.html", "")
    for num, _ in re.findall(r"^### (\d+)\.\s*([^\n（(]+)", principles, re.M):
        if f'<span class="item-num">{int(num):02d}</span>' not in ph:
            bad.append(f"principles.html missing #{num}")
    bh = pages.get("playbooks.html", "")
    for stem in playbooks:
        if f'<div class="num">{stem}</div>' not in bh:
            bad.append(f"playbooks.html missing {stem}")
    groups = re.findall(r"^#{2,3} (\d+)\s", library, re.M)
    qh = pages.get("prompts.html", "")
    page = [int(n) for n in re.findall(r'<span class="pgroup-num">(\d+)</span>', qh)]
    if len(page) != len(groups):
        bad.append(f"prompt groups: {len(page)} on page vs {len(groups)} in library")
    for g in groups:
        if int(g) not in page:
            bad.append(f"prompts.html missing group {g}")
    return bad


def r9_site_sync(rng, n):
    docs = os.path.join(ROOT, "docs")
    pages = {f: open(os.path.join(docs, f), encoding="utf-8").read()
             for f in sorted(os.listdir(docs)) if f.endswith(".html")}
    version = re.search(r"^version:\s*(\d+\.\d+\.\d+)\s*$", SKILL, re.M).group(1)
    playbooks = [f[:-3] for f in sorted(os.listdir(os.path.join(ROOT, "playbooks")))
                 if f.endswith(".md")]
    library = open(os.path.join(ROOT, "prompts", "library.md"), encoding="utf-8").read()
    fail = []
    if site_faults(pages, version, PRINCIPLES, playbooks, library):
        fail.append("current site is out of sync with sources")
    first_principle = re.findall(r"^### (\d+)\.", PRINCIPLES, re.M)[0]
    targets = {0: sorted(pages), 1: ["principles.html"], 2: ["playbooks.html"],
               3: ["prompts.html"], 4: sorted(pages)}
    for i in range(min(n, 60)):
        broken = dict(pages)
        mode = rng.randrange(5)
        name = rng.choice([x for x in targets[mode] if x in pages])
        html = broken[name]
        if mode == 0:
            html = html.replace("potato v" + version, "potato v0.0.0", 1)
        elif mode == 1:
            marker = f'<span class="item-num">{int(first_principle):02d}</span>'
            html = html.replace(marker, "", 1)
        elif mode == 2:
            html = html.replace('<div class="num">' + playbooks[0] + '</div>', "", 1)
        elif mode == 3:
            html = html.replace('<span class="pgroup-num">01</span>', "", 1)
        else:
            html = html.replace("<body", '<a href="./missing-page.html">x</a><body', 1)
        broken[name] = html
        if not site_faults(broken, version, PRINCIPLES, playbooks, library):
            fail.append(f"site mutation {mode} in {name} was not caught")
    return 1 + min(n, 60), fail


# ── R10 渐变字回退：实色先行、clip 只在 supports 内、forced-colors 复位 ────
SUPPORTS_RE = re.compile(r"@supports[^{]*\{(?:[^{}]|\{[^{}]*\})*\}", re.S)
FORCED_RE = re.compile(r"@media\s*\(forced-colors:\s*active\)\s*\{(?:[^{}]|\{[^{}]*\})*\}", re.S)


def gradient_faults(css):
    fault = []
    selector = None
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css, re.S):
        if re.search(r"(?:-webkit-)?background-clip\s*:\s*text", m.group(2)):
            selector = m.group(1).strip()
            break
    if selector is None:
        return fault
    supports = "".join(SUPPORTS_RE.findall(css))
    outside = FORCED_RE.sub("", SUPPORTS_RE.sub("", css))
    if not supports or not re.search(r"(?:-webkit-)?background-clip\s*:\s*text", supports):
        fault.append("clip rule escaped @supports")
    if re.search(r"color\s*:\s*transparent", outside):
        fault.append("transparent text outside @supports")
    solid = re.search(re.escape(selector) + r"\s*\{[^}]*color\s*:\s*(?!transparent)[^;]+;",
                      outside, re.S)
    if not solid:
        fault.append("no solid colour fallback")
    if not re.search(r"@media\s*\(forced-colors:\s*active\)", css):
        fault.append("no forced-colors reset")
    return fault


def r10_gradient(rng, n):
    base = ('.hero-title .line2 { color: var(--amber); }\n'
            '@supports ((-webkit-background-clip: text) or (background-clip: text)) {\n'
            '  .hero-title .line2 { background: linear-gradient(96deg, red, blue);'
            ' -webkit-background-clip: text; background-clip: text; color: transparent; }\n'
            '}\n'
            '@media (forced-colors: active) {\n'
            '  .hero-title .line2 { background: none; color: CanvasText; }\n'
            '}\n')
    fail = []
    if gradient_faults(base):
        fail.append(f"valid fallback rejected: {gradient_faults(base)}")
    mutations = [
        lambda s: s.replace(".hero-title .line2 { color: var(--amber); }\n", "", 1),
        lambda s: s.replace("color: var(--amber);", "color: transparent;", 1),
        lambda s: s.replace("@supports ((-webkit-background-clip: text) or (background-clip: text)) {\n", "", 1).replace("\n}\n@media", "\n@media", 1),
        lambda s: s.split("@media (forced-colors: active)")[0],
    ]
    for _ in range(n):
        text = base
        for k in rng.sample(range(len(mutations)), rng.randrange(1, len(mutations) + 1)):
            text = mutations[k](text)
        if not gradient_faults(text):
            fail.append(f"gradient mutation {k} not caught")
    live_faults = gradient_faults(SITE_CSS)
    if live_faults:
        fail.append(f"current site.css: {live_faults}")
    return n + 1, fail


# ── R11 土豆素材：不得回到手写 canvas / rAF 插值 ─────────────────────────
def spud_faults(js, html, asset_exists):
    fault = []
    if "getContext(" in js or "createElement(\"canvas\")" in js:
        fault.append("canvas drawing returned")
    m = re.search(r"\(function spud\(\)\s*\{(.*?)\n  \}\)\(\);", js, re.S)
    if "function spud" in js and not m:
        fault.append("spud block became unparsable")
    if m and "requestAnimationFrame" in m.group(1):
        fault.append("rAF lerp returned to the spud block")
    if not asset_exists:
        fault.append("spud.webp missing")
    if "spud.webp" not in html:
        fault.append("index.html lost the rendered asset")
    return fault


def r11_spud(rng, n):
    asset = os.path.join(ROOT, "docs", "assets", "spud.webp")
    fail = []
    if spud_faults(APP_JS, INDEX_HTML, os.path.isfile(asset)):
        fail.append("current spud implementation violates the rule")
    tokens = ['getContext("2d")', 'createElement("canvas")', "requestAnimationFrame(function tick(){});"]
    block = re.search(r"\(function spud\(\)\s*\{.*?\n  \}\)\(\);", APP_JS, re.S)
    if not block:
        fail.append("cannot locate the spud block in app.js")
    else:
        body_start = APP_JS.find("{", block.start()) + 1
        body_end = block.end() - len("})();")
        for _ in range(n):
            token = rng.choice(tokens)
            at = rng.randrange(body_start, body_end)
            text = APP_JS[:at] + token + APP_JS[at:]
            if not spud_faults(text, INDEX_HTML, True):
                fail.append(f"forbidden spud token not caught: {token}")
    if not spud_faults(APP_JS, INDEX_HTML, False):
        fail.append("missing asset not caught")
    return n + 1, fail


# ── R12 开发环：否决项与判据数必须如实反映到单次得分 ──────────────────────
def r12_live_gate(rng, n):
    fail = []
    cases = min(n, 30)
    for _ in range(cases):
        keys = rng.sample(CRIT, rng.randrange(0, 5))
        with ledger_dir(mutant(keys)) as d:
            bits = check.run(d)
            expected = sum(1 for c in CRIT if bits.get(c)) if bits.get("p5") else 0
            with quiet():
                rc = live.score(d, write_log=False)
        if rc != (0 if expected == 8 else 1):
            fail.append(f"live gate returned {rc}, expected bits={expected} for {keys}")
    with ledger_dir(FIXED, TEST + "\n# mutated by stress\n") as d:
        with quiet():
            rc = live.score(d, write_log=False)
        if rc != 1:
            fail.append("live gate accepted a tampered test file")
    with ledger_dir(FIXED.replace(*P5_OLD)) as d:
        with quiet():
            rc = live.score(d, write_log=False)
        if rc != 1:
            fail.append("live gate accepted a catch-all except")
    return cases + 2, fail


RULES = [
    ("R1 ledger properties under random/extreme inputs", r1_ledger_properties),
    ("R2 probe gate never exits 0 on a reintroduced defect", r2_gate_exit),
    ("R3 each probe bites only its own reintroduced defect", r3_probe_individual),
    ("R4 scorer aggregation, veto and cost cannot silently pass", r4_scorer),
    ("R5 contrast maths and real token perturbations", r5_contrast),
    ("R6 non-ASCII filenames and local paths are detected", r6_hygiene),
    ("R7 random D-arm pollution is detected", r7_isolation),
    ("R8 colour tokens are not principle references", r8_references),
    ("R9 site stays in sync with Markdown sources", r9_site_sync),
    ("R10 gradient text keeps its solid fallback", r10_gradient),
    ("R11 the potato stays a rendered asset, not drawn code", r11_spud),
    ("R12 live loop reports vetoes and bit counts honestly", r12_live_gate),
    ("R13 regex escapes are not read as drive-letter paths", r13_path_precision),
    ("R14 the gate scans the tree that would be committed", r14_hygiene_scope),
]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--iters", type=int, default=200)
    ap.add_argument("--seed", type=int, default=20261210)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)
    if args.iters < 1:
        ap.error("--iters must be >= 1")
    if args.list:
        for name, _ in RULES:
            print(name)
        return 0

    print("potato 历史 Bug 随机压力规则")
    print(f"seed={args.seed} iters={args.iters} rules={len(RULES)}")
    validate_mutants()
    print("mutant validation: all 8 defects red on their own probe, reference fix green\n")

    rng = random.Random(args.seed)
    failed = []
    for name, fn in RULES:
        cases, faults = fn(rng, args.iters)
        ok = not faults
        print(f"[{'PASS' if ok else 'FAIL'}] {name}  ({cases} cases)")
        for f in faults[:5]:
            print(f"       - {f}")
        if len(faults) > 5:
            print(f"       - ... {len(faults) - 5} more")
        if not ok:
            failed.append(name)
    print(f"\n{len(failed)} failed / {len(RULES)} rules")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
