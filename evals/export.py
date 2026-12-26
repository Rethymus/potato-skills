"""机读导出。跑法:

  python evals/export.py --write     # 从三份源重新生成 docs/data/*.json 与 docs/llms.txt
  python evals/export.py --check     # 不写，只比对导出文件是否与源一致（门禁跑这个）

导出不新增事实：全部从 prompts/library.md、talks/entries.md、tracked/entries.md 读出来，
为每个条目/提示词给稳定 id（P-组-序号、N-场-节点、T-日期-序号），让别的 agent 能按 id 消费，
而不是只能读 HTML 或 Markdown。
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "docs", "data")


def block_scalar(chunk, name):
    bm = re.search(r"^- %s: \|\n((?:(?:[ \t]{4}.*|[ \t]*)\n)+)" % name, chunk, re.M)
    if not bm:
        return ""
    return "\n".join(ln[4:] if ln.startswith("    ") else ln
                     for ln in bm.group(1).rstrip().splitlines())


def parse_library(text):
    groups = []
    stage = ""
    cur = None
    for line in text.splitlines():
        m2 = re.match(r"^## (.+)$", line)
        if m2:
            title = m2.group(1).strip()
            stage = title if (title.startswith("阶段") or title.startswith("补遗")) else ""
            continue
        m3 = re.match(r"^### (\d+)\s+(.+)$", line)
        if m3:
            cur = {"id": int(m3.group(1)), "stage": stage,
                   "title": m3.group(2).strip(), "blocks": [], "_lines": []}
            groups.append(cur)
            continue
        if cur is not None:
            cur["_lines"].append(line)
    out = []
    for g in groups:
        body = "\n".join(g.pop("_lines"))
        prompts = []
        for i, m in enumerate(re.finditer(r"```[^\n]*\n(.*?)```", body, re.S), 1):
            txt = m.group(1).strip("\n")
            if not txt.strip():
                continue
            prompts.append({"id": f"P-{g['id']:02d}-{i:02d}", "index": i,
                            "lang": "zh" if re.search(r"[\u4e00-\u9fff]", txt) else "en",
                            "text": txt})
        out.append({"id": f"G-{g['id']:02d}", "group": g["id"], "stage": g["stage"],
                    "title": g["title"], "prompts": prompts})
    return {"source": "prompts/library.md", "groups": len(out),
            "prompt_count": sum(len(g["prompts"]) for g in out), "items": out}


def parse_talks(text):
    out = []
    for chunk in re.split(r"\n(?=## S-)", text):
        m = re.match(r"## (S-\d{2}) · (.+)", chunk.strip())
        if not m:
            continue
        f = {}
        head = chunk.split("\n### ", 1)[0]
        for k, v in re.findall(r"^- (\w+):[ \t]*(.*)$", head, re.M):
            f[k] = v.strip()
        nodes = []
        for sub in re.split(r"\n(?=### N-)", chunk)[1:]:
            nm = re.match(r"### (N-\d{2}-\d{2}) · ([^·]+) · (.+)", sub.strip())
            if not nm:
                continue
            nf = {"note": "", "core": ""}
            for k, v in re.findall(r"^- (\w+):[ \t]*(.*)$", sub, re.M):
                if v.strip() == "|":
                    continue
                nf[k] = v.strip()
            nf["prompt"] = block_scalar(sub, "prompt")
            nodes.append({"id": nm.group(1), "time": nm.group(2).strip(),
                          "title": nm.group(3).strip(), **nf})
        out.append({"id": m.group(1), "original_title": m.group(2).strip(),
                    "date": f.get("date"), "kind": f.get("kind"),
                    "venue": f.get("venue"), "length": f.get("length"),
                    "link": f.get("link"), "zh": f.get("zh"),
                    "summary": f.get("summary"), "node_count": len(nodes),
                    "nodes": nodes})
    return {"source": "talks/entries.md", "talks": len(out),
            "node_count": sum(t["node_count"] for t in out), "items": out}


def parse_tracked(text):
    out = []
    for chunk in re.split(r"\n(?=## T-)", text):
        m = re.match(r"## (T-\d{4}-\d{2}-\d{2}-\d{2}) · (.+)", chunk.strip())
        if not m:
            continue
        f = {}
        for k, v in re.findall(r"^- (\w+):[ \t]*(.*)$", chunk, re.M):
            if v.strip() == "|":
                f[k] = block_scalar(chunk, k)
                continue
            f[k] = v.strip()
        out.append({"id": m.group(1), "title": m.group(2).strip(),
                    "date": f.get("date"), "source": f.get("source"),
                    "zh": f.get("zh"), "ctx": f.get("ctx"), "quote": f.get("quote"),
                    "link": f.get("link"), "said": f.get("said"), "mine": f.get("mine"),
                    "hits": f.get("hits"), "status": f.get("status"),
                    "snapshot": f.get("snapshot"), "prompt": f.get("prompt", "")})
    return {"source": "tracked/entries.md", "entries": len(out), "items": out}


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def build():
    n_pb = len(glob.glob(os.path.join(ROOT, "playbooks", "*.md")))
    lib = parse_library(open(os.path.join(ROOT, "prompts/library.md"), encoding="utf-8").read())
    talks = parse_talks(open(os.path.join(ROOT, "talks/entries.md"), encoding="utf-8").read())
    tracked = parse_tracked(open(os.path.join(ROOT, "tracked/entries.md"), encoding="utf-8").read())
    files = {
        os.path.join(OUT_DIR, "prompts.json"): dumps(lib),
        os.path.join(OUT_DIR, "talks.json"): dumps(talks),
        os.path.join(OUT_DIR, "tracked.json"): dumps(tracked),
    }
    llms = f"""# potato

