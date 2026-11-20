# CYBERGUARD — NHẬT KÝ THAY ĐỔI (CHANGELOG)
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày khởi tạo:** 20-11-2026 (ICT)

---

## [Baseline 1.0.0] — 20-11-2026
### Hiện trạng trước khi chuyển đổi RPG 2.0:
- **Backend API:** FastAPI 1.0.0, 13+ endpoints, xác thực Argon2 + JWT Bearer, phân quyền Player/Admin (RBAC), kiểm soát điểm phía máy chủ (Server-side scoring), chống trùng lặp `Idempotency-Key`.
- **Cơ sở dữ liệu:** SQLAlchemy 2.0 ORM, SQLite cho dev cục bộ (`database/cyberguard.db`), PostgreSQL cấu hình cho production, migrations qua Alembic (`database/migrations/`).
- **Game Client:** Pygame CE 2.5.2, 12 scenes 2D tĩnh (`splash`, `login`, `menu`, `campaigns`, `briefing`, `simulation`, `decision`, `feedback`, `results`, `profile`, `admin`, `settings`), độ phân giải 1280×720 (tỷ lệ 16:9).
- **Dữ liệu kịch bản:** 5 chiến dịch, 35 tình huống (`game/data/campaigns.json`, `game/scenarios.py`, `game/rules.py`).
- **Kiểm thử tự động:** 14/14 bài test `pytest` vượt qua 100% (`tests/test_api.py`, `tests/test_api_client.py`, `tests/test_game_ui.py`, `tests/test_scenario_data.py`).
- **WebAssembly Build:** Đóng gói pygbag qua `deployment/build_web.py`, chạy trên Chromium với cầu nối bất đồng bộ `platform.jsiter`.
- **Commit Baseline:** `3e51bf2` trên nhánh `main`. Nhánh phát triển mới: `feature/rpg-2.0`.

### Kế hoạch bảo toàn và phương án Rollback:
1. **Bảo toàn dữ liệu & Backend:** Tuyệt đối không xóa hoặc thay đổi cấu trúc bảng CSDL hiện có. Không thay đổi API contract của `/auth/register`, `/auth/login`, `/sessions`, `/sessions/{id}/inspect/{clue_id}`, `/sessions/{id}/decision`, `/profile`, `/leaderboard`.
2. **Bảo toàn kiểm thử:** Tất cả 14 bài test hiện hữu phải luôn đạt (100% PASS) qua từng giai đoạn nâng cấp.
3. **Phương án Rollback:** Nếu phát sinh lỗi phá vỡ kiến trúc, có thể rollback tức thì về commit baseline `3e51bf2` trên nhánh `main` bằng lệnh `git checkout main`.

---

## [RPG 2.0 — Giai đoạn 0: Khảo sát & Bảo toàn] — 20-11-2026
- Kiểm toán toàn bộ source code, database, API và kiểm thử.
- Tạo nhánh Git `feature/rpg-2.0`.
- Thiết lập hệ thống báo cáo: `CHANGELOG.md`, `TECHNICAL_TEST_REPORT.md`, `GAMEPLAY_TEST_REPORT.md`, `IMPLEMENTATION_STATUS.md`.
- Lập sơ đồ cấu trúc module cho hệ thống RPG 2.0 đặt trong `game/rpg/`.
