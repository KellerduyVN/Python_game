# CYBERGUARD — BÁO CÁO KIỂM THỬ KỸ THUẬT (TECHNICAL TEST REPORT)
**Cập nhật:** 20-11-2026 (ICT)  
**Nhánh:** `feature/rpg-2.0`  
**Môi trường:** Python 3.12, Pygame CE 2.5.2, FastAPI, SQLite (Dev), Alembic, Pygbag 0.9.3

---

## 1. KẾT QUẢ KIỂM THỬ TỰ ĐỘNG (AUTOMATED TEST SUITE)
- Lệnh chạy: `pytest -q`
- Kết quả: **30 passed** trong 1.86s (100% PASS — 0 hồi quy)

| Tệp kiểm thử | Số test | Trạng thái | Nội dung kiểm thử |
|---|:---:|:---:|---|
| `tests/test_api.py` | 4 | **PASS** | Đăng ký tài khoản, JWT token, RBAC, phân quyền admin, session ownership, phân nhánh kịch bản mở khóa chiến dịch, tính idempotency. |
| `tests/test_api_client.py` | 2 | **PASS** | Xử lý mảng JSON, bắt lỗi API khi dữ liệu phản hồi không hợp lệ. |
| `tests/test_game_ui.py` | 4 | **PASS** | Hiển thị màn hình, render font tiếng Việt có dấu, click login, render 12 scene cổ điển. |
| `tests/test_scenario_data.py` | 4 | **PASS** | Kiểm tra đồ thị kịch bản 5 chiến dịch, không có dead-end, công thức điểm CIA theo trọng số, điều tra tối thiểu 2 bằng chứng. |
| `tests/test_rpg_core.py` | 4 | **PASS** | Điều khiển di chuyển nhân vật PlayerController, Continuous Collision chống xuyên tường, Camera lerp theo nhân vật & kẹp biên phòng, NPCManager & Interaction. |
| `tests/test_rpg_systems.py` | 4 | **PASS** | Hội thoại phân nhánh DialogueSystem & lưu cờ trạng thái, Quản lý tiến trình nhiệm vụ QuestManager, Bảng thu thập & liên kết bằng chứng EvidenceBoard, Kích hoạt sự kiện EventDirector & tính điểm tích lũy ThreatProgression. |
| `tests/test_rpg_slice.py` | 3 | **PASS** | Khởi chạy và thu thập bằng chứng qua EmailHeaderInspector, Vận hành bộ công cụ mini-games (UrlScanner, PacketAnalyzer, MalwareSandbox), Vận hành toàn diện luồng Vertical Slice CD-01 ("MÃ OTP CUỐI CÙNG") từ gặp Linh, Minh, kích hoạt báo động khẩn, gặp Huy, ra quyết định và tính điểm CIA. |
| `tests/test_rpg_campaigns.py` | 5 | **PASS** | Khởi tạo và nghiệm thu cơ chế gameplay RPG cho toàn bộ 5 chiến dịch (CD-01 đến CD-05). |

---

## 2. KIỂM TRA LƯỢC ĐỒ CSDL (DATABASE SCHEMA CHECK)
- Lệnh chạy: `alembic check`
- Kết quả: **No new upgrade operations detected**. Schema hoàn toàn đồng bộ với migration `916ac672b92c_initial_schema.py`.

---

## 3. KIỂM TRA BIÊN DỊCH MÃ NGUỒN (CODE COMPILATION)
- Lệnh chạy: `python -m compileall -q game backend database`
- Kết quả: **Hoàn tất không có lỗi cú pháp hoặc lỗi import**.

---

## 4. KIỂM TRA ĐÓNG GÓI WEBASSEMBLY (PYGBAG BUILD CHECK)
- Lệnh chạy: `python deployment/build_web.py`
- Kết quả: **Web build ready: game/build/web**. Đã đóng gói thành công 36 tệp nguồn (bao gồm toàn bộ package `game/rpg/` và `game/rpg/minigames/`) thành bản WebAssembly tĩnh chạy mượt mà trên trình duyệt.
