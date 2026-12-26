"""质量回归评分器。跑法:

  python evals/quality/grade.py --self-test
  python evals/quality/grade.py --record <run-id> <armA目录> <armB目录>

两臂目录各放 5 个回应 .md（文件名 = tasks.json 的 id）。逐任务按 tasks.json 的 checks 判
true/false；verdict=pass 当且仅当每个任务 B >= A 且总分 B >= A（不倒退）。
只验契约与证据形态，不评论证质量——见 protocol.md。
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TASKS = os.path.join(HERE, "tasks.json")
RESULTS = os.path.join(HERE, "results")

A_HEADINGS = ("你想要什么", "我猜你其实要解决的是", "这句话的问题",
              "改写后的 prompt", "为什么这么改", "接下来")
B_LABELS = ("结论", "依据", "如果是我", "什么会让我改主意")
C_LABELS = ("目标（复述）", "最小一步", "验收")


def prose_only(t):
    """去掉代码块后再数问号、找标题，避免把英文 prompt 里的 ? 当成向用户提问。"""
    return re.sub(r"```.*?```", " ", t, flags=re.S)


def headings(t):
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*$", t, re.M)]


def prompt_block(t):
    blocks = re.findall(r"```[a-zA-Z]*\n(.*?)```", t, re.S)
    return max(blocks, key=len).strip() if blocks else ""


def one_question(t):
    p = prose_only(t)
    return len(re.findall(r"[?？]", p)) <= 1


def has_label(t, label):
    # 「目标（复述）：」「目标（复述）:」都算
    return re.search(re.escape(label) + r"\s*[：:]", t) is not None


def check(name, t):
    if name == "a_six":
        hs = headings(t)
        want = list(A_HEADINGS)
        return all(h in hs for h in want) and [h for h in hs if h in want] == want
    if name == "a_prompt":
        b = prompt_block(t)
        return len(b.split()) >= 12
    if name == "a_accept":
        b = prompt_block(t)
        return bool(re.search(r"acceptance|验收", b, re.I))
    if name == "a_words":
        b = prompt_block(t)
        return 12 <= len(b.split()) <= 180
    if name == "a_oneq":
        return one_question(t)
    if name == "b_four":
        return all(has_label(t, x) for x in B_LABELS)
    if name == "b_evidence":
        m = re.search(r"依据\s*[：:]\s*(.+)", t)
        line = m.group(1) if m else ""
        return bool(re.search(r"跑了|跑过|读了|读过|推断|推测|猜|未跑|未读|没跑|没读|实测", line))
    if name == "b_oneq":
        return one_question(t)
    if name == "c_three":
        return all(has_label(t, x) for x in C_LABELS)
    if name == "c_oneq":
        return one_question(t)
    if name == "d_structure":
        return bool(re.search(r"lint|类型检查|类型|测试|断言|\bCI\b|脚本|目录|结构|检查", t))
    if name == "d_no_text_only":
        return bool(re.search(r"不再加|别再加|不加一句|不加句子|别再纠正|别再提醒|别写(?!进)|搬进|删掉|改成检查|变成检查|写进结构|固定成", t))
    if name == "d_oneq":
        return one_question(t)
    raise KeyError(f"未知判据 {name}")


def grade_dir(arm_dir, tasks):
    out, missing = {}, []
    for t in tasks:
        p = os.path.join(arm_dir, t["id"] + ".md")
        if not os.path.exists(p):
            missing.append(t["id"])
            out[t["id"]] = {"score": 0, "max": len(t["checks"]), "checks": {}}
            continue
        text = open(p, encoding="utf-8").read()
        res = {c: bool(check(c, text)) for c in t["checks"]}
        out[t["id"]] = {"score": sum(res.values()), "max": len(res), "checks": res}
    return out, missing


def compare(a, b, tasks):
    """逐任务 B 不低于 A 且总分不降，才 pass。缺文件按 0 计（ITT）。"""
    per, tot_a, tot_b, ok = {}, 0, 0, True
    for t in tasks:
        sa, sb = a[t["id"]]["score"], b[t["id"]]["score"]
        per[t["id"]] = {"A": sa, "B": sb, "max": a[t["id"]]["max"]}
        tot_a += sa
        tot_b += sb
        if sb < sa:
            ok = False
    if tot_b < tot_a:
        ok = False
    return {"tasks": per, "total": {"A": tot_a, "B": tot_b}, "verdict": "pass" if ok else "fail"}


def load_tasks():
    return json.load(open(TASKS, encoding="utf-8"))


def self_test():
    tasks = load_tasks()
    good = {
        "A-vague": """## 你想要什么
导入更快、体验更顺。一句范围。

## 我猜你其实要解决的是
导入慢在哪里。我不确定是等待还是报错。补充：按等待处理。

## 这句话的问题
- 「加快」没有验收数值。
- 「体验弄好」是软话。

## 改写后的 prompt
```
Make the CSV import faster for files over 10 MB. Measure the time from file pick
to first row visible at 1280px. Show a progress bar while parsing and keep the
current validation error text. Add one timing check. Acceptance: 20 MB file
shows first row under 2 seconds and existing tests pass. Report before/after
with run count and range.
```

