# CYBERGUARD — BÁO CÁO KIỂM TRA TOÀN DIỆN VÀ KHẮC PHỤC GAMEPLAY CD-01 ĐẾN CD-05

**Ngày cập nhật:** 20-11-2026 (ICT)  
**Nhánh Git:** `feature/rpg-2.0`  
**Phạm vi:** Quét toàn bộ gameplay chế độ RPG 2D, cơ chế chuyển tiếp giữa các chiến dịch CD-01 → CD-02 → CD-03 → CD-04 → CD-05, tương tác NPC/đạo cụ, mini-game điều tra số và đồng bộ tiến độ mở khóa backend/frontend.  
**Kết luận:** Đã khắc phục triệt để toàn bộ các nút thắt gameplay trên cả 5 chiến dịch. 100% test tự động (67/67 tests) vượt qua thành công; bản web Pygbag đã được đóng gói hoàn tất.

---

## 1. TỔNG QUAN KẾT QUẢ KHẮC PHỤC

| Chiến dịch | Tình trạng trước khi sửa | Nguyên nhân gốc | Trạng thái sau khi sửa |
|---|---|---|---|
| **CD-01** (Phishing) | Không lưu kết quả RPG, không mở khóa CD-02 | Callback truy cập nhầm `evidence_board.collected_clues` thay vì `evidence_items` | **ĐÃ KHẮC PHỤC** · Lưu tiến độ, tạo `GameSession`, `PlayerProgress` và mở khóa CD-02 |
| **CD-02** (Account) | Kẹt tại mục tiêu SOC Terminal; Linh/Minh nói sai kịch bản CD-01; không mở được quyết định | Tương tác `soc_terminal` không gọi chuyển mục tiêu; `_on_evidence_extracted` kiểm tra cứng `idx == 3`; thiếu hội thoại rò rỉ Dark Web & MFA Fatigue | **ĐÃ KHẮC PHỤC** · Linh cảnh báo Dark Web, Minh phản ánh MFA spam, SOC Terminal soi URL đồng hình/SSL tự ký, mở quyết định thu hồi phiên mượt mà |
| **CD-03** (Impersonation) | Bấm [E] vào Trang không phản hồi, game đứng yên không thể tiến hành | `handle_npc_interaction` hoàn toàn thiếu nhánh `npc_id == "trang"` | **ĐÃ KHẮC PHỤC** · Trang có nhánh hội thoại cuộc gọi mạo danh Phó TGĐ, Linh đối chiếu chéo lịch trình bay, mở quyết định bảo vệ dữ liệu |
| **CD-04** (Wi-Fi MITM) | Huy nói thoại CD-01 và mở ngay quyết định; không tương tác được Bàn Lễ tân để mở Packet Analyzer | Huy dùng chung code CD-01; `handle_prop_interaction` thiếu `reception_desk`; thiếu kết nối cửa giữa Sảnh và Văn phòng | **ĐÃ KHẮC PHỤC** · Huy giải thích trạm phát sóng Evil Twin, Bàn Lễ tân mở Packet Analyzer (2 bằng chứng: plaintext HTTP & BSSID giả), cửa thông suốt 2 chiều |
| **CD-05** (Ransomware) | Huy nói thoại CD-01; không tương tác được Tủ Máy chủ để mở Malware Sandbox | `handle_prop_interaction` thiếu `rack_1`/`rack_2`; `quarantine_file` chỉ tạo 1 bằng chứng | **ĐÃ KHẮC PHỤC** · Huy báo động mã độc LockBit lan truyền, Tủ Máy chủ mở Malware Sandbox, cách ly tệp thu thập 2 bằng chứng số, kích hoạt còi báo động và ra quyết định |

---

## 2. CHI TIẾT CẢI TIẾN VÀ SỬA ĐỔI KỸ THUẬT

### 2.1. Chuẩn hóa Luồng Nhiệm vụ và Tương tác Đạo cụ (`game/rpg/scene.py`)
- **Tương tác Đạo cụ Đa năng:** Chuyển sang cơ chế kiểm tra mục tiêu động:
  ```python
  if q and q.active_objective and q.active_objective.target_prop == prop.prop_id:
      self.quest_mgr.advance_objective()
  ```
  Xử lý đầy đủ mọi thiết bị và mini-game: `desk_minh` (NexaMail), `soc_terminal` (Homograph Scanner), `reception_desk` (Packet Analyzer), `rack_1`/`rack_2` (Malware Sandbox).
- **Hệ thống Cửa Di chuyển Liên phòng Thông suốt:**
  - `door_to_server` (Văn phòng → Phòng Máy chủ) và `door_to_office` (Phòng Máy chủ → Văn phòng).
  - `door_to_corridor` (Văn phòng → Sảnh Hành lang) và `door_to_office_2` (Sảnh Hành lang → Văn phòng).
  - Tự động spawn và kích hoạt NPC chuyên trách theo từng phòng ban.
- **Hội thoại Độc lập theo Chiến dịch:**
  - Tạo các nhánh hội thoại riêng biệt cho `linh`, `minh`, `trang`, `huy` gắn với `self.campaign_id`.
  - Callback kết thúc hội thoại (`_on_linh_talked_cd02`, `_on_minh_talked_cd02`, `_on_trang_talked_cd03`, `_on_linh_talked_cd03`, `_on_huy_talked_cd04`, `_on_huy_talked_cd05`) cập nhật chính xác trạng thái nhiệm vụ và bổ sung manh mối tương ứng.

