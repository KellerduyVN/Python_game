# CYBERGUARD — Báo cáo kiểm thử

Cập nhật: 07-11-2026 (ICT).

## Kết quả đạt

- `python -m pytest -q`: **14 passed** — đồ thị tình huống, tính điểm, dựng scene Pygame, xác thực/RBAC/quyền sở hữu API, lưu trữ, tính idempotency và luồng game.
- `python -m compileall -q game backend database`: hoàn tất không lỗi.
- `alembic check`: không phát hiện thay đổi schema chưa có migration.
- `python deployment/build_web.py`: tạo `game/build/web/index.html` và archive WebAssembly.
- Chromium `deployment/browser_smoke.py`: canvas 1280×720, click làm đổi scene, hiển thị thích ứng tỷ lệ 16:9 tại vùng nhìn 1280×720 và 960×540, không có lỗi JavaScript trên trang.
- Chromium `deployment/browser_api_smoke.py` với API cục bộ: đăng ký **201**, danh sách campaign **200**, tạo game session **201**, kiểm tra chứng cứ **200**, quyết định được máy chủ chấm **200**; không có ngoại lệ runtime Python hoặc lỗi trang. Script chỉ chạy với localhost và tạo dữ liệu kiểm thử trong SQLite phát triển.
- API cục bộ `/health`: HTTP 200; yêu cầu CORS preflight cục bộ trả HTTP 200.

## Giới hạn kiểm thử

- Chưa chạy trên PostgreSQL production, kiểm thử tải đồng thời, nhiều trình duyệt/hệ điều hành hoặc URL công khai.
- Kiểm tra nhanh trên trình duyệt không thay thế kiểm thử người dùng đầy đủ; luồng thiết yếu đến bước quyết định trong WebAssembly đã được tự động hóa.
