#!/usr/bin/env python3
"""pstack 通用化移植工具（harness-neutral port）。

把 pstack（Cursor 插件，MIT）里能在任意 agent / harness 上跑的技能，
转成带能力说明的通用 SKILL.md；设施绑定或需要人工重写的技能留在原地并写明原因。

用法：
  python scripts/pstack_port.py check
  python scripts/pstack_port.py list
  python scripts/pstack_port.py sync --src <pstack-checkout>/pstack --out <out-dir>
  python scripts/pstack_port.py emit <name> --out <out-dir>

check 不依赖 pstack 源码（CI 可跑）：验清单覆盖 lock 里的 60 个技能、生成目录一致、
不含残留 Cursor 绑定。本机有源码时还会重生成一遍做逐字节比对，防止手改或过期。
"""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOCK = os.path.join(ROOT, "pstack.lock.json")
MANIFEST = os.path.join(ROOT, "pstack.port.json")
OUT = os.path.join(ROOT, "portable", "pstack")
MANUAL_DOC = os.path.join(ROOT, "PSTACK-PORT.md")

PORTS = {"as-is", "adapt", "manual", "excluded"}
KINDS = {"skill", "principle", "facility"}
HEADER_MARK = "pstack-port:"

TOUCH_PATTERNS = [
    ("cursor-paths", re.compile(r"\.cursor|~/.cursor")),
    ("worktree", re.compile(r"\bworktree", re.I)),
    ("subagents", re.compile(r"\bsubagents?\b|Task tool|`Task`|Task subagent|subagent_type")),
    ("ask-tool", re.compile(r"AskQuestion")),
    ("transcripts", re.compile(r"agent-transcripts|~/.cursor/projects")),
    ("forge-cli", re.compile(r"`gh`|\bgh\b")),
    ("model-config", re.compile(r"pstack-models\.mdc")),
    ("skill-authoring", re.compile(r"create-skill")),
    ("bot-platform", re.compile(r"Grok Bot|control-ui")),
    ("plugin-cache", re.compile(r"plugins/cache")),
]

# 生成的 skill 里不允许再出现的 Cursor 专用词。
BLOCKERS = [
    ("cursor-path", re.compile(r"~?/?\.cursor\b")),
    ("cursor-product", re.compile(r"\bCursor\b")),
    ("ask-tool", re.compile(r"\bAskQuestion\b")),
    ("model-config", re.compile(r"pstack-models\.mdc")),
    ("skill-authoring", re.compile(r"create-skill")),
    ("control-ui", re.compile(r"control-ui")),
    ("loop", re.compile(r"/loop\b")),
    ("grok-bot", re.compile(r"Grok Bot")),
    ("transcripts", re.compile(r"agent-transcripts")),
    ("task-tool", re.compile(r"\bTask tool\b")),
    ("subagent-type", re.compile(r"subagent_type")),
    ("plugin-cache", re.compile(r"plugins/cache")),
]

# 通用替换：按顺序执行。
GENERIC = [
    (re.compile(r"~?/?\.cursor/skills"), "<skills-dir>"),
    (re.compile(r"per the Subagents section of the \*\*poteto-mode\*\* skill"),
     "from your harness's available subagent settings"),
    (re.compile(r"\bTask tool\b"), "subagent tool"),
]

