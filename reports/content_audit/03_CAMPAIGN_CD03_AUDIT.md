# BÁO CÁO KIỂM TOÁN NỘI DUNG CHIẾN DỊCH CD-03: KẺ GIẢ DANH

**Chiến dịch:** CD-03  
**Mã hồ sơ:** `impersonation`  
**Chủ đề chuyên môn:** Thao túng tâm lý (Social Engineering), Mạo danh lãnh đạo (CEO Fraud / BEC), Tấn công lừa đảo qua điện thoại (Vishing), Xác minh kênh độc lập (Out-of-band Verification)  
**Độ khó:** Cấp độ 3 (Nâng cao)  
**Trạng thái kiểm toán:** `VERIFIED` & `CODE REVIEWED`

---

## 1. TÓM TẮT NỘI DUNG VÀ TRẢI NGHIỆM THỰC TẾ

### 1.1. Bối cảnh câu chuyện
Tại tiền sảnh công ty (`corridor`), Quản lý vận hành kiêm Lễ tân Trang vừa nhận được một cuộc gọi khẩn cấp tự xưng là Phó Tổng Giám Đốc. Kẻ gọi điện dùng giọng điệu đe dọa, đòi Trang phải cung cấp mã xác thực OTP nội bộ và thực hiện lệnh chuyển khoản khẩn cấp 500 triệu đồng cho đối tác, nếu không sẽ bị đình chỉ công tác ngay lập tức. Trang đang bị áp lực tâm lý nặng nề và cần sự hỗ trợ của Chuyên viên SOC để phân định đúng sai.

### 1.2. Trải nghiệm gameplay thực tế của người chơi
1. **Khởi đầu tại Sảnh hành lang (`corridor`):** Người chơi bắt đầu ở $x=100$, đi sang $x=450$ gặp Trang.
2. **Đối thoại với Trang:** Trang kể lại vụ việc bị đe dọa đòi 500 triệu và OTP. Sau hội thoại, người chơi được hệ thống tự động thêm bằng chứng `impersonation_vishing_log`.
3. **Tương tác tại Bàn Lễ tân (`reception_desk`):** Người chơi đi sang trái ở $x=200$, nhấn phím `[E]`. Hệ thống **chỉ hiện một dòng thông báo Toast nhỏ trên màn hình**: *"ĐÃ TRÍCH XUẤT: Nhật ký Caller ID giả mạo từ Tổng đài"* và tự động cộng thêm bằng chứng `impersonation_caller_id_spoof`. Không có bất kỳ giao diện hay cửa sổ minigame nào xuất hiện!
4. **Tương tác tại Trạm tra cứu lịch trình (`exec_schedule_terminal`):** Người chơi đi sang phải ở $x=750$, nhấn phím `[E]`. Lại **chỉ có một dòng thông báo Toast**: *"ĐÃ XÁC MINH: Phó TGĐ đang trên chuyến bay quốc tế!"* và tự động cộng thêm bằng chứng `impersonation_schedule_proof`.
5. **Ra quyết định phản ứng:** Khi đủ 2 bằng chứng, hệ thống tự động bật cờ `decision_mode = True`, người chơi nhấn `[D]` để chọn:
   - *Phương án 1 (Khuyến nghị):* Từ chối chia sẻ mã và gọi lại số nội bộ đã xác thực (Rank S).
   - *Phương án 2:* Tạm giữ yêu cầu và nhờ quản lý xác minh độc lập (Rank B).
   - *Phương án 3:* Đọc OTP để xác nhận nhanh danh tính (Rank D, mất tiền và rò rỉ dữ liệu).

---

## 2. PHÂN TÍCH CHI TIẾT THEO CÁC TIÊU CHÍ

### 2.1. Cốt truyện và bối cảnh (Điểm: 11/15)
- **Điểm mạnh:** Tình huống lừa đảo mạo danh lãnh đạo (Business Email Compromise / CEO Fraud / Vishing) là một kịch bản xuất sắc, phản ánh đúng thủ đoạn tinh vi nhất hiện nay mà các doanh nghiệp thường xuyên mắc bẫy.
- **Hạn chế:** Câu chuyện chỉ được kể qua một đoạn văn bản ngắn ngủi của Trang, không có cảm giác dồn dập, thiếu đi tiếng chuông điện thoại reo hoặc sự xuất hiện trực quan của thông tin kẻ lừa đảo.

### 2.2. Tính khác biệt với các campaign khác (Điểm: 8/15)
- **Điểm mạnh:** Diễn ra tại phòng mới (`corridor`) với nhân vật mới (Trang).
- **Hạn chế:** Sự khác biệt chỉ nằm ở đồ họa nền. Bản chất hoạt động của người chơi bị thoái hóa thành việc chạy qua chạy lại giữa hai điểm trên một đường thẳng.

### 2.3. NPC và hội thoại (Điểm: 8/15)
- **Hạn chế nghiêm trọng:**
  - Trang là NPC duy nhất trong cả màn chơi.
  - Hội thoại của Trang chỉ gồm đúng 2 câu thoại tuyến tính không có nhánh rẽ. Người chơi chỉ có thể bấm nút đồng ý mà không thể đặt câu hỏi thẩm vấn ngược lại nạn nhân (ví dụ: *"Số gọi đến là số nào?", "Kẻ đó có gọi từ máy bàn công ty không?"*).

### 2.4. Nhiệm vụ và objective (Điểm: 7/15)
- Các mục tiêu tạo cảm giác hình thức: Người chơi không thực sự làm nhiệm vụ mà chỉ "chạm" vào các tọa độ được lập trình sẵn.

