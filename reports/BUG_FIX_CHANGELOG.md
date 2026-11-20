# NHẬT KÝ KHẮC PHỤC LỖI KỸ THUẬT (BUG FIX CHANGELOG)
## DỰ ÁN CYBERGUARD: DIGITAL DEFENSE (BRANCH: `feature/rpg-2.0`)

**Ngày tổng kết:** 20/11/2026  
**Nhóm phụ trách:** Core Game & Backend Engineering Team  
**Mục tiêu:** Ghi nhận chi tiết nguyên nhân gốc rễ, giải pháp kỹ thuật và tệp tin thay đổi của tất cả các lỗi được phát hiện và giải quyết triệt để trong đợt kiểm thử toàn diện.

---

## 1. BẢNG TỔNG HỢP CÁC LỖI ĐÃ KHẮC PHỤC

| Mã Lỗi | Tên Sự Cố | Mức Độ | Trạng Thái | Tệp Liên Quan |
|:---:|:---|:---:|:---:|:---|
| **BUG-01** | Treo màn hình Loading vô hạn khi khởi động game | Critical | **ĐÃ XỬ LÝ** | `game/main.py`, `game/ui.py` |
| **BUG-02** | Không đăng nhập được tài khoản cũ hoặc không tạo được tài khoản mới | Critical | **ĐÃ XỬ LÝ** | `backend/app.py`, `backend/security.py`, `game/api.py` |
| **BUG-03** | Không vào được chế độ RPG 2D hoặc game bị treo sau khi chọn chế độ | Critical | **ĐÃ XỬ LÝ** | `game/main.py`, `game/rpg/scene.py` |
| **BUG-04** | Chữ bị tràn viền khung trong Quest UI và Evidence Cards | High | **ĐÃ XỬ LÝ** | `game/rpg/text_util.py`, `game/rpg/evidence.py`, `game/rpg/quest.py` |
| **BUG-05** | Không thể dán (Paste) clipboard hoặc xóa nhanh ký tự trong Input Field | Medium | **ĐÃ XỬ LÝ** | `game/ui.py` |
| **BUG-06** | Cửa chuyển phòng một chiều và kẹt tiến trình điều tra tại CD-01 | High | **ĐÃ XỬ LÝ** | `game/rpg/scene.py`, `game/rpg/world.py` |
| **BUG-07** | Không thể chuyển sang CD-02 và các chiến dịch kế tiếp (CD-03, 04, 05) | Critical | **ĐÃ XỬ LÝ** | `game/rpg/scene.py`, `game/main.py` |
| **BUG-08** | Người dùng biến mất khỏi Leaderboard khi số tài khoản trong DB tăng cao | High | **ĐÃ XỬ LÝ** | `backend/app.py`, `tests/test_api.py` |

---

## 2. CHI TIẾT NGUYÊN NHÂN VÀ GIẢI PHÁP KỸ THUẬT

### 2.1. BUG-01: Treo màn hình Loading vô hạn khi khởi động
- **Hiện tượng:** Ứng dụng khởi động và dừng mãi ở màn hình Loading quay tròn, không thể vào màn hình đăng nhập hoặc menu chính.
- **Nguyên nhân gốc rễ:** Thiếu máy trạng thái (Finite State Machine). Khi Backend API chưa phản hồi kịp thời hoặc token lưu trữ hết hạn, tiến trình rơi vào vòng lặp chờ vô hạn mà không có thời gian timeout hoặc cờ chuyển trạng thái.
- **Giải pháp:** Xây dựng **Startup State Machine** với 7 trạng thái rõ ràng (`CHECKING_HEALTH`, `VALIDATING_TOKEN`, `AUTHENTICATED`, `UNAUTHENTICATED`, `OFFLINE`, `ERROR`, `READY`). Bổ sung cơ chế timeout 5 giây và hiển thị nút *"Thử lại kết nối"* kèm thông báo trực quan.

