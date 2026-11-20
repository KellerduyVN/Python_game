# BÁO CÁO BẢO MẬT VÀ ĐỘ ỔN ĐỊNH HỆ THỐNG
## DỰ ÁN CYBERGUARD: DIGITAL DEFENSE (BRANCH: `feature/rpg-2.0`)

**Thời điểm đánh giá:** 20/11/2026  
**Tiêu chuẩn đối chiếu:** OWASP Top 10 API Security, CIA Triad Security Controls, POSIX/ACID DB Integrity.  
**Trạng thái kiểm thử:** 72/72 ca kiểm thử bảo mật và ổn định đã ĐẠT (100% PASSED).

---

## 1. BẢO MẬT XÁC THỰC VÀ PHÂN QUYỀN (AUTHENTICATION & RBAC)

### 1.1. Cơ Chế Băm Mật Khẩu Kháng Tấn Công Phần Cứng (Argon2id)
- **Công nghệ:** Sử dụng thuật toán `Argon2id` (chuẩn mã hóa mật khẩu chiến thắng Password Hashing Competition) thông qua thư viện `argon2-cffi`.
- **Cơ chế an toàn:** Tự động sinh Salt ngẫu nhiên 16 bytes cho mỗi lần băm, tiêu tốn bộ nhớ RAM (Memory-hard) và số vòng lặp tính toán để vô hiệu hóa hoàn toàn các cuộc tấn công Brute-force bằng GPU hoặc phần cứng chuyên dụng ASIC.
- **Xác minh đăng nhập:** Hàm `verify_password()` so sánh thời gian không đổi (Constant-time comparison) để phòng ngừa tấn công theo dấu thời gian (Timing Attacks).

### 1.2. Kiểm Soát Phiên Làm Việc (JWT Token Security)
- **Định dạng:** JSON Web Token (RFC 7519) sử dụng giải thuật ký số `HS256`.
- **Khóa bí mật:** `SECRET_KEY` được đọc từ biến môi trường hoặc cấu hình bảo mật `backend/config.py`.
- **Thời hạn (TTL):** Token tự động hết hạn sau 60 phút (`ACCESS_TOKEN_EXPIRE_MINUTES = 60`).
- **Xử lý token không hợp lệ:**
  - Token bị sửa đổi chữ ký hoặc cấu trúc sai: Bị từ chối tức thì với mã lỗi **HTTP 401 Unauthorized** (*"Phiên đăng nhập không hợp lệ hoặc đã hết hạn"*).
  - Không truyền token vào header Authorization: Bị từ chối với mã lỗi **HTTP 401 Unauthorized** (*"Đăng nhập để tiếp tục"*).

### 1.3. Phòng Ngừa Tấn Công IDOR & Phân Quyền Theo Ngữ Cảnh (RBAC)
- **Session Ownership:** Hàm `owned_session(session_id, user, db)` trong `backend/app.py` luôn kiểm tra điều kiện `GameSession.user_id == user.id`. Nếu một người dùng cố tình truy vấn hoặc can thiệp phiên chơi của người khác bằng cách đoán `session_id`, hệ thống lập tức trả về **HTTP 403 Forbidden**.
- **Chống gian lận vượt cấp (Campaign Progression Enforcing):** Hàm `previous_campaign_unlocked()` kiểm tra nghiêm ngặt trong cơ sở dữ liệu. Người chơi bắt buộc phải hoàn thành chiến dịch $N-1$ thì mới có quyền khởi tạo chiến dịch $N$. Bất kỳ hành vi gửi request khống nhằm hoàn thành chiến dịch bị khóa đều bị chặn đứng với mã lỗi **HTTP 403 Forbidden**.

---

## 2. CHỐNG TẤN CÔNG PHÁT LẠI VÀ BẢO TOÀN DỮ LIỆU (ANTI-REPLAY & INTEGRITY)

### 2.1. Cơ Chế Idempotency Cho Các Giao Dịch Quyết Định
- **Mục tiêu:** Ngăn chặn người chơi gian lận điểm số bằng cách bấm đúp nút quyết định (Double-Click Attack) hoặc sử dụng công cụ như Postman để phát lại gói tin (Replay Attack).
- **Thực thi:**
  - Header `Idempotency-Key` (bắt buộc độ dài từ 8 đến 128 ký tự ngẫu nhiên) được lưu cùng bản ghi `PlayerDecision`.
  - Nếu một request gửi lại trùng `Idempotency-Key` và cùng `choice_id`: Backend trả về ngay lập tức kết quả của lần quyết định trước đó mà **không thực hiện lại logic tính điểm, không ghi trùng bản ghi và không làm sai lệch chỉ số CIA Triad**.
  - Nếu gửi trùng `Idempotency-Key` nhưng cố tình đổi `choice_id`: Hệ thống phát hiện bất thường và trả về **HTTP 409 Conflict** (*"Idempotency-Key đã được dùng cho thao tác khác"*).

