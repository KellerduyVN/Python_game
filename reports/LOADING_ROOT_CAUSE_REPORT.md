# BÁO CÁO PHÂN TÍCH NGUYÊN NHÂN GỐC LỖI LOADING VÔ HẠN (INFINITE LOADING ROOT CAUSE REPORT)

**Dự án:** CyberGuard: Digital Defense  
**Ngày lập báo cáo:** 20/11/2026  
**Môi trường thử nghiệm:** WebAssembly (Pygbag 0.9.3) + Pygame CE 2.5.7 + FastAPI Backend (Uvicorn) + Chromium Headless (Playwright)  
**Nhánh Git:** `feature/rpg-2.0`  

---

## 1. TỔNG QUAN HIỆN TƯỢNG LỖI

Khi người dùng khởi động ứng dụng CyberGuard theo hướng dẫn trong tài liệu (`uvicorn backend.app:app --host 127.0.0.1 --port 8001` và `python -m pygbag game`), mở trình duyệt tại địa chỉ `http://localhost:8000`, trình duyệt hiển thị một khung thông báo cố định:

```html
<div id="infobox">Loading, please wait ...</div>
```

Ứng dụng bị mắc kẹt hoàn toàn tại màn hình này. Người dùng chờ đợi trong thời gian dài nhưng giao diện không chuyển sang màn hình Đăng nhập, Đăng ký hoặc Briefing. Không có nút bấm nào để thử lại hay thông báo lỗi chi tiết.

---

## 2. PHÂN TÍCH NGUYÊN NHÂN GỐC (ROOT CAUSE ANALYSIS)

Qua quá trình điều tra toàn diện kiến trúc khởi động, mạng và runtime, đội ngũ kỹ thuật đã cô lập và xác định được **3 nguyên nhân gốc rễ liên hoàn** dẫn đến hiện tượng trên:

### Nguyên nhân 1: Cơ chế Chặn Tương tác Phương tiện Mặc định của Pygbag (`ume_block: 1`)
- **Cơ chế hoạt động của Pygbag:** Do chính sách tự động phát âm thanh (Autoplay Audio Policy) của các trình duyệt hiện đại (Chrome, Edge, Firefox), Pygbag mặc định đặt cờ `--ume_block=1` khi khởi chạy lệnh `python -m pygbag game`.
- **Hệ quả trong template Web:** Trong tệp template `index.html` của Pygbag, vòng lặp bất đồng bộ sau được thực thi:
  ```python
  if not platform.window.MM.UME:
      msg = "Ready to start ! Please click/touch page"
      platform.window.infobox.innerText = msg
      while not platform.window.MM.UME:
          await asyncio.sleep(0.1)
  await shell.source(main, callback=ui_callback)
  platform.window.infobox.style.display = "none"
  ```
- **Điểm nghẽn:** 
  1. Hộp `#infobox` ban đầu chứa chuỗi tĩnh `"Loading, please wait ..."`.
  2. Người dùng nhìn thấy chữ "Loading" và nghĩ rằng ứng dụng đang tải dữ liệu ngầm nên ngồi chờ đợi mà không tương tác.
  3. Trên các trình duyệt Chromium không phải Safari, cờ tự động mở khóa `MM.UME` không được kích hoạt nếu không có hành vi bấm chuột (click) chính xác vào trang.
  4. Nếu không có tương tác người dùng, vòng lặp `while not platform.window.MM.UME` chạy vô tận, khiến `shell.source(main)` không bao giờ được gọi và lệnh ẩn `#infobox` (`style.display = "none"`) không bao giờ được thực thi.

---

### Nguyên nhân 2: Xung đột Chính sách Bảo mật Trình duyệt COEP giữa `localhost` và `127.0.0.1`
- **Chính sách Cross-Origin Embedder Policy (COEP):** Pygbag máy chủ cục bộ đặt header bảo mật cách ly tài nguyên trình duyệt (`Cross-Origin-Opener-Policy: same-origin` và `Cross-Origin-Embedder-Policy: require-corp`).
- **Xung đột tên miền:**
  - Máy chủ Pygbag lắng nghe tại IP `127.0.0.1:8000` và sinh ra URL tài nguyên CDN nội bộ là `http://127.0.0.1:8000//cdn/0.9.3/`.
  - Tài liệu `README.md` hướng dẫn người dùng mở trình duyệt tại: `http://localhost:8000`.
  - Đối với cơ chế Same-Origin Policy của trình duyệt web: `http://localhost:8000` và `http://127.0.0.1:8000` được định nghĩa là **hai Origin khác nhau (Cross-Origin)**!
