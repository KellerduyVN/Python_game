# ĐỀ XUẤT TÁI THIẾT KẾ NỘI DUNG TOÀN DIỆN 5 CHIẾN DỊCH (CONTENT REDESIGN PROPOSAL)

**Dự án:** CyberGuard: Digital Defense  
**Tài liệu:** Đề xuất thiết kế cấp cao (Conceptual Blueprint & Curriculum Design)  
**Mục tiêu:** Xây dựng lại hệ thống nội dung 5 chiến dịch thành một câu chuyện an ninh mạng xuyên suốt, có chiều sâu, tăng cường tính suy luận và tạo bản sắc độc lập cho từng màn chơi.

---

## 1. CỐT TRUYỆN XUYÊN SUỐT: CHIẾN DỊCH TẤN CÔNG CỦA NHÓM APT "APEX SHADOW"

Thay vì 5 vụ việc nhỏ lẻ, rời rạc không liên quan, toàn bộ 5 chiến dịch sẽ được kết nối thành **một chuỗi tấn công có chủ đích (Advanced Persistent Threat - APT)** của nhóm hacker khét tiếng mang bí danh **"Apex Shadow"** nhắm vào tập đoàn công nghệ NexaTech:

```
[CD-01: BƯỚC ĐẦU ĐỘT NHẬP]
Kẻ tấn công gửi email lừa đảo (Phishing) nhắm vào Kế toán Minh để dò mật khẩu.
                           │
                           ▼
[CD-02: VƯỢT RÀO XÁC THỰC]
Có mật khẩu từ Dark Web, kẻ tấn công spam MFA liên tục (MFA Fatigue) để ép Minh phê duyệt.
                           │
                           ▼
[CD-03: THAO TÚNG ĐƯỜNG DÂY]
Bị chặn MFA, nhóm APT chuyển sang gọi điện mạo danh Phó TGĐ (Vishing) ép Lễ tân Trang chuyển tiền.
                           │
                           ▼
[CD-04: ĐÓN LÕNG NGOẠI VI]
Kẻ tấn công cắm trạm Wi-Fi giả (Evil Twin) tại sảnh tiếp khách để bắt lén gói tin của nhân viên di động.
                           │
                           ▼
[CD-05: TẤN CÔNG HỦY DIỆT CUỐI CÙNG]
Kế hoạch thất bại toàn tập, nhóm APT tung mã độc Ransomware nhằm xóa sạch nhật ký và tống tiền NexaTech!
```

---

## 2. LỘ TRÌNH ĐÀO TẠO THEO BẬC THANG NHẬN THỨC (PEDAGOGICAL PROGRESSION)

| Chiến dịch | Cấp độ tư duy Bloom | Mục tiêu học tập cốt lõi | Kỹ năng thực hành đạt được |
| :--- | :--- | :--- | :--- |
| **CD-01** | *Remember & Understand* (Nhận biết) | Nhận diện dấu hiệu lừa đảo cơ bản trong email và kỹ thuật giả mạo địa chỉ gửi. | Phân tích Email Header: Return-Path vs From; Kiểm tra SPF & DKIM record. |
| **CD-02** | *Apply & Analyze* (Vận dụng & Phân tích) | Hiểu cơ chế xác thực đa yếu tố và cách thức kẻ tấn công khai thác tâm lý người dùng. | Quản trị phiên SSO: Phân tích IP lạ, thu hồi Token phiên, triển khai Number Matching MFA. |
| **CD-03** | *Evaluate* (Đánh giá & Phản biện) | Nhận diện đòn thao túng tâm lý uy quyền và thực hiện quy trình xác minh đa kênh. | Nhận diện Caller ID Spoofing; Thực hiện Out-of-band Verification đối chiếu chéo. |
| **CD-04** | *Analyze & Troubleshoot* (Phân tích hạ tầng) | Đánh giá an toàn đường truyền mạng không dây và rủi ro rò rỉ dữ liệu HTTP. | Phân tích BSSID sóng Wi-Fi; Sử dụng bộ lọc bắt gói tin Wireshark; Kích hoạt VPN. |
| **CD-05** | *Synthesize & Respond* (Ứng cứu toàn diện) | Thực thi trọn vẹn quy trình ứng cứu sự cố an ninh mạng (NIST SP 800-61r2). | Cô lập phân đoạn mạng VLAN; Phân tích hành vi tệp thực thi PE; Khôi phục từ Cold Backup. |

