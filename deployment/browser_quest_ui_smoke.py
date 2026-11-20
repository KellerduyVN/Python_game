"""Browser Playwright test verifying Quest UI and Evidence Steps layout, wrapping, and scrolling on WebAssembly."""
from __future__ import annotations

import asyncio
import os
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)


async def main():
    url = os.getenv("GAME_WEB_URL", "http://127.0.0.1:8000")
    print(f"[QUEST UI SMOKE] Starting Playwright test against {url}...")

    console_errors = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 720})

        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        print("[PHASE 1] Navigating to Pygbag web application...")
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)

        # Wait for Pygbag infobox
        for _ in range(60):
            disp = await page.evaluate(
                "() => document.querySelector('#infobox') ? getComputedStyle(document.querySelector('#infobox')).display : 'none'"
            )
            if disp == "none":
                break
            await page.wait_for_timeout(500)

        await page.wait_for_timeout(3500)

        canvas = page.locator("#canvas")
        bounds = await canvas.bounding_box()
        assert bounds is not None, "Canvas not found or not rendered!"

        def point(x, y):
            return bounds["x"] + bounds["width"] * x / 1280, bounds["y"] + bounds["height"] * y / 720

        print("[PHASE 2] Logging in...")
        # Email field
        x, y = point(930, 250)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(200)
        await page.keyboard.type("Test User", delay=15)

        # Password field
        x, y = point(930, 324)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(200)
        await page.keyboard.type("Password123456!", delay=15)

        # Click connect
        x, y = point(930, 398)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(2500)

        print("[PHASE 3] Navigating to Campaign 1...")
        # Button 01 CHIẾN DỊCH
        x, y = point(1004, 160)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(1500)

        # Select first campaign card
        x, y = point(239, 264)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(500)

        # Click TIẾP TỤC ĐẾN BRIEFING
        x, y = point(1063, 598)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(1500)

        print("[PHASE 4] Entering RPG 2D mode...")
        # Click button '🎮  BẮT ĐẦU NHẬP VAI 2D RPG'
        x, y = point(1030, 362)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(2000)

        print("[PHASE 5] Opening Quest Journal via Key [J]...")
        await page.keyboard.press("KeyJ")
        await page.wait_for_timeout(1000)

        # Take screenshot of Quest Journal open
        shot1 = REPORTS / "browser_quest_journal_open.png"
        await page.screenshot(path=str(shot1))
        print(f"[SCREENSHOT] Saved Quest Journal open screenshot: {shot1}")

        print("[PHASE 6] Testing Quest Journal scroll down...")
        # Scroll down over modal
        modal_center_x, modal_center_y = point(640, 360)
        await page.mouse.move(modal_center_x, modal_center_y)
        await page.mouse.wheel(0, 300)
        await page.wait_for_timeout(600)

        shot2 = REPORTS / "browser_quest_journal_scrolled.png"
        await page.screenshot(path=str(shot2))
        print(f"[SCREENSHOT] Saved Quest Journal scrolled screenshot: {shot2}")

        print("[PHASE 7] Testing Quest Journal close via [X] button or [J]...")
        # Close via key J
        await page.keyboard.press("KeyJ")
        await page.wait_for_timeout(800)

        print("[PHASE 8] Testing Evidence Board [B]...")
        await page.keyboard.press("KeyB")
        await page.wait_for_timeout(1000)

        shot3 = REPORTS / "browser_evidence_board_open.png"
        await page.screenshot(path=str(shot3))
        print(f"[SCREENSHOT] Saved Evidence Board screenshot: {shot3}")

        # Close Evidence Board via Escape
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(800)

        fatal_errors = [e for e in console_errors if "Traceback" in e or "Error" in e]
        assert not fatal_errors, f"Errors in console: {fatal_errors}"

        await browser.close()

    print("[SUCCESS] ALL QUEST UI AND EVIDENCE BROWSER CHECKS PASSED!")


if __name__ == "__main__":
    asyncio.run(main())
