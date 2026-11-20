# BÁO CÁO KỸ THUẬT: HƯỚNG DẪN TRIỂN KHAI HỆ THỐNG CÔNG KHAI (ZERO-COST)
## Triển Khai Cloudflare Pages + Render Free + Supabase Free Cho Lớp Học

**Mã tài liệu:** `DEPLOY-PUBLIC-07`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày lập tài liệu:** 21/11/2026  
**Mục tiêu ngân sách:** 0 USD/tháng (Hoàn toàn miễn phí, không phát sinh chi phí)  
**Tình trạng:** Sẵn sàng triển khai khi có thông tin xác nhận từ người dùng.

---

## 1. NGUYÊN TẮC BẢO VỆ CHI PHÍ (ZERO-COST ENFORCEMENT)

| Dịch vụ | Gói sử dụng | Giới hạn miễn phí | Cơ chế kiểm soát chi phí |
| :--- | :--- | :--- | :--- |
| **Cloudflare Pages** | Free Plan | Unlimited bandwidth, 500 builds/tháng | Không yêu cầu nhập thẻ tín dụng, không thể vượt hạn mức tính phí. |
| **Render** | Free Web Service | 750 giờ compute/tháng, 512 MB RAM | Tự động ngủ khi không có truy cập (Spin down), không bao giờ tính phí vượt giờ, không thêm Persistent Disk trả phí. |
| **Supabase** | Free Tier | 500 MB database, 2 projects miễn phí | Không tự động nâng cấp lên Pro, thông báo khi chạm ngưỡng 500MB (Hiện tại DB chỉ chiếm ~4MB / 500MB = 0.8%). |

**Quy tắc:** Nếu bất kỳ nền tảng nào yêu cầu nhập thông tin thẻ thanh toán để tiếp tục, lập tức dừng lại và báo cáo người dùng.

---

## 2. QUY TRÌNH TRIỂN KHAI CHI TIẾT (3 BƯỚC)

```mermaid
sequenceDiagram
    participant Dev as Chủ Dự Án
    participant Supa as Supabase Free
    participant Ren as Render Free
    participant CF as Cloudflare Pages
    participant User as Giảng Viên / Sinh Viên

    Dev->>Supa: 1. Tạo project & Lấy DATABASE_URL (Port 6543)
    Dev->>Supa: 2. Chạy migrate_sqlite_to_postgres.py (Nạp 5.637 records)
    Dev->>Ren: 3. Tạo Web Service (FastAPI) kết nối Supabase
    Ren-->>Dev: Cấp Backend URL (https://cyberguard-api.onrender.com)
    Dev->>CF: 4. Kết nối Git & Deploy frontend (game/build/web)
    CF-->>Dev: Cấp Public Game URL (https://cyberguard.pages.dev)
    User->>CF: 5. Mở Game trên trình duyệt
    CF->>Ren: Gọi API xác thực & lưu tiến trình
    Ren->>Supa: Truy vấn & lưu trữ dữ liệu bền vững
```

---

### BƯỚC 1: THIẾT LẬP SUPABASE POSTGRESQL & DI CHUYỂN DỮ LIỆU
1. Đăng nhập `https://supabase.com/dashboard`, tạo project `cyberguard-db-prod` (Singapore, Free Plan).
2. Lấy chuỗi kết nối **Transaction Pooler** (Cổng 6543):
   `postgresql://postgres.[REF]:[PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres`
3. Tại máy phát triển, chạy lệnh di chuyển dữ liệu:
   ```powershell
   $env:TARGET_DATABASE_URL = "postgresql+psycopg://postgres.[REF]:[PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres?sslmode=require"
   .\.venv\Scripts\python.exe scripts\migrate_sqlite_to_postgres.py
   ```
4. Xác nhận toàn bộ 5.637 bản ghi báo **MATCH [PASS]**.

---

### BƯỚC 2: TRIỂN KHAI FASTAPI BACKEND TRÊN RENDER FREE
1. Đăng nhập `https://dashboard.render.com`.
2. Chọn **"New +"** -> **"Web Service"** -> Kết nối repository GitHub: `KellerduyVN/Python_game`.
3. Điền các thông số cấu hình:
   - **Name:** `cyberguard-api`
   - **Branch:** `feature/rpg-2.0`
   - **Region:** `Singapore (Southeast Asia)`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`
   - **Instance Type:** `Free (0.1 CPU, 512 MB RAM)`
4. Thiết lập **Environment Variables** trên Render Dashboard:
   - `PYTHON_VERSION`: `3.12.10`
   - `ENVIRONMENT`: `production`
   - `DATABASE_URL`: Dán chuỗi kết nối Supabase (chuyển `postgres://` thành `postgresql+psycopg://` nếu cần).
   - `SECRET_KEY`: Chuỗi 64 ký tự ngẫu nhiên bảo mật.
   - `ALLOWED_ORIGINS`: `https://cyberguard.pages.dev,http://localhost:8000`
   - `ALLOWED_ORIGIN_REGEX`: `^https://.*\.pages\.dev$`
   - `TOKEN_TTL_MINUTES`: `5256000`
   - `ADMIN_BOOTSTRAP_EMAIL`: `admin@nexatech.vn`
   - `ADMIN_BOOTSTRAP_PASSWORD`: `[Mật khẩu admin an toàn]`
5. Bấm **"Create Web Service"**. Đợi Render build và triển khai.
6. Khi trạng thái chuyển sang **"Live"**, kiểm tra:
   - `https://cyberguard-api.onrender.com/health` -> Phản hồi `{"status": "ok"}`
   - `https://cyberguard-api.onrender.com/health/ready` -> Phản hồi `{"status": "ready", "database": "connected"}`

---

### BƯỚC 3: TRIỂN KHAI FRONTEND TRÊN CLOUDFLARE PAGES
1. Đăng nhập `https://dash.cloudflare.com/`.
2. Vào **Workers & Pages** -> **Create Application** -> tab **Pages** -> **Connect to Git**.
3. Chọn repo `KellerduyVN/Python_game`.
4. Điền cấu hình bản dựng (Build Settings):
   - **Project Name:** `cyberguard`
   - **Production Branch:** `feature/rpg-2.0`
   - **Framework Preset:** `None`
   - **Build Command:** `python -m pip install -r requirements.txt && python deployment/build_web.py` (hoặc build sẵn trên Git).
   - **Build Output Directory:** `game/build/web`
5. Thiết lập **Environment Variables** (nếu cần):
   - `CYBERGUARD_API_URL`: `https://cyberguard-api.onrender.com`
6. Nhấn **"Save and Deploy"**.
7. Khi triển khai hoàn tất, Cloudflare Pages cung cấp Public URL:
   `https://cyberguard.pages.dev`

---

## 3. KIỂM TRA TRUY CẬP CÔNG KHAI NGAY SAU KHI DEPLOY
- Mở `https://cyberguard.pages.dev` trên tab ẩn danh (Incognito).
- Mở trên trình duyệt điện thoại hoặc mạng ngoài (4G) để xác nhận hệ thống hoạt động hoàn hảo trên toàn bộ Internet.
