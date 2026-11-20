# BÁO CÁO KIỂM TOÁN TRẢI NGHIỆM NGƯỜI CHƠI VÀ THIẾT KẾ UX/GAMEPLAY (GAMEPLAY EXPERIENCE AUDIT)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh kiểm toán:** `feature/rpg-2.0`  
**Ngày thực hiện:** 21/11/2026  
**Phương pháp:** Chơi thử nghiệm trực tiếp (Playtesting), quan sát hành vi người chơi, đo đạc thời gian hoàn thành và đánh giá tính tương tác thực chất.

---

## 1. TRẢI NGHIỆM TỪNG KHOẢNH KHẮC CỦA NGƯỜI CHƠI (MOMENT-TO-MOMENT GAMEPLAY)

Qua các lượt chơi thử nghiệm thực tế từ CD-01 đến CD-05, hành trình tâm lý và hành động của người chơi diễn ra như sau:

### 1.1. Thời lượng hoàn thành thực tế (Playtime Metrics)
- **CD-01:** Khoảng **2 phút 45 giây** (Có sự chuyển cảnh phòng máy chủ, đọc thoại, soi 3 header).
- **CD-02:** Khoảng **55 giây** (Nói chuyện Minh, bấm 2 nút soi URL).
- **CD-03:** Khoảng **22 giây** (Nói chuyện Trang, bấm [E] 2 lần nhận Toast).
- **CD-04:** Khoảng **1 phút 15 giây** (Nói chuyện Huy, bấm [E], mở Wireshark bấm 2 nút).
- **CD-05:** Khoảng **20 giây** (Nói chuyện Huy, bấm 1 nút trong Sandbox).
- **Tổng thời gian phá đảo cả 5 chiến dịch:** **Chưa đầy 6 phút!**
  > *Đánh giá:* Một trò chơi nhập vai giáo dục an ninh mạng có 5 chiến dịch lớn mà tổng thời lượng chỉ vỏn vẹn 6 phút là quá ngắn, chưa đủ thời gian để người học ghi nhớ kiến thức và thẩm thấu tình huống.

---

## 2. CÁC ĐIỂM NGHẼN TRẢI NGHIỆM VÀ LỖI THIẾT KẾ UX CỐT LÕI

### 2.1. Hội chứng "Bấm nút để thắng" (Click-to-Win Syndrome)
Đây là khiếm khuyết lớn nhất trong thiết kế trò chơi hiện tại:
- **Không có bất kỳ nguy cơ chọn sai trong quá trình điều tra:**
  - Trong `EmailHeaderInspector`, `UrlScanner`, `PacketAnalyzer` hay `MalwareSandbox`, toàn bộ các nút bấm trích xuất bằng chứng đều là **đáp án đúng 100%**.
  - Không có "nhiễu" (Noise): Không có header email bình thường, không có gói tin vô hại, không có tên miền hợp lệ để người chơi phải đối chiếu, so sánh và loại trừ.
  - Người chơi chỉ đơn giản là nhấp chuột vào tất cả các nút có trên màn hình. Trò chơi không đánh giá được tư duy của người học mà chỉ kiểm tra xem người học có biết bấm chuột hay không.

