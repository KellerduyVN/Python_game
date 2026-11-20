"""Browser Playwright automation test verifying end-to-end authentication and registration on Pygbag WebAssembly."""
from __future__ import annotations

import asyncio
import os
import time
from playwright.async_api import async_playwright


async def main():
    url = os.getenv("GAME_WEB_URL", "http://127.0.0.1:8000")
    print(f"[BROWSER AUTH SMOKE] Starting Playwright test against {url}...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 720})

        network_logs = []
        page.on("request", lambda r: network_logs.append(f"REQ: {r.method} {r.url}"))
        page.on("response", lambda r: network_logs.append(f"RESP: {r.status} {r.url}"))

        await page.goto(url, wait_until="domcontentloaded", timeout=60000)

        # 1. Chờ infobox WebAssembly hoàn tất
        for _ in range(60):
            disp = await page.evaluate("() => document.querySelector('#infobox') ? getComputedStyle(document.querySelector('#infobox')).display : 'none'")
            if disp == "none":
                break
            await page.wait_for_timeout(500)

        # Chờ splash sequence hoàn tất và vào màn hình login
        await page.wait_for_timeout(3500)

        canvas = page.locator("#canvas")
        bounds = await canvas.bounding_box()
        assert bounds is not None, "Canvas not found or not rendered!"

        def point(x, y):
            return bounds["x"] + bounds["width"] * x / 1280, bounds["y"] + bounds["height"] * y / 720

        print("[STEP 1] Testing Login with Existing Account via Username ('Test User')...")
        # Click email/account field (center 930, 250)
        x, y = point(930, 250)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(200)
        await page.keyboard.type("Test User", delay=15)

        # Click password field (center 930, 324)
        x, y = point(930, 324)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(200)
        await page.keyboard.type("Password123456!", delay=15)

        # Click button 'KẾT NỐI MÁY TRẠM' (center 930, 398)
        x, y = point(930, 398)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(3000)

        # Kiểm tra đã vào màn hình Menu (Operations Hub)
        login_success = any("RESP: 200 http://127.0.0.1:8001/auth/login" in log for log in network_logs)
        campaigns_loaded = any("RESP: 200 http://127.0.0.1:8001/campaigns" in log for log in network_logs)
        assert login_success, f"Login request failed! Logs: {network_logs[-10:]}"
        assert campaigns_loaded, f"Campaigns failed to load! Logs: {network_logs[-10:]}"
        print("[STEP 1 SUCCESS] Đăng nhập tài khoản cũ bằng username thành công, đã tải menu chiến dịch!")

        print("[STEP 2] Testing Logout...")
        # Button 05 ĐĂNG XUẤT: x=800..1208, y=450..511 (center: 1004, 480)
        x, y = point(1004, 480)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(1000)

        print("[STEP 3] Testing Registration with Brand New Account...")
        # Click button 'TẠO TÀI KHOẢN MỚI' (center: 930, 452)
        x, y = point(930, 452)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(500)

        uid = int(time.time_ns())
        new_name = f"Hero_{uid % 1000000}"
        new_email = f"hero-{uid}@nexatech.vn"
        new_pass = "StrongPass2026!Secure"

        # Click Mật danh (center: 930, 250)
        x, y = point(930, 250)
        await page.mouse.click(x, y)
        await page.keyboard.type(new_name, delay=15)

        # Click Email (center: 930, 324)
        x, y = point(930, 324)
        await page.mouse.click(x, y)
        await page.keyboard.type(new_email, delay=15)

        # Click Mật khẩu (center: 930, 398)
        x, y = point(930, 398)
        await page.mouse.click(x, y)
        await page.keyboard.type(new_pass, delay=15)

        # Click button 'TẠO TÀI KHOẢN' (center: 930, 472)
        x, y = point(930, 472)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(3500)

        reg_success = any("RESP: 201 http://127.0.0.1:8001/auth/register" in log for log in network_logs)
        assert reg_success, f"Registration failed! Logs: {network_logs[-10:]}"
        print(f"[STEP 3 SUCCESS] Đăng ký tài khoản mới ({new_email}) thành công và vào game!")

        print("[STEP 4] Testing Session Persistence across Page Reload (F5)...")
        network_logs.clear()
        await page.reload(wait_until="domcontentloaded")

        # Chờ infobox WebAssembly hoàn tất
        for _ in range(60):
            disp = await page.evaluate("() => document.querySelector('#infobox') ? getComputedStyle(document.querySelector('#infobox')).display : 'none'")
            if disp == "none":
                break
            await page.wait_for_timeout(500)

        await page.wait_for_timeout(4000)

        # Verify token restoration via GET /users/me or GET /auth/me
        token_restored = any("RESP: 200 http://127.0.0.1:8001/users/me" in log or "RESP: 200 http://127.0.0.1:8001/auth/me" in log for log in network_logs)
        assert token_restored, f"Token session was not restored on reload! Logs: {network_logs}"
        print("[STEP 4 SUCCESS] F5 reload đã tự động khôi phục phiên đăng nhập hợp lệ mà không bị văng ra login!")

        print("\n===> TẤT CẢ CÁC BƯỚC SMOKE TEST TRÌNH DUYỆT ĐỀU ĐẠT CHUẨN 100%! <===")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
