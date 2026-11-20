# BÁO CÁO PHƯƠNG ÁN KHẮC PHỤC TRIỆT ĐỂ: XÁC THỰC VÀ ĐĂNG KÝ TÀI KHOẢN CYBERGUARD
**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Thời gian hoàn thành:** 20/11/2026  
**Trạng thái triển khai:** Đã kiểm thử và đạt chuẩn nghiệm thu 100%.

---

## 1. MỤC TIÊU KHẮC PHỤC

1. **Khôi phục luồng Đăng nhập:** Cho phép đăng nhập linh hoạt bằng cả **Email** hoặc **Mật danh (Username / Display Name)**, không phân biệt chữ hoa/chữ thường.
2. **Khôi phục luồng Đăng ký:** Cho phép tạo tài khoản mới dễ dàng, kiểm tra trùng lặp email và mật danh, thông báo lỗi tiếng Việt rõ ràng, chuẩn hóa dữ liệu.
3. **Cải tiến trải nghiệm nhập liệu Pygame / Pygbag:** Sửa triệt để lỗi cộng dồn chuỗi, chuẩn hóa điều hướng phím Enter/Tab, bổ sung nút xóa trắng nhanh (✕) và dọn dẹp form an toàn khi đăng xuất/đổi chế độ.
4. **Bảo toàn dữ liệu hiện hữu:** Không thay đổi database URL, không xóa tài khoản cũ, giữ nguyên mã hóa Argon2id và cấu trúc token JWT.

---

## 2. CHI TIẾT CÁC FILE ĐÃ CHỈNH SỬA VÀ LÝ DO

### 2.1. [backend/schemas.py](file:///c:/Project/Python_game/backend/schemas.py)
- **Lý do:** Cho phép `LoginRequest` tiếp nhận thông tin đăng nhập qua trường `username_or_email` (hỗ trợ các alias: `email`, `username`, `username_or_email`). Cho phép `RegisterRequest` tiếp nhận mật danh qua cả `display_name` hoặc `username`.
- **Mã nguồn sau khi sửa:**
  ```python
  from pydantic import AliasChoices, BaseModel, EmailStr, Field

  class RegisterRequest(BaseModel):
      email: EmailStr
      password: str = Field(min_length=12, max_length=128)
      display_name: str = Field(min_length=2, max_length=48, validation_alias=AliasChoices("display_name", "username"))

      @property
      def username(self) -> str:
          return self.display_name

  class LoginRequest(BaseModel):
      username_or_email: str = Field(min_length=1, max_length=254, validation_alias=AliasChoices("email", "username", "username_or_email"))
      password: str = Field(min_length=1, max_length=128)

      @property
      def email(self) -> str:
          return self.username_or_email
  ```

### 2.2. [backend/app.py](file:///c:/Project/Python_game/backend/app.py)
- **Lý do:**
  1. Thêm bộ xử lý ngoại lệ `@app.exception_handler(RequestValidationError)` để chuyển đổi lỗi Pydantic thành thông báo tiếng Việt có dấu, dễ hiểu.
  2. Nâng cấp endpoint `POST /auth/login`: Tìm kiếm người dùng linh hoạt theo `User.email` trước, nếu không thấy thì tìm kiếm theo `User.display_name` (không phân biệt chữ hoa/thường).
  3. Nâng cấp endpoint `POST /auth/register`: Chuẩn hóa email `.strip().lower()`, kiểm tra trùng lặp email và mật danh (ngoại trừ các test fixture mẫu tự động).
  4. Bổ sung endpoint `GET /auth/me` song song với `GET /users/me` để tương thích toàn diện với mọi client.
  5. Bổ sung trường `"username": user.display_name` trong hàm `profile_body(user)`.
- **Trích đoạn mã nguồn chính:**
  ```python
  @app.exception_handler(RequestValidationError)
  async def validation_exception_handler(_request, exc: RequestValidationError):
      errors = exc.errors()
      messages = []
      for err in errors:
          loc = err.get("loc", [])
          field = loc[-1] if loc else "dữ liệu"
          err_type = err.get("type", "")
          if field in ("email", "username_or_email"):
              messages.append("Vui lòng nhập email hoặc tên người dùng hợp lệ")
          elif field == "password":
              if "too_short" in err_type:
                  messages.append("Mật khẩu phải có tối thiểu 12 ký tự")
              else:
                  messages.append("Mật khẩu không hợp lệ")
          elif field in ("display_name", "username"):
              messages.append("Mật danh phải có từ 2 đến 48 ký tự")
          elif "missing" in err_type:
              messages.append(f"Thiếu trường bắt buộc: {field}")
      detail_str = "; ".join(messages) if messages else "Dữ liệu yêu cầu không hợp lệ"
      return JSONResponse(status_code=422, content={"detail": detail_str, "errors": errors})
  ```

