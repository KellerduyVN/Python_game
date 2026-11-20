# BÁO CÁO KỸ THUẬT: THIẾT KẾ KẾ HOẠCH DI CHUYỂN DỮ LIỆU SANG POSTGRESQL
## Chuyển Đổi SQLite Sang Supabase Free PostgreSQL An Toàn, Bảo Toàn 100% Dữ Liệu

**Mã tài liệu:** `DEPLOY-PLAN-02`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày lập kế hoạch:** 21/11/2026  
**Cơ sở dữ liệu nguồn:** SQLite (`database/cyberguard.db` - 5.637 bản ghi)  
**Cơ sở dữ liệu đích:** Supabase Free (PostgreSQL 15+)  
**Công cụ thực thi:** `scripts/migrate_sqlite_to_postgres.py`  

---

## 1. MỤC TIÊU & NGUYÊN TẮC BẤT DI BẤT DỊCH

1. **Bảo tồn toàn vẹn dữ liệu người chơi:** Giữ nguyên 100% tài khoản (670 người chơi), 426 tiến trình chiến dịch, 733 quyết định sự cố và 2.932 sự kiện điểm số. Tuyệt đối không reset hay làm mất dữ liệu cũ.
2. **Kiến trúc phân tầng giữ nguyên:** FastAPI tiếp tục đảm nhận 100% logic nghiệp vụ an ninh mạng, xác thực JWT và tính điểm. Không chuyển logic sang Supabase Edge Functions.
3. **Bảo mật thông tin xác thực:** Tuyệt đối không đưa chuỗi kết nối PostgreSQL (`DATABASE_URL`) hoặc Supabase Service Role Key vào mã nguồn frontend hay commit lên Git.
4. **Tính bất biến của dữ liệu nguồn:** Giữ nguyên tệp SQLite gốc `database/cyberguard.db` và luôn tự động tạo bản sao lưu đóng dấu thời gian `database/backups/cyberguard_pre_migration_{timestamp}.db` trước khi thực thi.

---

## 2. PHÂN TÍCH TƯƠNG THÍCH KỸ THUẬT (MIGRATION ANALYSIS)

### 2.1. Phân giải Chuỗi kết nối (Database URL Parsing)
- **Vấn đề:** Supabase cung cấp URL dạng `postgres://...` hoặc `postgresql://...`. Trong SQLAlchemy 2.0+ với driver psycopg v3, chuỗi kết nối bắt buộc phải có tiền tố `postgresql+psycopg://`.
- **Giải pháp:** Hàm chuẩn hóa trong `backend/config.py` và `scripts/migrate_sqlite_to_postgres.py` tự động chuyển đổi:
  ```python
  if target_url.startswith("postgres://"):
      target_url = target_url.replace("postgres://", "postgresql+psycopg://", 1)
  elif target_url.startswith("postgresql://") and not target_url.startswith("postgresql+"):
      target_url = target_url.replace("postgresql://", "postgresql+psycopg://", 1)
  ```

### 2.2. Tương thích Kiểu Dữ Liệu (Data Types)
| Bảng / Cột | Kiểu trong SQLite | Kiểu trong PostgreSQL | Cơ chế chuyển đổi & Đảm bảo toàn vẹn |
| :--- | :--- | :--- | :--- |
| `id` (PK toàn bộ các bảng) | `VARCHAR(36)` / `VARCHAR(64)` | `VARCHAR(36)` / `VARCHAR(64)` | Giữ nguyên UUID v4 và mã định danh nghiệp vụ. Không sử dụng autoincrement sequence. |
| `created_at`, `updated_at` | `TEXT` (ISO 8601 UTC) | `TIMESTAMP WITH TIME ZONE` | Hàm `parse_datetime()` chuẩn hóa chuỗi ISO thành `datetime` object có timezone UTC, bảo đảm không lệch múi giờ. |
| `body`, `scores`, `flags`, `result` | `TEXT` (JSON string) | `JSON` / `JSONB` | Hàm `parse_json()` phân tích chuỗi JSON thành Python dict/list trước khi insert, cho phép PostgreSQL lưu dạng JSON nhị phân native. |
| `active`, `enabled`, `completed` | `INTEGER` (0 / 1) | `BOOLEAN` (false / true) | Ép kiểu `bool(val)` trước khi insert vào bảng. |

### 2.3. Ràng buộc Khóa Ngoại (Foreign Keys) & Thứ tự Nạp (Topological Order)
PostgreSQL kiểm tra khóa ngoại nghiêm ngặt ngay tại thời điểm thực thi câu lệnh. Do đó, việc chuyển dữ liệu bắt buộc phải tuân thủ thứ tự topo không chu trình:
1. `campaigns` (Gốc chiến dịch)
2. `scenarios` (Phụ thuộc `campaigns.id`)
3. `choices` (Phụ thuộc `scenarios.id`)
4. `scenario_transitions` (Phụ thuộc `scenarios.id`, `choices.id`)
5. `users` (Gốc người dùng)
6. `player_progress` (Phụ thuộc `users.id`, `campaigns.id`)
7. `game_sessions` (Phụ thuộc `users.id`, `campaigns.id`, `scenarios.id`)
8. `player_decisions` (Phụ thuộc `game_sessions.id`, `users.id`, `choices.id`)
9. `score_events` (Phụ thuộc `users.id`, `game_sessions.id`, `campaigns.id`)
10. `alembic_version` (Bảng siêu dữ liệu phiên bản migration)

