# BÁO CÁO KIỂM TOÁN NỘI DUNG CHIẾN DỊCH CD-01: CHIẾC EMAIL BÍ ẨN

**Chiến dịch:** CD-01  
**Mã hồ sơ:** `phishing`  
**Chủ đề chuyên môn:** Email Phishing, Header Forensics, Domain Spoofing, SPF/DKIM Failure  
**Độ khó:** Cấp độ 1 (Nhập môn / Giới thiệu)  
**Trạng thái kiểm toán:** `VERIFIED` & `CODE REVIEWED`

---

## 1. TÓM TẮT NỘI DUNG VÀ TRẢI NGHIỆM THỰC TẾ

### 1.1. Bối cảnh câu chuyện
Tại trụ sở NexaTech, một email lừa đảo mạo danh Ban Giám Đốc (`Ban Điều Hành NexaTech <ceo@nexatech.vn>`) được gửi tới Minh - nhân viên kế toán nội bộ. Thư yêu cầu xác minh mã OTP gấp để cập nhật tài khoản và đe dọa khóa tài khoản trong vòng 15 phút nếu không tuân thủ. Người chơi trong vai trò Chuyên viên SOC mới vào nghề được Trưởng nhóm Linh hướng dẫn tiếp cận máy trạm của Minh để điều tra trước khi sự cố lan rộng.

### 1.2. Trải nghiệm gameplay thực tế của người chơi
1. **Khởi đầu tại phòng làm việc (`office`):** Người chơi di chuyển đến $x=240$ gặp Linh, nhấn `[E]` để nhận chỉ thị và hiểu được áp lực thời gian 15 phút của kẻ tấn công.
2. **Tiếp cận nạn nhân:** Người chơi đi sang $x=820$ gặp Minh, Minh tỏ ra hoang mang và nhờ kiểm tra ứng dụng NexaMail trên máy tính.
3. **Phân tích kỹ thuật (EmailHeaderInspector):** Người chơi nhấn `[E]` vào bàn `desk_minh`, mở giao diện phân tích Email Header:
   - Dòng tiêu đề và người gửi From hiển thị giả tạo là Giám đốc.
   - Trường `Return-Path` thực tế trỏ về `account-notice@external-mail-sender.top`.
   - Kết quả xác thực: `spf=fail (IP 194.26.29.11 not in SPF); dkim=none`.
   - Đường dẫn liên kết: `http://nexatech-portal-verify.biz/login?otp_req=1`.
   - Người chơi nhấn 3 nút để lưu các bằng chứng số vào Bảng Điều Tra.
4. **Biến cố cao trào (Alarm Escalation):** Sau khi thu thập bằng chứng, còi báo động SOC kích hoạt (âm thanh còi hú, đèn đỏ nhấp nháy, màn hình hiện cảnh báo). Minh hoảng loạn vì có dấu hiệu đăng nhập trái phép từ Đông Âu.
5. **Chuyển phòng (`server_room`):** Cửa phòng máy chủ mở khóa, người chơi di chuyển qua cửa để sang phòng IT gặp Huy ($x=820$), nhận được nhật ký Firewall xác nhận IP kẻ tấn công.
6. **Ra quyết định phản ứng sự cố:** Nhấn `[D]` mở bảng 3 phương án:
   - *Phương án 1 (Khuyến nghị):* Báo cáo thư và chặn miền giả mạo (Rank S, + điểm CIA).
   - *Phương án 2:* Xác minh qua kênh nội bộ rồi cô lập thư (Rank B, mất điểm khả dụng).
   - *Phương án 3:* Tự mở link và nhập OTP thử nghiệm (Rank D, rò rỉ tài khoản).

---

## 2. PHÂN TÍCH CHI TIẾT THEO CÁC TIÊU CHÍ

### 2.1. Cốt truyện và bối cảnh (Điểm: 13/15)
- **Điểm mạnh:** Mạch truyện được xây dựng tự nhiên, bám sát các tình huống tấn công Phishing phổ biến trong môi trường doanh nghiệp hiện đại.
- **Hạn chế:** Diễn biến tâm lý của Minh chuyển biến hơi nhanh từ bình tĩnh sang hoảng loạn tột độ khi còi báo động reo mà chưa có giai đoạn chuyển tiếp tâm lý trung gian.

### 2.2. Tính khác biệt với các campaign khác (Điểm: 14/15)
- **Điểm mạnh:** Đây là chiến dịch duy nhất có cơ chế chuyển đổi phòng chơi (`office` sang `server_room`) gắn liền với sự kiện báo động khẩn cấp (`ALARM`).
- **Hạn chế:** Do là chiến dịch đầu tiên được phát triển hoàn thiện nhất, nó vô tình trở thành cái bóng khiến các chiến dịch sau cố gắng sao chép công thức.

