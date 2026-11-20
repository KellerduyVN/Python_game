# Kiến Trúc Hệ Thống CyberGuard

CyberGuard: Digital Defense được thiết kế theo mô hình phân tầng hướng dịch vụ (Service-Oriented Tiered Architecture), tách biệt hoàn toàn giữa tầng hiển thị đồ họa trò chơi (Client/Presentation), tầng trung gian cung cấp dịch vụ và chấm điểm (Backend/Application) và tầng lưu trữ bền vững (Database/Persistence).

---

## 1. Tầng Trình Diễn & Game Engine (Presentation Tier)

### 1.1. Khung Điều Khiển Giao Diện (HUD & Scene Controller)
- **Độ phân giải chuẩn:** 1280×720 (tỷ lệ chuẩn 16:9), tự động căn giữa và co giãn linh hoạt theo tỷ lệ màn hình (letterboxing/pillarboxing).
- **Bộ điều khiển cảnh (Scene Controller):** Quản lý trạng thái và luồng chuyển cảnh qua các màn hình:
  - Màn hình khởi động (Splash / Title Screen)
  - Màn hình xác thực tài khoản (Auth: Đăng ký / Đăng nhập)
  - Danh mục chiến dịch (Campaign Selection)
  - Hướng dẫn nhiệm vụ tác chiến (Mission Briefing)
  - Hệ thống mô phỏng hệ điều hành điều tra số (OS Investigation Workspace): NexaMail, Trình duyệt tra cứu, Ứng dụng chat nội bộ, Trình duyệt tệp tin, Trung tâm kiểm soát an ninh mạng.
  - Các mini-game điều tra chuyên dụng (Log Analyzer, Wireshark Packet Inspector, PBX Call Records, Memory Dump Analysis, Security Headers Scanner, IAM Matrix).
  - Màn hình quyết định chiến thuật (Tactical Decision) và hậu quả (Consequences).
  - Hồ sơ năng lực cá nhân và Bảng xếp hạng (Leaderboard).
  - Bảng điều khiển quản trị viên (Admin Dashboard).

### 1.2. Môi Trường Thực Thi Kép (Dual-Runtime Support)
Ứng dụng hỗ trợ đồng thời hai cơ chế thực thi:
1. **Desktop Native (Cục bộ):** Sử dụng trực tiếp môi trường Python 3.12 và thư viện Pygame CE kết nối socket HTTP bất đồng bộ.
2. **WebAssembly / Emscripten (Trình duyệt):** Đóng gói qua công cụ Pygbag. Khi chạy trong trình duyệt, toàn bộ vòng lặp sự kiện và tài nguyên được biên dịch sang WebAssembly. Các lệnh gọi mạng chuyển đổi tự động sang JavaScript `fetch` API để vượt qua rào cản Sandbox mạng của trình duyệt.
3. **Cơ chế phân giải API URL động:**
   Trình duyệt tự động nhận diện địa chỉ máy chủ API theo thứ tự ưu tiên:
   `window.CYBERGUARD_API_URL` $\rightarrow$ Tham số URL `?api=<url>` $\rightarrow$ `config.json` $\rightarrow$ Fallback mặc định.

---

## 2. Tầng Nghiệp Vụ & Ranh Giới Tin Cậy (Application & Security Tier)

### 2.1. Phân Định Ranh Giới Tin Cậy (Zero-Trust Client Boundary)
- Toàn bộ client (cả Desktop lẫn Web) được coi là môi trường không an toàn (Untrusted Environment).
- **Quy tắc chấm điểm phía máy chủ (Server-side Authority):** Client không gửi điểm số hoặc kết quả tính sẵn. Client chỉ gửi ID hành động kiểm tra (`clue_id`) và lựa chọn chiến thuật (`choice_id`).
- Backend tự động đối soát:
  - Tính hợp lệ của phiên chơi (Session Ownership).
  - Trạng thái màn chơi hiện tại (Current Scenario).
  - Bắt buộc người chơi phải điều tra ít nhất 2 manh mối thực tế trước khi gửi quyết định (Forensic Verification Gate).
  - Xử lý trùng lặp giao dịch bằng khóa Idempotency (`Idempotency-Key` header).

