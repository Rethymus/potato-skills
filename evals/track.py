"""时间流门禁。跑法: python evals/track.py [-v]

管的是「她说的」到「我提炼的」这一段别串味，以及条目别脱离原文：

  A 结构（CI 也跑）
    1. 每条以 `## T-YYYY-MM-DD-NN · 标题` 开头，编号唯一，日期与 `date` 字段一致
    2. 九个字段齐全；source / status 只能取枚举里的值
    3. quote ≤3 行、≤280 字符（短引不是搬运）
    4. `mine` 不许出现「她说 / 她认为 / 她主张 / 她指出」——那是 said 的活，混写就分不清哪句是她的
    5. 页面 `docs/tracked.html` 必须逐条出现编号与 quote 原文：改一处两边都得改
  B 逐字（本机有快照时）
    6. quote 去空白后必须是快照文本的子串；快照缺文件算红
    本地没有 `_research/` 时这一段 SKIP（CI 就是这样），并在输出里说明——
    不许把「没检查」写成「检查通过」。

退出码 0 = 符合，1 = 有一条不符。
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "tracked", "entries.md")
PAGE = os.path.join(ROOT, "docs", "tracked.html")
# 快照不进公开仓库：目录在包外三层（workspace 的 _research/tracked）
SNAPSHOT_ROOT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "_research")

FIELDS = ("date", "source", "quote", "zh", "ctx", "snapshot", "link",
          "said", "mine", "hits", "status", "prompt")
SOURCES = {"x", "github", "live", "podcast", "reply"}
STATUSES = {"new", "rewritten", "corrected"}
SAID_ONLY = ("她说", "她认为", "她主张", "她指出", "她强调")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def parse(text):
    """按 `## T-...` 切块，字段取 `- name: value`，prompt 取缩进块。"""
    entries = []
    for chunk in re.split(r"\n(?=## T-)", text):
        m = re.match(r"## (T-\d{4}-\d{2}-\d{2}-\d{2}) · (.+)", chunk.strip())
        if not m:
            continue
        tid, title = m.group(1), m.group(2).strip()
        fields = {}
        for name, val in re.findall(r"^- (\w+):[ \t]*(.*)$", chunk, re.M):
            if val.strip() == "|":
                # 块标量：缩进四格的续行。不展开的话 quote 会变成字面量 "|"，
                # 逐字比对就永远比的是竖线。
                # 块标量里允许空行：写成 [ \t]{4}.* 会在第一个空行截断，
                # prompt 只剩第一段，页面上就成了一行代码。
                bm = re.search(r"^- %s: \|\n((?:(?:[ \t]{4}.*|[ \t]*)\n)+)" % name,
                               chunk, re.M)
                if bm:
                    fields[name] = "\n".join(
                        ln[4:] for ln in bm.group(1).rstrip().splitlines())
                continue
            fields[name] = val.strip()
        entries.append({"id": tid, "title": title, "fields": fields})
    return entries


def check_structure(entries, verbose):
    bad = []
    seen = set()
    for e in entries:
        tid, f = e["id"], e["fields"]
        if tid in seen:
            bad.append(f"{tid}: 编号重复")
        seen.add(tid)
        if tid[2:12] != f.get("date", ""):
            bad.append(f"{tid}: 编号日期与 date={f.get('date', '-')} 不一致")
        for k in FIELDS:
            if not f.get(k):
                bad.append(f"{tid}: 缺字段 {k}")
        if f.get("source") and f["source"] not in SOURCES:
            bad.append(f"{tid}: source={f['source']} 不在 {'/'.join(sorted(SOURCES))}")
        if f.get("status") and f["status"] not in STATUSES:
            bad.append(f"{tid}: status={f['status']} 不在 {'/'.join(sorted(STATUSES))}")
        q = f.get("quote", "")
        for k, cap in (("zh", 140), ("ctx", 220)):
            v = f.get(k, "")
            if v and len(v) > cap:
                bad.append(f"{tid}: {k} {len(v)} 字符，超过 {cap}（短引/短语境）")
        if q:
            if len(q.splitlines()) > 3:
                bad.append(f"{tid}: quote {len(q.splitlines())} 行，超过 3 行")
            if len(q) > 280:
                bad.append(f"{tid}: quote {len(q)} 字符，超过 280")
        if f.get("prompt") and len(f["prompt"].splitlines()) < 2:
            bad.append(f"{tid}: prompt 只有 {len(f['prompt'].splitlines())} 行——"
                       "块标量可能被空行截断了")
        if f.get("link") and not f["link"].startswith("https://"):
            bad.append(f"{tid}: link 不是 https")
        snap = f.get("snapshot", "")
        if snap and not (snap.startswith("tracked/") and snap.endswith(".md")):
            bad.append(f"{tid}: snapshot={snap} 必须是 tracked/*.md")
        mine = f.get("mine", "")
        for w in SAID_ONLY:
            if w in mine:
                bad.append(f"{tid}: mine 里出现「{w}」——转述放 said，提炼放 mine")
        if verbose:
            print(f"  {tid}  {f.get('source','-'):<7}{f.get('status','-'):<10}{e['title'][:24]}")
    return bad


def check_page(entries, verbose):
    if not os.path.exists(PAGE):
        return [f"页面不存在：docs/tracked.html"]
    raw = open(PAGE, encoding="utf-8").read()
    body = html.unescape(raw)
    flat = norm(re.sub(r"<[^>]+>", " ", body))
    bad = []
    for e in entries:
        if e["id"] not in raw:
            bad.append(f"{e['id']}: 页面里没有这个编号（data-tid）")
        zh = norm(e["fields"].get("zh", ""))
        if zh and zh not in flat:
            bad.append(f"{e['id']}: 页面里的中文直译与条目源不一致")
        q = norm(e["fields"].get("quote", ""))
        if q and q not in flat:
            bad.append(f"{e['id']}: 页面里的 quote 与条目源不一致")
    n = len(re.findall(r'data-tid="T-', raw))
    if n != len(entries):
        bad.append(f"页面上 {n} 条，条目源 {len(entries)} 条——两边条数不同")
    if verbose:
        print(f"  页面条目 {n} · 条目源 {len(entries)}")
    return bad


def check_verbatim(entries, verbose):
    if not os.path.isdir(SNAPSHOT_ROOT):
        print("\nB 逐字：SKIP（本机没有 _research/ 快照目录）。CI 走这条，"
              "不把「没检查」写成「检查通过」。")
        return []
    print(f"\nB 逐字：{SNAPSHOT_ROOT}")
    bad, ok = [], 0
    for e in entries:
        snap = e["fields"].get("snapshot", "")
        path = os.path.join(SNAPSHOT_ROOT, snap)
        if not os.path.exists(path):
            bad.append(f"{e['id']}: 快照缺失 {snap}")
            continue
        text = norm(open(path, encoding="utf-8").read())
        q = norm(e["fields"].get("quote", ""))
        if q and q not in text:
            bad.append(f"{e['id']}: quote 在快照里找不到原文——不是逐字引用")
        else:
            ok += 1
    print(f"  逐字命中 {ok}/{len(entries)}")
    return bad


def main(argv):
    verbose = "-v" in argv or "--verbose" in argv
    if not os.path.exists(SRC):
        print(f"找不到条目源 {SRC}")
        return 1
    entries = parse(open(SRC, encoding="utf-8").read())
    print("potato 时间流门禁 —— 短引 + 出处 + 她说的/我提炼的分栏\n")
    print(f"A 结构：{len(entries)} 条")
    bad = check_structure(entries, verbose)
    bad += check_page(entries, verbose)
    for b in bad:
        print(f"  - {b}")

    verbatim = check_verbatim(entries, verbose)
    for b in verbatim:
        print(f"  - {b}")

    bad += verbatim
    print(f"\n{'PASS' if not bad else 'FAIL'} / {len(entries)} 条，{len(bad)} 处")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