# 需要按技能精确改写的句子（原文 -> 通用说法）。
SKILL_FIXES = {
    "arena": [
        ("Pick the runners from the `arena runners` line in `~/.cursor/rules/pstack-models.mdc`, by default `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`.",
         "Pick the runners from your harness's per-role model config; if it has no such setting, choose up to three strong models available in this harness (the upstream defaults were `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`)."),
        ("spawn `generalPurpose`", "spawn a general-purpose subagent"),
        ("spawn one readonly judge from the `arena cross-judge pool` line in `~/.cursor/rules/pstack-models.mdc`, by default `claude-opus-5-5-high-fast`, `gemini-4-neon-xhigh`",
         "spawn one read-only judge using a model from a different vendor than the parent when the harness offers one (upstream defaults were `claude-opus-5-5-high-fast`, `gemini-4-neon-xhigh`)"),
    ],
    "how": [
        ("Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true` that explores and explains in one pass.",
         "Spawn one read-only subagent that explores and explains in one pass (if this harness has no subagents, do the pass yourself)."),
    ],
    "no-comments": [
        ("Spawn `Task` with `subagent_type: \"comment-sicko\"`. Pass the scope.",
         "Spawn a read-only comment-sicko reviewer subagent if this harness supports custom subagents; otherwise apply that review angle yourself. Pass the scope."),
    ],
    "swarm": [
        ("Pick the worker model from the `swarm workers` line in `~/.cursor/rules/pstack-models.mdc`. If the rule or that line is missing, use `claude-opus-5-5-high-fast`.",
         "Pick the worker model from your harness's per-role model config; if missing, use the closest available strong model (upstream default was `claude-opus-5-5-high-fast`)."),
        ("Spawn all N workers in one message with `subagent_type: generalPurpose`, `environment: \"cloud\"`, `run_in_background: true`, and the step 3 model, left unset for `auto` or `inherit-parent`.",
         "Spawn all N workers in one message (in the background if the harness supports it; each isolated in its own branch or copy if it has no worktrees) with the step 3 model, left unset for `auto` or `inherit-parent`."),
    ],
    "show-me-your-work": [
        ("Read this run's transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path). Don't glob across `~/.cursor/projects/*/`. That reads unrelated private chats.",
         "Read this run's transcript from this harness's session log for the active workspace (the host CLI or system prompt names the path). Don't search logs outside this workspace; that reads unrelated private chats."),
    ],
    "reflect": [
        ("Never edit a skill under `plugins/cache/`. Before approval, show its destination, `.cursor/skills/<skill>/` or `~/.cursor/skills/<skill>/`.",
         "Never edit a skill under the harness's plugin cache. Before approval, show its destination, `<skills-dir>/<skill>/` or `<user-skills-dir>/<skill>/`."),
    ],
    "no-prose": [
        ("including `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/**`, `.cursor/skills/**`, and architecture or spec docs.",
         "including `AGENTS.md`, `CLAUDE.md`, harness rule files, harness skill files (whatever paths this harness uses), and architecture or spec docs."),
        ("Follow the [Eval playbook](../poteto-mode/playbooks/eval.md) of the **poteto-mode** skill for blinding and grading hygiene whenever surviving prose remains to justify.",
         "Apply blind-evaluation hygiene whenever surviving prose remains to justify: hide which arm is which from the worker, audit transcripts for leaks, swap A/B order, and grade with a fixed rubric."),
    ],
    "create-formal-verification-skill": [
        ("If the check is a TLA+ model, tell the next agent to read every result with the pstack [`/statechart`](../statechart/SKILL.md) skill. It shows each invariant violation the checker finds as its shortest path in plain words. When the check passes, `/statechart` draws a chart of how the system moves between states. Refer to `/statechart` by name. Its commands, options, and file paths change between releases and machines, so copy none of them into the generated skill or its scripts.",
         "If the check is a TLA+ model, tell the next agent to use pstack's statechart skill (upstream, not included in this portable bundle) to read results: it shows each invariant violation the checker finds as its shortest path in plain words, and when the check passes draws a chart of how the system moves between states. Refer to it by name; its commands, options, and file paths change between releases and machines, so copy none of them into the generated skill or its scripts."),
    ],
}

FALLBACKS = {
    "subagents": "No subagents: run each delegated step sequentially yourself with the same output contract and keep its evidence.",
    "worktree": "No worktrees: give each worker its own git branch or temporary copy; never share one working tree.",
    "forge-cli": "No `gh` or forge CLI: stop at the pull-request / issue steps and hand the user the exact commands or text.",
    "ask-tool": "No structured question tool: ask the user in plain text, one question with numbered options.",
    "transcripts": "No transcript store or unreadable logs: say so and ask the user for the missing record; do not invent history.",
    "model-config": "No per-role model config: use the harness's default model and say which roles could not be split.",
}


