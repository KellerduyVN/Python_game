# BÁO CÁO TOÀN DIỆN DỰ ÁN CYBERGUARD: DIGITAL DEFENSE
**Đề tài:** Game Mô Phỏng An Toàn Thông Tin Dạng Chiến Dịch Tình Huống  
**Ngày lập báo cáo:** 19-11-2026  
**Trạng thái tổng thể:** HOÀN THIỆN TÍNH NĂNG & MÃ NGUỒN (90%) — CHỜ TRIỂN KHAI CLOUD CÔNG KHAI (BLOCKED_BY_DEPLOYMENT)

---

## 1. TỔNG QUAN HỆ THỐNG VÀ ĐỐI CHIẾU ĐỀ TÀI

### 1.1. Mục tiêu bài toán
Dự án **CyberGuard: Digital Defense** giải quyết trực diện bài toán đào tạo an toàn thông tin cho người dùng phổ thông. Thay vì các khóa học lý thuyết thụ động, hệ thống xây dựng phản xạ bảo mật thông qua trải nghiệm mô phỏng máy trạm điều tra (NexaTech Workstation), tương tác đa ứng dụng, đánh giá lựa chọn và đối mặt với hậu quả thực tế.

### 1.2. Đối chiếu 5 chủ đề chiến dịch
Hệ thống đã triển khai đầy đủ 5 chiến dịch độc lập tương ứng 100% với các yêu cầu của đề tài:
1. **CD-01: PHISHING — "CHIẾC EMAIL BÍ ẨN"** (7 tình huống phân nhánh): Nhận diện email giả mạo lãnh đạo, kiểm tra miền spoofing, đường link rút gọn, áp lực thời gian.
2. **CD-02: ACCOUNT SECURITY — "TÀI KHOẢN BỊ ĐE DỌA"** (7 tình huống phân nhánh): Xử lý rò rỉ mật khẩu, mã hóa credentials, kích hoạt xác thực 2 bước (MFA/2FA), phòng chống chia sẻ OTP.
3. **CD-03: SOCIAL ENGINEERING — "KẺ GIẢ DANH"** (7 tình huống phân nhánh): Nhận diện các đòn thao túng tâm lý mạo danh phòng IT/HR, kỹ thuật pretexting, xác minh độc lập qua kênh phụ.
4. **CD-04: NETWORK DEFENSE — "MẠNG WI-FI NGUY HIỂM"** (7 tình huống phân nhánh): Rủi ro điểm phát sóng công cộng giả mạo (Evil Twin), kiểm tra chứng chỉ HTTPS/SSL, sử dụng VPN và cô lập lưu lượng.
5. **CD-05: INCIDENT RESPONSE — "KHỦNG HOẢNG DỮ LIỆU"** (7 tình huống phân nhánh): Phản ứng sự cố ransomware/rò rỉ dữ liệu, cô lập máy trạm có kiểm soát, bảo toàn chứng cứ số và quy trình khôi phục an toàn.

**Tổng quy mô nội dung:** 5 chiến dịch, 35 tình huống phân nhánh, 105 lựa chọn hành động và 105 bằng chứng điều tra.

---

## 2. KIẾN TRÚC VÀ THÔNG TIN HỆ THỐNG

### 2.1. Cấu trúc tổng thể
Hệ thống vận hành theo mô hình Client - Server tách biệt hoàn toàn ranh giới tin cậy (Trust Boundary):

