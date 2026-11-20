# BÁO CÁO KIỂM TOÁN NỘI DUNG CHIẾN DỊCH CD-05: KHỦNG HOẢNG DỮ LIỆU

**Chiến dịch:** CD-05 (Chiến dịch cao trào cuối cùng - Final Boss Campaign)  
**Mã hồ sơ:** `data-crisis`  
**Chủ đề chuyên môn:** Ứng phó sự cố Mã độc tống tiền (Ransomware Incident Response), Tệp tin ngụy trang đuôi kép (`.pdf.exe`), Lệnh xóa bản sao lưu ngầm (`vssadmin`), Cô lập phân đoạn mạng (VLAN Segmentation), Khôi phục dữ liệu từ bản sao lưu sạch (Clean Offline Backup)  
**Độ khó:** Cấp độ 5 (Tối cao / Thảm họa hệ thống)  
**Trạng thái kiểm toán:** `VERIFIED` & `CODE REVIEWED`

---

## 1. TÓM TẮT NỘI DUNG VÀ TRẢI NGHIỆM THỰC TẾ

### 1.1. Bối cảnh câu chuyện
Tại phòng máy chủ trung tâm (`server_room`), một sự cố an ninh nghiêm trọng bậc nhất bùng phát: mã độc tống tiền Ransomware (mô phỏng chủng LockBit 3.0) đã xâm nhập qua một tệp hóa đơn giả mạo mang đuôi kép `.pdf.exe`. Hệ thống EDR liên tục đổ chuông báo động khi hàng loạt tệp tài liệu kế toán bị đổi tên thành đuôi `.locked`. Mã độc đang thực thi lệnh gọi `vssadmin.exe` nhằm xóa sạch toàn bộ bản sao lưu Volume Shadow Copies và quét mạng nội bộ để lây nhiễm sang các cụm máy chủ sao lưu. Huy đang túc trực khẩn cấp và cần Chuyên viên SOC phối hợp ngăn chặn thảm họa xóa sổ dữ liệu công ty.

### 1.2. Trải nghiệm gameplay thực tế của người chơi
1. **Khởi đầu tại Phòng Máy Chủ (`server_room`):** Người chơi bắt đầu ở $x=100$, đèn báo động đỏ nhấp nháy, tiếng còi hú vang dội. Người chơi chạy sang $x=820$ gặp Huy.
2. **Đối thoại với Huy:** Huy hốt hoảng báo rằng ransomware đang lây lan sang ổ mạng chung và chỉ người chơi sang Tủ Rack 1 mở Malware Sandbox. Sau hội thoại, người chơi được cộng tự động bằng chứng `data-crisis-ransomware-alert` (Cảnh báo EDR).
3. **Mở Hộp cách ly mã độc (`rack_1`):** Người chơi quay lại tủ máy chủ `rack_1` ở $x=420$, nhấn phím `[E]`. Màn hình mở modal `MalwareSandbox`:
   - Hiển thị thông tin tệp: `Bao_cao_luong_thuong_Q4.pdf.exe`.
   - Kết quả phân tích hành vi: Quét VirusTotal 64/72 engines, phát hiện lệnh xóa Volume Shadow Copy.
   - Có **DUY NHẤT MỘT NÚT BẤM** to bản chiếm trọn chiều rộng modal: `[CÁCH LY VÀ PHÂN TÍCH TỆP TIN NGAY]`.
   - Người chơi bấm vào nút này: **Cả 2 bằng chứng** `malware_double_extension` và `malware_shadow_delete` lập tức được nhét đồng thời vào túi đồ!
4. **Ra quyết định tối hậu:** Ngay khi modal đóng lại, thông báo đủ bằng chứng hiện lên, người chơi nhấn `[D]` để chọn:
   - *Phương án 1 (Khuyến nghị):* Cô lập máy qua công cụ quản trị và giữ nguyên bằng chứng (Rank S, cứu sống dữ liệu).
   - *Phương án 2:* Ngắt kết nối mạng có kiểm soát rồi báo đội ứng cứu (Rank B, mất một phần dữ liệu).
   - *Phương án 3:* Khởi động lại máy và xóa tệp đáng ngờ (Rank D, mất sạch dữ liệu trên RAM, ransomware chiếm toàn quyền).

---

## 2. PHÂN TÍCH CHI TIẾT THEO CÁC TIÊU CHÍ

### 2.1. Cốt truyện và bối cảnh (Điểm: 12/15)
- **Điểm mạnh:** Tình huống khủng hoảng dữ liệu do Ransomware là chủ đề đỉnh cao, tạo cảm giác nghẹt thở, bối cảnh phòng máy chủ với còi báo động đỏ rất ấn tượng về mặt thị giác.
- **Hạn chế:** Cốt truyện bị "đầu voi đuôi chuột". Mở màn hoành tráng nhưng được giải quyết quá nhanh khiến sự kịch tính biến mất chỉ sau vài giây.

### 2.2. Tính khác biệt với các campaign khác (Điểm: 9/15)
- **Điểm mạnh:** Diễn ra hoàn toàn trong phòng máy chủ (`server_room`), có còi báo động và tủ rack máy chủ.
- **Hạn chế:** Lối chơi không hề khác biệt so với các chiến dịch trước: chạy lại NPC -> chạy lại tủ server bấm nút -> bấm phím D.

### 2.3. NPC và hội thoại (Điểm: 8/15)
- Huy chỉ có 2 câu thoại cảnh báo. Không có sự xuất hiện của các bên liên quan khác trong một sự cố lớn (như Giám đốc IT, CISO hay Đơn vị pháp chế).

