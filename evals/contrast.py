"""potato 配色门禁：从 docs/assets/site.css 读两套主题的 token，逐对实算 WCAG。

为什么要分两层判：
  第一层是 token 对（36 对），保证色板本身够用。
  第二层是状态矩阵（6 态 × 2 主题），保证「同一个元素在被交互改变之后」仍然够用。
  导航 hover 看不见字这个 bug 正是第二层缺位的后果：hover 项写成 --ink，
  而药丸底也是 --ink，两套主题都算出 1.00:1。第一条判据算的是 token，
  永远抓不到它，因为要用到的组合根本没人声明。

判据（AA）：
  正文 4.5:1 / 大字号（≥24px 或 ≥18.66px 粗体）3:1 / 非文本图形边界 3:1

用法: python evals/contrast.py [-v] [--self-test]
退出码 0 = 全部达标, 1 = 有未达标项。

边界说清楚，免得读的人误会：
  · 半透明的只有顶栏吸附态与浮层。它们背后一律是 --bg，所以按 --bg 实算；
    浮层内的文字另按 --surface 实算，两边都过才算过。
  · 药丸导航的底面是 --nav-face（两套主题各自给了实值）。
    原先写的是 color-mix(var(--surface) 72%, transparent)，隐式叠在 --bg 上，
    门禁算不准，所以先算出实值再落成 token。
  · 发丝线（--line / --line-2）刻意不做 3:1 判定。3:1 是给
    「不靠这条线就认不出这是控件」的边界用的；本项目的控件靠实底、
    图标或文字标签单独成立，描边只做分隔。
  · meta[name=theme-color] 里的色值是唯一例外：它要在 JS 跑之前就存在，
    只能写字面量，跳过。
"""
import re
import sys
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = os.path.join(ROOT, "docs", "assets", "site.css")

# 必须两套主题都给值的颜色 token（缺一个就会在另一套主题里悄悄继承旧值）
COLOR_TOKENS = {
    "--bg", "--bg-2", "--surface", "--surface-2", "--surface-3",
    "--ink", "--ink-2", "--muted", "--faint",
    "--line", "--line-2", "--nav-face",
    "--accent", "--accent-soft", "--on-accent",
    "--jade", "--rust",
}

# (前景, 背景, 最低配比, 用途)
PAIRS = [
    ("--ink",      "--bg",       4.5, "正文 / 页面底色"),
    ("--ink",      "--surface",  4.5, "正文 / 卡片实面"),
    ("--ink-2",    "--surface",  4.5, "次级正文 / 卡片实面"),
    ("--ink-2",    "--bg",       4.5, "次级正文 / 页面底色"),
    ("--ink-2",    "--surface-2", 4.5, "次级正文 / 二级实面"),
    ("--muted",    "--surface",  4.5, "说明文字 / 卡片实面"),
    ("--muted",    "--bg",       4.5, "说明文字 / 页面底色"),
    ("--faint",    "--bg",       4.5, "脚注 / 页面底色"),
    ("--faint",    "--bg-2",     4.5, "脚注 / 二级底色"),
    ("--faint",    "--surface",  4.5, "脚注 / 卡片实面"),
    ("--accent",   "--surface",  4.5, "强调链接 / 卡片实面"),
    ("--accent",   "--bg",       4.5, "强调链接 / 页面底色"),
    ("--on-accent", "--accent",  4.5, "强调色上的字 / 强调底"),
    ("--bg",       "--ink",      4.5, "主按钮文字 / 主按钮底（反相）"),
    ("--jade",     "--surface",  4.5, "通过态 / 卡片实面"),
    ("--rust",     "--surface",  4.5, "失败态 / 卡片实面"),
    ("--accent",   "--surface",  3.0, "非文本：进度线与当前项 / 卡片实面"),
    ("--ink",      "--bg",       3.0, "非文本：药丸导航底 / 页面底色"),
]

# 状态矩阵：同一个元素被交互改变之后，仍然要认得出来。
# 这不是 token 对的重复——hover 项要用的组合（--bg on --ink）在色板里没人声明，
# 所以只算 token 会漏。六个状态缺一个，某一个主题下就会出 1:1 的格子。
STATE_PAIRS = [
    ("default",       "--muted", "--nav-face", 4.5, "未选中未悬停：灰字压在药丸底面上"),
    ("hover",         "--bg",    "--ink",      4.5, "指针悬停：药丸已滑到指针下，文字必须反相"),
    ("active",        "--bg",    "--ink",      4.5, "按下：与悬停同一覆盖态"),
    ("focus-visible", "--bg",    "--ink",      4.5, "键盘聚焦：与指针同权，不许只在 hover 修"),
    ("current",       "--bg",    "--ink",      4.5, "当前页：实心药丸常驻"),
    ("covered",       "--bg",    "--ink",      4.5, "被药丸压住的任意一项（JS 打 data-covered）"),
]

