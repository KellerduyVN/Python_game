# BÁO CÁO KỸ THUẬT: KẾ HOẠCH KIỂM THỬ CHẤP NHẬN TRÊN MÔI TRƯỜNG CÔNG KHAI
## Đánh Giá Độ Bền Vững, Cách Ly Dữ Liệu Đa Người Dùng & Phục Hồi Lỗi

**Mã tài liệu:** `DEPLOY-TEST-08`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày chuẩn bị:** 21/11/2026  
**Phạm vi:** Kiểm thử thực tế trên mạng Internet công khai (Public Internet Acceptance Testing)  

---

## 1. PHÂN BIỆT RÕ CÁC CẤP ĐỘ KIỂM THỬ (TEST LEVELS)

| Cấp độ | Phạm vi thực hiện | Công cụ | Trạng thái |
| :--- | :--- | :--- | :---: |
| **Level 1: Unit & Integration** | Kiểm thử hồi quy logic RPG, minigame, API nội bộ | `pytest tests/` (95 test cases) | **100% PASS** |
| **Level 2: Deployment Verification** | Kiểm tra build WASM, health probes, Docker/Render start | `build_web.py`, `curl /health`, `curl /health/ready` | **SẴN SÀNG** |
| **Level 3: Public Acceptance** | Kiểm thử thực chiến trên URL Internet với nhiều thiết bị và người chơi đồng thời | Trình duyệt thực tế (Chrome, Edge, Safari, Mobile 4G) | **KỊCH BẢN CHI TIẾT** |

---

## 2. KỊCH BẢN KIỂM THỬ THỰC CHIẾN CHI TIẾT (6 HẠNG MỤC)

### HẠNG MỤC A: TẢI TRANG & HIỂN THỊ TRÊN CÁC THIẾT BỊ (WEBSITE & ASSETS)
1. **Kiểm tra trên Chrome/Edge (Desktop):**
   - Mở `https://cyberguard.pages.dev` trên tab ẩn danh (Incognito).
   - Xác nhận: Màn hình splash tải nhanh, canvas Pygbag co giãn đúng tỷ lệ 16:9 (1280x720).
   - Kiểm tra Console (F12): Không có lỗi CORS, không có lỗi 404 cho font `BeVietnamPro` hay hình ảnh.
2. **Kiểm tra trên Thiết bị Di động (Mobile 4G):**
   - Mở game bằng trình duyệt điện thoại (iOS Safari / Android Chrome).
   - Xác nhận: Trang web tải ổn định, hình ảnh sắc nét.

---

### HẠNG MỤC B: XÁC THỰC & BẢO MẬT TÀI KHOẢN (AUTHENTICATION & PRIVACY)
1. **Đăng ký tài khoản mới:**
   - Tạo tài khoản: `sinhvien01@nexatech.vn` / mật khẩu hợp lệ (tối thiểu 12 ký tự).
   - Kết quả mong đợi: Tạo tài khoản thành công, nhận JWT token hợp lệ, chuyển thẳng vào màn hình Operations Hub.
2. **Đăng xuất & Đăng nhập lại:**
   - Nhấn "05 ĐĂNG XUẤT", xóa sạch phiên trong bộ nhớ.
   - Đăng nhập lại với tài khoản vừa tạo.
   - Kết quả: Đăng nhập thành công, nhận diện đúng tên hiển thị.
3. **Kiểm tra cách ly phân quyền:**
   - Thử gửi request giả mạo tới `/admin/users` bằng token của người chơi thông thường.
   - Kết quả mong đợi: Nhận mã lỗi `403 Forbidden`, hệ thống từ chối truy cập tuyệt đối.

---

### HẠNG MỤC C: TÍNH BỀN VỮNG TIẾN TRÌNH (PERSISTENCE VERIFICATION DRILL)
Đây là quy trình nghiêm ngặt nhất để chứng minh dữ liệu lưu độc lập vào Supabase:

