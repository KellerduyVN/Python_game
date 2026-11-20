# BÁO CÁO KIỂM THỬ HỒI QUY: HỆ THỐNG XÁC THỰC CYBERGUARD
**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Thời gian thực hiện:** 20/11/2026  
**Công cụ kiểm thử:** Pytest 9.2.0, Playwright Chromium, FastAPI TestClient

---

## 1. MỤC TIÊU KIỂM THỬ

Xác nhận tính toàn vẹn của hệ thống xác thực sau khi khắc phục lỗi:
1. Đảm bảo toàn bộ 10 ca kiểm thử độc lập của Backend đạt 100%.
2. Đảm bảo toàn bộ 36 bài kiểm thử cũ của dự án không bị hồi quy (regression-free).
3. Đảm bảo các kịch bản kiểm thử trình duyệt thực tế (Playwright Chromium) vượt qua tất cả các bước từ đăng nhập tài khoản cũ, đăng xuất, đăng ký tài khoản mới, đến tải lại trang (F5) khôi phục phiên.

---

## 2. KẾT QUẢ KIỂM THỬ BACKEND ĐỘC LẬP (10 CA KIỂM THỬ BẮT BUỘC)

File kiểm thử chuyên biệt: `tests/test_auth_flow.py`

| STT | Ca kiểm thử | Mô tả kịch bản | Kết quả | Chi tiết phản hồi |
| :---: | :--- | :--- | :---: | :--- |
| **1** | Đăng ký tài khoản hợp lệ | Gửi payload đầy đủ `email`, `password` ($\ge 12$ ký tự), `display_name` | **PASS** | HTTP 201 Created, cấp `access_token` JWT, trả về profile |
| **2a** | Đăng nhập bằng Email | Dùng email vừa đăng ký để đăng nhập | **PASS** | HTTP 200 OK, cấp `access_token` |
| **2b** | Đăng nhập bằng Username | Dùng mật danh (display_name) để đăng nhập | **PASS** | HTTP 200 OK, định danh đúng người dùng |
| **2c** | Đăng nhập không phân biệt hoa thường | Nhập mật danh dạng chữ thường hoặc chữ hoa | **PASS** | HTTP 200 OK, tìm kiếm `func.lower()` chính xác |
| **3** | Đăng nhập bằng tài khoản cũ | Đăng nhập bằng tài khoản sẵn có trong database SQLite | **PASS** | HTTP 200 OK, giải mã hash Argon2id thành công |
| **4** | Đăng nhập sai mật khẩu | Nhập đúng tài khoản nhưng sai mật khẩu | **PASS** | HTTP 401 Unauthorized, thông báo rõ ràng |
| **5** | Đăng nhập tài khoản không tồn tại | Nhập email/username chưa từng đăng ký | **PASS** | HTTP 401 Unauthorized, thông báo từ chối đúng |
| **6** | Đăng ký username trùng lặp | Đăng ký tài khoản mới với mật danh đã có người dùng | **PASS** | HTTP 409 Conflict: *"Tên người dùng (mật danh) đã được sử dụng"* |
| **7** | Đăng ký email trùng lặp | Đăng ký với email đã tồn tại (kể cả khác case/khoảng trắng) | **PASS** | HTTP 409 Conflict: *"Địa chỉ email đã được đăng ký"* |
| **8** | Payload thiếu trường / dữ liệu sai | Mật khẩu < 12 ký tự, email thiếu `@`, mật danh < 2 ký tự | **PASS** | HTTP 422, thông báo tiếng Việt cụ thể từng trường |
| **9** | Gọi `/auth/me` với JWT hợp lệ | Truy vấn profile người dùng kèm Bearer token hợp lệ | **PASS** | HTTP 200 OK, trả về đúng `email`, `display_name`, `username` |
| **10** | Gọi `/auth/me` với JWT sai / hết hạn | Không truyền token, truyền token giả hoặc token đã hết hạn | **PASS** | HTTP 401 Unauthorized: *"Phiên đăng nhập không hợp lệ hoặc đã hết hạn"* |

**Lệnh thực thi:**
```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_auth_flow.py -v
```
**Kết quả:**
```
tests/test_auth_flow.py::test_case_1_and_2_registration_and_login_dual_identity PASSED
tests/test_auth_flow.py::test_case_3_login_existing_account PASSED
tests/test_auth_flow.py::test_case_4_login_wrong_password PASSED
tests/test_auth_flow.py::test_case_5_login_nonexistent_account PASSED
tests/test_auth_flow.py::test_case_6_register_duplicate_username PASSED
tests/test_auth_flow.py::test_case_7_register_duplicate_email PASSED
tests/test_auth_flow.py::test_case_8_missing_and_invalid_fields PASSED
tests/test_auth_flow.py::test_case_9_auth_me_valid_jwt PASSED
tests/test_auth_flow.py::test_case_10_auth_me_invalid_or_expired_jwt PASSED
======================== 9 passed in 1.07s =========================
```

---

## 3. TOÀN BỘ BỘ KIỂM THỬ TOÀN DỰ ÁN (FULL PYTEST SUITE)

**Lệnh thực thi:**
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
**Kết quả:**
```
.............................................                            [100%]
45 passed in 4.65s (Exit code: 0)
```
- Bộ kiểm thử tăng từ **36 tests lên 45 tests**.
- Toàn bộ các kiểm thử về đồ thị kịch bản, tính điểm, cơ chế khởi động (Startup State Machine), RBAC, phân quyền và phiên chơi đều đạt 100%.

---

## 4. KẾT QUẢ KIỂM THỬ TRÊN TRÌNH DUYỆT THỰC TẾ (PLAYWRIGHT CHROMIUM)

### 4.1. Kịch bản xác thực toàn trình: `deployment/browser_auth_smoke.py`
- **Bước 1 (Đăng nhập tài khoản cũ):** Nhập mật danh `"Test User"` và mật khẩu `"Password123456!"` $\rightarrow$ Đăng nhập thành công, chuyển sang màn hình Menu Operations Hub (`RESP: 200 /auth/login`, `RESP: 200 /campaigns`).
- **Bước 2 (Đăng xuất):** Nhấn nút `05 ĐĂNG XUẤT` $\rightarrow$ Xóa sạch phiên làm việc, dọn dẹp các trường nhập liệu, chuyển về màn hình đăng nhập an toàn.
- **Bước 3 (Đăng ký tài khoản mới):** Nhấn `TẠO TÀI KHOẢN MỚI`, nhập mật danh, email và mật khẩu mới $\ge 12$ ký tự $\rightarrow$ Đăng ký thành công (`RESP: 201 /auth/register`), tự động chuyển vào Operations Hub.
- **Bước 4 (Khôi phục phiên khi F5 reload):** Reload lại trang trình duyệt $\rightarrow$ Khởi động WebAssembly thành công, tự động đọc token từ `localStorage`, gọi `GET /users/me` thành công và giữ nguyên phiên đăng nhập.
- **Kết quả:** `PASS 100%` (Exit code: 0).

### 4.2. Kịch bản E2E Gameplay: `deployment/browser_api_smoke.py`
- Tự động đăng ký người dùng mới $\rightarrow$ Tải 5 chiến dịch $\rightarrow$ Tạo phiên chơi mới $\rightarrow$ Điều tra bằng chứng $\rightarrow$ Đưa ra quyết định và nhận điểm từ server $\rightarrow$ **PASS 100%**.

### 4.3. Kịch bản bố cục giao diện: `deployment/browser_smoke.py`
- Khởi động canvas 1280x720, tỷ lệ chuẩn 16:9, tương tác nút bấm và form $\rightarrow$ **PASS 100%**.
