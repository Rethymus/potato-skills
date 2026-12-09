"""发布卫生检查。跑法: python evals/hygiene.py

两类问题在这个仓库里真实发生过，各检查一次：

  1. 文件名必须是纯 ASCII。中文文件名在 shell 引号、CI 脚本、聊天工具转链上都会炸。
  2. 提交内容里不得出现本机绝对路径（盘符开头的路径、/Users/<name> 之类）。

退出码 0 = 干净，1 = 有问题。
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

WIN_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]{1,2}")
HOME_PATH = re.compile(r"/(?:Users|home)/(?!runner\b)[A-Za-z0-9._-]+")
SKIP_EXT = {".png", ".jpg", ".gif", ".ico", ".pdf", ".zip"}

files = subprocess.run(
    ["git", "ls-files"], capture_output=True, text=True, check=True
).stdout.split("\n")
files = [f for f in files if f]

bad = []

for f in files:
    if any(ord(c) > 127 for c in f):
        bad.append(f"non-ASCII filename: {f}")

for f in files:
    if os.path.splitext(f)[1].lower() in SKIP_EXT:
        continue
    try:
        text = open(f, encoding="utf-8").read()
    except (UnicodeDecodeError, FileNotFoundError):
        continue
    for i, line in enumerate(text.splitlines(), 1):
        if WIN_PATH.search(line) or HOME_PATH.search(line):
            bad.append(f"local path: {f}:{i}: {line.strip()[:70]}")

for b in bad:
    print(f"[FAIL] {b}")
print(f"\n{len(files)} tracked files, {len(bad)} problems")
sys.exit(1 if bad else 0)