---

## 3. THIẾT KẾ CHI TIẾT TỪNG CHIẾN DỊCH TÁI CẤU TRÚC

### 3.1. CD-01: Chiếc Email Bí Ẩn (REWORK / REFINE)
- **Bối cảnh:** Phòng làm việc SOC (`office`) $\rightarrow$ Phòng máy chủ (`server_room`).
- **Nâng cấp Gameplay:**
  - Thêm "nhiễu" vào công cụ `EmailHeaderInspector`: Bổ sung 4 trường header bình thường (`Message-ID`, `X-Mailer`, `Content-Type`, `Date`). Người chơi phải tự đọc và đánh dấu (checkbox) 2 trường bị giả mạo. Chọn sai trường sẽ bị trừ điểm điều tra.
  - Bổ sung **Đồng hồ đếm ngược 3 phút** trên màn hình tạo cảm giác cấp bách thật sự.

### 3.2. CD-02: Tài Khoản Bị Đe Dọa (REWRITE)
- **Bối cảnh mới:** Phòng Trung Tâm Giám Sát Danh Tính (`iam_monitoring_room`).
- **Minigame mới `IamSessionManager` (Bảng Quản Trị Danh Tính & Phiên):**
  - Màn hình hiển thị danh sách 4 phiên đăng nhập của Minh:
    1. Trình duyệt Chrome - Windows 11 - IP 14.162.x.x (Hà Nội, Hợp lệ).
    2. Ứng dụng Di động - iPhone 14 - IP 14.162.x.x (Hà Nội, Hợp lệ).
    3. Trình duyệt Firefox - Linux - IP 185.220.101.5 (Tor Exit Node, Độc hại).
    4. Yêu cầu Push MFA dồn dập (25 lần / 10 phút) từ IP Tor.
  - Người chơi phải chọn đúng dòng phiên số 3 & 4, sau đó nhấn lệnh `[REVOKE SESSION TOKEN]` và `[ENFORCE NUMBER MATCHING MFA]`.
- **Loại bỏ hoàn toàn công cụ `UrlScanner` khỏi chiến dịch này.**

### 3.3. CD-03: Kẻ Giả Danh (REWRITE TỪ ĐẦU)
- **Bối cảnh:** Tiền sảnh tiếp tân (`corridor`).
- **Minigame mới 1: `PbxVoipInspector` (Bảng Phân Tích Tổng Đài Điện Thoại):**
  - Khi nhấn vào Bàn Lễ tân, mở giao diện tổng đài VoIP:
    - Số hiển thị ngoài màn hình: `+84 24 3999 8888` (Đầu số nội bộ NexaTech).
    - Cổng SIP Signaling: Nhận diện cuộc gọi đến từ máy chủ SIP Trunking không xác thực ở Đông Âu (`sip.freepbx-relay.org`).
    - Người chơi phải click vào dòng định tuyến SIP để phát hiện dấu hiệu **Caller ID Spoofing**.
- **Minigame mới 2: `ExecutiveScheduleDossier` (Hồ Sơ Lịch Trình Lãnh Đạo):**
  - Mở lịch trình của Ban Giám Đốc: Hiển thị vé máy bay chuyến VN384 Hà Nội - Tokyo, trạng thái hiện tại: "Đang bay trên không phận quốc tế, không có kết nối điện thoại thoại thông thường".
- **Cây đối thoại phân nhánh:** Người chơi có thể chọn phương án nói với Trang: *"Bảo kẻ đó đọc mã định danh cán bộ nhân viên"*, kẻ lừa đảo sẽ lập tức cúp máy trong bối rối.

