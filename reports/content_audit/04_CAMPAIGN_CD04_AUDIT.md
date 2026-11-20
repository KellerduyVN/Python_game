# BÁO CÁO KIỂM TOÁN NỘI DUNG CHIẾN DỊCH CD-04: MẠNG WI-FI NGUY HIỂM

**Chiến dịch:** CD-04  
**Mã hồ sơ:** `wifi`  
**Chủ đề chuyên môn:** Điểm truy cập giả mạo (Evil Twin / Rogue AP), Bắt lén gói tin không mã hóa (Wi-Fi Sniffing), Tấn công trung gian (Man-in-the-Middle - MitM), Bảo mật kênh truyền VPN  
**Độ khó:** Cấp độ 4 (Phức tạp)  
**Trạng thái kiểm toán:** `VERIFIED` & `CODE REVIEWED`

---

## 1. TÓM TẮT NỘI DUNG VÀ TRẢI NGHIỆM THỰC TẾ

### 1.1. Bối cảnh câu chuyện
Tại sảnh đón tiếp của công ty (`corridor`), Kỹ sư IT Huy phát hiện sóng Wi-Fi có dấu hiệu bất thường: xuất hiện hai mạng cùng phát tên (SSID) là `NexaTech_Guest`. Một trong hai mạng phát ra mức sóng cực mạnh (-32dBm) và không yêu cầu xác thực WPA3 hay chứng chỉ 802.1X. Huy nghi ngờ có kẻ xấu đặt điểm phát sóng Evil Twin nhằm bẫy nhân viên và khách hàng để đánh cắp mật khẩu dạng văn bản thuần (plaintext) khi họ truy cập cổng thông tin nội bộ.

### 1.2. Trải nghiệm gameplay thực tế của người chơi
1. **Khởi đầu tại Sảnh hành lang (`corridor`):** Người chơi bắt đầu ở $x=100$, đi sang $x=400$ gặp Huy.
2. **Đối thoại với Huy:** Huy cảnh báo về sự tồn tại của 2 mạng Wi-Fi trùng tên và dặn người chơi đi kiểm tra Trạm quét AP và Bàn lễ tân. Sau hội thoại, hệ thống tự động đưa vào túi bằng chứng `wifi-01-rogue-ap-log` (Nhật ký BSSID giả mạo).
3. **Kiểm tra Trạm Quét AP (`ap_scanner_terminal`):** Người chơi đi sang phải ở $x=700$, nhấn phím `[E]`. Hệ thống **chỉ hiển thị một thông báo Toast nổi**: *"ĐÃ PHÁT HIỆN: BSSID 00:14:22:01:23:45 giả mạo mạng NexaTech_Guest!"* và tự động nạp bằng chứng `packet_rogue_bssid`. (Không có giao diện quét sóng Wi-Fi).
4. **Mở Bộ phân tích gói tin (`reception_desk`):** Người chơi quay lại bàn lễ tân ở $x=240$, nhấn `[E]`. Màn hình mở giao diện `PacketAnalyzer` (Mini-Wireshark):
   - Hiển thị bảng mô phỏng danh sách 5 gói tin mạng (NO., TIME, SOURCE, DESTINATION, PROTO, INFO).
   - Có một gói tin HTTP mang phương thức `POST /api/login` với dữ liệu nhạy cảm `user=minh&pass=Secret2026`.
   - Phía dưới có 2 nút trích xuất: *"Mật khẩu truyền dạng Plaintext qua HTTP"* và *"Điểm phát BSSID Giả mạo"*.
   - Người chơi bấm vào 2 nút này để thu thập bằng chứng.
5. **Ra quyết định phản ứng sự cố:** Nhấn `[D]` mở bảng 3 phương án:
   - *Phương án 1 (Khuyến nghị):* Ngắt mạng lạ và kết nối qua VPN đã xác thực (Rank S).
   - *Phương án 2:* Dừng trao đổi dữ liệu rồi xác minh điểm truy cập với IT (Rank B).
   - *Phương án 3:* Tiếp tục dùng mạng mạnh nhất vì có trang đăng nhập (Rank D, rò rỉ toàn bộ phiên).

---

## 2. PHÂN TÍCH CHI TIẾT THEO CÁC TIÊU CHÍ

### 2.1. Cốt truyện và bối cảnh (Điểm: 11/15)
- **Điểm mạnh:** Tình huống tấn công Evil Twin AP tại quán cafe / sảnh văn phòng là bài học an ninh mạng kinh điển, rất cần thiết cho người làm việc từ xa (Remote worker).
- **Hạn chế:** Tái sử dụng lại đúng căn phòng `corridor` của CD-03. Việc đặt một "Trạm quét sóng AP" và "Trạm bắt gói tin Wireshark" tại quầy lễ tân hành lang tạo cảm giác khiên cưỡng và phi thực tế về mặt bố trí mặt bằng doanh nghiệp.

### 2.2. Tính khác biệt với các campaign khác (Điểm: 9/15)
- **Điểm mạnh:** Đã đưa được khái niệm phân tích lưu lượng mạng (Network Traffic Analysis / Packet Sniffing) vào trò chơi qua giao diện `PacketAnalyzer`.
- **Hạn chế:** Cảm giác trùng lặp bối cảnh đồ họa với CD-03 (cùng dùng chung phòng corridor).

### 2.3. NPC và hội thoại (Điểm: 9/15)
- Huy chỉ có 2 câu thoại cơ bản. Sau khi giao nhiệm vụ, Huy đứng bất động và không có phản hồi tương tác bổ sung nào cho người chơi.

