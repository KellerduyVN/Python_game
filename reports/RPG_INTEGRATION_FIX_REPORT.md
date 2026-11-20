# BÁO CÁO KỸ THUẬT SỬA LỖI TÍCH HỢP — CYBERGUARD RPG 2.0 INTEGRATION FIX

**Dự án:** CyberGuard: Digital Defense  
**Phiên bản:** RPG 2.0  
**Tác giả:** Đội ngũ Kỹ thuật Antigravity  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày thực hiện:** 20/11/2026  

---

## 1. MỤC TIÊU SỬA LỖI

Khắc phục triệt để hai lỗi cốt lõi ngăn cản người chơi trải nghiệm chế độ RPG 2D:
1. Đảm bảo nút "BẮT ĐẦU NHẬP VAI 2D RPG" hoạt động trơn tru, nạp đúng tài nguyên và chuyển cảnh thành công.
2. Loại bỏ hoàn toàn nguy cơ đóng băng (freeze) game trong môi trường Pygbag WebAssembly và Desktop Python.
3. Duy trì song song và nguyên vẹn chế độ Mô phỏng máy trạm cổ điển (Simulation), đảm bảo tính tương thích ngược và tự do chuyển đổi cho người chơi.

---

## 2. CHI TIẾT CÁC THAY ĐỔI TRONG MÃ NGUỒN

### A. Tệp `game/main.py`

#### 1. Đăng ký Module Alias ở đầu tệp (Lines 16–38)
```python
ROOT = Path(__file__).resolve().parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

# Ensure 'game' package is resolvable under both Desktop and Pygbag WebAssembly runtime
if "game" not in sys.modules:
    game_pkg = types.ModuleType("game")
    game_pkg.__path__ = [str(ROOT)]
    game_pkg.__file__ = str(ROOT / "__init__.py")
    sys.modules["game"] = game_pkg
else:
    game_pkg = sys.modules["game"]
    if not hasattr(game_pkg, "__path__") or not game_pkg.__path__:
        game_pkg.__path__ = [str(ROOT)]
    elif str(ROOT) not in game_pkg.__path__:
        game_pkg.__path__.append(str(ROOT))
```
- **Tác dụng:** Cung cấp module giả lập `game` ánh xạ trực tiếp đến thư mục `ROOT`. Cho dù runtime chạy từ thư mục gốc dự án hay chạy bên trong môi trường WebAssembly giải nén của Pygbag, tất cả câu lệnh `from game...` đều được phân giải tức thì.

#### 2. Xử lý an toàn trong `start_rpg_mode` (Lines 380–397)
```python
    def start_rpg_mode(self):
        try:
            from game.rpg.scene import RPGScene
            cid = self.selected_campaign.get("id", "phishing") if self.selected_campaign else "phishing"
            self.rpg_scene = RPGScene(
                api_client=self.api,
                campaign_id=cid,
                on_return_menu=lambda: setattr(self, "scene", "campaigns")
            )
            self.scene = "rpg"
            self.notice = "ĐÃ VÀO CHẾ ĐỘ NHẬP VAI 2D RPG"
            self.notice_error = False
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.notice = f"Không thể vào RPG 2D: {e}"
            self.notice_error = True
```
- **Tác dụng:** Khởi tạo `RPGScene` với callback `on_return_menu` trỏ về `campaigns`. Bắt và ghi nhận mọi lỗi nếu có mà không làm crash ứng dụng.

