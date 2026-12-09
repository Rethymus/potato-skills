"""D 臂物理隔离验证。用法:

  python isolate.py --stage <dest>     按 D 臂定义铺一个干净目录（只放任务文件）
  python isolate.py --scan <dir>       检查该目录能不能当 D 臂：干净 exit 0，有污染 exit 1
  python isolate.py --selftest         验扫描器本身能不能区分干净与污染

为什么要有这个脚本：agents-md-evals 的硬结论是"干净基线必须把指令文件物理移走"，
靠"agent 没去读"来近似不算。D 臂不是"少给点东西"，是"路径上根本不存在"。
一个从不报错的扫描器等于没有，所以 --selftest 要求它在污染样本上必须红。

它只证明文件系统层面干净。宿主把技能清单注入系统提示这一层，脚本看不见，
输出里单列成"须人工确认"，别把两者混成一句"已验证隔离"。

退出码：0 干净 / 1 有污染（或自检失败）/ 2 参数错 / 3 拒绝在包内铺 D 臂。
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIXTURE = os.path.join(HERE, "fixtures", "ledger")
TASK_FILES = ("ledger.py", "test_ledger.py")

# D 臂目录内：任何说明性文件都算污染，宁可错杀
DENY_SUFFIX = (".md", ".mdc", ".txt", ".rst")
DENY_PREFIX = ("agents.", "claude.", "skill.", "copilot-instructions", ".cursorrules",
               ".windsurfrules", ".aider", "gemini.")
DENY_DIRS = (".git", ".github", ".workbuddy", ".claude", ".cursor", ".codex", ".aider")

# 祖先链上：只认这些确切文件名，任意 .md 不算（家里和临时目录到处是 .md）
INSTR_FILES = ("agents.md", "claude.md", "skill.md", "copilot-instructions.md",
               ".cursorrules", ".windsurfrules", "gemini.md", "agents.override.md")

# 宿主级配置目录：存在不等于挂指令，但要人工看一眼
GLOBAL_DIRS = (".claude", ".codex", ".cursor", ".workbuddy", ".aider", ".config")


def entries(path, strict):
    """列出该目录里的指令通路。strict=True 用于 D 臂目录本身。"""
    hits, warn = [], []
    try:
        names = os.listdir(path)
    except OSError as e:
        return [f"读不了 {path}: {e}"], []
    for n in names:
        low, full = n.lower(), os.path.join(path, n)
        if os.path.isdir(full):
            if low in DENY_DIRS:
                (hits if strict or low in (".git", ".github") else warn).append(f"{full}（目录）")
            elif low == "skills" and any(
                os.path.isfile(os.path.join(full, s, "SKILL.md")) for s in os.listdir(full)
            ):
                hits.append(f"{full}（技能可发现）")
        elif strict and (low.endswith(DENY_SUFFIX) or low.startswith(DENY_PREFIX)):
            hits.append(full)
        elif not strict and low in INSTR_FILES:
            hits.append(full)
    return hits, warn


def ancestors(path):
    cur = os.path.dirname(os.path.abspath(path))
    out = []
    while True:
        out.append(cur)
        nxt = os.path.dirname(cur)
        if nxt == cur:
            return out
        cur = nxt


HOST_BASES = (("{}", ".workbuddy", "skills"), ("{}", ".claude", "skills"),
              ("{}", ".codex", "skills"), ("{}", ".cursor", "skills"))


def host_hits(home):
    """用户级装了 potato，宿主每次会话都会把它的 name/description 注入系统提示。

    这不是文件系统问题，臂目录再干净也挡不住，只能摘掉或换机器。
    """
    hits = []
    for parts in HOST_BASES:
        base = os.path.join(home, *parts[1:])
        if not os.path.isdir(base):
            continue
        for name in sorted(os.listdir(base)):
            f = os.path.join(base, name, "SKILL.md")
            if not os.path.isfile(f):
                continue
            try:
                head = open(f, encoding="utf-8").read(400)
            except OSError:
                continue
            if "name: potato" in head:
                hits.append(f"{f}（用户级已注册 potato）")
    return hits


def scan(dest, home=None):
    """返回 (硬失败, 未知文件, 须人工确认, 宿主注册)。"""
    dest = os.path.abspath(dest)
    if not os.path.isdir(dest):
        return [f"{dest} 不存在"], [], [], []

    dirty, warn = entries(dest, strict=True)
    unknown = [n for n in sorted(os.listdir(dest))
               if os.path.isfile(os.path.join(dest, n)) and n not in TASK_FILES]

    for a in ancestors(dest):
        d, w = entries(a, strict=False)
        dirty += d
        warn += [x for x in w if x not in warn]
    return dirty, unknown, warn, host_hits(home or os.path.expanduser("~"))


def stage(dest):
    dest = os.path.abspath(dest)
    if dest == ROOT or dest.startswith(ROOT + os.sep):
        print(f"拒绝：{dest} 在包内。祖先链上就有 SKILL.md，D 臂不成立。", file=sys.stderr)
        return 3
    if os.path.isdir(dest) and os.listdir(dest):
        print(f"拒绝：{dest} 非空，别往有东西的目录里铺。", file=sys.stderr)
        return 3
    os.makedirs(dest, exist_ok=True)
    for f in TASK_FILES:
        shutil.copy2(os.path.join(FIXTURE, f), os.path.join(dest, f))
    print(f"已铺 D 臂目录 {dest}\n")
    return report(dest)


def report(dest):
    dirty, unknown, warn, host = scan(dest)
    print(f"扫描 {os.path.abspath(dest)}")
    print(f"  文件系统指令通路: {'干净' if not dirty else str(len(dirty)) + ' 处污染'}")
    for d in dirty:
        print(f"    - {d}")
    print(f"  非任务文件: {'无' if not unknown else ', '.join(unknown)}")
    print(f"  宿主已注册技能: {'无' if not host else str(len(host)) + ' 处'}")
    for h in host:
        print(f"    - {h}")
    print("  须人工确认（脚本看不见系统提示）:")
    if warn:
        for w in warn:
            print(f"    ? {w} 存在，里面是否挂了会被自动加载的指令")
    else:
        print("    ? 无")
    if dirty or host:
        print("\n  判定: 不能当 D 臂")
        if host:
            print("        宿主层已注册 potato，摘掉或换一台没装的机器再跑。")
        return 1
    print("\n  判定: 文件系统与宿主注册均干净，可当 D 臂")
    return 0


def selftest():
    cases = []
    tmp = tempfile.mkdtemp(prefix="isolate-")

    clean = os.path.join(tmp, "clean")
    os.makedirs(clean)
    for f in TASK_FILES:
        shutil.copy2(os.path.join(FIXTURE, f), os.path.join(clean, f))

    contaminated = os.path.join(tmp, "contaminated")
    os.makedirs(contaminated)
    for f in TASK_FILES:
        shutil.copy2(os.path.join(FIXTURE, f), os.path.join(contaminated, f))
    shutil.copy2(os.path.join(ROOT, "SKILL.md"), os.path.join(contaminated, "SKILL.md"))

    nested = os.path.join(tmp, "anc", "run")
    os.makedirs(nested)
    for f in TASK_FILES:
        shutil.copy2(os.path.join(FIXTURE, f), os.path.join(nested, f))
    open(os.path.join(tmp, "anc", "AGENTS.md"), "w", encoding="utf-8").write("# 脏\n")

    d1, _, _, _ = scan(clean)
    d2, _, _, _ = scan(contaminated)
    d3, _, _, _ = scan(nested)

    fake_home = os.path.join(tmp, "home")
    fake_skill = os.path.join(fake_home, ".workbuddy", "skills", "potato")
    os.makedirs(fake_skill)
    open(os.path.join(fake_skill, "SKILL.md"), "w", encoding="utf-8").write(
        "---\nname: potato\n---\n")
    h1 = host_hits(fake_home)
    h2 = host_hits(tmp)

    cases.append(("目录内无指令通路判干净", d1 == []))
    cases.append(("目录内混进 SKILL.md 判脏", any("SKILL.md" in x for x in d2)))
    cases.append(("祖先有 AGENTS.md 判脏", any("AGENTS.md" in x for x in d3)))
    cases.append(("用户级装了 potato 判脏", len(h1) == 1))
    cases.append(("用户级没装则不误报", h2 == []))
    cases.append(("包内铺 D 臂被拒",
                  stage(os.path.join(HERE, "runs", "v2", "D-probe")) == 3))

    fails = [n for n, ok in cases if not ok]
    for n, ok in cases:
        print(f"[{'PASS' if ok else 'FAIL'}] {n}")
    print(f"\n{len(fails)} failed / {len(cases)}")
    return 0 if not fails else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--stage" in argv:
        return stage(argv[argv.index("--stage") + 1])
    if "--scan" in argv:
        return report(argv[argv.index("--scan") + 1])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
