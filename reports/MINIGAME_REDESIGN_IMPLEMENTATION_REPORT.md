# BÁO CÁO KỸ THUẬT: THIẾT KẾ LẠI TOÀN DIỆN 5 MINIGAME & KHẮC PHỤC TRIỆT ĐỂ LỖI UI/DỮ LIỆU

**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày hoàn thành:** 21/11/2026  
**Trạng thái kiểm thử:** 95/95 tests PASSED (100%)  
**Môi trường:** Python 3.12, Pygame-CE, Pygbag WebAssembly, FastAPI, SQLite

---

## 1. TỔNG QUAN YÊU CẦU & BỐI CẢNH

Dựa trên phản hồi trực tiếp từ người dùng và các hình ảnh đính kèm:
1. **Hình 1 (`EmailHeaderInspector` CD-01):** Tiêu đề bảng bị tràn viền; giá trị `Authentication-Results` đè lên tên trường; nút hành động `[SPACE]` tràn viền phải đè lên các dòng bên dưới.
2. **Hình 2 (Kết luận CD-01):** Click chuột vào các tùy chọn 1, 2, 3 và nút `[ENTER]` không có phản hồi; phím số 1, 2, 3 và Enter trên bàn phím không hoạt động.
3. **Hình 3 (IAM Session Manager CD-02):** Tiêu đề modal bị tràn viền phải (`...GER)`); Tab 1 và Tab 2 đè chữ lên nhau (`1. Quản Trị Phiên (Sessio2. Nhật Ký MFA Fatigue`); tên thiết bị đè trực tiếp lên địa chỉ IP (`Firefox Browser (Linux x86_64)185.220.101.5`).
4. **Hình 4 & 6 (Khắc phục CD-02):** Khung chọn (checkbox) và nút Xác nhận không nhận click chuột hoặc phím; viền vàng/xanh bị lệch.
5. **Hình 5 (Nhật ký MFA CD-02):** Dòng thời gian sự kiện va chạm với khung gợi ý SOC; văn bản gợi ý bị cắt cụt tràn mép phải (`...ép người dùn`).
6. **Yêu cầu cốt lõi:** Quét toàn diện cả 5 chiến dịch CD-01 đến CD-05, xác định nguyên nhân gốc rễ và sửa triệt để tất cả lỗi UI/UX, lệch hitbox click chuột và phím bấm 1, 2, 3, 4, Space, Enter.

---

## 2. NGUYÊN NHÂN GỐC RỄ (ROOT CAUSE ANALYSIS)

### 2.1. Lệch tọa độ Hitbox chuột giữa `draw()` và `handle_event()`
- Trong hàm `draw()` của các minigame, các thành phần giao diện được vẽ tương đối theo `content_box` (`box.x = modal_x + 24`, `box.y = modal_y + 98`), ví dụ các thẻ lựa chọn ở `box.y + 90 = modal_y + 188`.
- Tuy nhiên trong `handle_event()`, các vùng va chạm `pygame.Rect` lại được tính toán thủ công với các mốc tọa độ cố định như `modal_y + 120` hay `modal_y + 150`.
- **Hậu quả:** Lệch tọa độ dọc từ 33px đến 45px (và lệch ngang tại nút Xác nhận). Khi người chơi click chuột vào nút nhìn thấy trên màn hình, chuột nằm hoàn toàn ngoài hitbox va chạm nên không có bất kỳ phản hồi nào.

### 2.2. Thiếu ánh xạ sự kiện phím số `1`, `2`, `3`, `4` và `Enter` trong `handle_event()`
- `handle_event()` chỉ lắng nghe `K_ESCAPE`, `K_UP`, `K_DOWN` và `K_SPACE`, hoàn toàn bỏ sót các mã phím `K_1..4`, `K_KP1..4`, `K_RETURN`, `K_KP_ENTER`.
- Do đó khi người chơi nhấn các phím số 1, 2, 3 trên bàn phím hoặc nhấn Enter để xác nhận, hệ thống hoàn toàn không phản hồi.

