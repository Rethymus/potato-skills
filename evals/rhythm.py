"""potato 节奏门禁：相邻元素之间的空隙，必须有人负责，而且不能小于 0.6 行。

为什么要有这个文件：上一轮把间距做成了六级序列 4/8/14/22/34/56，全部替换掉了
写死的数值，看起来做完了。但页面还是挤。根因是「0 不是一个数值」——表格跟在引言
后面时，引言没有 margin 规则，间隙就正好是 0，而 grep 数值永远 grep 不到「没有
规则」。所以这杆秤称的不是「某个值对不对」，是「每一对相邻元素有没有人负责」。

两段，各管一半：

A 静态（任何机器都能跑，CI 用这一段）
  读 docs/assets/site.css，断言四件事：
  1. 节奏 token 用 em 声明，不是 px。px 不随字号缩放，13px 的注释里 22px 是一行，
     16.5px 的引言里 22px 只有 0.75 行，同一个数在两层意思不同。
  2. 五类规则都在：默认段距、盒子之前、盒子之后、盒子接盒子、标题。
  3. 这些规则挂在 :is() 的父容器列表上，而不是只挂 .band —— 多页在 .band 里
     多一层 .wrap，只认 .band 会漏掉两页。
  4. 内容块不许再用裸 px 的 margin：那等于在 em 节奏里塞一颗定值钉子。

B 实测（本机有 Chrome 才跑；CI 上 SKIP，不算失败）
  打开目录里的每一页（随页面增加自动加进来），遍历每一对相邻元素，用实算的 gap ÷ 实际行高，输出最紧的几对。
  判据：
    · 任何一对的间隙为 0 → 失败（除非在表格里、或父元素是 display:contents）
    · 前一个是标题（h1–h4 / .item-title / .pgroup-head / .kicker）→ 只要求 > 0。
      标题本来就该贴住它的正文，要求它离开反而错了。
    · 其余各对 → gap / 行高 ≥ 0.6
  排除 .rail（目录是密集索引，不是正文）与 .card 内部（卡片用 flex gap，
  是紧凑单元，由 gap 而不是 margin 负责）。

用法: python evals/rhythm.py [-v]
退出码 0 = 通过或 B 段 SKIP，1 = 有违规。
"""

import glob
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSS = os.path.join(ROOT, "docs", "assets", "site.css")

TOKENS = ("--flow", "--flow-box", "--flow-tight", "--flow-head")

# 五类规则各自的指纹。指纹是「这行必须出现在某个选择器块里」的最短特征，
# 故意取得短，改注释不会误伤。
SIGNATURES = (
    ("默认段距", "* + * { margin-block-start: var(--flow); }"),
    ("盒子之前", "+ :is(.codebox, .table-wrap, .callout, .said, .grid) { margin-block-start: var(--flow-box); }"),
    ("盒子之后", ":is(.codebox, .table-wrap, .callout, .said, .grid) + * { margin-block-start: var(--flow-tight); }"),
    ("盒子接盒子", ":is(.codebox, .table-wrap, .callout, .said, .grid) + :is(.codebox, .table-wrap, .callout, .said, .grid) {"),
    ("标题", "+ :is(h2, h3) { margin-block-start: var(--flow-head); }"),
)

CONTENT_BLOCKS = (
    ".note", ".lede", ".said", ".codebox", ".table-wrap", ".callout",
    ".pgroup", ".pgroup-head", ".item-body", ".item-check", ".grid", ".kicker",
)


def read_css():
    with open(CSS, encoding="utf-8") as f:
        return f.read()


def blocks(css):
    """把样式表切成 (selector, decls)。只处理最外层，够用且不引第三方解析器。"""
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        out.append((m.group(1).strip(), m.group(2)))
    return out


