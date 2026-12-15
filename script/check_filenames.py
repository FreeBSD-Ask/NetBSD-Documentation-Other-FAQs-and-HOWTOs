"""检查 SUMMARY.md 引用的文件是否存在，并校验文件名与一级标题。

校验项：
1. SUMMARY.md 中列出的每个 .md 文件必须存在。
2. 文件名只允许小写字母、数字、点与连字符，不得含空格、中文或英文冒号。
3. 文件首行 H1 必须与 SUMMARY.md 的条目标题一致。

用法：python script/check_filenames.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = ROOT / "SUMMARY.md"

# 根目录允许出现大写命名的约定文件
UPPERCASE_ALLOWED = {"README.md", "CHANGELOG.md", "AGENTS.md", "COPYRIGHT"}

ENTRY = re.compile(r"^\*\s+\[(?P<title>[^\]]+)\]\((?P<path>[^)]+\.md)\)\s*$")
NAME_OK = re.compile(r"^[a-z0-9.\-]+\.md$")


def main() -> int:
    problems: list[str] = []
    for line in SUMMARY.read_text(encoding="utf-8").splitlines():
        match = ENTRY.match(line.strip())
        if not match:
            continue
        title, rel = match.group("title"), match.group("path")
        path = ROOT / rel
        name = rel.rsplit("/", 1)[-1]

        if not path.exists():
            problems.append(f"文件不存在：{rel}")
            continue
        if "/" in rel and not NAME_OK.match(name):
            problems.append(f"文件名不合规：{rel}")
        if "/" not in rel and name not in UPPERCASE_ALLOWED and not NAME_OK.match(name):
            problems.append(f"文件名不合规：{rel}")

        lines = path.read_text(encoding="utf-8").splitlines()
        if name == "mu-lu.md":
            # mu-lu.md 是 SUMMARY.md 的自动副本，首行为固定表头
            continue
        if not lines or lines[0].strip() != f"# {title}":
            got = lines[0].strip() if lines else "（空文件）"
            problems.append(f"一级标题不一致：{rel}，期望 “# {title}”，实际 “{got}”")

    if problems:
        print("发现以下问题：")
        for item in problems:
            print(f"  - {item}")
        return 1
    print("文件名与标题校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