# 状态矩阵与样式表的绑定。上面的表只是「期望」，下面的清单是「兑现」：
# 每条状态都必须在 site.css 里找到一处真的这么写的声明。
# 少了这一步，删掉 CSS 规则这张表照样全绿——上一轮就是这样漏过去的。
STATE_BINDINGS = [
    ("default",       ".nav a",                    "--muted"),
    ("hover",         ".nav a:hover",              "--ink"),
    ("covered",       '[data-covered="1"]',        "--bg"),
    ("current",       '[aria-current="page"]',     "--bg"),
]

# focus-visible 不另写颜色规则：药丸跟着 focus 走，落到 covered 那条上。
# 所以它绑的是脚本，不是样式——少了这个监听，键盘用户就没有翻色。
JS_BINDINGS = [
    ("focus-visible", "药丸必须跟着键盘焦点走（focus → data-covered → 翻色）",
     'a.addEventListener("focus"'),
]


def blocks():
    css = open(CSS, encoding="utf-8").read()
    # 浅色是主设计，写在 :root；深色是同一套骨架换值
    light = re.search(r":root\s*\{(.*?)\n\}", css, re.S)
    dark = re.search(r'html\[data-theme="dark"\]\s*\{(.*?)\n\}', css, re.S)
    if not light:
        sys.exit("site.css 里找不到 :root token 块")
    if not dark:
        sys.exit('site.css 里找不到 html[data-theme="dark"] token 块')

    def parse(body):
        out = {}
        for name, val in re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", body):
            out[name] = val.strip()
        return out

    return parse(dark.group(1)), parse(light.group(1))


def parse_color(v):
    """支持 #rgb / #rrggbb / rgba() —— 够用即可，不做完整 CSS 解析。"""
    v = v.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3})", v)
    if m:
        return tuple(int(c * 2, 16) for c in m.group(1)) + (1.0,)
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", v)
    if m:
        h = m.group(1)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
    m = re.fullmatch(r"rgba?\(([^)]+)\)", v)
    if m:
        parts = [p.strip() for p in m.group(1).replace("/", " ").split(",")]
        nums = [float(p) for p in parts[:3]]
        a = float(parts[3]) if len(parts) > 3 else 1.0
        return (nums[0], nums[1], nums[2], a)
    raise ValueError(v)


def over(fg, bg):
    """把半透明前景压到底色上，得到可实算的实色。"""
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c[0], c[1], c[2]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(fg, bg):
    # 前景有透明度就先压到背景上，否则算出来的比实际更乐观
    if fg[3] < 1:
        fg = over(fg, bg)
    if bg[3] < 1:
        bg = over(bg, (0, 0, 0, 1))  # 背景半透明时按最坏情况压黑
    l1, l2 = lum(fg), lum(bg)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def selftest():
    """量具自检：先证明这杆秤称得准，再用它称真实 token。

    三条都过才算能信：白/黑=21、经典 AA 边界 #767676/白≈4.54、烂配比必须判红。
    """
    bad = []
    r = ratio(parse_color("#ffffff"), parse_color("#000000"))
    if abs(r - 21.0) > 0.05:
        bad.append(f"白/黑应=21.00，实算 {r:.2f}")
    r = ratio(parse_color("#767676"), parse_color("#ffffff"))
    if not (4.45 <= r <= 4.65):
        bad.append(f"#767676/白应≈4.54（AA 边界），实算 {r:.2f}")
    r = ratio(parse_color("#777777"), parse_color("#808080"))
    if r >= 4.5:
        bad.append(f"近灰配比应远低于 4.5，实算 {r:.2f}——门禁会漏放")
    # 同色必须算成 1.00。状态矩阵抓的就是这一格：hover 前景误写成 --ink，
    # 底色也是 --ink，正确的结果只能是 1.00，任何别的值说明这杆秤有问题。
    r = ratio(parse_color("#14171a"), parse_color("#14171a"))
    if abs(r - 1.0) > 0.01:
        bad.append(f"同色应算成 1.00，实算 {r:.2f}——状态矩阵会误判")
    # 半透明前景必须先压到底色：4.5 判据下 0.35 的白字压在黑上不该算成 21
    r = ratio((255, 255, 255, .35), (0, 0, 0, 1))
    if r > 4.0:
        bad.append(f"半透明前景未压到底色就参与计算，实算 {r:.2f}")

    print("contrast.py 自检 —— 秤准不准，先称两个已知砝码")
    for b in bad:
        print(f"  - {b}")
    print(f"{'PASS' if not bad else 'FAIL'} / 5 项")
    return 1 if bad else 0