def check_static(css, verbose):
    bad, notes = [], []
    # 比对前先把空白压平：样式表里为了可读性换行，签名不该因此失配
    norm = re.sub(r"\s+", " ", css)

    # 1. token 的单位
    for t in TOKENS:
        m = re.search(r"^\s*%s:\s*([^;]+);" % re.escape(t), css, re.M)
        if not m:
            bad.append(f"{t} 不存在——节奏没有基准值")
            continue
        val = m.group(1).strip()
        if not val.endswith("em"):
            bad.append(f"{t} = {val}，必须用 em：px 不会跟着字号缩放的层级变")
        else:
            notes.append(f"{t} = {val}")

    # 2/3. 五类规则与父容器列表
    for name, sig in SIGNATURES:
        if sig not in norm:
            bad.append(f"缺「{name}」规则（找不到 `{sig}`）")
    if ".band > .wrap" not in norm:
        bad.append(
            "节奏规则没认 .band > .wrap——多页在 .band 里多一层 .wrap，只挂 .band 会漏"
        )

    # 4. 内容块上的裸 px margin
    for sel, decl in blocks(css):
        if not any(b in sel for b in CONTENT_BLOCKS):
            continue
        for m in re.finditer(r"margin(?:-top|-block-start)?:\s*([^;]+);", decl):
            if re.search(r"\dpx", m.group(1)) and "var(" not in m.group(1):
                bad.append(f"`{sel}` 用裸 px 定间距：{m.group(0).strip()}")

    if verbose:
        print("节奏 token：" + "，".join(notes))
    return bad


# Chrome 的位置按环境变量拼，不写成字面量：字面量在发布卫生检查里就是本机路径，
# 而且写死 Program Files 的两种位数会把装在别处的浏览器漏掉。
CHROME_CANDIDATES = (
    (os.environ.get("CHROME_PATH"),)
    + tuple(
        os.path.join(os.environ[v], "Google", "Chrome", "Application", "chrome.exe")
        for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432")
        if os.environ.get(v)
    )
    + (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    )
)


def find_chrome():
    for c in CHROME_CANDIDATES:
        if c and os.path.exists(c):
            return c
    for name in ("chrome", "google-chrome", "chromium"):
        p = shutil.which(name)
        if p:
            return p
    return None


PROBE = r"""
<style>*,*::before,*::after{transition:none!important}</style>
<script>
setTimeout(function () {
  var rows = [];
  function cls(el) {
    var c = el.className && typeof el.className === "string"
      ? "." + el.className.trim().split(/\s+/).join(".") : "";
    return el.tagName.toLowerCase() + c;
  }
  function skip(el) {
    // 目录是索引，卡片是紧凑单元，表格内部靠行线分格，顶栏是工具条
    return !!(el.closest(".rail") || el.closest(".card") ||
              el.closest("table") || el.closest(".site-head"));
  }
  // 只量「普通块流」里的上下相邻：flex / grid 用 gap 排版，行内元素不吃 margin，
  // 定位元素跳出流，三者都不适用这条判据。
  function inFlow(el) {
    var cs = getComputedStyle(el);
    if (cs.position === "absolute" || cs.position === "fixed") return false;
    return !/^inline/.test(cs.display) && cs.display !== "contents";
  }
  function isBlockParent(el) {
    var d = getComputedStyle(el).display;
    return d === "block" || d === "flow-root" || d === "list-item";
  }
  function walk(parent) {
    if (!isBlockParent(parent)) return;
    var kids = [].slice.call(parent.children);
    for (var i = 1; i < kids.length; i++) {
      var prev = kids[i - 1], cur = kids[i];
      if (skip(cur) || skip(prev) || !inFlow(prev) || !inFlow(cur)) continue;
      var a = prev.getBoundingClientRect(), b = cur.getBoundingClientRect();
      if (!b.height) continue;
      // 内边距也是空：.item 的上下各 24px 是 padding，边框盒相贴但字离得很远
      var padA = parseFloat(getComputedStyle(prev).paddingBottom) || 0;
      var padB = parseFloat(getComputedStyle(cur).paddingTop) || 0;
      var gap = Math.round((b.top - a.bottom + padA + padB) * 10) / 10;
      if (gap < 0) continue;
      var cs = getComputedStyle(cur);
      var lead = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.5;
      rows.push([gap, lead, cls(prev) + " > " + cls(cur)].join("\t"));
    }
  }
  document.querySelectorAll("main *").forEach(walk);
  var pre = document.createElement("pre");
  pre.id = "rhythm-out";
  pre.textContent = rows.join("\n");
  document.body.appendChild(pre);
}, 400);
</script>
"""


