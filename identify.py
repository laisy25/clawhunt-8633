#!/usr/bin/env python3
"""题面与核心输入数据的 SHA-256 指纹。"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = [
    ("brief", "task/brief.md"),
    ("dom_contract", "task/DOM_CONTRACT.md"),
    ("listings", "materials/data/listings.json"),
    ("agents", "materials/data/agents.json"),
    ("tokens", "materials/design/tokens.json"),
    ("rubric", "rubric.md"),
]


def fingerprint() -> dict:
    records = {}
    combined = hashlib.sha256()
    for label, relative in FILES:
        path = ROOT / relative
        digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
        records[label] = {"path": relative, "sha256": digest}
        combined.update(label.encode("ascii"))
        combined.update(b"\0")
        combined.update(digest.encode("ascii"))
        combined.update(b"\n")
    return {
        "package": "clawhunt-8633-qiwan-homes",
        "algorithm": "sha256",
        "files": records,
        "key": combined.hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    payload = fingerprint()
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for label, row in payload["files"].items():
            print(f"{label:14s} {row['sha256']}  {row['path']}")
        print(f"{'key':14s} {payload['key']}")


if __name__ == "__main__":
    main()
