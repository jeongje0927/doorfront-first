#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 실측 스크린샷 캡처 (390×844 모바일 · 1440×900 데스크톱)

    LD_LIBRARY_PATH=/workspace/.local/chrome-libs/usr/lib/x86_64-linux-gnu python3 tools/capture_images.py

- docs/images/ 에 저장 (README 용)
- downloads/contests/genrank/doorfront_v1_*.png 에도 복사 (제출·보고용)
"""
from __future__ import annotations

import asyncio
import os
import shutil
import sys
import threading

from werkzeug.serving import make_server
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)
from app import app  # noqa: E402

PORT = 8124
BASE = f"http://127.0.0.1:{PORT}"
IMG = os.path.join(APP_DIR, "docs", "images")
DL = os.path.join(os.path.dirname(APP_DIR), "downloads", "contests", "genrank")


async def drag_valve(page):
    box = await page.locator("#valveWheel").bounding_box()
    cx, cy, r = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, box["width"] * 0.42
    await page.mouse.move(cx, cy - r)
    await page.mouse.down()
    for dx, dy in [(-r * 0.7, -r * 0.7), (-r, 0), (-r * 0.7, r * 0.7), (0, r), (r * 0.7, r * 0.7), (r, 0)]:
        await page.mouse.move(cx + dx, cy + dy, steps=10)
        await page.wait_for_timeout(40)
    await page.mouse.up()


async def main():
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(DL, exist_ok=True)
    shots = []

    async with async_playwright() as p:
        b = await p.chromium.launch()

        # ---------------- 390×844 (휴대폰, 2x) ----------------
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))

        await page.goto(BASE + "/", wait_until="networkidle")
        await page.wait_for_timeout(350)
        await page.screenshot(path=os.path.join(IMG, "home-390-locked.png"))
        shots.append(("doorfront_v1_390_locked.png", "home-390-locked.png", True))

        # 드래그 도중 (약 60% 잠긴 순간)
        box = await page.locator("#valveWheel").bounding_box()
        cx, cy, r = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, box["width"] * 0.42
        await page.mouse.move(cx, cy - r); await page.mouse.down()
        await page.mouse.move(cx - r, cy, steps=16)
        await page.mouse.move(cx, cy + r, steps=16)
        await page.wait_for_timeout(120)
        await page.screenshot(path=os.path.join(IMG, "home-390-turning.png"))
        await page.mouse.move(cx + r, cy, steps=16)
        await page.mouse.up()
        await page.wait_for_timeout(1500)
        await page.screenshot(path=os.path.join(IMG, "home-390-open.png"))
        shots.append(("doorfront_v1_390_open.png", "home-390-open.png", True))

        # 분야 전환: 에어컨
        await page.click("#chips .chip[data-field='hvac']")
        await page.wait_for_timeout(350)
        await page.evaluate("document.getElementById('result').scrollIntoView()")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "field-hvac-390.png"))
        shots.append(("doorfront_v1_390_chip_hvac.png", "field-hvac-390.png", True))

        # 되묻기 증거 카드
        await page.locator(".ask-card").scroll_into_view_if_needed()
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "home-390-ask.png"))

        # 청소 분야(상위 5곳 전부 앱)
        await page.click("#chips .chip[data-field='cleaning']")
        await page.wait_for_timeout(350)
        await page.evaluate("document.getElementById('result').scrollIntoView()")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "field-cleaning-390.png"))

        # /found
        await page.goto(BASE + "/found", wait_until="networkidle")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "found-390.png"))
        shots.append(("doorfront_v1_390_found.png", "found-390.png", True))

        # /design
        await page.goto(BASE + "/design", wait_until="networkidle")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "design-390.png"))
        shots.append(("doorfront_v1_390_design.png", "design-390.png", True))

        # /category · /q · /checklist
        await page.goto(BASE + "/category/services-home-security", wait_until="networkidle")
        await page.wait_for_timeout(200)
        await page.screenshot(path=os.path.join(IMG, "category-security-390.png"))
        await page.goto(BASE + "/q/home-plumbing-best-drain-unblocking", wait_until="networkidle")
        await page.wait_for_timeout(200)
        await page.screenshot(path=os.path.join(IMG, "q-plumbing-390.png"))
        await page.goto(BASE + "/checklist", wait_until="networkidle")
        await page.wait_for_timeout(200)
        await page.screenshot(path=os.path.join(IMG, "checklist-390.png"))

        # /field/hvac 직접 진입 (SSR 분야 페이지)
        await page.goto(BASE + "/field/hvac", wait_until="networkidle")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "field-hvac-direct-390.png"))
        await ctx.close()

        # ---------------- 1440×900 데스크톱 ----------------
        ctx = await b.new_context(viewport={"width": 1440, "height": 900})
        page = await ctx.new_page()
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE + "/", wait_until="networkidle")
        await page.wait_for_timeout(350)
        await page.screenshot(path=os.path.join(IMG, "home-1440-locked.png"))
        shots.append(("doorfront_v1_1440_locked.png", "home-1440-locked.png", False))
        await page.click("#valveTap")
        await page.wait_for_timeout(1900)
        await page.screenshot(path=os.path.join(IMG, "home-1440-open.png"))
        shots.append(("doorfront_v1_1440_open.png", "home-1440-open.png", False))
        await page.locator(".ask-card").scroll_into_view_if_needed()
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "home-1440-ask.png"))
        await page.goto(BASE + "/found", wait_until="networkidle")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "found-1440.png"))
        shots.append(("doorfront_v1_1440_found.png", "found-1440.png", False))
        await page.goto(BASE + "/field/cleaning", wait_until="networkidle")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "field-cleaning-1440.png"))
        await page.goto(BASE + "/design", wait_until="networkidle")
        await page.wait_for_timeout(250)
        await page.screenshot(path=os.path.join(IMG, "design-1440.png"))
        await ctx.close()
        await b.close()

    for dl_name, img_name, _ in shots:
        src = os.path.join(IMG, img_name)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(DL, dl_name))
    print("captured:", [s[0] for s in shots])
    print("console errors:", errs if errs else 0)


def run():
    srv = make_server("127.0.0.1", PORT, app, threaded=True)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        asyncio.run(main())
    finally:
        srv.shutdown()


if __name__ == "__main__":
    run()
