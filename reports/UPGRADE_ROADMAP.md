# KẾ HOẠCH NÂNG CẤP DỰ ÁN CYBERGUARD: DIGITAL DEFENSE
**Hệ thống · Gameplay · Nội dung kịch bản**  
**Thời gian lập:** 20-11-2026  
**Mục tiêu:** Nâng tầm CyberGuard từ game mô phỏng tình huống 2D cơ bản thành nền tảng đào tạo phản xạ an toàn thông tin toàn diện, hấp dẫn và sẵn sàng triển khai quy mô lớn (Enterprise & Education).

---

## I. NÂNG CẤP HỆ THỐNG (SYSTEM ARCHITECTURE & INFRASTRUCTURE)

### 1.1. Hoàn tất triển khai Cloud & Hạ tầng Production
- **Triển khai Backend Multi-stage (Render / Fly.io / Railway):**
  - Đưa API FastAPI lên môi trường trực tuyến với HTTPS tự động và chứng chỉ SSL/TLS.
  - Sử dụng cơ sở dữ liệu PostgreSQL có quản lý (Managed PostgreSQL trên Supabase / Neon / Render) thay thế SQLite.
  - Cấu hình Connection Pooling (PgBouncer hoặc SQLAlchemy QueuePool) để xử lý lượng người dùng đồng thời cao.
- **Lưu trữ & Phân phối WebAssembly (Cloudflare Pages / Vercel Edge):**
  - Đẩy gói WebAssembly (`pygbag`) lên CDN toàn cầu, bật nén Gzip/Brotli giúp giảm thời gian tải ban đầu từ 25MB xuống < 8MB.
  - Thiết lập Service Worker & Web App Manifest biến game thành **Progressive Web App (PWA)**, cho phép cài đặt trực tiếp lên desktop/mobile và cache tài nguyên chơi offline.

### 1.2. Mở rộng Kiến trúc Backend & Tính năng Thời gian thực (Real-time)
- **Hệ thống WebSocket (FastAPI WebSockets):**
  - **Live Leaderboard & Bảng tin SOC:** Cập nhật thứ hạng người chơi và dòng sự kiện an ninh mạng tức thời mà không cần polling.
  - **Chế độ Trực chiến Đồng đội (Co-op / Multiplayer):** Cho phép 2 người chơi cùng xử lý một sự cố trong cùng phòng làm việc (một người điều tra mạng, một người kiểm tra mã độc).
- **Bộ nhớ đệm & Giới hạn tần suất (Redis & Rate Limiting):**
  - Tích hợp Redis để cache kết quả bảng xếp hạng, phân tích analytics và dữ liệu kịch bản tĩnh.
  - Tích hợp `slowapi` rate limiting ngăn chặn tấn công DoS / Brute-force vào API đăng nhập và nộp quyết định.
- **Bảo mật Xác thực nâng cao:**
  - Bổ sung cơ chế **Refresh Token Rotation** (kèm Access Token ngắn hạn 15 phút) giúp tăng độ an toàn.
  - Hỗ trợ đăng nhập một chạm qua Google Workspace / Microsoft Entra ID (OAuth2/SSO) cho khối doanh nghiệp và trường học.

### 1.3. Hệ thống Giám sát & Báo cáo Tự động (Observability & Reporting)
- Tích hợp ghi log có cấu trúc (Structured Logging) và OpenTelemetry / Prometheus để đo đạc thời gian phản hồi API.
- Tự động xuất chứng chỉ đào tạo (**PDF Certificate**) khi người chơi hoàn thành tất cả chiến dịch với xếp hạng A/S.

---

## II. NÂNG CẤP GAMEPLAY (GAMEPLAY MECHANICS & USER EXPERIENCE)

### 2.1. Đổi mới Cơ chế Điều tra: Chuyển từ "Đọc hiểu" sang "Tương tác Kỹ thuật Thực tế"
Hiện tại người chơi chỉ xem nội dung bằng chứng dưới dạng văn bản tĩnh. Nâng cấp sẽ bổ sung các mini-game công cụ tương tác trực tiếp:
1. **Phân tích Header Email (Email Header Inspector):**
   - Người chơi tương tác click vào các thẻ: Người gửi thực tế (`Return-Path`), địa chỉ hiển thị (`From`), kết quả xác thực SPF (Pass/Fail), chữ ký số DKIM.
   - Thao tác kéo thả các thành phần giả mạo vào khu vực "Báo cáo SOC".
2. **Kính lúp Soi URL & Tên miền (URL Deobfuscator & Homograph Scanner):**
   - Công cụ bóc tách URL rút gọn, phát hiện tấn công ký tự đồng hình (Punycode / Homograph Attack, ví dụ: thay `o` bằng ký tự Cyrillic `о`).
   - Công cụ kiểm tra chứng chỉ SSL/TLS giả mạo và chứng chỉ tự ký (Self-signed).
3. **Mô phỏng Phân tích Gói tin Mạng (Mini-Wireshark Packet Sniffer):**
   - Trong chiến dịch Wi-Fi công cộng, người chơi mở công cụ bắt gói tin, tìm kiếm mật khẩu gửi qua giao thức HTTP không mã hóa để hiểu bản chất của tấn công nghe lén (Sniffing/MitM).
4. **Hộp cách ly Mã độc (Sandbox & File Quarantining):**
   - Người chơi kiểm tra đuôi file kép (`tailieu.pdf.exe`), tra cứu mã băm SHA-256 trên cơ sở dữ liệu giả lập VirusTotal, kéo thả file vào vùng cách ly mạng.

