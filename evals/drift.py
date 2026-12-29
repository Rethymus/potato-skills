"""pstack 漂移门禁。跑法: python evals/drift.py [--print-lock]

管的是「这个包和她的 pstack 之间还有没有版本感」：

  A 基线自洽（CI 也跑，不需要 clone）
    1. pstack.lock.json 字段齐全，清单无重复，三桶（读者可用 / 设施 / 原则）合起来等于全部技能
    2. 每个读者可用的技能都必须在 CONTENT.md 里出现过（收了但没分类 = 漂移）
    3. 每个设施技能都要在 CONTENT.md 里点名（不许只用 `create-*` 通配糊过去）
    4. 每个 playbook 都必须在 PLAYBOOKS.md 里出现过
    5. 原则数 = PRINCIPLES.md 的 18 条 + 机读映射块里的 6 条；多一条就必须先说明它去哪
    5b. 通用化移植：pstack.port.json 覆盖全部技能、portable/pstack 与清单和源码一致、
        生成物没有残留 Cursor 绑定（scripts/pstack_port.py check）
  B 与本机 clone 对齐（有 _research/cursor-plugins 才跑，CI SKIP）
    6. clone 的 plugin.json 版本必须等于基线版本
    7. clone 的 skills / playbooks 清单必须等于基线；多一个或少一个都红，并点名
    8. pstack 的 tree 变了但清单没变 → 也红：说明正文改过，基线要重读一遍再更新

为什么要 A 和 B 分开：CI 上没有她的 clone，硬验会变成假绿；A 段把「分类完整性」
变成可验的，B 段把「她那边变了没有」变成可验的。两段都不许把「没检查」写成「通过」。

退出码 0 = 符合，1 = 有漂移。
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOCK = os.path.join(ROOT, "pstack.lock.json")
CONTENT = os.path.join(ROOT, "CONTENT.md")
PLAYBOOKS = os.path.join(ROOT, "PLAYBOOKS.md")
PRINCIPLES = os.path.join(ROOT, "PRINCIPLES.md")
# 她的 clone 在包外三层（workspace 的 _research/cursor-plugins）。
# PSTACK_CLONE 只给反向验证用：临时克隆一份、塞一个假技能，证明门禁会红。
RESEARCH = os.environ.get("POTATO_RESEARCH_DIR") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "_research")
CLONE = os.environ.get("PSTACK_CLONE") or os.path.join(RESEARCH, "cursor-plugins")
PS = os.path.join(CLONE, "pstack")

FACILITY = ("create-", "maintain-", "make-", "setup-")


def read(path):
    return open(path, encoding="utf-8").read()


def git(*args):
    r = subprocess.run(["git", "-C", CLONE] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def buckets(lock):
    skills = lock["skills"]
    principles = set(lock["principles"])
    facility = {s for s in skills if s not in principles and s.startswith(FACILITY)}
    usable = [s for s in skills if s not in principles and s not in facility]
    return usable, sorted(facility), sorted(principles)


def check_a(lock):
    bad = []
    for k in ("repo", "path", "version", "repo_commit", "pstack_tree", "audited_at",
              "skills", "principles", "playbooks"):
        if not lock.get(k):
            bad.append(f"pstack.lock.json 缺 {k}")
    if bad:
        return bad

    sk = lock["skills"]
    if len(sk) != len(set(sk)):
        bad.append("lock 的 skills 有重复")
    usable, facility, principles = buckets(lock)
    if len(usable) + len(facility) + len(principles) != len(sk):
        bad.append("三桶（可用 / 设施 / 原则）加起来不等于技能总数")

    c = read(CONTENT)
    for s in usable:
        if "`%s`" % s not in c:
            bad.append(f"`{s}` 在 pstack 里是读者可用技能，CONTENT.md 没分类")
    for s in facility:
        if s not in c:
            bad.append(f"设施 `{s}` 没在 CONTENT.md 点名（别用通配符糊过去）")

    b = read(PLAYBOOKS)
    for p in lock["playbooks"]:
        if "`%s`" % p not in b:
            bad.append(f"`{p}` 是本轮的 playbook，PLAYBOOKS.md 没有它的落点")

    p = read(PRINCIPLES)
    m = re.search(r"<!-- 编号映射（机读，勿删）\n(.*?)-->", p, re.S)
    mapped = len(re.findall(r"^\d+\s*->", m.group(1), re.M)) if m else 0
    body = len(re.findall(r"^### \d+\.", p, re.M))
    if body + mapped != len(principles):
        bad.append(f"原则数对不上：正文 {body} + 并入场景 {mapped} ≠ pstack {len(principles)} 条")

    # 9. 通用化移植清单与生成目录（pstack.port.json + portable/pstack）
    script = os.path.join(ROOT, "scripts", "pstack_port.py")
    r = subprocess.run([sys.executable, script, "check"], capture_output=True, text=True)
    if r.returncode != 0:
        detail = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("-")]
        bad.append("pstack 通用化移植不对（看 python scripts/pstack_port.py check）："
                   + ("；".join(detail[:6]) if detail else r.stdout.strip()[-200:]))
    return bad


def inventory():
    sk = os.path.join(PS, "skills")
    skills = sorted(d for d in os.listdir(sk) if os.path.isdir(os.path.join(sk, d)))
    plays = sorted(f[:-3] for f in os.listdir(os.path.join(sk, "poteto-mode", "playbooks"))
                   if f.endswith(".md"))
    return skills, plays


def check_b(lock):
    if not os.path.isdir(PS):
        print("\nB 对齐：SKIP（本机没有 _research/cursor-plugins）。CI 走这条，"
              "不把「没检查」写成「通过」。")
        return []
    print(f"\nB 对齐：{PS}")
    bad = []
    version = json.load(open(os.path.join(PS, "plugin.json"), encoding="utf-8"))["version"]
    if version != lock["version"]:
        bad.append(f"pstack 版本 {version} ≠ 基线 {lock['version']}——先复核再更新基线")

    skills, plays = inventory()
    old, old_plays = set(lock["skills"]), set(lock["playbooks"])
    for s in sorted(set(skills) - old):
        bad.append(f"新增技能 `{s}`：先在 CONTENT.md / PLAYBOOKS.md 给它定位，再改基线")
    for s in sorted(old - set(skills)):
        bad.append(f"技能 `{s}` 在 clone 里没了：基线与表都要删或改")
    for p in sorted(set(plays) - old_plays):
        bad.append(f"新增 playbook `{p}`：先在 PLAYBOOKS.md 给它落点，再改基线")
    for p in sorted(old_plays - set(plays)):
        bad.append(f"playbook `{p}` 没了：表与基线都要改")

    rc, tree = git("rev-parse", "origin/main:pstack")
    if rc != 0:
        rc, tree = git("rev-parse", "HEAD:pstack")
    if rc == 0 and tree and tree != lock["pstack_tree"] and not bad:
        bad.append("pstack 的 tree 变了但清单没变——正文改过，基线要重读一遍再更新")
    print(f"  版本 {version} · 技能 {len(skills)} · playbook {len(plays)} · tree {tree[:12]}")
    return bad


def print_lock():
    """重新生成基线。只在已经复核过新版本之后用：python evals/drift.py --print-lock > pstack.lock.json"""
    if not os.path.isdir(PS):
        sys.exit("没有 _research/cursor-plugins，生成不了基线")
    skills, plays = inventory()
    rc, tree = git("rev-parse", "origin/main:pstack")
    if rc != 0:
        rc, tree = git("rev-parse", "HEAD:pstack")
    old = json.load(open(LOCK, encoding="utf-8"))
    lock = dict(old)
    lock.update({
        "version": json.load(open(os.path.join(PS, "plugin.json"), encoding="utf-8"))["version"],
        "repo_commit": git("rev-parse", "origin/main")[1][:12],
        "pstack_tree": tree,
        "skills": skills,
        "principles": [s for s in skills if s.startswith("principle-")],
        "playbooks": plays,
    })
    print(json.dumps(lock, ensure_ascii=False, indent=2))
    return 0


def main(argv):
    if "--print-lock" in argv:
        return print_lock()
    lock = json.load(open(LOCK, encoding="utf-8"))
    usable, facility, principles = buckets(lock)
    print("potato pstack 漂移门禁 —— 收到哪一版、还差哪一层\n")
    print(f"A 基线：v{lock['version']} · tree {lock['pstack_tree'][:12]} · "
          f"可用 {len(usable)} / 设施 {len(facility)} / 原则 {len(principles)} · "
          f"playbook {len(lock['playbooks'])}")
    bad = check_a(lock)
    for b in bad:
        print(f"  - {b}")
    extra = check_b(lock)
    for b in extra:
        print(f"  - {b}")
    bad += extra
    print(f"\n{'PASS' if not bad else 'FAIL'} / {len(bad)} 处漂移")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
