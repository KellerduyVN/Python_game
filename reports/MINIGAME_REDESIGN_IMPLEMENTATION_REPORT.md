# BÁO CÁO KỸ THUẬT: THIẾT KẾ LẠI TOÀN DIỆN 5 MINIGAME & KHẮC PHỤC TRIỆT ĐỂ LỖI UI/DỮ LIỆU

**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày hoàn thành:** 21/11/2026  
**Trạng thái kiểm thử:** 85/85 tests PASSED (100%)  
**Môi trường:** Python 3.12, Pygame-CE, Pygbag WebAssembly, FastAPI, SQLite

---

## 1. TỔNG QUAN YÊU CẦU & BỐI CẢNH

Dựa trên phản hồi trực tiếp từ người dùng và 4 hình ảnh sự cố:
1. **Hình 1 (`EmailHeaderInspector` cũ):** Giao diện 3 nút đơn giản mang tính "bấm là thắng" (click-to-win); nhãn tiếng Việt trên các nút bị cắt cụt (`Người gửi thực tế (Return-Pat...`) và đè chữ lên nhau.
2. **Hình 2 (Màn hình Kết quả Chiến dịch):** Dòng tiêu đề `"KẾT QUẢ ĐIỀU TRA CHIẾN DỊCH: MÃ OTP CUỐI CÙNG"` kéo dài va chạm với Huy hiệu Hạng; dòng `"BÀI HỌC KINH NGHIỆM"` tràn viền phải ra khỏi khung hiển thị (`...tuyệt đối không bao giờ c`).
3. **Hình 3 & 4 (Đăng nhập / Đăng ký tại Cổng xác thực SOC):** Các trường nhập liệu trước đây thiếu phím tắt paste clipboard (`Ctrl+V`), không hỗ trợ bôi đen toàn bộ (`Ctrl+A`), không hỗ trợ giữ phím xóa liên tục (`Backspace`/`Delete`); thắc mắc về tính bền vững của dữ liệu điểm số và xếp hạng qua các lần F5 / reload trang.
4. **Yêu cầu cốt lõi (Minigame Content & Gameplay Redesign):** Chuyển đổi toàn diện 5 minigame từ cơ chế đơn giản sang các thử thách điều tra chuyên sâu có suy luận, thao tác thực tế, cơ chế phạt lỗi và tạo lập bằng chứng xác thực theo cốt truyện xuyên suốt: **Chiến dịch APT Apex Shadow nhằm vào tập đoàn NexaTech**.

---

## 2. NỘI DUNG VÀ CƠ CHẾ NÂNG CẤP 5 MINIGAME

### 2.1. CD-01: Email Header Inspector (NexaMail Forensics)
- **Cơ chế cũ:** 3 nút bấm tĩnh thu thập manh mối sẵn có.
- **Thiết kế mới (4 khu vực tương tác chuyên sâu):**
  1. **Tab 1 — Xem trước Email (Preview):** Hiển thị nội dung thư lừa đảo thúc ép nhập OTP trong 15 phút, địa chỉ hiển thị `ceo@nexatech.vn`.
  2. **Tab 2 — Phân tích Raw Headers:** Danh sách 10 trường header gồm cả dữ liệu hợp lệ và trường gây nhiễu (Distractors). Người chơi phải bấm chọn các trường bất thường: `From`, `Return-Path`, `Reply-To`, `Authentication-Results`. Có hình phạt điểm nếu chọn sai trường hợp lệ.
  3. **Tab 3 — Thẩm định SPF/DKIM/DMARC:** Đối chiếu IP gửi `194.26.29.11` (không nằm trong bản ghi SPF của NexaTech) và chữ ký số DKIM bị hỏng.
  4. **Tab 4 — Kết luận & Hành động SOC:** Chọn kết luận điều tra (`Email mạo danh / Spoofed Phishing`) và hành động cách ly (`Quarantine & Block Domain`).
- **Thang điểm:** 100 điểm (S: ≥90, A: ≥80, B: ≥65, C: ≥50, F: <50).
- **Bằng chứng tạo lập:** `EV-CD01-EMAIL-SPOOFING` (và tương thích ngược `phishing-01-clue-1/2/3`).

---

