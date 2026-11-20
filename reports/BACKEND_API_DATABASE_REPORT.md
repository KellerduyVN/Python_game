# BÁO CÁO KỸ THUẬT BACKEND API VÀ CƠ SỞ DỮ LIỆU
## DỰ ÁN CYBERGUARD: DIGITAL DEFENSE (BRANCH: `feature/rpg-2.0`)

**Thời điểm kiểm tra:** 20/11/2026  
**Công nghệ:** FastAPI 0.115.6, Uvicorn 0.34.0, SQLAlchemy 2.0.36, Pydantic v2, PyJWT 2.10.1, Argon2-cffi 23.1.0, SQLite3 (WAL mode).  
**Dịch vụ:** `http://127.0.0.1:8001`  
**Database File:** `database/cyberguard.db`

---

## 1. KIẾN TRÚC BACKEND FASTAPI VÀ CẤU TRÚC CODEBASE

Backend của CyberGuard được thiết kế theo mô hình kiến trúc phân lớp sạch (Clean Layered Architecture):

```mermaid
flowchart TD
    Client["Client (Pygame Desktop / Pygbag WASM)"] -->|HTTP / JSON| API["FastAPI Gateway (backend/app.py)"]
    API --> Security["Security & Auth Layer (backend/security.py)"]
    API --> Validation["Pydantic Schemas (backend/schemas.py)"]
    API --> ORM["SQLAlchemy ORM (backend/models.py)"]
    ORM --> DB[("SQLite Database (database/cyberguard.db)")]
```

- **`backend/app.py`:** Bộ định tuyến (Router) và điều phối toàn bộ nghiệp vụ (Auth, Campaigns, Sessions, RPG Complete, Profile, Leaderboard, Admin).
- **`backend/security.py`:** Xử lý băm mật khẩu bằng Argon2, tạo và giải mã JWT token.
- **`backend/models.py`:** Định nghĩa 9 bảng SQLAlchemy ORM phản ánh thực thể miền nghiệp vụ.
- **`backend/schemas.py`:** Định nghĩa cấu trúc dữ liệu đầu vào/đầu ra, chuẩn hóa kiểu và tự động validate dữ liệu bằng Pydantic.
- **`backend/database.py`:** Quản lý kết nối cơ sở dữ liệu SQLite, thiết lập WAL mode, foreign keys và cơ chế session per-request (`get_db`).

---

## 2. DANH MỤC API ENDPOINTS VÀ ĐẶC TẢ KỸ THUẬT

### 2.1. Nhóm Xác Thực & Tài Khoản (Authentication)
| Method | Endpoint | Yêu Cầu Auth | Chức Năng & Đặc Tả |
|:---|:---|:---:|:---|
| `GET` | `/health` | Không | Trả về trạng thái hoạt động của API và phiên bản hệ thống (`{"status": "ok"}`). |
| `POST` | `/auth/register` | Không | Đăng ký người dùng mới. Validate định dạng Email, mật danh (2-64 ký tự), mật khẩu tối thiểu 8 ký tự. Mã hóa mật khẩu bằng Argon2. Trả về access token và thông tin người dùng. |
| `POST` | `/auth/login` | Không | Đăng nhập linh hoạt (Dual-Identity). Người dùng có thể điền địa chỉ Email hoặc Mật danh (Username). Trả về JWT Access Token (HS256, thời hạn 60 phút). |
| `GET` | `/users/me` hoặc `/auth/me` | Có (Bearer) | Trả về hồ sơ cơ bản của người dùng đang đăng nhập dựa trên token JWT. |

### 2.2. Nhóm Gameplay & Tiến Trình (Game Sessions & Progression)
| Method | Endpoint | Yêu Cầu Auth | Chức Năng & Đặc Tả |
|:---|:---|:---:|:---|
| `GET` | `/campaigns` | Có (Bearer) | Trả về danh sách 5 chiến dịch kèm trạng thái mở khóa (`unlocked`), trạng thái hoàn thành (`completed`) và điểm cao nhất (`best_score`) của riêng người dùng đó. |
| `POST` | `/sessions` | Có (Bearer) | Khởi tạo phiên chơi mô phỏng mới cho một chiến dịch. Kiểm tra quyền truy cập: nếu chiến dịch chưa được mở khóa sẽ trả về **HTTP 403 Forbidden**. |
| `GET` | `/sessions/{id}` | Có (Bearer) | Lấy chi tiết phiên chơi. Xác minh quyền sở hữu phiên: không cho phép xem phiên của người khác (HTTP 403). |
| `POST` | `/sessions/{id}/inspect/{clue_id}` | Có (Bearer) | Đánh dấu người chơi đã phân tích manh mối kỹ thuật. Thêm `clue_id` vào danh sách `inspected`. |
| `POST` | `/sessions/{id}/decision` | Có (Bearer) | Ra quyết định trong chế độ mô phỏng. Bắt buộc có header `Idempotency-Key` (8-128 ký tự) và đã kiểm tra ít nhất 2 manh mối. |
| `POST` | `/sessions/rpg/complete` | Có (Bearer) | Lưu trữ kết quả sau khi người chơi hoàn thành màn chơi trong **chế độ RPG 2D**. Tự động cập nhật `PlayerProgress`, ghi nhận `GameSession`, tạo bản ghi quyết định `PlayerDecision` và nhật ký điểm số `ScoreEvent`. |

