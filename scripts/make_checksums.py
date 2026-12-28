#!/usr/bin/env python3
"""生成 materials/SHA256SUMS（相对题包根目录，sha256sum 格式）。"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = ROOT / "materials"


def main() -> None:
    rows = []
    for path in sorted(MATERIALS.rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS":
            continue
        if "__pycache__" in path.parts or path.name == ".DS_Store":
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append(f"{digest}  {path.relative_to(ROOT).as_posix()}")
    (MATERIALS / "SHA256SUMS").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print("wrote", len(rows), "entries to materials/SHA256SUMS")


if __name__ == "__main__":
    main()