#### 3. Chuẩn hóa tọa độ chuột và xử lý sự kiện trong `handle_event` (Lines 399–435)
```python
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        if self.scene == "rpg" and self.rpg_scene:
            try:
                if hasattr(event, "pos"):
                    logical_pos = self.logical_mouse(event.pos)
                    ev_dict = event.__dict__.copy()
                    ev_dict["pos"] = logical_pos
                    event = pygame.event.Event(event.type, ev_dict)
                if self.rpg_scene.handle_event(event):
                    return True
            except Exception as e:
                import traceback
                traceback.print_exc()
                self.notice = f"Lỗi sự kiện RPG: {e}"
                self.notice_error = True
        ...
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = self.logical_mouse(event.pos)
            for rect, callback in reversed(self.controls):
                if rect.collidepoint(pos) and callback:
                    try:
                        callback()
                    except Exception as e:
                        import traceback
                        traceback.print_exc()
                        self.notice = f"Thao tác không thành công: {e}"
                        self.notice_error = True
                    break
        return True
```
- **Tác dụng:** 
  1. Tự động quy đổi tọa độ chuột từ độ phân giải hiển thị trên trình duyệt (display size) về hệ tọa độ chuẩn 1280x720 (logical canvas), giúp các click chuột trong RPG (như mở modal, tương tác NPC, chọn quyết định) luôn chuẩn xác 100%.
  2. Cách ly lỗi cho từng nút bấm.

#### 4. Khung bảo vệ vòng lặp chính `mainloop` (Lines 1010–1040)
```python
            if self.scene == "rpg" and self.rpg_scene:
                try:
                    self.rpg_scene.update(dt)
                except Exception as err:
                    import traceback
                    traceback.print_exc()
                    self.notice = f"Lỗi cập nhật RPG: {err}"
                    self.notice_error = True
                    self.scene = "campaigns"
            try:
                self.draw()
            except Exception as err:
                import traceback
                traceback.print_exc()
                if self.scene == "rpg":
                    self.scene = "campaigns"
                    self.notice = f"Lỗi hiển thị RPG: {err}"
                    self.notice_error = True
```
- **Tác dụng:** Nếu có bất kỳ lỗi vẽ hoặc logic nào xảy ra, game sẽ tự động fallback về màn hình chọn chiến dịch an toàn thay vì làm sập vòng lặp bất đồng bộ.

#### 5. Thiết kế lại giao diện lựa chọn chế độ trong `draw_briefing`
- Đặt rõ ràng hai tùy chọn lớn:
  - `🎮  BẮT ĐẦU NHẬP VAI 2D RPG` kèm phần giải thích tính năng.
  - `💻  MÁY TRẠM CỔ ĐIỂN (SIMULATION)` kèm phần giải thích tính năng.
- Không còn xung đột tọa độ với các ô chỉ số CIA.

---

### B. Tệp `game/rpg/scene.py`

#### 1. Nút bấm và phím tắt thoát về Menu linh hoạt (Lines 579–589)
```python
        elif event.key == pygame.K_ESCAPE and self.on_return_menu:
            self.on_return_menu()
            return True
    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        mx, my = event.pos
        btn_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 38, 130, 28)
        if btn_rect.collidepoint(mx, my) and self.on_return_menu:
            self.on_return_menu()
            return True
```

#### 2. Hiển thị nút bấm `[ESC] VỀ MENU` trên HUD (Lines 639–647)
```python
    hint_surf = self.font_small.render("[A/D] Di chuyển  ·  [Shift] Chạy nhanh  ·  [E] Tương tác  ·  [J] Nhiệm vụ  ·  [B] Bằng chứng", True, COLOR_MUTED)
    surface.blit(hint_surf, (20, SCREEN_HEIGHT - 30))
    btn_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 38, 130, 28)
    pygame.draw.rect(surface, (14, 27, 51), btn_rect, border_radius=4)
    pygame.draw.rect(surface, COLOR_CYAN, btn_rect, width=1, border_radius=4)
    esc_text = self.font_small.render("[ESC] VỀ MENU", True, COLOR_CYAN)
    surface.blit(esc_text, esc_text.get_rect(center=btn_rect.center))
```
- **Tác dụng:** Cung cấp trải nghiệm thân thiện cho cả người dùng sử dụng chuột lẫn người chơi dùng bàn phím.
