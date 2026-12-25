r"""发布卫生检查。跑法: python evals/hygiene.py

三类问题在这个仓库里真实发生过，各检查一次：

  1. 文件名必须是纯 ASCII。中文文件名在 shell 引号、CI 脚本、聊天工具转链上都会炸。
  2. 提交内容里不得出现本机绝对路径（盘符开头的路径、/Users/<name> 之类）。
     判据不能只看「像不像盘符」：正则源码里 `^\s*%s:\s*` 在字节层面就是一个
     字母加冒号再跟反斜杠，朴素判据会把它当成本机路径，本地全绿却误报。
  3. 扫描范围必须是「将要提交的树」。`git ls-files` 只列已提交的文件，新写的
     文件在 add 之前对门禁是隐形的——本地跑绿、一提交 CI 就红，这个坑踩过。

退出码 0 = 干净，1 = 有问题。
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 盘符路径：分隔符后面得真有一个路径段（至少两个字符，或还有下一级分隔符）。
# 只写 `[A-Za-z]:[\\/]` 会把 `s:\s` 这种正则转义吞进来，误报过一次。
WIN_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]{1,2}(?=[A-Za-z0-9._~-]{2,}|[^\\/\s]*[\\/])")
HOME_PATH = re.compile(r"/(?:Users|home)/(?!runner\b)[A-Za-z0-9._-]+")
SKIP_EXT = {".png", ".jpg", ".gif", ".ico", ".pdf", ".zip"}


def git(root, args):
    r = subprocess.run(["git"] + args, cwd=root, capture_output=True)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise RuntimeError(f"git {' '.join(args)}: {err[-1][:160] if err else '?'}")
    return r.stdout


def git_names(root, args):
    return {n.decode("utf-8") for n in git(root, args).split(b"\0") if n}


def listed_files(root):
    """扫描范围：已跟踪 + 未跟踪但没被忽略 —— 也就是下一次 commit 会带走的东西。

    只取 ls-files 会让新文件在被 add 之前隐形：本地门禁全绿，CI 一提交就红。
    """
    tracked = git_names(root, ["ls-files", "-z"])
    untracked = git_names(root, ["ls-files", "-z", "--others", "--exclude-standard"])
    return sorted(tracked | untracked)


def scan(root):
    """返回问题清单。root 由调用方传入而不是 chdir，探针才能在临时仓库里复用它。"""
    bad = []
    # 工作区的 .workbuddy/ 是运维内部状态（每日扫描记忆、流水账引用），不进公开仓库。
    # 2026-12-26 发现过两份被 tracked：automation memory 与一份每日日志。
    for f in sorted(git_names(root, ["ls-files", "-z"])):
        if f == ".workbuddy" or f.startswith(".workbuddy/"):
            bad.append(f"private workspace state is tracked: {f}")
    for f in listed_files(root):
        if any(ord(c) > 127 for c in f):
            bad.append(f"non-ASCII filename: {f}")
        if os.path.splitext(f)[1].lower() in SKIP_EXT:
            continue
        try:
            text = open(os.path.join(root, f), encoding="utf-8").read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if WIN_PATH.search(line) or HOME_PATH.search(line):
                bad.append(f"local path: {f}:{i}: {line.strip()[:70]}")
    return bad


def main():
    bad = scan(ROOT)
    for b in bad:
        print(f"[FAIL] {b}")
    tracked = len(git_names(ROOT, ["ls-files", "-z"]))
    total = len(listed_files(ROOT))
    print(f"\n{total} files scanned ({tracked} tracked, {total - tracked} untracked), "
          f"{len(bad)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
