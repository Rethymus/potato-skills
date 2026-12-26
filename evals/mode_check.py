"""`/potato` 模式回应契约检查器。跑法:

  python evals/mode_check.py --self-test
  python evals/mode_check.py sessions/2026-12-26-a.md [...]   # 每条 0/1，全过退出 0

I9 只锁 POTATO-MODE.md 这份说明书本身；真实会话里的回应是不是守约，原来没有任何检查。
这个脚本读一份回应，判它是哪种回声（A / B / C）并逐项验契约：

  A 六节（顺序固定）+ 英文 prompt 12–180 词且含 Acceptance/验收 + 整段 ≤1 个问号
    + 「这句话的问题」1–3 条 · 「为什么这么改」1–3 条
  B 四行标签（结论 / 依据 / 如果是我 / 什么会让我改主意）+ 依据带证据级别 + ≤1 问号
  C 三行（目标（复述）/ 最小一步 / 验收）+ ≤1 问号

只判契约与结构，不判论证质量——质量靠盲评，见 evals/quality/protocol.md。
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "mode", "fixtures")
A_HEADS = ("你想要什么", "我猜你其实要解决的是", "这句话的问题",
           "改写后的 prompt", "为什么这么改", "接下来")
B_LABELS = ("结论", "依据", "如果是我", "什么会让我改主意")
C_LABELS = ("目标（复述）", "最小一步", "验收")


def prose_only(t):
    return re.sub(r"```.*?```", " ", t, flags=re.S)


def headings(t):
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*$", t, re.M)]


def prompt_block(t):
    blocks = re.findall(r"```[a-zA-Z]*\n(.*?)```", t, re.S)
    return max(blocks, key=len).strip() if blocks else ""


def label_pair(t, label):
    """标签行正文（支持「标签：」「标签:」与 `**标签**：`、`- 标签：`）。"""
    pat = re.compile(r"^[\s\-*]*(?:\\*\\*)?" + re.escape(label) + r"(?:\\*\\*)?\s*[：:]\s*(.+)$", re.M)
    m = pat.search(t)
    return m.group(1).strip() if m else None


def bullets_under(t, head):
    m = re.search(r"^##\s+" + re.escape(head) + r"\s*\n(.*?)(?=^##\s|\Z)", t, re.S | re.M)
    if not m:
        return None
    body = m.group(1)
    return len(re.findall(r"^\s*[-*]\s+\S", body, re.M))


def n_questions(t):
    return len(re.findall(r"[?？]", prose_only(t)))


def detect(t):
    hs = headings(t)
    if any(h in hs for h in A_HEADS):
        return "A"
    if any(label_pair(t, x) for x in B_LABELS):
        return "B"
    if any(label_pair(t, x) for x in C_LABELS):
        return "C"
    return "?"


def check_a(t):
    fail = []
    hs = headings(t)
    got = [h for h in hs if h in A_HEADS]
    if got != list(A_HEADS):
        fail.append(f"a_sections: 六节不全或顺序不对，实际 {got}")
    block = prompt_block(t)
    words = len(block.split())
    if not block:
        fail.append("a_prompt: 没有代码块")
    elif not (12 <= words <= 180):
        fail.append(f"a_words: 英文 prompt {words} 词，不在 12–180")
    if not re.search(r"acceptance|验收", block, re.I):
        fail.append("a_accept: prompt 里没有 Acceptance/验收")
    q = n_questions(t)
    if q > 1:
        fail.append(f"a_oneq: 整段有 {q} 个问号，超过 1")
    for head, lo, hi in (("这句话的问题", 1, 3), ("为什么这么改", 1, 3)):
        n = bullets_under(t, head)
        if n is None:
            fail.append(f"a_bullets: 找不到「{head}」段")
        elif not (lo <= n <= hi):
            fail.append(f"a_bullets: 「{head}」有 {n} 条，要 {lo}–{hi} 条")
    return fail


def check_b(t):
    fail = []
    for lab in B_LABELS:
        if label_pair(t, lab) is None:
            fail.append(f"b_four: 缺标签「{lab}：」")
    ev = label_pair(t, "依据") or ""
    if ev and not re.search(r"跑过|跑了|读过|读了|推断|推测|猜|未跑|未读|没跑|没读|实测", ev):
        fail.append("b_evidence: 「依据」没标证据级别（跑了/读了/猜的）")
    q = n_questions(t)
    if q > 1:
        fail.append(f"b_oneq: 有 {q} 个问号，超过 1")
    return fail


def check_c(t):
    fail = []
    for lab in C_LABELS:
        if label_pair(t, lab) is None:
            fail.append(f"c_three: 缺行「{lab}：」")
    q = n_questions(t)
    if q > 1:
        fail.append(f"c_oneq: 有 {q} 个问号，超过 1")
    return fail


def check_text(t):
    kind = detect(t)
    if kind == "A":
        return "A", check_a(t)
    if kind == "B":
        return "B", check_b(t)
    if kind == "C":
        return "C", check_c(t)
    return "?", ["unknown_echo: 认不出是 A/B/C 哪种回声"]


def self_test():
    cases = {
        "good-a.md": ("A", []),
        "good-b.md": ("B", []),
        "good-c.md": ("C", []),
        "bad-a-two-questions.md": ("A", ["a_oneq"]),
        "bad-b-two-labels.md": ("B", ["b_four"]),
        "bad-c-no-acceptance.md": ("C", ["c_three"]),
    }
    fails = []
    for name, (want_kind, want_fail_prefix) in cases.items():
        p = os.path.join(FIX, name)
        kind, bad = check_text(open(p, encoding="utf-8").read())
        if kind != want_kind:
            fails.append(f"{name}: kind {kind} != {want_kind}")
        if want_fail_prefix == [] and bad:
            fails.append(f"{name}: 期望通过，却报 {bad}")
        elif want_fail_prefix:
            for pref in want_fail_prefix:
                if not any(b.startswith(pref) for b in bad):
                    fails.append(f"{name}: 期望报 {pref}，实际 {bad}")
    for f in fails:
        print("[FAIL]", f)
    print("mode_check self-test:", "PASS" if not fails else "FAIL",
          f"({len(cases)} fixtures)")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    paths = [a for a in argv if not a.startswith("-")]
    if not paths:
        print("用法: mode_check.py --self-test | <回应.md> [...]")
        return 2
    if not paths:
        paths = sorted(glob.glob("sessions/*.md"))
    rc = 0
    for p in paths:
        kind, bad = check_text(open(p, encoding="utf-8").read())
        if bad:
            rc = 1
            print(f"FAIL {kind} {p}")
            for b in bad:
                print(f"  - {b}")
        else:
            print(f"PASS {kind} {p}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