### 2.2. BUG-02: Lỗi xác thực tài khoản (Đăng nhập & Đăng ký)
- **Hiện tượng:** Không thể đăng nhập bằng tài khoản hợp lệ có sẵn; không tạo được tài khoản mới; dữ liệu đăng nhập bằng mật danh (username) bị từ chối.
- **Nguyên nhân:**
  1. Thiếu cơ chế Dual-Identity ở endpoint đăng nhập: backend chỉ kiểm tra trường email mà không kiểm tra username.
  2. Sự không đồng nhất giữa định dạng trả về của endpoint đăng ký (trả về đối tượng `user` lồng bên trong) và cách đọc dữ liệu của client.
  3. Chuẩn hóa chuỗi (trimming, lowercase) chưa đồng bộ giữa client và backend.
- **Giải pháp:**
  - Viết lại hàm `login` trong `backend/app.py`: cho phép người dùng đăng nhập bằng cả Email hoặc Username.
  - Tự động chuẩn hóa `email.strip().lower()` và `display_name.strip()`.
  - Cập nhật `game/api.py` xử lý linh hoạt cấu trúc response của backend.

### 2.3. BUG-03: Lỗi không vào được RPG 2D hoặc game bị treo khi chọn chế độ
- **Hiện tượng:** Bấm vào nút chọn chế độ RPG 2D nhưng giao diện không phản hồi, hoặc game bị đứng hoàn toàn.
- **Nguyên nhân:** Vùng nhận diện click chuột (Hitbox) của nút RPG trong `ModeSelectionScene` bị tính sai tọa độ khi co giãn cửa sổ; việc khởi tạo `RPGScene` đồng bộ nạp nhiều tài nguyên cùng lúc làm nghẽn luồng chính trên WebAssembly.
- **Giải pháp:**
  - Chuẩn hóa tọa độ click chuột theo ma trận co giãn màn hình trong `game/ui.py`.
  - Chuyển việc khởi tạo và chuyển cảnh sang cơ chế bất đồng bộ có `await asyncio.sleep(0)`.
  - Bọc khối lệnh khởi tạo trong `try...except`, nếu xảy ra lỗi tài nguyên sẽ tự động fallback trở lại Menu chính một cách an toàn.

### 2.4. BUG-04: Lỗi chữ tràn viền trong Quest UI và Evidence Cards
- **Hiện tượng:** Văn bản mô tả nhiệm vụ và nội dung các bước bằng chứng (Evidence Steps) bị tràn ra ngoài đường viền khung màu xanh cyan, đè lên các nút bấm bên cạnh.
- **Nguyên nhân:** Các hàm vẽ text sử dụng hàm `font.render()` trên một dòng duy nhất mà không tính toán độ rộng tối đa của khung; thiếu thuật toán chia từ tự động xuống dòng (Word Wrap).
- **Giải pháp:**
  - Phát triển module `game/rpg/text_util.py` với hàm `wrap_text(text, font, max_width)`.
  - Áp dụng thuật toán bẻ dòng thông minh theo khoảng trắng, bảo toàn dấu câu và bảng mã Unicode tiếng Việt.
  - Tự động tính toán lại chiều cao khung thẻ bằng chứng và vùng cuộn (scroll area) theo số dòng thực tế.

### 2.5. BUG-05: Không thể dán (Paste) hoặc xóa nhanh trong ô nhập liệu
- **Hiện tượng:** Người dùng không thể dán mật khẩu dài từ clipboard (`Ctrl + V`), không chọn được tất cả (`Ctrl + A`), và phải bấm nhả phím `Backspace` từng lần một để xóa chữ.
- **Nguyên nhân:** Lớp `InputField` trong `game/ui.py` chỉ xử lý sự kiện `KEYDOWN` ký tự thông thường, chưa bắt tổ hợp phím bổ trợ (`KMOD_CTRL` / `KMOD_META`) và chưa kích hoạt chế độ lặp phím của Pygame.
- **Giải pháp:**
  - Thêm xử lý `pygame.scrap` / clipboard paste cho phím `K_v`.
  - Thêm xử lý bôi đen toàn bộ cho phím `K_a`.
  - Gọi lệnh `pygame.key.set_repeat(400, 40)` khi kích hoạt ô nhập liệu để người dùng có thể giữ phím xóa nhanh.

