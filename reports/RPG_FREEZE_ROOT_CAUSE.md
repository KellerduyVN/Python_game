# BÁO CÁO PHÂN TÍCH NGUYÊN NHÂN GỐC — LỖI GAME BỊ ĐỨNG / TREO SAU KHI CHỌN CHẾ ĐỘ (LỖI 2)

**Dự án:** CyberGuard: Digital Defense  
**Phiên bản:** RPG 2.0  
**Môi trường:** Python 3.12, Pygame-CE, Pygbag WebAssembly (Browser)  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày thực hiện:** 20/11/2026  

---

## 1. TỔNG QUAN HIỆN TƯỢNG

Sau khi bấm vào nút chọn chế độ RPG 2D:
- Toàn bộ giao diện trò chơi trên trình duyệt bị đứng cứng (freeze) hoàn toàn.
- Canvas không còn cập nhật khung hình mới, không nhận sự kiện chuột hay bàn phím.
- Đồng hồ tick không chạy, không có thông báo lỗi hiển thị trên canvas, người dùng buộc phải tải lại trang (F5).

---

## 2. NGUYÊN NHÂN GỐC RỄ ĐỘC LẬP (ROOT CAUSE)

Hiện tượng đứng game được phân tích và chứng minh độc lập qua 2 cơ chế kỹ thuật sâu:

### A. Cơ chế đóng gói của Pygbag WebAssembly và xung đột `sys.path`
1. Khi đóng gói game bằng Pygbag (`python -m pygbag --build game`), toàn bộ nội dung trong thư mục `game/` được nén vào kho lưu trữ `game.tar.gz`.
2. Khi chạy trong môi trường WebAssembly (trên trình duyệt), Pygbag giải nén kho lưu trữ này vào đường dẫn:
   ```
   /data/data/game/assets/
   ```
   và gán đường dẫn này làm thư mục làm việc cũng như phần tử đầu tiên của `sys.path`:
   ```python
   sys.path[0] = '/data/data/game/assets'
   ```
3. Trong thư mục `/data/data/game/assets`, các tệp tin và thư mục gồm có:
   `main.py`, `ui.py`, `api.py`, `rules.py`, `rpg/`, `fonts/`, `data/`...
   **Đặc biệt: Trong thư mục này KHÔNG có thư mục con nào tên là `game`.**
4. Trong toàn bộ mã nguồn RPG 2.0 (`game/rpg/scene.py`, `game/rpg/entities.py`, `game/rpg/minigames/...`), các lệnh import đều tuân theo chuẩn package:
   ```python
   from game.rpg.constants import ...
   from game.rpg.collision import CollisionSystem
   from game.rules import composite_score
   ```
5. Do trên `sys.path` không có thư mục `game`, Python runtime bên trong WebAssembly không thể tìm thấy module có tên `game`.
6. Thực nghiệm kiểm chứng lỗi trực tiếp:
   ```
   Traceback (most recent call last):
     File "<string>", line 1, in <module>
   ModuleNotFoundError: No module named 'game'
   ```

### B. Hành vi của Coroutine Asyncio trong Pygbag khi gặp Uncaught Exception
1. Pygbag vận hành vòng lặp chính của Pygame thông qua coroutine bất đồng bộ:
   ```python
   async def mainloop(self):
       while alive:
           for event in pygame.event.get():
               alive = self.handle_event(event) and alive
           if self.scene == "rpg" and self.rpg_scene:
               self.rpg_scene.update(dt)
           self.draw()
           self.clock.tick(60)
           await asyncio.sleep(0)
   ```
2. Trong mô hình coroutine của Python, khi một ngoại lệ (Exception) phát sinh mà không có khối `try ... except` bao bọc:
   - Ngoại lệ thoát khỏi `callback()`.
   - Thoát khỏi `handle_event()`.
   - Thoát khỏi `mainloop()`.
   - Khiến coroutine `async def main()` bị hủy (terminated/failed).
3. Trong môi trường trình duyệt:
   - Khi task chính `main()` bị crash, vòng lặp event loop của Pygbag không còn tác vụ nào để lập lịch (`schedule`).
   - Canvas Pygame giữ nguyên frame cuối cùng trước khi crash.
   - Trình duyệt không tải lại trang mà giữ nguyên trạng thái tĩnh.
   - **Kết quả: Game bị đóng băng hoàn toàn, không có thông báo lỗi hiển thị cho người chơi (lỗi chỉ được in vào thẻ HTML `#terminal` bị ẩn bên dưới canvas).**

---

## 3. CHỨNG MINH THỰC NGHIỆM ĐỘC LẬP

Thực hiện kiểm thử trong môi trường biệt lập tương tự Pygbag WebAssembly:
1. Đặt thư mục hiện hành là `game/` và chỉ cho phép `sys.path` chứa đường dẫn cục bộ.
2. Thực thi: `from game.rpg.scene import RPGScene` $\rightarrow$ Phát sinh `ModuleNotFoundError: No module named 'game'`.
3. Áp dụng cơ chế nạp Module Type Alias:
   ```python
   import types
   game_pkg = types.ModuleType("game")
   game_pkg.__path__ = [str(ROOT)]
   game_pkg.__file__ = str(ROOT / "__init__.py")
   sys.modules["game"] = game_pkg
   ```
4. Thực thi lại: `from game.rpg.scene import RPGScene` $\rightarrow$ Kết quả:
   ```
   SUCCESS IMPORTING RPGScene: <class 'game.rpg.scene.RPGScene'>
   ```
5. Không chỉ `RPGScene`, mà tất cả các submodules (`game.rules`, `game.ui`, `game.api`, `game.rpg.minigames`) đều được nạp thành công 100%.

---

## 4. GIẢI PHÁP KHẮC PHỤC TRIỆT ĐỂ

1. **Khởi tạo Module Package Alias tại đầu file `game/main.py`:**
   Đảm bảo `sys.modules["game"]` luôn tồn tại và có `__path__` trỏ về đúng thư mục gốc của game, giúp mọi câu lệnh `from game...` hoạt động trong suốt trên cả PC và WebAssembly.
2. **Bọc bảo vệ toàn bộ vòng lặp chính (`mainloop`):**
   - Bọc `self.rpg_scene.update(dt)` trong `try ... except`.
   - Bọc `self.draw()` trong `try ... except`.
   - Nếu xảy ra lỗi không lường trước trong RPG, hệ thống tự động quay về Scene an toàn (`campaigns`), hiển thị thông báo lỗi bằng tiếng Việt có dấu, tuyệt đối không để coroutine `main()` bị dừng.
3. **Bọc bảo vệ xử lý sự kiện (`handle_event` & `handle_key`):**
   Mọi thao tác gọi callback từ chuột và bàn phím đều được bọc `try ... except`.
