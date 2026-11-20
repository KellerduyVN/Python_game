# BÁO CÁO KIỂM TOÁN VÀ KHẮC PHỤC BẢN SẮC NỘI DUNG CHIẾN DỊCH (CAMPAIGN CONTENT AUDIT)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày thực hiện:** 21-11-2026 (ICT)  
**Phạm vi:** Kiểm toán độc lập toàn bộ nội dung kịch bản, bối cảnh, NPC, đạo cụ và chuỗi nhiệm vụ điều tra từ CD-01 đến CD-05 trong chế độ nhập vai 2D RPG.

---

## 1. TỔNG QUAN NGUYÊN NHÂN GỐC TRƯỚC VÀ SAU KHI SỬA

| Lỗi phát hiện | File / Module | Nguyên nhân gốc rễ xác định | Phạm vi ảnh hưởng | Trạng thái khắc phục |
|---|---|---|---|---|
| **CD-02 trùng nội dung CD-01** | `game/rpg/scene.py`, `game/rpg/world.py` | CD-02 dùng chung phòng `office` với CD-01 mà không dọn dẹp đạo cụ. Đạo cụ `desk_minh` (NexaMail Forensics của CD-01) nằm tại x=780 trùng vị trí Minh (x=820), khiến người chơi bấm [E] mở nhầm email inspector của CD-01. Bàn SOC Terminal (URL Scanner) đặt xa tại x=1320 không có chỉ dẫn nhiệm vụ rõ ràng. | Gameplay CD-02 bị nhầm lẫn thành bản sao của CD-01 | **ĐÃ KHẮC PHỤC** · Cô lập đạo cụ theo campaign; tách biệt `soc_terminal` mở URL Scanner soi Punycode/SSL; Minh cung cấp log MFA Fatigue; không mở nhầm email CD-01. |
| **CD-02 kẹt tương tác NPC** | `game/rpg/scene.py` | Kiểm tra điều kiện cứng `current_objective_idx == 1` trong callback `_on_minh_talked_cd02`. Hitbox của bàn làm việc `desk_minh` (rộng 140px) chiếm ưu tiên khoảng cách tương tác so với Minh, khiến phím [E] kích hoạt máy trạm thay vì nói chuyện với Minh. | Người chơi không thể tiếp cận hoặc tiếp tục kịch bản với Minh | **ĐÃ KHẮC PHỤC** · Chuyển điều kiện kiểm tra sang `target_npc == "minh"`, dời Minh sang x=750 và điều chỉnh hitbox tương tác NPC luôn ưu tiên đối thoại. |
| **CD-03 không tương tác được Trang** | `game/rpg/scene.py`, `game/rpg/world.py` | `_setup_cd03_mission` không chuyển sang phòng tiếp tân (`corridor`), mà đặt Trang tại x=480 trong văn phòng `office`. Kịch bản đối thoại cũ điều hướng người chơi quay lại gặp Linh (`_on_trang_talked_cd03` trỏ sang Linh ở objective 2), nhưng Trang không có công cụ điều tra xác minh độc lập riêng. | Người chơi không hoàn thành được tiến trình kịch bản CD-03 | **ĐÃ KHẮC PHỤC** · Chuyển CD-03 sang sảnh hành lang `corridor`, Trang đứng tại x=450; bổ sung 2 đạo cụ xác minh độc lập: Bàn Lễ tân (Tổng đài NexaPhone PBX Caller ID) và Trạm Xác minh Lịch trình Ban Điều Hành (Executive Schedule Terminal). |
| **CD-03 hiển thị sai NPC Linh** | `game/rpg/scene.py` | Dòng 154-156 trong `_setup_cd03_mission` tạo thủ công `linh = NPC("linh", ...); self.npc_mgr.add_npc(linh)`. Linh bị spawn vào CD-03 dù sự cố mạo danh lãnh đạo diễn ra tại khu vực Lễ tân/Vận hành của Trang. | Ô nhiễm nhân vật, làm sai lệch logic bối cảnh | **ĐÃ KHẮC PHỤC** · Loại bỏ hoàn toàn việc tạo NPC Linh trong CD-03. Chỉ duy nhất Quản lý Trang xuất hiện trong CD-03. |
| **CD-04 trùng gameplay CD-01** | `game/rpg/scene.py`, `game/rpg/world.py` | CD-04 thiếu chuỗi nhiệm vụ mạng không dây chuyên biệt; cửa thông về phòng làm việc vẫn chứa các đạo cụ cũ; tương tác bàn lễ tân chỉ đơn thuần mở công cụ mà không có đối chiếu BSSID mạng giả mạo. | CD-04 thiếu bản sắc Evil Twin / Packet Analysis | **ĐÃ KHẮC PHỤC** · Thiết lập chuỗi nhiệm vụ phân tích mạng riêng: Huy cảnh báo AP lạ -> Quét trạm BSSID phát hiện Evil Twin -> Bắt gói tin Plaintext HTTP qua Packet Analyzer -> Thu hồi mạng và kích hoạt VPN. |
| **Lỗi phím [J] và xung đột HUD / Threat Level** | `game/rpg/scene.py`, `game/rpg/quest.py`, `game/rpg/threat.py` | Phím [J] chỉ gán `is_journal_open = True` mà không toggle đóng mở. Vị trí Quest Tracker (top-left, box_w=420) và Threat Meter (top-right, x=880) bị cố định, khi màn hình co giãn hoặc canvas Pygbag co lại, chữ nhiệm vụ bị vẽ đè lên thanh Threat Level. Khi mở modal, HUD vẫn bị vẽ nền phía dưới gây lẫn lộn. | Giao diện HUD và Quest Journal bị chèn ép, lẫn lộn thông tin | **ĐÃ KHẮC PHỤC** · Phím [J] toggle bật/tắt chuẩn xác. Khóa ẩn HUD tracker và Threat Meter khi có bất kỳ modal nào mở. Tính toán `max_width` tự động, giữ khoảng cách tối thiểu >400px giữa Tracker và Threat Meter. Bổ sung nút bấm chuột chuyên dụng trên thanh HUD đáy cho Pygbag. |

