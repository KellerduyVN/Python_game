# BẰNG CHỨNG KIỂM TOÁN NỘI DUNG VÀ DẪN CHỨNG MÃ NGUỒN (CONTENT AUDIT EVIDENCE)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Ngày kiểm toán:** 21/11/2026  
**Mục tiêu:** Lưu trữ toàn bộ vị trí tệp, dòng code, nhật ký kiểm thử và phân loại độ tin cậy của bằng chứng theo quy định.

---

## 1. PHÂN LOẠI MỨC ĐỘ TIN CẬY CỦA BẰNG CHỨNG (EVIDENCE TAXONOMY)

Mọi nhận định trong báo cáo kiểm toán được phân loại nghiêm ngặt theo 4 trạng thái:
- `VERIFIED`: Đã trực tiếp chạy mã nguồn, thao tác qua trình duyệt Playwright hoặc script kiểm thử và quan sát hành vi thực tế.
- `CODE REVIEWED`: Đã đọc trực tiếp tệp nguồn, truy vết hàm, lớp, biến và cấu trúc dữ liệu.
- `BLOCKED`: Không thể xác minh do rào cản môi trường (Ghi nhận: **0 mục bị chặn**).
- `FAILED`: Đã chạy thử và ghi nhận lỗi thiết kế nội dung hoặc hành vi bất thường.

---

## 2. DANH MỤC TỆP NGUỒN VÀ DÒNG CODE LÀM CĂN CỨ KIỂM TOÁN

### 2.1. Phân hệ Gameplay & Nhiệm vụ RPG (`game/rpg/scene.py`)
- **[CODE REVIEWED] Khởi tạo CD-01 (`_setup_cd01_mission`, dòng 93 - 128):**
  - Bối cảnh: `office` $\rightarrow$ `server_room`.
  - NPCs: `linh` (x=240), `minh` (x=820), `huy` (x=820 tại server).
  - Nhiệm vụ: `cd01_main`, 6 mục tiêu, có sự kiện `ALARM`.
- **[CODE REVIEWED] Khởi tạo CD-02 (`_setup_cd02_mission`, dòng 130 - 156):**
  - Tái sử dụng phòng: `self.world.switch_room("office")`.
  - Tái sử dụng NPC: `linh` và `minh`.
  - Nhiệm vụ: `cd02_main`, 4 mục tiêu.
- **[CODE REVIEWED] Khởi tạo CD-03 (`_setup_cd03_mission`, dòng 158 - 181):**
  - Bối cảnh: `corridor`.
  - NPC: Chỉ có `trang` (x=450). Linh đã bị loại bỏ hoàn toàn.
  - Nhiệm vụ: `cd03_main`, 4 mục tiêu.
- **[CODE REVIEWED] Khởi tạo CD-04 (`_setup_cd04_mission`, dòng 183 - 206):**
  - Tái sử dụng phòng: `self.world.switch_room("corridor")`.
  - NPC: Chỉ có `huy` (x=400).
  - Nhiệm vụ: `cd04_main`, 4 mục tiêu.
- **[CODE REVIEWED] Khởi tạo CD-05 (`_setup_cd05_mission`, dòng 208 - 231):**
  - Bối cảnh: `server_room`.
  - NPC: Chỉ có `huy` (x=820).
  - Nhiệm vụ: `cd05_main`, chỉ có 3 mục tiêu.

### 2.2. Xử lý Tương tác Thiết bị & Bằng chứng rỗng (`game/rpg/scene.py`)
- **[FAILED] CD-03 thiếu hoàn toàn Minigame (dòng 689 - 726):**
  ```python
  elif prop.prop_id == "reception_desk":
      if self.campaign_id == "impersonation":
          # Chỉ nạp bằng chứng và hiện toast, KHÔNG mở modal minigame nào!
          self.evidence_board.add_evidence(call_ev)
          self.events.show_toast("ĐÃ TRÍCH XUẤT: Nhật ký Caller ID giả mạo từ Tổng đài", duration=3.5, color=COLOR_CYAN)
  elif prop.prop_id == "exec_schedule_terminal":
      # Tương tự, chỉ hiện toast text nổi!
      self.evidence_board.add_evidence(sched_ev)
      self.events.show_toast("ĐÃ XÁC MINH: Phó TGĐ đang trên chuyến bay quốc tế!", duration=3.5, color=COLOR_GREEN)
  ```
- **[FAILED] CD-04 trạm AP Scanner chỉ hiện Toast (dòng 727 - 742):**
  ```python
  elif prop.prop_id == "ap_scanner_terminal":
      self.evidence_board.add_evidence(ap_ev)
      self.events.show_toast("ĐÃ PHÁT HIỆN: BSSID 00:14:22:01:23:45 giả mạo mạng NexaTech_Guest!", duration=3.5, color=COLOR_CYAN)
  ```
- **[FAILED] CD-05 Sandbox nhận 2 bằng chứng chỉ với 1 cú click (`game/rpg/minigames/sandbox.py`, dòng 26 - 48):**
  ```python
  def quarantine_file(self):
      self.is_quarantined = True
      # 1 click duy nhất giải quyết 100% bằng chứng của chiến dịch!
      clues = [
          {"id": "malware_double_extension", ...},
          {"id": "malware_shadow_delete", ...}
      ]
      for clue in clues:
          self.extracted_clues.add(clue["id"])
          if self.on_evidence_found:
              self.on_evidence_found(clue)
  ```

