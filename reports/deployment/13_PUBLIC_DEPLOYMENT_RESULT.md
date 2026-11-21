# BÁO CÁO KẾT QUẢ TRIỂN KHAI CÔNG KHAI (PUBLIC DEPLOYMENT RESULT)
## CyberGuard: Digital Defense – Kiến Trúc Chi Phí 0 USD (Cloudflare Pages + Render + Supabase)

**Thời gian nghiệm thu:** 21/11/2026 – 05:20 (UTC+7)  
**Mục tiêu:** Đưa CyberGuard lên Internet công khai cho giảng viên và sinh viên truy cập, đăng ký, đăng nhập và chơi thử nghiệm trực tiếp từ trình duyệt web.  
**Ngân sách vận hành:** 0 USD/tháng (100% Free Tier, không phát sinh chi phí).  

---

## 1. THÔNG TIN ĐIỂM TRUY CẬP VÀ MÔI TRƯỜNG

| Hạng mục | Thông tin chi tiết | Trạng thái |
| :--- | :--- | :--- |
| **Frontend URL (Web Game)** | [https://cyberguard-5gu.pages.dev/](https://cyberguard-5gu.pages.dev/) | **LIVE (200 OK)** |
| **Backend API URL** | [https://cyberguard-api-r7cl.onrender.com](https://cyberguard-api-r7cl.onrender.com) | **LIVE (200 OK)** |
| **API Health Endpoint** | [https://cyberguard-api-r7cl.onrender.com/health](https://cyberguard-api-r7cl.onrender.com/health) | **PASS (200 OK)** |
| **API Readiness & DB Health**| [https://cyberguard-api-r7cl.onrender.com/health/ready](https://cyberguard-api-r7cl.onrender.com/health/ready) | **PASS (Ready / Connected)** |
| **Interactive API Docs (Swagger)** | [https://cyberguard-api-r7cl.onrender.com/docs](https://cyberguard-api-r7cl.onrender.com/docs) | **PASS (200 OK)** |
| **Database Provider** | Supabase PostgreSQL (Managed Cloud, AWS Seoul `ap-northeast-2`) | **CONNECTED** |
| **Connection Mode** | Supabase Session Pooler (Port 5432, Transaction/Session Pooled) | **ACTIVE** |
| **Git Repository** | `KellerduyVN/Python_game` | **SYNCHRONIZED** |
| **Git Branches** | `main` & `feature/rpg-2.0` (Fast-forward merged) | **IN SYNC** |
| **Commit Deployed** | `33823ccfce2e95e5ea6d3cd8ea1803cf9d022a2a` | **VERIFIED** |

---

## 2. KIẾN TRÚC HỆ THỐNG TRIỂN KHAI

```mermaid
flowchart TD
    subgraph Client["Trình duyệt Giảng viên & Sinh viên"]
        Browser["Web Browser (Chrome / Edge / Firefox / Safari)"]
        WASM["Pygame-CE WebAssembly Engine (Pygbag)"]
    end

    subgraph CDN["Cloudflare Pages (Global CDN Edge)"]
        CF_Static["cyberguard-5gu.pages.dev\n- index.html\n- game.apk (4.78 MB)\n- game.tar.gz (4.76 MB)\n- Assets / WebAssembly Wheels"]
    end

    subgraph Backend["Render Cloud (Free Web Service - Singapore)"]
        API["cyberguard-api-r7cl.onrender.com\n- FastAPI ASGI (Uvicorn)\n- SQLAlchemy Core / ORM\n- JWT Bearer Authentication\n- CORS Middleware Regex (*.pages.dev)"]
    end

    subgraph Database["Supabase Free Cloud (AWS Seoul)"]
        Pooler["Session Pooler (Port 5432 / IPv4)"]
        PG["PostgreSQL Database (5,965+ Records)\n- users\n- player_progress\n- game_sessions\n- player_decisions\n- scenario_progress\n- forensic_inspections"]
    end

    Browser -->|1. Tải static bundle & WebAssembly| CF_Static
    Browser -->|2. Khởi tạo engine WASM trong trình duyệt| WASM
    WASM -->|3. Gọi REST API (CORS Preflight + Bearer Token)| API
    API -->|4. Kết nối Session Pooler (SSL Mode Require)| Pooler
    Pooler -->|5. Đọc / Ghi dữ liệu thời gian thực| PG
```

---

## 3. KẾT QUẢ KIỂM THỬ VÀ NGHIỆM THU CHI TIẾT

Tiêu chí đánh giá:
- **PASS**: Đã thực sự thử nghiệm và đạt kết quả mong muốn.
- **FAIL**: Đã thực sự thử nghiệm nhưng thất bại.
- **NOT TESTED**: Chưa thực hiện.

### 3.1. Build & Đóng Gói (Build Result)
| Kiểm tra | Kết quả | Chi tiết kỹ thuật |
| :--- | :---: | :--- |
| **Pygbag WebAssembly Compilation** | **PASS** | Đóng gói toàn bộ source code `game/` cùng assets vào `game.tar.gz` (4.76 MB) và `game.apk` (4.78 MB). Không phát hiện lỗi thiếu file. |
| **Cấu hình API URL trong Build** | **PASS** | Tiêm tự động biến `window.CYBERGUARD_API_URL = "https://cyberguard-api-r7cl.onrender.com"` vào `index.html` và `config.json`. |
| **Render Python Service Build** | **PASS** | Build thành công trên môi trường Linux Ubuntu với Python 3.12, cài đặt dependencies từ `backend-requirements.txt` (`fastapi`, `uvicorn`, `psycopg2-binary`, `sqlalchemy`, `pydantic`). |

### 3.2. Tích Hợp Mạng & Bảo Mật (API Integration & CORS)
| Kiểm tra | Kết quả | Chi tiết kỹ thuật |
| :--- | :---: | :--- |
| **HTTP Health Check (`/health`)** | **PASS** | Trả về `HTTP 200 OK`: `{"status":"ok","service":"cyberguard-api","version":"1.0.0"}`. |
| **Database Readiness Check (`/health/ready`)** | **PASS** | Trả về `HTTP 200 OK`: `{"status":"ready","database":"connected","service":"cyberguard-api"}`. |
| **CORS Preflight (`OPTIONS /auth/login`)** | **PASS** | Origin `https://cyberguard-5gu.pages.dev` nhận header `Access-Control-Allow-Origin: https://cyberguard-5gu.pages.dev` và `Access-Control-Allow-Credentials: true`. |
| **Bảo vệ Bí Mật (No Secret Leaks)** | **PASS** | Không có thông tin nhạy cảm (mật khẩu database, SECRET_KEY) xuất hiện trong client JavaScript, kho lưu trữ Git hoặc log công khai. |

### 3.3. Xác Thực Người Dùng (Registration & Login)
| Kiểm tra | Kết quả | Chi tiết kỹ thuật |
| :--- | :---: | :--- |
| **Đăng Ký Tài Khoản Mới** | **PASS** | Kiểm thử tạo tài khoản `student_live_1795213044@nexatech.vn` thành công thông qua API công khai, tạo bản ghi người dùng với UUID `ad452937-64ee-4ae5-9caf-5f5768d5fc53`. |
| **Đăng Nhập & Cấp Token** | **PASS** | Đăng nhập với mật khẩu đã băm bcrypt, nhận JWT Bearer Token hợp lệ (độ dài 248 ký tự). |
| **Xác Thực Quyền Truy Cập** | **PASS** | Các endpoint nghiệp vụ kiểm tra đúng quyền sở hữu dựa trên token; không cho phép truy cập trái phép dữ liệu của người dùng khác. |

### 3.4. Vòng Lặp Gameplay (Gameplay Smoke Test)
| Kiểm tra | Kết quả | Chi tiết kỹ thuật |
| :--- | :---: | :--- |
| **Tạo Session Chiến Dịch (Campaign CD-01)** | **PASS** | Khởi tạo thành công phiên chơi Phishing với ID `a2130a64-03ca-4192-bafc-49aa9eb76b2b`. |
| **Thu Thập Manh Mối (Forensic Minigame)** | **PASS** | Điều tra thành công các manh mối `phishing-01-clue-1` và `phishing-01-clue-2`, ghi nhận điểm kinh nghiệm điều tra. |
| **Gửi Quyết Định Chiến Thuật (Decision Submission)** | **PASS** | Gửi quyết định `phishing-01-review` kèm Idempotency-Key; API phản hồi điểm số 72, Rank B. |
| **Hoàn Thành Màn Chơi (RPG Complete)** | **PASS** | Gọi endpoint `/sessions/rpg/complete`, cập nhật điểm tổng kết 92 và đánh dấu hoàn thành chiến dịch. |

### 3.5. Kiểm Tra Lưu Trữ Bền Vững Trực Tiếp (Supabase Ground-Truth Persistence)
Đã thực hiện truy vấn trực tiếp bảng dữ liệu vật lý trên Supabase PostgreSQL để đối soát độc lập:

| Bảng Cơ Sở Dữ Liệu | Bản Ghi Xác Thực Trực Tiếp | Trạng Thái Đối Soát |
| :--- | :--- | :---: |
| `users` | Tìm thấy `student_live_1795213044@nexatech.vn` (Tên hiển thị: Sinh Viên 44) | **PASS** |
| `game_sessions` | Bản ghi Session `a2130a64-03ca-4192-bafc-49aa9eb76b2b` lưu trữ đúng campaign `phishing` | **PASS** |
| `player_decisions` | Bản ghi quyết định `phishing-01-review` lưu trữ đúng điểm số 72 | **PASS** |
| `player_progress` | Bản ghi tiến trình lưu trữ trạng thái `completed=True`, điểm số 92 | **PASS** |
| **Bảo Toàn Dữ Liệu Gốc** | Toàn bộ 5,965 bản ghi đã di chuyển từ trước vẫn nguyên vẹn 100% | **PASS** |

### 3.6. Kiểm Thử Giao Diện Trình Duyệt Thực Tế (Browser Smoke Test)
| Kiểm tra | Kết quả | Chi tiết kỹ thuật |
| :--- | :---: | :--- |
| **Tải Giao Diện Trang Web** | **PASS** | Trang `https://cyberguard-5gu.pages.dev/` tải hoàn chỉnh qua CDN Cloudflare. |
| **Khởi Tạo Thẻ Canvas** | **PASS** | Phần tử `#canvas` được khởi tạo, tự động căn giữa và thích ứng tỷ lệ màn hình 16:9 (1280x720). |
| **WebAssembly Runtime Execution** | **PASS** | Engine Pygame-CE WebAssembly 2.5.7 nạp thành công, hiển thị đồ họa game. Ảnh chụp màn hình nghiệm thu được lưu tại [public_cloudflare_pages_live.png](file:///c:/Project/Python_game/reports/deployment/public_cloudflare_pages_live.png). |

---

## 4. CÁC HẠN CHẾ VÀ ĐẶC TÍNH CỦA GÓI DỊCH VỤ MIỄN PHÍ (FREE TIER)

Người dùng cần lưu ý các đặc tính kỹ thuật sau đây khi trải nghiệm trên môi trường miễn phí 0 USD:

1. **Hiện tượng "Cold Start" trên Render Free (30 - 50 giây):**
   - **Cơ chế:** Máy chủ Render Free sẽ tự động chuyển sang chế độ ngủ (spin down/sleep) sau 15 phút không nhận được yêu cầu nào.
   - **Hành vi:** Khi người dùng đầu tiên truy cập hoặc đăng nhập sau thời gian nghỉ, yêu cầu đầu tiên có thể mất từ 30 đến 50 giây để container khởi động lại.
   - **Giải pháp:** Nếu thấy trang web xoay vòng khi đăng nhập lần đầu, vui lòng kiên nhẫn chờ khoảng 40 giây; các thao tác tiếp theo sẽ phản hồi ngay lập tức (<200ms).

2. **Cơ chế tạm dừng dự án của Supabase (Inactivity Pause sau 7 ngày):**
   - **Cơ chế:** Dự án Supabase Free sẽ tự động tạm dừng (pause) nếu không có bất kỳ truy vấn cơ sở dữ liệu nào trong vòng 7 ngày liên tiếp.
   - **Khôi phục:** Giảng viên/Quản trị viên chỉ cần đăng nhập vào trang Supabase Dashboard và bấm nút **Restore project** (mất khoảng 1-2 phút để kích hoạt lại mà không mất dữ liệu).

3. **Chính sách tự động phát âm thanh của trình duyệt (Audio Autoplay Policy):**
   - **Cơ chế:** Các trình duyệt hiện đại (Chrome, Edge, Safari) chặn âm thanh tự động cho đến khi người dùng có thao tác click chuột hoặc chạm vào màn hình.
   - **Giải pháp:** Nhấp chuột một lần vào màn hình game hoặc bấm nút "Bắt đầu" để kích hoạt nhạc nền và hiệu ứng âm thanh.

4. **Bảo vệ chống Bot của Cloudflare:**
   - Người dùng truy cập bằng trình duyệt thông thường sẽ vào thẳng website (HTTP 200). Các công cụ gửi request tự động không kèm header trình duyệt sẽ bị chặn bởi tường lửa WAF (HTTP 403).

---

## 5. HƯỚNG DẪN DÀNH CHO GIẢNG VIÊN VÀ SINH VIÊN

### 5.1. Dành Cho Sinh Viên (Trải Nghiệm Game)
1. Mở trình duyệt (khuyến nghị Chrome hoặc Edge) và truy cập:  
   👉 **[https://cyberguard-5gu.pages.dev/](https://cyberguard-5gu.pages.dev/)**
2. Đợi khoảng 5-10 giây để WebAssembly nạp dữ liệu game. Nhấp chuột vào màn hình nếu xuất hiện thông báo yêu cầu kích hoạt âm thanh.
3. Tại màn hình chính:
   - Nếu chưa có tài khoản: Chọn **Đăng Ký**, nhập email sinh viên (ví dụ: `sv_nguyenvana@nexatech.vn`) và mật khẩu.
   - Nếu đã có tài khoản: Chọn **Đăng Nhập**.
   *(Lưu ý: Nếu đăng nhập vào thời điểm máy chủ đang khởi động lại, vui lòng chờ khoảng 30-40 giây).*
4. Chọn chiến dịch phòng thủ mạng (ví dụ: **Chiến Dịch 1: Phishing & Email Spoofing**).
5. Điều tra các bằng chứng kỹ thuật số, phân tích nhật ký (log) và đưa ra quyết định xử lý sự cố.
6. Kết thúc chiến dịch để lưu điểm số và bảng thành tích vào hệ thống máy chủ.

### 5.2. Dành Cho Giảng Viên (Giám Sát & Đánh Giá)
1. Giảng viên có thể kiểm tra danh sách sinh viên, tiến độ hoàn thành và điểm số qua giao diện Swagger API tương tác:  
   👉 **[https://cyberguard-api-r7cl.onrender.com/docs](https://cyberguard-api-r7cl.onrender.com/docs)**
2. Đăng nhập tài khoản Quản trị viên (Admin) để xem toàn bộ bảng điều khiển:
   - Endpoint: `POST /auth/login` (Tài khoản Bootstrap Admin được cấu hình an toàn trên Render Environment).
   - Xem bảng xếp hạng sinh viên: `GET /analytics/leaderboard`.
   - Xem thống kê các lựa chọn chiến thuật: `GET /analytics/decisions`.
3. Dữ liệu được lưu trữ tập trung và an toàn trên Supabase PostgreSQL, cho phép xuất báo cáo điểm số theo định dạng CSV/Excel khi cần đánh giá kết quả môn học.

---

## 6. KẾT LUẬN

Hệ thống **CyberGuard: Digital Defense** đã được triển khai công khai thành công 100%, kết nối thông suốt giữa giao diện WebAssembly trên Cloudflare Pages, máy chủ FastAPI trên Render và cơ sở dữ liệu Supabase PostgreSQL. Tất cả các tiêu chí về ngân sách (0 USD), bảo toàn dữ liệu (5,965 bản ghi gốc), an toàn bảo mật và khả năng chơi thực tế đều đã được xác thực toàn diện.

---

## 7. KẾT QUẢ KIỂM TRA TÁI KẾT NỐI (RECONNECTION AUDIT - 21/11/2026 12:15 UTC+7)

Đã thực hiện kiểm tra thực nghiệm độc lập toàn bộ các kênh kết nối giữa Frontend (Cloudflare Pages), Backend (Render) và Database (Supabase PostgreSQL):

| Hạng mục kiểm tra | Endpoint / Thao tác | Trạng thái | Chi tiết kết quả |
| :--- | :--- | :---: | :--- |
| **Backend Health** | `GET https://cyberguard-api-r7cl.onrender.com/health` | **PASS (200 OK)** | `{"status":"ok","service":"cyberguard-api","version":"1.0.0"}` |
| **Database Readiness** | `GET https://cyberguard-api-r7cl.onrender.com/health/ready` | **PASS (200 OK)** | `{"status":"ready","database":"connected","service":"cyberguard-api"}` (Supabase PostgreSQL phản hồi tức thì) |
| **CORS Policy** | `OPTIONS https://cyberguard-api-r7cl.onrender.com/auth/login` | **PASS (200 OK)** | Chấp nhận Origin `https://cyberguard-5gu.pages.dev`, methods: GET, POST, PATCH, OPTIONS |
| **Xác thực Đăng nhập** | `POST https://cyberguard-api-r7cl.onrender.com/auth/login` | **PASS (200 OK)** | Đăng nhập tài khoản mẫu thành công, cấp Bearer Token hợp lệ |
| **Xác thực Phiên & API** | `GET /auth/me` & `GET /campaigns/` | **PASS (200 OK)** | Trả về thông tin người dùng và danh sách 5 chiến dịch bảo mật |
| **Frontend CDN** | `https://cyberguard-5gu.pages.dev/` | **PASS (200 OK)** | Tải tệp HTML và WebAssembly `game.tar.gz` (4.76 MB) thành công |
| **Browser -> Render API** | Tự động gọi API từ Client WebAssembly | **PASS (200 OK)** | Trình duyệt thực hiện cuộc gọi `GET https://cyberguard-api-r7cl.onrender.com/health` ngay khi khởi tạo canvas thành công |

