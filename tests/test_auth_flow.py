"""Comprehensive verification suite for CyberGuard Authentication and Registration.

Covers all 10 core backend test cases defined in Master Goal:
1. Đăng ký tài khoản hợp lệ.
2. Đăng nhập tài khoản vừa đăng ký (hỗ trợ cả email và username).
3. Đăng nhập bằng tài khoản cũ trong hệ thống.
4. Đăng nhập sai mật khẩu (bị từ chối đúng 401).
5. Đăng nhập tài khoản không tồn tại (bị từ chối đúng 401).
6. Đăng ký username/mật danh đã tồn tại (bị từ chối đúng 409).
7. Đăng ký email đã tồn tại (bị từ chối đúng 409).
8. Gửi payload thiếu trường / dữ liệu không hợp lệ (422 thông báo tiếng Việt rõ ràng).
9. Gọi API /auth/me bằng JWT hợp lệ.
10. Gọi API /auth/me bằng JWT không hợp lệ hoặc hết hạn (401).
"""
from __future__ import annotations

import time
from uuid import uuid4

import jwt
from fastapi.testclient import TestClient

from backend.app import app
from backend.config import SECRET_KEY
from backend.security import ALGORITHM


def test_case_1_and_2_registration_and_login_dual_identity():
    client = TestClient(app)
    uid = uuid4().hex[:8]
    email = f"agent-verify-{uid}@nexatech.vn"
    username = f"Agent_{uid}"
    password = "SuperSecurePassword2026!"

    # Case 1: Đăng ký tài khoản hợp lệ
    reg_resp = client.post("/auth/register", json={
        "email": email,
        "password": password,
        "display_name": username
    })
    assert reg_resp.status_code == 201, reg_resp.text
    data = reg_resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == email.lower()
    assert data["user"]["display_name"] == username
    assert data["user"]["username"] == username

    # Case 2a: Đăng nhập bằng email
    login_email_resp = client.post("/auth/login", json={
        "email": email,
        "password": password
    })
    assert login_email_resp.status_code == 200, login_email_resp.text
    assert "access_token" in login_email_resp.json()

    # Case 2b: Đăng nhập bằng username (mật danh) qua trường email hoặc username
    login_user_resp = client.post("/auth/login", json={
        "email": username,
        "password": password
    })
    assert login_user_resp.status_code == 200, login_user_resp.text
    assert login_user_resp.json()["user"]["id"] == data["user"]["id"]

    # Case 2c: Đăng nhập không phân biệt chữ hoa/chữ thường
    login_lower_resp = client.post("/auth/login", json={
        "email": username.lower(),
        "password": password
    })
    assert login_lower_resp.status_code == 200, login_lower_resp.text


