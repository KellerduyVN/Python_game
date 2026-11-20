# BÁO CÁO ĐIỀU TRA NGUYÊN NHÂN GỐC RỄ: LỖI ĐĂNG NHẬP VÀ ĐĂNG KÝ TÀI KHOẢN CYBERGUARD
**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Thời gian lập báo cáo:** 20/11/2026  
**Trạng thái điều tra:** Đã xác định toàn diện nguyên nhân gốc rễ và chứng minh qua log, HTTP status, DB state.

---

## 1. TỔNG QUAN VẤN ĐỀ

Sau khi giải quyết triệt để lỗi Loading vô hạn (`Loading, please wait ...`), hệ thống đã đưa người dùng tiếp cận thành công màn hình xác thực máy trạm (`02 / WORKSTATION ACCESS`). Tuy nhiên, người dùng gặp phải hai vấn đề nghiêm trọng:
1. **Không đăng nhập được bằng tài khoản đã có sẵn trong hệ thống.**
2. **Không tạo được tài khoản mới trên giao diện game.**

Qua quá trình truy vết độc lập từ Frontend Pygbag WebAssembly, API Backend FastAPI, cơ sở dữ liệu SQLite/Argon2 và các mô hình Pydantic, nhóm phát triển xác định rằng **hai lỗi này bắt nguồn từ các nguyên nhân kỹ thuật hoàn toàn độc lập**, không phải cùng một nguyên nhân đơn lẻ.

---

## 2. NGUYÊN NHÂN GỐC RỄ: LỖI ĐĂNG NHẬP TÀI KHOẢN CŨ

### 2.1. Phân tích hiện trạng Database và Thuật toán Hashing
- Kiểm tra bảng `users` trong cơ sở dữ liệu `database/cyberguard.db`:
  - Tổng số bản ghi người dùng hiện có: **138 người dùng**.
  - Toàn bộ 138 người dùng đều lưu trữ mật khẩu dưới dạng chuỗi hash **Argon2id** (`$argon2id$v=19$m=65536,t=3,p=4$...`).
  - Cấu trúc bảng `users` bao gồm các trường:
    - `id`: `VARCHAR(36)` (UUID)
    - `email`: `VARCHAR(254)` (Unique)
    - `display_name`: `VARCHAR(48)` (Tên hiển thị / Mật danh)
    - `password_hash`: `VARCHAR(255)`
    - `role`: `VARCHAR(16)`
    - `active`: `BOOLEAN`
    - `created_at`: `DATETIME`
  - Thuật toán `backend/security.py:verify_password` sử dụng `pwdlib` với cấu hình chuẩn Argon2id hoạt động chính xác 100% khi giải mã các hash này.

### 2.2. Nguyên nhân gốc rễ 1 — Xung đột danh tính giữa Email và Tên người dùng (Display Name)
- **Hành vi người dùng:** Người dùng thông thường và quản trị viên khi đăng nhập thường nhập Mật danh / Tên người dùng (ví dụ: `Keller`, `Test User`, `Hero`) vào ô đầu tiên của form đăng nhập.
- **Hạn chế Backend cũ:**
  - Pydantic Schema cũ tại `backend/schemas.py`:
    ```python
    class LoginRequest(BaseModel):
        email: EmailStr
        password: str = Field(min_length=1, max_length=128)
    ```
    Trường `email` bị ép kiểu `EmailStr`. Khi người dùng nhập tên người dùng không có ký tự `@`, Pydantic lập tức từ chối và trả về HTTP `422 Unprocessable Content`.
  - Endpoint `POST /auth/login` tại `backend/app.py`:
    ```python
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    ```
    Backend chỉ tìm kiếm duy nhất theo cột `User.email`. Ngay cả khi người dùng không bị 422, nếu họ nhập tên người dùng (ví dụ: `Test User`), câu truy vấn trả về `None`, dẫn đến lỗi HTTP `401 Unauthorized`.
- **Nhãn hiển thị gây hiểu lầm:** Trên giao diện Pygame, trường đăng nhập ghi nhãn `EMAIL CÔNG TY (ten@nexatech.vn)`, nhưng tài khoản thực tế của người dùng có thể là email cá nhân (`anonymous@gmail.com`) hoặc họ chỉ ghi nhớ mật danh (`Keller`).

---

## 3. NGUYÊN NHÂN GỐC RỄ: LỖI ĐĂNG KÝ TÀI KHOẢN MỚI

### 3.1. Nguyên nhân gốc rễ 2 — Lỗi cộng dồn chuỗi (String Concatenation) trong State Machine của Pygame
- Trong `game/main.py`:
  - Từ điển `self.user_fields = {"email": "", "password": "", "display_name": ""}` được dùng chung cho cả màn hình Đăng nhập và Đăng ký.
  - Khi người dùng chuyển đổi giữa chế độ Đăng nhập và Đăng ký qua nút `TẠO TÀI KHOẢN MỚI`:
    ```python
    self.add_button(..., lambda: setattr(self, "register_mode", not self.register_mode), size=12)
    ```
    Hệ thống **không hề xóa dữ liệu cũ** trong `self.user_fields`.
  - Sự kiện nhập liệu `pygame.TEXTINPUT`:
    ```python
    elif event.type == pygame.TEXTINPUT and self.scene == "login" and self.active_field:
        self.user_fields[self.active_field] += event.text
    ```
    Cơ chế này chỉ thực hiện **cộng dồn ký tự** (`+=`) chứ không ghi đè. Khi người dùng đã thử gõ email ở form đăng nhập (ví dụ: `anonymous@gmail.com`), sau đó chuyển sang form đăng ký và gõ email mới (`user123@nexatech.vn`), chuỗi thực tế gửi lên Backend trở thành:
    `anonymous@gmail.comuser123@nexatech.vn`!
  - Mật khẩu cũng bị cộng dồn tương tự (`WrongPassword123StrongPass1234!`).
  - Hậu quả: Backend nhận chuỗi email sai cấu trúc và trả về lỗi `422 Unprocessable Content`.

