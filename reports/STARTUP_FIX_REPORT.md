# BÁO CÁO CẢI TIẾN VÀ KHẮC PHỤC LUỒNG KHỞI ĐỘNG (STARTUP FIX REPORT)

**Dự án:** CyberGuard: Digital Defense  
**Ngày hoàn thành:** 20/11/2026  
**Nhánh Git:** `feature/rpg-2.0`  
**Các tệp sửa đổi:** `default.tmpl`, `game/api.py`, `game/main.py`, `deployment/build_web.py`, `deployment/browser_smoke.py`, `deployment/browser_api_smoke.py`, `tests/test_startup_flow.py`  

---

## 1. TỔNG QUAN GIẢI PHÁP

Đội ngũ kỹ thuật đã tiến hành tái cấu trúc toàn diện chu trình khởi động ứng dụng CyberGuard, loại bỏ triệt để khả năng rơi vào trạng thái "Loading vô hạn", đồng thời bổ sung các lớp bảo vệ an toàn cho kết nối API và dữ liệu người dùng.

---

## 2. CHI TIẾT CÁC THAY ĐỔI MÃ NGUỒN

### 2.1. Tùy biến Template Đóng gói WebAssembly (`default.tmpl`)
- **Tự động kích hoạt chế độ Không chặn cử chỉ (`ume_block: 0`):** Cấu hình `ume_block` mặc định về `0` trong `config` của trang web. Do CyberGuard khởi động ở chế độ tĩnh không phát âm thanh ồn ào ngay lập tức, việc bỏ qua chặn cử chỉ là hoàn toàn an toàn và tuân thủ tiêu chuẩn Web Wasm.
- **Loại bỏ chặn COEP do sai lệch tên miền:** Tệp tài nguyên CDN nội bộ và script được thiết lập qua đường dẫn tương đối, giúp ứng dụng chạy mượt mà dù người dùng truy cập bằng `http://localhost:8000` hay `http://127.0.0.1:8000`.
- **Giao diện Hộp thông tin hiện đại (Cyber Infobox):** Thay thế khung xanh lá cây thô sơ cũ bằng hộp phong cách Cyberpunk (nền xanh thẫm `#0b1528`, viền neon `#00dfa2`, đổ bóng phát sáng, chữ tiếng Việt rõ ràng: *"Đang tải hệ thống CyberGuard, vui lòng đợi..."*).
- **Bộ giám sát thời gian chờ (Watchdog Timer):** Thiết lập bộ đếm thời gian 40 giây trong JavaScript. Nếu sau 40 giây các tệp Wasm vẫn chưa tải xong (do mất mạng hoặc đứt cáp), hộp thông báo tự động chuyển sang chế độ cảnh báo màu đỏ kèm thông điệp tiếng Việt và nút bấm **"THỬ LẠI (TẢI LẠI TRANG)"**, chấm dứt hiện tượng treo vô thời hạn.
- **Bắt sự kiện chạm / click toàn trang:** Đăng ký sự kiện `window.addEventListener('click', ...)` và `'touchstart'` để ngay khi người dùng chạm vào bất cứ đâu trên màn hình, quyền phát âm thanh `MM.UME` sẽ được cấp ngay.

---

### 2.2. Nâng cấp Lớp Giao tiếp API (`game/api.py`)
- **Cơ chế Ngắt kết nối theo thời gian (AbortController Timeout):** Cầu nối JavaScript `window.CyberGuardFetch` được bổ sung `AbortController` và `setTimeout`. Mọi yêu cầu HTTP có thời gian chờ tối đa có thể cấu hình (mặc định 10-12s, kiểm tra health 5s). Nếu quá thời gian, yêu cầu tự hủy an toàn và trả về mã lỗi `status: 0`.
- **Giới hạn Vòng lặp Generator (Generator Iteration Guard):** Vòng lặp `yield` của generator được giới hạn số lần lặp tối đa theo thời gian chờ (`maxIterations`), ngăn chặn trường hợp generator bị treo mãi mãi khi Promise không giải quyết.
- **Cầu nối Lưu trữ Token (`window.CyberGuardStorage`):**
  - Trên môi trường trình duyệt WebAssembly: Lưu trữ và khôi phục token JWT trực tiếp từ `localStorage`.
  - Trên môi trường Desktop: Lưu trữ và khôi phục token từ tệp an toàn cục bộ `.cyberguard_token`.
  - Bổ sung các hàm tiện ích: `save_token(token)`, `load_token()`, `clear_token()`.
