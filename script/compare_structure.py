"""比对英文 DocBook XML 源与中文译文的章节结构。

映射关系：
  XML 二级节（sect2） -> 章节目录 di-N-zhang-<slug>/
  XML 三级节（sect3） -> 节文件 <N.M>.-<slug>.md（H1 由 SUMMARY.md 同步）
  XML 四级节（sect4） -> 节文件内的 ## 标题

附录 A 的第四个文件 A.4（示例文件）是对源文附件的说明，源文无对应小节，
已在 CHANGELOG.md 登记，脚本只核对其存在。

用法：python script/compare_structure.py
差异数不为 0 时以退出码 1 结束。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN_MAIN = ROOT / "en" / "misc" / "index.xml"
EN_SMBPRINT = ROOT / "en" / "misc" / "smbprint" / "index.xml"

CHAPTERS = [
    "di-1-zhang-ying-jian-zhi-chi",
    "di-2-zhang-yong-hu-pei-zhi",
    "di-3-zhang-di-san-fang-ruan-jian-guan-li",
    "di-4-zhang-xi-tong-fu-wu",
    "di-5-zhang-bian-ji-wen-jian",
    "di-6-zhang-ci-pan-yu-wen-jian-xi-tong",
    "di-7-zhang-nei-cun-yu-jiao-huan-kong-jian",
    "di-8-zhang-ying-ji-xi-tong",
]

APPENDIX = "fu-lu-a.-yuan-cheng-smb-da-yin"
APPENDIX_FILES = ["a.1.-jian-jie.md", "a.2.-qian-ti-tiao-jian.md", "a.3.-shi-yong-samba-she-zhi-yuan-cheng-da-yin.md", "a.4.-shi-li-wen-jian.md"]

TAG = re.compile(r"<sect2\b")
SECT3 = re.compile(r"<sect3\b")
SECT4 = re.compile(r"<sect4\b")
H2 = re.compile(r"^##\s+\S")


def split_sections(text: str) -> list[str]:
    return TAG.split(text)[1:]


def count_md(folder: Path) -> tuple[int, int]:
    files = sorted(folder.glob("*.md"))
    h2 = 0
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            if H2.match(line):
                h2 += 1
    return len(files), h2


def main() -> int:
    if not EN_MAIN.exists():
        print(f"缺少英文源：{EN_MAIN.relative_to(ROOT)}")
        return 1

    sections = split_sections(EN_MAIN.read_text(encoding="utf-8"))
    diffs = 0
    print(f"{'章节目录':<48}{'英文 节/子节':<16}{'中文 文件/H2':<14}结论")
    for name, section in zip(CHAPTERS, sections):
        en_files = len(SECT3.findall(section))
        en_sub = len(SECT4.findall(section))
        folder = ROOT / name
        if not folder.is_dir():
            print(f"{name:<48}{'目录缺失'}")
            diffs += 1
            continue
        zh_files, zh_h2 = count_md(folder)
        ok = (en_files, en_sub) == (zh_files, zh_h2)
        diffs += 0 if ok else 1
        print(f"{name:<48}{f'{en_files}/{en_sub}':<16}{f'{zh_files}/{zh_h2}':<14}{'一致' if ok else '不一致'}")

    if len(sections) != len(CHAPTERS):
        print(f"章数不符：英文 {len(sections)} 个二级节，脚本登记 {len(CHAPTERS)} 章")
        diffs += 1

    if EN_SMBPRINT.exists():
        text = EN_SMBPRINT.read_text(encoding="utf-8")
        en2 = len(TAG.findall(text))
        en3 = len(SECT3.findall(text))
        app = ROOT / APPENDIX
        missing = [f for f in APPENDIX_FILES if not (app / f).exists()]
        print(f"附录：英文 {en2} 个二级节、{en3} 个三级节；中文应有 {len(APPENDIX_FILES)} 个节文件（含新增 A.4）")
        if missing:
            print(f"  缺失文件：{', '.join(missing)}")
            diffs += 1
    else:
        print("缺少附录英文源：en/misc/smbprint/index.xml")
        diffs += 1

    print(f"总差异数：{diffs}")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