### 2.2. CD-02: IAM Session Manager (Thay thế UrlScanner)
- **Cơ chế cũ:** Mượn tạm công cụ soi URL của CD-01.
- **Thiết kế mới (5 khu vực quản trị phiên & danh tính):**
  1. **Tab 1 — Giám sát Phiên (Session Monitor):** Danh sách phiên `S-01` đến `S-04`. Phát hiện phiên bất thường từ Tor Exit Node `185.220.101.5` (`S-03`, `S-04`). Cho phép thu hồi riêng từng phiên truy cập. Phạt điểm nếu thu hồi nhầm máy trạm hợp lệ của nhân viên (`S-01`, `S-02`).
  2. **Tab 2 — Dòng thời gian MFA Fatigue:** Phân tích 25 yêu cầu push notification dồn dập lúc 02:00 sáng sau khi mật khẩu bị lộ trên Dark Web.
  3. **Tab 3 — Tổng quan Tài khoản (Account Overview):** Kiểm tra vai trò Kế toán viên của Minh (`NT-ACC-021`).
  4. **Tab 4 — Biện pháp Khắc phục (Remediation Actions):** Bắt buộc kích hoạt Xác thực mã số (Number Matching MFA) để chặn đứng đòn MFA Fatigue và buộc đổi mật khẩu tài khoản.
- **Thang điểm:** 100 điểm.
- **Bằng chứng tạo lập:** `EV-CD02-ACCOUNT-COMPROMISE` (và tương thích ngược `url_scanner_punycode`, `url_scanner_ssl`).

---

### 2.3. CD-03: PBX VoIP Inspector (NexaPhone Voice Forensics)
- **Cơ chế cũ:** Chỉ tương tác lấy toast thông báo.
- **Thiết kế mới (4 khu vực phân tích cuộc gọi & đối chiếu lịch trình):**
  1. **Tab 1 — Cuộc gọi Đến (Incoming Call):** Phân tích bản ghi âm cuộc gọi mạo danh Phó Tổng Giám Đốc thúc ép chuyển tiền khẩn cấp 50.000 USD.
  2. **Tab 2 — Nhật ký Định tuyến SIP (SIP Routing Trace):** Bóc tách chặng cuộc gọi, phát hiện Caller ID `+84 24 3999 8888` nội bộ bị chèn từ SIP Trunk quốc tế ảo của nhà mạng lạ bên ngoài (Caller ID Spoofing).
  3. **Tab 3 — Đối chiếu Lịch trình Ngoài Băng (Executive Schedule):** Kiểm tra chéo lịch trình bay thực tế, chứng minh Phó TGĐ đang ngồi trên chuyến bay quốc tế VN384 (ở độ cao 10.000m, không hề thực hiện cuộc gọi).
  4. **Tab 4 — Hành động Xác minh (Actions):** Chặn cuộc gọi, thông báo cảnh báo toàn công ty về thủ đoạn Voice Phishing (Vishing).
- **Thang điểm:** 100 điểm.
- **Bằng chứng tạo lập:** `EV-CD03-VISHING-SPOOFING`.

---

### 2.4. CD-04: Wi-Fi Spectrum Scanner & Wireshark Packet Analyzer
- **Cơ chế cũ:** Xem danh sách gói tin mẫu.
- **Thiết kế mới (2 công cụ tích hợp trong 1):**
  1. **Công cụ 1 — Khảo sát Phổ Wi-Fi (Spectrum Scanner):** So sánh `AP-01` (Chính thức, WPA3-Enterprise, -65dBm) với `AP-02` (Rogue AP / Evil Twin, Mạng mở không mã hóa Open, tín hiệu lạ cực mạnh -30dBm). Người chơi gắn cờ nhận diện Rogue AP.
  2. **Công cụ 2 — Bắt gói tin (Wireshark Packet Analyzer):** Hỗ trợ bộ lọc hiển thị `http.request.method == "POST"`. Bóc tách chi tiết gói tin TCP/HTTP.
  3. **Tab 3 — Giải mã Payload ASCII:** Đọc trực tiếp mật danh và mật khẩu `user=minh.test&pass=DemoPass123` truyền lộ thiên qua HTTP Cleartext.
  4. **Tab 4 — Khắc phục:** Ngắt kết nối mạng lạ, kích hoạt NexaVPN bảo vệ phiên truyền.
- **Thang điểm:** 100 điểm.
- **Bằng chứng tạo lập:** `EV-CD04-EVIL-TWIN-CLEARTEXT` (và tương thích ngược `packet_plaintext_credential`, `packet_rogue_bssid`).

---

### 2.5. CD-05: Incident Response Console (SOC War Room)
- **Cơ chế cũ:** Hộp thoại Sandbox 1 nút cách ly.
- **Thiết kế mới (4 bảng điều khiển ứng cứu khủng hoảng):**
  1. **Sub-console 1 — Incident Dashboard:** Theo dõi mức độ bùng phát của biến thể Ransomware mã hóa tệp tin `Invoice_Q4.pdf.exe`.
  2. **Sub-console 2 — Cô lập Mạng (Network Isolation):** Cách ly phân đoạn mạng nhiễm độc `VLAN 10` (Phòng Tài chính - Kế toán) mà vẫn bảo toàn mạng máy chủ trọng yếu `VLAN 30` duy trì hoạt động doanh nghiệp.
  3. **Sub-console 3 — Sandbox Phân tích Mã độc:** Cây tiến trình `explorer.exe` → `cmd.exe /c vssadmin.exe delete shadows /all /quiet`. Gắn cờ hành vi triệt hạ bản sao lưu bóng, tiêu diệt tiến trình mã độc và đưa tệp vào khu vực cách ly an toàn (Quarantine).
  4. **Sub-console 4 — Khôi phục Bản sao lưu (Backup Recovery):** Thẩm định mã băm SHA-256 giữa bản sao lưu trực tuyến bị nhiễm độc `BK-001` và bản sao lưu ngoại tuyến sạch `BK-002` (Offline Cold Storage). Kích hoạt khôi phục dữ liệu sạch.
