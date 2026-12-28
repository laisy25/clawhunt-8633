#!/usr/bin/env python3
"""把 materials 中的固定数据与插画同步到 solution/（参考站自包含）。

参考站本身零构建；本脚本只在维护包数据时运行。
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = ROOT / "materials"
SOLUTION = ROOT / "solution"


def main() -> None:
    listings_bundle = json.loads((MATERIALS / "data" / "listings.json").read_text(encoding="utf-8"))
    agents_bundle = json.loads((MATERIALS / "data" / "agents.json").read_text(encoding="utf-8"))
    data_dir = SOLUTION / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "listings.js").write_text(
        "// Generated from materials/data/listings.json by scripts/sync_solution.py.\n"
        "window.QIWAN_LISTINGS = "
        + json.dumps(listings_bundle["listings"], ensure_ascii=False, indent=2)
        + ";\nwindow.QIWAN_META = "
        + json.dumps(listings_bundle["meta"], ensure_ascii=False, indent=2)
        + ";\n",
        encoding="utf-8",
        newline="\n",
    )
    (data_dir / "agents.js").write_text(
        "// Generated from materials/data/agents.json by scripts/sync_solution.py.\n"
        "window.QIWAN_AGENTS = "
        + json.dumps(agents_bundle["agents"], ensure_ascii=False, indent=2)
        + ";\n",
        encoding="utf-8",
        newline="\n",
    )
    target_assets = SOLUTION / "assets"
    target_assets.mkdir(parents=True, exist_ok=True)
    for source in sorted((MATERIALS / "assets").glob("*.svg")):
        shutil.copyfile(source, target_assets / source.name)
    print("synced listings.js, agents.js and", len(list((MATERIALS / "assets").glob("*.svg"))), "SVG assets")


if __name__ == "__main__":
    main()