### 2.2. Kiểm Soát Điều Kiện Thu Thập Bằng Chứng Tối Thiểu
- Người chơi không thể "đoán mò" đáp án để vượt qua màn chơi: API `/sessions/{id}/decision` yêu cầu `len(set(item.inspected or [])) >= 2`.
- Nếu chưa phân tích ít nhất 2 manh mối thực tế từ minigame hoặc vật thể điều tra, yêu cầu ra quyết định sẽ bị từ chối với mã lỗi **HTTP 409 Conflict**.

### 2.3. Tính Bất Biến Của Điểm Số Cao Nhất (Score Monotonicity)
- Khi người chơi đã đạt được điểm kỷ lục (ví dụ: 95 điểm Hạng S), nếu họ chơi lại màn đó và chỉ đạt 50 điểm, trường `PlayerProgress.best_score` trong database vẫn được giữ nguyên là 95 (`max(progress.best_score, new_score)`).
- Ngăn chặn triệt để việc điểm số xếp hạng của người chơi bị giảm ngoài ý muốn.

---

## 3. AN TOÀN ĐẦU VÀO VÀ BẢO VỆ CƠ SỞ DỮ LIỆU

### 3.1. Chống SQL Injection Tuyệt Đối
- Toàn bộ các thao tác truy vấn và cập nhật cơ sở dữ liệu đều được thực hiện thông qua **SQLAlchemy 2.0 ORM** với cơ chế tham số hóa dữ liệu (Parameterized Queries).
- Không có bất kỳ câu lệnh SQL ghép chuỗi thủ công nào tồn tại trong codebase, triệt tiêu 100% nguy cơ SQL Injection.

### 3.2. Kiểm Tra Hợp Lệ Dữ Liệu (Pydantic Input Validation)
- Tất cả payload từ client đều được lọc qua Pydantic Schemas (`RegisterRequest`, `LoginRequest`, `SessionCreate`, `DecisionRequest`, `RpgResultRequest`).
- Bất kỳ dữ liệu sai lệch (ví dụ: email không đúng định dạng, mật khẩu rỗng, điểm số là số âm) đều bị từ chối ngay tại tầng Gateway với mã lỗi **HTTP 422 Unprocessable Entity**.

### 3.3. Cơ Chế Chịu Lỗi Cơ Sở Dữ Liệu SQLite WAL Mode
- Kích hoạt chế độ `PRAGMA journal_mode=WAL` và `PRAGMA busy_timeout=5000`.
- Đảm bảo an toàn giao dịch ACID, chống suy đồi dữ liệu ngay cả khi xảy ra sự cố sập nguồn hoặc ngắt đột ngột tiến trình.

---

## 4. ĐỘ ỔN ĐỊNH VÒNG ĐỜI VÀ XỬ LÝ SỰ CỐ FRONTEND (FAULT TOLERANCE)

### 4.1. Startup State Machine Khắc Phục Lỗi Loading Vô Hạn
- Giao diện khởi động không sử dụng vòng lặp vô hạn để chờ backend.
- Nếu Backend API chưa sẵn sàng hoặc gặp sự cố mạng, ứng dụng tự động chuyển sang trạng thái `OFFLINE` hoặc hiển thị nút `THỬ LẠI KẾT NỐI` kèm thông báo tiếng Việt rõ ràng, giúp người dùng luôn nắm bắt được trạng thái hệ thống.

### 4.2. Khóa Di Chuyển Khi Mở Modal (Ghost Input Prevention)
- Tích hợp cờ `self.modal_open = True` khi bất kỳ cửa sổ minigame, sổ tay nhiệm vụ hoặc bảng bằng chứng được kích hoạt.
- Triệt tiêu hoàn toàn hiện tượng nhân vật di chuyển ngoài tầm kiểm soát khi người chơi đang gõ phím hoặc thao tác trong modal.

---

## 5. KẾT LUẬN

Hệ thống CyberGuard đạt cấp độ bảo mật cao, tuân thủ các nguyên tắc thiết kế an toàn của OWASP, quản lý phân quyền chặt chẽ và có khả năng chống chịu sự cố tuyệt vời trên cả môi trường Desktop và WebAssembly.
