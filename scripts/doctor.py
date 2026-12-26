"""安装体检：这台机器上，potato 这个技能在各家 harness 里到底装没装、装的是不是同一份。

跑法:
  python scripts/doctor.py            # 体检本机
  python scripts/doctor.py --home DIR # 体检另一个用户目录（自检用）
  python scripts/doctor.py --self-test

只读，不改任何文件。输出每家的状态：
  linked   该目录里的 potato 指向本仓库同一份（符号链接/联接）
  copy     是独立拷贝（会与源分叉，建议换链接）
  other    指向别处（可能是旧版本）
  missing  没装
另外检查当前工作区里有没有项目级 potato：用户级 + 项目级同时存在时，WorkBuddy 等宿主会列出两个同名技能。
"""
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 各家用户级技能目录（~/.<dir>/skills）
HARNESS = [
    ("WorkBuddy", os.path.join(".workbuddy", "skills")),
    ("Claude Code", os.path.join(".claude", "skills")),
    ("Codex", os.path.join(".codex", "skills")),
    ("Cursor", os.path.join(".cursor", "skills")),
    ("dsh", os.path.join(".dsh", "skills")),
    ("OpenClaw", os.path.join(".openclaw", "skills")),
    ("Hermes", os.path.join(".hermes", "skills")),
]
CANONICAL = os.path.join(".agents", "skills", "potato")


def skill_ok(path):
    p = os.path.join(path, "SKILL.md")
    if not os.path.isfile(p):
        return False
    try:
        head = open(p, encoding="utf-8").read(600)
    except OSError:
        return False
    return re.search(r"^name:\s*potato\s*$", head, re.M) is not None


def real(p):
    try:
        return os.path.normcase(os.path.realpath(p))
    except OSError:
        return os.path.normcase(os.path.abspath(p))


def is_link_like(p):
    """Windows 的 junction 在 Python 里 os.path.islink 可能是 False，os.readlink 却能读；
    symlink 与 junction 都算链接。"""
    try:
        os.readlink(p)
        return True
    except OSError:
        return False


def link_target(p):
    try:
        return os.readlink(p)
    except OSError:
        return ""


def classify(link_path, root):
    if not os.path.exists(link_path):
        if os.path.islink(link_path) or is_link_like(link_path):
            return "other", "broken link -> " + (link_target(link_path) or "?")
        return "missing", ""
    if not os.path.isdir(link_path):
        return "other", "not a directory"
    target = real(link_path)
    if target == real(root):
        if is_link_like(link_path):
            return "linked", ""
        return "copy", ""
    if is_link_like(link_path):
        return "linked-other", "-> " + os.path.realpath(link_path)
    return "other", real(link_path)


def check(home, root, cwd=None):
    rows = []
    for name, rel in HARNESS:
        base = os.path.join(home, rel)
        p = os.path.join(base, "potato")
        st, note = classify(p, root)
        if st == "linked":
            st = "linked"
        elif st == "missing" and not os.path.isdir(base):
            st = "missing"
        elif st == "copy" and not skill_ok(p):
            st, note = "other", "no valid SKILL.md"
        rows.append((name, p, st, note))
    # 标准位置
    cp = os.path.join(home, CANONICAL)
    crel = "missing"
    if os.path.isdir(cp):
        crel = "ok" if skill_ok(cp) else "bad"
    extra = []
    if cwd:
        for base in (".workbuddy/skills", ".claude/skills", ".agents/skills", ".cursor/skills", ".dsh/skills"):
            p = os.path.join(cwd, base, "potato")
            if os.path.exists(p) or os.path.islink(p):
                extra.append(p)
    return rows, (cp, crel), extra


def report(rows, canonical, extra, root):
    print("potato 安装体检 —— 只读\n")
    print(f"这份代码: {root}")
    cp, crel = canonical
    mark = {"ok": "ok", "bad": "SKILL.md 不合法", "missing": "未装在标准位置"}
    print(f"标准位置: {cp}  [{mark[crel]}]")
    print()
    print(f"{'工具':<12}{'用户级目录':<44}状态")
    counts = {}
    for name, p, st, note in rows:
        counts[st] = counts.get(st, 0) + 1
        tail = {"linked": "linked（与这份代码同一份）", "copy": "copy（独立拷贝，会分叉）",
                "other": "other（别处或不合法）", "linked-other": "linked-other（链到另一份）",
                "missing": "missing"}.get(st, st)
        print(f"{name:<12}{p:<44}{tail} {note}".rstrip())
    print()
    if extra:
        print("当前工作区的项目级副本（用户级也在时会重名）：")
        for p in extra:
            print("  -", p)
    else:
        print("当前工作区没有项目级 potato。")
    bad = [r for r in rows if r[2] in ("other", "linked-other", "copy")] + ([] if crel in ("ok", "missing") else ["canonical"])
    print()
    print("结论:", "OK" if not bad else "需要处理（见上）")
    return 1 if bad else 0


def self_test():
    base = tempfile.mkdtemp(prefix="doctor-")
    fails = []
    try:
        home = os.path.join(base, "home"); root = os.path.join(base, "root")
        os.makedirs(os.path.join(root))
        os.makedirs(os.path.join(home, CANONICAL))
        for d in (root, os.path.join(home, CANONICAL)):
            open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8").write("---\nname: potato\n---\n")
        # WorkBuddy 指到 root 的目录联接（Windows 用 copytree 模拟会判 copy，用 junction 需要权限；直接造 missing 与 copy 两个分支）
        wb = os.path.join(home, ".workbuddy", "skills", "potato")
        os.makedirs(wb)
        open(os.path.join(wb, "SKILL.md"), "w", encoding="utf-8").write("---\nname: potato\n---\n")
        rows, canon, extra = check(home, root)
        st = dict((n, s) for n, _, s, _ in rows)
        if st["WorkBuddy"] != "other":
            fails.append(f"copy in other path should be 'other', got {st['WorkBuddy']}")
        if st["Claude Code"] != "missing":
            fails.append(f"absent should be missing, got {st['Claude Code']}")
        if canon[1] != "ok":
            fails.append("canonical not ok")
        # 坏 frontmatter
        os.makedirs(os.path.join(home, ".claude", "skills", "potato"))
        open(os.path.join(home, ".claude", "skills", "potato", "SKILL.md"), "w").write("---\nname: x\n---\n")
        rows2, _, _ = check(home, root)
        st2 = dict((n, s) for n, _, s, _ in rows2)
        if st2["Claude Code"] != "other":
            fails.append("bad frontmatter should be other")
        # 工作区项目级
        ws = os.path.join(base, "ws"); os.makedirs(os.path.join(ws, ".workbuddy", "skills", "potato"))
        _, _, extra2 = check(home, root, cwd=ws)
        if len(extra2) != 1:
            fails.append("project-level not detected")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    for f in fails:
        print("[FAIL]", f)
    print("doctor self-test:", "PASS" if not fails else "FAIL")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    home = os.path.expanduser("~")
    if "--home" in argv:
        i = argv.index("--home")
        home = os.path.abspath(argv[i + 1])
    rows, canon, extra = check(home, ROOT, cwd=os.getcwd())
    return report(rows, canon, extra, ROOT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
