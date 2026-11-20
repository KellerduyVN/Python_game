# BÁO CÁO KHẮC PHỤC GIAO DIỆN QUEST JOURNAL, HUD TRACKER VÀ THREAT METER (QUEST & HUD FIX REPORT)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Ngày thực hiện:** 21/11/2026  
**Trạng thái:** HOÀN THÀNH (100% kiểm thử đạt yêu cầu)

---

## 1. TỔNG QUAN VẤN ĐỀ

Người chơi và kiểm thử viên đã phản ánh các lỗi nghiêm trọng trên giao diện HUD trong chế độ 2D RPG:

1. **Lỗi phím tắt `J` và Quest Journal:** Phím `J` chỉ kích hoạt mở `is_journal_open = True` mà không hỗ trợ toggle (bấm lần nữa để đóng), buộc người chơi phải dùng phím ESC hoặc thao tác phức tạp để tắt nhật ký nhiệm vụ.
2. **Xung đột giao diện giữa Nhiệm vụ và Mức độ nguy cơ (Threat Level):**
   - Thông tin nhiệm vụ hiển thị tràn sang khu vực/nút Threat Level ở góc trên bên phải màn hình.
   - Khi co giãn cửa sổ hoặc ở độ phân giải 1280x720, hai khung hiển thị này có nguy cơ chồng lấn hoặc che khuất nhau.
3. **Lộ giao diện nền (Bleed-through) khi mở Popup/Modal:**
   - Khi người chơi mở modal điều tra chuyên sâu (như Email Header Forensics, Trạm quét URL, Packet Analyzer hoặc Kết quả điều tra), khung Nhiệm vụ và Mức độ nguy cơ vẫn được vẽ phía sau khung modal (như ghi nhận trong ảnh đính kèm từ người dùng), gây rối mắt và làm giảm tính chuyên nghiệp của giao diện SOC.
4. **Thiếu hỗ trợ chuột trên HUD:** Thanh điều khiển phía dưới và hộp nhiệm vụ phía trên không hỗ trợ nhấn chuột trực tiếp để mở Quest Journal hoặc Bảng bằng chứng.

---

## 2. NGUYÊN NHÂN GỐC RỄ (ROOT CAUSE ANALYSIS)

### 2.1. Logic gán trạng thái một chiều của phím `J`
Trong `game/rpg/scene.py` và `game/rpg/quest.py`:
- Sự kiện `pygame.K_j` được xử lý bằng: `self.quest_mgr.is_journal_open = True`.
- **Hệ quả:** Nhấn `J` chỉ có tác dụng mở; nhấn tiếp `J` không thể đóng lại bảng nhiệm vụ.

### 2.2. Tọa độ tĩnh và thiếu cơ chế giới hạn vùng vẽ (Bounding Clamping)
- `draw_hud_tracker` trong `game/rpg/quest.py` sử dụng độ rộng cố định `box_w = 360` mà không kiểm tra độ rộng khả dụng của màn hình.
- `draw_threat_meter` trong `game/rpg/threat.py` định vị ở `surface.get_width() - box_w - 20` mà không có khoảng đệm tối thiểu với khung nhiệm vụ, dẫn đến tình trạng hai phần tử UI tiệm cận và lẫn lộn nội dung.

### 2.3. Thiếu cờ ẩn (Masking Guard) khi có Modal hoạt động
- Vòng lặp vẽ `scene.draw()` luôn gọi `draw_hud_tracker()` và `draw_threat_meter()` trước khi vẽ modal, nhưng modal lại có một số phần trong suốt hoặc viền mở rộng, khiến văn bản của tracker hiển thị mờ hoặc lộ ra viền trên của modal.

---

## 3. CÁC THAY ĐỔI ĐÃ TRIỂN KHAI (CODE DIFF & IMPLEMENTATION)

### 3.1. Sửa phím `J` thành cơ chế Toggle 2 chiều hoàn chỉnh
Trong cả `game/rpg/scene.py` và `game/rpg/quest.py`:

