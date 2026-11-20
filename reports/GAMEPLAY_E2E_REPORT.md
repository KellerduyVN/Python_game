# BÁO CÁO KIỂM THỬ GAMEPLAY TOÀN DIỆN (END-TO-END GAMEPLAY AUDIT)
## CHẾ ĐỘ NHẬP VAI 2D RPG & MÔ PHỎNG CHIẾN THUẬT CYBERGUARD

**Dự án:** CyberGuard: Digital Defense  
**Branch:** `feature/rpg-2.0`  
**Ngày lập:** 20/11/2026  
**Phạm vi:** Toàn bộ 5 chiến dịch bảo mật (CD-01 đến CD-05), cơ chế điều khiển, chuyển phòng, tương tác NPC, Minigames và hệ thống nhiệm vụ.

---

## 1. TỔNG QUAN TRẢI NGHIỆM NGƯỜI CHƠI (USER JOURNEY)

Luồng chuyển đổi tổng thể của trò chơi từ khi mở ứng dụng đến khi hoàn thành các thử thách bảo mật:

```mermaid
flowchart TD
    A["Khởi động Game (Startup State Machine)"] --> B["Đăng Nhập / Đăng Ký (Dual-Identity Auth)"]
    B --> C["Menu Chính (Main Menu)"]
    C --> D{"Lựa Chọn Chế Độ"}
    D -->|Chế độ Cũ| E["Mô Phỏng Văn Bản (Simulation Mode)"]
    D -->|Chế độ Mới| F["Thế Giới 2D RPG (RPG Mode Scene)"]
    F --> G["Lựa Chọn Chiến Dịch (Campaign Briefing)"]
    G --> H["Văn Phòng SOC / Phòng Máy Chủ"]
    H --> I["Tương Tác NPC & Thu Thập Manh Mối"]
    I --> J["Minigames Phân Tích Kỹ Thuật"]
    J --> K["Hội Ý / Phân Tích Evidence Board"]
    K --> L["Bảng Ra Quyết Định Khẩn Cấp"]
    L --> M["Màn Hình Đánh Giá (CIA Triad & Rank)"]
    M --> N["Tự Động Mở Khóa Chiến Dịch Kế Tiếp"]
    N --> C
```

---

## 2. AUDIT CHI TIẾT 5 CHIẾN DỊCH BẢO MẬT (CD-01 ĐẾN CD-05)

### 2.1. Chiến Dịch 01: Chiếc Email Bí Ẩn (Phishing & Credential Harvesting)
- **Bối cảnh:** Nhân viên kế toán Minh nhận được email mạo danh Ban Giám Đốc yêu cầu xác minh tài khoản khẩn cấp bằng mã OTP.
- **Tiến trình nhiệm vụ (Quest Stages):**
  1. *Khởi đầu:* Gặp Mentor Linh tại khu vực lễ tân/văn phòng SOC để tiếp nhận nhiệm vụ.
  2. *Điều tra hiện trường:* Di chuyển đến bàn làm việc của Minh (`desk_minh`).
  3. *Khai thác bằng chứng:* Mở giao diện **NexaMail Forensics** phân tích email header:
     - Phát hiện Return-Path: `account-notice@external-mail-sender.top`.
     - Kết quả SPF/DKIM: `Fail (IP 194.26.29.11 not in SPF)`.
     - Tên miền giả mạo: `nexatech-portal-verify.biz`.
  4. *Di chuyển sang phòng máy chủ:* Đi qua cửa kết nối 2 chiều (`door_to_server` $\leftrightarrow$ `door_to_office`).
  5. *Báo cáo Trưởng phòng SOC:* Gặp Huy tại phòng máy chủ để đối chiếu nhật ký truy cập mạng.
  6. *Kích hoạt phản ứng khẩn cấp:* Chuông báo động SOC vang lên, đèn chuyển sang sắc đỏ cảnh báo.
  7. *Ra quyết định (Decision):* Chọn *"Báo cáo thư và chặn miền giả mạo"* $\rightarrow$ Nhận điểm Hạng A/S, CIA Triad được bảo toàn trọn vẹn.

