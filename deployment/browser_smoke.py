"""Check a locally served pygbag build in Chromium (requires running API + pygbag)."""
from __future__ import annotations

import asyncio
import os
from playwright.async_api import async_playwright


async def main():
    url = os.getenv("GAME_WEB_URL", "http://127.0.0.1:8000")
    errors = []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 720})
        page.on("pageerror", lambda error: errors.append(str(error)))
        print(f"[1/6] Navigating to {url}...", flush=True)
        response = await page.goto(url, wait_until="domcontentloaded", timeout=120_000)
        if response is None or not response.ok:
            raise RuntimeError(f"Pygbag page did not load successfully: {url}")
        print("[2/6] Waiting for canvas and infobox...", flush=True)
        await page.wait_for_function("document.querySelector('#canvas') !== null", timeout=120_000)
        for _ in range(60):
            disp = await page.evaluate("() => document.querySelector('#infobox') ? getComputedStyle(document.querySelector('#infobox')).display : 'none'")
            if disp == "none":
                break
            text = (await page.evaluate("() => document.querySelector('#infobox')?.innerText || ''")).lower()
            if "click" in text or "bấm" in text:
                box = await page.locator("#infobox").bounding_box()
                if box:
                    await page.mouse.click(box["x"] + box["width"]/2, box["y"] + box["height"]/2)
            await page.wait_for_timeout(500)
        print("[3/6] Waiting for canvas dimensions...", flush=True)
        await page.wait_for_function(
            "document.querySelector('#canvas')?.width >= 640 && document.querySelector('#canvas')?.height >= 360",
            timeout=180_000,
        )
        print("[4/6] Checking runtime startup banner...", flush=True)
        await page.wait_for_timeout(8_000)
        terminal = (await page.locator("#terminal").text_content()) or ""
        if "pygame-ce" not in terminal:
            raise RuntimeError("Pygame application did not reach its runtime startup banner")
        print("[5/6] Verifying canvas layout and 16:9 responsive scaling...", flush=True)
        canvas_state = await page.locator("#canvas").evaluate("""e => ({
            pixels: [e.width, e.height], rect: e.getBoundingClientRect().toJSON(),
            gameVisible: e.width === 1280 && e.height === 720
        })""")
        canvas = canvas_state["rect"]
        if not canvas_state["gameVisible"]:
            raise RuntimeError(f"Game canvas did not retain its 1280×720 logical surface: {canvas_state}")
        ratio = canvas["width"] / canvas["height"] if canvas["height"] else 0
        if not canvas["width"] or abs(ratio - 16/9) > .02:
            raise RuntimeError(f"Game canvas layout is not responsive 16:9: {canvas}")
        print("[6/6] Testing click interaction (Register toggle)...", flush=True)
        before_input = await page.locator("#canvas").screenshot()
        await page.mouse.click(canvas["x"] + canvas["width"] * 930/1280,
                               canvas["y"] + canvas["height"] * 452/720)
        await page.wait_for_timeout(500)
        after_input = await page.locator("#canvas").screenshot()
        if before_input == after_input:
            raise RuntimeError("Game canvas did not change after clicking the Register control")
        await page.set_viewport_size({"width": 960, "height": 540})
        await page.wait_for_timeout(500)
        resized = await page.locator("#canvas").bounding_box()
        resized_ratio = resized["width"] / resized["height"] if resized and resized["height"] else 0
        if not resized or abs(resized_ratio - 16/9) > .02:
            raise RuntimeError(f"Game canvas lost 16:9 after viewport resize: {resized}")
        if errors:
            raise RuntimeError("Browser runtime errors: " + " | ".join(errors))
        print(f"Pygbag browser smoke passed: {url}; 1280×720 canvas, click interaction, responsive 16:9, no page errors", flush=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
