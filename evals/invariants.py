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
        # 后面紧跟十六进制字符的一律当成色值（#0a0b0d），不是原则引用
        for m in re.finditer(r"#(\d{1,2})(?![0-9a-fA-F])", t):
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
    ("/potato 改写需求", ["/potato"]),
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
    # 组标题是二或三级（三级挂在「## 阶段N」底下），阶段标题不以数字开头，不会误匹配
    groups = re.findall(r"^#{2,3} (\d+)\s", lib, re.M)
    qh = open(os.path.join("docs", "prompts.html"), encoding="utf-8").read()
    # 页面上的组号写在 .pgroup-num 里；kicker 留给阶段标题，不再承担编号。
    page = [int(n) for n in re.findall(r'<span class="pgroup-num">(\d+)</span>', qh)]
    if not groups:
        bad.append("prompts/library.md 没有分组")
    elif len(page) != len(groups):
        bad.append(f"prompts.html 有 {len(page)} 组，prompts/library.md 有 {len(groups)} 组")
    for g in groups:
        if int(g) not in page:
            bad.append(f"prompts.html 缺第 {g} 组")

    # 顶部任务索引：必须存在、最多 8 条（多了就不是索引而是第二份目录）、
    # 每条都要指到真存在的组——任务短语对得上对不上仍要人读，这里只锁形状。
    ti = re.search(r'<nav class="taskindex".*?</nav>', qh, re.S)
    if not ti:
        bad.append("prompts.html 缺顶部任务索引 nav.taskindex")
    else:
        items = re.findall(r'<a href="#(p\d+)">', ti.group(0))
        if not items:
            bad.append("prompts.html 任务索引里没有链接")
        if len(items) > 8:
            bad.append(f"prompts.html 任务索引有 {len(items)} 条，超过 8 条")
        for t in items:
            if f'id="{t}"' not in qh:
                bad.append(f"prompts.html 任务索引指向不存在的 #{t}")
    return bad

