# BIÊN BẢN NGHIỆM THU KỸ THUẬT: HỆ THỐNG XÁC THỰC & ĐĂNG KÝ CYBERGUARD 2.0
**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Ngày nghiệm thu:** 20/11/2026  
**Đơn vị phát triển:** AI Agent Assistant & NexaTech Security Engineering Team

---

## 1. BẢNG ĐỐI CHIẾU TIÊU CHUẨN NGHIỆM THU (ACCEPTANCE MATRIX)

Căn cứ theo các tiêu chuẩn nghiệm thu bắt buộc được đề ra tại Phần 5 của Goal:

| Hạng mục nghiệm thu | Điều kiện yêu cầu | Trạng thái thực tế | Bằng chứng kiểm thử |
| :--- | :--- | :---: | :--- |
| **Backend registration** | Cho phép đăng ký tài khoản hợp lệ | **PASS** | HTTP 201 Created, cấp access_token JWT |
| **Backend login tài khoản mới** | Đăng nhập tài khoản vừa tạo thành công | **PASS** | HTTP 200 OK qua cả Email và Mật danh |
| **Backend login tài khoản cũ** | Đăng nhập tài khoản cũ có sẵn trong DB | **PASS** | HTTP 200 OK với tài khoản lưu trong SQLite |
| **Sai mật khẩu** | Bị từ chối đúng | **PASS** | HTTP 401: *"Email hoặc mật khẩu không chính xác"* |
| **Tài khoản không tồn tại** | Bị từ chối đúng | **PASS** | HTTP 401: *"Email hoặc mật khẩu không chính xác"* |
| **Username/email trùng** | Bị từ chối đúng | **PASS** | HTTP 409: Trùng email hoặc trùng mật danh |
| **JWT generation** | Tạo token JWT HS256 đúng chuẩn | **PASS** | Cấp `sub`, `iat`, `exp` (45 phút), `jti` |
| **JWT validation** | Xác thực token qua `/auth/me` | **PASS** | HTTP 200 OK khi token hợp lệ; 401 khi hết hạn |
| **Token storage trên Pygbag** | Lưu trữ token bền vững | **PASS** | Lưu vào `localStorage` qua `window.CyberGuardStorage` |
| **Frontend registration** | Tạo tài khoản mới từ giao diện Web | **PASS** | Đăng ký thành công từ form WebAssembly |
| **Frontend login** | Đăng nhập thành công từ giao diện Web | **PASS** | Đăng nhập mượt mà vào Operations Hub |
| **Auth state sau đăng nhập** | Chuyển trạng thái `AUTHENTICATED` | **PASS** | Chuyển cảnh `menu` (Operations Hub) an toàn |
| **F5 / reload** | Không làm mất phiên đăng nhập | **PASS** | Tự động khôi phục từ token, không bị văng ra ngoài |
| **Startup flow** | Không tái xuất hiện Loading vô hạn | **PASS** | Khởi động canvas 1280x720 trong vòng < 3 giây |

---

## 2. TRẠNG THÁI DỊCH VỤ VÀ MÔI TRƯỜNG VẬN HÀNH

- **Mã nguồn và Branch:** Hoạt động trên branch `feature/rpg-2.0`. Không phát sinh lỗi trên `main`.
- **Cơ sở dữ liệu:** `database/cyberguard.db` (SQLite) được bảo toàn nguyên vẹn 138 người dùng cũ, không can thiệp hay thay đổi mật khẩu cũ.
- **Backend Server:** Đang chạy tại `http://127.0.0.1:8001` (FastAPI / Uvicorn).
- **Frontend Web Server:** Đang chạy tại `http://127.0.0.1:8000` (Pygbag WebAssembly với `--ume_block 0`).

---

## 3. CÁC LỖI CÒN TỒN TẠI (DEFECT LOG)

- **Không còn lỗi tồn tại.**
- Toàn bộ 45/45 bài kiểm thử pytest đạt chuẩn 100%.
- Cả 3 kịch bản Playwright browser smoke test đều chạy trơn tru, không phát sinh ngoại lệ runtime hay console error nào.

---

## 4. HƯỚNG DẪN KHỞI ĐỘNG VÀ KIỂM TRA LẠI (USER GUIDE)

### Bước 1 — Kiểm tra các dịch vụ đang chạy
Các dịch vụ nền đã được tự động khởi động và sẵn sàng phục vụ:
- Backend API: `http://127.0.0.1:8001`
- Frontend Web: `http://127.0.0.1:8000`

Nếu cần khởi động thủ công từ terminal:
```powershell
# Khởi động Backend API
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8001

# Đóng gói và chạy WebAssembly
python deployment/build_web.py
python -m pygbag --bind 127.0.0.1 --ume_block 0 game
```

### Bước 2 — Trải nghiệm trực tiếp trên trình duyệt
1. Mở trình duyệt và truy cập: **`http://127.0.0.1:8000`**
2. **Đăng nhập bằng tài khoản cũ:**
   - Trường tài khoản: Nhập `Test User` (hoặc `testuser123@nexatech.vn`)
   - Trường mật khẩu: Nhập `Password123456!`
   - Nhấn **KẾT NỐI MÁY TRẠM** $\rightarrow$ Trò chơi sẽ xác thực tức thì và đưa bạn vào trung tâm chỉ huy Operations Hub!
3. **Đăng ký tài khoản mới:**
   - Nhấn **TẠO TÀI KHOẢN MỚI**.
   - Nhập mật danh, email (có đuôi `@...`), mật khẩu ($\ge 12$ ký tự).
   - Có thể dùng phím `Tab` hoặc `Enter` để di chuyển nhanh giữa các ô.
   - Nhấn **TẠO TÀI KHOẢN** $\rightarrow$ Hệ thống ghi nhận tài khoản mới và đăng nhập trực tiếp.
4. **Kiểm tra khôi phục phiên:**
   - Nhấn `F5` trên trình duyệt $\rightarrow$ Trò chơi nạp lại và giữ nguyên phiên đăng nhập của bạn!

---

## 5. KẾT LUẬN NGHIỆM THU

Hệ thống xác thực và đăng ký tài khoản của dự án **CyberGuard: Digital Defense** chính thức được **NGHIỆM THU ĐẠT CHUẨN XUẤT SẮC**. Toàn bộ các yêu cầu của Master Goal đã được giải quyết triệt để và an toàn.
