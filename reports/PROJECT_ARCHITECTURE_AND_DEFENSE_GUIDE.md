# CYBERGUARD: DIGITAL DEFENSE
## TÀI LIỆU TOÀN DIỆN: HƯỚNG BÁO CÁO ĐỀ TÀI, CÔNG NGHỆ SỬ DỤNG, HỆ THỐNG SƠ ĐỒ & LUỒNG MÃ NGUỒN

---

## MỤC LỤC
1. [Tổng Quan Đề Tài & Định Hướng Báo Cáo Bảo Vệ](#1-tổng-quan-đề-tài--định-hướng-báo-cáo-bảo-vệ)
2. [Ngăn Xếp Công Nghệ & Lý Do Lựa Chọn (Tech Stack Breakdown)](#2-ngăn-xếp-công-nghệ--lý-do-lựa-chọn-tech-stack-breakdown)
3. [Hệ Thống Sơ Đồ Kiến Trúc & Luồng Hệ Thống (Mermaid Diagrams)](#3-hệ-thống-sơ-đồ-kiến-trúc--luồng-hệ-thống-mermaid-diagrams)
   - [3.1. Sơ đồ Kiến trúc Phân Tầng Hướng Dịch vụ (Layered Architecture)](#31-sơ-đồ-kiến-trúc-phân-tầng-hướng-dịch-vụ-layered-architecture)
   - [3.2. Sơ đồ Triển khai Đám mây Chi phí 0 USD (Zero-Cost Deployment Topology)](#32-sơ-đồ-triển-khai-đám-mây-chi-phí-0-usd-zero-cost-deployment-topology)
   - [3.3. Sơ đồ Thực Thể Liên Kết Cơ Sở Dữ Liệu (Database ERD)](#33-sơ-đồ-thực-thể-liên-kết-cơ-sở-dữ-liệu-database-erd)
   - [3.4. Sơ đồ Máy Trạng Thái Trò Chơi (Game State Machine)](#34-sơ-đồ-máy-trạng-thái-trò-chơi-game-state-machine)
   - [3.5. Sơ đồ Trình Tự Xác Thực & Chấm Điểm Zero-Trust (Sequence Diagram)](#35-sơ-đồ-trình-tự-xác-thực--chấm-điểm-zero-trust-sequence-diagram)
   - [3.6. Sơ đồ Luồng Xử Lý Mã Nguồn Chế Độ RPG 2.0 (RPG Mode Code Flow)](#36-sơ-đồ-luồng-xử-lý-mã-nguồn-chế-độ-rpg-20-rpg-mode-code-flow)
4. [Phân Tích Chi Tiết Luồng Code & Kiến Trúc Từng Module](#4-phân-tích-chi-tiết-luồng-code--kiến-trúc-từng-module)
5. [Kịch Bản Thuyết Trình Bảo Vệ Đề Tài (Presentation & Demo Script)](#5-kịch-bản-thuyết-trình-bảo-vệ-đề-tài-presentation--demo-script)
6. [Bộ Câu Hỏi Phản Biện Của Hội Đồng & Hướng Dẫn Trả Lời (Defense Q&A)](#6-bộ-câu-hỏi-phản-biện-của-hội-đồng--hướng-dẫn-trả-lời-defense-qa)

---

## 1. TỔNG QUAN ĐỀ TÀI & ĐỊNH HƯỚNG BÁO CÁO BẢO VỆ

### 1.1. Tên Đề Tài & Thông Tin Chung
* **Tên đề tài tiếng Việt:** Nghiên cứu, thiết kế và phát triển nền tảng trò chơi mô phỏng huấn luyện an toàn thông tin CyberGuard ứng dụng công nghệ WebAssembly và kiến trúc dịch vụ FastAPI.
* **Tên đề tài tiếng Anh:** CyberGuard: Digital Defense – A WebAssembly-Powered Gamified Cybersecurity Incident Response Simulation Platform.
* **Lĩnh vực nghiên cứu:** An toàn thông tin (Cybersecurity), Phát triển ứng dụng Web/Game (Web & Game Development), Điện toán đám mây (Cloud Architecture).

### 1.2. Tính Cấp Thiết Của Đề Tài
1. **Thực trạng đào tạo ATTT:** Các khóa học nhận thức an toàn thông tin (Security Awareness Training) truyền thống thường mang tính lý thuyết thụ động (đọc slide, xem video, làm trắc nghiệm đơn giản), dẫn đến tỷ lệ nhân viên ghi nhớ và phản xạ thực tế rất thấp.
2. **Khoảng cách kỹ năng SOC:** Sinh viên và nhân viên mới thiếu môi trường thực hành điều tra số (Forensics) và ứng cứu sự cố (Incident Response) trực quan, an toàn mà không cần cài đặt các máy ảo cồng kềnh.
3. **Giải pháp của CyberGuard:** Kết hợp mô hình **Gamification (Game hóa)** với **Kịch bản tấn công thực tế (Real-world Attack Scenarios)**:
   * Chế độ **Mô phỏng máy trạm (Workstation Simulation)**: Trải nghiệm hệ điều hành điều tra số với Email, Trình duyệt, Phân tích gói tin, Quản lý quyền truy cập.
   * Chế độ **Nhập vai 2D (RPG Mode 2.0)**: Di chuyển tương tác trực tiếp với các chuyên gia SOC (Linh, Minh, Huy...) trong văn phòng để tìm kiếm chứng cứ và đưa ra quyết định chiến thuật.
   * **Khả năng tiếp cận tức thì (Zero-Install):** Nhờ WebAssembly, người chơi chỉ cần truy cập qua trình duyệt máy tính hoặc điện thoại di động là có thể thực hành ngay lập tức.

### 1.3. Bố Cục Báo Cáo Chuẩn Học Thuật (5 Chương Đồ Án)

```text
CHƯƠNG 1: TỔNG QUAN VÀ KHẢO SÁT HỆ THỐNG
  1.1. Đặt vấn đề và tính cấp thiết
  1.2. Khảo sát các nền tảng đào tạo ATTT hiện hành (TryHackMe, HackTheBox, SANS CyberStart)
  1.3. Mục tiêu và phạm vi nghiên cứu của đề tài
  1.4. Đối tượng phục vụ và tính ứng dụng thực tiễn

CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ NỀN TẢNG
  2.1. Các hình thức tấn công mạng phổ biến (Phishing, Malware, Wi-Fi Rogue, Vishing, Ransomware)
  2.2. Khung chuẩn đánh giá an toàn thông tin (Mô hình CIA Triad mở rộng: Confidentiality, Integrity, Availability, Hygiene)
  2.3. Công nghệ WebAssembly (Wasm) và môi trường thực thi Emscripten/Pygbag
  2.4. Khung dịch vụ backend FastAPI và giao thức xác thực JWT Bearer
  2.5. Cơ sở dữ liệu quan hệ PostgreSQL và hệ thống hồ lưu trữ Supabase

CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG
  3.1. Yêu cầu chức năng và phi chức năng
  3.2. Thiết kế kiến trúc tổng thể phân tầng (Service-Oriented Tiered Architecture)
  3.3. Thiết kế cơ sở dữ liệu quan hệ (ERD và Data Dictionary)
  3.4. Thiết kế nguyên lý Zero-Trust: Quy tắc chấm điểm tập trung phía máy chủ (Server-Side Authority)
  3.5. Thiết kế hệ thống điều tra số và các Minigames chuyên dụng

CHƯƠNG 4: HIỆN THỰC VÀ TRIỂN KHAI HỆ THỐNG
  4.1. Hiện thực Game Client trên nền tảng Pygame CE và WebAssembly
  4.2. Hiện thực Backend REST API và Module bảo mật Argon2/JWT
  4.3. Thiết kế giao diện hỗ trợ đa thiết bị (Desktop Keyboard & Mobile Virtual Touch D-Pad)
  4.4. Mô hình triển khai Cloud 0 USD (Cloudflare Pages + Render + Supabase)
  4.5. Cơ chế phân giải địa chỉ API URL động và khắc phục Cold Start

CHƯƠNG 5: KIỂM THỬ, ĐÁNH GIÁ VÀ HƯỚNG PHÁT TRIỂN
  5.1. Kế hoạch và kết quả kiểm thử tự động (Unit Test, Integration Test, Playwright E2E)
  5.2. Đánh giá hiệu năng và trải nghiệm người dùng trên thiết bị di động
  5.3. Những đóng góp chính của đề tài
  5.4. Hạn chế và hướng mở rộng trong tương lai
```

---

## 2. NGĂN XẾP CÔNG NGHỆ & LÝ DO LỰA CHỌN (TECH STACK BREAKDOWN)

| Tầng Hệ Thống | Công Nghệ Lựa Chọn | Phiên Bản | Vai Trò & Chức Năng | Lý Do Lựa Chọn (So sánh & Đánh giá) |
| :--- | :--- | :---: | :--- | :--- |
| **Game Client Engine** | **Pygame Community Edition (Pygame-CE)** | 2.5.2+ | Đồ họa 2D, vòng lặp game 60 FPS, hệ thống va chạm AABB, xử lý âm thanh và giao diện HUD. | Tối ưu hiệu năng vượt trội so với Pygame gốc; cộng đồng bảo trì năng động; hỗ trợ tương thích tối đa với Emscripten. |
| **WebAssembly Compiler** | **Pygbag** | 0.9.3 | Biên dịch mã nguồn Python/Pygame sang WebAssembly và Javascript Runtime (CPython 3.12 WebAssembly). | Cho phép chạy Python thuần túy trực tiếp trên trình duyệt không cần cài đặt; hỗ trợ WebGL Canvas và WebAudio. |
| **Backend Framework** | **FastAPI (ASGI)** | 0.115+ | Xây dựng RESTful API, tài liệu tương tác tự động Swagger OpenAPI, xử lý yêu cầu bất đồng bộ (Async I/O). | Tốc độ thực thi cực nhanh (ngang ngửa Node.js và Go); hỗ trợ kiểm định kiểu dữ liệu tự động với Pydantic V2; kiến trúc Async giảm tải CPU khi có nhiều sinh viên truy cập cùng lúc. |
| **ASGI Server** | **Uvicorn** | 0.30+ | Web server chuẩn ASGI phục vụ ứng dụng FastAPI trên môi trường Production. | Đơn giản, siêu nhẹ, tích hợp socket bất đồng bộ `uvloop` hiệu năng cao. |
| **Mật Mã & Bảo Mật** | **Argon2 (`pwdlib`) + PyJWT** | 0.2+ / 2.8+ | Băm mật khẩu đạt chuẩn OWASP và sinh/xác thực mã truy cập JWT Bearer Token. | Argon2 là thuật toán thắng giải Password Hashing Competition (chống tấn công phần cứng GPU/ASIC); JWT hỗ trợ xác thực vô trạng thái (Stateless Authentication) lý tưởng cho Cloud container. |
| **ORM & Di Chuyển Schema** | **SQLAlchemy + Alembic** | 2.0+ / 1.13+ | Ánh xạ đối tượng quan hệ (ORM) và quản trị lịch sử thay đổi cấu trúc bảng cơ sở dữ liệu. | Bảo vệ chống tấn công SQL Injection tuyệt đối; tự động hóa việc đồng bộ schema giữa SQLite (dev) và PostgreSQL (prod). |
| **Cơ Sở Dữ Liệu Sản Xuất** | **Supabase PostgreSQL** | 15+ | Lưu trữ dữ liệu người dùng, tiến trình chiến dịch, nhật ký điều tra và điểm số. | Cơ sở dữ liệu quan hệ mạnh mẽ chuẩn ACID; miễn phí dịch vụ Cloud lưu trữ tại AWS Seoul (`ap-northeast-2`); hỗ trợ Session Pooler cổng 5432 giúp duy trì kết nối ổn định. |
| **Cơ Sở Dữ Liệu Phát Triển** | **SQLite** | 3.x | Chạy kiểm thử tự động cục bộ (Unit Tests/CI) và chế độ phát triển offline. | Không cần cài đặt server; tốc độ chạy test cực nhanh (95 tests hoàn tất dưới 9 giây). |
| **Phân Phối Toàn Cầu (CDN)** | **Cloudflare Pages** | Cloud | Phân phối tĩnh toàn cầu các tệp Wasm (`index.html`, `game.tar.gz`, `game.apk`). | Băng thông miễn phí không giới hạn; tự động cấp chứng chỉ bảo mật SSL/TLS; mạng lưới Edge CDN phân tán hơn 300 thành phố giúp giảm độ trễ tải game. |
| **Máy Chủ Ứng Dụng (PaaS)** | **Render Free Web Service** | Cloud | Chạy container Linux Ubuntu Python 3.12 chứa FastAPI backend. | Chi phí 0 USD/tháng; tự động triển khai (Auto-deploy) từ Git commit; quản lý biến môi trường bảo mật tập trung. |
| **Kiểm Thử Tự Động (Testing)** | **Pytest + Playwright** | 8.x / 1.48+ | Kiểm thử đơn vị logic, kiểm thử tích hợp API và kiểm thử tự động giao diện trình duyệt (E2E Smoke Tests). | Kiểm chứng tính đúng đắn toàn diện từ mã nguồn Python đến đồ họa Canvas trên trình duyệt thực tế. |

---

## 3. HỆ THỐNG SƠ ĐỒ KIẾN TRÚC & LUỒNG HỆ THỐNG (MERMAID DIAGRAMS)

### 3.1. Sơ đồ Kiến trúc Phân Tầng Hướng Dịch vụ (Layered Architecture)

```mermaid
flowchart TD
    subgraph Client["1. TẦNG TRÌNH DIỄN (CLIENT - PRESENTATION TIER)"]
        UI["HUD & Design System (ui.py, 1280x720 16:9)"]
        FSM["Scene State Machine (main.py: App)"]
        subgraph Modes["Hai Chế Độ Trải Nghiệm"]
            SIM["Chế độ Mô phỏng (Simulation Workspace)\n- NexaMail, Tra cứu IP/Domain, Phân tích log"]
            RPG["Chế độ Nhập vai 2D (RPG Scene 2.0)\n- SOC Floor, NPC Interaction, 5 Minigames"]
        end
        WASM["Bộ máy thực thi Pygbag WebAssembly / Emscripten"]
        TOUCH["Cụm điều khiển cảm ứng di động & Mobile Prompt Bridge"]
    end

    subgraph Transport["2. TẦNG TRUYỀN THÔNG & MẠNG (TRANSPORT TIER)"]
        API_CLIENT["ApiClient (game/api.py)"]
        DYNAMIC_RES["Cơ chế phân giải URL động (window.CYBERGUARD_API_URL / ?api=)"]
        CORS["CORS Policy Validation (*.pages.dev)"]
    end

    subgraph Backend["3. TẦNG NGHIỆP VỤ & BẢO MẬT (BACKEND - APPLICATION TIER)"]
        ROUTER["FastAPI ASGI Router (backend/app.py)"]
        AUTH_SVC["Dịch vụ Xác thực & Phân quyền RBAC (Argon2 + JWT)"]
        SESSION_SVC["Quản lý Phiên chơi (Game Session Manager)"]
        SCORING["Bộ Chấm Điểm Độc Lập Phía Server (CIA Triad Authority)"]
        FORENSIC_GATE["Cổng Kiểm Chứng Điều Tra (Bắt buộc >= 2 Manh Mối)"]
    end

    subgraph Persistence["4. TẦNG DỮ LIỆU & LƯU TRỮ (PERSISTENCE TIER)"]
        ORM["SQLAlchemy ORM Data Mapping"]
        POOLER["Session Connection Pooler (Port 5432)"]
        PG["Supabase PostgreSQL Cloud Database (AWS Seoul)"]
        MIGRATIONS["Alembic Migration Versioning"]
    end

    UI --> FSM
    FSM --> SIM
    FSM --> RPG
    TOUCH --> RPG
    SIM --> API_CLIENT
    RPG --> API_CLIENT
    API_CLIENT --> DYNAMIC_RES
    DYNAMIC_RES -->|HTTPS REST API Call| CORS
    CORS --> ROUTER
    ROUTER --> AUTH_SVC
    ROUTER --> SESSION_SVC
    SESSION_SVC --> FORENSIC_GATE
    FORENSIC_GATE --> SCORING
    AUTH_SVC --> ORM
    SCORING --> ORM
    ORM --> POOLER
    POOLER --> PG
    MIGRATIONS -.->|Quản lý Schema| PG
```

---

### 3.2. Sơ đồ Triển khai Đám mây Chi phí 0 USD (Zero-Cost Deployment Topology)

```mermaid
flowchart LR
    subgraph Users["Người Dùng Trực Tuyến"]
        PC["Trình duyệt Máy tính\n(Chrome, Edge, Firefox)"]
        MOBILE["Trình duyệt Di động\n(iOS Safari, Android Chrome)"]
    end

    subgraph Edge["Cloudflare Pages CDN (Global Edge)"]
        CF["cyberguard-5gu.pages.dev\n- index.html (Khởi tạo Wasm)\n- game.tar.gz (4.76 MB)\n- game.apk (4.78 MB)\n- Auto SSL / DDoS Shield"]
    end

    subgraph Cloud["Render Cloud (Singapore Region)"]
        API["cyberguard-api-r7cl.onrender.com\n- FastAPI Container (Python 3.12)\n- Xử lý JWT Bearer\n- Chấm điểm CIA Triad\n- CORS Allowed: *.pages.dev"]
    end

    subgraph DB["Supabase Cloud (AWS Seoul Region)"]
        DB_POOL["Session Pooler (IPv4 Port 5432)"]
        POSTGRES["PostgreSQL 15 Managed DB\n- users\n- game_sessions\n- player_decisions\n- player_progress"]
    end

    PC -->|1. Tải static bundle| CF
    MOBILE -->|1. Tải static bundle| CF
    PC -->|2. Gọi REST API| API
    MOBILE -->|2. Gọi REST API| API
    API -->|3. Truy vấn SQL có băm/mã hóa| DB_POOL
    DB_POOL --> POSTGRES
```

---

### 3.3. Sơ đồ Thực Thể Liên Kết Cơ Sở Dữ Liệu (Database ERD)

```mermaid
erDiagram
    USERS ||--o{ GAME_SESSIONS : "khởi tạo"
    USERS ||--o{ PLAYER_PROGRESS : "ghi nhận tiến trình"
    GAME_SESSIONS ||--o{ PLAYER_DECISIONS : "lưu các quyết định"
    GAME_SESSIONS ||--o{ SCENARIO_PROGRESS : "theo dõi giai đoạn"
    GAME_SESSIONS ||--o{ FORENSIC_INSPECTIONS : "lưu vết điều tra"

    USERS {
        uuid id PK "Khóa chính UUID v4"
        string email UK "Địa chỉ email định danh duy nhất"
        string hashed_password "Mật khẩu băm thuật toán Argon2"
        string full_name "Họ tên hiển thị của người chơi"
        string role "Vai trò: player hoặc admin"
        timestamp created_at "Thời điểm tạo tài khoản"
    }

    GAME_SESSIONS {
        uuid id PK "Mã định danh phiên chơi"
        uuid user_id FK "Liên kết tài khoản người chơi"
        string campaign_id "Mã chiến dịch (CD-01 đến CD-05)"
        string current_scenario_id "Mã kịch bản đang giải quyết"
        integer score "Điểm số tích lũy của phiên"
        boolean is_active "Trạng thái phiên đang hoạt động"
        timestamp created_at "Thời điểm bắt đầu phiên"
    }

    PLAYER_DECISIONS {
        uuid id PK "Mã định danh quyết định"
        uuid session_id FK "Liên kết phiên chơi"
        string scenario_id "Mã kịch bản"
        string choice_id "Lựa chọn của người chơi (A/B/C)"
        integer score_awarded "Điểm số được máy chủ chấm"
        string rank "Xếp loại (S, A, B, C, F)"
        timestamp created_at "Thời điểm ra quyết định"
    }

    FORENSIC_INSPECTIONS {
        uuid id PK "Mã điều tra"
        uuid session_id FK "Liên kết phiên chơi"
        string clue_id "Mã manh mối đã kiểm tra"
        timestamp inspected_at "Thời điểm kiểm tra"
    }

    PLAYER_PROGRESS {
        uuid id PK "Khóa chính"
        uuid user_id FK "Liên kết tài khoản"
        string campaign_id "Mã chiến dịch"
        integer highest_score "Điểm cao nhất đạt được"
        boolean is_completed "Đã hoàn thành chiến dịch hay chưa"
        timestamp updated_at "Lần cập nhật cuối"
    }
```

---

### 3.4. Sơ đồ Máy Trạng Thái Trò Chơi (Game State Machine)

```mermaid
stateDiagram-v2
    [*] --> SPLASH: Khởi động ứng dụng (1280x720)
    SPLASH --> AUTH: Hoàn tất Intro / Bấm Bỏ qua

    state AUTH {
        [*] --> LOGIN_VIEW
        LOGIN_VIEW --> REGISTER_VIEW: Bấm Đăng ký
        REGISTER_VIEW --> LOGIN_VIEW: Đăng ký thành công
        LOGIN_VIEW --> LOGIN_SUCCESS: Xác thực API thành công
    }

    AUTH --> MODE_SELECT: Chọn hình thức trải nghiệm
    
    state MODE_SELECT {
        [*] --> CHOOSE_VIEW
        CHOOSE_VIEW --> SIMULATION_FLOW: Chọn "Chế độ Mô phỏng Máy trạm"
        CHOOSE_VIEW --> RPG_FLOW: Chọn "Chế độ Nhập vai 2D RPG 2.0"
    }

    state SIMULATION_FLOW {
        [*] --> CAMPAIGN_LIST
        CAMPAIGN_LIST --> MISSION_BRIEF: Chọn chiến dịch (CD-01 -> CD-05)
        MISSION_BRIEF --> WORKSPACE: Bắt đầu điều tra
        WORKSPACE --> FORENSIC_APP: Mở NexaMail / Log / Tra cứu IP
        FORENSIC_APP --> DECISION_MODAL: Đủ bằng chứng (>= 2 manh mối)
        DECISION_MODAL --> CONSEQUENCE: Gửi quyết định lên API Server
    }

    state RPG_FLOW {
        [*] --> RPG_INIT: Tải bản đồ SOC & Tạo NPC
        RPG_INIT --> EXPLORATION: Di chuyển (Phím A/D hoặc D-Pad ảo di động)
        EXPLORATION --> NPC_DIALOGUE: Tương tác NPC Linh/Minh (Phím E / Chạm nút ảo)
        NPC_DIALOGUE --> MINIGAME_OVERLAY: Mở Minigame chuyên dụng
        MINIGAME_OVERLAY --> EVIDENCE_LOGGED: Hoàn thành giải mã & lưu manh mối
        EVIDENCE_LOGGED --> TACTICAL_DECISION: Mở giao diện Quyết định Chiến thuật
        TACTICAL_DECISION --> CONSEQUENCE: Chấm điểm phía máy chủ
    }

    CONSEQUENCE --> LEADERBOARD: Xem bảng thành tích
    LEADERBOARD --> MODE_SELECT: Chơi tiếp chiến dịch khác
    LEADERBOARD --> [*]: Đăng xuất / Thoát
```

---

### 3.5. Sơ đồ Trình Tự Xác Thực & Chấm Điểm Zero-Trust (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Người Chơi (Browser / Mobile)
    participant Client as Game Client (Pygame Wasm)
    participant API as FastAPI Backend (Render)
    participant DB as Supabase PostgreSQL

    Note over Player,DB: 1. GIAI ĐOẠN ĐĂNG NHẬP & CẤP TOKEN
    Player->>Client: Nhập email & mật khẩu (hoặc bấm [⚡ Vào Nhanh])
    Client->>API: POST /auth/login {email, password}
    API->>DB: SELECT * FROM users WHERE email = :email
    DB-->>API: Trả về bản ghi user (hashed_password Argon2)
    API->>API: Xác thực mật khẩu bằng verify_password(Argon2)
    API-->>Client: HTTP 200 OK {access_token: "JWT...", user: {...}}
    Client->>Client: Lưu JWT Token vào ApiClient memory

    Note over Player,DB: 2. GIAI ĐOẠN ĐIỀU TRA MANH MỐI
    Player->>Client: Mở minigame / kiểm tra chứng cứ (Clue 1, Clue 2)
    Client->>API: POST /sessions/{session_id}/inspect {clue_id: "clue-01"} (Bearer Token)
    API->>DB: INSERT INTO forensic_inspections (session_id, clue_id)
    DB-->>API: Lưu thành công
    API-->>Client: HTTP 200 OK {inspected: true, total_clues: 2}

    Note over Player,DB: 3. GIAI ĐOẠN RA QUYẾT ĐỊNH & CHẤM ĐIỂM ZERO-TRUST
    Player->>Client: Chọn hành động chiến thuật (Choice B: Cách ly máy nhiễm)
    Client->>API: POST /sessions/{session_id}/decision (Header: Idempotency-Key)\nBody: {choice_id: "choice-b"}
    
    critical Kiểm tra điều kiện tiên quyết (Forensic Verification Gate)
        API->>DB: SELECT COUNT(*) FROM forensic_inspections WHERE session_id = :id
        DB-->>API: Số manh mối = 2
        API->>API: Kiểm tra: số manh mối >= 2 -> ĐỦ ĐIỀU KIỆN
    end

    API->>API: Tính toán điểm số CIA Triad (Bí mật 30%, Toàn vẹn 25%, Sẵn sàng 20%, Vệ sinh 25%)
    API->>DB: INSERT INTO player_decisions (session_id, choice_id, score, rank)
    API->>DB: UPDATE player_progress SET highest_score = :score, is_completed = true
    DB-->>API: Ghi nhận thành công
    API-->>Client: HTTP 200 OK {score: 88, rank: "A", consequences: "Hệ thống an toàn!"}
    Client->>Player: Hiển thị màn hình Hậu quả (Consequences) & Điểm số Xếp hạng
```

---

### 3.6. Sơ đồ Luồng Xử Lý Mã Nguồn Chế Độ RPG 2.0 (RPG Mode Code Flow)

```mermaid
flowchart TD
    Start(["Bắt đầu chu trình frame (dt = 1/60s)"]) --> InputCheck{"Thu thập sự kiện đầu vào"}
    
    subgraph InputProcessing["Xử lý điều khiển Đa nền tảng"]
        InputCheck -->|Bàn phím vật lý| KBD["Đọc pygame.key.get_pressed()\n- Phím A/D: Đi trái/phải\n- Phím Shift: Chạy nhanh\n- Phím E: Tương tác"]
        InputCheck -->|Màn hình cảm ứng| TOUCH["Xử lý chạm Virtual D-Pad\n- Chạm giữ ◀/▶: touch_left/right\n- Nút ⚡: Bật/tắt chế độ chạy\n- Nút 💬: touch_interact"]
    end

    KBD --> MoveUpdate["Player.handle_input(dt, touch_left, touch_right, touch_run)"]
    TOUCH --> MoveUpdate

    MoveUpdate --> PhysCalc["Tính vận tốc & tọa độ mới: new_x = x + vx * dt"]
    PhysCalc --> CollisionCheck{"Kiểm tra va chạm (collision.py)"}
    
    CollisionCheck -->|Va chạm vật cản/tường| StopMove["Dừng chuyển động trục X (vx = 0)"]
    CollisionCheck -->|Không va chạm| ApplyMove["Cập nhật vị trí nhân vật (player.rect.x = new_x)"]

    StopMove --> CamUpdate["Camera.update(target=player.rect)\n- Di chuyển khung nhìn mượt mà (Lerp)\n- Khóa biên giới hạn thế giới (world.bounds)"]
    ApplyMove --> CamUpdate

    CamUpdate --> ProximityCheck{"Kiểm tra khoảng cách với NPC (InteractionSystem)"}
    ProximityCheck -->|Khoảng cách <= 60px| HighlightPrompt["active_target = NPC\n- Nút [E] sáng đèn Cyber Green\n- Hiện bong bóng gợi ý: 'Nói chuyện'"]
    ProximityCheck -->|Ngoài khoảng cách| ClearPrompt["active_target = None\n- Ẩn nút gợi ý tương tác"]

    HighlightPrompt --> InteractCheck{"Người chơi kích hoạt tương tác (Phím E / Chạm nút ảo)?"}
    ClearPrompt --> RenderPhase
    
    InteractCheck -->|Không| RenderPhase["Vẽ khung hình (Render Pipeline)"]
    InteractCheck -->|Có| OpenDialogue["Mở DialogueBox (dialogue.py) hoặc Kích hoạt Minigame Overlay"]

    OpenDialogue --> RenderPhase

    subgraph RenderPipeline["Thứ tự Vẽ Đồ Họa (Z-Index Layering)"]
        RenderPhase --> L1["1. Vẽ hình nền văn phòng SOC (Floor, Wall, Desks)"]
        L1 --> L2["2. Vẽ các NPC đồng nghiệp (Linh, Minh, Huy...)"]
        L2 --> L3["3. Vẽ nhân vật chính (Player Sprite & Animation)"]
        L3 --> L4["4. Vẽ hiệu ứng ánh sáng đèn Cyber & Terminal"]
        L4 --> L5["5. Vẽ HUD thông tin (Điểm, Nhiệm vụ, Threat Meter)"]
        L5 --> L6["6. Vẽ cụm nút ảo di động (D-Pad, Run, Interact [E])"]
        L6 --> L7["7. Vẽ hộp thoại / Cửa sổ Minigame (nếu đang mở)"]
    end

    L7 --> FlipDisplay["pygame.display.flip() & asyncio.sleep(0) cho Pygbag"]
    FlipDisplay --> End(["Kết thúc frame, chuyển sang frame kế tiếp"])
```

---

## 4. PHÂN TÍCH CHI TIẾT LUỒNG CODE & KIẾN TRÚC TỪNG MODULE

### 4.1. Vòng Lặp Chính Game (Main Async Event Loop)
- **Tệp nguồn:** [game/main.py](file:///c:/Project/Python_game/game/main.py)
- **Cơ chế đặc thù WebAssembly:** Trong môi trường Wasm của trình duyệt, các tác vụ không được phép sử dụng vòng lặp vô hạn dạng chặn (`while True: time.sleep(0.016)`) vì sẽ đóng băng luồng xử lý giao diện của trình duyệt (Browser UI Thread).
- **Giải pháp hiện thực:** Toàn bộ vòng lặp được cấu trúc dưới dạng hàm bất đồng bộ `async def main()`:
  ```python
  while running:
      dt = clock.tick(60) / 1000.0
      # Xử lý sự kiện Pygame
      for event in pygame.event.get():
          ...
      # Cập nhật và vẽ cảnh hiện tại
      current_scene.update(dt)
      current_scene.draw(screen)
      pygame.display.flip()
      # Nhường quyền điều khiển cho WebAssembly Event Loop
      await asyncio.sleep(0)
  ```

### 4.2. Cầu Nối Nhập Liệu & Điều Khiển Di Động (Mobile Bridge & Virtual Controls)
- **Tệp nguồn:** [game/main.py](file:///c:/Project/Python_game/game/main.py) và [game/rpg/scene.py](file:///c:/Project/Python_game/game/rpg/scene.py)
- **Cơ chế bàn phím ảo di động:** Trình duyệt di động (iOS/Android) chỉ bật bàn phím ảo khi có tương tác trực tiếp vào thẻ HTML `<input>`. Để giải quyết việc thẻ `<canvas>` không bật được bàn phím, `main.py` tích hợp cầu nối:
  ```python
  if platform.system() == "Emscripten":
      import platform as wasm_platform
      user_input = wasm_platform.window.prompt(prompt_text, current_value)
      if user_input is not None:
          self.fields[key] = user_input
  ```
- **Cụm nút ảo cảm ứng:** Trong `game/rpg/scene.py`, các nút ảo `btn_touch_left`, `btn_touch_right`, `btn_touch_run`, `btn_touch_interact` được bắt sự kiện qua `MOUSEBUTTONDOWN`, `MOUSEBUTTONUP` và `MOUSEMOTION` (Pygame chuyển đổi thao tác chạm ngón tay trên màn hình cảm ứng thành tọa độ chuột).

### 4.3. Cổng Xác Thực & Quản Lý Phiên (Backend Auth & Session Management)
- **Tệp nguồn:** [backend/security.py](file:///c:/Project/Python_game/backend/security.py) và [backend/app.py](file:///c:/Project/Python_game/backend/app.py)
- **Quy trình:**
  1. Mật khẩu được băm bằng thuật toán **Argon2id** (độ an toàn cao hơn bcrypt, chống tấn công bộ nhớ song song).
  2. Khi đăng nhập thành công, máy chủ cấp **JWT Bearer Token** có thời hạn sử dụng dài hạn, payload chứa `sub` (User UUID) và `role` (`player` hoặc `admin`).
  3. Client lưu token trong bộ nhớ RAM (`ApiClient._token`), không lưu vào LocalStorage không an toàn để tránh tấn công XSS.

### 4.4. 5 Minigame Điều Tra Chuyên Dụng (Forensic Minigames)
- **Vị trí thư mục:** [game/rpg/minigames/](file:///c:/Project/Python_game/game/rpg/minigames/)
  1. `email_inspector.py`: Kiểm tra tiêu đề email (SPF, DKIM, DMARC), phân tích Return-Path giả mạo.
  2. `url_scanner.py`: Quét chuỗi URL (Typosquatting, mã hóa Punycode, chứng chỉ SSL giả).
  3. `packet_analyzer.py`: Mô phỏng Wireshark, lọc gói tin TCP/HTTP bất thường chứa shell độc hại.
  4. `pbx_inspector.py`: Phân tích nhật ký tổng đài VoIP/PBX phát hiện tấn công lừa đảo qua điện thoại (Vishing).
  5. `ir_console.py`: Bàn điều khiển ứng cứu sự cố, phân tích bộ nhớ và tiến trình độc hại.

---

## 5. KỊCH BẢN THUYẾT TRÌNH BẢO VỆ ĐỀ TÀI (PRESENTATION & DEMO SCRIPT)

Kịch bản được thiết kế cho thời lượng **10 - 12 phút** trước Hội đồng chấm đề tài:

| Phút | Phần Trình Bày | Nội Dung Trọng Tâm | Slide / Thao Tác Trực Quan |
| :---: | :--- | :--- | :--- |
| **0 - 2** | **Mở Đầu & Vấn Đề** | - Giới thiệu tên đề tài và nhóm thực hiện.<br>- Nêu bật thực trạng: Đào tạo ATTT nhàm chán, sinh viên thiếu môi trường thực hành phản xạ sự cố.<br>- Giới thiệu giải pháp: CyberGuard - game mô phỏng đào tạo trực tiếp trên trình duyệt web. | Slide 1-3: Thực trạng, số liệu vi phạm dữ liệu toàn cầu, khoảng cách kỹ năng nhân sự ATTT. |
| **2 - 4** | **Kiến Trúc & Công Nghệ** | - Trình bày mô hình phân tầng hướng dịch vụ.<br>- Điểm đột phá: Biên dịch Pygame sang WebAssembly (Pygbag) chạy mượt mà trên mọi thiết bị.<br>- Kiến trúc backend FastAPI + Supabase PostgreSQL.<br>- Nguyên tắc an toàn: Chấm điểm tập trung phía máy chủ (Zero-Trust Authority). | Slide 4-6: Sơ đồ kiến trúc phân tầng (Sơ đồ 3.1) và Sơ đồ triển khai đám mây 0 USD (Sơ đồ 3.2). |
| **4 - 8** | **LIVE DEMO HỆ THỐNG** | **Thao tác trực tiếp trên trang live [https://cyberguard-5gu.pages.dev/](https://cyberguard-5gu.pages.dev/):**<br>1. **Màn hình Đăng nhập:** Bấm `[⚡ VÀO NHANH]` chứng minh cơ chế xác thực JWT và kết nối Render Backend.<br>2. **Chế độ RPG 2.0:** Di chuyển nhân vật trong văn phòng SOC, nói chuyện với NPC Linh.<br>3. **Điều tra số (Minigame):** Mở minigame kiểm tra tiêu đề email lừa đảo, phát hiện Return-Path giả mạo.<br>4. **Quyết định chiến thuật:** Chọn phương án cách ly máy trạm, nhận kết quả chấm điểm CIA Triad từ máy chủ. | Màn hình trình chiếu web live; có thể mở điện thoại trình diễn tính năng xoay ngang và nút ảo D-Pad. |
| **8 - 10** | **Kết Quả & Thống Kê** | - Đạt 95/95 ca kiểm thử tự động (Unit Test, Integration Test, Playwright).<br>- Chi phí vận hành: Hoàn toàn 0 USD/tháng nhờ kết hợp Cloudflare Pages + Render + Supabase.<br>- Hệ thống đã vận hành thực tế và lưu trữ an toàn hơn 5,900+ bản ghi học tập. | Slide 7-8: Bảng thống kê kết quả kiểm thử, biểu đồ trọng số CIA Triad và giao diện Swagger API. |
| **10 - 12** | **Kết Luận & Hướng Mở Rộng** | - Đóng góp chính của đề tài.<br>- Hướng phát triển: Bổ sung chế độ Multiplayer Co-op SOC Team, tích hợp thêm kịch bản Ransomware nâng cao.<br>- Lời cảm ơn và chuyển sang phần Hỏi - Đáp. | Slide 9: Tóm tắt kết luận và thông tin liên hệ. |

---

## 6. BỘ CÂU HỎI PHẢN BIỆN CỦA HỘI ĐỒNG & HƯỚNG DẪN TRẢ LỜI (DEFENSE Q&A)

### Câu Hỏi 1: "Tại sao nhóm chọn phát triển game bằng Python/Pygame rồi biên dịch sang WebAssembly mà không dùng Unity, Godot hay React/HTML5 Canvas từ đầu?"
* **Gợi ý trả lời:**
  1. **Tính sư phạm và hệ sinh thái ATTT:** Python là ngôn ngữ tiêu chuẩn vàng trong ngành An toàn thông tin và Khoa học dữ liệu. Việc xây dựng logic mô phỏng điều tra mạng, phân tích gói tin, xử lý log bằng Python cho phép tái sử dụng trực tiếp các thư viện và cấu trúc dữ liệu chuẩn của ngành ATTT.
  2. **Trọng lượng siêu nhẹ:** Một bản build Unity WebGL thường nặng từ 25MB đến 50MB, mất nhiều thời gian tải trang. Gói WebAssembly Pygbag của CyberGuard chỉ nặng **4.76 MB**, giúp tải nhanh tức thì ngay cả trên mạng di động 4G.
  3. **Thách thức kỹ thuật & Đóng góp:** Việc biên dịch thành công một dự án Pygame phức tạp sang WebAssembly với giao tiếp mạng bất đồng bộ (Async Fetch Bridge) và hỗ trợ cảm ứng đa điểm trên di động là một đóng góp kỹ thuật độc đáo và chứng minh năng lực làm chủ công nghệ lõi của nhóm.

### Câu Hỏi 2: "Người chơi có thể sửa điểm số trên trình duyệt (F12 / Console Hack) để gian lận bảng xếp hạng hay không?"
* **Gợi ý trả lời:**
  * **Hoàn toàn không thể.** Hệ thống áp dụng triệt để nguyên tắc **Zero-Trust Client**:
    * Client (trình duyệt) được coi là môi trường không an toàn. Mọi phép tính điểm số đều được thực hiện độc quyền tại backend FastAPI.
    * Client chỉ gửi định danh hành động (`clue_id`) và lựa chọn (`choice_id`).
    * Máy chủ kiểm tra điều kiện tiên quyết: Nếu người chơi chưa điều tra tối thiểu 2 manh mối hợp lệ trong phiên chơi hiện tại, máy chủ sẽ từ chối chấm điểm (Forensic Verification Gate).
    * Các quyết định được bảo vệ chống gửi lặp bằng mã định danh giao dịch `Idempotency-Key`. Do đó, việc can thiệp biến trên trình duyệt không ảnh hưởng đến cơ sở dữ liệu Supabase.

### Câu Hỏi 3: "Hệ thống làm thế nào để đảm bảo chi phí 0 USD mà vẫn hoạt động ổn định khi có nhiều sinh viên cùng truy cập?"
* **Gợi ý trả lời:**
  * Nhóm sử dụng kiến trúc phân tán phi tập trung:
    * **Cloudflare Pages CDN:** Chịu toàn bộ tải băng thông tĩnh (tải tệp game 4.76MB), Cloudflare miễn phí băng thông không giới hạn và có mạng lưới Edge Cache toàn cầu.
    * **FastAPI Backend (Render):** Chỉ xử lý các gói tin JSON REST API siêu nhẹ (kích thước vài trăm bytes). Nhờ kiến trúc bất đồng bộ (Async I/O), một container nhỏ có thể xử lý hàng trăm kết nối đồng thời mà không nghẽn luồng.
    * **Supabase PostgreSQL:** Sử dụng cổng Session Pooler (5432) giúp gộp và tối ưu các kết nối cơ sở dữ liệu, ngăn chặn hiện tượng tràn kết nối (Connection Exhaustion).

### Câu Hỏi 4: "Trên điện thoại, làm cách nào game phân biệt được giữa việc cuộn màn hình và việc nhấn nút điều khiển nhân vật?"
* **Gợi ý trả lời:**
  * Nhóm đã cấu hình CSS chuyên sâu `canvas.emscripten { touch-action: none; }` để vô hiệu hóa hoàn toàn cử chỉ zoom/pan mặc định của trình duyệt di động khi chạm vào vùng Canvas.
  * Trong mã nguồn Python (`game/rpg/scene.py`), hệ thống phân tách rõ ràng tọa độ các vùng nút ảo (Virtual D-Pad Rectangles). Khi người chơi chạm vào vùng nút, sự kiện chạm được "tiêu thụ" ngay lập tức để cập nhật biến trạng thái chuyển động `touch_left` / `touch_right`, không làm ảnh hưởng đến các thành phần khác.
