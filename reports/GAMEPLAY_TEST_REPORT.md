# CYBERGUARD — BÁO CÁO KIỂM THỬ GAMEPLAY (GAMEPLAY TEST REPORT)
**Cập nhật:** 20-11-2026 (ICT)  
**Nhánh:** `feature/rpg-2.0`  
**Phiên bản:** CyberGuard RPG 2.0 (Side-scrolling 2D RPG)

---

## 1. ĐÁNH GIÁ TRẢI NGHIỆM THỰC TẾ SAU NÂNG CẤP RPG 2.0

### 1.1. Player Controller & Chuyển động
- **Điều khiển:** Phím `A`/`D` hoặc mũi tên trái/phải để di chuyển; giữ phím `Shift` để chạy nhanh (tăng tốc từ 220 px/s lên 380 px/s).
- **Hoạt ảnh:** Nhân vật điều tra viên có hoạt ảnh thở nhịp nhàng khi đứng yên (Idle bobbing), sải bước khi đi bộ, nghiêng người khi chạy và cử chỉ gõ bàn phím khi tương tác máy trạm.
- **Hệ thống va chạm:** Thuật toán Continuous Collision Detection quét hộp bao (Swept AABB) ngăn chặn hoàn toàn hiện tượng nhân vật bị xuyên tường hoặc rơi khỏi bản đồ khi frame rate biến động.

### 1.2. Khám phá Thế giới & Môi trường Văn phòng NexaTech
- **Kiến trúc nhiều phòng (Multi-room Exploration):**
  - **Văn phòng NexaTech:** Bàn làm việc của Linh, máy trạm của Minh, màn hình trung tâm giám sát an ninh SOC, chậu cây, đèn trần LED.
  - **Phòng Máy Chủ IT:** Tủ rack máy chủ với đèn LED nhấp nháy liên tục, bàn kỹ thuật của Huy.
  - **Sảnh Hành Lang & Tiếp Khách:** Quầy lễ tân, cửa kính nhìn ra thành phố, cửa ra vào các phòng ban.
- **Hiệu ứng bầu không khí (Atmospheric Shader):** Khi sự cố xảy ra, toàn bộ phòng chuyển sang chế độ ánh sáng đỏ nhấp nháy (Emergency Red Ambient Pulse) kèm rung lắc camera (Screen Shake) tạo cảm giác kịch tính thực sự.

### 1.3. Hệ thống NPC & Tương tác
- **Linh (SOC Lead):** Nhân vật chỉ huy với biểu tượng `!` trên đầu, trang phục vest xanh chỉ huy, hướng dẫn người chơi tiếp cận sự cố.
- **Minh (Kế toán):** Nhân vật nạn nhân với trang phục áo sơ mi công sở; khi sự cố bùng phát, Minh chuyển sang trạng thái `STATE_PANICKING` với giọt mồ hôi lo lắng, lắc người hoảng loạn.
- **Huy (Kỹ thuật viên IT):** Đeo tai nghe tại phòng server, trực tiếp phối hợp cùng người chơi phân tích log gói tin.
- **Hệ thống hội thoại phân nhánh:** Giao diện hội thoại hiện đại với khung chân dung nhân vật sắc nét, text tiếng Việt có dấu, các nhánh lựa chọn câu thoại rõ ràng.

### 1.4. Công cụ Mini-game Chuyên dụng
1. **Email Header Inspector:** Tương tác máy trạm mở giao diện soi chi tiết From, Return-Path, kết quả SPF/DKIM và link rút gọn độc hại. Người chơi chủ động bấm thu thập từng bằng chứng vào hồ sơ vụ án.
2. **Homograph & URL Scanner:** Kính lúp bóc tách ký tự Punycode và phát hiện chứng chỉ SSL giả mạo.
3. **Packet Sniffer:** Bắt các gói tin HTTP chứa mật khẩu và OTP dạng plaintext trên mạng Wi-Fi công cộng.
4. **Malware Sandbox:** Phân tích đuôi tệp kép `.pdf.exe` và mã băm SHA-256, thực hiện thao tác cô lập (Quarantine) tệp độc hại.

### 1.5. Bảng Bằng Chứng [B] & Sổ Tay Nhiệm Vụ [J]
- **Sổ tay nhiệm vụ (Quest Journal - Phím J):** Theo dõi danh sách mục tiêu từng bước, hiển thị thanh tiến độ ở góc màn hình.
- **Bảng bằng chứng (Evidence Board - Phím B):** Bảng ghim trực quan các manh mối đã thu thập, cho phép người chơi liên kết các dữ kiện để hình thành giả thuyết tấn công và mở khóa quyền ra quyết định ứng phó.

---

## 2. NGHIỆM THU VERTICAL SLICE CD-01 ("MÃ OTP CUỐI CÙNG")
- **Thời lượng trải nghiệm:** 5 – 8 phút hoàn chỉnh.
- **Quy trình nhiệm vụ:** Xuất hiện tại văn phòng -> Gặp Linh nhận chỉ thị -> Đến máy trạm của Minh -> Soi Email Header -> Thu thập 2 bằng chứng -> Báo động đỏ bùng phát, còi hú, Minh hoảng loạn -> Chạy sang phòng Server gặp Huy -> Nhận log IP bất thường -> Mở Bảng bằng chứng ra quyết định -> Nhận đánh giá xếp hạng (Rank S/B/D) và bài học chuyên sâu.
- **Kết luận:** Đạt 100% tiêu chí nghiệm thu về tính nhập vai, tính giáo dục an ninh mạng và độ mượt mà của gameplay.
