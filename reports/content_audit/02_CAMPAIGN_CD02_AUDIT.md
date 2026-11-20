# BÁO CÁO KIỂM TOÁN NỘI DUNG CHIẾN DỊCH CD-02: TÀI KHOẢN BỊ ĐE DỌA

**Chiến dịch:** CD-02  
**Mã hồ sơ:** `account`  
**Chủ đề chuyên môn:** Rò rỉ thông tin đăng nhập (Credential Leak), Tấn công làm kiệt sức xác thực (MFA Fatigue), Thu hồi phiên (Session Revocation)  
**Độ khó:** Cấp độ 2 (Trung cấp)  
**Trạng thái kiểm toán:** `VERIFIED` & `CODE REVIEWED`

---

## 1. TÓM TẮT NỘI DUNG VÀ TRẢI NGHIỆM THỰC TẾ

### 1.1. Bối cảnh câu chuyện
Chiến dịch CD-02 mở đầu với cảnh báo rằng danh sách tài khoản nhân viên NexaTech vừa bị rao bán trên diễn đàn ngầm Dark Web. Minh (tiếp tục là nhân vật kế toán) nhận được các yêu cầu xác thực MFA dồn dập trên điện thoại di động lúc nửa đêm. Minh có nguy cơ bấm chấp thuận bừa bãi để điện thoại ngừng rung. Người chơi cần ngăn chặn hành động này, bảo vệ tài khoản và thu hồi các phiên truy cập lạ.

### 1.2. Trải nghiệm gameplay thực tế của người chơi
1. **Khởi đầu tại phòng làm việc (`office`):** Người chơi bắt đầu ở $x=100$, lại đi đến $x=240$ gặp lại Linh. Linh dặn người chơi qua cảnh báo Minh về thủ đoạn MFA Fatigue.
2. **Gặp lại Minh:** Người chơi đi đến $x=750$ gặp Minh. Minh than thở rằng điện thoại cứ 2 phút rung một lần và định bấm "Đồng ý". Sau khi đối thoại xong, hệ thống tự động đưa vào túi bằng chứng số: `account-01-mfa-fatigue` (Nhật ký Spam Yêu cầu Xác thực MFA).
3. **Mở máy trạm SOC Terminal (`soc_terminal`):** Minh gợi ý người chơi ra bàn làm việc SOC ở $x=1240$. Khi nhấn `[E]`, hệ thống mở giao diện `UrlScanner` (Kính lúp soi tên miền & chứng chỉ).
   - Người chơi đọc thông tin về tên miền `https://portal-sso.nexаtech.vn/auth/session`.
   - Phát hiện ký tự Cyrillic `а` (U+0430) ngụy trang cho ký tự Latin `a`.
   - Nhấn 2 nút trên modal để trích xuất 2 bằng chứng: `url_scanner_punycode` và `url_scanner_ssl`.
4. **Ra quyết định:** Nhấn `[D]` mở bảng quyết định:
   - *Phương án 1 (Khuyến nghị):* Thu hồi phiên lạ và đặt lại thông tin xác thực (Rank S).
   - *Phương án 2:* Xác minh chủ tài khoản qua quản lý rồi giới hạn phiên (Rank B).
   - *Phương án 3:* Chấp thuận yêu cầu MFA để dừng thông báo (Rank D, tài khoản bị chiếm).

---

## 2. PHÂN TÍCH CHI TIẾT THEO CÁC TIÊU CHÍ

### 2.1. Cốt truyện và bối cảnh (Điểm: 10/15)
- **Điểm mạnh:** Chủ đề tấn công MFA Fatigue là một vấn đề an ninh rất nóng và mang tính thời sự cao trong thế giới thực (tương tự vụ tấn công Uber, Cisco năm 2022).
- **Hạn chế:** Cốt truyện bị phân mảnh và mâu thuẫn: Câu chuyện bắt đầu bằng "Rò rỉ Dark Web", chuyển qua "MFA Fatigue", nhưng khi vào điều tra kỹ thuật lại biến thành "Soi ký tự Punycode trên trình duyệt". Ba khái niệm này không được kết nối liền mạch.

### 2.2. Tính khác biệt với các campaign khác (Điểm: 6/15)
- **Hạn chế nghiêm trọng:**
  - **Tái sử dụng 100% bối cảnh của CD-01:** Vẫn là căn phòng `office`, vẫn là Linh đứng bên trái, vẫn là Minh đứng bên phải.
  - Người chơi có cảm giác như đang chơi lại một bản "DLC ngắn" của CD-01 chứ không phải một chiến dịch độc lập.
  - Mất đi hoàn toàn sự kịch tính của còi báo động và cơ chế chuyển phòng máy chủ như ở CD-01.

### 2.3. NPC và hội thoại (Điểm: 9/15)
- **Điểm mạnh:** Lời thoại của Minh thể hiện được tâm lý người dùng thông thường khi bị làm phiền bởi thông báo xác thực.
- **Hạn chế:** Linh chỉ đóng vai trò "chỉ đường" với 2 câu thoại ngắn ngủi. Minh không có tương tác gì thêm sau lần nói chuyện đầu tiên.