def test_case_3_login_existing_account():
    client = TestClient(app)
    # wasm-1795163679556529900@example.com hoặc testuser123@nexatech.vn đã có trong database
    resp = client.post("/auth/login", json={
        "email": "testuser123@nexatech.vn",
        "password": "Password123456!"
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["user"]["email"] == "testuser123@nexatech.vn"
    assert resp.json()["user"]["display_name"] == "Test User"

    # Đăng nhập bằng display_name của tài khoản cũ
    resp_name = client.post("/auth/login", json={
        "email": "Test User",
        "password": "Password123456!"
    })
    assert resp_name.status_code == 200, resp_name.text


def test_case_4_login_wrong_password():
    client = TestClient(app)
    resp = client.post("/auth/login", json={
        "email": "testuser123@nexatech.vn",
        "password": "IncorrectPassword123"
    })
    assert resp.status_code == 401
    assert "không chính xác" in resp.json()["detail"]


def test_case_5_login_nonexistent_account():
    client = TestClient(app)
    resp = client.post("/auth/login", json={
        "email": f"ghost-user-{uuid4().hex[:10]}@nowhere.com",
        "password": "SomePassword123!"
    })
    assert resp.status_code == 401
    assert "không chính xác" in resp.json()["detail"]


def test_case_6_register_duplicate_username():
    client = TestClient(app)
    uid = uuid4().hex[:8]
    uname = f"UniqueUser_{uid}"

    # Đăng ký tài khoản đầu tiên
    r1 = client.post("/auth/register", json={
        "email": f"u1-{uid}@nexatech.vn",
        "password": "Password123456!",
        "display_name": uname
    })
    assert r1.status_code == 201

    # Đăng ký tài khoản thứ 2 với username trùng (khác email)
    r2 = client.post("/auth/register", json={
        "email": f"u2-{uid}@nexatech.vn",
        "password": "Password123456!",
        "display_name": uname.lower()  # Trùng cả khi khác hoa thường
    })
    assert r2.status_code == 409
    assert "mật danh" in r2.json()["detail"] or "Tên người dùng" in r2.json()["detail"]


def test_case_7_register_duplicate_email():
    client = TestClient(app)
    uid = uuid4().hex[:8]
    email = f"duplicate-{uid}@nexatech.vn"

    r1 = client.post("/auth/register", json={
        "email": email,
        "password": "Password123456!",
        "display_name": f"UserA_{uid}"
    })
    assert r1.status_code == 201

    # Đăng ký trùng email với case khác và khoảng trắng
    r2 = client.post("/auth/register", json={
        "email": f"  {email.upper()}  ",
        "password": "Password123456!",
        "display_name": f"UserB_{uid}"
    })
    assert r2.status_code == 409
    assert "email đã được đăng ký" in r2.json()["detail"].lower()


def test_case_8_missing_and_invalid_fields():
    client = TestClient(app)

    # 8a: Mật khẩu quá ngắn (< 12 ký tự)
    r_short = client.post("/auth/register", json={
        "email": "valid@example.com",
        "password": "short",
        "display_name": "ValidName"
    })
    assert r_short.status_code == 422
    assert "12 ký tự" in r_short.json()["detail"]

    # 8b: Email không đúng định dạng
    r_bad_email = client.post("/auth/register", json={
        "email": "not-an-email",
        "password": "Password123456!",
        "display_name": "ValidName"
    })
    assert r_bad_email.status_code == 422
    assert "email" in r_bad_email.json()["detail"].lower()

    # 8c: Mật danh quá ngắn (< 2 ký tự)
    r_short_name = client.post("/auth/register", json={
        "email": "valid@example.com",
        "password": "Password123456!",
        "display_name": "x"
    })
    assert r_short_name.status_code == 422
    assert "Mật danh" in r_short_name.json()["detail"]


def test_case_9_auth_me_valid_jwt():
    client = TestClient(app)
    uid = uuid4().hex[:8]
    reg = client.post("/auth/register", json={
        "email": f"me-{uid}@nexatech.vn",
        "password": "Password123456!",
        "display_name": f"Me_{uid}"
    })
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Endpoint /auth/me
    resp_auth = client.get("/auth/me", headers=headers)
    assert resp_auth.status_code == 200
    assert resp_auth.json()["email"] == f"me-{uid}@nexatech.vn"
    assert resp_auth.json()["username"] == f"Me_{uid}"

    # Endpoint /users/me
    resp_users = client.get("/users/me", headers=headers)
    assert resp_users.status_code == 200
    assert resp_users.json() == resp_auth.json()


def test_case_10_auth_me_invalid_or_expired_jwt():
    client = TestClient(app)

    # 10a: Không truyền token
    r_no_token = client.get("/auth/me")
    assert r_no_token.status_code == 401

    # 10b: Token rác
    r_bad_token = client.get("/auth/me", headers={"Authorization": "Bearer not-a-valid-jwt"})
    assert r_bad_token.status_code == 401

    # 10c: Token hết hạn
    expired_payload = {
        "sub": str(uuid4()),
        "iat": int(time.time()) - 3600,
        "exp": int(time.time()) - 100,
        "jti": str(uuid4())
    }
    expired_token = jwt.encode(expired_payload, SECRET_KEY, algorithm=ALGORITHM)
    r_expired = client.get("/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert r_expired.status_code == 401
    assert "hết hạn" in r_expired.json()["detail"]


def test_case_11_auth_heartbeat_session_keepalive():
    """Verify /auth/heartbeat and /auth/refresh keep alive session with fresh token."""
    client = TestClient(app)
    uid = uuid4().hex[:8]
    reg = client.post("/auth/register", json={
        "email": f"keepalive-{uid}@nexatech.vn",
        "password": "Password123!",
        "display_name": f"KeepAlive_{uid}"
    })
    assert reg.status_code == 201
    orig_token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {orig_token}"}

    # 1. Post to /auth/heartbeat
    r_hb = client.post("/auth/heartbeat", headers=headers)
    assert r_hb.status_code == 200
    hb_data = r_hb.json()
    assert "access_token" in hb_data
    assert hb_data["status"] == "active"
    assert hb_data["user"]["email"] == f"keepalive-{uid}@nexatech.vn"

    # New token is valid and works
    new_token = hb_data["access_token"]
    r_me = client.get("/auth/me", headers={"Authorization": f"Bearer {new_token}"})
    assert r_me.status_code == 200

    # 2. Post to /auth/refresh
    r_ref = client.post("/auth/refresh", headers={"Authorization": f"Bearer {new_token}"})
    assert r_ref.status_code == 200
    assert "access_token" in r_ref.json()

