from __future__ import annotations

import asyncio
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


_BROWSER_FETCH_BRIDGE = r"""
window.CyberGuardStorage = window.CyberGuardStorage || {
    getItem: function(key) {
        try { return localStorage.getItem(key) || ""; } catch(e) { return ""; }
    },
    setItem: function(key, val) {
        try { localStorage.setItem(key, val); } catch(e) {}
    },
    removeItem: function(key) {
        try { localStorage.removeItem(key); } catch(e) {}
    }
};

window.__last_pasted_text = window.__last_pasted_text || "";
if (!window.__cyberguard_paste_installed) {
    window.__cyberguard_paste_installed = true;
    window.addEventListener("paste", function(e) {
        try {
            var text = (e.clipboardData || window.clipboardData).getData('text') || "";
            if (text) { window.__last_pasted_text = text; }
        } catch(err) {}
    });
}

window.CyberGuardFetch = function* (url, method, headersJson, body, timeoutMs) {
    let result = null;
    const timeout = timeoutMs || 45000;
    const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const timeoutId = setTimeout(function() {
        if (controller) controller.abort();
        if (result === null) {
            result = JSON.stringify({status: 0, body: "Quá thời gian kết nối máy chủ (Request Timeout). Nếu máy chủ đang khởi động (Cold Start), vui lòng nhấn F5 thử lại sau vài giây."});
        }
    }, timeout);

    const options = {
        method: method,
        headers: JSON.parse(headersJson),
        signal: controller ? controller.signal : undefined
    };
    if (body !== null) options.body = body;

    window.fetch(url, options)
        .then(function(response) {
            clearTimeout(timeoutId);
            return response.text().then(function(text) {
                result = JSON.stringify({status: response.status, body: text});
            });
        })
        .catch(function(error) {
            clearTimeout(timeoutId);
            if (result === null) {
                result = JSON.stringify({status: 0, body: String(error)});
            }
        });

    let iterations = 0;
    const maxIterations = Math.max(120, Math.floor(timeout / 16));
    while (result === null && iterations < maxIterations) {
        iterations++;
        yield;
    }
    if (result === null) {
        result = JSON.stringify({status: 0, body: "Yêu cầu mạng bị hủy do vượt quá thời gian tối đa"});
    }
    yield result;
};
"""


class ApiError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def decode_response(raw_body: str):
    try:
        data = json.loads(raw_body) if raw_body else {}
    except ValueError:
        return {"detail": "Server returned invalid JSON"}
    return data if isinstance(data, (dict, list)) else {"detail": "Server returned invalid JSON"}


def api_base_url() -> str:
    # 1. Check Browser runtime environment (Emscripten / Pygbag)
    if sys.platform == "emscripten" or os.name == "emscripten":
        try:
            import platform
            win = platform.window
            injected = getattr(win, "CYBERGUARD_API_URL", None)
            if injected and str(injected).strip():
                return str(injected).strip().rstrip("/")
            search = str(getattr(win.location, "search", "") or "")
            if "api=" in search:
                import urllib.parse
                qs = urllib.parse.parse_qs(search.lstrip("?"))
                if "api" in qs and qs["api"][0]:
                    return qs["api"][0].strip().rstrip("/")
        except Exception:
            pass

    # 2. Check environment variable
    configured = os.getenv("GAME_API_URL")
    if configured:
        return configured.rstrip("/")

    # 3. Check config.json file
    config = Path(__file__).resolve().parent / "config.json"
    if config.exists():
        try:
            return json.loads(config.read_text(encoding="utf-8")).get("api_url", "http://127.0.0.1:8001").rstrip("/")
        except (OSError, ValueError):
            pass

    # 4. Fallback to local default
    return "http://127.0.0.1:8001"


def get_clipboard_text() -> str:
    """Retrieve text from clipboard across WebAssembly Pygbag and Desktop OS."""
    # 1. On Emscripten / WebAssembly (pygbag)
    if sys.platform == "emscripten" or os.name == "emscripten":
        try:
            import platform
            platform.window.eval(_BROWSER_FETCH_BRIDGE)
            text = getattr(platform.window, "__last_pasted_text", "")
            if text:
                platform.window.__last_pasted_text = ""
                return str(text)
            p_text = platform.window.prompt("Dán tài khoản / mật khẩu (Ctrl+V rồi nhấn OK):", "")
            if p_text:
                return str(p_text)
        except Exception:
            pass
        return ""

    # 2. Try pygame.scrap
    try:
        import pygame
        import pygame.scrap
        if not pygame.scrap.get_init():
            try:
                pygame.scrap.init()
            except Exception:
                pass
        if pygame.scrap.get_init():
            t = pygame.scrap.get_text()
            if t:
                return str(t)
    except Exception:
        pass

    # 3. Windows ctypes
    if sys.platform == "win32":
        try:
            import ctypes
            u = ctypes.windll.user32
            k = ctypes.windll.kernel32
            if u.OpenClipboard(None):
                try:
                    h = u.GetClipboardData(13)  # CF_UNICODETEXT
                    if h:
                        p = k.GlobalLock(h)
                        if p:
                            try:
                                s = ctypes.c_wchar_p(p).value
                                if s:
                                    return s
                            finally:
                                k.GlobalUnlock(h)
                finally:
                    u.CloseClipboard()
        except Exception:
            pass

    # 4. Tkinter fallback
    try:
        import tkinter
        tk = tkinter.Tk()
        tk.withdraw()
        s = tk.clipboard_get()
        tk.destroy()
        if s:
            return str(s)
    except Exception:
        pass

    return ""