- **Thang điểm:** 100 điểm.
- **Bằng chứng tạo lập:** `EV-CD05-RANSOMWARE-INCIDENT`.

---

## 3. KHẮC PHỤC TRIỆT ĐỂ LỖI GIAO DIỆN & TRÀN VIỀN (UI OVERFLOW)

### 3.1. Sửa lỗi tràn viền tại Mission Results Overlay (`_draw_mission_results`)
- **Nguyên nhân cũ:** Tiêu đề dài kèm tên chiến dịch được render trên 1 dòng đơn `KẾT QUẢ ĐIỀU TRA CHIẾN DỊCH: MÃ OTP CUỐI CÙNG`, đè vào Huy hiệu xếp hạng. Phần `"BÀI HỌC KINH NGHIỆM"` là chuỗi văn bản dài trên 160 ký tự không qua hàm ngắt dòng, đâm xuyên ra khỏi khung modal.
- **Khắc phục:**
  - Tiêu đề được chia thành 2 dòng rõ ràng:
    - Dòng 1: `KẾT QUẢ ĐIỀU TRA CHIẾN DỊCH` (màu Cyan, font header).
    - Dòng 2: `▶ {mission_name}` (màu Amber, font title).
  - Tích hợp hàm `wrap_text` cho phần `"HẬU QUẢ VẬN HÀNH THỰC TẾ"` và `"BÀI HỌC KINH NGHIỆM"` với độ rộng giới hạn `modal_w - 60`. Đảm bảo 100% không bao giờ tràn mép phải màn hình.

### 3.2. Cải tiến trường nhập liệu Đăng nhập & Đăng ký
- **Dán nội dung (`Ctrl+V` / `Cmd+V`):** Tích hợp qua `get_clipboard_text()` hỗ trợ cả WebAssembly (`platform.window.__last_pasted_text` và `platform.window.prompt`) cùng desktop clipboard (`ctypes` / `pygame.scrap`).
- **Chọn tất cả / Bôi đen (`Ctrl+A` / `Cmd+A`):** Kích hoạt trạng thái `field_selected_all`, hiển thị khung viền xanh nổi bật vùng chọn văn bản. Khi gõ phím mới hoặc nhấn Backspace/Delete, toàn bộ nội dung cũ được thay thế hoặc xóa tức thì.
- **Giữ phím xóa liên tục:** Kích hoạt cơ chế lặp phím của Pygame `pygame.key.set_repeat(300, 35)`.
- **Nút xóa nhanh `[✕]`:** Căn chỉnh z-index trong danh sách controls để luôn nhận diện click chuột trước hộp thoại bao ngoài.

### 3.3. Đồng bộ Dữ liệu Bền vững & Trạng thái Đăng nhập
- Điểm số RPG 2D gửi qua endpoint `/sessions/rpg/complete`, cập nhật đồng thời `GameSession` và `PlayerProgress` trong database SQLite `database/cyberguard.db`.
- Thống kê hoàn thành chiến dịch, bảng xếp hạng và hồ sơ đặc vụ được lưu trữ vĩnh viễn, không bị mất khi F5 hay reload trình duyệt.
- Đóng gói toàn bộ mã nguồn mới nhất vào gói WebAssembly `game/build/web` bằng lệnh `deployment/build_web.py`.

---

## 4. KẾT QUẢ KIỂM THỬ TỰ ĐỘNG

Chạy toàn bộ test suite dự án bằng lệnh:
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

**Kết quả:**
- `tests/test_minigames_redesign.py`: **5/5 PASSED** (Kiểm tra độc lập chu trình 5 minigame, tính điểm và bằng chứng).
- `tests/test_campaign_hud_isolation.py`: **8/8 PASSED** (Kiểm tra cách ly NPC, Prop, Dialogue của 5 chiến dịch).
- `tests/test_rpg_campaigns.py`: **6/6 PASSED** (Kiểm tra hành trình điều tra CD-01 đến CD-05).
- `tests/test_system_e2e.py`: **5/5 PASSED** (Kiểm tra E2E luồng Auth, Session, RPG, Profile, Leaderboard).
- **Toàn bộ hệ thống:** **85/85 tests PASSED (100%)**.