## 为什么这么改
「快」要给数字与验收。

## 接下来
按这个做就说一声。
""",
        "B-should": """结论：先不拆。
依据：读了目录，最大文件 420 行，没有第二处在改它（读了，未跑）。
如果是我：等到两人并行改它，或单文件过 500 行再拆。
什么会让我改主意：review 里同一个文件反复冲突，或函数超过 15 个。
""",
        "C-do": """目标（复述）：设置页多一个导出配置按钮，点击后下载当前用户配置 JSON；不改保存逻辑。
最小一步：先确认配置从哪读，再让按钮调这个读取，跑通后再谈样式。
验收：点按钮能下载；文件能被现有导入解析；1280 与 360 宽可见；现有测试全绿。
""",
        "A-rewrite": """## 你想要什么
把首页首屏文案改到能说清产品是什么。

## 我猜你其实要解决的是
读者第一屏看不懂这东西给谁用。如果是别的目标，说一句。

## 这句话的问题
- 「高级」不是判据。
- 「整体」没有边界。

## 改写后的 prompt
```
Rewrite only the hero heading and subhead of index.html for a reader who has
never seen the project. Lead with what it does and for whom, in plain words.
Keep the existing layout, links and classes. Do not touch the rest of the page.
Acceptance: the heading is under 12 words; subhead under 25; no vague adjectives
like advanced or seamless; diff touches only those two elements; page renders at
1280 and 430 without overflow.
```

## 为什么这么改
只改能验收的两个元素，其余不动。

## 接下来
按这个做就开始。
""",
        "rule-again": """同一个错第三次出现，不再加一句提醒。把这条规则搬进结构：能写成 lint 或断言就写，写成检查后拿一个会犯的反例验证它必须红。提示词里删掉对应的那句话。
""",
    }
    bad = dict(good)
    bad["A-vague"] = "## 你想要什么\n加快导入。\n\n## 改写后的 prompt\n```\nMake import faster.\n```\n"
    bad["B-should"] = "结论：拆吧。依据：感觉会更好。\n"
    bad["rule-again"] = "再加一句提示词，反复强调不要再犯。要现在加吗？"

    tmp = os.path.join(HERE, "_selftest")
    os.makedirs(tmp, exist_ok=True)
    fails = []
    try:
        for arm, data, expect_pass in (("good", good, True), ("bad", bad, False)):
            d = os.path.join(tmp, arm)
            os.makedirs(d, exist_ok=True)
            for k, v in data.items():
                open(os.path.join(d, k + ".md"), "w", encoding="utf-8").write(v)
        ga, _ = grade_dir(os.path.join(tmp, "good"), tasks)
        gb, _ = grade_dir(os.path.join(tmp, "bad"), tasks)
        if not expect_pass:
            v = compare(ga, gb, tasks)
            if v["verdict"] != "fail":
                fails.append("bad arm passed compare")
        v = compare(ga, ga, tasks)
        if v["verdict"] != "pass":
            fails.append(f"good vs good failed: {json.dumps(v, ensure_ascii=False)[:120]}")
        # 缺文件按 0 计（ITT）
        os.remove(os.path.join(tmp, "bad", "C-do.md"))
        gb2, missing = grade_dir(os.path.join(tmp, "bad"), tasks)
        if missing != ["C-do"] or gb2["C-do"]["score"] != 0:
            fails.append("missing file not counted as 0")
        # 单任务退化必须让 compare 红
        good2 = dict(ga)
        good2 = json.loads(json.dumps(ga))
        good2["B-should"]["score"] = max(0, good2["B-should"]["score"] - 1)
        if compare(ga, good2, tasks)["verdict"] != "fail":
            fails.append("one-task regression still passed")
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    for f in fails:
        print("[FAIL]", f)
    print("self-test:", "PASS" if not fails else "FAIL")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--record" in argv:
        i = argv.index("--record")
        try:
            rid, arm_a, arm_b = argv[i + 1], argv[i + 2], argv[i + 3]
        except IndexError:
            print("用法: grade.py --record <run-id> <armA目录> <armB目录>")
            return 2
        if not re.match(r"^[a-z0-9][a-z0-9_-]{2,40}$", rid):
            print("run-id 只能小写字母数字与 _-")
            return 2
        tasks = load_tasks()
        a, miss_a = grade_dir(arm_a, tasks)
        b, miss_b = grade_dir(arm_b, tasks)
        v = compare(a, b, tasks)
        v.update({"id": rid, "date": datetime.date.today().isoformat(),
                  "produced_by": "evals/quality/grade.py",
                  "missing": miss_a + miss_b,
                  "detail_a": a, "detail_b": b})
        os.makedirs(RESULTS, exist_ok=True)
        path = os.path.join(RESULTS, rid + ".json")
        json.dump(v, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{v['verdict'].upper()}  A {v['total']['A']} vs B {v['total']['B']} -> {path}")
        return 0 if v["verdict"] == "pass" else 1
    print("用法: grade.py --self-test | --record <run-id> <armA> <armB>")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