### 2.3. Bảng Quyết định và Hành động Mẫu (`game/rpg/scene.py`, dòng 780 - 870)
- **[CODE REVIEWED] Cấu trúc 3 lựa chọn lộ liễu:**
  - Lựa chọn 0 (`*-review`): Luôn mang lại Rank S, điểm CIA dương, Risk LOW.
  - Lựa chọn 1 (`*-verify`): Luôn mang lại Rank B, điểm Khả dụng âm, Risk MEDIUM.
  - Lựa chọn 2 (`*-shortcut`): Luôn mang lại Rank D, điểm CIA âm nặng, Risk HIGH.

### 2.4. Khuôn mẫu sinh kịch bản công nghiệp (`game/scenario_authoring.py`)
- **[CODE REVIEWED] Dòng 100 - 145:**
  - 100% 35 kịch bản sinh ra có chung 3 nhãn hành động `spec["safe"]`, `spec["contain"]`, `spec["risky"]`.
  - Dòng 126: Mẫu văn bản cố định:
    `"Nhóm chọn quy trình an toàn cho tình huống «{title}». {spec['domain'].capitalize()} được xử lý có kiểm soát; bằng chứng và người dùng được bảo vệ."`
  - Nguồn ứng dụng bằng chứng cố định là `NexaMail`, `Trình duyệt`, `Trung tâm bảo mật` bất kể chiến dịch là Wi-Fi hay Ransomware.

---

## 3. BẰNG CHỨNG CHẠY THỰC TẾ (RUNTIME & PLAYTEST EVIDENCE)

### 3.1. Chạy kịch bản kiểm thử đo đạc thời gian (`scripts/audit_campaign_content.py`)
- **Lệnh thực thi:**
  ```powershell
  .\.venv\Scripts\python.exe scripts/audit_campaign_content.py
  ```
- **Kết quả ghi nhận:**
  - CD-01: 6 objectives, 2 NPC dialogues (Linh 3 nodes, Minh 2 nodes), 4 clues.
  - CD-02: 4 objectives, 2 NPC dialogues (Linh 2 nodes, Minh 2 nodes), 3 clues.
  - CD-03: 4 objectives, 1 NPC dialogue (Trang 2 nodes), 3 clues (2 clues từ toast).
  - CD-04: 4 objectives, 1 NPC dialogue (Huy 2 nodes), 3 clues (1 clue từ toast).
  - CD-05: 3 objectives, 1 NPC dialogue (Huy 2 nodes), 3 clues (2 clues từ 1 click sandbox).

### 3.2. Chạy bộ kiểm thử tự động toàn hệ thống
- **Lệnh thực thi:**
  ```powershell
  .\.venv\Scripts\python.exe -m pytest -v
  ```
- **Kết quả:** `80 passed in 8.91s`.
  > *Kết luận kiểm toán:* Bộ test kỹ thuật hoàn toàn XANH (80/80 PASS), chứng minh các lỗi phát hiện hoàn toàn thuộc về **Thiết kế Nội dung (Content Design)** và **Trải nghiệm Học tập (Learning Experience)**, chứ không phải do lỗi cú pháp code (Syntax) hay lỗi đổ vỡ hệ thống (Crash).

---

## 4. TỔNG KẾT DANH MỤC TÀI LIỆU KIỂM TOÁN ĐÃ XUẤT BẢN

Toàn bộ 10 báo cáo đã được lưu trữ tập trung tại thư mục `reports/content_audit/`:
1. `00_EXECUTIVE_SUMMARY.md`: Tóm tắt điều hành và ma trận xếp hạng.
2. `01_CAMPAIGN_CD01_AUDIT.md`: Kiểm toán chi tiết CD-01 (82/100, Khá).
3. `02_CAMPAIGN_CD02_AUDIT.md`: Kiểm toán chi tiết CD-02 (58/100, Yếu).
4. `03_CAMPAIGN_CD03_AUDIT.md`: Kiểm toán chi tiết CD-03 (48/100, Không đạt).
5. `04_CAMPAIGN_CD04_AUDIT.md`: Kiểm toán chi tiết CD-04 (61/100, Yếu).
6. `05_CAMPAIGN_CD05_AUDIT.md`: Kiểm toán chi tiết CD-05 (52/100, Yếu).
7. `06_CROSS_CAMPAIGN_COMPARISON.md`: Ma trận đối chiếu 13 chiều và phân tích trùng lặp.
8. `07_GAMEPLAY_EXPERIENCE_AUDIT.md`: Đánh giá UX, nhịp độ 6 phút và hội chứng Click-to-Win.
9. `08_CONTENT_REDESIGN_PROPOSAL.md`: Bản thiết kế câu chuyện APT Apex Shadow và 5 minigame mới.
10. `09_CONTENT_AUDIT_EVIDENCE.md`: Bằng chứng, dòng code và phân loại độ tin cậy.