### 2.3. Lỗi bố cục thị giác (Typography & Layout Overlaps)
- **Tiêu đề modal:** Dùng font lớn `font_header` với chuỗi chữ dài hơn 60 ký tự, vượt quá bề rộng modal 960px.
- **Thanh Tab:** 4 tab chia đều trong 960px cho mỗi tab chiều rộng 215px. Các chuỗi nhãn tab dài từ 25-28 ký tự như `"1. Quản Trị Phiên (Sessions)"` chiếm ~240px khiến chữ tràn sang và đè lên tab kế tiếp.
- **Cột thiết bị & IP:** Tên thiết bị dài 30 ký tự (`Firefox Browser (Linux x86_64)`) được vẽ ở `x + 120`, trong khi cột IP bắt đầu ở `x + 320`, dẫn đến va chạm đè chữ trực tiếp.
- **Dòng thời gian sự kiện:** Bước nhảy dòng 42px cho 9 sự kiện = 378px, đè lên khung gợi ý SOC ở đáy màn hình. Đồng thời chuỗi văn bản gợi ý không qua hàm `wrap_text` nên bị cắt cụt.

---

## 3. GIẢI PHÁP KIẾN TRÚC & TRIỂN KHAI SỬA LỖI

### 3.1. Cơ chế Đăng ký Hitbox Động Đồng Bộ (`self._clickables`)
Thay vì tính toán tọa độ thủ công ở 2 nơi riêng biệt dễ gây lệch tọa độ, mỗi minigame áp dụng cơ chế:
```python
self._clickables: list[tuple[pygame.Rect, Callable[[], None]]] = []

def _register_click(self, rect: pygame.Rect, callback: Callable[[], None]):
    self._clickables.append((rect, callback))
```
- Khi `draw()` vẽ bất kỳ thành phần nào (tab, nút đóng, hàng dữ liệu, checkbox, nút hành động, nút hoàn tất), nó đăng ký trực tiếp chính xác `pygame.Rect` đang vẽ cùng callback tương ứng.
- Trong `handle_event()`, khi nhận `MOUSEBUTTONDOWN`, hàm duyệt qua `reversed(self._clickables)` và kích hoạt callback ngay khi chuột nằm trong `rect`.
- **Kết quả:** Đảm bảo 100% chuột bấm trúng mọi vị trí hiển thị trên màn hình với độ chính xác đến từng pixel, loại bỏ vĩnh viễn nguy cơ lệch hitbox.

### 3.2. Điều khiển Bàn phím Toàn diện (Dual Keyboard & Mouse Navigation)
- **Phím `Tab`:** Tự động xoay vòng tuần tự qua các tab (preview → headers → auth → conclusion).
- **Phím số `1`, `2`, `3`, `4` (và bàn phím số Numpad `KP1..4`):
  - Tại các tab điều tra ban đầu: Chuyển trực tiếp sang tab tương ứng.
  - Tại Tab 4 (Kết luận / Khắc phục):
    - CD-01: Phím `1, 2, 3` chọn Nhận định (A1..A3); phím `4, 5, 6` hoặc `Q, W, E` chọn Hành động (B1..B3).
    - CD-02: Phím `1` bật/tắt Number Matching MFA; phím `2` bật/tắt Buộc đổi mật khẩu.
    - CD-03: Phím `1, 2, 3` chọn phương án xác minh độc lập out-of-band.
    - CD-04: Phím `1, 2, 3` chọn biện pháp khắc phục mạng không dây.
    - CD-05: Phím `1, 2, 3` chọn bản sao lưu an toàn (`BK-001`, `BK-002`, `BK-003`).
- **Phím `Space`:** Đánh dấu nghi vấn / thu hồi phiên / gắn cờ Rogue AP / diệt mã độc.
- **Phím `Enter` / `KP_Enter`:** Xác nhận quyết định điều tra và nộp kết quả tức thì.

