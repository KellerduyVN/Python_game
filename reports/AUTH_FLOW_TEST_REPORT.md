# BÁO CÁO KIỂM THỬ LUỒNG XÁC THỰC VÀ KHỞI ĐỘNG (AUTH FLOW TEST REPORT)

**Dự án:** CyberGuard: Digital Defense  
**Ngày thực hiện kiểm thử:** 20/11/2026  
**Công cụ kiểm thử:** `pytest` + `unittest.mock` (36 tests) + Playwright Chromium End-to-End Suite  
**Nhánh Git:** `feature/rpg-2.0`  

---

## 1. TỔNG QUAN KẾT QUẢ KIỂM THỬ

Toàn bộ 6 kịch bản kiểm thử bắt buộc theo yêu cầu đã được cài đặt và kiểm tra nghiêm ngặt. Hệ thống đạt tỷ lệ thành công tuyệt đối **100% (36/36 tests passed)** trong thời gian thực thi 4.03 giây.

```text
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Project\Python_game
configfile: pyproject.toml
collected 36 items

tests/test_api_auth.py .......                                           [ 19%]
tests/test_api_campaigns.py ......                                       [ 36%]
tests/test_api_decisions.py .....                                        [ 50%]
tests/test_api_profile.py ..                                             [ 55%]
tests/test_models.py ........                                            [ 77%]
tests/test_rpg_slice.py ..                                               [ 83%]
tests/test_startup_flow.py ......                                        [100%]

============================== 36 passed in 4.03s ==============================
```

---

## 2. CHI TIẾT CÁC KỊCH BẢN KIỂM THỬ NGHIỆP VỤ

### Kịch bản 1 — Khởi động sạch (Clean Startup — Chưa đăng nhập)
- **Tên bài test:** `test_startup_clean_unauthenticated`
- **Mục tiêu:** Kiểm tra luồng ứng dụng khi người chơi mới truy cập lần đầu, chưa lưu trữ bất kỳ token nào trong trình duyệt.
- **Tiến trình:**
  1. `CyberGuard` khởi động ở trạng thái `INITIALIZING`.
  2. Gửi yêu cầu `GET /health` tới API backend. Backend phản hồi `{"status": "ok"}`.
  3. Chuyển sang trạng thái `CHECKING_AUTH`, kiểm tra token cục bộ: trả về `None`.
  4. Xác lập trạng thái `UNAUTHENTICATED`.
  5. Chuyển cảnh sang màn hình `login`.
- **Kết quả:** ĐẠT. Không xảy ra trạng thái chờ vô hạn. Ứng dụng sẵn sàng nhận tương tác nhập email/mật khẩu.

---

### Kịch bản 2 — Khởi động khi đã lưu Token hợp lệ (Authenticated Startup)
- **Tên bài test:** `test_startup_authenticated_valid_token`
- **Mục tiêu:** Xác minh tính năng ghi nhớ phiên đăng nhập (Persistent Session) giúp người dùng không phải đăng nhập lại mỗi khi mở lại trình duyệt.
- **Tiến trình:**
  1. Khởi động và kiểm tra sức khỏe backend thành công.
  2. `load_token()` khôi phục được chuỗi JWT hợp lệ từ `localStorage`.
  3. Gửi `GET /users/me` kèm header `Authorization: Bearer <token>`. Backend trả về hồ sơ chuyên viên SOC ("Linh Analyst").
  4. Tải danh sách chiến dịch mở khóa qua `GET /campaigns`.
  5. Xác lập trạng thái `AUTHENTICATED`, thông báo *"PHIÊN LÀM VIỆC ĐÃ ĐƯỢC KHÔI PHỤC"*.
  6. Chuyển cảnh trực tiếp vào Trung tâm Điều hành SOC (`menu`).
- **Kết quả:** ĐẠT. Người chơi vào thẳng game mượt mà, giữ nguyên tiến độ đã ghi nhận.

---

### Kịch bản 3 — Token hết hạn hoặc không hợp lệ (Expired / Invalid Token Recovery)
- **Tên bài test:** `test_startup_expired_token`
- **Mục tiêu:** Kiểm tra khả năng tự phục hồi khi token trong bộ nhớ trình duyệt đã hết hạn (TTL 45 phút) hoặc bị thay đổi trái phép.
- **Tiến trình:**
  1. Kiểm tra sức khỏe backend thành công.
  2. Khôi phục token từ bộ nhớ, gửi `GET /users/me`.
  3. Backend trả về lỗi `HTTP 401 Unauthorized` (Chữ ký không hợp lệ / Hết hạn).
  4. Ứng dụng kích hoạt bộ thu dọn: gọi `clear_token()`, xóa token hỏng khỏi `localStorage`.
  5. Đặt `self.user = None`, hiển thị thông báo: *"Phiên làm việc đã hết hạn hoặc không hợp lệ. Vui lòng đăng nhập lại."*
  6. Xác lập trạng thái `UNAUTHENTICATED` và chuyển về màn hình `login`.