---

## 2. MA TRẬN PHÂN BỔ BỐI CẢNH, NPC VÀ ĐẠO CỤ THEO TỪNG CHIẾN DỊCH

Để loại bỏ triệt để hiện tượng trùng lặp và xung đột, kiến trúc đã chuẩn hóa phân vùng độc lập (Campaign Isolation):

| Chiến dịch | Tên chủ đề | Phòng / Bối cảnh | Danh sách NPC hợp lệ | Đạo cụ tương tác chuyên biệt | Công cụ / Minigame |
|---|---|---|---|---|---|
| **CD-01** | Chiếc Email Bí Ẩn | `office` (Văn phòng Điều hành) & `server_room` | `linh` (x=240), `minh` (x=820), `huy` (x=820 trong server) | `desk_linh`, `desk_minh`, `soc_terminal`, `door_to_server` | NexaMail Forensics (Email Header Inspector) |
| **CD-02** | Tài Khoản Bị Đe Dọa | `office` (Văn phòng Điều hành) | `linh` (x=240), `minh` (x=750) *(Tuyệt đối không có Trang, Huy)* | `desk_linh`, `desk_minh` (MFA Workstation), `soc_terminal` | NexaScan URL & Homograph Scanner (Punycode / Self-Signed SSL) |
| **CD-03** | Kẻ Giả Danh (Pretexting) | `corridor` (Sảnh Lễ tân & Vận hành) | `trang` (x=450) *(Tuyệt đối KHÔNG CÓ Linh, Minh, Huy)* | `reception_desk` (NexaPhone PBX Console), `exec_schedule_terminal` | Tổng đài NexaPhone Call Log & Executive Schedule Verification |
| **CD-04** | Mạng Wi-Fi Nguy Hiểm | `corridor` (Sảnh Tiếp khách) | `huy` (x=400) *(Tuyệt đối không có Linh, Minh, Trang)* | `ap_scanner_terminal` (Wi-Fi BSSID Scanner), `reception_desk` | NexaSniff Packet Analyzer (HTTP Plaintext Capture) |
| **CD-05** | Khủng Hoảng Dữ Liệu | `server_room` (Trung tâm Dữ liệu) | `huy` (x=820) *(Tuyệt đối không có Linh, Minh, Trang)* | `rack_1` (Core Alpha), `rack_2` (Backup Beta), `desk_huy` | Malware Sandbox (File Quarantine) |