### 2.2. Chiến Dịch 02: Tài Khoản Bị Đe Dọa (Account Takeover & MFA Fatigue)
- **Bối cảnh:** Minh liên tục bị spam thông báo xác thực 2 lớp (MFA Push Notification) lúc nửa đêm; tài khoản có nguy cơ bị chiếm quyền qua Dark Web dump.
- **Tiến trình nhiệm vụ:**
  1. *Hội ý chuyên môn:* Gặp Linh để nghe thông báo về đợt rò rỉ dữ liệu Credential Stuffing từ Dark Web.
  2. *Lắng nghe nạn nhân:* Đến bàn làm việc của Minh, tìm hiểu hiện tượng MFA Fatigue.
  3. *Phân tích kỹ thuật:* Tương tác với `soc_terminal`, kích hoạt **URL Scanner**:
     - Phát hiện IP đăng nhập bất thường từ Đông Âu.
     - Phát hiện User-Agent tự động hóa bot.
  4. *Ra quyết định:* Kích hoạt vô hiệu hóa phiên truy cập, đổi mật khẩu và chuyển đổi phương thức xác thực sang FIDO2/Hardware Token.

### 2.3. Chiến Dịch 03: Kẻ Giả Mạo Xuất Hiện (Social Engineering & Impersonation)
- **Bối cảnh:** Lễ tân Trang nhận cuộc gọi từ người tự xưng là cán bộ Cục An Ninh Mạng yêu cầu cung cấp danh sách tài khoản quản trị hệ thống.
- **Tiến trình nhiệm vụ:**
  1. *Tiếp nhận tin báo:* Gặp Trang tại quầy lễ tân để nghe lại đoạn ghi âm cuộc gọi mạo danh (Vishing).
  2. *Xác minh chéo:* Gặp Linh kiểm tra quy trình công tác chính thống và lịch làm việc của cơ quan chức năng.
  3. *Bằng chứng thu được:* Kẻ xấu tạo áp lực thời gian, không có giấy giới thiệu, số điện thoại spoofing VoIP.
  4. *Ra quyết định:* Lập biên bản sự cố, từ chối cung cấp dữ liệu qua điện thoại và báo cáo cơ quan công an theo đúng quy chuẩn SOC.

### 2.4. Chiến Dịch 04: Mạng Wi-Fi Nguy Hiểm (Evil Twin & Rogue AP)
- **Bối cảnh:** Phát hiện một điểm phát sóng Wi-Fi có tên trùng với mạng nội bộ văn phòng `NexaTech_Internal_5G` nhưng không yêu cầu 802.1X.
- **Tiến trình nhiệm vụ:**
  1. *Cảnh báo từ kỹ sư mạng:* Gặp Huy tại phòng máy chủ, nhận diện nguy cơ tấn công Man-in-the-Middle (MitM).
  2. *Phân tích gói tin:* Đến bàn quầy lễ tân (`reception_desk`), khởi chạy **Packet Analyzer**:
     - Bắt gặp địa chỉ MAC giả mạo (Rogue BSSID `00:11:22:33:44:55`).
     - Phát hiện luồng traffic HTTP truyền thông tin đăng nhập ở dạng văn bản thuần (Plaintext HTTP credentials).
  3. *Ra quyết định:* Sử dụng WIDS/WIPS ngắt kết nối trạm phát lậu, phát thông báo an ninh nội bộ và siết chặt chính sách 802.1X Certificate-based.

### 2.5. Chiến Dịch 05: Khủng Hoảng Dữ Liệu (Ransomware LockBit Outbreak)
- **Bối cảnh:** Máy chủ chia sẻ tệp kế toán xuất hiện các tệp tin có đuôi mở rộng `.locked`, nghi vấn đợt tấn công Ransomware LockBit 3.0.
- **Tiến trình nhiệm vụ:**
  1. *Báo động đỏ:* Huy phát tín hiệu khẩn cấp toàn trung tâm dữ liệu.
  2. *Phân tích hộp cát:* Tương tác với tủ máy chủ `rack_1`, khởi động **Malware Sandbox**:
     - Phân tích file thực thi giả dạng tài liệu `HoaDon_Thang11.pdf.exe`.
     - Quan sát hành vi độc hại: Gọi lệnh `vssadmin delete shadows` nhằm tiêu hủy bản sao lưu cục bộ và liên lạc với C2 server qua TOR.
  3. *Phản ứng khẩn cấp:* Kích hoạt công tắc báo động SOC, ngắt kết nối mạng máy chủ bị nhiễm.
  4. *Ra quyết định:* Cách ly phân đoạn mạng bị ảnh hưởng, không trả tiền chuộc, khôi phục dữ liệu từ Cold Backup/Offsite Backup đã kiểm tra toàn vẹn.

