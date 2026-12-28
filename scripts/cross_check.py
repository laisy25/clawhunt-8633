#!/usr/bin/env python3
"""对当前与其它题包做逐文件 SHA-256 内容比对。

排除版本库/缓存/证据目录与标准许可证文本；许可证文本不参与内容去重判断。
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", "__pycache__", ".pytest_cache", "evidence", "_dedup", "node_modules"}
EXCLUDED_NAMES = {"LICENSE", "LICENSE-DOCS.md", "LICENSE-DOCS.txt", "SHA256SUMS"}


def hashes_of(directory: Path) -> dict[str, str]:
    result = {}
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(directory)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        if path.name in EXCLUDED_NAMES:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        result[relative.as_posix()] = hashlib.sha256(data).hexdigest()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("others", nargs="+", help="其它题包解压根目录")
    parser.add_argument("--out")
    args = parser.parse_args()

    own = hashes_of(ROOT)
    lines = [
        "栖湾找房（ClawHunt #8633）逐文件内容比对",
        "算法：文件字节 SHA-256；排除 .git / __pycache__ / .pytest_cache / evidence / _dedup / 许可证文本 / SHA256SUMS。",
        f"本包（{len(own)} 个文件）",
    ]
    report = {"package": "clawhunt-8633-qiwan-homes", "ownFileCount": len(own), "packages": []}
    for other_dir in args.others:
        other = Path(other_dir).resolve()
        other_files = hashes_of(other)
        own_by_hash = {}
        for relative, digest in own.items():
            own_by_hash.setdefault(digest, []).append(relative)
        duplicates = []
        for relative, digest in other_files.items():
            if digest in own_by_hash:
                duplicates.append(
                    {"other": relative, "own": own_by_hash[digest], "sha256": digest}
                )
        lines.append("")
        lines.append(f"其它包：{other.name}（{len(other_files)} 个文件）")
        lines.append(f"相同内容文件：{len(duplicates)}")
        for item in duplicates:
            lines.append(f"  - {item['other']}  ==  {', '.join(item['own'])}  ({item['sha256'][:16]}…)")
        report["packages"].append(
            {
                "name": other.name,
                "fileCount": len(other_files),
                "duplicates": duplicates,
            }
        )
    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        Path(args.out).with_suffix(".json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )


if __name__ == "__main__":
    main()
