"""演讲与访谈门禁。跑法: python evals/talks.py [-v]

管三件事：

  A 结构
    1. 每场以 `## S-NN · 标题` 开头，编号唯一；字段齐全（date/kind/venue/length/link/zh/summary/nodes）
    2. kind 只能取 talk / podcast / interview；link 必须是 https；date 为 YYYY-MM-DD
    3. `nodes` 声明的数字必须等于该场实际的节点数
    4. 每个节点 `### N-xx-yy · 时间 · 标题`：时间只能是 mm:ss 或 `-`
    5. note ≤ 140 字；core ≤ 48 字；prompt 至少两行（块标量被空行截断时只剩一行）
  B 页面同步
    6. docs/talks.html 必须逐场出现 data-talk="S-xx"、逐节点出现 data-node="N-xx-yy"
    7. 场数、节点数两边一致；每场的 zh 与每个节点的 core 必须出现在页面正文里

退出码 0 = 符合，1 = 有一条不符。
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "talks", "entries.md")
PAGE = os.path.join(ROOT, "docs", "talks.html")

FIELDS = ("date", "kind", "venue", "length", "link", "zh", "summary", "nodes")
KINDS = {"talk", "podcast", "interview"}
TIME_RE = re.compile(r"^(\d{1,2}:\d{2}(?::\d{2})?|-)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def parse_scalar(chunk, name):
    """读 `- name: |` 的块标量（缩进四格，允许空行）。"""
    bm = re.search(r"^- %s: \|\n((?:(?:[ \t]{4}.*|[ \t]*)\n)+)" % name, chunk, re.M)
    if not bm:
        return ""
    return "\n".join(ln[4:] if ln.startswith("    ") else ln
                     for ln in bm.group(1).rstrip().splitlines())


def parse(text):
    talks = []
    for chunk in re.split(r"\n(?=## S-)", text):
        m = re.match(r"## (S-\d{2}) · (.+)", chunk.strip())
        if not m:
            continue
        tid, title = m.group(1), m.group(2).strip()
        head = chunk.split("\n### ", 1)[0]
        fields = {}
        for name, val in re.findall(r"^- (\w+):[ \t]*(.*)$", head, re.M):
            fields[name] = val.strip()
        nodes = []
        for sub in re.split(r"\n(?=### N-)", chunk)[1:]:
            nm = re.match(r"### (N-\d{2}-\d{2}) · ([^·]+) · (.+)", sub.strip())
            if not nm:
                continue
            nid, time_s, ntitle = nm.group(1), nm.group(2).strip(), nm.group(3).strip()
            nf = {}
            for name, val in re.findall(r"^- (\w+):[ \t]*(.*)$", sub, re.M):
                if val.strip() == "|":
                    continue
                nf[name] = val.strip()
            prompt = parse_scalar(sub, "prompt")
            if prompt:
                nf["prompt"] = prompt
            nodes.append({"id": nid, "time": time_s, "title": ntitle, "fields": nf})
        talks.append({"id": tid, "title": title, "fields": fields, "nodes": nodes})
    return talks


def check_structure(talks, verbose):
    bad = []
    seen_t, seen_n = set(), set()
    for t in talks:
        tid, f = t["id"], t["fields"]
        if tid in seen_t:
            bad.append(f"{tid}: 编号重复")
        seen_t.add(tid)
        for k in FIELDS:
            if not f.get(k):
                bad.append(f"{tid}: 缺字段 {k}")
        if f.get("date") and not DATE_RE.match(f["date"]):
            bad.append(f"{tid}: date={f['date']} 不是 YYYY-MM-DD")
        if f.get("kind") and f["kind"] not in KINDS:
            bad.append(f"{tid}: kind={f['kind']} 不在 {'/'.join(sorted(KINDS))}")
        if f.get("link") and not f["link"].startswith("https://"):
            bad.append(f"{tid}: link 不是 https")
        try:
            declared = int(f.get("nodes", "-1"))
        except ValueError:
            declared = -1
        if declared != len(t["nodes"]):
            bad.append(f"{tid}: nodes={f.get('nodes')} 但实际有 {len(t['nodes'])} 个节点")
        for n in t["nodes"]:
            nid, nf = n["id"], n["fields"]
            if nid in seen_n:
                bad.append(f"{nid}: 节点编号重复")
            seen_n.add(nid)
            if not nid.startswith("N-" + tid[2:] + "-"):
                bad.append(f"{nid}: 节点编号与所属场次 {tid} 不对应")
            if not TIME_RE.match(n["time"]):
                bad.append(f"{nid}: 时间「{n['time']}」既不是 mm:ss 也不是 -")
            for k in ("note", "core", "prompt"):
                if not nf.get(k):
                    bad.append(f"{nid}: 缺字段 {k}")
            if len(nf.get("note", "")) > 140:
                bad.append(f"{nid}: note {len(nf['note'])} 字，超过 140")
            if len(nf.get("core", "")) > 48:
                bad.append(f"{nid}: core {len(nf['core'])} 字，超过 48")
            p = nf.get("prompt", "")
            if p and len(p.splitlines()) < 2:
                bad.append(f"{nid}: prompt 只有 {len(p.splitlines())} 行——块标量可能被空行截断了")
            if p and len(p.strip()) < 30:
                bad.append(f"{nid}: prompt 太短（{len(p.strip())} 字）")
        if verbose:
            print(f"  {tid}  {f.get('date','-'):<11}{f.get('kind','-'):<10}{len(t['nodes'])} 节点  {t['title'][:34]}")
    return bad


def check_page(talks, verbose):
    if not os.path.exists(PAGE):
        return ["页面不存在：docs/talks.html"]
    raw = open(PAGE, encoding="utf-8").read()
    flat = norm(re.sub(r"<[^>]+>", " ", html.unescape(raw)))
    bad = []
    n_nodes = 0
    for t in talks:
        if f'data-talk="{t["id"]}"' not in raw:
            bad.append(f"{t['id']}: 页面里没有这场（data-talk）")
        zh = norm(t["fields"].get("zh", ""))
        if zh and zh not in flat:
            bad.append(f"{t['id']}: 页面里没有这场的中文标题")
        for n in t["nodes"]:
            n_nodes += 1
            if f'data-node="{n["id"]}"' not in raw:
                bad.append(f"{n['id']}: 页面里没有这个节点（data-node）")
            core = norm(n["fields"].get("core", ""))
            if core and core not in flat:
                bad.append(f"{n['id']}: 页面缺核心观点「{core[:16]}…」")
    p_talk = len(re.findall(r'data-talk="S-\d{2}"', raw))
    p_nodes = len(re.findall(r'data-node="N-\d{2}-\d{2}"', raw))
    if p_talk != len(talks):
        bad.append(f"页面 {p_talk} 场，条目源 {len(talks)} 场")
    if p_nodes != n_nodes:
        bad.append(f"页面 {p_nodes} 个节点，条目源 {n_nodes} 个")
    if verbose:
        print(f"  页面 {p_talk} 场 / {p_nodes} 节点 · 条目源 {len(talks)} 场 / {n_nodes} 节点")
    return bad


def main(argv):
    verbose = "-v" in argv or "--verbose" in argv
    if not os.path.exists(SRC):
        print("缺 talks/entries.md")
        return 1
    talks = parse(open(SRC, encoding="utf-8").read())
    print("potato 演讲与访谈门禁 —— 每场对得上源，每个节点页面里找得到\n")
    if not talks:
        print("  - 没有解析到任何场次（## S-NN 格式）")
        return 1
    bad = check_structure(talks, verbose)
    bad += check_page(talks, verbose)
    for b in bad:
        print(f"  - {b}")
    print(f"\n{'PASS' if not bad else 'FAIL'} / {len(talks)} 场 · {len(bad)} 处")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