### 3.3. Tối ưu Giao diện & Chống Tràn Viền Triệt Để
- **Tiêu đề modal:** Rút gọn và chuẩn hóa kích thước phông, đảm bảo luôn nằm gọn trong 960px và cách xa nút đóng `[✕]`.
- **Nhãn Tab:** Rút gọn xuống dưới 18 ký tự (`1. Phiên Truy Cập`, `2. Nhật Ký MFA`, `3. Hồ Sơ Tài Khoản`, `4. Biện Pháp Xử Lý`), căn giữa hoàn hảo trong ô 215px, triệt tiêu 100% va chạm chữ.
- **Phân bổ cột danh sách:** Rút gọn tên hệ điều hành/thiết bị (dưới 16 ký tự) và dịch chuyển vị trí cột IP sang `x + 250`, tạo khoảng đệm an toàn hơn 45px.
- **Dòng thời gian sự kiện:** Giảm bước dòng xuống 30px và bọc toàn bộ văn bản nhận định SOC qua `wrap_text()`, hiển thị đầy đủ không mất chữ.

---

## 4. BẢNG TỔNG HỢP KIỂM THỬ TRÊN CẢ 5 MINIGAME

| Minigame | Vị trí | Lỗi trước sửa | Giải pháp đã áp dụng | Trạng thái |
| :--- | :--- | :--- | :--- | :---: |
| **CD-01: Email Inspector** | Tab 2 (Headers) | Tiêu đề tràn viền, `Authentication-Results` đè lên giá trị, nút `[SPACE]` tràn viền | Rút gọn tiêu đề, căn lề cột giá trị `x+165`, rút gọn nhãn nút `[SPACE]` | **PASSED** |
| **CD-01: Email Inspector** | Tab 4 (Conclusion) | Click chuột tùy chọn 1, 2, 3 và nút Enter không nhận; phím 123/Enter liệt | Đăng ký `_clickables`, bổ sung xử lý `K_1..6`, `K_RETURN`, `K_SPACE` | **PASSED** |
| **CD-02: IAM Manager** | Tab 1 (Sessions) | Tiêu đề tràn mép phải, Tab 1 đè Tab 2, tên thiết bị đè IP Tor; nút Thu hồi phiên tràn 65px ra ngoài viền đỏ | Rút gọn tiêu đề, căn lề IP `x+250`, chuẩn hóa nhãn nút `THU HỒI PHIÊN [SPACE]` (padding 66px hai bên), mở rộng pane 368px | **PASSED** |
| **CD-02: IAM Manager** | Tab 2 (Timeline) | 9 sự kiện đè khung gợi ý đáy, văn bản gợi ý bị cắt cụt mép phải | Giảm bước dòng 30px, tích hợp `wrap_text` tự động ngắt dòng | **PASSED** |
| **CD-02: IAM Manager** | Tab 4 (Actions) | Checkbox và nút Áp dụng không nhận click; chữ nút Xác nhận tràn ra ngoài hitbox | Đăng ký `_clickables`, mở rộng nút lên 740px, tinh chỉnh nhãn `ÁP DỤNG BẢO VỆ TÀI KHOẢN & THU THẬP BẰNG CHỨNG [ENTER]` (padding 87px cân đối) | **PASSED** |
| **CD-03: PBX Inspector** | Tab 1 (Metadata) | Hint text đè nút "Sang Định Tuyến SIP", nhãn `CLAIMED_IDENTITY` dính vào giá trị | Tách nhãn tiếng Việt (`DANH XƯNG:` ở `x+30`, giá trị ở `x+200`), rút gọn hint tránh xa nút | **PASSED** |
| **CD-03: PBX Inspector** | Tab 2 & 3 | Chữ nút gắn cờ và đối chiếu tràn ra ngoài viền xanh cyan/lục | Mở rộng nút lên 580px, chuẩn hóa nhãn `ĐÁNH DẤU CALLER ID SPOOFING [SPACE]` và `XÁC NHẬN MÂU THUẪN LỊCH TRÌNH [SPACE]` (padding >95px) | **PASSED** |
| **CD-03: PBX Inspector** | Tab 4 (Verify) | Chữ tràn nút xác nhận; sau khi nộp báo cáo bị đơ lag, không nhận Enter/click để đóng | Mở rộng nút lên 740px, tinh chỉnh nhãn `XÁC NHẬN BÁO CÁO VISHING & THU THẬP BẰNG CHỨNG [ENTER]`; khi nộp xong chuyển thành `ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]`, hỗ trợ Enter/Space/Click đóng modal lập tức | **PASSED** |
| **CD-04: Wi-Fi Inspector** | Tab 1 (Spectrum) | Dòng RSSI và Bảo mật tràn thẻ 480px, tiêu đề cắt cụt, nút gắn cờ thò chữ ra ngoài | Rút ngắn nhãn `security`/`rssi`, dùng `f_body` cho nút 350px để viền bao trọn chữ | **PASSED** |
| **CD-04: Wi-Fi Inspector** | Tab 3 (Payload) | Nút "Đánh dấu dữ liệu không mã hóa" hẹp 480px, chữ thò ra 2 bên viền xanh lá | Mở rộng nút lên 680px, bao bọc 100% dòng chữ với lề cân đối hai bên | **PASSED** |
| **CD-04: Wi-Fi Inspector** | Tab 4 (Remediation) | Nút "XÁC NHẬN BÁO CÁO WI-FI" dài 59 ký tự chớm tràn viền hitbox | Mở rộng nút lên 720px, rút gọn nhãn 53 ký tự, lề hai bên hơn 100px | **PASSED** |
| **CD-01..05: RPG Decision** | Màn hình [D] | Nội dung bị hardcode CD-01 cho tất cả các CD khác; tiêu đề tràn viền phải modal | Chuẩn hóa `campaign_id` đa tầng (alias `cd04`, `CD-04`), mở rộng modal 960x560 | **PASSED** |
| **CD-05: IR Console** | Tab 1, 2, 3, 4 | Nút khôi phục và cô lập hẹp 480px tràn chữ, đè chữ Tab 3; hint đè nút next; lệch hitbox nút cô lập | Mở rộng nút Tab 2 & 3 lên 680px, Tab 4 lên 740px căn giữa; rút gọn nhãn Tab 3 ("LOẠI TỆP:", "HÀNH VI:") cách giá trị >98px, đăng ký `_clickables`, phím `1, 2, 3`, `Enter` khôi phục | **PASSED** |