### 2.6. BUG-06: Cửa chuyển phòng một chiều và kẹt điều tra tại CD-01
- **Hiện tượng:** Người chơi đi từ văn phòng SOC vào phòng máy chủ qua cửa `door_to_server`, nhưng khi muốn quay lại thì không có sự kiện chuyển phòng tương ứng; không có nút mở bảng quyết định khi đã thu thập đủ bằng chứng.
- **Nguyên nhân:** Thiếu logic ánh xạ 2 chiều trong `RPGScene.handle_prop_interaction()`; thiếu nút bấm chuyên dụng trên HUD để mở quyết định.
- **Giải pháp:**
  - Thiết lập cơ chế cửa chuyển phòng hai chiều đối xứng: `door_to_server` $\leftrightarrow$ `door_to_office`, `door_to_corridor` $\leftrightarrow$ `door_to_office_2`.
  - Tự động đặt vị trí spawn của người chơi cách xa cửa 60px để không bị kẹt lặp lại.
  - Bổ sung nút bấm chân trang nổi bật `[⚖ RA QUYẾT ĐỊNH]` khi đã thu thập đủ 2 bằng chứng.
  - Thêm cơ chế khóa di chuyển nhân vật khi mở các modal giao diện.

### 2.7. BUG-07: Không thể mở khóa và chuyển tiếp sang CD-02 đến CD-05
- **Hiện tượng:** Sau khi hoàn thành CD-01, người chơi không thể chuyển sang chơi các chiến dịch tiếp theo, hoặc khi vào chiến dịch mới thì nội dung vẫn là kịch bản của CD-01.
- **Nguyên nhân:**
  1. Trong `game/rpg/scene.py`, các khối logic đối thoại NPC, vật thể điều tra và minigame chỉ được viết cứng (hardcode) cho CD-01 (`phishing`).
  2. Hàm `_on_rpg_return()` trong `game/main.py` không gọi API cập nhật trạng thái mở khóa và không tự động chuyển tiêu điểm sang chiến dịch vừa mở khóa.
- **Giải pháp:**
  - Viết toàn diện logic chuyên biệt cho cả 5 chiến dịch trong `game/rpg/scene.py`:
    - CD-01: Phishing (Email Inspector, Linh, Minh, Huy, Báo động).
    - CD-02: Account Takeover (URL Scanner, Dark Web warning, MFA fatigue).
    - CD-03: Impersonation (Vishing audio recording, Lịch công tác, Trang & Linh).
    - CD-04: Wi-Fi Rogue AP (Packet Analyzer, HTTP plaintext, Rogue BSSID, Huy).
    - CD-05: Ransomware LockBit (Malware Sandbox, `.pdf.exe`, Volume Shadow delete, Huy).
  - Cập nhật `_on_rpg_return()` trong `game/main.py` để tự động làm mới danh sách chiến dịch từ API và tự động chọn chiến dịch mới mở khóa.

### 2.8. BUG-08: Người dùng biến mất khỏi Leaderboard khi DB có nhiều tài khoản
- **Hiện tượng:** Khi số tài khoản trong cơ sở dữ liệu vượt quá 20 người, người chơi mới hoàn thành chiến dịch không thấy tên mình trên bảng xếp hạng, gây hoang mang rằng dữ liệu không được lưu.
- **Nguyên nhân:** Endpoint `GET /leaderboard` mặc định giới hạn `limit=20` theo thứ tự điểm giảm dần. Người dùng mới tạo có điểm số thấp hơn top 20 sẽ bị cắt khỏi danh sách trả về.
- **Giải pháp:**
  - Nâng cấp logic `leaderboard` tại `backend/app.py`: nếu người dùng đang đăng nhập đã hoàn thành ít nhất 1 chiến dịch nhưng không nằm trong Top 20, backend tự động tính toán thứ hạng thực tế (`higher_count + 1`) và đính kèm thông tin của chính người dùng đó vào cuối danh sách trả về.

---

## 3. KẾT LUẬN

Tất cả 8 lỗi nghiêm trọng đã được phân tích nguyên nhân kỹ thuật thấu đáo, khắc phục dứt điểm ở tầng mã nguồn gốc và được kiểm chứng qua 72 bài kiểm thử tự động, đảm bảo hệ thống đạt độ ổn định và tin cậy cao nhất.
