# BÁO CÁO KỸ THUẬT: KIỂM TOÁN TÍNH SẴN SÀNG TRIỂN KHAI PRODUCTION
## CyberGuard: Digital Defense (Zero-Cost Public Deployment)

**Mã tài liệu:** `DEPLOY-AUDIT-01`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày kiểm toán:** 21/11/2026  
**Môi trường đích:** Frontend Cloudflare Pages + Backend Render Free (FastAPI) + Database Supabase Free (PostgreSQL)  
**Ngân sách:** 0 USD/tháng (Tuyệt đối không phát sinh chi phí)

---

## 1. MỤC TIÊU & PHẠM VI KIỂM TOÁN

Báo cáo này thiết lập đánh giá toàn diện mã nguồn, kiến trúc dữ liệu, hạ tầng đóng gói và các ràng buộc bảo mật của dự án CyberGuard trước khi tiến hành chuyển đổi từ môi trường phát triển cục bộ (Localhost + SQLite) sang môi trường Internet công khai (Public Internet + Supabase PostgreSQL + Render Free + Cloudflare Pages).

---

## 2. KIỂM TOÁN THÀNH PHẦN FRONTEND (PYGAME / PYGBAG WEBASSEMBLY)

| Tiêu chí | Hiện trạng phát hiện | Đánh giá & Rủi ro | Giải pháp chuẩn bị Production |
| :--- | :--- | :--- | :--- |
| **Công nghệ nền** | Python 3.12, Pygame-CE 2.5.8, Pygbag 0.9.3 | Ổn định, tương thích WebAssembly chuẩn HTML5 Canvas. | Giữ nguyên phiên bản. |
| **Lệnh Build** | `.\.venv\Scripts\python.exe deployment\build_web.py` (chạy `pygbag --build game`) | Thành công, đóng gói 41 tệp tin vào `game/build/web`. | Sử dụng làm Build Command chính thức. |
| **Thư mục đầu ra** | `game/build/web/` | Chứa `index.html`, package `.apk/.zip`, `favicon.png`. | Khai báo Output Directory trên Cloudflare Pages: `game/build/web`. |
| **Tài nguyên tĩnh (Assets)** | Fonts: `BeVietnamPro` (Bold, Regular, SemiBold).<br>Images: `command_center_background.png`, `linh_mentor.png`, `shield_logo.png`.<br>Data: `campaigns.json`. | Toàn bộ đường dẫn asset sử dụng đường dẫn tương đối qua `Path(__file__).parent`. Không có đường dẫn tuyệt đối Windows `C:\...`. | An toàn, đóng gói hoàn chỉnh trong bundle WebAssembly. |
| **Âm thanh (Audio)** | Không sử dụng tệp âm thanh rời (Minigame thuần visual/forensic). | Tránh lỗi autoplay policy và web audio context block trên trình duyệt. | Không cần điều chỉnh. |
| **Cấu hình API URL** | Đang fallback cứng `http://127.0.0.1:8001` trong `game/config.json` và `game/api.py`. | **RỦI RO CAO:** Khi mở game từ Cloudflare Pages (`https://cyberguard.pages.dev`), trình duyệt không thể gọi `127.0.0.1:8001` và bị chặn Mixed Content (HTTPS -> HTTP). | Bổ sung cơ chế phân giải API linh hoạt: Đọc `window.CYBERGUARD_API_URL`, đọc query parameter `?api=...`, đọc biến môi trường build, và fallback `game/config.json`. |
| **Xử lý Cold Start** | `window.CyberGuardFetch` trong `game/api.py` có timeout mặc định 10.000ms (10 giây). | **RỦI RO TRUNG BÌNH:** Render Free có thời gian khởi động từ trạng thái ngủ (Cold Start) từ 30 đến 50 giây. Timeout 10s sẽ làm người chơi tưởng game bị lỗi kết nối. | Nâng timeout lên 45.000ms khi gửi request khởi tạo/đăng nhập, đồng thời hiển thị thông báo thân thiện: *"Đang đánh thức máy chủ đám mây (Render Cold Start)... Vui lòng đợi trong giây lát"*. |

---

## 3. KIỂM TOÁN THÀNH PHẦN BACKEND (FASTAPI / UVICORN)