### 2.4. Ràng buộc Duy nhất & Chống Trùng lặp (Idempotency & Race Conditions)
- `uq_progress_user_campaign` trên `(user_id, campaign_id)`: Đảm bảo mỗi người chơi chỉ có một tiến trình ghi nhận cho từng chiến dịch.
- `uq_decision_user_idempotency` trên `(user_id, idempotency_key)`: Chống duplicate decision khi client bị delay mạng hoặc click đúp.
- Kịch bản `migrate_sqlite_to_postgres.py` kiểm tra khóa chính trước khi nạp (`WHERE id = pk_val`), bảo đảm có thể chạy lại nhiều lần (idempotent) mà không gây lỗi khóa ngoại hay duplicate key.

### 2.5. Giới hạn Kết nối & Quản trị Pool (Connection Pooling)
- **Supabase Free Tier:** Cung cấp tối đa 15-20 kết nối trực tiếp (Direct Connection trên cổng 5432) hoặc 200 kết nối qua Supavisor/PgBouncer (Transaction Pooler trên cổng 6543).
- **Cấu hình SQLAlchemy Engine tối ưu:**
  ```python
  engine = create_engine(
      DATABASE_URL,
      pool_size=5,
      max_overflow=2,
      pool_timeout=30,
      pool_recycle=1800,
      pool_pre_ping=True,
      connect_args={"sslmode": "require"}
  )
  ```
  - `pool_size=5, max_overflow=2`: Giữ số kết nối đồng thời từ Render Free luôn dưới 7 kết nối, hoàn toàn không bao giờ làm tràn quota của Supabase Free.
  - `pool_pre_ping=True`: Tự động kiểm tra và kết nối lại nếu kết nối cũ bị timeout do backend cold start hoặc Supabase tái khởi động.

---

## 3. QUY TRÌNH MIGRATION CÓ THỂ KIỂM CHỨNG (11 BƯỚC)

```mermaid
flowchart TD
    A["1. Sao lưu SQLite (cyberguard_pre_migration.db)"] --> B["2. Kiểm tra số lượng bản ghi nguồn (5.637 rows)"]
    B --> C["3. Kết nối Supabase PostgreSQL (SSL Mode Require)"]
    C --> D["4. Đồng bộ Schema (Base.metadata.create_all)"]
    D --> E["5. Chuyển đổi dữ liệu theo thứ tự Topo (9 bảng)"]
    E --> F["6. Cập nhật bảng alembic_version (916ac672b92c)"]
    F --> G["7. Kiểm tra đối chiếu số lượng bản ghi (Row Count Audit)"]
    G --> H["8. Kiểm tra ràng buộc khóa ngoại & dữ liệu mẫu"]
    H --> I["9. Chạy 95/95 Automated Pytest Suite"]
    I --> J["10. Thử nghiệm kịch bản Rollback về SQLite"]
    J --> K["11. Bàn giao cấu hình Production an toàn"]
```

### Các bước thực hiện chi tiết:
1. **Bước 1 (Backup):** Chạy `scripts/migrate_sqlite_to_postgres.py --dry-run` để tạo bản sao lưu tại `database/backups/cyberguard_pre_migration_{timestamp}.db`.
2. **Bước 2 (Audit Nguồn):** Đo đếm 5.637 bản ghi trên 9 bảng nguồn.
3. **Bước 3 (Thiết lập Biến môi trường):** Lấy chuỗi kết nối Transaction Pooler từ Dashboard Supabase (Cổng 6543), thiết lập biến `TARGET_DATABASE_URL`.
4. **Bước 4 (Khởi tạo Schema):** Kịch bản áp dụng `Base.metadata.create_all(bind=target_engine)` để tạo đầy đủ 9 bảng, các khóa ngoại và chỉ mục index.
5. **Bước 5 (Nạp Dữ liệu):** Kịch bản duyệt qua từng bảng, chuẩn hóa timestamp/JSON/boolean và insert hàng loạt.
6. **Bước 6 (Bảo lưu Version):** Nạp bản ghi `916ac672b92c` vào bảng `alembic_version` trên PostgreSQL để bảo đảm tính nhất quán cho các đợt cập nhật tương lai.
7. **Bước 7 (Đối chiếu Số lượng):** Đối chiếu so sánh số lượng hàng trên cả 9 bảng. Tỷ lệ khớp phải đạt **100% MATCH [PASS]**.
8. **Bước 8 (Kiểm tra Dữ liệu Người dùng Thật):** Truy vấn kiểm tra ngẫu nhiên các tài khoản thực tế (`Keller`, `Test User`,...) để đảm bảo mật khẩu hash Argon2id và tiến trình chiến dịch được bảo toàn nguyên vẹn.
9. **Bước 9 (Chạy Test Suite):** Khởi chạy bộ test hồi quy của dự án (`pytest tests/`) để xác nhận toàn bộ logic xác thực, tính điểm và chuyển cảnh hoạt động mượt mà.
10. **Bước 10 (Kế hoạch Rollback):** Nếu Supabase gặp sự cố, chỉ cần cấu hình lại `DATABASE_URL=sqlite:///database/cyberguard.db` trên Render, hệ thống sẽ tự động chuyển về cơ sở dữ liệu SQLite trong vòng 10 giây mà không cần sửa đổi mã nguồn.
11. **Bước 11 (Xác nhận):** Đóng gói báo cáo kiểm tra kết quả nộp vào `reports/deployment/`.

---

## 4. KẾT LUẬN

Kế hoạch di chuyển dữ liệu được thiết kế hoàn toàn tự động, có tính năng rollback tức thì và bảo đảm an toàn tuyệt đối cho 5.637 bản ghi của người chơi cũ.
