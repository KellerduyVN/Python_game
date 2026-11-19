# CYBERGUARD — Báo cáo triển khai

Cập nhật: 07-11-2026 (ICT). Trạng thái: **BLOCKED_BY_EXTERNAL_ACCESS**.

## Đã chuẩn bị

- `render.yaml` cho FastAPI, migration Alembic và biến môi trường production.
- PostgreSQL URL, CORS origins, HTTPS API URL và tài khoản quản trị khởi tạo là cấu hình bắt buộc; không có secret trong game client.
- Bản dựng tĩnh Pygbag tại `game/build/web/`; script xác thực HTTPS khi tạo bản phát hành.
- Script phát hành Pages và hướng dẫn xác minh health, auth, tiến độ, leaderboard.

## Chưa phát hành

Chưa có thông tin đăng nhập/quyền tài khoản Render hoặc Cloudflare, PostgreSQL production URL, hostname API hay Wrangler. Kiểm tra Sites hiện có không tìm thấy site trong tài khoản được kết nối. Không tạo dịch vụ cloud hoặc khoản phí; chưa có URL HTTPS công khai.

## Cần để tiếp tục

1. Quyền truy cập host backend và static hosting (Render/Cloudflare hoặc tương đương).
2. PostgreSQL production connection URL và origin/hostname dự kiến.
3. Email quản trị viên khởi tạo; mật khẩu được nhập qua secret store.

Sau khi có các đầu vào này, triển khai migration/API, build client với API HTTPS, phát hành các tệp tĩnh rồi chạy kiểm tra nhanh triển khai trên URL thật. Không xem bản dựng cục bộ là deployment.