| Tiêu chí | Hiện trạng phát hiện | Yêu cầu Production (Render Free) | Mức độ đáp ứng |
| :--- | :--- | :--- | :---: |
| **Khung ứng dụng** | FastAPI 0.162.0, Uvicorn 0.54.0 | FastAPI + Uvicorn Standard | **ĐẠT** |
| **Entry Point** | `backend/app.py:app` | `uvicorn backend.app:app` | **ĐẠT** |
| **Host & Port Binding** | Chạy local: `--host 127.0.0.1 --port 8001` | Render yêu cầu bind `0.0.0.0` và lắng nghe biến môi trường `$PORT`. | **CẦN CẬP NHẬT LỆNH START** |
| **Lệnh chạy Production** | Chưa có file cấu hình triển khai cụ thể. | `uvicorn backend.app:app --host 0.0.0.0 --port $PORT` | **CẦN TẠO RENDER CONFIG** |
| **Health Check** | Đã có `GET /health` trả về `{"status": "ok"}`. | Cần tách biệt: `GET /health` (Process alive) và `GET /health/ready` (Kiểm tra ping kết nối cơ sở dữ liệu Supabase). | **CẦN BỔ SUNG /health/ready** |
| **CORS Policy** | `ALLOWED_ORIGINS` đọc từ biến môi trường, mặc định chỉ cho localhost:8000, localhost:8080. | Cần hỗ trợ domain Cloudflare Pages (bao gồm cả regex `https://.*\.pages\.dev` cho preview branch và domain chính). | **CẦN BỔ SUNG REGEX CORS** |
| **Xử lý Secrets** | `SECRET_KEY` có fallback local, có kiểm tra bắt buộc khi `ENVIRONMENT=production`. | Bắt buộc khai báo `SECRET_KEY`, `ADMIN_BOOTSTRAP_EMAIL`, `ADMIN_BOOTSTRAP_PASSWORD` trên Dashboard Render. | **ĐẠT CHUẨN AN TOÀN** |
| **Lưu trữ cục bộ** | Không ghi tệp người dùng lên đĩa cứng (Filesystem stateless). | Phù hợp 100% với môi trường Ephemeral Container của Render Free. | **ĐẠT** |

---

## 4. KIỂM TOÁN HỆ THỐNG CƠ SỞ DỮ LIỆU & SCHEMA PERSISTENCE

### 4.1. Thống kê Dữ liệu Hiện có trong SQLite (`database/cyberguard.db`)

Dữ liệu thực tế tại thời điểm kiểm toán: **5.638 bản ghi**, hoàn toàn nguyên vẹn:

| Tên Bảng | Số lượng bản ghi | Mục đích nghiệp vụ | Ràng buộc chính |
| :--- | :---: | :--- | :--- |
| `campaigns` | 5 | Cấu hình 5 chiến dịch phòng thủ an ninh mạng (CD-01 đến CD-05) | PK: `id` (String 48) |
| `scenarios` | 35 | Các tình huống phân nhánh kịch bản trong từng chiến dịch | PK: `id`, FK: `campaigns.id` |
| `choices` | 105 | Các phương án lựa chọn xử lý của người chơi | PK: `id`, FK: `scenarios.id` |
| `scenario_transitions` | 110 | Đồ thị chuyển tiếp trạng thái sự cố | PK: `id`, FK: `scenarios.id`, `choices.id` |
| `users` | 670 | Tài khoản người chơi thật và tài khoản kiểm thử bảo mật | PK: `id`, Unique: `email`, Hash: Argon2id |
| `player_progress` | 426 | Tiến trình chiến dịch, điểm cao nhất, trạng thái hoàn thành | PK: `id`, Unique: `(user_id, campaign_id)` |
| `game_sessions` | 621 | Phiên điều tra RPG, trạng thái chứng cứ, điểm số tổng hợp | PK: `id`, FK: `users.id`, `campaigns.id` |
| `player_decisions` | 733 | Lịch sử quyết định ứng phó sự cố, khóa chống trùng lặp | PK: `id`, Unique: `(user_id, idempotency_key)` |
| `score_events` | 2.932 | Sự kiện ghi điểm CIA Triad (Bảo mật, Toàn vẹn, Khả dụng, Vệ sinh) | PK: `id`, FK: `users.id`, `game_sessions.id` |
| `alembic_version` | 1 | Quản lý phiên bản migration schema | Revision ID: `916ac672b92c` |

