# CYBERGUARD — Tình trạng triển khai
Cập nhật: 19-11-2026 (ICT). Trạng thái: **IN_PROGRESS (90% — Chờ triển khai Cloud công khai)**.

Báo cáo chi tiết toàn diện xem tại: [reports/PROJECT_REPORT.md](PROJECT_REPORT.md).

## Đã xây dựng hoàn chỉnh

- **Game Engine & UI/UX**: Pygame CE là game engine chính; 12 scene hoàn chỉnh (dựng hình, nhận đầu vào bàn phím/chuột, điều hướng). Giao diện thiết kế theo design system trung tâm điều hành, artwork hoàn chỉnh, font Be Vietnam Pro bản quyền OFL.
- **Kịch bản chiến dịch (Scenarios)**: 5 campaign với 35 tình huống có chứng cứ, lựa chọn, hậu quả, trạng thái kéo dài và nhánh kết thúc. Đã kiểm tra tính toàn vẹn của đồ thị (không có dead-end).
- **Mô phỏng máy trạm (Workstation Simulation)**: Mô phỏng NexaMail, trình duyệt, trò chuyện, trình quản lý tệp, trung tâm bảo mật SOC và cửa sổ thông báo hệ điều hành.
- **Backend API & Bảo mật**: FastAPI với đăng ký/đăng nhập Argon2/JWT, Player/Admin RBAC, xác thực quyền sở hữu phiên, chấm điểm phía máy chủ, tiến độ, leaderboard, achievements, analytics và API quản trị.
- **Cơ sở dữ liệu**: SQLite cho phát triển; PostgreSQL được cấu hình cho production. Có schema models, migration Alembic và bản thiết kế triển khai `render.yaml`.
- **WebAssembly Runtime**: Bản dựng WebAssembly Pygbag chạy thực tế trên Chromium: vùng hiển thị logic 1280×720, giữ tỷ lệ 16:9 khi đổi kích thước vùng nhìn. Trình duyệt dùng `platform.jsiter` để gọi `fetch` bất đồng bộ; đã kiểm tra đăng ký, tải campaign, mở phiên, điều tra chứng cứ và gửi quyết định.
- **Kiểm thử tự động**: 14/14 tests pytest đạt kết quả xuất sắc. Script Playwright cho browser smoke test và browser API smoke test.

## Còn thiếu để hoàn tất mục tiêu 100%

- Chưa có dịch vụ PostgreSQL production và host cloud (Render, Cloudflare Pages, Supabase, Fly.io).
- Chưa có URL HTTPS công khai trên internet.
- Đề tài yêu cầu tối thiểu: "sản phẩm web/app hoàn chỉnh — deployed online (có URL truy cập)... Không chấp nhận prototype chỉ chạy localhost". Do đó, việc triển khai lên URL công khai là bước bắt buộc cuối cùng để chuyển sang trạng thái **ACCEPTED / GAME_COMPLETE**.

Chi tiết kiểm thử nằm trong [TEST_REPORT.md](TEST_REPORT.md); trạng thái host nằm trong [DEPLOYMENT_REPORT.md](DEPLOYMENT_REPORT.md); kết luận nghiệm thu nằm trong [FINAL_ACCEPTANCE.md](FINAL_ACCEPTANCE.md).
