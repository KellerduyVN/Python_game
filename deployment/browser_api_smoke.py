"""Exercise browser registration and the authenticated campaign request locally."""
from __future__ import annotations

import asyncio
import os
import time
from urllib.parse import urlparse

from playwright.async_api import async_playwright


async def main():
    url = os.getenv("GAME_WEB_URL", "http://127.0.0.1:8000")
    if urlparse(url).hostname not in {"localhost", "127.0.0.1"}:
        raise RuntimeError("Browser API smoke is restricted to a local game server")
    seen = []
    errors = []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 720})
        page.on("request", lambda request: seen.append(("request", request.url, request.post_data)))
        page.on("response", lambda response: seen.append(("response", response.url, response.status)))
        page.on("pageerror", lambda error: errors.append(str(error)))
        response = await page.goto(url, wait_until="domcontentloaded", timeout=120_000)
        if response is None or not response.ok:
            raise RuntimeError(f"Game page failed to load: {url}")
        for _ in range(60):
            disp = await page.evaluate("() => document.querySelector('#infobox') ? getComputedStyle(document.querySelector('#infobox')).display : 'none'")
            if disp == "none":
                break
            text = (await page.evaluate("() => document.querySelector('#infobox')?.innerText || ''")).lower()
            if "click" in text or "bấm" in text:
                box = await page.locator("#infobox").bounding_box()
                if box:
                    await page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await page.wait_for_timeout(500)

        await page.wait_for_function("getComputedStyle(document.querySelector('#infobox')).display === 'none'",
                                     timeout=30_000)
        await page.wait_for_timeout(3_000)  # Cho phép splash scene nạp xong và chuyển sang màn hình login.
        canvas = page.locator("#canvas")
        bounds = await canvas.bounding_box()

        def point(x, y):
            return bounds["x"] + bounds["width"] * x / 1280, bounds["y"] + bounds["height"] * y / 720

        x, y = point(930, 452)
        await page.mouse.click(x, y)  # Switch login form to registration.
        await page.wait_for_timeout(300)
        email = f"wasm-{time.time_ns()}@example.com"
        for x0, y0, value in ((900, 250, "Browser Agent"), (900, 324, email),
                              (900, 399, "SafeDemoPass!2026")):
            x, y = point(x0, y0)
            await page.mouse.click(x, y)
            await page.keyboard.type(value, delay=8)
        x, y = point(930, 470)
        await page.mouse.click(x, y)
        await page.wait_for_function("""() => {
            const rows = document.querySelectorAll('#terminal .xterm-rows > div');
            return [...rows].some(row => row.textContent.includes('pygame-ce'));
        }""", timeout=20_000)
        await page.wait_for_timeout(5_000)
        routes = [(item[0], item[1], item[2]) for item in seen]
        registered = any(kind == "response" and url.endswith("/auth/register") and code == 201
                         for kind, url, code in routes)
        loaded = any(kind == "response" and url.endswith("/campaigns") and code == 200
                     for kind, url, code in routes)
        if not registered or not loaded:
            await page.screenshot(path="temp_browser_api_failure.png")
            term_text = (await page.locator('#terminal').text_content()) or ""
            raise RuntimeError(f"Browser API flow incomplete; register={registered}, campaigns={loaded}, "
                               f"events={routes[-12:]}, terminal={term_text[-800:]}")

        async def click_game(x0, y0):
            rect = await canvas.bounding_box()
            await page.mouse.click(rect["x"] + rect["width"] * x0 / 1280,
                                   rect["y"] + rect["height"] * y0 / 720)

        async def wait_route(fragment, status, timeout=15_000):
            deadline = time.monotonic() + timeout / 1000
            while time.monotonic() < deadline:
                if any(kind == "response" and fragment in route and code == status
                       for kind, route, code in seen):
                    return
                await page.wait_for_timeout(100)
            await page.screenshot(path="temp_browser_api_failure.png")
            raise RuntimeError(f"Browser did not receive {status} from {fragment}; events={seen[-12:]}")

        await click_game(1_000, 160)  # Main menu → campaign archive.
        await page.wait_for_timeout(1_500)
        await click_game(240, 263)  # Select the first unlocked campaign.
        await page.wait_for_timeout(500)
        await click_game(1_060, 598)  # Create a server-backed game session.
        await wait_route("/sessions", 201)
        await click_game(1_028, 567)  # Open the simulated workstation.
        await page.wait_for_timeout(300)
        await click_game(1_075, 310)  # Inspect two pieces of scenario evidence.
        await wait_route("/inspect/", 200)
        await click_game(1_075, 377)
        await page.wait_for_timeout(300)
        await click_game(1_075, 583)  # Evidence unlocks the decision screen.
        await page.wait_for_timeout(300)
        await click_game(232, 550)  # Record a server-scored decision.
        await wait_route("/decision", 200)
        routes = [(item[0], item[1], item[2]) for item in seen]
        required = (("/sessions", 201), ("/inspect/", 200), ("/decision", 200))
        missing = [(fragment, status) for fragment, status in required
                   if not any(kind == "response" and fragment in route and code == status
                              for kind, route, code in routes)]
        if missing:
            raise RuntimeError(f"Gameplay API routes missing: {missing}; events={routes[-16:]}")
        terminal = (await page.locator("#terminal").text_content()) or ""
        if "browser.PromiseWrapper" in terminal or "Traceback (most recent call last)" in terminal:
            raise RuntimeError("Pygbag terminal reported a Python runtime exception: " + terminal[-800:])
        if errors:
            raise RuntimeError("Browser JavaScript errors: " + " | ".join(errors))
        print("Browser API smoke passed: registration, campaign loading, session creation, evidence inspection, "
              "and server-scored decision; no page errors")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