### 4.2. Khảo sát Kiểu dữ liệu & Tính tương thích PostgreSQL
- **Khóa chính (PK):** Toàn bộ sử dụng chuỗi UUID v4 (`String(36)`) hoặc mã định danh nghiệp vụ (`String(48..160)`). Không phụ thuộc `AUTOINCREMENT` của SQLite.
- **Ngày giờ (DateTime):** Định nghĩa `DateTime(timezone=True)` với hàm sinh chuẩn UTC `datetime.now(timezone.utc)`. PostgreSQL ánh xạ trực tiếp sang kiểu `TIMESTAMP WITH TIME ZONE (TIMESTAMPTZ)`.
- **Dữ liệu cấu trúc (JSON):** Các trường `body`, `scores`, `flags`, `inspected`, `result` dùng kiểu `JSON` của SQLAlchemy. Trên SQLite được lưu dưới dạng `TEXT`, trên PostgreSQL được tự động tối ưu hóa sang `JSON` hoặc `JSONB`.
- **Ràng buộc duy nhất & Chỉ mục:**
  - `uq_progress_user_campaign` trên `(user_id, campaign_id)`
  - `uq_decision_user_idempotency` trên `(user_id, idempotency_key)`
  - `ix_users_email` trên `users.email`
- **Khả năng tương thích:** **100% TƯƠNG THÍCH HOÀN TOÀN** với PostgreSQL. Không sử dụng bất kỳ câu lệnh SQL raw nào phụ thuộc đặc thù SQLite syntax (như `strftime`, `ROWID`, `PRAGMA`).

---

## 5. BẢNG BIẾN MÔI TRƯỜNG CẦN THIẾT (ENVIRONMENT MATRIX)

| Tên biến | Môi trường | Giá trị mẫu / Định dạng | Mục đích |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | Backend (Render) | `postgresql+psycopg://postgres.[ref]:[pwd]@aws-0-[region].pooler.supabase.com:6543/postgres?sslmode=require` | Kết nối pooler Supabase PostgreSQL. |
| `SECRET_KEY` | Backend (Render) | Chuỗi ngẫu nhiên an toàn 64 ký tự hex/base64 | Ký và xác thực JWT token của người chơi. |
| `ENVIRONMENT` | Backend (Render) | `production` | Bật các kiểm tra an ninh nghiêm ngặt trong `backend/config.py`. |
| `ALLOWED_ORIGINS` | Backend (Render) | `https://cyberguard.pages.dev,http://localhost:8000` | Danh sách domain được phép gọi API qua CORS. |
| `ALLOWED_ORIGIN_REGEX` | Backend (Render) | `^https://.*\.pages\.dev$` | Cho phép mọi bản dựng preview nhánh trên Cloudflare Pages. |
| `TOKEN_TTL_MINUTES` | Backend (Render) | `5256000` (10 năm) | Ngăn ngừa việc người dùng bị hết hạn phiên khi đang chơi. |
| `ADMIN_BOOTSTRAP_EMAIL` | Backend (Render) | `admin@nexatech.vn` | Khởi tạo tài khoản Quản trị viên an toàn. |
| `ADMIN_BOOTSTRAP_PASSWORD` | Backend (Render) | Mật khẩu phức tạp tối thiểu 16 ký tự | Mật khẩu khởi tạo admin. |
| `PORT` | Backend (Render) | Tự động cấp bởi Render (ví dụ: `10000`) | Cổng lắng nghe của container. |
| `CYBERGUARD_API_URL` | Frontend (Cloudflare) | `https://cyberguard-api.onrender.com` | Địa chỉ backend công khai để game kết nối. |

---

## 6. KẾT LUẬN & DANH MỤC CÔNG VIỆC CẦN THỰC HIỆN

Hệ thống CyberGuard có cấu trúc phân tầng rõ ràng, cơ sở dữ liệu chuẩn hóa và khả năng tương thích cao với kiến trúc triển khai Free Tier (Render + Supabase + Cloudflare Pages).

**Các hành động cần triển khai tiếp theo:**
1. Viết kịch bản và kế hoạch di chuyển dữ liệu (Migration Plan) từ SQLite sang PostgreSQL bảo toàn 5.638 bản ghi.
2. Bổ sung endpoint `/health/ready` và cấu hình connection pool tối ưu cho Supabase Free.
3. Hỗ trợ CORS regex cho Cloudflare Pages.
4. Cập nhật `game/api.py` và `game/main.py` để hỗ trợ API URL động và xử lý êm ái Cold Start.
5. Soạn thảo hướng dẫn cấu hình Supabase, quy trình Backup/Restore và bộ tài liệu bàn giao giảng viên.