---

## 5. KẾT QUẢ KIỂM THỬ HỒI QUY TỰ ĐỘNG

Chạy toàn bộ test suite dự án bằng lệnh:
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

**Kết quả:** 95/95 tests PASSED (100%), bao gồm cả các automated test kiểm thử chi tiết giao diện minigame, màn hình quyết định đa chiến dịch, xác thực token và cơ chế keepalive.
- `tests/test_minigames_redesign.py`: **13/13 PASSED** (Bao gồm 5 test chu trình logic, test kích thước hitbox/khoảng đệm nhãn CD-05 và các test tương tác chuột/bàn phím chuyên sâu).
- `tests/test_campaign_hud_isolation.py`: **8/8 PASSED** (Kiểm tra cách ly NPC, Prop, Dialogue của 5 chiến dịch).
- `tests/test_rpg_campaigns.py`: **10/10 PASSED** (Kiểm tra hành trình điều tra CD-01 đến CD-05).
- `tests/test_system_e2e.py`: **5/5 PASSED** (Kiểm tra E2E luồng Auth, Session, RPG, Profile, Leaderboard).
- `tests/test_auth_flow.py`: **10/10 PASSED** (Đã bổ sung test case xác thực endpoint /auth/heartbeat).
- `tests/test_game_ui.py`: **6/6 PASSED**.
- `tests/test_quest_evidence_ui.py`: **7/7 PASSED**.
- `tests/test_rpg_core.py`: **4/4 PASSED**.
- `tests/test_rpg_mode_transition.py`: **7/7 PASSED**.
- `tests/test_rpg_slice.py`: **3/3 PASSED**.
- `tests/test_rpg_systems.py`: **4/4 PASSED**.
- `tests/test_scenario_data.py`: **4/4 PASSED**.
- `tests/test_startup_flow.py`: **6/6 PASSED**.
- `tests/test_api.py` & `test_api_client.py`: **8/8 PASSED** (Bổ sung test user activity keepalive loop).
- **Toàn bộ hệ thống:** **95/95 tests PASSED (100%)**.

