#!/usr/bin/env python3
"""重拍《栖湾找房》的四张参考截图（1440×900 与 390×844）。

仅依赖 Playwright 与 Chromium（与自动验收相同的可选栈）。每次运行先启动本地静态服务，
使用全新的浏览器上下文，因此不受 localStorage、滚动位置或窗口大小影响。
"""
from __future__ import annotations

import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "solution"
OUT = ROOT / "materials" / "reference"
EVIDENCE = ROOT / "evidence" / "screenshots"

SHOTS = [
    {"name": "home-1440.png", "route": "", "width": 1440, "height": 900, "ready": '[data-testid="home-hero"]'},
    {"name": "listings-1440.png", "route": "#/listings", "width": 1440, "height": 900, "ready": '[data-testid="result-count"]'},
    {"name": "detail-1440.png", "route": "#/listing/QW-001", "width": 1440, "height": 900, "ready": '[data-testid="detail-title"]'},
    {"name": "listings-390.png", "route": "#/listings", "width": 390, "height": 844, "ready": '[data-testid="result-count"]'},
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(QuietHandler, directory=str(SITE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for shot in SHOTS:
                context = browser.new_context(
                    viewport={"width": shot["width"], "height": shot["height"]},
                    locale="zh-CN",
                    timezone_id="Asia/Shanghai",
                )
                page = context.new_page()
                page.goto(base + shot["route"], wait_until="load")
                page.wait_for_selector(shot["ready"])
                page.wait_for_function(
                    "() => Array.from(document.images).filter(img => img.loading !== 'lazy').every(img => img.complete)"
                )
                page.wait_for_timeout(120)
                page.screenshot(path=str(OUT / shot["name"]), animations="disabled")
                page.screenshot(path=str(EVIDENCE / shot["name"]), animations="disabled")
                context.close()
                print("captured", shot["name"], shot["width"], "x", shot["height"])
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
