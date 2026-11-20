# CYBERGUARD: DIGITAL DEFENSE — BÁO CÁO HIỆN TRẠNG VÀ KIẾN TRÚC HỆ THỐNG (BASELINE)

**Ngày lập báo cáo:** 20-11-2026 (ICT)  
**Chi nhánh làm việc (Branch):** `feature/rpg-2.0`  
**Commit cơ sở:** `23cffc6` (fix(gameplay): hoàn thiện toàn bộ luồng nhiệm vụ và cơ chế chuyển tiếp CD-01 đến CD-05 trong RPG 2D)  
**Trạng thái Working Tree:** Clean (100% committed, đồng bộ với origin)  
**Đơn vị thực hiện:** Nhóm Kiểm Thử & Kỹ Thuật Độc Lập CyberGuard  

---

## 1. TỔNG QUAN HỆ THỐNG VÀ CÔNG NGHỆ

Hệ thống **CyberGuard: Digital Defense** là ứng dụng game giáo dục mô phỏng phòng thủ an ninh mạng (SOC / Incident Response) hoạt động đa nền tảng (Desktop Pygame CE và WebAssembly thông qua Pygbag) kết nối hệ thống Backend API (FastAPI) và cơ sở dữ liệu quan hệ (SQLite/PostgreSQL).

```mermaid
graph TD
    subgraph Client [Client / Game Runtime]
        Main["game/main.py (Game Engine & State Machine)"]
        RPG["game/rpg/scene.py (RPG 2D Incident Response)"]
        Sim["Simulation Mode (Classic Desktop)"]
        Minigames["game/rpg/minigames/ (4 Investigation Tools)"]
        APIClient["game/api.py (Async HTTP & Browser Fetch Bridge)"]
    end

    subgraph Backend [Backend API & Services]
        FastAPI["backend/app.py (FastAPI Routes)"]
        Security["backend/security.py (Argon2 & JWT)"]
        Config["backend/config.py (Env & CORS)"]
        DBEngine["backend/database.py (SQLAlchemy Session)"]
    end

    subgraph Persistence [Database Layer]
        SQLite[("database/cyberguard.db (SQLite)")]
    end

    Main --> RPG
    Main --> Sim
    RPG --> Minigames
    Main --> APIClient
    APIClient -- "REST API (HTTP/JSON)" --> FastAPI
    FastAPI --> Security
    FastAPI --> Config
    FastAPI --> DBEngine
    DBEngine --> SQLite
```

### 1.1. Cấu hình Môi trường Thực tế
- **Hệ điều hành:** Windows 11 (AMD64)
- **Python Runtime:** Python 3.12.10 (`C:\Project\Python_game\.venv\Scripts\python.exe`)
- **Pygame CE:** 2.5.2 (SDL 2.30.8)
- **Pygbag Web Compiler:** 0.9.3 (Cổng phát `http://127.0.0.1:8000`)
- **Backend Server:** FastAPI 0.115.5 + Uvicorn 0.32.0 (Cổng API `http://127.0.0.1:8001`)
- **Database Engine:** SQLite 3 (`database/cyberguard.db`), cấu hình qua `DATABASE_URL=sqlite:///./database/cyberguard.db`
- **Mã hóa Mật khẩu:** Argon2id (`argon2-cffi`)
- **Xác thực Token:** JWT Bearer Token (`python-jose` / `pyjwt`)
- **Test Runner:** Pytest 9.2.0 (`pytest.ini`)

---

## 2. BẢN ĐỒ KIẾN TRÚC VÀ MODULE THỰC TẾ

### 2.1. Phân hệ Gameplay RPG 2D (`game/rpg/`)
| Module | File | Chức năng thực tế |
|---|---|---|
| **Scene Orchestrator** | `game/rpg/scene.py` | Quản lý vòng đời màn chơi RPG, điều phối nhiệm vụ 5 chiến dịch (CD-01 đến CD-05), hội thoại, đạo cụ, camera, âm thanh/báo động, và cửa sổ ra quyết định |
| **World & Rooms** | `game/rpg/world.py` | Kiến trúc phòng ốc (`office`, `server_room`, `corridor`), hệ thống cửa hai chiều, hệ thống đèn báo động khẩn và quản lý đạo cụ |
| **Quest Engine** | `game/rpg/quest.py` | Quản lý tiến độ nhiệm vụ (QuestObjectives), HUD Tracker tự động xuống dòng và Sổ tay nhiệm vụ (Quest Journal [J]) có thanh cuộn |
| **Evidence Board** | `game/rpg/evidence.py` | Quản lý bằng chứng số thu thập từ mini-game và NPC, Bảng điều tra vụ án [B] |
| **Dialogue System** | `game/rpg/dialogue.py` | Cây hội thoại phân nhánh với NPC (Linh, Minh, Trang, Huy) có avatar và callback kết thúc |
| **Threat & CIA** | `game/rpg/threat.py` | Mô hình đe dọa thời gian thực, đo lường chỉ số an toàn CIA Triad (Confidentiality, Integrity, Availability, Security Hygiene) |
| **Entities & Player** | `game/rpg/player.py`, `entities.py` | Điều khiển nhân vật di chuyển (A/D/Shift), sprite hoạt họa, NPC AI trạng thái (Idle, Working, Panicking) |
| **Collision & Physics** | `game/rpg/collision.py`, `camera.py` | Kiểm tra va chạm biên phòng, camera cuộn mượt theo nhân vật |
| **Typography Utility** | `game/rpg/text_util.py` | Hàm ngắt dòng an toàn (`wrap_text`) hỗ trợ 100% tiếng Việt có dấu, triệt tiêu lỗi tràn viền |