### 2.2. Nâng cấp Mini-Game Điều tra Số
- **Packet Analyzer (`game/rpg/minigames/packet_analyzer.py`):**
  - Mở rộng thành 2 thẻ bằng chứng trực quan:
    1. `packet_plaintext_credential`: Gói tin POST HTTP chứa mật khẩu dạng rõ.
    2. `packet_rogue_bssid`: Điểm phát BSSID giả mạo không thuộc hạ tầng AP của doanh nghiệp.
  - Người chơi có thể nhấp chuột hoặc phím tắt để thu thập cả 2 bằng chứng.
- **Malware Sandbox (`game/rpg/minigames/sandbox.py`):**
  - Thao tác cô lập tệp tự động trích xuất đồng thời 2 bằng chứng phân tích mã độc:
    1. `malware_double_extension`: Tệp đuôi kép `.pdf.exe` ngụy trang văn bản tài chính.
    2. `malware_shadow_delete`: Lệnh `vssadmin delete shadows` phá hủy bản sao lưu phục hồi.

### 2.3. Trải nghiệm Chuyển tiếp Chiến dịch Tự động (`game/main.py`)
- Khi kết thúc màn hình Kết quả RPG (nhấn `[ENTER]` hoặc click chuột):
  - Game gọi `POST /sessions/rpg/complete` lưu điểm, xếp hạng và manh mối vào SQLite.
  - Game tự động gọi `refresh_campaigns()`.
  - Hệ thống tự động chọn chiến dịch tiếp theo vừa được mở khóa (`self.selected_campaign = next_camp`).
  - Giao diện chuyển về Kho lưu trữ Chiến dịch với hồ sơ mới đã được chọn sẵn và nút **"TIẾP TỤC ĐẾN BRIEFING"** sáng rõ, sẵn sàng để người chơi bắt đầu nhiệm vụ tiếp theo mà không cần tìm kiếm thủ công.

### 2.4. Khóa Di chuyển Thông minh khi Mở Cửa sổ
- Khóa chuyển động nhân vật (`self.player.can_move = not any_modal_open`) bao phủ toàn diện: Hộp thư, Kính lúp soi URL, Bộ bắt gói tin, Hộp cát mã độc, Sổ tay nhiệm vụ, Bảng bằng chứng, Hội thoại và Cửa sổ ra quyết định.
- Bổ sung nút bấm trực quan `[⚖ RA QUYẾT ĐỊNH]` ở thanh đáy khi người chơi thu thập đủ $\ge 2$ bằng chứng, hỗ trợ thao tác chuột và cảm ứng linh hoạt.

---

## 3. KẾT QUẢ KIỂM THỬ VÀ XÁC MINH

### 3.1. Kiểm thử Tự động (Automated Test Suite)
Đã thực thi toàn bộ 67 bài kiểm thử trong dự án:
```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -v
```
**Kết quả:** `67 passed in 5.54s (100% PASSED)`
- Bao gồm 5 bài kiểm thử mô phỏng toàn diện (Full Gameplay Flow) cho từng chiến dịch:
  - `test_cd01_full_gameplay_flow` ✓
  - `test_cd02_full_gameplay_flow` ✓
  - `test_cd03_full_gameplay_flow` ✓
  - `test_cd04_full_gameplay_flow` ✓
  - `test_cd05_full_gameplay_flow` ✓

### 3.2. Đóng gói Bản Web Pygbag (WebAssembly)
Đã chạy script đóng gói web:
```powershell
.\.venv\Scripts\python.exe deployment/build_web.py
```
**Kết quả:** Đã đóng gói thành công 37 tệp tài nguyên vào thư mục `game/build/web`, sẵn sàng phục vụ trình duyệt tại `http://127.0.0.1:8000`.

---

## 4. HƯỚNG DẪN TRẢI NGHIỆM THỰC TẾ CHO NGƯỜI CHƠI

1. Mở trình duyệt tại `http://127.0.0.1:8000`.
2. Đăng nhập hoặc đăng ký tài khoản đặc vụ.
3. Vào **"01 CHIẾN DỊCH"** → Bắt đầu **CD-01 (Chiếc Email Bí Ẩn)** với chế độ RPG 2D:
   - Nói chuyện với Linh `[E]` → Gặp Minh `[E]` → Kiểm tra máy trạm `[E]` → Thu thập 2 bằng chứng.
   - Khi còi báo động kêu, đi sang phải qua cửa phòng máy chủ → Nói chuyện với Huy `[E]`.
   - Nhấn `[D]` hoặc chọn hành động ứng cứu → Hoàn tất nhiệm vụ.
4. Tại màn hình Kết quả, nhấn `[ENTER]` để quay về Kho Chiến Dịch.
5. Chiến dịch **CD-02 (Tài Khoản Bị Đe Dọa)** đã được tự động mở khóa và chọn sẵn → Nhấn **"TIẾP TỤC ĐẾN BRIEFING"** → **"🎮 BẮT ĐẦU NHẬP VAI 2D RPG"**.
6. Thực hiện lần lượt CD-02 → CD-03 → CD-04 → CD-05 hoàn toàn thông suốt!