### 3.2. Nguyên nhân gốc rễ 3 — Lỗi điều hướng bàn phím (Tab & Enter) trong Form Đăng ký
- Khi ở chế độ Đăng ký (`self.register_mode = True`), màn hình có 3 trường: `display_name`, `email`, `password`.
- Tuy nhiên trong `handle_key()`:
  ```python
  elif event.key == pygame.K_RETURN:
      if self.active_field == "email":
          self.active_field = "password"
      else:
          self.run_async(self.authenticate())
  ```
  Khi người dùng đang nhập `display_name` và nhấn `Enter` (với kỳ vọng chuyển sang ô `email`), hệ thống rơi vào nhánh `else` và **lập tức kích hoạt lệnh gửi API `authenticate()`** khi `email` và `password` còn đang trống!
- Tương tự với phím `Tab`:
  `self.active_field = "password" if self.active_field != "password" else ("display_name" if self.register_mode else "email")`
  Người dùng nhấn `Tab` từ `display_name` sẽ nhảy thẳng sang `password`, **bỏ qua hoàn toàn trường `email`**.

### 3.3. Nguyên nhân gốc rễ 4 — Thiếu Bộ Xử lý Ngoại lệ Định dạng Lỗi (FastAPI RequestValidationError)
- Khi Backend gặp lỗi xác thực 422 (ví dụ mật khẩu < 12 ký tự hoặc email sai cú pháp), FastAPI mặc định trả về cấu trúc mảng JSON kỹ thuật:
  ```json
  {"detail": [{"loc": ["body", "password"], "msg": "String should have at least 12 characters", "type": "string_too_short"}]}
  ```
- Phía game client:
  `data.get("detail", "Yêu cầu thất bại")` nhận về một `list` các dict Python. Khi gán `self.notice = str(error)`, thông báo hiển thị lên canvas bị biến thành chuỗi code dài dòng:
  `[{'type': 'value_error', 'loc': ['body', 'password'], 'msg': 'String should have at least 12 char...`
  Đồng thời, hàm `draw_notice()` giới hạn độ dài `notice[:94]`, khiến thông báo lỗi bị cắt ngắn cụt lủn, làm người chơi hoang mang và không thể biết cần nhập tối thiểu 12 ký tự mật khẩu.

### 3.4. Nguyên nhân gốc rễ 5 — Thiếu Validation phía Client trước khi gửi Request
- Frontend không kiểm tra độ dài mật khẩu $\ge 12$ ký tự hay định dạng email trước khi gửi. Người chơi nhập mật khẩu 6 hay 8 ký tự theo thói quen đều bị Backend từ chối kèm mã 422 khó hiểu.

---

## 4. TỔNG HỢP NGUYÊN NHÂN GỐC RỄ

| Phân hệ | Vấn đề phát hiện | Hậu quả trực tiếp |
| :--- | :--- | :--- |
| **Backend Schema** | `LoginRequest` ràng buộc cứng `EmailStr` thay vì chấp nhận cả username | Người dùng đăng nhập bằng tên người dùng bị chặn ngay bởi lỗi 422 |
| **Backend Query** | `login` chỉ truy vấn `User.email` | Không tìm thấy tài khoản khi người dùng nhập mật danh / tên hiển thị |
| **Backend Validation** | Thiếu Exception Handler định dạng lỗi tiếng Việt cho `RequestValidationError` | Lỗi 422 hiển thị dạng mảng JSON thô của Pydantic, bị cắt cụt ở 94 ký tự |
| **Frontend UI State** | Không dọn dẹp `self.user_fields` khi đổi qua lại giữa Đăng nhập và Đăng ký | Email và mật khẩu bị cộng dồn chuỗi bất thường |
| **Frontend Event** | Phím Enter trên ô `display_name` kích hoạt submit ngay lập tức; Tab bỏ qua ô `email` | Form gửi dữ liệu rỗng lên server; người dùng không gõ được email |
| **Frontend UX** | Thiếu nút xóa trắng nhanh trường nhập liệu (clear button) | Người chơi phải backspace thủ công từng ký tự khi muốn sửa lỗi |

Toàn bộ các nguyên nhân trên đã được kiểm chứng độc lập thông qua log truy vấn và ảnh chụp màn hình debug runtime. Phương án khắc phục chi tiết được trình bày trong [reports/AUTH_FIX_REPORT.md](file:///c:/Project/Python_game/reports/AUTH_FIX_REPORT.md).
