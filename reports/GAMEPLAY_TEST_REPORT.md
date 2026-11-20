# CYBERGUARD — BÁO CÁO KIỂM TRA VÀ CHẨN ĐOÁN GAMEPLAY

**Ngày kiểm tra:** 20-11-2026 (ICT)
**Phạm vi:** Chế độ RPG 2D, luồng nhiệm vụ CD-01 đến CD-05, tương tác NPC/đạo cụ, mini-game và test gameplay liên quan.
**Kết luận:** Lỗi không mở CD-02 sau khi hoàn tất CD-01 đã được xác định và sửa: callback RPG đọc sai tên thuộc tính bằng chứng nên không gửi kết quả lên API. Các lỗi gameplay khác của CD-02 đến CD-05 được ghi bên dưới vẫn chưa được sửa.

## Tóm tắt cho người chơi

```text
CD-01  Lỗi lưu kết quả sau khi hoàn tất đã sửa; cần chơi lại để ghi nhận tiến độ.
CD-02  Nói chuyện với Linh xong, kiểm tra SOC nhưng mục tiêu không tiến.
CD-03  Gặp Trang nhưng không có hội thoại; nhiệm vụ không bắt đầu được.
CD-04  Nói chuyện với Huy là vào quyết định ngay; Packet Analyzer không mở.
CD-05  Nói chuyện với Huy là vào quyết định ngay; Malware Sandbox không mở.
```

## Lỗi mở khóa CD-02 sau khi hoàn tất CD-01 — ĐÃ SỬA

Callback kết thúc RPG trong `game/main.py` lấy danh sách manh mối từ `evidence_board.collected_clues`, nhưng `EvidenceBoard` lưu chúng trong `evidence_items`. Thuộc tính sai làm phát sinh `AttributeError` trước khi gọi `POST /sessions/rpg/complete`; vì vậy backend không tạo tiến độ hoàn tất và API `/campaigns` tiếp tục trả CD-02 là đang khóa.

Đã đổi callback sang đọc `evidence_items.keys()`. Test hồi quy hoàn tất nhiệm vụ xác nhận callback gửi kết quả, gửi đúng ID manh mối, rồi tải lại danh sách chiến dịch. Vì lượt chơi CD-01 trước đó không được lưu, người chơi cần hoàn thành CD-01 thêm một lần sau khi dùng bản sửa để mở CD-02. Nếu đang chơi bản web đã build, cần build và xuất bản lại để nhận mã sửa.

## Các phát hiện đã tái hiện (còn tồn tại)

| Mức độ | Chiến dịch / vấn đề | Bằng chứng quan sát được | Ảnh hưởng |
|---|---|---|---|
| **Nghiêm trọng** | **CD-03 — Trang không có luồng hội thoại** | Gọi tương tác NPC Trang không bật `dialogue`; chỉ số nhiệm vụ vẫn ở `0`. `handle_npc_interaction()` có nhánh cho Linh, Minh, Huy nhưng không có nhánh cho Trang. | Người chơi không thể thực hiện mục tiêu đầu tiên theo cách game hướng dẫn; chiến dịch có thể bị kẹt ngay đầu. |
| **Cao** | **CD-02 — mục tiêu SOC không được đánh dấu hoàn thành** | Sau hội thoại Linh, mục tiêu chuyển sang `soc_terminal`. Tương tác SOC mở `UrlScanner`, nhưng chỉ số mục tiêu vẫn ở `1`. Callback bằng chứng chỉ chuyển mục tiêu khi chỉ số là `3`. | Nhật ký nhiệm vụ không khớp việc người chơi vừa làm; không thể theo đúng chuỗi mục tiêu dự định. |
| **Cao** | **CD-04 — bỏ qua điều tra gói tin** | Hoàn tất hội thoại Huy làm `decision_mode=True`, trong khi `packet_analyzer.is_open=False` và mục tiêu vẫn `0`. Không tìm thấy điểm gọi `.open()` cho Packet Analyzer trong scene gameplay. | Người chơi có thể chọn phương án mà chưa phân tích gói tin; mục tiêu mini-game không thể thực hiện. |
| **Cao** | **CD-05 — bỏ qua phân tích mã độc** | Hoàn tất hội thoại Huy cũng mở quyết định ngay; `malware_sandbox.is_open=False`, mục tiêu còn `0`. Tương tác tủ `rack_1` không mở Sandbox; không tìm thấy điểm gọi `.open()` trong scene gameplay. | Người chơi không thể làm mục tiêu phân tích/cách ly tệp như mô tả, và vẫn có thể kết thúc nhiệm vụ sớm. |
| **Cao** | **Quyết định không được khóa theo tiến độ điều tra** | `_on_huy_talked()` luôn đặt `decision_mode=True`. Trong CD-01, phím `D` còn mở quyết định khi đã có 2 bằng chứng, không phụ thuộc mục tiêu đã hoàn tất hay chưa. | Có thể bỏ qua mục tiêu, phá nhịp kể chuyện và nhận kết quả mà chưa theo quy trình đào tạo. |
| **Trung bình** | **Nội dung Huy bị dùng chung sai chiến dịch** | Hội thoại và bằng chứng của Huy luôn nói về IP `194.26.29.11`, OTP và phishing, kể cả khi chơi Wi-Fi hoặc ransomware. | Câu chuyện, manh mối và mục tiêu chiến dịch mâu thuẫn nhau. |