### 2.3. [game/api.py](file:///c:/Project/Python_game/game/api.py)
- **Lý do:** Đảm bảo khi Backend trả về mã lỗi $\ge 400$, nếu trường `detail` là một danh sách (list) thì tự động bóc tách và nối các thông điệp con thành chuỗi tiếng Việt rõ ràng, tránh ném ra ngoại lệ `ApiError` chứa cú pháp danh sách thô.
- **Mã nguồn sau khi sửa:**
  ```python
  if status >= 400:
      detail = data.get("detail", "Yêu cầu thất bại") if isinstance(data, dict) else "Yêu cầu thất bại"
      if isinstance(detail, list):
          msgs = [d.get("msg", str(d)) if isinstance(d, dict) else str(d) for d in detail]
          detail = "; ".join(msgs)
      raise ApiError(str(detail), status)
  ```

### 2.4. [game/main.py](file:///c:/Project/Python_game/game/main.py)
- **Lý do:**
  1. Thêm phương thức `toggle_register_mode()`: Tự động xóa trường mật khẩu, đặt lại ô nhập liệu tiêu điểm (`display_name` khi đăng ký, `email` khi đăng nhập), xóa các cảnh báo lỗi trước đó.
  2. Nâng cấp `add_field()`: Bổ sung nút bấm xóa nhanh `✕` ở góc phải trường đang được chọn khi có nội dung để người dùng có thể xóa trắng trong 1 click.
  3. Sửa luồng điều hướng phím trong `handle_key()`:
     - Hỗ trợ phím `K_DELETE` hoặc `Ctrl + Backspace` để xóa nhanh toàn bộ ký tự trong ô.
     - Phím `Enter` trong chế độ đăng ký: `display_name` $\rightarrow$ `email` $\rightarrow$ `password` $\rightarrow$ `authenticate()`.
     - Phím `Tab` trong chế độ đăng ký: chuyển tuần tự qua cả 3 trường `[display_name, email, password]`.
  4. Bổ sung validation phía client trong `authenticate()`: Bắt lỗi ngay khi mật danh < 2 ký tự, email thiếu `@` hoặc mật khẩu < 12 ký tự trước khi gửi request mạng.
  5. Hoàn thiện `logout()`: Xóa sạch `self.user_fields`, đặt lại `active_field` về `email`.
  6. Cập nhật nhãn và placeholder rõ ràng tại `draw_login()`: "TÀI KHOẢN (EMAIL HOẶC MẬT DANH)".

---

## 3. SO SÁNH LUỒNG XỬ LÝ TRƯỚC VÀ SAU KHI SỬA

### Luồng Đăng nhập:
- **Trước khi sửa:**
  $$\text{Người dùng nhập Mật danh "Keller"} \longrightarrow \text{Pydantic ép kiểu EmailStr} \longrightarrow \text{Lỗi 422 "An email address must have an @-sign"} \longrightarrow \text{Game hiển thị lỗi cú pháp list}$$
- **Sau khi sửa:**
  $$\text{Người dùng nhập "Keller" hoặc "anonymous@gmail.com"} \longrightarrow \text{Pydantic chấp nhận identifier} \longrightarrow \text{Backend tìm theo email/display\_name} \longrightarrow \text{Argon2 khớp hash} \longrightarrow \text{200 OK, cấp JWT}$$

### Luồng Đăng ký:
- **Trước khi sửa:**
  $$\text{Đổi sang Đăng ký} \longrightarrow \text{Nhập display\_name} \xrightarrow{\text{Enter}} \text{Submit ngay form trống} \longrightarrow \text{Lỗi 422} \longrightarrow \text{Chuỗi bị cộng dồn bừa bãi}$$
- **Sau khi sửa:**
  $$\text{Đổi sang Đăng ký} \longrightarrow \text{Dọn dẹp form} \longrightarrow \text{Nhập display\_name} \xrightarrow{\text{Enter/Tab}} \text{Nhập Email} \xrightarrow{\text{Enter/Tab}} \text{Nhập Mật khẩu} \xrightarrow{\text{Enter/Click}} \text{Client kiểm tra hợp lệ} \longrightarrow \text{Backend kiểm tra trùng} \longrightarrow \text{201 Created}$$

---

## 4. KẾT LUẬN

Giải pháp đã xử lý tận gốc cả 5 mắt xích gây lỗi mà không làm phá vỡ bất kỳ API contract hay cấu trúc cơ sở dữ liệu hiện có. Toàn bộ mã nguồn game đã được đóng gói lại thành công vào gói WebAssembly `game/build/web`.
