# CYBERGUARD — Nghiệm thu cuối
Cập nhật: 19-11-2026 (ICT). Kết luận: **NOT ACCEPTED — IN_PROGRESS (Mức độ hoàn thành: 90%)**.

Báo cáo toàn diện xem tại: [reports/PROJECT_REPORT.md](PROJECT_REPORT.md).

## Bằng chứng đã đạt

- Pygame CE, 12 scene, 5 campaign/35 tình huống phân nhánh và mô phỏng workstation tương tác.
- FastAPI, auth, Player/Admin RBAC, hỗ trợ PostgreSQL production, lưu tiến độ, leaderboard, analytics và kiểm soát điểm phía máy chủ.
- Bản dựng Pygbag và runtime WebAssembly trên Chromium đạt vùng hiển thị 1280×720, hiển thị thích ứng tỷ lệ 16:9; kiểm tra nhanh browser API đạt từ đăng ký đến quyết định.
- Bộ unit/integration/API: 14 passed; Python compile và Alembic check đạt.
- Hướng dẫn cài đặt/chạy và cấu hình deploy có trong README/docs.

## Tiêu chí bắt buộc còn thiếu

- Chưa triển khai backend hoặc database PostgreSQL production trên cloud công khai.
- Chưa có URL game/API HTTPS công khai truy cập được từ internet.
- Chưa xác minh auth, game sessions, progress, leaderboard và admin trên production thực tế ngoài internet.
- Theo quy định đề tài: *"Không chấp nhận prototype chỉ chạy localhost"*, vì vậy chưa thể nghiệm thu triển khai trực tuyến hoặc kết luận GAME_COMPLETE cho đến khi có URL public hoạt động.

Tiếp tục triển khai sau khi người dùng cung cấp tài khoản cloud hoặc thông số môi trường PostgreSQL/Hosting. Chỉ nghiệm thu khi deployment thật có URL truy cập được và kiểm tra xác nhận đầy đủ tính năng.