def read(path):
    return open(path, encoding="utf-8").read()


def read_bytes(path):
    return open(path, "rb").read()


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return "", text
    return m.group(1), text[m.end():]


def detect_touches(body):
    return sorted({name for name, rx in TOUCH_PATTERNS if rx.search(body)})


def _slash_alt():
    names = sorted(load_lock()["skills"], key=len, reverse=True)
    return "|".join(re.escape(n) for n in names)


def slash_rx():
    return re.compile(r"(?<![\w/.>])/(?:%s)(?![\w-])" % _slash_alt())


def slash_tick_rx():
    return re.compile(r"`/(%s)`" % _slash_alt())


def neutralize_slashes(text):
    """Cursor 的 /skill 是调用语法；通用文本改成 the `name` skill。"""
    text = slash_tick_rx().sub(lambda m: "the `%s` skill" % m.group(1), text)
    text = slash_rx().sub(lambda m: "the `%s` skill" % m.group(0)[1:], text)
    text = text.replace("`/visualize`", "a diagramming tool in your harness")
    return text


def slash_refs(text):
    hits = [m.group(0) for m in slash_rx().finditer(text)]
    if "`/visualize`" in text:
        hits.append("/visualize")
    return sorted(set(hits))


def blockers(text):
    names = {name for name, rx in BLOCKERS if rx.search(text)}
    if slash_refs(text):
        names.add("slash-command")
    return sorted(names)


def normalize_body(name, body):
    if name == "recall":
        body = re.sub(
            r"Transcripts live at .*?Every line is one chat message\.",
            "Transcripts live in this harness's session-log store for the current workspace; "
            "locate it from the host CLI or docs before fanning out. Never read transcripts outside "
            "the current workspace. Every line is one chat message.",
            body, flags=re.S)
    for old, new in SKILL_FIXES.get(name, []):
        if old in body:
            body = body.replace(old, new)
    for rx, repl in GENERIC:
        body = rx.sub(repl, body)
    # 斜杠命令是 Cursor 的调用方式；通用文本里改写成「the `name` skill」。
    body = neutralize_slashes(body)
    return body


def fallback_notes(touches):
    notes = []
    if "subagents" in touches:
        notes.append(FALLBACKS["subagents"])
    if "worktree" in touches:
        notes.append(FALLBACKS["worktree"])
    if "forge-cli" in touches:
        notes.append(FALLBACKS["forge-cli"])
    if "ask-tool" in touches:
        notes.append(FALLBACKS["ask-tool"])
    if "transcripts" in touches:
        notes.append(FALLBACKS["transcripts"])
    if "model-config" in touches:
        notes.append(FALLBACKS["model-config"])
    return notes


def render_skill(name, source_text, entry, commit):
    fm, body = parse_frontmatter(source_text)
    body = normalize_body(name, body)
    if not fm:
        raise ValueError(f"{name}: 缺少 frontmatter")
    # 描述里的 /skill 触发词是 Cursor 的斜杠命令；改成技能名的普通说法。
    fm = neutralize_slashes(fm)
    lines = [
        f"<!-- {HEADER_MARK} source=cursor/plugins pstack/skills/{name} commit={commit} license=MIT author=Lauren Tan; generated by scripts/pstack_port.py; do not edit by hand -->",
        "> **Portable pstack skill.** Placeholders: `<skills-dir>` = this harness's project skills directory; `<user-skills-dir>` = its user-level skills directory.",
    ]
    notes = fallback_notes(entry.get("touches", []))
    if notes:
        lines.append("> Fallbacks: " + " ".join(notes))
    header = "---\n" + fm + "\n---\n\n" + "\n".join(lines) + "\n\n"
    return header + body.lstrip("\n")


def load_manifest():
    if not os.path.exists(MANIFEST):
        raise SystemExit(f"缺 {MANIFEST}")
    return json.loads(read(MANIFEST))


def load_lock():
    return json.loads(read(LOCK))