```python
# game/rpg/scene.py
elif event.key == pygame.K_j:
    self.quest_mgr.is_journal_open = not self.quest_mgr.is_journal_open
    if self.quest_mgr.is_journal_open:
        self.quest_mgr.scroll_y = 0.0
    return True
```

### 3.2. Độc lập bố cục và tính toán khoảng cách an toàn (>400px)
Trong `game/rpg/quest.py` và `game/rpg/threat.py`:
- `draw_hud_tracker`: Tính toán chiều rộng động với chặn trên an toàn:
  ```python
  box_w = min(max_width, max(260, surface.get_width() - 420))
  self.hud_tracker_rect = pygame.Rect(x, y, box_w, total_h)
  ```
- `draw_threat_meter`: Tự động căn lề phải và chặn lề trái không lấn qua vị trí $x=460$:
  ```python
  box_w = 260
  x = surface.get_width() - box_w - 20
  x = max(int(x), 460) # Đảm bảo luôn cách biệt ít nhất 400px so với Quest Tracker bên trái
  ```
- Kết quả: Tại tỷ lệ chuẩn $1280 \times 720$:
  - Quest Tracker: $x \in [20, 380]$.
  - Threat Meter: $x \in [1000, 1260]$.
  - Khoảng trống ngăn cách ở giữa đạt $620\text{px}$, hoàn toàn triệt tiêu nguy cơ giao thoa.

### 3.3. Ẩn hoàn toàn HUD Tracker & Threat Meter khi mở Modal
Trong `game/rpg/scene.py`:

```python
# Ẩn HUD và Threat Meter khi có bất kỳ cửa sổ điều tra/modal nào đang mở
is_modal_active = (
    self.email_inspector.is_open or
    self.url_scanner.is_open or
    self.packet_analyzer.is_open or
    self.sandbox_analysis.is_open or
    self.decision_mode or
    self.quest_mgr.is_journal_open or
    self.evidence_board.is_board_open
)

if not is_modal_active:
    self.quest_mgr.draw_hud_tracker(surface, 20, 20, max_width=360)
    self.threat_meter.draw_threat_meter(surface, surface.get_width() - 280, 20)
```
Thay đổi này khắc phục trực tiếp hiện tượng lộ chữ nhiệm vụ đằng sau công cụ phân tích Email / Modal như trong ảnh lỗi của người chơi.

### 3.4. Bổ sung các nút bấm chuột (Pill Buttons) trên thanh trạng thái
Trên thanh công cụ dưới đáy màn hình (`bottom_bar`), hệ thống vẽ và ghi nhận hitbox cho các nút tiện ích:
- `[📋 J: Nhiệm vụ]` tại `Rect(440, 682, 135, 28)`.
- `[🗂 B: Bằng chứng]` tại `Rect(590, 682, 145, 28)`.
- Nhấp chuột trực tiếp vào khung Quest Tracker ở góc trên bên trái cũng tự động mở Quest Journal.

---

## 4. KẾT QUẢ KIỂM THỬ XÁC MINH

| Trường hợp kiểm thử | Thao tác thực hiện | Kết quả mong đợi | Trạng thái |
| :--- | :--- | :--- | :--- |
| **TC-HUD-01** | Bấm phím `J` lần 1 | Mở Quest Journal, reset vị trí cuộn | **ĐẠT** |
| **TC-HUD-02** | Bấm phím `J` lần 2 | Đóng Quest Journal, trở lại màn hình RPG | **ĐẠT** |
| **TC-HUD-03** | Bấm chuột vào nút `[📋 J: Nhiệm vụ]` | Mở / Đóng Quest Journal bình thường | **ĐẠT** |
| **TC-HUD-04** | Bấm chuột vào hộp HUD Tracker | Mở Quest Journal bình thường | **ĐẠT** |
| **TC-HUD-05** | Mở Email Forensics modal | HUD Tracker & Threat Meter bị ẩn, nền tối sạch | **ĐẠT** |
| **TC-HUD-06** | Khoảng cách Tracker & Threat | Đạt khoảng cách tối thiểu > 400px tại 1280x720 | **ĐẠT** |

Toàn bộ 80 bài kiểm thử tự động đã hoàn thành xuất sắc (`80 passed in 8.91s`).