### 2.2. Trọng Số Đánh Giá Chuẩn An Toàn Thông Tin
Điểm số tổng kết được tính toán theo mô hình CIA mở rộng:
- **Tính Bí Mật (Confidentiality):** Trọng số 30%
- **Tính Toàn Vẹn (Integrity):** Trọng số 25%
- **Tính Sẵn Sàng (Availability):** Trọng số 20%
- **Vệ Sinh An Toàn Thông Tin (Security Hygiene):** Trọng số 25%

Mỗi chỉ số được chuẩn hóa trong khoảng 0 – 100 điểm.

### 2.3. Kiểm Soát Xác Thực & Phân Quyền (RBAC)
- **Băm mật khẩu:** Sử dụng thuật toán Argon2 hiện đại thông qua thư viện `pwdlib`.
- **JWT Bearer Token:** Mã hóa thông tin danh tính, vai trò và thời hạn sử dụng.
- **Phân quyền vai trò:**
  - `player`: Người chơi thông thường, chỉ có quyền truy cập dữ liệu của chính mình.
  - `admin`: Quản trị viên, được phép xem thống kê toàn hệ thống, danh sách quyết định và bảng xếp hạng mở rộng. Tài khoản Admin chỉ được kích hoạt thông qua biến môi trường bootstrap an toàn, không cho phép đăng ký công khai.

---

## 3. Tầng Dữ Liệu & Lưu Trữ (Data Tier)

```mermaid
erDiagram
    USERS ||--o{ GAME_SESSIONS : owns
    USERS ||--o{ PLAYER_PROGRESS : tracks
    GAME_SESSIONS ||--o{ PLAYER_DECISIONS : records
    GAME_SESSIONS ||--o{ SCENARIO_PROGRESS : stages
    GAME_SESSIONS ||--o{ FORENSIC_INSPECTIONS : logs
    CAMPAIGNS ||--o{ SCENARIOS : contains
    SCENARIOS ||--o{ SCENARIO_ACTIONS : provides

    USERS {
        uuid id PK
        string email UK
        string hashed_password
        string role
        string full_name
        timestamp created_at
    }

    GAME_SESSIONS {
        uuid id PK
        uuid user_id FK
        string campaign_id
        string current_scenario_id
        integer score
        boolean is_active
        timestamp created_at
    }

    PLAYER_DECISIONS {
        uuid id PK
        uuid session_id FK
        string scenario_id
        string choice_id
        integer score_awarded
        timestamp created_at
    }

    PLAYER_PROGRESS {
        uuid id PK
        uuid user_id FK
        string campaign_id
        integer highest_score
        boolean is_completed
        timestamp updated_at
    }
```

### 3.1. Đa Môi Trường Cơ Sở Dữ Liệu
- **Môi trường Phát triển (Development):** SQLite nội bộ (`database/cyberguard.db`) giúp lập trình viên chạy offline và thực thi kiểm thử nhanh chóng.
- **Môi trường Triển khai (Production):** Supabase PostgreSQL (Managed Cloud tại AWS Seoul), kết nối thông qua **Session Pooler (Port 5432)** với driver `psycopg2-binary`.

### 3.2. Quản Lý Phiên Bản Cơ Sở Dữ Liệu (Alembic Migrations)
- Mọi thay đổi schema đều được lưu trữ dạng mã nguồn tại `database/migrations/`.
- Quá trình deploy tự động kiểm tra tính nhất quán giữa mô hình ORM và bảng thực tế, ngăn ngừa hiện tượng mất mát dữ liệu.

---

## 4. Kiến Trúc Triển Khai Đám Mây (Cloud Deployment - 0 USD/Tháng)

| Thành phần | Dịch vụ đảm nhiệm | Đặc tính kỹ thuật |
| :--- | :--- | :--- |
| **Frontend CDN** | **Cloudflare Pages** | Phân phối tệp Wasm tĩnh toàn cầu, miễn phí băng thông, SSL tự động, bảo vệ DDoS. |
| **Backend API** | **Render Free Web Service** | Chạy Linux container với Python 3.12, tự động build từ Git commit, cấu hình biến môi trường an toàn. |
| **Cơ sở dữ liệu** | **Supabase PostgreSQL** | Đám mây PostgreSQL miễn phí, hỗ trợ Session Pooler IPv4, lưu trữ hơn 5,900+ bản ghi học tập an toàn. |