def write_tree(src_skill_dir, name, rendered_skill, outroot):
    dest = os.path.join(outroot, name)
    os.makedirs(dest, exist_ok=True)
    open(os.path.join(dest, "SKILL.md"), "w", encoding="utf-8", newline="\n").write(rendered_skill)
    for root, _dirs, files in os.walk(src_skill_dir):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, src_skill_dir)
            if rel == "SKILL.md":
                continue
            target = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(p, target)


def write_readme(outroot, manifest, count):
    meta = manifest["_meta"]
    lines = [
        "# pstack · portable skills",
        "",
        f"Generated by `scripts/pstack_port.py` from `{meta['repo']}` `{meta['path']}` at `{meta['version']}` (`{meta['repo_commit']}`), MIT, Lauren Tan.",
        f"{count} portable skills. Manual / excluded upstream skills are listed in `PSTACK-PORT.md` and `pstack.port.json`.",
        "",
        "Do not edit these files by hand; edit the manifest or the transform in `scripts/pstack_port.py`, then regenerate.",
        "",
    ]
    open(os.path.join(outroot, "README.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))


def emit_all(src, out, manifest, clean=True):
    """把可移植技能写到 out；返回 (written, skipped, problems)。"""
    src_skills = os.path.join(src, "skills")
    if not os.path.isdir(src_skills):
        raise SystemExit(f"pstack 源目录不对：缺 {src_skills}")
    problems = []
    written = 0
    skipped = []
    for e in manifest["entries"]:
        name = e["name"]
        if e["port"] in ("manual", "excluded"):
            skipped.append((name, e["port"]))
            continue
        p = os.path.join(src_skills, name, "SKILL.md")
        if not os.path.exists(p):
            problems.append(f"{name}: 源里没有 skills/{name}/SKILL.md")
            continue
        rendered = render_skill(name, read(p), e, manifest["_meta"]["repo_commit"])
        bad = blockers(rendered)
        if bad:
            problems.append(f"{name}: 生成文本仍有 Cursor 绑定 {bad}")
            continue
        if clean:
            shutil.rmtree(os.path.join(out, name), ignore_errors=True)
        write_tree(os.path.dirname(p), name, rendered, out)
        written += 1
    write_readme(out, manifest, written)
    return written, skipped, problems


def check_manifest(lock, manifest):
    bad = []
    meta = manifest.get("_meta", {})
    for k in ("repo", "path", "version", "repo_commit", "license"):
        if not meta.get(k):
            bad.append(f"pstack.port.json _meta 缺 {k}")
    if bad:
        return bad
    if meta.get("version") != lock.get("version"):
        bad.append(f"manifest version={meta.get('version')} 与 lock={lock.get('version')} 不一致")
    if meta.get("repo_commit") != lock.get("repo_commit"):
        bad.append(f"manifest repo_commit={meta.get('repo_commit')} 与 lock={lock.get('repo_commit')} 不一致")
    if not isinstance(manifest.get("entries"), list):
        bad.append("pstack.port.json 的 entries 必须是数组")
        return bad
    names = [e.get("name") for e in manifest["entries"]]
    if len(names) != len(set(names)):
        bad.append("entries 有重复 name")
    if sorted(names) != sorted(lock["skills"]):
        miss = sorted(set(lock["skills"]) - set(names))
        extra = sorted(set(names) - set(lock["skills"]))
        bad.append(f"entries 与 lock 不齐：缺 {miss} 多 {extra}")
    for e in manifest["entries"]:
        n = e.get("name", "?")
        if e.get("kind") not in KINDS:
            bad.append(f"{n}: kind={e.get('kind')!r} 不合法")
        if e.get("port") not in PORTS:
            bad.append(f"{n}: port={e.get('port')!r} 不合法")
        if not isinstance(e.get("touches", []), list):
            bad.append(f"{n}: touches 必须是数组")
        if e.get("port") in ("manual", "excluded") and not str(e.get("note", "")).strip():
            bad.append(f"{n}: manual/excluded 必须写 note 说清原因")
    return bad


def check_outputs(lock, manifest):
    bad = []
    if not os.path.isdir(OUT):
        return [f"缺生成目录 {os.path.relpath(OUT, ROOT)}"]
    expected = sorted(e["name"] for e in manifest["entries"] if e["port"] in ("as-is", "adapt"))
    got = sorted(d for d in os.listdir(OUT)
                 if os.path.isdir(os.path.join(OUT, d)))
    if expected != got:
        bad.append(f"portable 目录与清单不一致：期望 {len(expected)} 个，实际 {len(got)} 个"
                   f"（多 {sorted(set(got) - set(expected))} 缺 {sorted(set(expected) - set(got))}）")
    for name in expected:
        p = os.path.join(OUT, name, "SKILL.md")
        if not os.path.exists(p):
            bad.append(f"缺 {os.path.relpath(p, ROOT)}")
            continue
        text = read(p)
        if HEADER_MARK not in text:
            bad.append(f"{name}: SKILL.md 没有 pstack-port 头（手改过？）")
        if f"commit={lock['repo_commit']}" not in text:
            bad.append(f"{name}: SKILL.md 的 commit 不是 {lock['repo_commit']}")
        b = blockers(text)
        if b:
            bad.append(f"{name}: 仍有 Cursor 绑定或斜杠命令 {b}")
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
            href = m.group(1).split("#")[0]
            if not href or href.startswith(("http:", "https:", "mailto:")):
                continue
            target = os.path.normpath(os.path.join(OUT, name, href))
            if not os.path.exists(target):
                bad.append(f"{name}: 相对链接不存在 {href}")
        for root, _d, files in os.walk(os.path.join(OUT, name)):
            for f in files:
                if f.endswith((".md", ".txt", ".sh", ".ts")):
                    b2 = blockers(read(os.path.join(root, f)))
                    if b2 and f != "SKILL.md":
                        bad.append(f"{name}/{f}: 残留 Cursor 绑定或斜杠命令 {b2}")
    return bad


def src_default():
    for cand in (
        os.environ.get("PSTACK_SRC"),
        os.environ.get("PSTACK_CLONE") and os.path.join(os.environ["PSTACK_CLONE"], "pstack"),
        os.environ.get("POTATO_RESEARCH_DIR") and os.path.join(os.environ["POTATO_RESEARCH_DIR"], "cursor-plugins", "pstack"),
        os.path.join(os.path.dirname(ROOT), "_research", "cursor-plugins", "pstack"),
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "_research", "cursor-plugins", "pstack"),
    ):
        if cand and os.path.isdir(os.path.join(cand, "skills")):
            return cand
    return None


def cmd_check(args):
    lock = load_lock()
    manifest = load_manifest()
    bad = check_manifest(lock, manifest)
    bad += check_outputs(lock, manifest)
    src = args.src or src_default()
    if src:
        try:
            ver = json.load(open(os.path.join(src, "plugin.json"), encoding="utf-8")).get("version")
        except Exception:
            ver = None
        if ver and ver != lock["version"]:
            bad.append(f"本地 pstack 版本 {ver} != lock {lock['version']}")
        with tempfile.TemporaryDirectory() as td:
            written, _skipped, problems = emit_all(src, td, manifest)
            bad += problems
            for e in manifest["entries"]:
                if e["port"] not in ("as-is", "adapt"):
                    continue
                a = os.path.join(OUT, e["name"])
                b = os.path.join(td, e["name"])
                for root, _d, files in os.walk(b):
                    for f in files:
                        p1 = os.path.join(root, f)
                        rel = os.path.relpath(p1, b)
                        p2 = os.path.join(a, rel)
                        if not os.path.exists(p2):
                            bad.append(f"{e['name']}/{rel}: 生成目录缺这个文件")
                        elif read_bytes(p1) != read_bytes(p2):
                            bad.append(f"{e['name']}/{rel}: 与重生成结果不一致（改了没重生成或手改）")
    else:
        print("source: SKIP（本机没有 pstack clone；只验清单与已发布目录，不验逐字节重生成）")
    for b in bad:
        print("  -", b)
    print(f"{'PASS' if not bad else 'FAIL'} / pstack-port · {len(manifest.get('entries', []))} 条 · {len(bad)} 处")
    return 1 if bad else 0


def cmd_list(args):
    manifest = load_manifest()
    for e in manifest["entries"]:
        if args.port and e["port"] not in args.port:
            continue
        touches = ",".join(e.get("touches", [])) or "-"
        note = e.get("note", "")
        print(f"{e['name']:42} {e['kind']:9} {e['port']:8} {touches:30} {note}")
    return 0


def cmd_sync(args):
    manifest = load_manifest()
    src = args.src or src_default()
    if not src:
        raise SystemExit("需要 --src 指向 pstack 目录（含 skills/ 与 plugin.json）")
    src = os.path.abspath(src)
    out = os.path.abspath(args.out)
    try:
        ver = json.load(open(os.path.join(src, "plugin.json"), encoding="utf-8")).get("version")
    except Exception:
        ver = None
    if ver != manifest["_meta"]["version"]:
        msg = f"源版本 {ver!r} 与清单锁定的 {manifest['_meta']['version']!r} 不一致；请先复核 pstack 更新 manifest"
        if not args.allow_version_mismatch:
            raise SystemExit(msg)
        print("WARN:", msg)
    os.makedirs(out, exist_ok=True)
    if args.only:
        wanted = set(args.only)
        for e in manifest["entries"]:
            if e["name"] in wanted and e["port"] in ("manual", "excluded"):
                print(f"SKIP {e['name']}: {e['port']} — {e.get('note','')}")
        manifest = dict(manifest)
        manifest["entries"] = [e for e in manifest["entries"]
                               if not wanted or e["name"] in wanted]
    written, skipped, problems = emit_all(src, out, manifest, clean=True)
    for n, port in skipped:
        print(f"SKIP {n} ({port})")
    for p in problems:
        print("PROBLEM", p)
    print(f"wrote {written} portable skills -> {out}  (skipped {len(skipped)})")
    return 1 if problems else 0


def cmd_emit(args):
    manifest = load_manifest()
    src = args.src or src_default()
    if not src:
        raise SystemExit("需要 --src 指向 pstack 目录")
    wanted = set(args.names)
    found = False
    problems = []
    for e in manifest["entries"]:
        if e["name"] not in wanted:
            continue
        found = True
        if e["port"] in ("manual", "excluded"):
            print(f"SKIP {e['name']}: {e['port']} — {e.get('note','')}")
            continue
        p = os.path.join(src, "skills", e["name"], "SKILL.md")
        rendered = render_skill(e["name"], read(p), e, manifest["_meta"]["repo_commit"])
        bad = blockers(rendered)
        if bad:
            problems.append(f"{e['name']}: 仍有 Cursor 绑定 {bad}")
            continue
        os.makedirs(args.out, exist_ok=True)
        write_tree(os.path.dirname(p), e["name"], rendered, args.out)
        print("wrote", os.path.join(args.out, e["name"], "SKILL.md"))
    if not found:
        print("没找到这些技能：", sorted(wanted))
        return 2
    for p in problems:
        print("PROBLEM", p)
    return 1 if problems else 0


def main(argv):
    ap = argparse.ArgumentParser(description="pstack -> harness-neutral portable skills")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ls = sub.add_parser("list")
    ls.add_argument("--port", action="append", choices=sorted(PORTS))
    ls.set_defaults(func=cmd_list)
    ck = sub.add_parser("check")
    ck.add_argument("--src")
    ck.set_defaults(func=cmd_check)
    sy = sub.add_parser("sync")
    sy.add_argument("--src")
    sy.add_argument("--out", required=True)
    sy.add_argument("--only", action="append")
    sy.add_argument("--allow-version-mismatch", action="store_true")
    sy.set_defaults(func=cmd_sync)
    em = sub.add_parser("emit")
    em.add_argument("names", nargs="+")
    em.add_argument("--src")
    em.add_argument("--out", required=True)
    em.set_defaults(func=cmd_emit)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
