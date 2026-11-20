# BÁO CÁO FRONTEND, GIAO DIỆN VÀ WEBASSEMBLY RUNTIME
## DỰ ÁN CYBERGUARD: DIGITAL DEFENSE (BRANCH: `feature/rpg-2.0`)

**Thời điểm đánh giá:** 20/11/2026  
**Công nghệ:** Pygame 2.6.1, Pygbag 0.9.3, WebAssembly (Wasm), Emscripten Python 3.12, HTML5 Canvas.  
**Môi trường thử nghiệm:**
- **Desktop:** Windows 11 Native Python 3.12 (DirectX / SDL2)
- **WebAssembly:** Chrome / Edge chạy trên `http://127.0.0.1:8000`

---

## 1. TỔNG QUAN VỀ KIẾN TRÚC FRONTEND VÀ TƯƠNG THÍCH ĐA NỀN TẢNG

CyberGuard được xây dựng để chạy song song trên 2 môi trường mà không cần phân nhánh mã nguồn:
1. **Desktop Native:** Dành cho người dùng trải nghiệm cục bộ với hiệu năng cao, màn hình có thể co giãn linh hoạt (`pygame.RESIZABLE`).
2. **WebAssembly (Pygbag):** Dành cho người chơi trải nghiệm trực tiếp trên trình duyệt web mà không cần cài đặt Python.

```mermaid
flowchart LR
    subgraph Shared Codebase ["Mã Nguồn Chung (game/)"]
        Core["Game Engine & Scenes"]
        RPG["2D RPG World & Systems"]
        UI["UI Controls & Text Wrapping"]
        API["ApiClient (Dual Backend Bridge)"]
    end

    SharedCodebase -->|Native Build| Desktop["Desktop Executable (Pygame Native)"]
    SharedCodebase -->|Pygbag Packaging| Web["Browser WebAssembly (Emscripten Wasm)"]

    Web -->|JavaScript Bridge| JSBridge["platform.window.CyberGuardFetch"]
    Desktop -->|Python urllib| NativeNet["urllib.request / asyncio"]
```

---

## 2. QUY TRÌNH ĐÓNG GÓI VÀ VẬN HÀNH WEBASSEMBLY (PYGBAG 0.9.3)

### 2.1. Đóng Gói Ứng Dụng (`deployment/build_web.py`)
Script đóng gói tự động kiểm tra, quét thư mục và nén toàn bộ 37 tệp cần thiết vào cấu trúc phân phối web tại `game/build/web/`:
- **Code Engine:** `main.py`, `ui.py`, `engine.py`, `api.py`, `rules.py`, `scenarios.py`, `config.json`.
- **Hệ Thống RPG 2D:** 14 tệp trong `game/rpg/` (camera, player, world, dialogue, quest, evidence, threat, collision, text_util...).
- **Minigames:** 5 tệp trong `game/rpg/minigames/` (email_inspector, packet_analyzer, sandbox, url_scanner).
- **Phông Chữ Tiếng Việt:** 3 tệp phông `BeVietnamPro` (Regular, SemiBold, Bold) và giấy phép `OFL.txt`.
- **Tài Nguyên Đồ Họa:** `shield_logo.png`, `command_center_background.png`, `linh_mentor.png`.

### 2.2. Vận Hành Máy Chủ Pygbag Web
Khởi động máy chủ với tham số tối ưu hóa luồng:
```bash
python -m pygbag --bind 127.0.0.1 --port 8000 --ume_block 0 game
```
- Cờ `--ume_block 0`: Loại bỏ màn hình chờ chặn người dùng, cho phép game tự động khởi tạo luồng chạy WebAssembly ngay khi tải trang.
- Đã kiểm tra kết nối: `Invoke-WebRequest -Uri 'http://127.0.0.1:8000/'` trả về **HTTP 200 OK** với bộ nạp `pythons.js` hoạt động hoàn hảo.

---

## 3. CƠ CHẾ BẤT ĐỒNG BỘ (ASYNC I/O) VÀ VÒNG LẶP CHỐNG TREO TRÌNH DUYỆT

Trong môi trường trình duyệt, JavaScript và WebAssembly chạy trên cùng một luồng giao diện chính (Main Thread). Nếu một hàm Python thực hiện vòng lặp `while True` hoặc gọi HTTP đồng bộ, trình duyệt sẽ bị "đóng băng" (Freeze) và kích hoạt cảnh báo *"Page Unresponsive"*.