class ApiClient:
    def __init__(self):
        self.base_url = api_base_url()
        self.token: str | None = None

    def save_token(self, token: str):
        self.token = token
        if os.name == "emscripten" or __import__("sys").platform == "emscripten":
            try:
                import platform
                platform.window.eval(_BROWSER_FETCH_BRIDGE)
                platform.window.CyberGuardStorage.setItem("cyberguard_token", token)
            except Exception:
                pass
        else:
            try:
                token_file = Path(__file__).resolve().parent / ".cyberguard_token"
                token_file.write_text(token, encoding="utf-8")
            except OSError:
                pass

    def load_token(self) -> str | None:
        if os.name == "emscripten" or __import__("sys").platform == "emscripten":
            try:
                import platform
                platform.window.eval(_BROWSER_FETCH_BRIDGE)
                val = str(platform.window.CyberGuardStorage.getItem("cyberguard_token") or "")
                return val if val else None
            except Exception:
                return None
        else:
            token_file = Path(__file__).resolve().parent / ".cyberguard_token"
            if token_file.exists():
                try:
                    val = token_file.read_text(encoding="utf-8").strip()
                    return val if val else None
                except OSError:
                    return None
            return None

    def clear_token(self):
        self.token = None
        if os.name == "emscripten" or __import__("sys").platform == "emscripten":
            try:
                import platform
                platform.window.eval(_BROWSER_FETCH_BRIDGE)
                platform.window.CyberGuardStorage.removeItem("cyberguard_token")
            except Exception:
                pass
        else:
            token_file = Path(__file__).resolve().parent / ".cyberguard_token"
            if token_file.exists():
                try:
                    token_file.unlink(missing_ok=True)
                except OSError:
                    pass

    async def check_health(self, timeout: float = 5.0) -> dict:
        return await self.request("GET", "/health", timeout=timeout)

    async def request(self, method: str, path: str, payload: dict | None = None,
                      headers: dict | None = None, timeout: float = 12.0):
        request_headers = {"Accept": "application/json"}
        if payload is not None:
            request_headers["Content-Type"] = "application/json"
        if self.token:
            request_headers["Authorization"] = f"Bearer {self.token}"
        request_headers.update(headers or {})
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        url = self.base_url + path
        if os.name == "emscripten" or __import__("sys").platform == "emscripten":
            try:
                import platform
                platform.window.eval(_BROWSER_FETCH_BRIDGE)
                generator = platform.window.CyberGuardFetch(
                    url, method, json.dumps(request_headers),
                    body.decode("utf-8") if body is not None else None,
                    int(timeout * 1000)
                )
                raw = await platform.jsiter(generator)
                result = json.loads(str(raw))
                status = int(result["status"])
                raw_body = str(result["body"])
                data = decode_response(raw_body)
            except Exception as exc:
                raise ApiError(f"Không thể kết nối API: {exc}") from exc
            if status == 0:
                detail = data.get("body", "Could not connect to API") if isinstance(data, dict) else "Could not connect to API"
                raise ApiError(detail)
            if status >= 400 and not isinstance(data, dict):
                raise ApiError("Request failed", status)
            if status >= 400:
                detail = data.get("detail", "Yêu cầu thất bại")
                if isinstance(detail, list):
                    msgs = [d.get("msg", str(d)) if isinstance(d, dict) else str(d) for d in detail]
                    detail = "; ".join(msgs)
                raise ApiError(str(detail), status)
            return data
        def blocking_request():
            req = urllib.request.Request(url, data=body, headers=request_headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as response:
                    return response.status, response.read().decode("utf-8")
            except urllib.error.HTTPError as exc:
                return exc.code, exc.read().decode("utf-8", errors="replace")
        try:
            status, raw = await asyncio.to_thread(blocking_request)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise ApiError("Không kết nối được máy chủ. Hãy kiểm tra backend và thử lại.") from exc
        try:
            data = json.loads(raw) if raw else {}
        except ValueError:
            data = {"detail": "Máy chủ trả về dữ liệu không hợp lệ"}
        if status >= 400:
            detail = data.get("detail", "Yêu cầu thất bại") if isinstance(data, dict) else "Yêu cầu thất bại"
            if isinstance(detail, list):
                msgs = [d.get("msg", str(d)) if isinstance(d, dict) else str(d) for d in detail]
                detail = "; ".join(msgs)
            raise ApiError(str(detail), status)
        return data