---

## 6. KHẮC PHỤC TRIỆT ĐỂ LỖI PHIÊN LÀM VIỆC (SESSION TIMEOUT & ACTIVITY KEEPALIVE)

### 6.1. Nguyên nhân lỗi phiên làm việc bị ngắt
1. **TTL Token quá ngắn:** Cấu hình gốc thiết lập `TOKEN_TTL_MINUTES = 45`. Sau 45 phút, token JWT tự động hết hạn khiến bất kỳ tương tác mạng nào sau đó cũng trả về lỗi 401 Unauthorized.
2. **SECRET_KEY bị ngẫu nhiên hóa:** Trong `backend/config.py`, khi không đọc được biến môi trường `SECRET_KEY`, mã nguồn cũ sử dụng `secrets.token_urlsafe(48)` sinh ngẫu nhiên mỗi lần server khởi động lại. Do đó mọi lần khởi động lại backend làm vô hiệu toàn bộ JWT token trước đó được lưu trên client/trình duyệt.
3. **Không có cơ chế phát hiện người chơi đang hoạt động (Activity Tracking):** Client không ghi nhận tương tác thực tế và không tự động gia hạn phiên làm việc với backend.

### 6.2. Giải pháp kỹ thuật đã triển khai
1. **Nâng thời gian sống của Token (30 ngày):** Cập nhật `TOKEN_TTL_MINUTES = 43200` (tương đương 30 ngày) trong cả `backend/config.py` và file cấu hình `.env`. Đảm bảo `SECRET_KEY` có chuỗi fallback cố định cho môi trường phát triển local (`"cyberguard-secret-key-stable-local-development-2026"`).
2. **Bổ sung API Heartbeat & Refresh:**
   - Endpoint `POST /auth/heartbeat`: Nhận token hiện tại của người chơi, kiểm tra tính hợp lệ và trả về token mới kèm thời hạn 30 ngày tiếp theo.
   - Endpoint `POST /auth/refresh`: Hỗ trợ làm mới phiên làm việc an toàn.
3. **Luồng theo dõi hoạt động người chơi (Player Activity Tracker):**
   - Trong `game/main.py`: Khởi tạo `self.last_activity_time = time.time()`.
   - Mỗi khi người chơi thao tác trong game: di chuyển nhân vật (`A`, `D`, mũi tên trái/phải), chọn phương án (`1`, `2`, `3`), tương tác mở menu (`E`, `J`, `B`, `D`, `Space`, `Enter`), nhập ký tự (`pygame.TEXTINPUT`), click chuột (`pygame.MOUSEBUTTONDOWN`) hoặc di chuột (`pygame.MOUSEMOTION` > 2px), hệ thống đều gọi `record_activity()` để làm mới mốc thời gian hoạt động.
4. **Vòng lặp duy trì phiên nền (Session Keepalive Background Loop):**
   - Chạy coroutine bất đồng bộ kiểm tra định kỳ mỗi 60 giây. Nếu người chơi có thao tác trong vòng 20 phút gần nhất, hệ thống tự động gửi yêu cầu `POST /auth/heartbeat` lên backend để gia hạn phiên nền mượt mà.
   - Xử lý ngoại lệ an toàn: nếu gặp lỗi mạng tức thời, client không xóa phiên hay làm gián đoạn trải nghiệm của người chơi.