check("I6", "预注册记录偏离", i6)
# ── I9 /potato 模式：路由落点、输出契约、出处闭包
def i9():
    bad = []
    for f in ("POTATO-MODE.md", "PERSONA.md"):
        if not os.path.exists(f):
            bad.append(f"缺 {f}")
            return bad
    mode = TEXT["POTATO-MODE.md"]
    persona = TEXT["PERSONA.md"]

    # 模式：进入 / 退出 / 三种回声 / 三个深度 / 四问 / 失控刹车 / 边界
    for h in ("## 扮什么", "## 三个深度", "## 回应前的四问",
              "## 失控的四种症状与刹车", "## 你只是在扮", "## 三种回声", "## 边界"):
        if h not in mode:
            bad.append(f"POTATO-MODE.md 缺一节：{h}")
    for cue in ("/potato off", "例子一", "例子二", "例子三", "例子四"):
        if cue not in mode:
            bad.append(f"POTATO-MODE.md 缺：{cue}")
    if "/potato off" not in TEXT[S]:
        bad.append("SKILL.md 没写 /potato off，进得去出不来")

    # 六节改写契约只认 A 回声自己的段：标签在例子与别的段里也有，全文件查会被骗过
    asec = re.search(r"### A .*?\n(.*?)\n### B", mode, re.S)
    if not asec:
        bad.append("POTATO-MODE.md 找不到 A 回声段")
    else:
        for h in ("## 你想要什么", "## 我猜你其实要解决的是", "## 这句话的问题",
                  "## 改写后的 prompt", "## 为什么这么改", "## 接下来"):
            if h not in asec.group(1):
                bad.append(f"POTATO-MODE.md 的 A 回声契约缺一节：{h}")

    # 公理必须可数：四条 + 三步推导
    if "四条公理" not in persona:
        bad.append("PERSONA.md 缺「四条公理」")
    if "三步" not in persona:
        bad.append("PERSONA.md 缺「怎么推一道没见过的题」三步")
    if len(re.findall(r"^\d+\. \*\*", persona, re.M)) < 4:
        bad.append("PERSONA.md 的公理条目不足 4 条")

    # 发现层要与正文一致：description 与路由行都必须说「模式」，不能只说「改写」
    desc = next((l for l in TEXT[S].splitlines() if l.startswith("description:")), "")
    if "/potato" not in desc or not any(k in desc for k in ("模式", "回声", "扮")):
        bad.append("SKILL.md 的 description 还把 /potato 写成需求改写器，没提模式")
    route_rows = [l for l in TEXT[S].splitlines() if l.startswith("|") and "/potato" in l]
    if not route_rows or not any(k in route_rows[0] for k in ("模式", "回声")):
        bad.append("SKILL.md 路由表的 /potato 行还没写成模式")

    # 三个回声的标签逐项锁在自己的段里：全文件查会被下面三个例子骗过
    b_sec = re.search(r"### B .*?\n(.*?)\n### C", mode, re.S)
    c_sec = re.search(r"### C .*?\n(.*?)\n---", mode, re.S)
    if not b_sec:
        bad.append("POTATO-MODE.md 找不到 B 回声段")
    else:
        for label in ("结论：", "依据：", "如果是我：", "什么会让我改主意："):
            if label not in b_sec.group(1):
                bad.append(f"B 回声缺一行：{label}")
    if not c_sec:
        bad.append("POTATO-MODE.md 找不到 C 回声段")
    else:
        for label in ("目标（复述）：", "最小一步：", "验收："):
            if label not in c_sec.group(1):
                bad.append(f"C 回声缺一行：{label}")

    # 三个深度与失控四症状，逐项点名
    for k in ("台词级", "判断级", "人格级"):
        if k not in mode:
            bad.append(f"三个深度缺一层：{k}")
    for k in ("教条化", "装腔", "编造", "揽活"):
        if k not in mode:
            bad.append(f"失控症状缺一条：{k}")

    # 四问必须是四条编号
    qsec = re.search(r"## 回应前的四问\n(.*?)\n## ", mode, re.S)
    if not qsec:
        bad.append("POTATO-MODE.md 找不到「回应前的四问」正文")
    else:
        n_q = len(re.findall(r"^\d+\. ", qsec.group(1), re.M))
        if n_q < 4:
            bad.append(f"回应前的四问只有 {n_q} 条")

    # 边界至少四条
    boundsec = re.search(r"## 你只是在扮（边界）\n(.*?)\n## ", mode, re.S)
    if not boundsec:
        bad.append("POTATO-MODE.md 找不到「你只是在扮（边界）」正文")
    else:
        n_b = len(re.findall(r"^- ", boundsec.group(1), re.M))
        if n_b < 4:
            bad.append(f"边界只有 {n_b} 条，少于 4 条")

    # 提问上限只能是一个值：A 回声与 PERSONA 必须一致
    if "最多问一个问题" not in mode:
        bad.append("A 回声缺「最多问一个问题」")
    if "最多一个" not in persona:
        bad.append("PERSONA 的提问上限没对上（应为最多一个）")
    if "最多两个" in persona or "最多两个" in mode:
        bad.append("提问上限自相矛盾：出现「最多两个」")

    # 出处闭包：引用的条目与组号必须存在
    ent = open("tracked/entries.md", encoding="utf-8").read()
    for tid in set(re.findall(r"T-\d{4}-\d{2}-\d{2}-\d{2}", persona)):
        if tid not in ent:
            bad.append(f"PERSONA.md 引用了不存在的条目 {tid}")
    lib = open("prompts/library.md", encoding="utf-8").read()
    groups = {int(x) for x in re.findall(r"^#{2,3} (\d+)\s", lib, re.M)}
    for g in set(re.findall(r"第 (\d+) 组", persona + mode)):
        if int(g) not in groups:
            bad.append(f"引用了不存在的第 {g} 组")
    return bad


check("I9", "/potato 模式：契约齐全、出处闭包", i9)