---

## 3. ĐÁNH GIÁ CƠ CHẾ ĐIỀU KHIỂN VÀ HỆ THỐNG GIAO DIỆN (UI/UX)

### 3.1. Hệ thống di chuyển và va chạm (Movement & Collision)
- Cơ chế bàn phím:
  - `A` / `D` hoặc `Mũi tên Trái` / `Phải`: Di chuyển ngang với vận tốc mượt mà.
  - `Shift`: Kích hoạt chạy nhanh (Sprint) tăng 1.6x tốc độ di chuyển.
  - `E`: Phím tương tác đa năng với NPC và đồ vật trong phạm vi bán kính (Interaction Radius: 80px).
- Hộp va chạm AABB: Ngăn chặn hoàn toàn việc nhân vật đi xuyên qua tường hoặc lọt ra ngoài ranh giới bản đồ (clamped boundaries: `[50, 1550]`).

### 3.2. Chuyển phòng hai chiều mượt mà (Bidirectional Room Transitions)
- Đã khắc phục lỗi đi vào phòng máy chủ nhưng không thể quay trở lại văn phòng SOC:
  - `door_to_server` (tọa độ $X \approx 1500$) $\leftrightarrow$ `door_to_office` ($X \approx 100$).
  - `door_to_corridor` $\leftrightarrow$ `door_to_office_2`.
  - Vị trí spawn sau khi chuyển phòng được tinh chỉnh cách cửa 60px để người chơi không bị kẹt trong vòng lặp chuyển cảnh (transition loop).

### 3.3. Thanh điều khiển phía dưới màn hình (Bottom HUD Controls)
Nhằm hỗ trợ tối đa cho người chơi trên WebAssembly (vốn thao tác chuột nhiều hơn phím tắt), giao diện đã tích hợp các nút bấm cố định tại chân trang:
- `[⚖ RA QUYẾT ĐỊNH]`: Nút bấm nổi bật (Highlight Vàng/Cam) khi người chơi đã thu thập đủ tối thiểu 2 bằng chứng. Bấm vào lập tức mở modal ra quyết định chiến lược.
- `[📋 NHIỆM VỤ]`: Mở sổ tay nhiệm vụ (Quest Journal).
- `[🔍 BẰNG CHỨNG]`: Mở bảng liên kết bằng chứng (Evidence Board).
- `[ESC] VỀ MENU`: Nút bấm góc phải cho phép thoát game an toàn về màn hình chính.

### 3.4. Chống lỗi Ghost Input khi mở Modal
- Khi bất kỳ hộp thoại nào đang mở (Dialogue Modal, Minigame Modal, Quest Journal, Decision Modal, Mission Results Overlay), cờ trạng thái `self.modal_open = True` được kích hoạt.
- Toàn bộ vector vận tốc của nhân vật bị gán về $0$, khóa nhận input bàn phím di chuyển. Người chơi không còn bị hiện tượng vừa đọc đối thoại vừa trôi nhân vật ngoài ý muốn.

### 3.5. Chuyển đổi chiến dịch tự động (Seamless Campaign Progression)
- Tại `game/main.py` hàm `_on_rpg_return()`: Sau khi người chơi hoàn thành màn chơi RPG và trở về menu chiến dịch, hệ thống tự động gọi API làm mới danh sách chiến dịch, phát hiện chiến dịch mới mở khóa và tự động chọn (auto-focus) vào chiến dịch mới đó. Người chơi chỉ cần nhấn một phím để tiếp tục hành trình mà không bị gián đoạn.

---

## 4. KẾT LUẬN

Trải nghiệm Gameplay 2D RPG của CyberGuard đã hoàn thiện, mượt mà, đậm chất bảo mật thông tin (Cybersecurity Operations), kết hợp hài hòa giữa yếu tố giải trí giáo dục và tính chuyên môn kỹ thuật cao.