```
+-------------------------------------------------------------+
|                      NGƯỜI CHƠI                             |
|  +-------------------------+   +-------------------------+  |
|  | Desktop Client          |   | Web Client              |  |
|  | (Pygame CE Native)      |   | (Pygbag WebAssembly)    |  |
|  +------------+------------+   +------------+------------+  |
+---------------|-----------------------------|---------------+
                | HTTP Async                  | JS Fetch Bridge
                v                             v
+-------------------------------------------------------------+
|               BACKEND API (FastAPI RESTful)                 |
|  - Authentication: Argon2 password hashing + JWT Bearer    |
|  - RBAC: Player vs Administrator                            |
|  - Server-side Scoring Authority: Tính điểm CIA + Hygiene   |
|  - Graph Engine: Quản lý phân nhánh, cờ trạng thái          |
|  - Idempotency Engine: Chống gian lận & gửi trùng quyết định|
+------------------------------+------------------------------+
                               | SQLAlchemy ORM
                               v
+-------------------------------------------------------------+
|                     LƯU TRỮ DỮ LIỆU                         |
|  - Development: SQLite (cyberguard.db)                      |
|  - Production: PostgreSQL (qua biến DATABASE_URL)          |
|  - Migration: Alembic schema revisioning                   |
+-------------------------------------------------------------+
```

### 2.2. Giao diện người dùng (UI/UX) và 12 Màn hình (Scenes)
Client được xây dựng bằng Pygame CE ở độ phân giải gốc 1280×720, tự động thích ứng tỷ lệ 16:9:
1. `splash`: Màn hình chào với biểu tượng lá chắn CyberGuard và tải tài nguyên.
2. `login`: Đăng ký, đăng nhập tài khoản người chơi với xác thực form an toàn.
3. `menu`: Menu trung tâm chỉ huy điều phối các chế độ chơi.
4. `campaigns`: Lựa chọn 5 chiến dịch, hiển thị trạng thái khóa/mở khóa và điểm cao nhất.
5. `briefing`: Bảng giao nhiệm vụ từ chỉ huy Linh (mentor hướng dẫn tác chiến).
6. `simulation`: Môi trường máy trạm điều tra tương tác với 6 ứng dụng giả lập:
   - **NexaMail**: Điều tra email, tiêu đề, tệp đính kèm.
   - **Trình duyệt**: Kiểm tra URL, SSL certificate.
   - **Trò chuyện**: Tin nhắn nội bộ và tin nhắn đáng ngờ từ kẻ giả danh.
   - **Trình quản lý tệp**: Quét tệp khả nghi, hash kiểm tra.
   - **Trung tâm bảo mật (SOC)**: Nhật ký cảnh báo mạng, IDS/IPS.
   - **Cửa sổ thông báo**: Cảnh báo tức thời từ hệ điều hành.
7. `decision`: Bảng lựa chọn hành động xử lý (chỉ mở sau khi đã kiểm tra đủ 2 bằng chứng).
8. `feedback`: Phản hồi kết quả, hậu quả trực tiếp, bài học an toàn thông tin chuyên sâu.
9. `results`: Tổng kết điểm sau khi kết thúc chiến dịch, phân cấp danh hiệu bảo mật.
10. `profile`: Hồ sơ cá nhân, bảng xếp hạng (Leaderboard), bộ sưu tập thành tựu, gợi ý học tập.
11. `admin`: Trung tâm quản trị: phân tích số liệu (Analytics), quản lý tài khoản, bật/tắt chiến dịch và tình huống.
12. `settings`: Cài đặt âm thanh, giao diện scanline CRT và hướng dẫn thao tác.

### 2.3. Cơ chế phân nhánh kịch bản (Branching Scenarios)
- Mỗi chiến dịch có 7 nút tình huống: 5 chặng chính, 1 nhánh điều tra thay thế và 2 kết thúc khác biệt.
- Điều kiện chuyển nhánh dựa trên cờ trạng thái tích lũy (`flags`): `exposed` (bị lộ thông tin), `contained` (đã cô lập rủi ro), `verified` (đã xác minh độc lập).
- Bộ kiểm tra đồ thị tự động (`validate_scenario_graph`) bảo đảm 100% không có ngõ cụt rỗng hoặc nút không thể tiếp cận.

### 2.4. Hệ thống tính điểm và rủi ro
- **4 tiêu chí bảo mật**:
  - Bảo mật (Confidentiality): trọng số 30%
  - Toàn vẹn (Integrity): trọng số 25%
  - Khả dụng (Availability): trọng số 20%
  - Vệ sinh an ninh (Hygiene): trọng số 25%