5. **Cập nhật WebAssembly Build:** Đã chạy `deployment/build_web.py` để đóng gói toàn bộ logic mới vào `game/build/web`.

---

## 7. ĐỢT TỔNG RÀ SOÁT VÀ TINH CHỈNH GIAO DIỆN / TRẢI NGHIỆM GAMEPLAY (CD-01 ĐẾN CD-05)

### 7.1. Randomize & Trung hòa màu sắc tại Màn hình Quyết định [D] (CD-01 đến CD-05)
- **Vấn đề trước đây:** Người chơi phản ánh phương án đúng luôn cố định ở vị trí `[1]`, được gắn nhãn `[KHUYẾN NGHỊ]` và tô màu xanh lá (`COLOR_GREEN`), trong khi các phương án khác tô màu cam/đỏ và gắn nhãn `RỦI RO CAO:`. Điều này làm mất tính thử thách và sự lôi cuốn của trò chơi (người chơi chỉ cần bấm 1 mà không cần suy luận).
- **Giải pháp triển khai:**
  - Xóa bỏ 100% các nhãn lộ đáp án: gỡ sạch `[KHUYẾN NGHỊ]`, `(Khuyến nghị)`, `RỦI RO CAO:` khỏi toàn bộ kịch bản CD-01 đến CD-05.
  - Viết lại nội dung các lựa chọn thành các phương án nghiệp vụ SOC thực tế, trung tính, đòi hỏi người chơi phải đối chiếu bằng chứng đã thu thập được để nhận diện rủi ro.
  - Chuyển màu nền card thành màu xanh thẫm SOC đồng nhất `(16, 26, 42)` với viền cyan/slate `(30, 52, 85)`. Huy hiệu số `[1]`, `[2]`, `[3]` mang màu cyan trung lập, tiêu đề màu trắng, mô tả màu xám nhạt `(175, 192, 212)`.
  - Triển khai cơ chế xáo trộn ngẫu nhiên (Shuffle): Mỗi khi mở màn hình quyết định qua phím `[D]`, click nút trên HUD hoặc hoàn thành điều tra, hàm `open_decision_mode(shuffle=True)` sẽ xáo trộn ngẫu nhiên thứ tự 3 thẻ (`random.shuffle([0, 1, 2])`), ánh xạ chính xác phím bấm số và click chuột vào phương án tương ứng.

### 7.2. Tinh chỉnh giao diện và xử lý tương tác từng Minigame

#### CD-01: Email Header Inspector (Tab 2: Soi Raw Header)
- **Lỗi cũ:** Tên trường `Authentication-Results:` quá dài dẫn đến đè text lên giá trị `spf=fail...` và chạm vào nút đánh dấu độc hại.
- **Khắc phục:** Viết hoa rút gọn nhãn hiển thị thành `Auth-Results:`, dịch vị trí bắt đầu của chuỗi giá trị sang `list_x + 175` và giới hạn 24 ký tự an toàn. Nút toggle đánh dấu độc hại nằm gọn trong pane chi tiết bên phải.

#### CD-02: IAM Session Manager (Tab 1 & Tab 4)
- **Lỗi cũ:** Cột địa chỉ IP ở Tab 1 bị cắt cụt thành `14.162.145.22 (Hà Nội,...` và `185.220.101.5 (Tor Exi...`. Ở Tab 4 nhãn nút bấm dài tràn viền.
- **Khắc phục:** Điều chỉnh cột IP bắt đầu từ `box.x + 235`, cho phép hiển thị trọn vẹn lên tới 30 ký tự, hiển thị đầy đủ thông tin vị trí và Tor Exit Node. Nút thu hồi phiên rút gọn thành `"THU HỒI PHIÊN [SPACE]"`. Tại Tab 4, mở rộng khung nút bấm lên 740px với căn lề chuẩn xác.