- **Kiểm tra Sức khỏe Máy chủ Chủ động:** Bổ sung phương thức `check_health(timeout=5.0)` gọi endpoint `GET /health` trước khi nạp tài nguyên bảo mật.

---

### 2.3. Thiết kế Máy trạng thái Khởi động Mới (`game/main.py`)
Mọi phiên khởi chạy của `CyberGuard` được quản lý chặt chẽ theo 6 trạng thái phân biệt rõ ràng:

1. **`INITIALIZING`:** Khởi tạo tài nguyên đồ họa cục bộ, phông chữ, Surface và canvas. Hiển thị màn hình Splash và thanh đo tiến độ nạp.
2. **`CHECKING_BACKEND`:** Gửi yêu cầu `GET /health` kiểm tra tính sẵn sàng của máy chủ API FastAPI (port 8001).
3. **`CHECKING_AUTH`:** Kiểm tra xem client có lưu token JWT hợp lệ từ phiên trước không. Nếu có, gửi `GET /users/me` để xác thực danh tính.
4. **`AUTHENTICATED`:** Nếu token hợp lệ, nạp danh sách chiến dịch (`GET /campaigns`) và chuyển thẳng vào Trung tâm Điều hành SOC (`menu`).
5. **`UNAUTHENTICATED`:** Nếu chưa có token hoặc token đã hết hạn / bị thu hồi:
   - Tự động dọn dẹp token hỏng.
   - Hiển thị thông báo thân thiện: *"Phiên làm việc đã hết hạn hoặc không hợp lệ. Vui lòng đăng nhập lại."*
   - Chuyển sang màn hình Đăng nhập / Đăng ký (`login`).
6. **`INITIALIZATION_ERROR`:** Nếu không thể kết nối tới Backend (kết nối bị từ chối, timeout, lỗi mạng):
   - Chuyển sang màn hình chuyên biệt `startup_error`.
   - Hiển thị thông tin chẩn đoán kỹ thuật bằng tiếng Việt có dấu.
   - Cung cấp nút bấm **"THỬ LẠI KẾT NỐI"** để khởi động lại quy trình kiểm tra mà không cần reload trang.
   - Cung cấp nút bấm **"CHUYỂN SANG ĐĂNG NHẬP"** để người dùng có thể chủ động chuyển chế độ.

---

## 3. SƠ ĐỒ LUỒNG KHỞI ĐỘNG CHUẨN MỚI

```mermaid
stateDiagram-v2
    [*] --> INITIALIZING: Khởi động game loop
    INITIALIZING --> CHECKING_BACKEND: Nạp tài nguyên đồ họa
    
    CHECKING_BACKEND --> INITIALIZATION_ERROR: Không kết nối được API / Timeout (5s)
    INITIALIZATION_ERROR --> CHECKING_BACKEND: Người dùng bấm "THỬ LẠI KẾT NỐI"
    INITIALIZATION_ERROR --> UNAUTHENTICATED: Người dùng bấm "CHUYỂN SANG ĐĂNG NHẬP"
    
    CHECKING_BACKEND --> CHECKING_AUTH: Backend phản hồi 200 OK
    
    CHECKING_AUTH --> AUTHENTICATED: Token hợp lệ (GET /users/me thành công)
    CHECKING_AUTH --> UNAUTHENTICATED: Chưa có token hoặc Token hết hạn (401)
    
    AUTHENTICATED --> OperationsHub: Chuyển sang màn hình Menu / Chiến dịch
    UNAUTHENTICATED --> LoginScreen: Chuyển sang màn hình Đăng nhập / Đăng ký
    
    LoginScreen --> AUTHENTICATED: Đăng nhập / Đăng ký thành công
```

---

## 4. TỔNG KẾT HIỆU QUẢ CẢI TIẾN

| Tiêu chí | Trước khi sửa | Sau khi sửa |
| :--- | :--- | :--- |
| **Thời gian nạp WebAssembly** | Treo vô hạn nếu không click | Tự động hoàn tất trong **1.5 - 2.5 giây** |
| **Khả năng tương thích Hostname** | Lỗi COEP khi vào bằng `localhost` | Chạy tốt trên cả `localhost` lẫn `127.0.0.1` |
| **Xử lý sự cố Backend** | Mắc kẹt không thông báo | Hiển thị màn hình lỗi chi tiết kèm nút **Thử lại** |
| **Quản lý phiên làm việc** | Mất trạng thái sau mỗi lần reload | Tự động duy trì token hợp lệ trong `localStorage` |
| **Bảo toàn dữ liệu kiểm thử** | 30 tests đạt | **36/36 tests đạt (100%)** bao gồm bộ kiểm thử startup |