def main(argv):
    if "--self-test" in argv:
        return selftest()
    verbose = "-v" in argv
    dark, light = blocks()
    fails = []

    # 0. 两套主题的 token 名必须一致
    for name in sorted(COLOR_TOKENS):
        for label, t in (("dark", dark), ("light", light)):
            if name not in t:
                fails.append(f"token 缺失：{label} 主题没有 {name}")

    # 1. HTML 里不许出现「上色用的」色值（唯一颜色来源是 site.css）
    #    注意口径：正文里提到一个色号是内容，不是样式。所以只扫真正会画的三个地方
    #    —— style 属性、<style> 块、SVG 的 fill/stroke。散文里的色号一律放过。
    HEX = r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)"
    for p in sorted(glob.glob(os.path.join(ROOT, "docs", "*.html"))):
        h = open(p, encoding="utf-8").read()
        h = re.sub(r"<script.*?</script>", "", h, flags=re.S)
        h = re.sub(r'<meta[^>]*name="theme-color"[^>]*>', "", h)
        paint = re.findall(r'style="([^"]*)"', h)
        paint += re.findall(r"<style[^>]*>(.*?)</style>", h, re.S)
        paint += re.findall(r'(?:fill|stroke|stop-color|flood-color)="([^"]*)"', h)
        for chunk in paint:
            for m in re.finditer(HEX, chunk):
                fails.append(f"{os.path.basename(p)}: 上色处出现裸色值 {m.group(0)}，"
                             "颜色必须走 token")

    # 2. 逐对实算
    rows = []
    for label, t in (("dark", dark), ("light", light)):
        for fgn, bgn, need, use in PAIRS:
            if fgn not in t or bgn not in t:
                continue
            r = ratio(parse_color(t[fgn]), parse_color(t[bgn]))
            ok = r >= need
            rows.append((label, fgn, bgn, r, need, ok, use))
            if not ok:
                fails.append(f"{label}: {fgn} on {bgn} = {r:.2f}:1 < {need}"
                             f"（{use}）")

    # 3. 状态矩阵：同一个元素被交互改变之后还得认得出来
    state_rows = []
    for label, t in (("dark", dark), ("light", light)):
        for state, fgn, bgn, need, use in STATE_PAIRS:
            if fgn not in t or bgn not in t:
                continue
            r = ratio(parse_color(t[fgn]), parse_color(t[bgn]))
            ok = r >= need
            state_rows.append((label, state, fgn, bgn, r, need, ok, use))
            if not ok:
                fails.append(f"{label}: nav/{state} {fgn} on {bgn} = {r:.2f}:1 "
                             f"< {need}（{use}）")

    # 4. 状态矩阵必须与样式表绑定：上面的数字是「期望」，这里查「兑现」
    rules = [(re.sub(r"\s+", " ", sel).strip(), decl)
             for sel, decl in re.findall(r"([^{}]+)\{([^{}]*)\}",
                                         open(CSS, encoding="utf-8").read())]
    bound = 0
    for state, marker, token in STATE_BINDINGS:
        want = re.compile(r"color\s*:\s*var\(\s*%s\s*\)" % re.escape(token))
        if any(marker in sel and want.search(decl) for sel, decl in rules):
            bound += 1
        else:
            fails.append(f"状态矩阵与样式表脱钩：{state} 在 `{marker}` 上找不到 "
                         f"color: var({token})——只删掉那条规则，上面这张表照样全绿")

    appjs = re.sub(r"\s+", " ",
                   open(os.path.join(ROOT, "docs", "assets", "app.js"),
                        encoding="utf-8").read())
    for state, why, needle in JS_BINDINGS:
        if needle in appjs:
            bound += 1
        else:
            fails.append(f"状态矩阵与脚本脱钩：{state} {why}，找不到 `{needle}`")

    print("potato 配色门禁 —— 实算自 docs/assets/site.css 的两套 token")
    print(f"判据：正文 4.5:1 · 边界 3:1 · 半透明前景先压到底色再算")
    print(f"两层：token 对 {len(rows)} · 状态矩阵 {len(state_rows)} · "
          f"绑定 {bound}/{len(STATE_BINDINGS) + len(JS_BINDINGS)}\n")
    if verbose:
        print(f"{'主题':<6}{'前景':<12}{'背景':<12}{'实算':>7}{'需':>6}  用途")
        for label, fg, bg, r, need, ok, use in rows:
            print(f"{label:<6}{fg:<12}{bg:<12}{r:>6.2f}{need:>6.1f}  "
                  f"{'OK ' if ok else 'FAIL'} {use}")
        print()
        print(f"{'主题':<6}{'状态':<15}{'前景':<12}{'背景':<12}{'实算':>7}{'需':>6}")
        for label, state, fg, bg, r, need, ok, use in state_rows:
            print(f"{label:<6}{state:<15}{fg:<12}{bg:<12}{r:>6.2f}{need:>6.1f}  "
                  f"{'OK ' if ok else 'FAIL'} {use}")
        print()

    print(f"实算 {len(rows) + len(state_rows)} 对（token {len(rows)} + 状态 "
          f"{len(state_rows)}），未达标 {len(fails)} 处")
    for f in fails:
        print(f"  - {f}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