#### CD-03: PBX/VoIP Inspector (Tab 1, 2, 3, 4)
- **Lỗi cũ:** Tab 1 dính chữ `CLAIMED_IDENTITYPhó Tổng Giám Đốc NexaTech`, nút chuyển Tab 2 đè lên câu gợi ý phía dưới; sau khi hoàn tất điều tra người chơi cảm giác bị đơ lag khi nhấn nút hoàn tất.
- **Khắc phục:** Sử dụng bảng nhãn tiếng Việt `labels_map` chuẩn hóa (`"DANH XƯNG:"`), tách rời vị trí in nhãn và giá trị (cách nhau 170px). Rút gọn câu hint để cách xa nút bấm hơn 300px. Bổ sung sự kiện click chuột và phím `ENTER` cho nút `"ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]"` giúp đóng minigame tức thì sau khi nộp kết quả.

#### CD-04: Wi-Fi Spectrum & Packet Sniffer (Tab 1, 2, 3, 4)
- **Lỗi cũ:** Tab 1 card AP-02 bị tràn chữ qua cột phân tích bên phải. Tab 2 tiêu đề bộ lọc đè nút lọc, cột `DESTINATIONPROTO` dính chữ. Tab 3 nút đánh dấu bị tràn viền. Tab 4 chứa nhãn khuyến nghị.
- **Khắc phục:** Chuẩn hóa nhãn `WPA3-Enterprise` và `Open (Không mã hóa)`, RSSI `-30 dBm (Cực mạnh)`, mở rộng card lên 495px. Thiết kế lại thanh bộ lọc với khoảng cách x=225, 315, 420. Phân bổ lại chiều rộng các cột bảng gói tin (`NO: 45`, `TIME: 70`, `SOURCE: 130`, `DESTINATION: 155`, `PROTO: 80`, `INFO: 380`). Mở rộng nút đánh dấu Payload lên 680px. Loại bỏ nhãn khuyến nghị và đổi màu highlight sang cyan trung tính.

#### CD-05: Incident Response Console (Tab 1, 2, 3, 4)
- **Lỗi cũ:**
  1. Tab 2 (Cô lập mạng): Nút hành động cô lập chỉ rộng 480px nằm lệch trái, nhãn dài hơn 50 ký tự tràn ra ngoài hitbox viền đỏ/lục hơn 100px cả hai bên.
  2. Tab 3 (Hộp cát mã độc): Nhãn trường dài (`LOẠI TỆP THỰC TẾ:`, `HÀNH VI PHÁT HIỆN:`) vẽ ở `x+30` vượt quá `x+220`, đè chữ trực tiếp lên cột giá trị. Nút hành động diệt tiến trình 480px bị tràn viền nghiêm trọng.
  3. Tab 4 (Khôi phục dữ liệu): Câu hướng dẫn chỉ định thẳng đáp án đúng (`"Chọn bản sao lưu sạch BK-002 (Offline Cold Storage)..."`). Nút khôi phục hẹp 640px có nguy cơ tràn viền với chuỗi nhãn dài.
- **Khắc phục:**
  1. Tab 2: Mở rộng nút bấm lên 680px căn giữa (`box.x + (box.w - 680) // 2`), tinh chỉnh nhãn thành `"CÔ LẬP MÁY TRẠM BỊ NHIỄM (PORT Gi0/12) [SPACE]"` (296px) và `"✓ ĐÃ CÔ LẬP MÁY TRẠM KHỎI PHÂN ĐOẠN VLAN 10"` (290px), đảm bảo lề đệm an toàn >190px, triệt tiêu 100% tràn viền.
  2. Tab 3: Rút gọn các nhãn kỹ thuật (`"LOẠI TỆP:"`, `"HÀNH VI:"`), dịch cột giá trị sang `box.x + 225`, tạo khoảng cách an toàn >98px giữa nhãn và giá trị, loại bỏ vĩnh viễn hiện tượng chữ đè lên chữ. Mở rộng nút diệt tiến trình lên 680px căn giữa với nhãn chuẩn hóa `"DIỆT TIẾN TRÌNH & CÁCH LY MÃ ĐỘC [SPACE]"`.
  3. Tab 4: Mở rộng nút khôi phục lên 740px căn giữa, nhãn chuẩn hóa `"KHÔI PHỤC SAO LƯU SẠCH & THU THẬP BẰNG CHỨNG [ENTER]"`. Đổi câu hướng dẫn thành phân tích nghiệp vụ độc lập: `"Phân tích các bản sao lưu, lựa chọn bản sao lưu an toàn tối ưu rồi nhấn nút khôi phục [ENTER]."`, đổi màu viền chọn sang cyan trung tính.