### 2.4. Nhiệm vụ và objective (Điểm: 10/15)
- Có 4 mục tiêu rõ ràng nhưng việc bắt người chơi chạy từ $x=400$ sang $x=700$, rồi lại lộn ngược về $x=240$ tạo cảm giác đi lại qua lại cơ học (Backtracking) mà không có diễn biến cốt truyện phát sinh thêm.

### 2.5. Gameplay và tương tác (Điểm: 7/15)
- **Nông cạn trong trải nghiệm công cụ (Superficial Minigame):**
  - Trạm `ap_scanner_terminal` không có giao diện quét sóng Wi-Fi dạng biểu đồ phổ (Wi-Fi Spectrum / Signal Chart) mà chỉ hiện Toast text.
  - Công cụ `PacketAnalyzer` có đồ họa giống Wireshark rất hứa hẹn, nhưng **hoàn toàn là bảng tĩnh (Static Table)**:
    - Người chơi không được gõ bộ lọc (Display Filter).
    - Không thể nhấp chuột vào từng dòng gói tin để xem chi tiết payload dạng Hex / ASCII.
    - Hai nút trích xuất bằng chứng ở dưới đã ghi sẵn đáp án đúng, người chơi chỉ việc click mà không cần phải tìm kiếm gói tin số mấy là gói tin bị lộ mật khẩu.

### 2.6. Bằng chứng và tính logic điều tra (Điểm: 7/10)
- Mối liên hệ giữa việc phát hiện BSSID lạ và việc bắt gói tin HTTP chưa mã hóa là logic. Tuy nhiên, việc một chiếc máy trạm lễ tân có thể "bắt lén" gói tin của người khác trên mạng không dây mà không cần qua card mạng chế độ Monitor Mode (Promiscuous mode) là chi tiết kỹ thuật chưa được làm rõ.

### 2.7. Kiến thức an ninh mạng (Điểm: 8/10)
- **Điểm mạnh:** Dạy người chơi hiểu rằng tên Wi-Fi (SSID) giống hệt nhau không có nghĩa là cùng một mạng; phân biệt địa chỉ vật lý MAC (BSSID); cảnh báo việc không đăng nhập trên các trang web chỉ có HTTP khi dùng Wi-Fi công cộng; nhấn mạnh vai trò sống còn của VPN.

### 2.8. Nhịp độ và trải nghiệm người chơi (Điểm: 3/5)
- Thời lượng chơi khoảng 1 phút. Gameplay bị gãy khúc do trạm AP Scanner thì không có UI, trong khi trạm Lễ tân lại có UI.

---

## 3. BẢNG ĐIỂM TỔNG HỢP VÀ ĐÁNH GIÁ CHẤT LƯỢNG

| Tiêu chí đánh giá | Điểm tối đa | Điểm đạt được | Đánh giá tóm tắt |
| :--- | :---: | :---: | :--- |
| Cốt truyện và bối cảnh | 15 | **11** | Tình huống Evil Twin AP rất thực tế. |
| Tính khác biệt | 15 | **9** | Có công cụ Wireshark nhưng phòng bị trùng lặp. |
| NPC và hội thoại | 15 | **9** | Huy chỉ đóng vai trò giao việc, ít tương tác. |
| Nhiệm vụ và objective | 15 | **10** | Mục tiêu rõ ràng nhưng lộ rõ tính chạy đi chạy lại. |
| Gameplay và tương tác | 15 | **7** | Bảng Wireshark tĩnh, nút trích xuất dọn sẵn đáp án. |
| Bằng chứng & logic điều tra | 10 | **7** | Logic bằng chứng tốt nhưng cơ chế thu thập thụ động. |
| Kiến thức an ninh mạng | 10 | **8** | Kiến thức mạng không dây và VPN chuẩn xác. |
| Nhịp độ & trải nghiệm | 5 | **3** | Chưa tạo được sự kịch tính của đòn tấn công MitM. |
| **TỔNG ĐIỂM** | **100** | **61 / 100** | **XẾP LOẠI: YẾU (SHALLOW MECHANICS)** |

---

## 4. KẾT LUẬN VÀ HƯỚNG CẢI TIẾN ĐỀ XUẤT

- **Quyết định:** **REWORK / EXPAND (TÁI CẤU TRÚC VÀ MỞ RỘNG TÍNH TƯƠNG TÁC)**.
- **Đề xuất nâng cấp trọng tâm:**
  1. **Nâng cấp `PacketAnalyzer` thành công cụ tương tác thực sự:**
     - Cho phép người chơi chọn thanh lọc: `[Tất cả]`, `[Chỉ hiện HTTP]`, `[Gói tin chứa Mật khẩu]`.
     - Nhấp đúp vào gói tin để mở khung chi tiết gói tin (Packet Details Pane), người chơi phải tìm đúng dòng `user=...&pass=...` để nhấn nút "Đánh dấu bằng chứng".
  2. **Bổ sung giao diện `WifiChannelScanner` cho trạm quét AP:**
     - Hiển thị danh sách các mạng xung quanh kèm cột: SSID, BSSID, Kênh (Channel), Cường độ sóng (RSSI dBm), Chuẩn mã hóa (WPA2/WPA3/Open).
     - Người chơi phải tự so sánh 2 mạng `NexaTech_Guest` để phát hiện mạng giả có BSSID lạ và không có khóa mã hóa.
  3. **Đổi bối cảnh phòng sang Không gian Quán Cafe / Sảnh Chờ ngoài văn phòng** để người chơi cảm nhận rõ rủi ro khi làm việc bên ngoài trụ sở công ty.