> Lauren Tan（@poteto）公开工作法的工程化整理：{n_pb} 个场景、18 组提示词、18 条原则、{tracked['entries']} 条追踪、{talks['talks']} 场演讲 {talks['node_count']} 个节点。每段结论标一手出处；能测的跑过预注册实验，测不了的写明原因。

## 页面

- 首页: https://rethymus.github.io/potato-skills/index.html
- 原则: https://rethymus.github.io/potato-skills/principles.html
- 场景: https://rethymus.github.io/potato-skills/playbooks.html
- 提示词: https://rethymus.github.io/potato-skills/prompts.html
- 演讲与访谈: https://rethymus.github.io/potato-skills/talks.html
- 追踪: https://rethymus.github.io/potato-skills/tracked.html
- 证据: https://rethymus.github.io/potato-skills/evidence.html

## 机读（从源文件生成，`python evals/export.py --check` 验同步）

- 提示词: https://rethymus.github.io/potato-skills/data/prompts.json （{lib['groups']} 组 / {lib['prompt_count']} 段，id 形如 P-16-01）
- 演讲与访谈: https://rethymus.github.io/potato-skills/data/talks.json （{talks['talks']} 场 / {talks['node_count']} 节点，id 形如 N-01-01）
- 追踪: https://rethymus.github.io/potato-skills/data/tracked.json （{tracked['entries']} 条，id 形如 T-2026-12-03-01）

## 源文件

- `SKILL.md`（技能入口） / `PLAYBOOKS.md` / `CONTENT.md` / `sources.md` / `DESIGN.md`
"""
    files[os.path.join(ROOT, "docs", "llms.txt")] = llms
    return files


def main(argv):
    if "--write" in argv:
        os.makedirs(OUT_DIR, exist_ok=True)
        for p, body in build().items():
            current = open(p, encoding="utf-8").read() if os.path.exists(p) else None
            if current != body:
                open(p, "w", encoding="utf-8", newline="\n").write(body)
                print("wrote", os.path.relpath(p, ROOT))
            else:
                print("unchanged", os.path.relpath(p, ROOT))
        return 0
    if "--check" in argv:
        bad = []
        for p, body in build().items():
            rel = os.path.relpath(p, ROOT)
            if not os.path.exists(p):
                bad.append(f"缺导出文件 {rel}——跑 python evals/export.py --write")
            elif open(p, encoding="utf-8").read() != body:
                bad.append(f"{rel} 与源不一致——跑 python evals/export.py --write 再提交")
        for b in bad:
            print("  -", b)
        print(("FAIL" if bad else "PASS"), f"/ 导出 {len(build())} 个文件 · {len(bad)} 处")
        return 1 if bad else 0
    print("用法: export.py --write | --check")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
