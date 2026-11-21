# BÁO CÁO KIỂM TRA TƯƠNG THÍCH TRÊN ĐIỆN THOẠI & ĐÁNH GIÁ GAMEPLAY CYBERGUARD

**Dự án:** CyberGuard: Digital Defense  
**Môi trường kiểm tra:** Trình duyệt di động (iOS Safari / Android Chrome / Chromium Mobile Emulation)  
**Thời gian thực hiện:** 21/11/2026  
**Trạng thái hệ thống:** Đã kiểm tra toàn diện & Đã hoàn thành giải pháp khắc phục (95/95 Tests Pass)

---

## 1. NGUYÊN NHÂN CỐT LÕI KHÔNG NHẬP ĐƯỢC EMAIL & PASS TRÊN ĐIỆN THOẠI

### Hiện tượng
Khi truy cập liên kết triển khai Web ([Cloudflare Pages](https://cyberguard-5gu.pages.dev/)) bằng trình duyệt điện thoại (Safari trên iPhone hoặc Chrome trên Android):
- Người dùng chạm vào ô "Tài khoản (Email hoặc Mật danh)" hoặc "Mật khẩu" nhưng **bàn phím ảo của điện thoại không hề xuất hiện**.
- Người dùng không có cách nào nhập ký tự hay gõ mật khẩu để đăng nhập.

### Phân tích kỹ thuật (Root Cause)
1. **Cơ chế hiển thị WebAssembly / Pygbag:**
   - Game được viết bằng **Pygame CE** và biên dịch sang **WebAssembly (Wasm)** thông qua công cụ **Pygbag**.
   - Toàn bộ giao diện trò chơi được vẽ trực tiếp lên một thẻ HTML duy nhất là `<canvas id="canvas">`.
2. **Nguyên lý hoạt động của bàn phím ảo trên hệ điều hành di động (iOS / Android):**
   - Trình duyệt di động bảo vệ trải nghiệm người dùng bằng quy tắc nghiêm ngặt: **Bàn phím ảo (Soft Keyboard) chỉ được mở khi một phần tử nhập liệu HTML thực thụ (`<input>`, `<textarea>`, `contenteditable="true"`) nhận sự kiện `focus` từ thao tác chạm trực tiếp của người dùng**.
   - Thẻ `<canvas>` bản chất chỉ là một bức tranh điểm ảnh (pixel surface). Khi người dùng chạm vào Canvas, trình duyệt di động coi đó là thao tác xem hình ảnh hoặc tương tác đồ họa thông thường, **hoàn toàn không kích hoạt bàn phím ảo**.
3. **Mã nguồn trước đây:**
   - Trong `game/main.py`, hàm `add_field()` chỉ lắng nghe sự kiện nhấp chuột `MOUSEBUTTONDOWN` để đổi biến trạng thái nội bộ `self.active_field = key` bên trong vòng lặp game Python, mà không hề có bất kỳ cầu nối nào (JavaScript Bridge) để yêu cầu trình duyệt mở bàn phím nhập liệu di động.
   - Khi phát triển trên máy tính (Desktop), do luôn có bàn phím vật lý kết nối sẵn, người chơi gõ phím trực tiếp phát sinh sự kiện `KEYDOWN`/`TEXTINPUT` nên không nhận ra lỗi này.

---

## 2. ĐÁNH GIÁ TOÀN DIỆN KHẢ NĂNG CHƠI GAME TRÊN ĐIỆN THOẠI (GAMEPLAY AUDIT)

Người dùng bày tỏ lo ngại: *"sợ là vào chơi game cũng không chắc chơi được"*. Sau khi rà soát toàn bộ cấu trúc mã nguồn gameplay, kết quả kiểm tra như sau:

| Thành phần / Màn hình | Thao tác trên Desktop | Khả năng chơi trên Điện thoại (Trước khi sửa) | Đánh giá & Rủi ro |
| :--- | :--- | :--- | :--- |
| **Màn hình Đăng nhập (Auth)** | Gõ bàn phím vật lý | ❌ **Không nhập được** | Bị chặn ngay từ bước đầu tiên do không mở được bàn phím ảo. |
| **Màn hình Trung tâm (Menu Hub)** | Click chuột |  **Chơi tốt** | Chạm cảm ứng vào các nút menu hoạt động bình thường. |
| **Danh sách Chiến dịch (Campaigns)** | Click chuột |  **Chơi tốt** | Chạm chọn thẻ chiến dịch và bấm nút mở hoạt động tốt. |
| **Chế độ 1: Mô phỏng Máy trạm (Simulation)** | Click chuột vào ứng dụng, chứng cứ, phương án |  **Chơi được 100%** | Toàn bộ các tương tác (NexaMail, đọc log, chọn 1 trong 3 hành động) đều dùng nút bấm, rất thân thiện với màn hình cảm ứng. |
| **Chế độ 2: Nhập vai 2D (RPG Mode 2.0)** | Phím `A`/`D`/Mũi tên để đi; phím `E`/`Space` để tương tác; phím `Shift` để chạy | ❌ **KHÔNG THỂ CHƠI ĐƯỢC** | **Người chơi bị "đóng băng" tại chỗ**: Không thể di chuyển trái/phải vì không có phím A/D; không thể nói chuyện với NPC vì không có nút [E]; không thể bật chạy nhanh! |
| **Minigames trong RPG (5 Minigames)** | Bấm chuột hoặc phím tắt 1-6 |  **Chơi tốt** | Cả 5 minigame đều đã hỗ trợ đầy đủ `_clickables`, có thể chạm chuyển tab, bấm duyệt chứng cứ, bấm nộp báo cáo. |
| **Quyết định Chiến thuật (Decision Window)** | Phím số hoặc click chuột |  **Chơi tốt** | 3 thẻ quyết định đều hỗ trợ chạm màn hình để chọn. |
| **Hướng màn hình (Orientation)** | Màn hình ngang 16:9 | ⚠️ **Bị thu nhỏ nếu để dọc** | Nếu cầm điện thoại dọc, canvas 1280x720 bị co lại còn ~390x219px (nhỏ gấp hơn 3 lần), chữ rất nhỏ. Cần xoay ngang điện thoại (Landscape). |

> [!IMPORTANT]
> **Kết luận:** Nỗi lo của bạn là **hoàn toàn chính xác**! Trước khi sửa đổi, trên điện thoại:
> 1. Người chơi bị chặn ngay tại màn hình đăng nhập (không gõ được thông tin).
> 2. Nếu vượt qua đăng nhập, chế độ Mô phỏng máy trạm (Simulation) chơi được, nhưng chế độ Nhập vai 2D (RPG Mode) thì **nhân vật không thể di chuyển hay tương tác** do phụ thuộc hoàn toàn vào bàn phím cứng A, D, E.

---

## 3. CÁC NÂNG CẤP ĐÃ THỰC HIỆN ĐỂ TƯƠNG THÍCH HOÀN HẢO TRÊN ĐIỆN THOẠI

Chúng tôi đã triển khai gói giải pháp kỹ thuật toàn diện nhằm biến CyberGuard thành một ứng dụng web chơi mượt mà trên cả máy tính lẫn điện thoại thông minh:

### 3.1. Giải pháp Nhập liệu Di động (Mobile Input Bridge & Quick Demo)
1. **Nút "Vào nhanh (Tài khoản mẫu)" một chạm:**
   - Thêm nút `[⚡ VÀO NHANH (TÀI KHOẢN MẪU)]` màu xanh lá nổi bật trên màn hình đăng nhập.
   - Khi bấm vào, hệ thống tự động đăng nhập bằng tài khoản thử nghiệm hợp lệ `testuser123@nexatech.vn` / `Password123456!` (đã xác thực trên máy chủ production Render và Supabase). Người chơi hoặc ban giám khảo chỉ cần 1 cú chạm là vào ngay game mà không cần gõ bất kỳ ký tự nào!
2. **Cầu nối Nhập liệu Di động (Mobile Prompt Bridge) & Nút `[⌨]`:**
   - Trong `game/main.py`, khi người dùng chạm vào ô nhập liệu hoặc chạm vào biểu tượng `[⌨]`, hệ thống tự động kích hoạt `platform.window.prompt()`.
   - Lệnh này kích hoạt hộp thoại nhập liệu nguyên bản của iOS/Android kèm bàn phím ảo đầy đủ (hỗ trợ gợi ý, autofill, gõ tiếng Việt, dán mật khẩu). Khi bấm OK, dữ liệu tự động đồng bộ vào trường dữ liệu Pygame.
3. **Nút Dán Mật khẩu `[📋 DÁN CLIPBOARD]`:**
   - Bổ sung nút dán trực tiếp từ bộ nhớ tạm để người dùng không cần gõ mật khẩu phức tạp trên điện thoại.

### 3.2. Cụm Nút Ảo Điều Khiển Cảm Ứng (Virtual Touch Controls cho Chế độ RPG)
Đã trang bị hệ thống nút ảo cảm ứng chuyên nghiệp trong `game/rpg/scene.py` và `game/rpg/player.py`:
- **Góc dưới bên trái (Di chuyển):**
  - Nút `◀` (Di chuyển Trái) & `▶` (Di chuyển Phải): Người chơi chỉ cần chạm và giữ ngón tay vào nút để nhân vật liên tục bước đi mượt mà; nhấc tay ra nhân vật dừng lại.
  - Nút `⚡ CHẠY`: Chạm một lần để bật/tắt chế độ chạy nhanh (Run Toggle).
- **Góc dưới bên phải (Hành động & Tương tác):**
  - Nút lớn `💬 TƯƠNG TÁC [E]`: Khi nhân vật đứng gần đồng nghiệp (Linh, Minh, Huy...) hoặc máy trạm/minigame, nút này tự động sáng đèn Cyber Green nổi bật. Chạm vào nút tương đương việc nhấn phím `[E]` trên máy tính!
  - **Tương tác trực tiếp bằng cách chạm màn hình (Direct Tap):** Người chơi có thể chạm trực tiếp vào nhân vật NPC hoặc máy tính trên màn hình để mở cuộc trò chuyện / kiểm tra bằng chứng ngay lập tức.
- **Thanh công cụ đáy màn hình:**
  - `📋 [J] NHIỆM VỤ`, `🗂 [B] BẰNG CHỨNG`, `⚖ [D] RA QUYẾT ĐỊNH`, `[ESC] VỀ MENU` đều được tối ưu kích thước để dễ dàng chạm bằng ngón tay.

### 3.3. Tối ưu Giao diện Màn hình & Trải nghiệm Trình duyệt
- **Banner nhắc nhở xoay ngang màn hình (Landscape Reminder):**
  - Trong `default.tmpl` và `game/build/web/index.html`, nếu người dùng cầm điện thoại ở chế độ dọc (`orientation: portrait`), một thanh thông báo tinh tế sẽ xuất hiện ở trên cùng:
    `🔄 Vui lòng xoay ngang điện thoại (Landscape) để hiển thị toàn màn hình và điều khiển tốt nhất!`
  - Khi xoay ngang điện thoại, thanh thông báo tự động ẩn và game bung rộng toàn màn hình chuẩn tỷ lệ 16:9 sắc nét.
- **Chặn cuộn/zoom ngoài ý muốn (`touch-action: none`):**
  - Cấu hình CSS ngăn trình duyệt phóng to hoặc giật màn hình khi người chơi chạm liên tục vào nút điều khiển.

---

## 4. KẾT QUẢ KIỂM THỬ TỰ ĐỘNG (TEST VERIFICATION)

Đã bổ sung bài kiểm thử tự động chuyên sâu `tests/test_mobile_controls.py` để kiểm chứng toàn bộ hành vi:
- `test_player_touch_input`: Xác nhận `Player` phản hồi chính xác với `touch_left`, `touch_right`, `touch_run`.
- `test_rpg_scene_touch_controls`: Xác nhận các nút ảo `◀`, `▶`, `⚡` điều khiển chuyển động nhân vật chính xác.
- `test_rpg_scene_touch_interact`: Xác nhận chạm nút `[E]` mở thành công hội thoại với NPC Linh.
- `test_main_game_login_quick_demo_and_prompt_buttons`: Xác nhận nút Đăng nhập nhanh và các nút nhập liệu hoạt động chuẩn xác.

**Kết quả chạy toàn bộ kiểm thử:**
```text
============================== 95 passed in 8.55s ==============================
- 95/95 test cases đạt 100% tỷ lệ thành công.
- Biên dịch byte-code: 0 lỗi cú pháp.
- Gói WebAssembly đã được đóng gói lại thành công với API endpoint chính thức.
```

---

## 5. HƯỚNG DẪN TRẢI NGHIỆM TRÊN ĐIỆN THOẠI CHO NGƯỜI CHƠI

1. **Truy cập game:** Mở trình duyệt trên điện thoại và vào đường dẫn:  
   👉 [https://cyberguard-5gu.pages.dev/](https://cyberguard-5gu.pages.dev/)
2. **Cài đặt màn hình:** Bật tính năng **Tự động xoay màn hình (Auto-Rotate)** trên điện thoại và **xoay ngang máy** để trải nghiệm ở kích thước tối ưu nhất.
3. **Đăng nhập:**
   - **Cách nhanh nhất:** Chạm vào nút màu xanh lá **`⚡ VÀO NHANH (TÀI KHOẢN MẪU)`** để vào thẳng phòng điều hành SOC.
   - **Hoặc nhập tài khoản riêng:** Chạm vào ô Email/Mật khẩu hoặc chạm biểu tượng **`[⌨]`**, bàn phím của điện thoại sẽ xuất hiện để bạn nhập.
4. **Trải nghiệm Gameplay:**
   - **Chế độ Mô phỏng (Simulation):** Chạm tay vào các ứng dụng NexaMail, Trình duyệt, xem bằng chứng và đưa ra quyết định.
   - **Chế độ Nhập vai (RPG Mode):**
     - Dùng ngón tay cái bên trái giữ nút **`◀`** hoặc **`▶`** để di chuyển nhân vật trong văn phòng; chạm **`⚡ CHẠY`** để tăng tốc.
     - Đi đến gần NPC Linh hoặc Minh, nút **`💬 TƯƠNG TÁC [E]`** bên phải sẽ sáng xanh, chạm vào để trò chuyện hoặc giải mã minigame!