### 2.2. Cơ chế Áp lực Thời gian & Ứng phó Khẩn cấp (Time Pressure & Escalation)
- **Thanh đếm ngược lây lan (Threat Progression Bar):**
  - Trong các tình huống khẩn cấp (như ransomware hoặc brute-force), hệ thống có đồng hồ đếm ngược.
  - Nếu chần chừ hoặc thao tác sai, phạm vi lây nhiễm tăng lên khiến điểm Khả dụng (Availability) và Toàn vẹn (Integrity) sụt giảm liên tục.
- **Ngân sách Sự cố (Incident Budget & Business Impact):**
  - Mỗi quyết định không chỉ có điểm an toàn mà còn có "Tác động vận hành".
  - *Ví dụ:* Ngắt toàn bộ mạng công ty sẽ ngăn chặn 100% rò rỉ dữ liệu, nhưng làm công ty thiệt hại doanh thu (Availability = 0). Người chơi phải học cách cân bằng giữa bảo mật và vận hành kinh doanh.

### 2.3. Chế độ Chơi Đa dạng (New Game Modes)
- **Chế độ Trực ban Hàng ngày (Daily Incident Drill):**
  - Mỗi ngày hệ thống tự động sinh 1 tình huống ngẫu nhiên ngắn gọn (3 phút) giúp người chơi duy trì phản xạ hàng ngày.
- **Chế độ Thử thách Sinh tồn SOC (Survival / Endless Alert Mode):**
  - Cảnh báo an ninh đổ về liên tục với tốc độ tăng dần. Người chơi phải nhanh chóng phân loại: Đâu là cảnh báo giả (False Positive) và đâu là mối đe dọa thực sự (True Positive).

---

## III. NÂNG CẤP NỘI DUNG GAME (CONTENT, SCENARIOS & NARRATIVE)

### 3.1. Bổ sung 5 Chiến dịch Mới theo Xu hướng An toàn Thông tin Hiện đại

| Mã CD | Tên Chiến Dịch Mới | Chủ đề Trọng tâm | Kịch bản & Cơ chế Nổi bật |
|:---:|:---|:---|:---|
| **CD-06** | **Trí Tuệ Đảo Chiều** | AI, Deepfake & Voice Cloning | Kẻ xấu dùng AI giả giọng CEO gọi điện thoại khẩn giục kế toán chuyển tiền; video call giả mạo; tấn công Prompt Injection vào chatbot nội bộ công ty. |
| **CD-07** | **Bẫy Mã Độc Chuỗi Cung Ứng** | Supply Chain & Open-Source Poisoning | Thư viện mã nguồn mở phổ biến bị cài backdoor (như vụ xz-utils/SolarWinds); tấn công thông qua nhà thầu phụ và nhà cung cấp dịch vụ bên ngoài. |
| **CD-08** | **Lộ Lọt Đám Mây** | Cloud Misconfiguration & IAM Leak | Lập trình viên vô tình commit API Key / AWS Token lên GitHub public; cấu hình sai quyền Storage Bucket (Public Read/Write); leo thang đặc quyền trong Azure/GCP. |
| **CD-09** | **Hiểm Họa Quét Mã** | Mobile Security & QR Code Scam (Quishing) | Mã QR lừa đảo dán đè ở bàn thanh toán/bãi gửi xe; ứng dụng độc hại giả mạo cổng dịch vụ công cài mã gián điệp Accessibility Service trên Android. |
| **CD-10** | **Bóng Ma Nhị Phân (APT)** | Advanced Persistent Threat | Chiến dịch tấn công có chủ đích kéo dài nhiều tháng, kẻ địch nằm vùng âm thầm, trích xuất dữ liệu qua kênh DNS ngầm; người chơi phải xâu chuỗi manh mối đa kênh. |

### 3.2. Chiều sâu Cốt truyện & Nhân vật (Narrative & Character Arcs)
- Xây dựng tuyến cốt truyện xuyên suốt tại tập đoàn công nghệ **NexaTech**:
  - **Mentor Linh (SOC Lead):** Hướng dẫn chiến thuật, nghiêm khắc nhưng giàu kinh nghiệm.
  - **Giám đốc IT Khang:** Đại diện cho áp lực "kinh doanh và tiến độ", thường thúc ép bỏ qua quy trình an toàn để kịp deadline.
  - **Hacker bí ẩn "Phantom Byte":** Đối thủ chính xuyên suốt các chiến dịch, để lại dấu ấn kỹ thuật tinh vi.
- Có thêm yếu tố **"Nội gián" (Insider Threat)**: Một số manh mối chỉ ra chính nhân viên nội bộ cố tình làm lộ thông tin, tạo yếu tố trinh thám lôi cuốn.

### 3.3. Thư viện Bách khoa Toàn thư An ninh Mạng (Cyber Codex & Field Manual)
- Bổ sung menu tra cứu trong game: Khi người chơi giải quyết xong một mối đe dọa, trang tài liệu tương ứng trong "Sổ tay Tác chiến" sẽ được mở khóa.
- Cung cấp kiến thức thực tế gắn liền với các khung chuẩn bảo mật uy tín: **NIST Cybersecurity Framework**, **MITRE ATT&CK Matrix**, **OWASP Top 10**, và **Luật An ninh mạng Việt Nam**.

---

## IV. LỘ TRÌNH TRIỂN KHAI THEO GIAI ĐOẠN (ROADMAP)

```
Giai đoạn 1 (Ngắn hạn: 2-3 tuần) -> Triển khai Cloud, PWA & Hoàn thiện nghiệm thu 100%
Giai đoạn 2 (Trung hạn: 4-6 tuần) -> Mini-game tương tác kỹ thuật, Áp lực thời gian & Mini-Wireshark
Giai đoạn 3 (Dài hạn: 6-8 tuần)   -> 5 Chiến dịch mới (AI Deepfake, Cloud, Supply Chain) & Cốt truyện NexaTech
```
