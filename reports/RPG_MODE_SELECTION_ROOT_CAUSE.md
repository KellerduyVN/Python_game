# BÁO CÁO PHÂN TÍCH NGUYÊN NHÂN GỐC — LỖI CHỌN CHẾ ĐỘ RPG 2D (LỖI 1)

**Dự án:** CyberGuard: Digital Defense  
**Phiên bản:** RPG 2.0  
**Môi trường:** Python 3.12, Pygame-CE, Pygbag WebAssembly (Browser)  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày thực hiện:** 20/11/2026  

---

## 1. TỔNG QUAN HIỆN TƯỢNG

Người chơi sau khi đăng nhập thành công và tiến vào màn hình nhiệm vụ / chiến dịch gặp phải tình trạng:
- Màn hình hiển thị hai lựa chọn chế độ: **Nhập vai 2D RPG** và **Mô phỏng máy trạm cổ điển (Simulation)**.
- Khi người chơi nhấp vào nút trải nghiệm **Nhập vai 2D RPG**, trò chơi không chuyển sang màn chơi RPG 2D mà dường như không phản hồi hoặc chỉ vào được chế độ cổ điển.
- Người chơi có cảm giác hệ thống bị ép buộc chỉ cho phép chạy chế độ cũ, nút RPG 2D không được kích hoạt hoặc không kết nối đúng logic.

---

## 2. NGUYÊN NHÂN GỐC RỄ ĐỘC LẬP (ROOT CAUSE)

Qua quá trình điều tra mã nguồn và mô phỏng luồng thực thi:

### A. Khác biệt trong cơ chế chuyển Scene giữa hai chế độ
- Nút **"MÁY TRẠM CỔ ĐIỂN (SIMULATION)"** thực hiện lệnh:
  ```python
  lambda: setattr(self, "scene", "simulation")
  ```
  Lệnh này chỉ đơn giản gán giá trị chuỗi `"simulation"` vào thuộc tính `self.scene`. Tất cả các hàm vẽ (`draw_simulation`) và xử lý sự kiện mô phỏng cổ điển đã được định nghĩa sẵn trong `game/main.py`, hoàn toàn không cần nạp thêm bất kỳ module ngoại vi nào. Do đó, chế độ cổ điển luôn chuyển cảnh thành công.
- Ngược lại, nút **"BẮT ĐẦU NHẬP VAI 2D RPG"** gọi callback:
  ```python
  self.start_rpg_mode
  ```
  Bên trong `start_rpg_mode`:
  ```python
  def start_rpg_mode(self):
      from game.rpg.scene import RPGScene
      cid = self.selected_campaign.get("id", "phishing") if self.selected_campaign else "phishing"
      self.rpg_scene = RPGScene(api_client=self.api, campaign_id=cid, on_return_menu=lambda: setattr(self, "scene", "campaigns"))
      self.scene = "rpg"
  ```
  Lệnh `from game.rpg.scene import RPGScene` bị sập ngay lập tức tại bước import khi chạy trên WebAssembly (do cấu trúc giải nén của Pygbag không có package tên `game` trên `sys.path`).

### B. Thiếu cơ chế bọc biệt lập (Isolation) và xử lý ngoại lệ trong Callback
- Lệnh gọi `callback()` trong `handle_event` và `handle_key` trước đây được gọi trực tiếp không có khối `try ... except`:
  ```python
  elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
      pos = self.logical_mouse(event.pos)
      for rect, callback in reversed(self.controls):
          if rect.collidepoint(pos) and callback:
              callback()  # <--- Bất kỳ Exception nào tại đây sẽ làm sập toàn bộ mainloop!
              break
  ```
- Khi `start_rpg_mode()` ném ngoại lệ `ModuleNotFoundError`, lệnh gán `self.scene = "rpg"` ở dòng tiếp theo **hoàn toàn không được chạm tới**.
- Do đó, Scene của game vẫn giữ nguyên ở màn hình Briefing, người dùng thấy nút bấm không chuyển cảnh, tạo ra triệu chứng "nút RPG 2D không vào được, chỉ vào được chế độ cổ điển".

### C. Bố cục giao diện chồng lấn (UI Hitbox Collision)
- Trước bản sửa đổi, các ô thống kê điểm bảo vệ ban đầu (Bí mật, Toàn vẹn, Khả dụng, Vệ sinh số) được vẽ tại tọa độ `y = 416` và `y = 468` với chiều cao 39px (kết thúc tại `y = 507`).
- Nút "BẮT ĐẦU NHẬP VAI 2D RPG" được đặt tại tọa độ `y = 475`, đè trực tiếp lên 2 ô thống kê bên dưới, gây xung đột hiển thị và tạo ấn tượng giao diện chưa hoàn thiện.

---

## 3. GIẢI PHÁP KHẮC PHỤC TRIỆT ĐỂ

1. **Thiết lập Module Alias toàn diện:** Đảm bảo `game.rpg.scene` có thể được nạp an toàn và chuẩn xác trên cả môi trường Desktop lẫn Pygbag WebAssembly.
2. **Bọc an toàn `start_rpg_mode`:** Sử dụng khối `try ... except Exception as e` để bắt mọi ngoại lệ tiềm ẩn, ghi log chi tiết, cập nhật thông báo lỗi trực quan (`self.notice`) và không làm đứt gãy luồng xử lý của game.
3. **Bọc `try ... except` cho toàn bộ Callback điều khiển:** Trong `handle_event` và `handle_key`, mọi hành động nhấp chuột hoặc phím bấm đều được cách ly, bảo vệ game khỏi bị sập do lỗi ngoài ý muốn.
4. **Tái cấu trúc bố cục màn hình Briefing:**
   - Đặt hai chế độ chơi riêng biệt với độ ưu tiên rõ ràng:
     - `🎮  BẮT ĐẦU NHẬP VAI 2D RPG (KHUYÊN DÙNG)`: Nút bấm lớn màu Cyan, kèm mô tả tính năng nhập vai, tương tác NPC và điều tra sự cố thực tế.
     - `💻  MÁY TRẠM CỔ ĐIỂN (SIMULATION)`: Nút bấm thứ cấp, phục vụ người chơi muốn phân tích email/log dạng văn bản cổ điển.
   - Bố trí khoảng cách tọa độ khoa học, hoàn toàn không còn tình trạng chồng đè hitbox hay che khuất thông tin.
5. **Hỗ trợ chuyển đổi hai chiều:** Bổ sung cơ chế thoát từ RPG về màn hình chiến dịch thông qua cả phím `ESC` và nút bấm chuột `[ESC] VỀ MENU` trực quan trên thanh trạng thái.
