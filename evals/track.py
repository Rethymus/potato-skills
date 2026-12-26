"""时间流门禁。跑法: python evals/track.py [-v]

管的是「她说的」到「我提炼的」这一段别串味，以及条目别脱离原文：

  A 结构（CI 也跑）
    1. 每条以 `## T-YYYY-MM-DD-NN · 标题` 开头，编号唯一，日期与 `date` 字段一致
    2. 九个字段齐全；source / status 只能取枚举里的值
    3. quote ≤3 行、≤280 字符（短引不是搬运）
    4. `mine` 不许出现「她说 / 她认为 / 她主张 / 她指出」——那是 said 的活，混写就分不清哪句是她的
    5. 页面 `docs/tracked.html` 必须逐条出现编号与 quote 原文：改一处两边都得改
  C 新鲜度（公开可见）
    7. tracked/status.json 必须有 last_scanned / entries / newest_entry；entries 等于条目数、
       newest_entry 等于最新 date；last_scanned 距今天超过 7 天算红（流水线停了要露出来）
    8. docs/tracked.html 必须带 data-lastscan="YYYY-MM-DD" 且与 status.json 一致——
       读者能一眼分出「她没更新」还是「扫描停了」
  B 逐字（本机有快照时）
    6. quote 去空白后必须是快照文本的子串；快照缺文件算红
    本地没有 `_research/` 时这一段 SKIP（CI 就是这样），并在输出里说明——
    不许把「没检查」写成「检查通过」。

退出码 0 = 符合，1 = 有一条不符。
"""
import datetime
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "tracked", "entries.md")
PAGE = os.path.join(ROOT, "docs", "tracked.html")
# 快照不进公开仓库：目录在 workspace 的 _research/tracked。
# 默认取包外三层的 _research；仓库装在别处（如 ~/.agents/skills/potato）时用
# 环境变量 POTATO_RESEARCH_DIR 指到 workspace 的 _research（见 DESIGN.md）。
SNAPSHOT_ROOT = os.environ.get("POTATO_RESEARCH_DIR") or os.path.join(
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


STALE_DAYS = 7
STATUS = os.path.join(ROOT, "tracked", "status.json")


def check_status(entries, verbose):
    """C 新鲜度：状态文件 + 页面上的最近扫描日期。"""
    bad = []
    if not os.path.exists(STATUS):
        return ["缺 tracked/status.json——读者分不出「没更新」还是「扫描停了」"]
    try:
        st = json.load(open(STATUS, encoding="utf-8"))
    except Exception as e:
        return [f"tracked/status.json 不是合法 JSON：{e}"]
    for k in ("last_scanned", "entries", "newest_entry"):
        if k not in st:
            bad.append(f"status.json 缺字段 {k}")
    if bad:
        return bad
    for k in ("last_scanned", "newest_entry"):
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(st[k])):
            bad.append(f"status.json 的 {k}={st[k]!r} 不是 YYYY-MM-DD")
    if str(st.get("entries")) != str(len(entries)):
        bad.append(f"status.json entries={st.get('entries')}，条目源有 {len(entries)} 条")
    newest = max((e["fields"].get("date", "") for e in entries), default="")
    if st.get("newest_entry") != newest:
        bad.append(f"status.json newest_entry={st.get('newest_entry')}，条目源最新是 {newest}")
    srcs = st.get("sources")
    if not isinstance(srcs, list) or not srcs or not all(isinstance(x, str) and x for x in srcs):
        bad.append("status.json sources 必须是非空字符串数组")
        srcs = []
    ss = st.get("source_status")
    if not isinstance(ss, dict):
        bad.append("status.json 缺 source_status——抓取失败与「没新内容」会混在一起")
        ss = {}
    elif srcs:
        if set(ss) != set(srcs):
            bad.append(f"status.json source_status 键 {sorted(ss)} 与 sources {sorted(srcs)} 不一致")
        for name in srcs:
            v = ss.get(name)
            if v not in ("ok", "fail"):
                bad.append(f"status.json source_status[{name}]={v!r} 只能是 ok/fail")
    try:
        last = datetime.date.fromisoformat(str(st["last_scanned"]))
        age = (datetime.date.today() - last).days
        if age < 0:
            bad.append(f"status.json last_scanned={last} 在未来")
        elif age > STALE_DAYS:
            bad.append(f"status.json last_scanned={last}，距今 {age} 天（>{STALE_DAYS}）——扫描流水线可能停了")
    except ValueError:
        bad.append(f"status.json last_scanned 不是日期：{st.get('last_scanned')!r}")
    # 页面必须把最近扫描日期露出来
    if os.path.exists(PAGE):
        raw = open(PAGE, encoding="utf-8").read()
        m = re.search(r'data-lastscan="(\d{4}-\d{2}-\d{2})"', raw)
        if not m:
            bad.append("docs/tracked.html 缺 data-lastscan（读者看不到最近扫描时间）")
        elif m.group(1) != st["last_scanned"]:
            bad.append(f"页面 data-lastscan={m.group(1)} 与 status.json 的 {st['last_scanned']} 不一致")
        if st["last_scanned"] not in raw:
            bad.append(f"页面没有显示最近扫描日期 {st['last_scanned']}")
        if srcs:
            expect = ",".join(f"{n}:{ss.get(n, '?')}" for n in srcs)
            ms = re.search(r'data-sources="([^"]+)"', raw)
            if not ms:
                bad.append("docs/tracked.html 缺 data-sources（读者看不出各源成败）")
            elif ms.group(1) != expect:
                bad.append(f"页面 data-sources={ms.group(1)} 与 status.json 的 {expect} 不一致")
            failed = [n for n in srcs if ss.get(n) == "fail"]
            if failed:
                label = f"{len(failed)}/{len(srcs)} 源失败"
            else:
                label = f"{len(srcs)}/{len(srcs)} 源正常"
            if label not in raw:
                bad.append(f"页面没有显示源状态「{label}」")
    if verbose:
        print(f"  C 新鲜度：last_scanned={st['last_scanned']} · entries={st['entries']} · newest={st['newest_entry']} · source_status={ss}")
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
    bad += check_status(entries, verbose)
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