---

## 3. CHI TIẾT KHÁC BIỆT GAMEPLAY VÀ BẰNG CHỨNG GIỮA CD-01, CD-02 VÀ CD-04

### 3.1. CD-01: Phishing Email & Spoofing
- **Bối cảnh:** Bàn kế toán của Minh nhận thư mạo danh CEO đòi OTP.
- **Minigame:** `EmailHeaderInspector` phân tích Return-Path, SPF Fail, DKIM None.
- **Bằng chứng thu thập:**
  1. `phishing-01-clue-1`: Người gửi thực tế (Return-Path `account-notice@external-mail-sender.top`).
  2. `phishing-01-clue-2`: Xác thực SPF/DKIM thất bại (IP 194.26.29.11).
  3. `phishing-01-clue-3`: Tên miền giả mạo & áp lực thời gian 15 phút.
  4. `phishing-01-log-ip`: Nhật ký IP lạ truy cập cổng xác thực SSO.
- **Quyết định cuối:** Báo cáo thư và chặn miền giả mạo (`phishing-01-review`).

### 3.2. CD-02: Account Security & Credential Leak
- **Bối cảnh:** Danh sách tài khoản bị lộ lọt trên Dark Web; Minh bị spam thông báo xác thực MFA dồn dập (MFA Fatigue).
- **Minigame:** `UrlScanner` phân tích cổng đăng nhập SSO giả mạo.
- **Bằng chứng thu thập:**
  1. `account-01-mfa-fatigue`: Nhật ký Spam hơn 25 yêu cầu xác thực push MFA gửi tới điện thoại nạn nhân.
  2. `url_scanner_punycode`: Ký tự đồng hình Cyrillic U+0430 (`xn--nextech-8fg.vn`) giả mạo thương hiệu.
  3. `url_scanner_ssl`: Chứng chỉ SSL tự ký (Self-Signed TLS Certificate) không thuộc CA tin cậy.
- **Quyết định cuối:** Thu hồi phiên lạ và đặt lại thông tin xác thực, kích hoạt khóa FIDO2 Hardware Token (`account-01-review`).

### 3.3. CD-04: Network Defense & Evil Twin AP
- **Bối cảnh:** Điểm truy cập Wi-Fi lạ tại sảnh tiếp khách phát sóng trùng tên `NexaTech_Guest` với cường độ mạnh bất thường.
- **Minigame:** `PacketAnalyzer` bắt gói tin mạng HTTP không mã hóa.
- **Bằng chứng thu thập:**
  1. `wifi-01-rogue-ap-log`: Nhật ký BSSID của trạm phát sóng lạ tại sảnh hành lang.
  2. `packet_rogue_bssid`: Điểm phát BSSID `00:14:22:01:23:45` không nằm trong danh mục AP nội bộ.
  3. `packet_plaintext_credential`: Gói tin POST `/api/login` truyền mật khẩu dạng Plaintext qua HTTP.
- **Quyết định cuối:** Ngắt kết nối mạng lạ và bật VPN toàn diện (`wifi-01-review`).

---

## 4. KẾT QUẢ KIỂM TOÁN TỔNG THỂ

- **Phân loại kết quả:** `VERIFIED`
- **100% test tự động:** 80/80 test PASS hoàn toàn không có lỗi (bao gồm 8 test kiểm toán cô lập campaign và độc lập HUD mới).
- **Tính toàn vẹn:** CD-01 được bảo toàn nguyên vẹn 100%, không bị ảnh hưởng bởi quá trình tái cấu trúc CD-02, CD-03 và CD-04.