## Cách kiểm tra và kết quả

Đã chạy toàn bộ test, gồm test hồi quy mới cho callback lưu kết quả RPG:

```text
.\.venv\Scripts\python.exe -m pytest -q
62 passed in 5.91s
```

Test hồi quy mới xác nhận callback gọi API lưu kết quả, gửi đúng ID manh mối và tải lại chiến dịch. Những lỗi gameplay còn tồn tại bên trên chưa được test hiện tại phát hiện vì:

- `tests/test_rpg_campaigns.py` khởi tạo từng chiến dịch rồi gọi thẳng `make_decision(0)`, không đi qua mục tiêu, NPC hay mini-game.
- `tests/test_rpg_slice.py` kiểm tra hành trình CD-01; chưa có test đi hết luồng thật cho CD-02, CD-03, CD-04 và CD-05.
- Test mini-game chủ yếu gọi trực tiếp `open()`/`extract_clue()`; chưa xác nhận người chơi mở được chúng từ đạo cụ trong thế giới game.

Các tái hiện cục bộ cho kết quả:

```text
CD02: sau tương tác SOC, mục tiêu vẫn 1; URL scanner mở.
CD03: Trang không mở hội thoại; mục tiêu vẫn 0.
CD04: sau hội thoại Huy, quyết định mở; Packet Analyzer đóng; mục tiêu vẫn 0.
CD05: sau hội thoại Huy, quyết định mở; Sandbox đóng; mục tiêu vẫn 0.
```

## Nguyên nhân kỹ thuật chính

1. Lỗi mở khóa CD-02 là sai tên thuộc tính trong callback lưu kết quả RPG: `collected_clues` không tồn tại; cấu trúc thực tế là `evidence_items`.
2. Logic hội thoại, bằng chứng và tiến độ trong `game/rpg/scene.py` đang gắn với kịch bản CD-01: xử lý riêng Linh/Minh/Huy; callback bằng chứng kiểm tra chỉ số cố định `3`; Huy luôn cấp log phishing và mở quyết định.
3. Các cấu hình nhiệm vụ CD-02 đến CD-05 có mục tiêu riêng, nhưng `handle_prop_interaction()` chỉ xử lý bàn Minh, hai cửa và SOC terminal. Không có liên kết đạo cụ tới Packet Analyzer hoặc Malware Sandbox.
4. Bộ test “cả 5 chiến dịch” hiện chỉ chứng minh từng scene có thể khởi tạo và tính một kết quả khi gọi trực tiếp; nó chưa chứng minh người chơi có thể hoàn thành từng chiến dịch qua thao tác bình thường.

## Mã nguồn liên quan

- Khai báo các nhiệm vụ CD-02 đến CD-05: [game/rpg/scene.py](/C:/Project/Python_game/game/rpg/scene.py:127)
- Xử lý thu thập bằng chứng và tiến mục tiêu: [game/rpg/scene.py](/C:/Project/Python_game/game/rpg/scene.py:213)
- Hội thoại NPC: [game/rpg/scene.py](/C:/Project/Python_game/game/rpg/scene.py:247)
- Hội thoại Huy và mở quyết định: [game/rpg/scene.py](/C:/Project/Python_game/game/rpg/scene.py:326)
- Tương tác đạo cụ: [game/rpg/scene.py](/C:/Project/Python_game/game/rpg/scene.py:386)
- Test khởi tạo chiến dịch chưa đi qua gameplay: [tests/test_rpg_campaigns.py](/C:/Project/Python_game/tests/test_rpg_campaigns.py:21)
- Test hành trình hiện chỉ bao phủ CD-01: [tests/test_rpg_slice.py](/C:/Project/Python_game/tests/test_rpg_slice.py:53)

## Kết luận

Lỗi khiến CD-01 không lưu kết quả và không mở khóa CD-02 đã được sửa, có test hồi quy và toàn bộ 62 test hiện chạy qua trong môi trường `.venv`. Người chơi cần hoàn thành lại CD-01 để ghi nhận tiến độ. Các phát hiện còn tồn tại ở CD-02 đến CD-05 vẫn cần được khắc phục riêng trước khi nghiệm thu toàn bộ gameplay RPG.