### 2.2. Bảng quyết định bị "lộ bài" (Telegraphed Decisions)
Tại màn hình ra quyết định cuối cùng (`make_decision`) ở cả 5 chiến dịch:
1. **Lựa chọn 1 luôn là lựa chọn hoàn hảo (Safe Action):** Luôn bắt đầu bằng cụm từ chuyên nghiệp chuẩn SOC (*"Báo cáo và chặn miền", "Thu hồi phiên và đặt lại thông tin", "Từ chối chia sẻ mã và gọi lại số nội bộ", "Ngắt mạng lạ và kết nối VPN", "Cô lập máy và giữ nguyên bằng chứng"*). Chọn phương án này luôn đạt Rank S và điểm CIA tuyệt đối.
2. **Lựa chọn 2 luôn là lựa chọn chần chừ thủ công (Contain/Verify):** Luôn là *"Xác minh nội bộ nhưng làm chậm công việc"*. Đạt Rank B.
3. **Lựa chọn 3 luôn là lựa chọn ngớ ngẩn đến mức buồn cười (Risky/Trap Action):** 
   - CD-01: *"Mở liên kết để tự kiểm tra và thử nhập OTP"*.
   - CD-02: *"Chấp thuận yêu cầu MFA để dừng thông báo cho đỡ phiền"*.
   - CD-03: *"Đọc OTP cho kẻ lạ để xác nhận danh tính"*.
   - CD-04: *"Tiếp tục dùng Wi-Fi mạnh nhất vì có trang đăng nhập"*.
   - CD-05: *"Khởi động lại máy và xóa tệp"*.
  > *Hệ quả:* Người chơi thậm chí không cần đọc câu hỏi, chỉ cần nhìn lướt qua là biết ngay phải chọn phương án 1. Quyết định không mang lại cảm giác cân não hay suy tính đánh đổi (Trade-off) giữa tính khả dụng và tính bảo mật.

### 2.3. Thiếu áp lực thời gian thực chất (Lack of Real Urgency)
- Cốt truyện ở CD-01 và CD-03 luôn nhắc đến *"Thời hạn 15 phút"*, *"Yêu cầu cấp bách"*, *"Phải chuyển tiền ngay trong 5 phút"*.
- Tuy nhiên, trên màn hình **hoàn toàn không có đồng hồ đếm ngược (Countdown Timer)**. Người chơi có thể đứng yên trong phòng bao lâu tùy thích mà không có bất kỳ hậu quả nào.
- Chỉ số Threat Level (Mức độ nguy cơ) chỉ tăng theo kịch bản cứng mà không bị ảnh hưởng bởi việc người chơi thao tác nhanh hay chậm.

---

## 3. ĐÁNH GIÁ TÍNH TƯƠNG TÁC VÀ TÍNH CHỦ ĐỘNG (PLAYER AGENCY)

| Yếu tố tương tác | Trạng thái thực tế | Mức độ thỏa mãn người chơi |
| :--- | :--- | :---: |
| **Tự do di chuyển (Movement)** | Người chơi có thể đi lại tự do bằng WASD/Mũi tên, nhưng không gian phòng hẹp, ít vật thể tương tác. | **Trung bình** |
| **Phân nhánh đối thoại (Dialogue Branching)** | Lựa chọn thoại không ảnh hưởng đến diễn biến. Mọi nhánh đều quy về một đích kết thúc. | **Rất thấp** |
| **Tìm kiếm manh mối (Clue Discovery)** | Manh mối nằm cố định ở các prop định sẵn, có hướng dẫn mũi tên chỉ tận tay. | **Thấp** |
| **Giải đố kỹ thuật (Forensic Puzzles)** | Không có câu đố kỹ thuật thực sự; công cụ chỉ mang tính chất minh họa đồ họa. | **Rất thấp** |
| **Cảm giác thành tựu (Sense of Accomplishment)** | Chiến thắng đến quá dễ dàng, người chơi không cảm thấy mình vừa giải cứu công ty. | **Thấp** |

---

## 4. KẾT LUẬN VỀ TRẢI NGHIỆM GAMEPLAY

CyberGuard hiện đang nằm ở ranh giới giữa **"một trò chơi điện tử tương tác"** và **"một bài trình chiếu PowerPoint có nhân vật di chuyển"**.

Nền tảng đồ họa Pixel Art, âm nhạc báo động và không khí văn phòng NexaTech rất có tiềm năng và cuốn hút ở những phút đầu tiên. Tuy nhiên, lối chơi thụ động "click-to-win", thiếu vắng các câu đố suy luận và các quyết định hiển nhiên đã làm triệt tiêu sự hào hứng của người chơi.

Để trò chơi thực sự có sức sống, cần đưa vào:
1. **Các câu đố tìm điểm bất thường thực sự** (Spot-the-difference).
2. **Cơ chế chọn sai bị phạt điểm hoặc kích hoạt cảnh báo phụ**.
3. **Đồng hồ đếm ngược nghẹt thở trong các tình huống khẩn cấp**.
