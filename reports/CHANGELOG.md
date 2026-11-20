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
- **Kiểm thử tự động:** 14/14 bài test `pytest` vượt qua 100%.
- **Commit Baseline:** `3e51bf2` trên nhánh `main`. Nhánh phát triển mới: `feature/rpg-2.0`.

---

## [RPG 2.0 — Giai đoạn 0: Khảo sát & Bảo toàn] — 20-11-2026
- Kiểm toán toàn bộ source code, database, API và kiểm thử.
- Tạo nhánh Git `feature/rpg-2.0`.
- Thiết lập hệ thống báo cáo: `CHANGELOG.md`, `TECHNICAL_TEST_REPORT.md`, `GAMEPLAY_TEST_REPORT.md`, `IMPLEMENTATION_STATUS.md`.

---

## [RPG 2.0 — Giai đoạn 1: Xây dựng RPG Core] — 20-11-2026
- `game/rpg/constants.py`: Thiết lập các hằng số vật lý, màu sắc cyberpunk, kích thước nhân vật, trạng thái NPC.
- `game/rpg/collision.py`: Triển khai `CollisionSystem`, `RectCollider`, `TriggerZone` với thuật toán Continuous Collision (Swept AABB) ngăn ngừa hiện tượng xuyên tường.
- `game/rpg/camera.py`: Triển khai `Camera` hỗ trợ bám theo nhân vật (lerp smoothing), kẹp biên phòng (room boundary clamp) và rung lắc màn hình khi có báo động (Screen Shake).
- `game/rpg/player.py`: Triển khai `Player` với các hoạt ảnh đi bộ, chạy nhanh, thở nhịp nhàng khi đứng yên và gõ phím khi tương tác.
- `game/rpg/entities.py`: Triển khai `Entity`, `NPC`, `NPCManager` với trang phục và cử chỉ đặc trưng cho Linh, Minh, Huy, Trang, Khang.
- `game/rpg/world.py`: Triển khai `WorldManager`, `Room`, `InteractiveProp` dựng các phòng: Văn phòng NexaTech, Phòng Máy Chủ IT, Sảnh Hành Lang.
- `game/rpg/interaction.py`: Triển khai `InteractionSystem` hiển thị nhãn gợi ý tương tác `[E]` lơ lửng trên mục tiêu.
- Thêm bài kiểm thử `tests/test_rpg_core.py` (4/4 tests passed).

---

## [RPG 2.0 — Giai đoạn 2: Xây dựng RPG Systems] — 20-11-2026
- `game/rpg/dialogue.py`: Hệ thống hội thoại phân nhánh `DialogueSystem` có chân dung NPC, chữ tiếng Việt có dấu và cơ chế ghi nhớ cờ quyết định.
- `game/rpg/quest.py`: Hệ thống `QuestManager` và Sổ tay nhiệm vụ `QuestJournal` (phím [J]) theo dõi mục tiêu từng chặng.
- `game/rpg/evidence.py`: Hệ thống `EvidenceBoard` (phím [B]) thu thập, phân loại rủi ro và liên kết các manh mối số.
- `game/rpg/events.py`: Hệ thống `EventDirector` điều phối còi báo động, thông báo toast và các sự kiện kịch tính trong văn phòng.
- `game/rpg/threat.py`: Hệ thống `ThreatProgression` đo đạc mức độ đe dọa, tính điểm CIA Triad và tác động kinh doanh (Business Impact).
- Thêm bài kiểm thử `tests/test_rpg_systems.py` (4/4 tests passed).

---

## [RPG 2.0 — Giai đoạn 3: Vertical Slice CD-01 "MÃ OTP CUỐI CÙNG"] — 20-11-2026
- Xây dựng 4 mini-game chuyên sâu:
  - `EmailHeaderInspector`: Soi Return-Path, SPF, DKIM và link rút gọn.
  - `UrlScanner`: Kính lúp bóc tách ký tự Punycode và chứng chỉ SSL giả mạo.
  - `PacketAnalyzer`: Bắt gói tin không mã hóa chứa mật khẩu trên Wi-Fi.
  - `MalwareSandbox`: Phân tích file đuôi kép `.pdf.exe` và cơ chế cô lập mã độc.
- `game/rpg/scene.py`: Điều phối toàn bộ vòng lặp nhiệm vụ Vertical Slice CD-01 hoàn chỉnh.
- Kết nối `RPGScene` vào `game/main.py` qua nút *"BẮT ĐẦU NHẬP VAI 2D RPG"* trên màn hình Briefing.
- Thêm bài kiểm thử `tests/test_rpg_slice.py` (3/3 tests passed).

---

## [RPG 2.0 — Giai đoạn 4 & 5: Mở rộng 5 Chiến dịch & Kiểm thử Hoàn thiện] — 20-11-2026
- Mở rộng hỗ trợ toàn diện cả 5 chiến dịch (CD-01 đến CD-05) trong hệ thống Side-scrolling RPG.
- Thêm bài kiểm thử `tests/test_rpg_campaigns.py` (5/5 tests passed).
- Chạy toàn bộ test suite đạt **30/30 tests passed (100%)** không có bất kỳ lỗi hồi quy nào.
- Đóng gói thành công WebAssembly (`pygbag`) với đầy đủ 36 tệp nguồn tại `game/build/web/index.html`.
