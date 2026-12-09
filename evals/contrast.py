"""potato 配色门禁：从 docs/assets/site.css 读两套主题的 token，逐对实算 WCAG。

为什么要有这个文件：motion.html 的铁律 R5 写着「颜色对不对，写成能跑的命令」，
页面里也贴了 `python evals/contrast.py` 这条命令。文件和命令必须同时存在，
否则那条铁律只是一句话。

判据（AA）：
  正文 4.5:1 / 大字号（≥24px 或 ≥18.66px 粗体）3:1 / 非文本图形边界 3:1

用法: python evals/contrast.py [-v]
退出码 0 = 全部达标, 1 = 有未达标项。

边界说清楚，免得读的人误会：
  · 玻璃面上的文字，一律按「玻璃背后最坏情况」算不了——backdrop 是变量。
    所以本项目的规定是「正文永远落在实面（--surface / --bg）上」，
    本脚本只实算实面配比；玻璃层只允许出现短标签，且底色用 --glass-bg 叠加在
    实面之上，误差由 --surface 这一档代表。
  · 发丝线（--line / --line-2 / --glass-line）刻意不做 3:1 判定。3:1 是给
    「不靠这条线就认不出这是控件」的边界用的；本项目的控件靠琥珀实底、
    图标或文字标签单独成立（幽灵按钮有字、滑杆有实心拇指），描边只做分隔。
    真正承担语义的边界另外算：焦点环用 --amber，命中区用实色。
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
    "--line", "--line-2",
    "--glass-bg", "--glass-bg-2", "--glass-line",
    "--on-amber", "--amber", "--amber-2", "--amber-dim",
    "--jade", "--rust",
}

# (前景, 背景, 最低配比, 用途)
PAIRS = [
    ("--ink",     "--bg",        4.5, "正文 / 页面底色"),
    ("--ink",     "--surface",   4.5, "正文 / 卡片实面"),
    ("--ink-2",   "--surface",   4.5, "次级正文 / 卡片实面"),
    ("--ink-2",   "--bg",        4.5, "次级正文 / 页面底色"),
    ("--muted",   "--surface",   4.5, "说明文字 / 卡片实面"),
    ("--muted",   "--bg",        4.5, "说明文字 / 页面底色"),
    ("--faint",   "--bg",        4.5, "脚注 / 页面底色"),
    ("--faint",   "--bg-2",      4.5, "脚注 / 二级底色"),
    ("--amber",   "--surface",   4.5, "强调链接 / 卡片实面"),
    ("--amber",   "--bg",        4.5, "强调链接 / 页面底色"),
    ("--on-amber", "--amber",    4.5, "主按钮文字 / 主按钮底"),
    ("--jade",    "--surface",   4.5, "通过态 / 卡片实面"),
    ("--rust",    "--surface",   4.5, "失败态 / 卡片实面"),
    ("--ink",     "--surface-2", 4.5, "正文 / 二级卡片"),
    ("--ink-2",   "--surface-3", 4.5, "次级正文 / 三级实面"),
    ("--amber",   "--surface",   3.0, "非文本：滑杆已填段 / 卡片实面"),
    ("--ink",     "--surface",   3.0, "非文本：图标与拇指 / 卡片实面"),
]


def blocks():
    css = open(CSS, encoding="utf-8").read()
    dark = re.search(r":root\s*\{(.*?)\n\}", css, re.S)
    light = re.search(r'html\[data-theme="light"\]\s*\{(.*?)\n\}', css, re.S)
    if not dark:
        sys.exit("site.css 里找不到 :root token 块")
    if not light:
        sys.exit('site.css 里找不到 html[data-theme="light"] token 块')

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
    # 半透明前景必须先压到底色：4.5 判据下 0.35 的白字压在黑上不该算成 21
    r = ratio((255, 255, 255, .35), (0, 0, 0, 1))
    if r > 4.0:
        bad.append(f"半透明前景未压到底色就参与计算，实算 {r:.2f}")

    print("contrast.py 自检 —— 秤准不准，先称两个已知砝码")
    for b in bad:
        print(f"  - {b}")
    print(f"{'PASS' if not bad else 'FAIL'} / 4 项")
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

    print("potato 配色门禁 —— 实算自 docs/assets/site.css 的两套 token")
    print(f"判据：正文 4.5:1 · 边界 3:1 · 半透明前景先压到底色再算\n")
    if verbose:
        print(f"{'主题':<6}{'前景':<12}{'背景':<12}{'实算':>7}{'需':>6}  用途")
        for label, fg, bg, r, need, ok, use in rows:
            print(f"{label:<6}{fg:<12}{bg:<12}{r:>6.2f}{need:>6.1f}  "
                  f"{'OK ' if ok else 'FAIL'} {use}")
        print()

    print(f"实算 {len(rows)} 对，未达标 {len(fails)} 处")
    for f in fails:
        print(f"  - {f}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
