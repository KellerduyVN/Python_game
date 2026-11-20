# BÁO CÁO SO SÁNH VÀ ĐỐI CHIẾU TOÀN DIỆN 5 CHIẾN DỊCH (CROSS-CAMPAIGN COMPARISON)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh kiểm toán:** `feature/rpg-2.0`  
**Ngày thực hiện:** 21/11/2026  
**Mục tiêu:** Đối chiếu mức độ khác biệt thực tế, bóc tách các điểm trùng lặp cấu trúc và công thức gameplay giữa 5 chiến dịch.

---

## 1. BẢNG SO SÁNH MA TRẬN 5 CHIẾN DỊCH (MASTER COMPARISON MATRIX)

| Tiêu chí | CD-01 | CD-02 | CD-03 | CD-04 | CD-05 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Chủ đề** | Email Phishing & Spoofing | Credential Leak & MFA Fatigue | Impersonation & Vishing | Evil Twin AP & Wi-Fi Sniffing | Ransomware & Incident Response |
| **2. Sự cố chính** | Email giả danh CEO đòi OTP trong 15 phút | Rò rỉ tài khoản Dark Web & Spam thông báo push MFA | Kẻ lừa đảo gọi điện xưng danh Phó TGĐ đòi 500tr | Wi-Fi giả mạo bẫy mật khẩu plaintext tại sảnh | Ransomware LockBit mã hóa tệp và xóa shadow copy |
| **3. Bối cảnh (Room)** | `office` $\rightarrow$ `server_room` | `office` (Trùng CD-01) | `corridor` | `corridor` (Trùng CD-03) | `server_room` |
| **4. NPC chính** | Linh (SOC Lead) & Minh (Kế toán) | Minh (Kế toán) | Trang (Lễ tân / Vận hành) | Huy (Kỹ thuật IT) | Huy (Kỹ thuật IT) |
| **5. NPC phụ** | Huy (IT Support tại Server Room) | Linh (Giao nhiệm vụ mở đầu) | *Không có (Độc diễn)* | *Không có (Độc diễn)* | *Không có (Độc diễn)* |
| **6. Vai trò người chơi** | Chuyên viên SOC điều tra Email | Chuyên viên SOC cảnh báo & soi URL | Chuyên viên SOC xác minh danh tính | Chuyên viên SOC quét sóng Wi-Fi | Chuyên viên SOC ứng cứu mã độc |
| **7. Quest chính** | Chiếc Email Bí Ẩn: Mã OTP Cuối Cùng | Tài Khoản Bị Đe Dọa: Rò Rỉ Mật Khẩu | Kẻ Giả Danh: Thao Túng Tâm Lý | Mạng Wi-Fi Nguy Hiểm: Điểm Phát Giả | Khủng Hoảng Dữ Liệu: Đương Đầu Ransomware |
| **8. Số Objective** | 6 mục tiêu | 4 mục tiêu | 4 mục tiêu | 4 mục tiêu | 3 mục tiêu |
| **9. Số lượng Bằng chứng** | 4 bằng chứng | 3 bằng chứng | 3 bằng chứng | 3 bằng chứng | 3 bằng chứng |
| **10. Công cụ / Minigame** | `EmailHeaderInspector` (Đầy đủ) | `UrlScanner` (Lệch chủ đề) | **KHÔNG CÓ (Trống rỗng)** | `PacketAnalyzer` (Bảng tĩnh) | `MalwareSandbox` (1 nút bấm) |
| **11. Hoạt động chính** | Soi Return-Path, SPF, chạy phòng server | Soi ký tự Cyrillic Punycode | Bấm [E] nhận 2 thông báo Toast | Bấm [E] nhận Toast, bấm 2 nút Wireshark | Bấm đúng 1 nút cách ly tệp |
| **12. Quyết định cuối** | Báo cáo & chặn miền giả mạo | Thu hồi phiên & đổi mật khẩu | Từ chối OTP & gọi lại nội bộ | Ngắt mạng lạ & kết nối VPN | Cô lập máy & giữ nguyên RAM |
| **13. Kiến thức đạt được** | Phân tích Header, SPF/DKIM | Nhận diện MFA Fatigue, Punycode | Out-of-band Verification, chống Vishing | Phân biệt BSSID, rủi ro HTTP | Quy trình Incident Response, giữ RAM |

---

## 2. PHÂN TÍCH MỨC ĐỘ TRÙNG LẶP VÀ RẬP KHUÔN (REPETITION AUDIT)

### 2.1. Trùng lặp không gian và tài nguyên đồ họa (Room & Asset Duplication)
- Cả 5 chiến dịch chỉ xoay quanh **3 phòng đồ họa duy nhất**: `office`, `corridor`, `server_room`.
  - CD-01 và CD-02 cùng diễn ra trong `office`.
  - CD-03 và CD-04 cùng diễn ra trong `corridor`.
  - CD-01 (nửa sau) và CD-05 cùng diễn ra trong `server_room`.
- Nhân vật Minh xuất hiện ở cả CD-01 và CD-02 với cùng tạo hình và trang phục.
- Nhân vật Huy xuất hiện ở cả CD-01, CD-04 và CD-05.

