#!/usr/bin/env python3
"""把 solution/ 复制到临时目录后运行完整测试，验证参考站的干净环境启动。"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"


def tree_digest(directory: Path) -> str:
    digest = hashlib.sha256()
    for item in sorted(path for path in directory.rglob("*") if path.is_file()):
        relative = item.relative_to(directory).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(item.read_bytes()).hexdigest().encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="qiwan-clean-") as temp:
        target = Path(temp) / "solution"
        shutil.copytree(ROOT / "solution", target)
        digest = tree_digest(target)
        env = os.environ.copy()
        env["QIWAN_SITE_DIR"] = str(target)
        env["PYTHONIOENCODING"] = "utf-8"
        command = [sys.executable, "-m", "pytest", "-q", "tests/test_site.py"]
        run = subprocess.run(
            command,
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        output = (run.stdout or "") + (run.stderr or "")
        display_command = ["python", "-m", "pytest", "-q", "tests/test_site.py"]
        lines = [
            "栖湾找房 · 干净环境复跑",
            f"time: {datetime.now(timezone.utc).isoformat()}",
            f"command: QIWAN_SITE_DIR=<temp>/solution {' '.join(display_command)}",
            f"temporary solution digest: {digest}",
            f"exit code: {run.returncode}",
            "",
            output,
        ]
        text = "\n".join(lines) + "\n"
        (EVIDENCE / "clean-run.txt").write_text(text, encoding="utf-8", newline="\n")
        print(text)
        if run.returncode == 0:
            print("CLEAN RUN PASS")
        else:
            print("CLEAN RUN FAIL")
        return run.returncode


if __name__ == "__main__":
    raise SystemExit(main())
