# CYBERGUARD — BÁO CÁO KIỂM THỬ KỸ THUẬT (TECHNICAL TEST REPORT)
**Cập nhật:** 20-11-2026 (ICT)  
**Nhánh:** `feature/rpg-2.0`  
**Môi trường:** Python 3.12, Pygame CE 2.5.2, FastAPI, SQLite (Dev), Alembic

---

## 1. KẾT QUẢ KIỂM THỬ TỰ ĐỘNG (AUTOMATED TEST SUITE)
- Lệnh chạy: `pytest -q`
- Kết quả: **14 passed** trong 2.26s

| Tệp kiểm thử | Số test | Trạng thái | Nội dung kiểm thử |
|---|:---:|:---:|---|
| `tests/test_api.py` | 4 | **PASS** | Đăng ký tài khoản, JWT token, RBAC, phân quyền admin, session ownership, phân nhánh kịch bản mở khóa chiến dịch tiếp theo, tính idempotency của quyết định. |
| `tests/test_api_client.py` | 2 | **PASS** | Xử lý phản hồi JSON mảng, bắt lỗi API trả về dữ liệu không hợp lệ. |
| `tests/test_game_ui.py` | 4 | **PASS** | Cờ hiển thị màn hình (Desktop resizable vs Web fixed), render font tiếng Việt có dấu, xử lý click form đăng nhập, render và tương tác trên toàn bộ 12 màn hình giao diện. |
| `tests/test_scenario_data.py` | 4 | **PASS** | Kiểm tra đồ thị kịch bản 5 chiến dịch, kiểm tra không có dead-end, công thức điểm CIA theo trọng số, yêu cầu điều tra tối thiểu 2 bằng chứng. |

---

## 2. KIỂM TRA LƯỢC ĐỒ CSDL (DATABASE SCHEMA CHECK)
- Lệnh chạy: `alembic check`
- Kết quả: **No new upgrade operations detected**. Toàn bộ schema hiện tại đã được đồng bộ chính xác với migration `916ac672b92c_initial_schema.py`.

---

## 3. KIỂM TRA BIÊN DỊCH MÃ NGUỒN (CODE COMPILATION)
- Lệnh chạy: `python -m compileall -q game backend database`
- Kết quả: **Hoàn tất không có lỗi cú pháp hoặc lỗi import**.

---

## 4. TIÊU CHÍ KỸ THUẬT GIAI ĐOẠN TIẾP THEO
- Bất kỳ module RPG mới nào được thêm vào phải có unit tests riêng.
- Toàn bộ 14 test baseline không được phép bị gãy hoặc sửa đổi trái phép.
