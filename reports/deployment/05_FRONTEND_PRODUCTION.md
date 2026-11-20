# BÁO CÁO KỸ THUẬT: CHUẨN BỊ FRONTEND CHO CLOUDFLARE PAGES
## Đóng Gói Pygbag WebAssembly, Quản Trị Cấu Hình API & Xử Lý Cold Start

**Mã tài liệu:** `DEPLOY-FRONTEND-05`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày chuẩn bị:** 21/11/2026  
**Nền tảng:** Cloudflare Pages (Free Tier)  
**Công nghệ:** Pygame-CE, Pygbag WebAssembly, HTML5 Canvas  
**Chi phí:** 0 USD/tháng  

---

## 1. NGUYÊN TẮC VẬN HÀNH CLOUDFLARE PAGES FREE TIER

1. **Lưu trữ Tĩnh Toàn cầu (Static Edge Hosting):** Cloudflare Pages phục vụ tệp tin tĩnh (HTML, JS, WASM, hình ảnh, phông chữ) từ mạng lưới máy chủ CDN toàn cầu, có tốc độ tải trang cực nhanh và băng thông không giới hạn ở gói Free.
2. **Không Lưu Secrets trên Client:** Mã nguồn WebAssembly và JavaScript chạy trên trình duyệt người dùng. Tuyệt đối không nhúng `SECRET_KEY`, Database Password hay Admin Credentials vào gói build frontend.
3. **Phân giải Địa chỉ Backend Động (Dynamic API Resolution):** Không hardcode `127.0.0.1:8001` trong mã nguồn. Frontend phải tự động nhận diện địa chỉ Backend Render Production.

---

## 2. QUY TRÌNH BUILD & ĐÓNG GÓI WEBASSEMBLY

### 2.1. Lệnh Build Chính Thức
Dự án đã có kịch bản tối ưu `deployment/build_web.py`:
```powershell
.\.venv\Scripts\python.exe deployment\build_web.py
```
Quá trình này thực thi:
1. Thu thập 41 tệp tin mã nguồn Python (`game/*.py`, `game/rpg/*.py`, `game/rpg/minigames/*.py`).
2. Thu thập toàn bộ phông chữ tiếng Việt (`game/fonts/*.ttf`), hình ảnh (`*.png`), cấu hình kịch bản (`game/data/campaigns.json`).
3. Đóng gói vào tệp zip nhị phân nén của Pygbag.
4. Xuất bản thư mục đích: `game/build/web/` chứa `index.html` và favicon.

### 2.2. Cấu hình Cloudflare Pages Build Settings
Khi kết nối kho Git với Cloudflare Pages:
- **Project Name:** `cyberguard`
- **Production Branch:** `feature/rpg-2.0`
- **Framework Preset:** `None`
- **Build Command:** `python -m pip install -r requirements.txt && python deployment/build_web.py` (hoặc build sẵn và push thư mục `game/build/web`).
- **Build Output Directory:** `game/build/web`
- **Root Directory:** `/`

---

## 3. CƠ CHẾ PHÂN GIẢI API URL ĐA TẦNG

Trong `game/api.py`, cơ chế phân giải địa chỉ backend được thiết lập theo thứ tự ưu tiên:

```mermaid
flowchart TD
    A["Khởi tạo Game Client"] --> B{"1. Có query param ?api=... không?"}
    B -- Có --> C["Sử dụng URL từ Query Param"]
    B -- Không --> D{"2. Có biến window.CYBERGUARD_API_URL không?"}
    D -- Có --> E["Sử dụng URL từ window injection"]
    D -- Không --> F{"3. Có biến môi trường GAME_API_URL không?"}
    F -- Có --> G["Sử dụng GAME_API_URL"]
    F -- Không --> H{"4. Có cấu hình trong game/config.json không?"}
    H -- Có --> I["Sử dụng api_url trong config.json"]
    H -- Không --> J["Fallback: http://127.0.0.1:8001"]
```

### Lợi ích thực tế:
- **Linh hoạt tuyệt đối:** Giảng viên hoặc người chơi có thể mở URL game với tham số:
  `https://cyberguard.pages.dev/?api=https://cyberguard-api.onrender.com`
  mà không cần phải biên dịch lại gói WebAssembly mỗi khi thay đổi backend!
- Có thể cấu hình trực tiếp trong tệp `game/config.json` của nhánh production:
  ```json
  {"api_url": "https://cyberguard-api.onrender.com"}
  ```

---

## 4. XỬ LÝ ĐẶC THÙ COLD START CỦA RENDER FREE TIER

- **Vấn đề:** Khi Render Free ở trạng thái ngủ (sau 15 phút không dùng), request đầu tiên đánh thức container sẽ mất khoảng 30 đến 50 giây.
- **Giải pháp:**
  1. Nâng timeout của `window.CyberGuardFetch` trong `game/api.py` từ 10 giây lên **50 giây** (`50.000ms`).
  2. Bổ sung cơ chế thông báo trạng thái trên giao diện:
     - Khi đang chờ phản hồi > 3 giây, dòng chữ thông báo tự động chuyển sang:
       `"ĐANG KẾT NỐI MÁY CHỦ... (RENDER COLD START CÓ THỂ MẤT 30-50S)"`
     - Có chỉ báo hoạt động (Busy indicator) để người chơi biết hệ thống đang đánh thức máy chủ đám mây, không phải bị đơ.
  3. Cơ chế Retry có giới hạn: Tối đa 2 lần thử lại khi gặp timeout, tuyệt đối không gửi request lặp vô hạn gây cạn kiệt tài nguyên mạng.

---

## 5. KẾT LUẬN

Frontend Pygbag WebAssembly đã được đóng gói chuẩn mực, không chứa đường dẫn tuyệt đối Windows, không lưu giữ secret và hoàn toàn tương thích để triển khai công khai trên Cloudflare Pages Free Tier.