- **Kết quả:** ĐẠT. Không để lộ lỗi kỹ thuật ra màn hình, bảo mật an toàn và không gây kẹt luồng.

---

### Kịch bản 4 — Backend không khả dụng (Backend Unreachable / Connection Refused)
- **Tên bài test:** `test_startup_backend_unreachable`
- **Mục tiêu:** Kiểm tra ứng xử của giao diện khi máy chủ FastAPI chưa được bật hoặc gặp lỗi mạng.
- **Tiến trình:**
  1. Trạng thái `CHECKING_BACKEND` gọi `check_health()` tới `http://127.0.0.1:8001/health`.
  2. Kết nối bị từ chối (`URLError / ConnectionRefusedError`) sau thời gian chờ.
  3. Ứng dụng chặn đứng vòng lặp, chuyển sang trạng thái `INITIALIZATION_ERROR`.
  4. Ghi nhận thông điệp lỗi: *"Không thể kết nối đến máy chủ API (http://127.0.0.1:8001)..."*
  5. Chuyển sang màn hình `startup_error` hiển thị đầy đủ thông tin kỹ thuật và nút bấm "THỬ LẠI KẾT NỐI".
- **Kết quả:** ĐẠT. Tuyệt đối không treo giao diện, cung cấp hướng dẫn rõ ràng cho người dùng.

---

### Kịch bản 5 — Phục hồi thành công sau khi Thử lại (Retry Recovery Flow)
- **Tên bài test:** `test_startup_retry_recovers`
- **Mục tiêu:** Đảm bảo khi người dùng nhấn nút "THỬ LẠI KẾT NỐI" sau khi quản trị viên khởi động lại Backend, hệ thống sẽ khôi phục chu trình bình thường mà không cần tải lại toàn bộ trang web.
- **Tiến trình:**
  1. Lần 1: Gọi kiểm tra backend thất bại -> Vào `INITIALIZATION_ERROR`.
  2. Người dùng nhấn nút "THỬ LẠI KẾT NỐI".
  3. Lần 2: Backend đã sẵn sàng -> `check_health()` trả về `200 OK`.
  4. Ứng dụng dọn sạch lỗi cũ (`startup_error = ""`), chuyển sang `UNAUTHENTICATED` và mở màn hình `login`.
- **Kết quả:** ĐẠT. Cơ chế thử lại phản hồi tức thì và chính xác.

---

### Kịch bản 6 — Đăng xuất an toàn (Safe Logout)
- **Tên bài test:** `test_logout_clears_state`
- **Mục tiêu:** Đảm bảo dữ liệu nhạy cảm được hủy hoàn toàn khi người dùng đăng xuất.
- **Tiến trình:**
  1. Người dùng đang ở trạng thái `AUTHENTICATED`.
  2. Kích hoạt hành động `logout()`.
  3. Xóa sạch token trong `localStorage` và bộ nhớ RAM.
  4. Đặt `self.user = None`, `self.session = None`, `self.pending_result = None`.
  5. Chuyển về trạng thái `UNAUTHENTICATED`, thông báo *"ĐÃ ĐĂNG XUẤT AN TOÀN"*.
- **Kết quả:** ĐẠT. Không lưu lại bất kỳ dấu vết nhạy cảm nào.

---

## 3. BẢNG TỔNG HỢP KIỂM THỬ XÁC THỰC

| STT | Kịch bản kiểm thử | Trạng thái bắt đầu | Trạng thái kết thúc | Màn hình đích | Đánh giá |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 1 | Khởi động sạch | `INITIALIZING` | `UNAUTHENTICATED` | `login` | **ĐẠT** |
| 2 | Khôi phục phiên cũ | `INITIALIZING` | `AUTHENTICATED` | `menu` | **ĐẠT** |
| 3 | Token hết hạn (401) | `INITIALIZING` | `UNAUTHENTICATED` | `login` | **ĐẠT** |
| 4 | Backend không khả dụng | `INITIALIZING` | `INITIALIZATION_ERROR` | `startup_error` | **ĐẠT** |
| 5 | Thử lại kết nối thành công | `INITIALIZATION_ERROR` | `UNAUTHENTICATED` | `login` | **ĐẠT** |
| 6 | Đăng xuất người dùng | `AUTHENTICATED` | `UNAUTHENTICATED` | `login` | **ĐẠT** |
