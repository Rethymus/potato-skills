"""改包分级门禁。跑法: python evals/autopilot.py [-v]

自动流水线能自己改这个包，但不能改了没人知道。这杆秤只验三件事：

  A 本次提交有没有「申报」
    1. 碰了受保护文件（prompts/library.md、PRINCIPLES.md、playbooks/*.md、glossary/terms.md）
       → autopilot/LOG.md 必须有当天的一行，tier 为 2 或 3，evidence 非空
    2. 结构变了（library 组数、SKILL.md 路由行数、原则编号映射）→ tier 必须是 3，
       且 approved 必须是 user，改动只能落在 autopilot/drafts/
    3. 只碰 tracked/ 与 docs/ → tier 1 即可，不要求证据
  B 证据是不是空的（本机）
    4. evidence 若写成路径（不是 gates），该文件必须存在——防止「写了证据但没这个东西」
  C 改既有内容必须有质量回归（2026-12-26 加）
    5. 本次提交在受保护文件里删掉/改写了非空行（不是纯追加）→ evidence 必须是
       `quality:<run-id>`，并且 `evals/quality/results/<run-id>.json` 存在、verdict=pass。
       只凭 `gates` 只能证明格式没坏，证明不了改写没把回应质量改差。
       纯追加（新 playbook 文件、library 末尾加一组）仍可由 `gates` 放行。

它不判「这次改写好不好」。那件事只能靠对照实验，AI 给自己打分不算数。
所以这里只保证：每次改包都有档位、有证据位、有回滚点、结构变更没有被偷偷合并。

退出码 0 = 合规，1 = 有违规。拿不到父提交（浅克隆/首提交）时 A 段 SKIP 并明说。
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(ROOT, "autopilot", "LOG.md")
PROTECTED = ("prompts/library.md", "PRINCIPLES.md", "playbooks/", "glossary/terms.md")
DRAFTS = "autopilot/drafts/"


def git(*args):
    r = subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def changed_files():
    for base in ("HEAD^", "HEAD~1"):
        rc, out = git("diff", "--name-only", base, "HEAD")
        if rc == 0:
            return out.splitlines()
    return None


def head_date():
    rc, out = git("log", "-1", "--format=%ad", "--date=short")
    return out if rc == 0 else ""


QUALITY_DIR = os.path.join(ROOT, "evals", "quality", "results")


def protected_removals(files):
    """受保护文件里被删掉或改写的非空行数。>0 表示「改既有」，不是纯追加。"""
    touched = [f for f in files if f.startswith(PROTECTED)]
    if not touched:
        return 0
    rc, out = git("diff", "HEAD^", "HEAD", "--", *touched)
    if rc != 0:
        return 0
    n = 0
    for line in out.splitlines():
        if line.startswith("-") and not line.startswith("---"):
            body = line[1:].strip()
            if body:
                n += 1
    return n


def quality_result(rid):
    """返回 (path, verdict) 或 (path, None)。"""
    path = os.path.join(QUALITY_DIR, rid + ".json")
    if not os.path.exists(path):
        return path, None
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return path, "bad-json"
    return path, d.get("verdict")


def parse_log():
    rows = []
    for line in open(LOG, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0] in ("日期", "---") or set(cells[0]) == {"-"}:
            continue
        rows.append({"date": cells[0], "tier": cells[1], "what": cells[2],
                     "evidence": cells[3], "revert": cells[4], "commit": cells[5]})
    return rows


def _group_numbers(text):
    return [int(m.group(1)) for m in re.finditer(r"^### (\d+)\s", text, re.M)]


def structural_change():
    """结构信号：组号被改/删/重排、路由行数、原则映射块。变了就必须走第 3 档。

    只在末尾追加一组不算：旧编号序列仍是新序列的前缀，已有引用不会指错；
    组数与编号是否同步由 I7 验。改号、删组、重排仍算结构变更。
    """
    signals = []
    rc_old, old_lib = git("show", "HEAD^:prompts/library.md")
    rc_new, new_lib = git("show", "HEAD:prompts/library.md")
    if rc_old == 0 and rc_new == 0:
        if old_lib != new_lib:
            old_n, new_n = _group_numbers(old_lib), _group_numbers(new_lib)
            if old_n != new_n[:len(old_n)]:
                signals.append("library 组号被改/删/重排")
    else:
        rc, lib = git("diff", "HEAD^", "HEAD", "--", "prompts/library.md")
        if rc == 0:
            heads = [l for l in lib.splitlines() if l.startswith(("+### ", "-### ")) and l[1:4] == "###"]
            if heads:
                signals.append(f"library 组标题变动 {len(heads)} 行")
    # 路由行：新增一行（旧行全部保留）= 追加，不算结构变更；删/改旧行才算。
    rc_old, old_skill = git("show", "HEAD^:SKILL.md")
    rc_new, new_skill = git("show", "HEAD:SKILL.md")
    if rc_old == 0 and rc_new == 0:
        old_routes = [l for l in old_skill.splitlines() if "playbooks/" in l]
        new_routes = [l for l in new_skill.splitlines() if "playbooks/" in l]
        if any(r not in new_routes for r in old_routes):
            signals.append("SKILL.md 既有路由行被删/改")
    else:
        rc, skill = git("diff", "HEAD^", "HEAD", "--", "SKILL.md")
        if rc == 0:
            routes = [l for l in skill.splitlines() if l.startswith("+") and "playbooks/" in l]
            if routes:
                signals.append(f"SKILL.md 路由变动 {len(routes)} 行")
    rc, pr = git("diff", "HEAD^", "HEAD", "--", "PRINCIPLES.md")
    if rc == 0 and ("<!-- 编号映射" in pr or re.search(r"^\+\d+\s*->", pr, re.M)):
        signals.append("原则编号映射块变动")
    return signals


def check(files, verbose):
    bad = []
    if files is None:
        print("A 申报：SKIP（拿不到父提交，浅克隆或首提交）。CI 需要 fetch-depth: 2。")
        return bad, True

    touched = [f for f in files if f.startswith(PROTECTED)]
    if not touched:
        if verbose or files:
            print(f"A 申报：本次 {len(files)} 个文件，未触碰受保护文件——第 1 档，不需要申报")
        return bad, False

    rows = parse_log()
    today = head_date()
    same_day = [r for r in rows if r["date"] == today]
    # 同一天多次提交时取最后一行（LOG 只追加）；取第一行会把当天早先的档位当成这次的。
    if not same_day:
        bad.append(f"改了受保护文件（{', '.join(touched[:3])}）但 autopilot/LOG.md 没有 {today} 的行")
        return bad, False

    row = same_day[-1]
    if row["tier"] not in ("1", "2", "3"):
        bad.append(f"LOG 的 tier={row['tier']} 不合法（只能 1/2/3）")
    if row["tier"] == "1":
        bad.append("改到受保护文件就是第 2 档起步，不能报 tier 1")
    if not row["evidence"]:
        bad.append("LOG 缺 evidence：第 2 档要写 gates、quality:<run-id> 或对照记录路径")
    removals = protected_removals(files)
    if removals and row["tier"] == "2":
        ev = row["evidence"].strip()
        if not ev.startswith("quality:"):
            bad.append(f"受保护文件里删/改了 {removals} 行非空内容，evidence 只写 {ev!r} 不够——"
                       "改既有必须附盲评记录 quality:<run-id>（protocol 见 evals/quality/）")
        else:
            rid = ev.split(":", 1)[1].strip()
            path, verdict = quality_result(rid)
            if verdict is None:
                bad.append(f"evidence={ev} 指向的 {path} 不存在")
            elif verdict != "pass":
                bad.append(f"quality 记录 {rid} 的 verdict={verdict!r}，不是 pass")

    signals = structural_change()
    if signals:
        if row["tier"] != "3":
            bad.append(f"结构变了（{'；'.join(signals)}）但报的是第 {row['tier']} 档")
        has_draft = any(f.startswith(DRAFTS) for f in files)
        approved = "approved=user" in (row["evidence"] + " " + row["revert"])
        # 两种合法路径：只写草稿；或人工在 LOG 里写了 approved=user 之后合并。
        # 自动化不许自己写 approved=user——这条写在自动化提示词里，这里拦不住伪造，
        # 但 LOG 是公开的，伪造会留痕。
        if not has_draft and not approved:
            bad.append("第 3 档只能改 autopilot/drafts/，或由人工写 approved=user 后再合并")

    if verbose:
        print(f"A 申报：{row['date']} tier {row['tier']} · {row['what'][:40]}")
    return bad, False


def check_evidence(rows):
    bad = []
    for r in rows[-3:]:
        ev = r["evidence"]
        if ev.startswith("quality:"):
            path, verdict = quality_result(ev.split(":", 1)[1].strip())
            if verdict is None:
                bad.append(f"LOG 里写了证据 {ev}，但 {os.path.relpath(path, ROOT)} 不存在")
            continue
        if ev and ev != "gates" and not ev.startswith("approved=") \
                and not os.path.exists(os.path.join(ROOT, ev)):
            bad.append(f"LOG 里写了证据 {ev}，但仓库里没有这个文件")
    return bad


def main(argv):
    verbose = "-v" in argv or "--verbose" in argv
    if not os.path.exists(LOG):
        print("缺 autopilot/LOG.md")
        return 1
    files = changed_files()
    print("potato 改包分级门禁 —— 谁能动这个包、动了留什么\n")
    bad, skipped = check(files, verbose)
    bad += check_evidence(parse_log())
    for b in bad:
        print(f"  - {b}")
    print(f"\n{'PASS' if not bad else 'FAIL'} / {len(bad)} 处")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