### 2.3. Nhóm Hồ Sơ & Xếp Hạng (Profile & Leaderboard)
| Method | Endpoint | Yêu Cầu Auth | Chức Năng & Đặc Tả |
|:---|:---|:---:|:---|
| `GET` | `/profile` | Có (Bearer) | Trả về thông tin chi tiết: số chiến dịch đã hoàn thành, điểm kỷ lục, danh hiệu đạt được (Achievements), tiến độ chi tiết từng màn và gợi ý học tập cá nhân hóa dựa trên điểm số yếu nhất trong CIA Triad. |
| `GET` | `/leaderboard` | Có (Bearer) | Trả về bảng xếp hạng người chơi toàn hệ thống (mặc định lấy top 20, sắp xếp theo điểm cao nhất và số chiến dịch hoàn thành). **Đặc biệt:** Tự động tính toán và bổ sung thứ hạng của chính người dùng hiện tại nếu người dùng nằm ngoài top hiển thị. |

### 2.4. Nhóm Quản Trị Hệ Thống (Admin APIs)
- `GET /admin/users` & `PATCH /admin/users/{user_id}/active`: Quản lý danh sách tài khoản và kích hoạt/vô hiệu hóa người dùng.
- `GET /admin/campaigns` & `PATCH /admin/campaigns/{campaign_id}/active`: Bật/tắt trạng thái chiến dịch.
- `GET /admin/scenarios` & `PATCH /admin/scenarios/{scenario_id}/enabled`: Bật/tắt tình huống cụ thể.
- `GET /admin/analytics`: Báo cáo số liệu tổng quan (tổng người dùng, phiên hoàn thành, tỷ lệ ra quyết định chính xác).

---

## 3. CƠ SỞ DỮ LIỆU SQLITE: SCHEMA & TỐI ƯU HÓA ĐỒNG THỜI

### 3.1. Danh Sách 9 Bảng Dữ Liệu
1. **`users`:** Lưu thông tin tài khoản, `email`, `display_name`, `password_hash` (Argon2), `role` (`player`/`admin`), cờ `active`.
2. **`campaigns`:** Lưu định nghĩa chiến dịch (CD-01 đến CD-05), thứ tự `order_index`, metadata JSON.
3. **`scenarios`:** Lưu các phân cảnh tình huống, danh sách manh mối (`clues`) và các lựa chọn hành động (`actions`).
4. **`choices`:** Chi tiết các phương án lựa chọn và tác động điểm số.
5. **`scenario_transitions`:** Quy định điều kiện chuyển cảnh giữa các tình huống.
6. **`game_sessions`:** Nhật ký các phiên chơi mô phỏng và RPG, điểm số CIA, cờ sự kiện (`flags`), số lần sai lầm (`mistakes`), rủi ro (`risk`).
7. **`player_progress`:** Tiến độ của người chơi trên từng chiến dịch (`user_id`, `campaign_id`, `best_score`, `completed`).
8. **`player_decisions`:** Lưu trữ các quyết định đã đưa ra kèm `idempotency_key` để chống gửi trùng lặp.
9. **`score_events`:** Lưu lịch sử biến động điểm số theo từng danh mục (Confidentiality, Integrity, Availability, Hygiene).

### 3.2. Cấu Hình SQLite WAL Mode & Concurrency
Nhằm đảm bảo database hoạt động ổn định khi có nhiều request đồng thời mà không bị lỗi `database is locked`, file `backend/database.py` đã kích hoạt các PRAGMA tiêu chuẩn sản xuất:
```python
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.execute("PRAGMA busy_timeout=5000")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
```
- **WAL (Write-Ahead Logging):** Cho phép các tác vụ đọc (Read) và ghi (Write) diễn ra đồng thời mà không chặn lẫn nhau.
- **`busy_timeout=5000`:** Cho phép tiến trình chờ tối đa 5 giây khi có giao dịch khác đang khóa ghi, triệt tiêu lỗi tranh chấp tài nguyên.

---

## 4. TỐI ƯU HÓA THUẬT TOÁN LEADERBOARD

**Vấn đề phát hiện:** Ban đầu, API `GET /leaderboard` chỉ lấy `limit=20` người dùng điểm cao nhất. Khi hệ thống có trên 20 tài khoản trong cơ sở dữ liệu, một người chơi mới hoàn thành chiến dịch với số điểm trung bình sẽ không xuất hiện trong danh sách trả về, dẫn đến việc người chơi không biết mình đang đứng ở đâu và các bài test kiểm tra thứ hạng bị fail.

**Giải pháp đã triển khai:**
Cập nhật hàm `leaderboard` tại `backend/app.py`:
- Sau khi lấy danh sách Top $N$ theo tiêu chí điểm số, hệ thống kiểm tra xem người dùng đang đăng nhập (`user.id`) đã có trong danh sách hay chưa.
- Nếu người dùng chưa có trong danh sách nhưng đã hoàn thành ít nhất 1 chiến dịch, hệ thống sẽ thực hiện truy vấn đếm số lượng người chơi có điểm số cao hơn (`higher_count`), từ đó xác định chính xác thứ hạng tuyệt đối của người dùng (`user_rank = higher_count + 1`).
- Bổ sung bản ghi của chính người dùng vào kết quả trả về.

Kết quả kiểm thử cho thấy giải pháp này hoạt động chuẩn xác 100%, bảo toàn hiệu năng và nâng cao trải nghiệm người dùng.