- **Công thức điểm tổng hợp**:
  $$\text{Score} = \text{round}(0.30 \times C + 0.25 \times I + 0.20 \times A + 0.25 \times H)$$
- **Phân cấp an ninh (Rank)**: S (≥ 90), A (80–89), B (70–79), C (55–69), D (< 55).
- **Rủi ro cộng dồn (Risk Score)**: Gia tăng khi chọn các quyết định vội vàng (`-shortcut`), theo dõi mức độ nguy hại đến hệ thống.
- **Quyền lực máy chủ (Server-side Authority)**: Client tuyệt đối không được tự gửi điểm. Backend tự động áp dụng công thức và cập nhật điểm vào cơ sở dữ liệu.

---

## 3. CÔNG NGHỆ SỬ DỤNG VÀ ĐỐI CHIẾU YÊU CẦU

| Thành phần | Yêu cầu từ Đề tài | Triển khai thực tế trong Dự án | Trạng thái |
|---|---|---|---|
| **Game Engine** | Pygame/Arcade (2D thuần Python) | **Pygame CE 2.5.2** (Python 3.12). Kiến trúc hướng sự kiện, hỗ trợ bàn phím, chuột, tỷ lệ màn hình linh hoạt. | **ĐẠT (100%)** |
| **Web Runtime** | Đóng gói bằng Pygbag (WebAssembly) | **Pygbag 0.9.2** xuất bản ra WebAssembly, HTML5 Canvas, cầu nối JS Async Fetch. | **ĐẠT (100%)** |
| **Backend API** | FastAPI cho Leaderboard, Analytics | **FastAPI 1.0.0** với 13+ endpoints, tài liệu OpenAPI Swagger tại `/docs`. | **ĐẠT (100%)** |
| **Cơ sở dữ liệu** | Firebase / Supabase / PostgreSQL | **PostgreSQL** cấu hình qua SQLAlchemy + **Alembic migrations** (SQLite cho local dev). | **ĐẠT (100%)** |
| **Xác thực & RBAC**| Đăng nhập & Phân quyền cơ bản | Mã hóa mật khẩu **Argon2** (`pwdlib`), **JWT Bearer Token**, phân quyền **Player** và **Admin**. | **ĐẠT (100%)** |
| **Triển khai Web** | Deployed online (có URL truy cập) | Đã sẵn sàng script: `render.yaml` (Backend + DB) và `publish_pages.ps1` (Cloudflare Pages). **Chưa kích hoạt trên cloud thực tế**. | **CHƯA ĐẠT (Cần cấp tài khoản Cloud)** |

---

## 4. MỨC ĐỘ HOÀN THÀNH DỰ ÁN (COMPLIANCE MATRIX)

### 4.1. Bảng đánh giá chi tiết theo tiêu chí nghiệm thu

| Tiêu chí | Trọng số | Tình trạng | Chi tiết thực tế |
|---|---|---|---|
| **Kịch bản & Bài toán** | 25% | **100% ĐẠT** | Đầy đủ 5/5 chủ đề (phishing, wifi, mật khẩu, social engineering, sự cố dữ liệu); 35 tình huống phân nhánh có hậu quả và giải thích bài học. |
| **Hệ thống Điểm CIA & Lỗi học** | 15% | **100% ĐẠT** | 4 chỉ số CIA + Hygiene, điểm rủi ro, phân loại lỗi thường gặp, dashboard tiến độ cá nhân và bảng xếp hạng. |
| **UI/UX & Trải nghiệm Game** | 20% | **100% ĐẠT** | 12 màn hình đồ họa hoàn chỉnh, mô phỏng máy trạm NexaTech với 6 ứng dụng, font tiếng Việt Be Vietnam Pro hiển thị sắc nét. |
| **Backend, Auth & RBAC** | 15% | **100% ĐẠT** | FastAPI đầy đủ tính năng: đăng ký, đăng nhập, JWT, Argon2, Player/Admin RBAC, idempotency key chống gian lận. |
| **Kiểm thử tự động (Testing)** | 10% | **100% ĐẠT** | 14/14 bài test `pytest` thành công (đồ thị kịch bản, điểm số, UI rendering, API authentication, session ownership). |
| **Triển khai Online (Deployment)** | 15% | **20% (Chưa hoàn tất)** | Bản dựng WebAssembly đã tạo cục bộ (`game/build/web/`), blueprint `render.yaml` và Cloudflare Pages sẵn sàng. **Chưa có URL HTTPS online công khai do thiếu tài khoản dịch vụ cloud**. |

