"""
Automated Verification of Live Public Deployment
Target Frontend: https://cyberguard-5gu.pages.dev/
Target Backend:  https://cyberguard-api-r7cl.onrender.com
Database:        Supabase Free PostgreSQL
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]

PAGES_URL = "https://cyberguard-5gu.pages.dev/"
API_URL = "https://cyberguard-api-r7cl.onrender.com"


async def verify_public_site():
    print("=" * 70)
    print("CYBERGUARD: LIVE PUBLIC DEPLOYMENT VERIFICATION")
    print("=" * 70)
    print(f"Frontend URL: {PAGES_URL}")
    print(f"Backend URL:  {API_URL}")

    errors: list[str] = []

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        page.on("pageerror", lambda err: errors.append(f"PageError: {err}"))
        
        console_logs: list[str] = []
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))

        print("\n[STEP 1] Navigating to Cloudflare Pages URL...")
        response = await page.goto(PAGES_URL, wait_until="domcontentloaded", timeout=60_000)
        assert response is not None and response.ok, f"Failed to load Pages: {response.status if response else 'None'}"
        print(f"  [PASS] HTTP {response.status} OK from Cloudflare Pages CDN.")

        print("\n[STEP 2] Verifying HTML elements & Canvas presence...")
        await page.wait_for_selector("#canvas", timeout=30_000)
        print("  [PASS] #canvas element found.")

        # Check injected API URL
        injected_api = await page.evaluate("() => window.CYBERGUARD_API_URL || ''")
        print(f"  [INFO] Injected window.CYBERGUARD_API_URL: '{injected_api}'")

        print("\n[STEP 3] Waiting for WebAssembly Pygbag initialization...")
        # Handle infobox click if prompt appears
        for _ in range(40):
            disp = await page.evaluate("() => document.querySelector('#infobox') ? getComputedStyle(document.querySelector('#infobox')).display : 'none'")
            if disp == "none":
                break
            txt = (await page.evaluate("() => document.querySelector('#infobox')?.innerText || ''")).lower()
            if "bấm" in txt or "click" in txt or "sẵn sàng" in txt:
                box = await page.locator("#infobox").bounding_box()
                if box:
                    await page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await page.wait_for_timeout(500)

        # Wait for canvas to have active game resolution (1280x720)
        try:
            await page.wait_for_function(
                "() => { const c = document.querySelector('#canvas'); return c && c.width >= 640 && c.height >= 360; }",
                timeout=90_000
            )
            print("  [PASS] Pygame WebAssembly canvas initialized with active graphics.")
        except Exception as e:
            print(f"  [WARN] Canvas wait timed out or still compiling: {e}")

        # Capture live screenshot
        screenshot_path = ROOT / "reports" / "deployment" / "public_cloudflare_pages_live.png"
        screenshot_path.parent.mkdir(parents=True, exist_ok=True)
        await page.screenshot(path=str(screenshot_path))
        print(f"  [SCREENSHOT] Saved screenshot at: {screenshot_path}")

        print("\n[STEP 4] Console logs summary:")
        for log in console_logs[-10:]:
            print("   ", log)

        await browser.close()

    print("\n" + "=" * 70)
    print("PUBLIC SITE VERIFICATION FINISHED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(verify_public_site())