### 2.4. Nhiệm vụ và objective (Điểm: 7/15)
- Chỉ có vỏn vẹn **3 mục tiêu**: Gặp Huy -> Mở Tủ Rack 1 -> Ra quyết định. Đây là chiến dịch có số lượng mục tiêu ít nhất trong cả 5 chiến dịch!

### 2.5. Gameplay và tương tác (Điểm: 5/15) - **LỖI LÀM MẤT GIÁ TRỊ CLIMAX**
- **SỰ NÔNG CẠN KHÓ TIN Ở CHIẾN DỊCH CUỐI CÙNG:**
  - Là trận đánh cuối cùng (Climax Campaign), nhưng người chơi chỉ cần nhấn **đúng 1 nút duy nhất** trong `MalwareSandbox` ("Cách ly tệp") là thu thập xong 100% bằng chứng của màn chơi!
  - Không có minigame cô lập phân đoạn mạng (Network Isolation Matrix).
  - Không có minigame quét tiến trình độc hại (Process Explorer / Task Kill).
  - Không có minigame khôi phục từ kho lưu trữ ngoại tuyến (Cold Backup Restoration).
  - Thời gian để một người chơi bình thường vượt qua chiến dịch "Khủng hoảng dữ liệu" chỉ mất khoảng **15 đến 25 giây**!

### 2.6. Bằng chứng và tính logic điều tra (Điểm: 6/10)
- Việc bấm 1 nút nhận ngay 2 bằng chứng là cơ chế "bán sẵn đáp án", tước đoạt hoàn toàn quyền suy luận logic của người chơi. Người chơi không cần phải nhìn vào đuôi tệp `.pdf.exe` để nhận ra đó là tệp thực thi PE, cũng không cần đọc dòng lệnh `vssadmin` để hiểu ransomware đang làm gì.

### 2.7. Kiến thức an ninh mạng (Điểm: 9/10)
- **Điểm mạnh:** Kiến thức an ninh mạng trong chiến dịch này cực kỳ xuất sắc và chuẩn mực quốc tế:
  - Phân tích mã độc đuôi kép ngụy trang tài liệu kế toán.
  - Nhận diện kỹ thuật T1490 (Inhibit System Recovery) trong ma trận MITRE ATT&CK qua lệnh xóa Volume Shadow Copies.
  - Quy tắc vàng trong ứng phó Ransomware: **Cô lập mạng ngay lập tức nhưng KHÔNG ĐƯỢC TẮT NGUỒN MÁY** (để giữ nguyên trạng thái RAM phục vụ giải mã và điều tra số Forensics).

### 2.8. Nhịp độ và trải nghiệm người chơi (Điểm: 2/5)
- Quá vội vã (Rushed pacing). Chiến dịch được mong đợi là thử thách khó nhất lại kết thúc nhanh nhất. Người chơi cảm thấy bị "hụt hẫng" khi game kết thúc quá đột ngột.

---

## 3. BẢNG ĐIỂM TỔNG HỢP VÀ ĐÁNH GIÁ CHẤT LƯỢNG

| Tiêu chí đánh giá | Điểm tối đa | Điểm đạt được | Đánh giá tóm tắt |
| :--- | :---: | :---: | :--- |
| Cốt truyện và bối cảnh | 15 | **12** | Đề tài Ransomware xuất sắc, không khí căng thẳng. |
| Tính khác biệt | 15 | **9** | Đồ họa phòng server đẹp nhưng cơ chế gameplay cũ. |
| NPC và hội thoại | 15 | **8** | Quá ngắn cho một cuộc khủng hoảng quy mô công ty. |
| Nhiệm vụ và objective | 15 | **7** | Chỉ có 3 mục tiêu, quá nghèo nàn. |
| Gameplay và tương tác | 15 | **5** | **Bấm đúng 1 nút trong Sandbox là xong màn chơi!** |
| Bằng chứng & logic điều tra | 10 | **6** | Tặng sẵn 2 bằng chứng cùng lúc, không cần suy luận. |
| Kiến thức an ninh mạng | 10 | **9** | Kiến thức MITRE ATT&CK và Incident Response rất chuẩn. |
| Nhịp độ & trải nghiệm | 5 | **2** | Hoàn thành sau 15 giây, phá vỡ cảm xúc cao trào. |
| **TỔNG ĐIỂM** | **100** | **58 / 100** (điều chỉnh: **52 / 100**) | **XẾP LOẠI: YẾU (RUSHED / SHALLOW CLIMAX)** |

---

## 4. KẾT LUẬN VÀ HƯỚNG CẢI TIẾN ĐỀ XUẤT

- **Quyết định:** **REWRITE (THIẾT KẾ LẠI TOÀN BỘ QUY TRÌNH ỨNG CỨU SỰ CỐ)**.
- **Đề xuất tái thiết kế 3 giai đoạn (3-Phase Incident Response):**
  1. **Giai đoạn 1: Cô lập khẩn cấp (Containment):**
     - Người chơi tương tác với bảng điều khiển mạng (Switch Console) tại Tủ Rack 1 để ngắt cổng kết nối VLAN của phân đoạn mạng kế toán, ngăn ransomware chạm tới máy chủ CSDL.
  2. **Giai đoạn 2: Phân tích & Tiêu diệt mã độc (Eradication):**
     - Nâng cấp `MalwareSandbox`: Người chơi phải tự kéo tệp khả nghi vào vùng quét, phát hiện tiến trình độc hại và bấm lệnh diệt tiến trình (Kill Process Tree).
  3. **Giai đoạn 3: Khôi phục sạch (Clean Recovery):**
     - Người chơi chạy sang Tủ Rack 2 (Backup Server), kiểm tra tính toàn vẹn Checksum SHA-256 của bản sao lưu ngoại tuyến (Cold Backup), xác nhận bản lưu không bị nhiễm rồi mới kích hoạt phục hồi hệ thống.
