from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from game.api import ApiClient, ApiError
from game.main import (
    CyberGuard,
    STARTUP_AUTHENTICATED,
    STARTUP_CHECKING_AUTH,
    STARTUP_CHECKING_BACKEND,
    STARTUP_INITIALIZATION_ERROR,
    STARTUP_INITIALIZING,
    STARTUP_UNAUTHENTICATED,
)


@pytest.fixture
def mock_cyberguard(tmp_path):
    with patch("pygame.init"), \
         patch("pygame.display.set_mode"), \
         patch("pygame.display.set_caption"), \
         patch("pygame.key.start_text_input"), \
         patch("pygame.image.load"):
        cg = CyberGuard()
        cg.api = ApiClient()
        cg.api.load_token = MagicMock(return_value=None)
        cg.api.save_token = MagicMock()
        cg.api.clear_token = MagicMock()
        yield cg


def test_startup_clean_unauthenticated(mock_cyberguard):
    """Test Case 1: Khởi động sạch khi chưa có token đăng nhập."""
    cg = mock_cyberguard
    cg.api.check_health = AsyncMock(return_value={"status": "ok", "service": "cyberguard-api"})
    cg.api.load_token = MagicMock(return_value=None)

    asyncio.run(cg.run_startup_sequence())

    assert cg.startup_state == STARTUP_UNAUTHENTICATED
    assert cg.scene == "login"
    assert cg.user is None
    assert cg.startup_error == ""


def test_startup_authenticated_valid_token(mock_cyberguard):
    """Test Case 2: Khởi động khi đã lưu token hợp lệ từ trước."""
    cg = mock_cyberguard
    cg.api.check_health = AsyncMock(return_value={"status": "ok"})
    cg.api.load_token = MagicMock(return_value="valid-mock-jwt-token")
    cg.api.request = AsyncMock(side_effect=[
        {"id": "u-1", "email": "analyst@nexatech.vn", "display_name": "Linh Analyst", "role": "player"},
        [{"id": "phishing", "title": "Chiến dịch Phishing", "active": True}]
    ])

    asyncio.run(cg.run_startup_sequence())

    assert cg.startup_state == STARTUP_AUTHENTICATED
    assert cg.scene == "menu"
    assert cg.user["display_name"] == "Linh Analyst"
    assert len(cg.campaigns) == 1
    assert "KHÔI PHỤC" in cg.notice


def test_startup_expired_token(mock_cyberguard):
    """Test Case 3: Token lưu trữ đã hết hạn hoặc không hợp lệ -> xóa token và về login."""
    cg = mock_cyberguard
    cg.api.check_health = AsyncMock(return_value={"status": "ok"})
    cg.api.load_token = MagicMock(return_value="expired-token")
    cg.api.request = AsyncMock(side_effect=ApiError("Chữ ký token không hợp lệ", status=401))

    asyncio.run(cg.run_startup_sequence())

    assert cg.startup_state == STARTUP_UNAUTHENTICATED
    assert cg.scene == "login"
    assert cg.user is None
    cg.api.clear_token.assert_called_once()
    assert "hết hạn" in cg.notice


def test_startup_backend_unreachable(mock_cyberguard):
    """Test Case 4: Backend không khả dụng -> chuyển sang INITIALIZATION_ERROR và có nút thử lại."""
    cg = mock_cyberguard
    cg.api.check_health = AsyncMock(side_effect=ApiError("Không kết nối được máy chủ"))

    asyncio.run(cg.run_startup_sequence())

    assert cg.startup_state == STARTUP_INITIALIZATION_ERROR
    assert cg.scene == "startup_error"
    assert "Không thể kết nối đến máy chủ API" in cg.startup_error


def test_startup_retry_recovers(mock_cyberguard):
    """Test Case 5: Khởi động lỗi ban đầu, sau đó nhấn Thử lại khi backend bật lại."""
    cg = mock_cyberguard
    # Lần 1: Thất bại do backend tắt
    cg.api.check_health = AsyncMock(side_effect=ApiError("Connection refused"))
    asyncio.run(cg.run_startup_sequence())
    assert cg.startup_state == STARTUP_INITIALIZATION_ERROR
    assert cg.scene == "startup_error"

    # Lần 2: Người dùng nhấn Thử lại khi backend đã hoạt động
    cg.api.check_health = AsyncMock(return_value={"status": "ok"})
    cg.api.load_token = MagicMock(return_value=None)
    asyncio.run(cg.run_startup_sequence())

    assert cg.startup_state == STARTUP_UNAUTHENTICATED
    assert cg.scene == "login"
    assert cg.startup_error == ""


def test_logout_clears_state(mock_cyberguard):
    """Test kiểm tra cơ chế đăng xuất an toàn."""
    cg = mock_cyberguard
    cg.user = {"display_name": "Tester"}
    cg.session = {"id": "s-1"}
    cg.api.token = "some-token"

    cg.logout()

    assert cg.user is None
    assert cg.session is None
    assert cg.startup_state == STARTUP_UNAUTHENTICATED
    assert cg.scene == "login"
    cg.api.clear_token.assert_called_once()