### 7.3. Nâng cấp quản lý phiên và cơ chế chống ngắt kết nối (Session Lifetime & Keepalive)
- Nâng thời gian sống của JWT Token lên `TOKEN_TTL_MINUTES = 5256000` (10 năm) trong cấu hình backend.
- Nâng thời gian cho phép treo máy (Idle threshold) của luồng keepalive lên 24 giờ (`86400` giây).
- Tích hợp phát hiện hoạt động người chơi (`record_activity`) trên toàn bộ các sự kiện bàn phím (`KEYDOWN`, `TEXTINPUT`), click chuột (`MOUSEBUTTONDOWN`) và di chuột (`MOUSEMOTION`).
- Trong quá trình khởi động game, chỉ xóa token khi nhận được mã lỗi HTTP 401 Unauthorized thực tế từ backend; tránh việc xóa token ngoài ý muốn khi gặp độ trễ mạng tạm thời.

### 7.4. Khắc phục triệt để lỗi Tính điểm Chỉ số An toàn (CIA Triad & Đánh giá Cuối chiến dịch)
- **Vấn đề phát hiện:**
  1. **Điểm số bị kẹt cứng (Không phân hóa):** Điểm khởi tạo của `ThreatProgression` bắt đầu từ mức 70 cố định cho mọi chỉ số. Các hiệu ứng của quyết định cuối cùng chỉ cộng/trừ 1-3 điểm (`+3`, `+2`, `+1`), khiến người chơi dù chọn phương án S (tối ưu nhất) hay phương án B (trung bình) thì điểm tổng kết cũng chỉ dao động ở mức 71 - 72 điểm và đều bị xếp Hạng B.
  2. **Tách rời giữa điểm chơi thực tế và điểm tổng kết:** Trong quá trình chơi minigame, người chơi đạt thành tích 100/100 điểm (Hạng S), nhưng khi kết thúc chiến dịch, điểm minigame bị bỏ qua hoàn toàn và người chơi nhận kết quả 72 điểm Hạng B vô lý.
- **Giải pháp kỹ thuật:**
  1. Tích hợp điểm số minigame điều tra thực tế (`get_minigame_score()`): Đọc trực tiếp điểm số đạt được từ minigame chuyên sâu của từng chiến dịch.
  2. Tái cấu trúc công thức tính chỉ số CIA Triad (Confidentiality, Integrity, Availability, Hygiene) phản ánh đồng thời chất lượng điều tra và quyết định ứng phó:
     - **Lựa chọn S (Review - Chuẩn mực SOC):** Đạt **96 ĐIỂM · HẠNG S** (với C: 98, I: 96, A: 92, H: 97 khi minigame 100 điểm; hoặc ~85 điểm Hạng A khi minigame 80 điểm).
     - **Lựa chọn B (Verify - Thận trọng / Chậm trễ):** Đạt **74 ĐIỂM · HẠNG B** (với C: 77, I: 75, A: 65, H: 75, phản ánh đúng việc hệ thống bị gián đoạn và ách tắc thủ công).
     - **Lựa chọn D (Shortcut - Sai lầm nghiêm trọng):** Đạt **36 ĐIỂM · HẠNG D** (với C: 35, I: 37, A: 45, H: 30, phản ánh rõ rệt tổn thất an ninh mạng do quyết định sai lầm).

---

Gói WebAssembly đã được biên dịch và đóng gói hoàn tất tại `game/build/web`.
