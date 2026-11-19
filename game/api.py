from __future__ import annotations

import asyncio
import json
import os
import urllib.error
import urllib.request
from pathlib import Path


_BROWSER_FETCH_BRIDGE = r"""
window.CyberGuardFetch = function* (url, method, headersJson, body) {
    let result = null;
    const options = {method: method, headers: JSON.parse(headersJson)};
    if (body !== null) options.body = body;
    window.fetch(url, options)
        .then(response => response.text().then(text => {
            result = JSON.stringify({status: response.status, body: text});
        }))
        .catch(error => {
            result = JSON.stringify({status: 0, body: String(error)});
        });
    while (result === null) yield;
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
    configured = os.getenv("GAME_API_URL")
    if configured:
        return configured.rstrip("/")
    config = Path(__file__).resolve().parent / "config.json"
    if config.exists():
        try:
            return json.loads(config.read_text(encoding="utf-8")).get("api_url", "http://127.0.0.1:8001").rstrip("/")
        except (OSError, ValueError):
            pass
    return "http://127.0.0.1:8001"


class ApiClient:
    def __init__(self):
        self.base_url = api_base_url()
        self.token: str | None = None

    async def request(self, method: str, path: str, payload: dict | None = None, headers: dict | None = None):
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
                    url, method, json.dumps(request_headers), body.decode("utf-8") if body is not None else None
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
                raise ApiError(data.get("detail", "Yêu cầu thất bại"), status)
            return data
        def blocking_request():
            req = urllib.request.Request(url, data=body, headers=request_headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=12) as response:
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
            raise ApiError(data.get("detail", "Yêu cầu thất bại"), status)
        return data