### 2.5. Gameplay và tương tác (Điểm: 2/15) - **LỖI NGHIÊM TRỌNG NHẤT**
- **ĐÂY LÀ CHIẾN DỊCH DUY NHẤT HOÀN TOÀN KHÔNG CÓ MINIGAME:**
  - Trong khi CD-01 có `EmailHeaderInspector`, CD-02 có `UrlScanner`, CD-04 có `PacketAnalyzer`, CD-05 có `MalwareSandbox`, thì CD-03 **hoàn toàn trống rỗng** về mặt công cụ điều tra.
  - Người chơi nhấn `[E]` vào 2 thiết bị và chỉ nhận về 2 dòng thông báo text nổi (Toast Notification).
  - Không có giao diện mô phỏng tổng đài điện thoại PBX, không có phân tích bản ghi âm cuộc gọi (Audio Waveform), không có tra cứu ứng dụng lịch công tác (Calendar Dossier).
  - Người chơi hoàn thành toàn bộ chiến dịch trong vòng chưa đầy **20 giây** mà không cần phải đọc hay phân tích bất kỳ dữ liệu kỹ thuật nào.

### 2.6. Bằng chứng và tính logic điều tra (Điểm: 4/10)
- Bằng chứng được sinh ra tự động chỉ bằng một cú nhấn phím `[E]` mà không thông qua bất kỳ thao tác suy luận hay giải đố nào. Người chơi thắng cuộc mà không hiểu tại sao mình lại có được bằng chứng đó.

### 2.7. Kiến thức an ninh mạng (Điểm: 6/10)
- **Điểm mạnh:** Bài học về Out-of-band Verification (Xác minh qua kênh độc lập) và quy tắc không chia sẻ OTP là bài học quý giá.
- **Hạn chế:** Do gameplay quá sơ sài, người chơi chỉ đọc lướt qua kết quả mà không đọng lại được ấn tượng về cách thức bóc trần Caller ID Spoofing (giả mạo số điện thoại gọi đến) trong thực tế.

### 2.8. Nhịp độ và trải nghiệm người chơi (Điểm: 2/5)
- Quá hụt hẫng, cụt lủn và thiếu tôn trọng trải nghiệm của người chơi. Cảm giác màn chơi chưa được hoàn thiện (unfinished state).

---

## 3. BẢNG ĐIỂM TỔNG HỢP VÀ ĐÁNH GIÁ CHẤT LƯỢNG

| Tiêu chí đánh giá | Điểm tối đa | Điểm đạt được | Đánh giá tóm tắt |
| :--- | :---: | :---: | :--- |
| Cốt truyện và bối cảnh | 15 | **11** | Đề tài Vishing / CEO Fraud rất thực tế. |
| Tính khác biệt | 15 | **8** | Có phòng mới nhưng lối chơi bị rỗng ruột. |
| NPC và hội thoại | 15 | **8** | Chỉ có 1 NPC Trang với 2 câu thoại cơ bản. |
| Nhiệm vụ và objective | 15 | **7** | Mang tính hình thức, thiếu thử thách. |
| Gameplay và tương tác | 15 | **2** | **HOÀN TOÀN KHÔNG CÓ MINIGAME NÀO!** |
| Bằng chứng & logic điều tra | 10 | **4** | Tặng bằng chứng qua Toast, không có điều tra. |
| Kiến thức an ninh mạng | 10 | **6** | Bài học đúng nhưng thiếu công cụ minh họa. |
| Nhịp độ & trải nghiệm | 5 | **2** | Hoàn thành sau 20s, cực kỳ hụt hẫng. |
| **TỔNG ĐIỂM** | **100** | **48 / 100** | **XẾP LOẠI: KHÔNG ĐẠT (UNACCEPTABLE / INCOMPLETE)** |

---

## 4. KẾT LUẬN VÀ HƯỚNG CẢI TIẾN ĐỀ XUẤT

- **Quyết định:** **REWRITE (BẮT BUỘC VIẾT LẠI TOÀN BỘ TỪ ĐẦU)**.
- **Đề xuất tái thiết kế bắt buộc:**
  1. **Xây dựng Minigame chuyên dụng `PbxCallForensics` (Bảng phân tích Nhật ký Tổng đài PBX):**
     - Hiển thị giao diện tổng đài VoIP nội bộ: Số hiển thị trên màn hình (`+84 24 3999 xxxx`), Cổng gateway nhận cuộc gọi (`SIP Trunking`), Địa chỉ IP máy chủ chuyển tiếp (phát hiện IP từ nước ngoài giả mạo đầu số Việt Nam).
     - Người chơi phải nhấn kiểm tra luồng định tuyến SIP (SIP Routing Trace) để phát hiện Caller ID Spoofing.
  2. **Xây dựng Giao diện Lịch Trình Lãnh Đạo `ExecutiveScheduleVerifier`:**
     - Mô phỏng ứng dụng lịch nội bộ hiển thị lịch trình tuần của Phó TGĐ.
     - Người chơi phải tự đối chiếu khung giờ cuộc gọi (10:15 sáng) với lịch bay (Chuyến bay VN384 Hà Nội - Tokyo: 09:30 - 16:00, đang ở chế độ trên máy bay) để rút ra kết luận mâu thuẫn.
  3. **Mở rộng cây đối thoại của Trang:** Cho phép người chơi hướng dẫn Trang cách hoãn binh với kẻ lừa đảo (ví dụ: *"Bảo họ gửi email chính thức từ hòm thư công ty"*).
