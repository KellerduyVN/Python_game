# Kiến trúc hệ thống

## Thời điểm chạy

Client Pygame CE dựng HUD chiến thuật ở độ phân giải 1280×720 và co giãn vào vùng hiển thị 16:9 có thể thay đổi kích thước. Bộ điều khiển scene quản lý màn hình chào, truy cập tài khoản, danh sách chiến dịch, hướng dẫn nhiệm vụ, điều tra hệ điều hành, quyết định, hậu quả, kết quả, hồ sơ/bảng xếp hạng, quản trị và cài đặt/hướng dẫn. Vùng nhận tiêu điểm bàn phím và vùng tương tác chuột dùng chung các điều khiển của scene.

Màn hình điều tra hệ điều hành gồm NexaMail, trình duyệt, trò chuyện, trình quản lý tệp, trung tâm bảo mật và cửa sổ thông báo. Chi tiết chứng cứ chỉ được tải khi người chơi kiểm tra. Backend ghi nhận ID chứng cứ và từ chối quyết định cho đến khi người chơi kiểm tra hai manh mối thuộc tình huống hiện tại.

Nguồn tình huống là `game/data/campaigns.json`, được tạo từ dữ liệu biên soạn tiếng Việt trong `game/scenario_authoring.py`. Năm chiến dịch có bảy nút mỗi chiến dịch: năm chặng chơi theo tuyến thông thường, một nhánh điều tra thay thế và hai kết thúc. Bộ kiểm tra đồ thị xác thực tham chiếu, khả năng đi tới, kết thúc và chuyển tiếp có điều kiện. Chặng 5 có thể chuyển sang kết thúc khác nếu cờ `exposed` được duy trì.

## API và ranh giới tin cậy

Game gửi danh tính người dùng, ID phiên, các ID chứng cứ đã kiểm tra và ID lựa chọn. Backend xác minh quyền sở hữu, vai trò đang hoạt động, tình huống hiện tại, chứng cứ khả dụng và khóa idempotency. Backend đọc tác động điểm và chuyển tiếp từ dữ liệu tình huống phía máy chủ; bỏ qua điểm do client gửi. Bốn chỉ số được giới hạn trong khoảng 0–100 và tính tổng theo công thức 0.30 bảo mật thông tin + 0.25 toàn vẹn + 0.20 tính sẵn sàng + 0.25 vệ sinh bảo mật.

Mật khẩu dùng Argon2 thông qua pwdlib. Access token là JWT có chữ ký và thời hạn ngắn. Vai trò được lưu trong bảng users; đăng ký công khai luôn tạo người chơi. Chỉ có thể khởi tạo quản trị viên qua các biến môi trường được khai báo rõ. Khi khởi động production, hệ thống yêu cầu khóa ký và danh sách origin được cho phép.

## Lưu trữ dữ liệu

Các model SQLAlchemy lưu người dùng, chiến dịch, tình huống, hành động, chuyển tiếp, phiên, quyết định, tiến độ và sự kiện điểm. Alembic quản lý thay đổi schema production. SQLite chỉ dùng cho phát triển cục bộ và kiểm thử tự động; URL production phải trỏ đến PostgreSQL. Dữ liệu chiến dịch được nạp theo cách idempotent và không đặt lại hồ sơ người chơi.

## Bản dựng cho trình duyệt

Pygbag chỉ đóng gói thư mục client Pygame. Các lệnh gọi mạng trên trình duyệt dùng JavaScript `fetch` qua runtime Pygbag; trên máy tính để bàn, ứng dụng dùng lớp bọc bất đồng bộ quanh yêu cầu HTTP. Client tĩnh chỉ chứa URL gốc API, không chứa mật khẩu cơ sở dữ liệu hay khóa service-role. Bộ dựng bản phát hành yêu cầu URL API HTTPS.
