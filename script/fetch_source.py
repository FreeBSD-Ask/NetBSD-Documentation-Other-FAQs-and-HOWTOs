"""从 NetBSD CVSWeb 下载 docs/misc 的源文与附件，归档到 en/。

只读远端，不执行源内容。下载后打印 CVS 修订号与 sha256，供源审计使用。

用法：python script/fetch_source.py [修订号]
  不带参数时取 HEAD；带修订号时取指定版本，例如 1.52。

注意：CVSWeb 启用了人机校验。若返回 “Making sure you're not a bot!” 页面，
脚本会报错退出，此时用浏览器完成校验后重试，或改用 AnonCVS 客户端。
"""

from __future__ import annotations

import hashlib
import re
import sys
import urllib.request
from pathlib import Path

BASE = "https://cvsweb.netbsd.org/bsdweb.cgi/htdocs/docs/misc/"

FILES = [
    "index.xml",
    "Makefile",
    "smbprint/index.xml",
    "smbprint/smbprint",
    "smbprint/printcap",
    "smbprint/config",
]

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "en" / "misc"

TAG = re.compile(r"\$NetBSD: ([^,]+),v (\S+) (\S+ \S+) (\S+) Exp \$")


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "NetBSD-Docs-ZH/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def main() -> int:
    rev = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
    snapshots: dict[str, bytes] = {}
    for name in FILES:
        url = f"{BASE}{name}?rev={rev}&content-type=text/plain"
        try:
            data = get(url)
        except Exception as exc:  # noqa: BLE001
            print(f"下载失败：{name}：{exc}")
            return 1
        head = data[:400].decode("utf-8", "replace")
        if "Making sure you're not a bot" in head or data.lstrip().startswith(b"<!doctype html"):
            print(f"被 CVSWeb 人机校验拦截：{name}")
            print("请用浏览器打开以下地址完成校验后重试，或改用 AnonCVS：")
            print(url)
            return 1
        snapshots[name] = data

    for name, data in snapshots.items():
        dest = DEST / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        text = data[:600].decode("utf-8", "replace")
        tag = TAG.search(text)
        pin = f"rev {tag.group(2)} {tag.group(3)}" if tag else "无 CVS 标签（附件文件）"
        digest = hashlib.sha256(data).hexdigest()
        print(f"{name}\t{len(data)} 字节\t{digest}\t{pin}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