### 2.4. Nhiệm vụ và objective (Điểm: 9/15)
- **Hạn chế:** Có 4 mục tiêu nhưng thực chất chỉ là: Gặp Linh -> Gặp Minh -> Đi bộ ra máy tính bấm 2 nút -> Ra quyết định. Mọi hành động diễn ra trong phạm vi một căn phòng hẹp chưa đầy 1300 pixel.

### 2.5. Gameplay và tương tác (Điểm: 8/15)
- **Lỗi không ăn khớp giữa công cụ và nhiệm vụ:** 
  - Tại sao một vụ rò rỉ tài khoản và MFA Fatigue lại được giải quyết bằng... `UrlScanner`?
  - Người chơi không được cấp bất kỳ công cụ quản trị danh tính (IAM Console), không có bảng tra cứu nhật ký xác thực RADIUS/SSO, không có tra cứu địa chỉ IP đăng nhập bất thường.
  - Giao diện `UrlScanner` thực chất là một biến thể của phân tích tên miền lừa đảo (vốn đã được dạy ở CD-01).

### 2.6. Bằng chứng và tính logic điều tra (Điểm: 6/10)
- Bằng chứng `account-01-mfa-fatigue` được tặng "miễn phí" ngay khi kết thúc đối thoại với Minh mà không cần người chơi phải điều tra hay trích xuất từ log hệ thống.

### 2.7. Kiến thức an ninh mạng (Điểm: 7/10)
- **Điểm mạnh:** Giải thích rất chính xác về cơ chế tấn công Homograph/Punycode và nguy cơ của việc phê duyệt MFA vô thức.
- **Hạn chế:** Chưa truyền tải được kiến thức chuyên sâu về quản lý phiên đăng nhập (Session Token Revocation), thay đổi mật khẩu an toàn và triển khai Number Matching MFA (nhập số hiển thị trên màn hình vào điện thoại).

### 2.8. Nhịp độ và trải nghiệm người chơi (Điểm: 3/5)
- Nhịp độ quá nhanh và hụt hẫng (khoảng 45 giây đến 1 phút là hoàn thành). Người chơi chưa kịp hiểu rõ tính nghiêm trọng thì màn chơi đã kết thúc.

---

## 3. BẢNG ĐIỂM TỔNG HỢP VÀ ĐÁNH GIÁ CHẤT LƯỢNG

| Tiêu chí đánh giá | Điểm tối đa | Điểm đạt được | Đánh giá tóm tắt |
| :--- | :---: | :---: | :--- |
| Cốt truyện và bối cảnh | 15 | **10** | Ý tưởng MFA Fatigue rất hay nhưng kết nối vụng về. |
| Tính khác biệt | 15 | **6** | Trùng lặp bối cảnh phòng và NPC với CD-01. |
| NPC và hội thoại | 15 | **9** | Hội thoại ngắn, ít chiều sâu. |
| Nhiệm vụ và objective | 15 | **9** | Quá ngắn, di chuyển gói gọn trong 1 phòng. |
| Gameplay và tương tác | 15 | **8** | Công cụ UrlScanner lệch pha với chủ đề Credential. |
| Bằng chứng & logic điều tra | 10 | **6** | Bằng chứng MFA được tự động cấp, thiếu phân tích log. |
| Kiến thức an ninh mạng | 10 | **7** | Kiến thức tốt nhưng chưa đủ chiều sâu IAM/SSO. |
| Nhịp độ & trải nghiệm | 5 | **3** | Màn chơi diễn ra quá chóng vánh, thiếu cao trào. |
| **TỔNG ĐIỂM** | **100** | **58 / 100** | **XẾP LOẠI: YẾU (WEAK IDENTITY)** |

---

## 4. KẾT LUẬN VÀ HƯỚNG CẢI TIẾN ĐỀ XUẤT

- **Quyết định:** **REWRITE (VIẾT LẠI LỚN VỀ CÔNG CỤ VÀ BỐI CẢNH)**.
- **Đề xuất tái thiết kế:**
  1. **Thay thế công cụ `UrlScanner` bằng `IdentityAccessManager` (Bảng điều khiển Quản trị Danh tính SOC):**
     - Hiển thị danh sách các phiên đăng nhập đang hoạt động của Minh (IP, Thiết bị, Vị trí địa lý, Thời gian).
     - Người chơi phải phát hiện phiên đăng nhập lạ (từ Nga hoặc mạng Tor) và nhấn nút `[Thu hồi Phiên / Revoke Token]`.
  2. **Bổ sung Minigame Xác thực Dark Web Leak:**
     - Người chơi đối chiếu chuỗi hash mật khẩu bị rò rỉ trên diễn đàn với cơ sở dữ liệu nội bộ để xác nhận tài khoản bị xâm phạm.
  3. **Đưa người chơi sang một phòng mới (Phòng Tiếp Dân hoặc Phòng Máy chủ SSO)** để tránh cảm giác bị nhốt trong phòng làm việc cũ của CD-01.