### 2.2. Trùng lặp vòng lặp thao tác (Formulaic Interaction Loop)
Cả 5 chiến dịch đều áp dụng chính xác một vòng lặp tuyến tính (Linear Scripted Loop):
$$\text{Start} \rightarrow \text{Talk NPC} \rightarrow \text{Walk to Prop} \rightarrow \text{Press [E]} \rightarrow \text{Press [D]} \rightarrow \text{Choose Safe Action} \rightarrow \text{Rank S (Win)}$$

Không có bất kỳ biến thể nào:
- Không có chiến dịch nào yêu cầu người chơi phải **lựa chọn giữa 2 hướng điều tra khác nhau**.
- Không có chiến dịch nào yêu cầu người chơi phải **giải câu đố logic (Puzzle Solving)**.
- Không có chiến dịch nào có **yếu tố thời gian đếm ngược thực tế (Real-time Timer Countdown)** đe dọa người chơi.

### 2.3. Trùng lặp công nghiệp trong Chế độ Mô phỏng (Simulation Mode Duplication)
Từ tệp `game/scenario_authoring.py`:
1. **Nguồn ứng dụng bằng chứng:** 100% 35 kịch bản đều gán cứng vào 3 ứng dụng: `NexaMail` (Bằng chứng 1), `Trình duyệt` (Bằng chứng 2), `Trung tâm bảo mật` (Bằng chứng 3).
   - *Hệ quả ngô nghê:* Khi điều tra Wi-Fi (CD-04), bằng chứng BSSID lạ lại xuất hiện trong ứng dụng... `NexaMail`!
   - Khi điều tra Ransomware (CD-05), cảnh báo mã hóa tệp lại xuất hiện trong... `NexaMail`!
2. **Cấu trúc đồ thị kịch bản (DAG):** Cả 5 chiến dịch có cấu trúc đồ thị chuyển tiếp giống hệt nhau:
   - Màn 1 rẽ 2 nhánh: An toàn (Màn 2) hoặc Chần chừ (Màn 3).
   - Màn 2 và 3 đều hội tụ về Màn 4.
   - Màn 4 chuyển tiếp sang Màn 5.
   - Màn 5 rẽ sang Màn 6 (Kiểm soát tốt) hoặc Màn 7 (Khắc phục theo dõi).
   - Không có bất kỳ đồ thị nhánh mở rộng nào độc lập cho từng tình huống an ninh cụ thể.

---

## 3. ĐÁNH GIÁ MỨC ĐỘ KHÁC BIỆT THỰC TẾ GIỮA CÁC CHIẾN DỊCH

Phân loại mức độ khác biệt trên thang 4 cấp độ:

| Cặp chiến dịch so sánh | Mức độ khác biệt | Nhận xét chi tiết từ góc nhìn người chơi |
| :--- | :---: | :--- |
| **CD-01 vs CD-02** | **THẤP** | Cùng phòng làm việc, cùng gặp Linh và Minh. CD-02 chỉ thay đổi nội dung text thoại sang MFA và đổi cửa sổ Email sang cửa sổ URL. Cảm giác như một phiên bản rút gọn của CD-01. |
| **CD-01 vs CD-03** | **TRUNG BÌNH** | Khác phòng và khác NPC, nhưng CD-03 bị mất hoàn toàn phần điều tra kỹ thuật (không có minigame), khiến trải nghiệm tụt dốc thê thảm. |
| **CD-03 vs CD-04** | **THẤP** | Cùng diễn ra tại Sảnh hành lang (`corridor`). Bàn lễ tân ở CD-03 là "Tổng đài điện thoại" thì sang CD-04 lại biến thành "Máy bắt gói tin Wireshark". |
| **CD-04 vs CD-05** | **TRUNG BÌNH** | Khác phòng, khác công cụ (`PacketAnalyzer` vs `MalwareSandbox`). Tuy nhiên, CD-05 kết thúc quá chóng vánh (1 cú click chuột) làm mất đi cảm giác một trận chiến lớn. |
| **CD-01 vs CD-05** | **TRUNG BÌNH** | CD-01 có sự chuyển đổi không gian và kịch tính hơn hẳn CD-05, dù CD-05 mang danh là chiến dịch ứng phó thảm họa máy chủ tối hậu. |

---

## 4. KẾT LUẬN VỀ TÍNH TOÀN VẸN CỦA TRÒ CHƠI

Hiện tại, CyberGuard **chưa phải là một trò chơi giáo dục an ninh mạng có 5 chiến dịch hoàn chỉnh và có chiều sâu**. Trò chơi thực chất là:
- **1 chiến dịch mẫu hoàn chỉnh và có đầu tư (CD-01)**.
- **4 kịch bản vệ tinh còn dang dở (CD-02, CD-03, CD-04, CD-05)** được lắp ghép vội vã dựa trên khung sườn của CD-01, trong đó CD-03 bị bỏ quên minigame và CD-05 bị rút ngắn quá mức.

Để trở thành một sản phẩm đào tạo an ninh mạng chất lượng cao, CyberGuard bắt buộc phải phá vỡ công thức rập khuôn này và trao cho mỗi chiến dịch một "linh hồn gameplay" (Core Mechanic) thực sự riêng biệt.