CyberGuard giải quyết triệt để vấn đề này qua 2 cơ chế:
1. **Async Main Loop:** Toàn bộ vòng lặp trò chơi trong `game/main.py` được viết dưới dạng hàm `async def main()` với lệnh `await asyncio.sleep(0)` ở cuối mỗi frame. Thao tác này giải phóng quyền điều khiển cho bộ lập lịch của trình duyệt để vẽ giao diện và xử lý sự kiện DOM.
2. **Cầu Nối Gọi API Trên Trình Duyệt (`CyberGuardFetch`):**
   Vì các thư viện HTTP socket chuẩn của Python bị chặn trong sandbox Wasm, `game/api.py` sử dụng đoạn mã JavaScript Bridge được nhúng trực tiếp:
   ```javascript
   window.CyberGuardFetch = async function(url, method, headersJson, bodyText) { ... };
   ```
   Bridge này tận dụng hàm `window.fetch()` nguyên bản của trình duyệt, hỗ trợ gửi request kèm CORS và Header `Authorization: Bearer <token>` mượt mà.

---

## 4. XỬ LÝ GIAO DIỆN TIẾNG VIỆT VÀ CHỐNG TRÀN CHỮ (UI OVERFLOW FIX)

### 4.1. Nhúng Phông Chữ Chuẩn `Be Vietnam Pro`
- Game tích hợp sẵn bộ phông chữ mã nguồn mở `Be Vietnam Pro` hỗ trợ 100% bảng mã ký tự tiếng Việt có dấu.
- Cơ chế Fallback tự động: nếu hệ thống gặp lỗi tải phông tệp, game sẽ tự động chuyển sang phông hệ thống (Arial/Segoe UI) mà không bao giờ bị crash ứng dụng.

### 4.2. Thuật Toán Tự Động Xuống Dòng (`wrap_text`) Tại `game/rpg/text_util.py`
Để giải quyết triệt để lỗi chữ bị tràn khung viền trong Quest Journal và Evidence Cards:
- Hàm `wrap_text(text, font, max_width)` chia tách đoạn văn thành các từ (tokens), tính toán độ dài chuỗi tích lũy bằng `font.size(word)[0]`.
- Khi độ dài vượt quá `max_width - padding`, hàm sẽ tự động bẻ dòng tại vị trí khoảng trắng gần nhất, không bao giờ cắt cụt từ giữa chừng.
- Tự động nhận diện ký tự xuống dòng `\n` có sẵn trong kịch bản nghiệp vụ.

### 4.3. Nâng Cấp Ô Nhập Liệu (Input Field Clipboard & Key Repeating)
Đáp ứng phản ánh của người dùng về việc không thể dán tài khoản hoặc xóa nhanh:
- **Dán từ Clipboard:** Bắt tổ hợp phím `Ctrl + V` (hoặc `Cmd + V` trên Mac), lấy chuỗi từ clipboard hệ thống và chèn vào vị trí con trỏ.
- **Chọn tất cả:** Bắt tổ hợp `Ctrl + A` để bôi đen toàn bộ văn bản.
- **Xóa nhanh:** Tích hợp cơ chế lặp phím của Pygame (`pygame.key.set_repeat(400, 40)`), cho phép người chơi giữ phím `Backspace` hoặc `Delete` để xóa liên tục ký tự mượt mà.

### 4.4. Tính Toán Tọa Độ Chuột Khi Co Giãn Màn Hình (Viewport Scaling)
Trong file `game/ui.py`:
- Trò chơi duy trì một Surface ảo chuẩn độ phân giải $1280 \times 720$ (tỷ lệ 16:9).
- Khi người dùng phóng to/thu nhỏ cửa sổ hoặc chuyển chế độ Toàn màn hình (`F11`), hàm chuyển đổi tọa độ sẽ chuẩn hóa vị trí chuột từ kích thước cửa sổ thực tế về hệ tọa độ chuẩn của game.
- Đảm bảo người chơi luôn click trúng 100% vào các nút bấm, ô nhập liệu và đối tượng tương tác dù ở bất kỳ kích thước màn hình nào.

---

## 5. KẾT LUẬN

Tầng Frontend và WebAssembly Runtime của dự án CyberGuard đã được tối ưu hóa toàn diện, vận hành ổn định trên cả máy tính để bàn và trình duyệt web, mang lại trải nghiệm mượt mà, phản hồi nhanh và thẩm mỹ cao.
