import asyncio
import time
from playwright.async_api import async_playwright

SCREENSHOT_DIR = r"C:\Users\ROG Strix\.gemini\antigravity\brain\c00b6143-08b7-41b0-a510-986be12aa300"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, channel="msedge")
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        print("[1] Navigating to http://127.0.0.1:8000/ ...")
        await page.goto("http://127.0.0.1:8000/", wait_until="load")

        print("[2] Waiting for Pygbag WASM / Python to initialize (15 seconds)...")
        await asyncio.sleep(15)
        await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_01_loaded.png")

        canvas = page.locator("#canvas")
        if await canvas.count() > 0:
            print("[3] Canvas found! Clicking to focus...")
            await canvas.click(position={"x": 640, "y": 360})
            await asyncio.sleep(1)

            # Type login credentials using exact main.py coordinates
            print("[4] Typing credentials...")
            # Email field (728, 222, 404, 57) -> Center (930, 250)
            await canvas.click(position={"x": 930, "y": 250})
            await asyncio.sleep(0.5)
            await page.keyboard.type("owner@nexatech.vn", delay=40)

            # Password field (728, 296, 404, 57) -> Center (930, 324)
            await canvas.click(position={"x": 930, "y": 324})
            await asyncio.sleep(0.5)
            await page.keyboard.type("OwnerPass123!#", delay=40)

            # Button "KẾT NỐI MÁY TRẠM" (728, 374, 404, 49) -> Center (930, 398)
            print("[4b] Submitting login form...")
            await canvas.click(position={"x": 930, "y": 398})
            await asyncio.sleep(3)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_02_logged_in.png")

            # Click "01 CHIẾN DỊCH" button (800, 130, 408, 61) -> Center (1004, 160)
            print("[5] Entering Campaigns scene from Operations Hub...")
            await canvas.click(position={"x": 1004, "y": 160})
            await asyncio.sleep(2)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_03_campaigns.png")

            # In Campaigns scene, click "TIẾP TỤC ĐẾN BRIEFING" (898, 573, 330, 51) -> Center (1063, 598)
            print("[5b] Clicking continue to Briefing...")
            await canvas.click(position={"x": 1063, "y": 598})
            await asyncio.sleep(2)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_03b_briefing.png")

            # In Briefing scene, click "🎮 BẮT ĐẦU NHẬP VAI 2D RPG" (864, 335, 332, 54) -> Center (1030, 362)
            print("[6] Entering RPG 2D mode...")
            await canvas.click(position={"x": 1030, "y": 362})
            await asyncio.sleep(3)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_04_rpg_gameplay.png")

            # Press J to open Quest Journal
            print("[7] Pressing 'J' to toggle Quest Journal open...")
            await page.keyboard.press("KeyJ")
            await asyncio.sleep(2)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_05_quest_journal_open.png")

            # Press J again to close Quest Journal
            print("[8] Pressing 'J' again to toggle Quest Journal closed...")
            await page.keyboard.press("KeyJ")
            await asyncio.sleep(1.5)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_06_quest_journal_closed.png")

            # Click on bottom bar [J] button (440, 682, 135, 28) -> Center (507, 696)
            print("[9] Clicking bottom bar [📋 J: NHIỆM VỤ] pill button...")
            await canvas.click(position={"x": 507, "y": 696})
            await asyncio.sleep(1.5)
            await page.screenshot(path=f"{SCREENSHOT_DIR}\\rpg_verify_07_mouse_toggle_journal.png")

        await browser.close()
        print("Playwright verification finished successfully!")

if __name__ == "__main__":
    asyncio.run(main())