# ── I10 英文入口与中文原稿结构对齐（只锁形状，不评翻译质量）
def i10():
    bad = []
    if not os.path.exists("SKILL.en.md"):
        return ["缺 SKILL.en.md（英文入口）"]
    en = open("SKILL.en.md", encoding="utf-8").read()
    zh = TEXT[S]
    v_zh = re.search(r"^version:\s*(\S+)\s*$", zh, re.M)
    v_en = re.search(r"^version:\s*(\S+)\s*$", en, re.M)
    if not v_en:
        bad.append("SKILL.en.md 缺 version")
    elif v_zh and v_en.group(1) != v_zh.group(1):
        bad.append(f"SKILL.en.md version {v_en.group(1)} 与 SKILL.md {v_zh.group(1)} 不一致")
    for cue in ("/potato", "/potato off"):
        if cue not in en:
            bad.append(f"SKILL.en.md 缺 {cue}")
    # 路由目标两边必须一致：英文入口不许漏掉任何一个 playbook
    zh_targets = set(re.findall(r"playbooks/[a-z-]+\.md", zh))
    en_targets = set(re.findall(r"playbooks/[a-z-]+\.md", en))
    if zh_targets != en_targets:
        bad.append(f"路由目标不一致：只在中文 {sorted(zh_targets - en_targets)}，只在英文 {sorted(en_targets - zh_targets)}")
    # 六条不变量在英文入口里要能数出来
    if len(re.findall(r"^\d+\. \*\*", en, re.M)) < 6:
        bad.append("SKILL.en.md 的编号条目少于 6 条")
    # 每个 playbook 开头 8 行内要有一行英文用途/出口
    import glob as _g
    for f in sorted(_g.glob("playbooks/*.md")):
        head = "\n".join(open(f, encoding="utf-8").read().split("\n")[:8])
        if "> **EN** — Use when" not in head:
            bad.append(f"{f}: 开头 8 行内缺 `> **EN** — Use when` 一行（英文读者只有中文）")
    return bad


check("I10", "英文入口与中文原稿结构对齐", i10)

check("I7", "站点与源文件同步", i7)


# ── I8 覆盖矩阵能验：`已进 · NN 组` 必须指向真存在、且真提到这个技能的那一组
#     上一版把 no-prose 写成 11 组（实际在 10 组），表看着全绿、指过去是另一条。
def i8():
    bad = []
    c = TEXT.get("CONTENT.md", "")
    if not c:
        return ["CONTENT.md 不存在"]
    lib = open("prompts/library.md", encoding="utf-8").read()
    secs, cur = {}, None
    for line in lib.splitlines():
        m = re.match(r"^#{2,3} (\d+)\s", line)
        if m:
            cur = int(m.group(1))
            secs[cur] = []
        elif cur is not None:
            secs[cur].append(line)
    refs = 0
    for line in c.splitlines():
        m = re.match(r"\|\s*\d+\s*\|\s*`([^`]+)`\s*\|.*?\|\s*已进\s*·\s*(\d+)\s*组", line)
        if not m:
            continue
        refs += 1
        skill, n = m.group(1), int(m.group(2))
        body = "\n".join(secs.get(n, []))
        if n not in secs:
            bad.append(f"CONTENT.md 提到第 {n} 组（{skill}），library.md 没有这一组")
        elif skill not in body:
            bad.append(f"CONTENT.md 说 `{skill}` 在第 {n} 组，但那组正文里没有这个名字")
    if not refs:
        bad.append("CONTENT.md 里没有一行「已进 · NN 组」——表空了，或者格式变了")
    return bad


check("I8", "覆盖矩阵能验：组号与技能名对得上", i8)



fails = [r for r in results if not r[2]]
print("potato 不变量检查 —— 沿加载路径 SKILL.md -> 路由 -> 具体文件")
print(f"检查对象: {len(FILES)} 个内容文件\n")
for cid, title, ok, bad in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {cid} {title}")
    for b in bad:
        print(f"       - {b}")
print(f"\n{len(fails)} 项失败 / {len(results)}")
sys.exit(1 if fails else 0)