**TỔNG THỂ MỨC ĐỘ HOÀN THÀNH:** **88% – 90%**

### 4.2. Điểm mạnh nổi bật của dự án
1. **Thiết kế chuẩn kỹ thuật phần mềm:** Tách bạch hoàn toàn logic game và API nghiệp vụ. Điểm số và tiến trình được bảo vệ tuyệt đối ở phía server (Server-side validation).
2. **Kịch bản chuyên sâu và thực tế:** Nội dung bằng tiếng Việt chuẩn mực, chi tiết các dấu hiệu kỹ thuật (tên miền typo squatting, header email, URL rút gọn, mã độc, social pretexting).
3. **Mô phỏng máy trạm sinh động:** Người chơi không chỉ trả lời câu hỏi trắc nghiệm đơn thuần mà phải mở ứng dụng, tìm kiếm chứng cứ để giải quyết vụ việc.
4. **Hệ thống kiểm thử toàn diện:** Bao gồm kiểm thử đơn vị, kiểm thử tích hợp API và script kiểm tra trình duyệt tự động với Playwright.

### 4.3. Nút thắt còn tồn đọng để nghiệm thu 100%
Đề tài có quy định rõ ràng:
> *"Yêu cầu tối thiểu: sản phẩm web/app hoàn chỉnh — deployed online (có URL truy cập)... Không chấp nhận: demo notebook, script CLI, prototype chỉ chạy localhost."*

Hiện tại:
- Dự án **KHÔNG PHẢI** là notebook hay script CLI.
- Nhưng dự án **VẪN ĐANG LÀ PROTOTYPE CHẠY TRÊN LOCALHOST** vì chưa được đẩy lên cloud hosting thực tế.
- **Nguyên nhân:** Dự án chưa được cấp tài khoản / quyền truy cập vào các nền tảng đám mây (Render, Cloudflare, Supabase, Vercel hoặc Fly.io) và chuỗi kết nối PostgreSQL production.

---

## 5. KẾ HOẠCH HÀNH ĐỘNG ĐỂ HOÀN TẤT DỰ ÁN (100% ACCEPTANCE)

Để dự án đạt nghiệm thu tuyệt đối (100%), chỉ cần thực hiện 3 bước triển khai sau:

1. **Bước 1: Khởi tạo PostgreSQL & Deploy Backend lên Cloud**
   - Đăng ký dịch vụ PostgreSQL (Render, Supabase, Neon hoặc Railway).
   - Triển khai dịch vụ FastAPI lên Render (dùng file `render.yaml` có sẵn) hoặc Fly.io/Railway với biến môi trường `DATABASE_URL` và `SECRET_KEY`.
   - Lấy URL HTTPS backend công khai (ví dụ: `https://cyberguard-api.onrender.com`).

2. **Bước 2: Build WebAssembly với API URL công khai**
   - Chạy lệnh build với URL backend vừa tạo:
     ```powershell
     $env:GAME_API_URL = "https://<your-backend-domain>"
     python deployment/build_web.py --deploy
     ```

3. **Bước 3: Xuất bản giao diện Web lên Static Hosting**
   - Triển khai thư mục `game/build/web/` lên Cloudflare Pages (dùng `publish_pages.ps1`), Vercel, Netlify hoặc GitHub Pages.
   - Cấu hình domain web vào `ALLOWED_ORIGINS` của backend API.
   - Kiểm tra trực tiếp trên trình duyệt từ URL công khai: Đăng ký -> Chọn chiến dịch -> Điều tra máy trạm -> Gửi quyết định -> Bảng xếp hạng.
