"""把 SUMMARY.md 中的条目标题同步到各 Markdown 文件的 H1。

GitBook 的侧边栏标题来自 SUMMARY.md，而各页面的一级标题写在文件首行。
两者不一致时以 SUMMARY.md 为准，本脚本负责把标题写回文件首行。

用法：python script/sync_headers.py [--check]
  --check  只检查差异，不写文件；有差异时以退出码 1 结束。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = ROOT / "SUMMARY.md"

# 这些文件的 H1 不随 SUMMARY.md 变化
EXEMPT = {"README.md", "CHANGELOG.md", "mu-lu.md", "AGENTS.md"}

ENTRY = re.compile(r"^\*\s+\[(?P<title>[^\]]+)\]\((?P<path>[^)]+\.md)\)\s*$")


def parse_entries(text: str) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for line in text.splitlines():
        match = ENTRY.match(line.strip())
        if match:
            entries.append((match.group("title"), match.group("path")))
    return entries


def sync(check_only: bool) -> int:
    entries = parse_entries(SUMMARY.read_text(encoding="utf-8"))
    changed = 0
    for title, rel in entries:
        if rel in EXEMPT:
            continue
        path = ROOT / rel
        if not path.exists():
            print(f"缺少文件：{rel}")
            changed += 1
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        expected = f"# {title}"
        if lines and lines[0].strip() == expected:
            continue
        print(f"{'待同步' if check_only else '同步'}：{rel} -> {expected}")
        if not check_only:
            if lines and lines[0].startswith("# "):
                lines[0] = expected
            else:
                lines.insert(0, expected)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        changed += 1
    print(f"共 {changed} 处差异")
    return 1 if check_only and changed else 0


if __name__ == "__main__":
    raise SystemExit(sync("--check" in sys.argv))