### 2.2. Phân hệ Công cụ Điều tra Kỹ thuật Số (`game/rpg/minigames/`)
1. **Email Header Inspector (`email_inspector.py`):** Soi Return-Path giả mạo, bản ghi SPF/DKIM thất bại, URL typosquatting (Dành cho CD-01 Phishing).
2. **Homograph & SSL Scanner (`url_scanner.py`):** Phân tích ký tự đồng hình Cyrillic Punycode và chứng chỉ TLS Self-Signed (Dành cho CD-02 Account Security).
3. **Packet Sniffer Analyzer (`packet_analyzer.py`):** Bắt gói tin POST HTTP truyền mật khẩu dạng rõ (plaintext) và phát hiện BSSID lạ của điểm phát Rogue AP (Dành cho CD-04 Wi-Fi MITM).
4. **Malware Sandbox (`sandbox.py`):** Cách ly tệp độc hại, nhận diện tệp ngụy trang đuôi kép `.pdf.exe` (LockBit) và lệnh `vssadmin` phá hủy Shadow Copies (Dành cho CD-05 Ransomware).

### 2.3. Phân hệ Dữ liệu Chiến dịch (`game/data/` & `game/scenarios.py`)
- Định nghĩa 5 chiến dịch chính:
  1. `phishing` (CD-01: Chiếc Email Bí Ẩn)
  2. `account` (CD-02: Tài Khoản Bị Đe Dọa)
  3. `impersonation` (CD-03: Kẻ Giả Danh)
  4. `wifi` (CD-04: Mạng Wi-Fi Nguy Hiểm)
  5. `data-crisis` (CD-05: Khủng Hoảng Dữ Liệu)
- Mỗi chiến dịch có 7 kịch bản (`-01` đến `-07`) và 3 hành động (`-review`, `-verify`, `-shortcut`).

### 2.4. Phân hệ Backend API & Database (`backend/`)
- Entry point: `backend/app.py`
- Cấu hình: `backend/config.py`
- Database ORM: SQLAlchemy (`backend/database.py`, `backend/models.py`)
- Bảng dữ liệu SQLite (`database/cyberguard.db`):
  - `users`: Tài khoản người chơi (id, email, display_name, password_hash, role, active).
  - `campaigns`: Danh sách chiến dịch authored (id, active, body).
  - `scenarios`, `choices`, `scenario_transitions`: Đồ thị kịch bản mô phỏng.
  - `game_sessions`: Phiên chơi (user_id, campaign_id, scores, flags, inspected, risk, mistakes, completed, final_score).
  - `player_progress`: Tiến độ và điểm số cao nhất của người chơi trên từng chiến dịch.
  - `player_decisions`: Lịch sử quyết định ứng cứu của người chơi.
  - `score_events`: Chi tiết biến động điểm CIA Triad.

### 2.5. Phân hệ WebAssembly & Build Deployment (`deployment/`, `game/build/web/`)
- `deployment/build_web.py`: Script đóng gói ứng dụng Pygame CE thành WebAssembly qua Pygbag.
- `default.tmpl`: Giao diện bao ngoài canvas web, hỗ trợ bridge clipboard (Copy/Paste qua `window.CyberGuardStorage` và `window.CyberGuardFetch`).
- Thư mục web build: `game/build/web` chứa 37 tệp phân phối.

---

## 3. ĐÁNH GIÁ SƠ BỘ VÀ KẾ HOẠCH TEST TIẾP THEO

- Toàn bộ source code hiện tại sạch, không có uncommitted changes.
- Dịch vụ Backend đang chạy trên cổng `8001`, Pygbag đang chạy trên cổng `8000`.
- 67 bài test đơn vị và tích hợp đang PASS 100%.
- Kế hoạch kiểm thử toàn diện sẽ được lập chi tiết trong `reports/SYSTEM_TEST_PLAN.md` để triển khai kiểm thử thực tế trên toàn bộ 5 chiến dịch và các phân hệ.