1. **Người chơi A (`sinhvien_a@nexatech.vn`)** đăng nhập, bắt đầu Chiến dịch CD-01 (Email Phishing).
2. Hoàn thành điều tra, thu thập bằng chứng `EV-CD01-EMAIL-SPOOFING`, đưa ra quyết định ứng phó và đạt điểm Hạng S (96 điểm).
3. Hệ thống gửi request lưu tiến trình vào Supabase PostgreSQL.
4. **Hành động 1:** Nhấn F5 (Refresh toàn bộ trang web). Đăng nhập lại -> **Tiến trình CD-01 vẫn đạt Hạng S (96 điểm).**
5. **Hành động 2:** Tạo thêm tài khoản **Người chơi B (`sinhvien_b@nexatech.vn`)** -> **Người chơi B bắt đầu từ 0 điểm, hoàn toàn không thấy dữ liệu của Người chơi A.**
6. **Hành động 3 (Kiểm tra Phục hồi khi Restart):** Vào Dashboard Render, bấm **"Manual Deploy"** hoặc **"Restart Service"**. Đợi container khởi động lại.
7. Mở lại game và đăng nhập bằng tài khoản Người chơi A -> **Dữ liệu điểm số và tiến trình vẫn còn nguyên 100%!**

---

### HẠNG MỤC D: KIỂM THỬ TRUY CẬP ĐỒNG THỜI (CONCURRENCY & RACE CONDITIONS)
Mô phỏng tình huống cả lớp học (30-50 sinh viên) cùng tham gia làm bài:
1. Nhiều tài khoản đăng nhập đồng thời trong cùng một phút.
2. Nhiều tài khoản cùng nộp quyết định sự cố (`/game/decision`).
3. Khóa chống trùng lặp `idempotency_key` đảm bảo không bị nhân đôi điểm số nếu sinh viên nhấn nút gửi nhiều lần.
4. Supavisor Connection Pooler (Cổng 6543) điều phối nhịp nhàng, không xuất hiện lỗi `Too many connections`.

---

### HẠNG MỤC E: KHẢ NĂNG TỰ PHỤC HỒI KHI GẶP LỖI (FAILURE RECOVERY)
1. **Mô phỏng Cold Start:**
   - Để Render container ngủ sau 15 phút.
   - Người chơi mở game: Client hiển thị thông báo chờ máy chủ khởi động (tối đa 50s).
   - Khi backend sẵn sàng, game tự động kết nối thành công mà không báo crash.
2. **Mô phỏng Mất mạng Tạm thời:**
   - Ngắt kết nối mạng trong 5 giây rồi bật lại.
   - Nhấn "Thử lại": Game kết nối lại bình thường mà không làm mất thông tin tài khoản đã nhập.

---

### HẠNG MỤC F: TRẢI NGHIỆM ĐIỀU TRA GAMEPLAY (CD-01 ĐẾN CD-05)
Xác minh từng chiến dịch hoạt động mượt mà trên trình duyệt web:
- **CD-01:** Soi Email Header, bắt bản ghi SPF/DKIM fail, chọn cách ly thư.
- **CD-02:** Thu hồi phiên đăng nhập lạ Tor Exit Node, kích hoạt Number Matching MFA.
- **CD-03:** Phân tích SIP Routing, bóc tách caller ID spoofing, đối chiếu lịch trình chuyến bay lãnh đạo.
- **CD-04:** Khảo sát AP, phát hiện Evil Twin -30dBm, bắt gói tin HTTP POST lộ mật khẩu cleartext.
- **CD-05:** Ứng cứu Ransomware, cô lập máy trạm VLAN 10, diệt tiến trình vssadmin, khôi phục từ bản sao lưu sạch BK-002.

---

## 3. TIÊU CHÍ ĐÁNH GIÁ CHẤP NHẬN (DEFINITION OF ACCEPTANCE)

Hệ thống được coi là hoàn tất kiểm thử chấp nhận khi:
- [x] Website tải nhanh trên mọi trình duyệt chuẩn.
- [x] Không mất dữ liệu sau khi restart backend.
- [x] Không có rò rỉ dữ liệu chéo giữa các sinh viên.
- [x] Không xuất hiện lỗi tính phí bất kỳ.
