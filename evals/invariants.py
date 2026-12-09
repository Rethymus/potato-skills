"""potato 不变量检查器。沿真实加载路径读包：SKILL.md -> 路由 -> 具体文件。

用法: python evals/invariants.py
退出码 0 = 全部通过, 1 = 有失败。
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FILES = [f for f in glob.glob("**/*.md", recursive=True) if not f.startswith("evals")]
TEXT = {f: open(f, encoding="utf-8").read() for f in FILES}
P = "PRINCIPLES.md"
S = "SKILL.md"

results = []


def check(cid, title, fn):
    try:
        bad = fn()
    except Exception as e:
        results.append((cid, title, False, [f"检查器异常: {e}"]))
        return
    results.append((cid, title, not bad, bad))


# ── I1 引用闭包：包内每个 #N 都必须能解析到现存原则；墓碑不得沿用指针语法
def i1():
    defs = {int(x) for x in re.findall(r"^### (\d+)\.", TEXT[P], re.M)}
    bad = []
    for f, t in TEXT.items():
        for m in re.finditer(r"#(\d{1,2})(?!\d)", t):
            n = int(m.group(1))
            ctx = t[max(0, m.start() - 8):m.start()]
            if n not in defs:
                bad.append(f"{f}: `#{n}` 无对应小节（前文: …{ctx.strip()[-6:]}）")
    for f, t in TEXT.items():
        for m in re.finditer(r"原\s*#\d+", t):
            bad.append(f"{f}: 墓碑沿用指针语法 `{m.group(0)}`，与活引用不可区分")
    return sorted(set(bad))


# ── I2 编号映射必须机读且跨文件自洽，不能只靠一段散文
def i2():
    bad = []
    block = re.search(r"编号映射（机读.*?）\s*\n(.*?)-->", TEXT[P], re.S)
    if not block:
        return ["PRINCIPLES.md 缺少机读编号映射块（散文说明不可校验）"]
    rows = re.findall(r"^(\d+) -> (\S+) \| (\S+)$", block.group(1), re.M)
    if not rows:
        return ["编号映射块存在但无可解析行"]
    defs = {int(x) for x in re.findall(r"^### (\d+)\.", TEXT[P], re.M)}
    gaps = {n for n in range(1, max(defs) + 1) if n not in defs}
    mapped = {int(n) for n, _, _ in rows}
    if gaps - mapped:
        bad.append(f"编号空洞未映射: {sorted(gaps - mapped)}")
    for n, path, name in rows:
        if not os.path.exists(path):
            bad.append(f"映射 #{n} 指向不存在的文件 {path}")
        elif name not in TEXT.get(path, open(path, encoding="utf-8").read()):
            bad.append(f"映射 #{n} 的目标 {path} 里找不到「{name}」")
    if "编号映射" not in TEXT[S]:
        bad.append("SKILL.md 未提及编号映射，入口不可发现")
    return bad


# ── I3 版本可判定
def i3():
    fm = re.match(r"^---\n(.*?)\n---", TEXT[S], re.S)
    if not fm:
        return ["SKILL.md 无 frontmatter"]
    if not re.search(r"^version:\s*\d+\.\d+\.\d+\s*$", fm.group(1), re.M):
        return ["SKILL.md frontmatter 缺 version: x.y.z"]
    return []


# ── I4 description 承诺的每项能力，路由表必须有落点
CAPS = [
    ("写代码/修 bug", ["修 bug", "写代码"]),
    ("调性能", ["慢", "性能"]),
    ("重构", ["重构", "结构要改"]),
    ("加功能", ["加新功能", "加功能"]),
    ("清理规则文件", ["AGENTS.md"]),
    ("设计提示词", ["提示词"]),
    ("并行", ["并行"]),
    ("长跑", ["长跑", "无人值守"]),
    ("把模糊需求说清楚", ["模糊", "说清楚", "需求澄清"]),
    ("摸清子系统", ["子系统", "怎么跑"]),
    ("验收", ["确认", "验收"]),
]


def i4():
    sec = re.search(r"## 路由\n(.*?)\n## ", TEXT[S], re.S)
    if not sec:
        return ["找不到路由段"]
    body = sec.group(1)
    bad = []
    for cap, kws in CAPS:
        if not any(k in body for k in kws):
            bad.append(f"description 承诺「{cap}」，路由表无落点（试过关键词 {kws}）")
    return bad


# ── I5 每个可加载单元自带前置条件，否则单独加载不自解释
def i5():
    bad = []
    for f in sorted(glob.glob("playbooks/*.md")):
        head = "\n".join(open(f, encoding="utf-8").read().split("\n")[:8])
        if not re.search(r"用于|适用于|触发|什么时候", head):
            bad.append(f"{f}: 开头 8 行内无前置条件说明")
    return bad


# ── I6 预注册必须记录偏离，且偏离要带时间与后果
def i6():
    t = open("evals/prereg.md", encoding="utf-8").read()
    if "## 偏离记录" not in t:
        return ["prereg.md 无「偏离记录」节：跑完后改判无法追责"]
    sec = t.split("## 偏离记录", 1)[1]
    items = re.findall(r"^\d+\.\s", sec, re.M)
    if len(items) < 2:
        return [f"偏离记录条目不足（{len(items)} 条），至少应含天花板分支与时间戳两处"]
    if not re.search(r"\d{4}-\d{2}-\d{2}", sec):
        return ["偏离记录缺日期"]
    return []


check("I1", "引用闭包 / 墓碑语法", i1)
check("I2", "编号映射机读且跨文件自洽", i2)
check("I3", "版本可判定", i3)
check("I4", "description 能力全部可路由", i4)
check("I5", "单元自带前置条件", i5)

# ── I7 站点与源文件同步：页面里写死的数字必须能在源文件里对上
def i7():
    bad = []
    pages = sorted(glob.glob("docs/*.html"))
    if not pages:
        return ["docs/ 下没有页面"]
    ver = re.search(r"^version:\s*(\d+\.\d+\.\d+)\s*$", TEXT[S], re.M)
    if not ver:
        return ["SKILL.md 无 version，站点无从对齐"]
    for p in pages:
        h = open(p, encoding="utf-8").read()
        if "potato v" + ver.group(1) not in h:
            bad.append(f"{p}: 页脚版本不是 v{ver.group(1)}")
        for href in re.findall(r'href="\./([A-Za-z0-9_.-]+\.html)"', h):
            if not os.path.isfile(os.path.join("docs", href)):
                bad.append(f"{p}: 指向不存在的 {href}")

    ph = open(os.path.join("docs", "principles.html"), encoding="utf-8").read()
    for n, name in re.findall(r"^### (\d+)\.\s*([^\n（(]+)", TEXT[P], re.M):
        if f'<span class="item-num">{int(n):02d}</span>' not in ph:
            bad.append(f"principles.html 缺原则 #{n}（{name.strip()}）")

    bh = open(os.path.join("docs", "playbooks.html"), encoding="utf-8").read()
    for f in sorted(glob.glob("playbooks/*.md")):
        stem = os.path.basename(f)[:-3]
        if f'<div class="num">{stem}</div>' not in bh:
            bad.append(f"playbooks.html 缺场景 {stem}")

    lib = open("prompts/library.md", encoding="utf-8").read()
    groups = re.findall(r"^## (\d+)\s", lib, re.M)
    qh = open(os.path.join("docs", "prompts.html"), encoding="utf-8").read()
    if len(groups) != 9:
        bad.append(f"prompts/library.md 分组数变成 {len(groups)}，页面与文案要同步")
    for g in groups:
        if f'<div class="kicker">{int(g):02d}</div>' not in qh:
            bad.append(f"prompts.html 缺第 {g} 组")
    return bad

check("I6", "预注册记录偏离", i6)
check("I7", "站点与源文件同步", i7)


# ── I8 动效台账：页面声称的每一种效果，都必须被复述、被复刻、被关掉
# 台账在 docs/motion.html。判据不靠自觉：卡片缺降级说明、缺复刻 prompt、
# 首屏写的数字和卡片数对不上，都直接变红。
CN = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4,
      "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def cn2int(t):
    if t.isdigit():
        return int(t)
    if "十" in t:
        a, b = t.split("十", 1)
        return (CN.get(a, 1) if a else 1) * 10 + (CN.get(b, 0) if b else 0)
    return CN.get(t)


def i8():
    bad = []
    mp = os.path.join("docs", "motion.html")
    if not os.path.isfile(mp):
        return ["docs/motion.html 不存在，动效没有台账"]
    m = open(mp, encoding="utf-8").read()
    cards = re.findall(r'<article class="fx"([^>]*)>(.*?)</article>', m, re.S)
    if not cards:
        return ["motion.html 里没有 .fx 卡，台账是空的"]

    slugs, ids = [], []
    for attrs, body in cards:
        s = re.search(r'data-fx-doc="([^"]+)"', attrs)
        title = re.search(r"<h3>(.*?)</h3>", body, re.S)
        head = re.search(r'<span class="id">(\d+)</span>', body)
        name = re.sub(r"<[^>]+>", "", title.group(1)).strip() if title else "（无标题）"
        if not s:
            bad.append(f"有 .fx 卡缺 data-fx-doc：{name}")
            continue
        slug = s.group(1)
        slugs.append(slug)
        if head:
            ids.append(int(head.group(1)))
        if "降级" not in body:
            bad.append(f"fx:{slug}（{name}）没写降级——减少动态时变成什么，必须明说")
        if "<details" not in body:
            bad.append(f"fx:{slug}（{name}）没写复刻 prompt，别人无法重放")
    for slug in sorted({x for x in slugs if slugs.count(x) > 1}):
        bad.append(f"fx:{slug} 重复登记，slug 是引用键，必须唯一")

    if ids and ids != list(range(1, len(cards) + 1)):
        bad.append(f"卡片序号不连续或与顺序不符：{ids}")

    # 数字自洽：首屏「N 种动效」必须等于卡片数
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", m, re.S)
    if h1:
        claim = re.search(r"([零一二三四五六七八九十\d]+)\s*种动效",
                          re.sub(r"<[^>]+>", "", h1.group(1)))
        if not claim:
            bad.append("motion.html 首屏没写「N 种动效」，数量无从对齐")
        elif cn2int(claim.group(1)) != len(cards):
            bad.append(f"首屏写 {claim.group(1)} 种，实际登记 {len(cards)} 张卡")

    idx = open(os.path.join("docs", "index.html"), encoding="utf-8").read()
    for n, label in re.findall(r'<b data-count="(\d+)">\d+</b><span>([^<]+)</span>', idx):
        if label.strip() == "种动效" and int(n) != len(cards):
            bad.append(f"index.html 首屏写 {n} 种动效，台账登记 {len(cards)}")

    # 反向：页面里用到的 data-fx-doc 值必须在台账里存在（防止引用已删的条目）
    for p in sorted(glob.glob("docs/*.html")):
        for v in set(re.findall(r'data-fx-doc="([^"]+)"', open(p, encoding="utf-8").read())):
            if v not in slugs:
                bad.append(f"{p}: data-fx-doc=\"{v}\" 在台账里没有对应条目")

    # 降级不是口号：样式里必须真有减少动态的分支
    css = open(os.path.join("docs", "assets", "site.css"), encoding="utf-8").read()
    blk = re.search(r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{(.*)", css, re.S)
    tail = css[blk.start():] if blk else ""
    if not blk:
        bad.append("site.css 没有 prefers-reduced-motion: reduce 分支")
    elif "animation" not in tail or "transition" not in tail:
        bad.append("reduce 分支里既没关 animation 也没关 transition，降级是空话")
    return bad


check("I8", "动效登记可验收", i8)

fails = [r for r in results if not r[2]]
print("potato 不变量检查 —— 沿加载路径 SKILL.md -> 路由 -> 具体文件")
print(f"检查对象: {len(FILES)} 个内容文件\n")
for cid, title, ok, bad in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {cid} {title}")
    for b in bad:
        print(f"       - {b}")
print(f"\n{len(fails)} 项失败 / {len(results)}")
sys.exit(1 if fails else 0)