def measure(chrome, verbose):
    pages = sorted(glob.glob(os.path.join(ROOT, "docs", "*.html")))
    tmp = tempfile.mkdtemp(prefix="potato-rhythm-")
    bad, worst = [], []
    for page in pages:
        with open(page, encoding="utf-8") as f:
            src = f.read()
        src = src.replace(
            'href="./assets/site.css"',
            'href="file:///%s"' % os.path.join(ROOT, "docs", "assets", "site.css").replace("\\", "/"),
        )
        src = src.replace(
            'src="./assets/app.js"',
            'src="file:///%s"' % os.path.join(ROOT, "docs", "assets", "app.js").replace("\\", "/"),
        )
        src = src.replace("</body>", PROBE + "</body>")
        probe = os.path.join(tmp, os.path.basename(page))
        with open(probe, "w", encoding="utf-8") as f:
            f.write(src)

        cmd = [
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--user-data-dir=" + os.path.join(tmp, "profile"),
            "--window-size=1280,900", "--dump-dom",
            "--virtual-time-budget=6000",
            "file:///" + probe.replace("\\", "/"),
        ]
        try:
            dom = subprocess.run(cmd, capture_output=True, text=True,
                                 timeout=90).stdout
        except subprocess.TimeoutExpired:
            bad.append(f"{os.path.basename(page)}: 浏览器 90 秒没返回")
            continue

        m = re.search(r'<pre id="rhythm-out">(.*?)</pre>', dom, re.S)
        if not m:
            bad.append(f"{os.path.basename(page)}: 没读到测量结果（探针没跑）")
            continue

        name = os.path.basename(page)
        # dump-dom 会把 > 转义成 &gt;，不还原的话分隔符对不上
        text = html.unescape(m.group(1))
        for line in text.splitlines():
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            gap, lead, pair = float(parts[0]), float(parts[1]), parts[2]
            ratio = gap / lead if lead else 0
            first = pair.split(" > ")[0]
            # summary 是折叠区的表头：它的正文就该贴住它，只要求 > 0。
            # 不把它算作标题，月份与条目的折叠头会被要求 0.6 行，折叠反而变松。
            heading = bool(re.match(r"h[1-4]\.?", first)) or first == "summary" or \
                any(k in first for k in (".item-title", ".pgroup-head", ".kicker"))
            # 列表项是段落内部的小格子，比段落紧一档是对的；其余各对按 0.6 行。
            need = 0.35 if first.rstrip(".") == "li" else 0.6
            if gap <= 0:
                bad.append(f"{name}: 间隙为 0 — {pair}")
            elif not heading and ratio < need:
                bad.append(f"{name}: {gap}px / 行高 {lead:.1f}px = "
                           f"{ratio:.2f}，低于 {need} — {pair}")
            worst.append((ratio, gap, lead, name, pair))

    worst.sort()
    if verbose:
        print("\n最紧的十对（gap ÷ 行高）:")
        for ratio, gap, lead, name, pair in worst[:10]:
            print(f"  {ratio:.2f}  {gap:>5.1f}px / {lead:5.1f}px  {name:<15}{pair}")
    return bad, worst


def main():
    verbose = "-v" in sys.argv or "--verbose" in sys.argv
    css = read_css()

    print("potato 节奏门禁 —— 空隙由后一个元素声明，且不小于 0.6 行\n")
    static_bad = check_static(css, verbose)
    print(f"A 静态：{len(SIGNATURES)} 类规则 + 4 个 em token + 内容块无裸 px")
    for b in static_bad:
        print(f"  - {b}")

    chrome = find_chrome()
    hot_bad = []
    if chrome:
        print(f"\nB 实测：{chrome}")
        hot_bad, worst = measure(chrome, verbose)
        pairs = len(worst)
        print(f"  量了 {pairs} 对相邻元素，违规 {len(hot_bad)} 处")
        for b in hot_bad[:20]:
            print(f"  - {b}")
        if len(hot_bad) > 20:
            print(f"  …另有 {len(hot_bad) - 20} 处")
    else:
        print("\nB 实测：SKIP（本机没有 Chrome）。CI 上也会 SKIP，"
              "这一段只在能跑浏览器的机器上生效。")

    bad = static_bad + hot_bad
    print(f"\n{'PASS' if not bad else 'FAIL'} / "
          f"{'A + B' if chrome else 'A（B 跳过）'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