- **Hệ quả nghiêm trọng ghi nhận trong DevTools Console:**
  ```text
  [CONSOLE error] Failed to load resource: net::ERR_BLOCKED_BY_RESPONSE.NotSameOriginAfterDefaultedToSameOriginByCoep
  [CONSOLE warning] Loading python interpreter from http://127.0.0.1:8000//cdn/0.9.3/cpython312/main.js
  [CONSOLE error] Failed to load resource: net::ERR_BLOCKED_BY_RESPONSE.NotSameOriginAfterDefaultedToSameOriginByCoep
  ```
  Trình duyệt đã **chặn hoàn toàn việc tải tệp thực thi WebAssembly `main.js`, `main.wasm` và gói dữ liệu `game.tar.gz`** vì vi phạm chính sách COEP. Khi các tệp cốt lõi bị chặn, quá trình nạp WebAssembly dừng lại vĩnh viễn ở trạng thái sơ khai, giữ nguyên thẻ HTML `#infobox Loading, please wait ...`.

---

### Nguyên nhân 3: Thiếu Máy trạng thái Khởi động (Startup State Machine) & Bộ đếm Thời gian chờ (Timeout)
- **Thiếu kiểm tra tính sẵn sàng của Backend:** Phiên bản cũ của `CyberGuard` chuyển thẳng từ màn hình `splash` sang `login` dựa trên hàm đo thời gian thụ động (`time.monotonic() - scene_since > 1.4`), không thực hiện kiểm tra `GET /health` tới Backend API.
- **Không có cơ chế Timeout trong JavaScript Bridge:** Hàm sinh generator `window.CyberGuardFetch` trong `game/api.py` sử dụng vòng lặp:
  ```javascript
  while (result === null) yield;
  yield result;
  ```
  Hàm này không tích hợp `AbortController` và không có bộ đếm timeout. Nếu kết nối mạng tới Backend bị treo hoặc gặp lỗi CORS/DNS, generator tiếp tục `yield` vô hạn, làm đứng toàn bộ tiến trình Coroutine của game client.
- **Thiếu cơ chế khôi phục Token đăng nhập:** Token JWT không được lưu bền vững vào `localStorage` của trình duyệt, dẫn đến việc mỗi lần tải lại trang, trạng thái người dùng bị đặt lại mà không có quy trình kiểm tra danh tính rõ ràng.

---

## 3. SƠ ĐỒ LUỒNG KHỞI ĐỘNG CŨ BỊ LỖI

```mermaid
flowchart TD
    A["Người dùng mở http://localhost:8000"] --> B["Trình duyệt tải index.html ban đầu"]
    B --> C["Hiển thị #infobox: 'Loading, please wait ...'"]
    C --> D{"Kiểm tra Origin COEP"}
    D -- "Host: localhost != Script: 127.0.0.1" --> E["LỖI: ERR_BLOCKED_BY_RESPONSE"]
    E --> F["main.js & main.wasm bị chặn nạp"]
    F --> G["TREO VÔ HẠN Ở MÀN HÌNH LOADING"]
    
    D -- "Nếu truy cập qua 127.0.0.1" --> H["Tải xong gói WebAssembly"]
    H --> I{"Kiểm tra ume_block: 1"}
    I -- "Người dùng không click vào trang" --> J["Vòng lặp while not MM.UME chờ vô hạn"]
    J --> G
    
    I -- "Người dùng click trang" --> K["Khởi động CyberGuard mainloop"]
    K --> L["Không kiểm tra Backend Health / Không Timeout"]
    L -- "Nếu Backend gặp sự cố" --> M["Fetch generator treo vô hạn / Không nút thử lại"]
```

---

## 4. KẾT LUẬN VÀ PHẠM VI KHẮC PHỤC

Để khắc phục triệt để lỗi trên, hệ thống cần:
1. **Thiết lập template Pygbag tùy biến (`default.tmpl`):** Tự động đặt `ume_block: 0`, chuyển đổi URL CDN thành đường dẫn tương đối để tương thích mọi hostname (`127.0.0.1` hoặc `localhost`), bổ sung bộ định thời Watchdog 40s kèm nút "Tải lại trang" nếu mạng gián đoạn.
2. **Nâng cấp `game/api.py`:** Tích hợp `AbortController` với thời gian chờ 10s, cơ chế lưu trữ token `localStorage` hai chiều và phương thức `check_health()`.
3. **Xây dựng Máy trạng thái Khởi động chuẩn hóa:** Phân tách rõ ràng 6 trạng thái nghiệp vụ: `INITIALIZING` -> `CHECKING_BACKEND` -> `CHECKING_AUTH` -> `UNAUTHENTICATED` / `AUTHENTICATED` / `INITIALIZATION_ERROR`.
4. **Bổ sung Giao diện Báo lỗi & Thử lại:** Khi Backend chưa sẵn sàng, hiển thị màn hình Cyber SOC trực quan, giải thích rõ nguyên nhân bằng tiếng Việt và cung cấp nút "THỬ LẠI KẾT NỐI".