### 3.4. CD-04: Mạng Wi-Fi Nguy Hiểm (REWORK / EXPAND)
- **Bối cảnh mới:** Sảnh Chờ Khách Hàng / Không gian Quán Cafe (`guest_lounge`).
- **Minigame mới 1: `WifiSpectrumScanner` (Máy Đo Sóng Không Dây):**
  - Hiển thị danh sách các sóng Wi-Fi đang phát.
  - Người chơi so sánh:
    - Mạng 1: `NexaTech_Guest` | BSSID: `00:1A:2B:3C:4D:5E` | Cường độ: `-65dBm` | Chuẩn: `WPA3-Enterprise` (Hợp lệ).
    - Mạng 2: `NexaTech_Guest` | BSSID: `00:14:22:01:23:45` | Cường độ: `-30dBm` | Chuẩn: `Open (Không mã hóa)` (Rogue AP!).
- **Nâng cấp `PacketAnalyzer` (Mini-Wireshark có bộ lọc):**
  - Người chơi phải bấm vào ô tìm kiếm gõ hoặc chọn bộ lọc: `http.request.method == "POST"`.
  - Bảng sẽ lọc ra gói tin gửi mật khẩu, người chơi nhấp đúp vào gói tin để đọc chuỗi Hex/ASCII bị lộ.

### 3.5. CD-05: Khủng Hoảng Dữ Liệu (REWRITE HOÀN TOÀN)
- **Bối cảnh:** Phòng máy chủ trung tâm (`server_room`).
- **Thiết kế lại thành Quy trình 3 giai đoạn (3-Phase Incident Response):**
  - **Giai đoạn 1 (Cô lập mạng - 60s đếm ngược):** Còi báo động hú. Người chơi phải chạy ngay lại Tủ Switch mạng chính (`rack_1`), tương tác bảng điều khiển để kéo công tắc ngắt cổng VLAN 10 (Kế toán) khỏi Back-bone Network trước khi mã độc chạm tới CSDL chung.
  - **Giai đoạn 2 (Phân tích & Cách ly mã độc):** Chạy sang máy trạm phân tích, mở `MalwareSandbox`: Người chơi phải phát hiện 2 dấu hiệu: tệp đuôi kép `.pdf.exe` và hành vi gọi tiến trình con `vssadmin.exe delete shadows /all`. Người chơi chọn lệnh `[KILL PROCESS & QUARANTINE]`.
  - **Giai đoạn 3 (Khôi phục an toàn):** Chạy sang Tủ Rack 2 (`rack_2` - Backup Server). Kiểm tra bản sao lưu ngoại tuyến, nhấn nút kiểm tra chữ ký băm SHA-256 để đảm bảo bản sao lưu không bị nhiễm mã độc, sau đó bấm kích hoạt khôi phục sạch.

---

## 4. BẢNG PHÂN LOẠI HẠNG MỤC: GIỮ / NÂNG CẤP / VIẾT LẠI

| Thành phần hệ thống | Trạng thái hiện tại | Đề xuất hành động | Lý do kỹ thuật & sư phạm |
| :--- | :---: | :---: | :--- |
| **Technical Core & Engine** | Tốt, ổn định (80/80 test) | **GIỮ NGUYÊN (KEEP)** | Khung Pygame, WASM, Camera, Physics và API vận hành hoàn hảo. |
| **Chiến dịch CD-01** | Khá (82/100) | **NÂNG CẤP (REWORK)** | Giữ cấu trúc, bổ sung nhiễu header và timer 3 phút. |
| **Chiến dịch CD-02** | Yếu (58/100) | **VIẾT LẠI (REWRITE)** | Thay `UrlScanner` bằng `IamSessionManager`, bổ sung logic rò rỉ Dark Web. |
| **Chiến dịch CD-03** | Không đạt (48/100) | **VIẾT LẠI (REWRITE)** | Xây dựng mới minigame Tổng đài PBX và Lịch trình lãnh đạo. |
| **Chiến dịch CD-04** | Yếu (61/100) | **NÂNG CẤP (REWORK)** | Nâng cấp Wireshark tương tác và bổ sung màn quét phổ Wi-Fi. |
| **Chiến dịch CD-05** | Yếu (52/100) | **VIẾT LẠI (REWRITE)** | Thiết kế lại quy trình 3 pha ứng cứu sự cố, xóa bỏ lối chơi 15 giây. |
| **Simulation Mode DAGs** | Rập khuôn 100% | **VIẾT LẠI (REWRITE)** | Tách riêng DAG và nguồn log ứng dụng cho từng chủ đề trong `campaigns.json`. |
