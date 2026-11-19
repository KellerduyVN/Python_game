# Tài liệu tham chiếu API

Tài liệu OpenAPI tương tác được FastAPI cung cấp tại `/docs`. Mọi tuyến được bảo vệ đều dùng `Authorization: Bearer <access_token>`.

| Tuyến | Quyền truy cập | Chức năng |
|---|---|---|
| `GET /health` | công khai | Kiểm tra tình trạng dịch vụ |
| `POST /auth/register` | công khai | Tạo tài khoản người chơi; mật khẩu dài ít nhất 12 ký tự |
| `POST /auth/login` | công khai | Đổi thông tin đăng nhập lấy JWT có thời hạn ngắn |
| `GET /users/me` | đã xác thực | Lấy tài khoản hiện tại và vai trò |
| `GET /campaigns` | đã xác thực | Lấy chiến dịch, trạng thái mở khóa và tiến độ cá nhân |
| `POST /sessions` | người chơi | Bắt đầu hoặc tiếp tục phiên chiến dịch |
| `GET /sessions/{id}` | chủ sở hữu | Đọc tình huống hiện tại, điểm và ID chứng cứ đã kiểm tra |
| `POST /sessions/{id}/inspect/{clue_id}` | chủ sở hữu | Hiện và lưu một chứng cứ của tình huống |
| `POST /sessions/{id}/decision` | chủ sở hữu | Áp dụng lựa chọn do máy chủ xác định; cần `Idempotency-Key` |
| `GET /profile` | đã xác thực | Lấy tiến độ, thành tựu và gợi ý học tập |
| `GET /leaderboard` | đã xác thực | Lấy điểm chiến dịch hoàn tất cao nhất, xử lý đồng điểm theo thứ tự xác định |
| `GET /admin/analytics` | quản trị viên | Lấy số liệu hoàn tất, điểm, rủi ro, lỗi, chiến dịch và học tập |
| `GET/PATCH /admin/users/...` | quản trị viên | Liệt kê người dùng và đổi trạng thái hoạt động của tài khoản |
| `GET/PATCH /admin/campaigns/...` | quản trị viên | Liệt kê chiến dịch và đổi trạng thái phát hành |
| `GET/PATCH /admin/scenarios/...` | quản trị viên | Liệt kê tình huống và đổi trạng thái bật |

Dữ liệu JSON của quyết định chỉ chấp nhận `choice_id`. Backend không tin điểm, hậu quả, chuyển tiếp hoặc độ thay đổi điểm do client gửi lên. Dùng lại khóa idempotency cho cùng người dùng, phiên và lựa chọn sẽ trả về phản hồi đã lưu; dùng khóa đó cho hành động khác sẽ trả HTTP 409. ID phiên chỉ thuộc phạm vi chủ sở hữu; phiên không tồn tại hoặc không thuộc người dùng trả HTTP 404.

Cấu hình production: `DATABASE_URL` (PostgreSQL), `SECRET_KEY`, `ALLOWED_ORIGINS`, `TOKEN_TTL_MINUTES` tùy chọn và các giá trị khởi tạo quản trị viên dùng một lần tùy chọn. Không đặt các secret này trong `game/config.json` hoặc gói WebAssembly.