### 2.3. NPC và hội thoại (Điểm: 13/15)
- **Điểm mạnh:** Có 3 nhân vật rõ ràng: Linh (người chỉ dẫn nghiệp vụ), Minh (nạn nhân cần bảo vệ), Huy (kỹ thuật viên xử lý hạ tầng).
- **Hạn chế:** Cây đối thoại chưa có phân nhánh lựa chọn sai lầm gây hậu quả thật. Các lựa chọn hội thoại chỉ mang tính chất đọc thêm thông tin hoặc đồng ý thực hiện (`[Tiếp tục...]`).

### 2.4. Nhiệm vụ và objective (Điểm: 13/15)
- **Điểm mạnh:** Có 6 mục tiêu rõ ràng, định hướng người chơi chính xác từ việc gặp NPC, mở máy trạm, chuyển phòng và ra quyết định.
- **Hạn chế:** Tính tuyến tính tuyệt đối (Linear Railroading), người chơi không thể làm khác thứ tự 1 -> 2 -> 3 -> 4 -> 5 -> 6.

### 2.5. Gameplay và tương tác (Điểm: 11/15)
- **Điểm mạnh:** Giao diện `EmailHeaderInspector` đẹp mắt, mô phỏng chuyên nghiệp cấu trúc bản tin email kỹ thuật.
- **Hạn chế:** Thiếu tính thách thức tư duy: cả 3 nút bấm trích xuất bằng chứng đều hiển thị sẵn đáp án đúng với nhãn vàng/xanh rực rỡ. Người chơi không cần phải tự suy luận xem trường nào là độc hại mà chỉ cần bấm lần lượt cả 3 nút là xong.

### 2.6. Bằng chứng và tính logic điều tra (Điểm: 9/10)
- **Điểm mạnh:** Rất logic! Bằng chứng từ email (`Return-Path`, `SPF fail`) xâu chuỗi hoàn hảo với bằng chứng Firewall IP do Huy cung cấp ở phòng máy chủ.

### 2.7. Kiến thức an ninh mạng (Điểm: 9/10)
- **Điểm mạnh:** Cung cấp kiến thức chuẩn mực cao: phân biệt giữa địa chỉ `From` hiển thị và địa chỉ `Return-Path` máy chủ gửi thực tế; cơ chế chống giả mạo email qua SPF/DKIM; nhận diện đòn tâm lý gấp gáp 15 phút.

### 2.8. Nhịp độ và trải nghiệm người chơi (Điểm: 4/5)
- **Điểm mạnh:** Nhịp độ tốt, thời lượng chơi khoảng 2.5 - 3 phút, có đoạn dạo đầu, cao trào báo động và kết thúc bằng việc giải quyết sự cố.

---

## 3. BẢNG ĐIỂM TỔNG HỢP VÀ ĐÁNH GIÁ CHẤT LƯỢNG

| Tiêu chí đánh giá | Điểm tối đa | Điểm đạt được | Đánh giá tóm tắt |
| :--- | :---: | :---: | :--- |
| Cốt truyện và bối cảnh | 15 | **13** | Thực tế, bám sát văn hóa doanh nghiệp SOC. |
| Tính khác biệt | 15 | **14** | Có cơ chế chuyển cảnh phòng máy chủ độc đáo. |
| NPC và hội thoại | 15 | **13** | 3 NPC có vai trò phân công mạch lạc. |
| Nhiệm vụ và objective | 15 | **13** | 6 mục tiêu dẫn dắt mượt mà. |
| Gameplay và tương tác | 15 | **11** | Công cụ đẹp nhưng tính suy luận còn thụ động. |
| Bằng chứng & logic điều tra | 10 | **9** | Chuỗi bằng chứng kỹ thuật chặt chẽ. |
| Kiến thức an ninh mạng | 10 | **9** | Bài học thực tiễn cao, không bị lý thuyết suông. |
| Nhịp độ & trải nghiệm | 5 | **4** | Cân bằng tốt giữa đọc thoại và thao tác. |
| **TỔNG ĐIỂM** | **100** | **82 / 100** | **XẾP LOẠI: KHÁ (GOOD BASELINE)** |

---

## 4. KẾT LUẬN VÀ HƯỚNG CẢI TIẾN ĐỀ XUẤT

- **Quyết định:** **REWORK / REFINE (GIỮ LẠI LÀM MỐC CHUẨN THAM CHIẾU)**.
- **Các điểm cần nâng cấp:**
  1. Thêm một số header vô hại (như `MIME-Version`, `Content-Type`) vào công cụ phân tích để người chơi phải tự phán đoán và chọn đúng header chứa dấu hiệu tấn công, thay vì chỉ có 3 nút đúng tuyệt đối.
  2. Bổ sung nhánh phản hồi nếu người chơi chọn nói chuyện thiếu kiên nhẫn với Minh làm Minh bị tăng mức hoảng loạn (Stress meter).
