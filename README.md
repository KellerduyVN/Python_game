# CYBERGUARD: DIGITAL DEFENSE
### Hệ Thống Mô Phỏng & Huấn Luyện Điều Tra An Toàn Thông Tin 2D

CyberGuard: Digital Defense là nền tảng đào tạo an toàn thông tin tương tác kết hợp giữa lối chơi RPG điều tra số và giao diện màn hình điều khiển tác chiến mạng (SOC/IR). Dự án hỗ trợ chạy mượt mà trên cả máy tính bàn (Desktop) và nền tảng trình duyệt Web thông qua WebAssembly, tích hợp hệ thống backend quản lý tiến độ, bảng xếp hạng và chấm điểm theo thời gian thực.

---

## 🌐 ĐIỂM TRUY CẬP CÔNG KHAI (LIVE DEPLOYMENT - 0 USD/THÁNG)

Hệ thống đã được triển khai hoàn chỉnh trên môi trường Internet công khai với chi phí 0 USD tuyệt đối:

- 🎮 **Chơi trực tiếp trên Web (Cloudflare Pages):** [https://cyberguard-5gu.pages.dev/](https://cyberguard-5gu.pages.dev/)
- ⚙️ **Máy chủ API Backend (Render Free):** [https://cyberguard-api-r7cl.onrender.com](https://cyberguard-api-r7cl.onrender.com)
- 📋 **Tài liệu API Swagger:** [https://cyberguard-api-r7cl.onrender.com/docs](https://cyberguard-api-r7cl.onrender.com/docs)
- 🩺 **Kiểm tra trạng thái máy chủ:** [https://cyberguard-api-r7cl.onrender.com/health/ready](https://cyberguard-api-r7cl.onrender.com/health/ready)

> [!NOTE]
> Do máy chủ Backend sử dụng gói Render Free, nếu không có lượt truy cập trong 15 phút, máy chủ sẽ tạm thời chuyển sang chế độ ngủ. Lần truy cập đầu tiên sau thời gian này có thể mất 30–50 giây để khởi động lại container (Cold Start).

---

## 🛠️ CÔNG NGHỆ SỬ DỤNG (TECHNOLOGY STACK)

Dự án CyberGuard được xây dựng bằng kiến trúc phân lớp hiện đại, tối ưu hóa cho hiệu năng và tính bảo mật:

```mermaid
flowchart LR
    subgraph Frontend["Frontend / Game Engine"]
        A[Pygame CE 2.5.7] --> B[Pygbag WebAssembly]
        B --> C[HTML5 Canvas / JS Fetch Bridge]
        C --> D[Cloudflare Pages CDN Edge]
    end

    subgraph Backend["Backend & Authentication"]
        E[FastAPI Python 3.12] --> F[Uvicorn ASGI Server]
        E --> G[Pydantic v2 Validation]
        E --> H[Argon2 Password Hashing]
        E --> I[JWT Bearer Tokens]
        E --> J[Render Free Web Service]
    end

    subgraph Database["Database & Storage"]
        K[Supabase Cloud PostgreSQL] --> L[Session Pooler PgBouncer 5432]
        M[SQLAlchemy 2.0 ORM] --> L
        N[Alembic Migrations] --> L
        O[SQLite Cục bộ]
    end

    subgraph Testing["Automation & QA"]
        P[Pytest Suite]
        Q[Playwright E2E Headless]
        R[Alembic Schema Drift Check]
    end

    Frontend <-->|HTTPS REST API / JSON| Backend
    Backend <-->|SQLAlchemy / SSL| Database
```

### 1. Game Engine & Client (Giao diện người chơi)
- **Pygame CE (Community Edition) v2.5.7:** Xây dựng toàn bộ hệ thống đồ họa 2D, sprite, camera, hiệu ứng ánh sáng, xử lý sự kiện bàn phím/chuột và vòng lặp game ở độ phân giải 1280×720 (tự động co giãn theo tỷ lệ 16:9).
- **Pygbag (WebAssembly / Emscripten):** Biên dịch mã nguồn Python và Pygame CE sang WebAssembly (Wasm) để chạy trực tiếp trên các trình duyệt web hiện đại mà không cần cài đặt plugin.
- **HTML5 Canvas & JavaScript Bridge:** Cung cấp cầu nối trung gian giữa Wasm runtime và trình duyệt, tự động thích ứng kích thước màn hình, xử lý mở khóa âm thanh (AudioContext policy) và tiêm cấu hình API endpoint linh hoạt (`window.CYBERGUARD_API_URL`).
- **Cloudflare Pages:** Phân phối toàn bộ bundle tĩnh và WebAssembly qua mạng lưới CDN toàn cầu với độ trễ thấp và bảo mật SSL tự động.

### 2. Backend & Dịch vụ API (Phục vụ & Chấm điểm)
- **Python 3.12 & FastAPI:** Framework backend bất đồng bộ hiệu năng cao, cung cấp hệ thống REST API chuẩn OpenAPI/Swagger.
- **Uvicorn:** Máy chủ ASGI web server xử lý các luồng yêu cầu mạng tốc độ cao.
- **Pydantic v2:** Khai báo và xác thực dữ liệu đầu vào/đầu ra một cách chặt chẽ, ngăn chặn triệt để lỗi kiểu dữ liệu và injection.
- **Bảo mật & Xác thực:**
  - **Argon2 (qua pwdlib):** Chuẩn băm mật khẩu bảo mật cao chống brute-force và tấn công bằng bảng cầu vồng.
  - **JWT (JSON Web Tokens):** Cơ chế xác thực phân quyền Role-Based Access Control (RBAC: `player`, `admin`) với khóa bí mật định kỳ và thời hạn token an toàn.
  - **CORS Regex Middleware:** Kiểm soát chặt chẽ các tên miền được phép gửi yêu cầu API, ngăn chặn tấn công giả mạo yêu cầu chéo trang.
- **Render Web Service:** Triển khai tự động liên tục (CI/CD) từ kho lưu trữ GitHub lên môi trường container Linux.

### 3. Cơ sở dữ liệu & Quản lý Schema (Database & Persistence)
- **Supabase Cloud PostgreSQL (AWS Seoul):** Hệ quản trị cơ sở dữ liệu quan hệ điện toán đám mây cho môi trường production, lưu trữ bền vững người dùng, phiên chơi, lịch sử điều tra và bảng xếp hạng.
- **Supabase Session Pooler (PgBouncer, Port 5432):** Điều phối kết nối cơ sở dữ liệu tối ưu cho môi trường đám mây và IPv4 tương thích.
- **SQLAlchemy 2.0 Core & ORM:** Lớp ánh xạ đối tượng - cơ sở dữ liệu đảm bảo tính toàn vẹn giao dịch (ACID) và tương thích linh hoạt giữa SQLite và PostgreSQL.
- **Alembic:** Hệ thống quản lý phiên bản di chuyển schema (migrations), đảm bảo cơ sở dữ liệu production luôn đồng bộ chính xác với mã nguồn.
- **SQLite:** Cơ sở dữ liệu cục bộ phục vụ quá trình phát triển (development) và chạy kiểm thử tự động (tests) không cần mạng.

### 4. Kiểm thử Tự động & Đảm bảo Chất lượng (Testing & QA)
- **Playwright:** Bộ công cụ tự động hóa trình duyệt Chromium không giao diện (headless) để kiểm thử luồng chơi WebAssembly thực tế trên Cloudflare Pages.
- **Pytest & Pytest-asyncio:** Hàng trăm bài kiểm thử đơn vị và tích hợp kiểm tra logic đồ thị chiến dịch, tính điểm CIA, xác thực quyền và tính idempotent của API.
- **Alembic Check:** Tự động phát hiện sai lệch schema (schema drift) giữa code và cơ sở dữ liệu.

---

## 🎮 NỘI DUNG HUẤN LUYỆN & GAMEPLAY (RPG 2.0)

Hệ thống bao gồm **5 Chiến dịch an toàn thông tin chuyên sâu (35 tình huống mô phỏng)**:

1. **CD-01: Phishing & Email Spoofing:** Điều tra giả mạo thư điện tử, kiểm tra header SPF/DKIM/DMARC và phân tích URL độc hại.
2. **CD-02: Malware Analysis & Ransomware:** Phân tích mã độc tống tiền, băm tệp tin SHA-256, kiểm tra tiến trình lạ và cô lập máy trạm.
3. **CD-03: Network Defense & Firewall:** Khảo sát lưu lượng mạng, phân tích gói tin PCAP/Wireshark, thiết lập luật tường lửa (ACL).
4. **CD-04: Identity & Access Management (IAM):** Điều tra vi phạm chính sách kiểm soát truy cập, leo thang đặc quyền và rà soát quyền hạn tối thiểu (PoLP).
5. **CD-05: Incident Response & Digital Forensics (IR/DF):** Phản ứng sự cố toàn diện: cô lập hệ thống mạng, trích xuất bộ nhớ RAM, phân tích log SIEM và khôi phục từ bản sao lưu an toàn.

### Cơ Chế Chấm Điểm Chuẩn An Toàn Thông Tin:
Điểm số được tính toán hoàn toàn ở phía máy chủ (Server-side calculation) dựa trên 4 trụ cột an ninh:
$$\text{Tổng Điểm} = 0.30 \times \text{Bảo Mật (C)} + 0.25 \times \text{Toàn Vẹn (I)} + 0.20 \times \text{Khả Dụng (A)} + 0.25 \times \text{Vệ Sinh An Ninh (Hygiene)}$$

---

## 🚀 HƯỚNG DẪN CÀI ĐẶT & CHẠY TẠI MÁY CỤC BỘ

### Yêu Cầu Môi Trường
- Python 3.12 (khuyến nghị).
- Hệ điều hành: Windows, macOS hoặc Linux có hỗ trợ thư viện SDL.

### 1. Khởi tạo môi trường ảo & cài đặt thư viện
```powershell
# Tạo môi trường ảo Python
python -m venv .venv

# Kích hoạt môi trường (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Cài đặt các gói phụ thuộc cho phát triển
python -m pip install --upgrade pip
python -m pip install -r dev-requirements.txt

# Tạo file cấu hình môi trường
Copy-Item .env.example .env
```

### 2. Khởi động Backend API
Ở cửa sổ terminal thứ nhất:
```powershell
.\.venv\Scripts\Activate.ps1
alembic upgrade head
uvicorn backend.app:app --host 127.0.0.1 --port 8001 --reload
```
*Giao diện tài liệu Swagger sẵn sàng tại: `http://127.0.0.1:8001/docs`*

### 3. Khởi động Game Client (Bản Desktop)
Ở cửa sổ terminal thứ hai:
```powershell
.\.venv\Scripts\Activate.ps1
python game/main.py
```

### 4. Dựng và Chạy Thử Bản WebAssembly Cục Bộ
```powershell
# Đóng gói tài nguyên sang WebAssembly
python deployment/build_web.py

# Khởi động máy chủ web cục bộ
python -m pygbag --bind 127.0.0.1 --port 8000 game
```
*Truy cập trình duyệt tại: `http://127.0.0.1:8000`*

---

## 🧪 CHẠY BỘ KIỂM THỬ (TEST SUITE)

```powershell
# Chạy toàn bộ kiểm thử đơn vị và tích hợp
python -m pytest -q

# Kiểm tra cú pháp và biên dịch byte-code
python -m compileall -q game backend database

# Kiểm tra tính toàn vẹn của migrations
alembic check

# Chạy kiểm thử tự động trên trình duyệt thật (Playwright)
python deployment/test_public_deployment.py
```

---

## 📁 CẤU TRÚC THƯ MỤC DỰ ÁN

```text
CyberGuard/
├── backend/                  # Mã nguồn FastAPI REST API
│   ├── app.py                # Điểm khởi tạo ứng dụng, router và middleware
│   ├── config.py             # Cấu hình biến môi trường và chính sách CORS
│   ├── database.py           # Thiết lập kết nối SQLAlchemy & Session Maker
│   ├── models.py             # Mô hình dữ liệu ORM
│   ├── routes/               # Các endpoint: auth, campaigns, sessions, analytics
│   └── security.py           # Xử lý JWT Bearer và băm mật khẩu Argon2
├── database/                 # Dữ liệu & Migrations
│   ├── migrations/           # Lịch sử các bước thay đổi cấu trúc schema Alembic
│   └── cyberguard.db         # Cơ sở dữ liệu SQLite cục bộ (offline)
├── deployment/               # Kịch bản đóng gói và triển khai
│   ├── build_web.py          # Script tự động tiêm API URL và build Pygbag
│   ├── test_public_deployment.py # Kịch bản kiểm thử tự động Playwright trên môi trường Live
│   └── wasm_probe/           # Bản kiểm tra WebAssembly tối thiểu
├── game/                     # Mã nguồn Pygame CE Client
│   ├── main.py               # Điểm khởi động game chính
│   ├── api.py                # Module giao tiếp REST API (hỗ trợ cả Desktop & Wasm fetch)
│   ├── rpg/                  # Hệ thống nhập vai, nhân vật và mini-game điều tra số
│   ├── scenes/               # Quản lý các màn hình chức năng (Auth, Campaign, Forensics, Decision)
│   ├── data/                 # Dữ liệu kịch bản tình huống an toàn thông tin
│   └── assets/               # Âm thanh, hình ảnh, phông chữ
├── reports/                  # Báo cáo kỹ thuật, kiểm thử và tài liệu triển khai
│   └── deployment/           # Báo cáo nghiệm thu public deployment (13_PUBLIC_DEPLOYMENT_RESULT.md)
├── docs/                     # Tài liệu kiến trúc chuyên sâu và quy chuẩn API
├── render.yaml               # Bản thiết kế cấu hình hạ tầng Render Cloud
└── requirements.txt          # Danh sách thư viện Python
```

---

## 📜 GIẤY PHÉP & BẢN QUYỀN

Dự án phục vụ mục đích nghiên cứu, học tập và đào tạo an toàn thông tin. Mọi đóng góp và mã nguồn được duy trì theo các tiêu chuẩn kỹ thuật an toàn của dự án.
