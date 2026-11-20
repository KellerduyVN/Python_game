# CYBERGUARD — BÁO CÁO KIỂM THỬ GAMEPLAY (GAMEPLAY TEST REPORT)
**Cập nhật:** 20-11-2026 (ICT)  
**Nhánh:** `feature/rpg-2.0`  
**Mục tiêu:** Đánh giá trải nghiệm chơi thực tế, chuyển đổi từ mô phỏng 2D tĩnh sang Side-scrolling 2D RPG 2.0

---

## 1. ĐÁNH GIÁ BASELINE HIỆN TẠI (TRƯỚC NÂNG CẤP)
- **Cơ chế chơi cũ:** Người chơi nhấp chuột qua 12 màn hình tĩnh, mở các tab máy trạm mô phỏng (NexaMail, Trình duyệt, Trò chuyện, File Manager, SOC Center), bấm kiểm tra 2 bằng chứng rồi chọn 1 trong 3 hành động.
- **Hạn chế:**
  - Không có nhân vật di chuyển trong không gian.
  - Không có cảm giác khám phá thế giới game hay môi trường văn phòng.
  - NPC chưa có chuyển động, biểu cảm hay hành vi theo sự kiện.
  - Sự cố bảo mật chưa tạo được áp lực trực quan (thiếu âm thanh báo động, ánh sáng đỏ, NPC hoảng loạn).

---

## 2. TIÊU CHÍ NGHIỆM THU GAMEPLAY RPG 2.0 (THEO MASTER GOAL)
| Tiêu chí Gameplay | Trạng thái | Yêu cầu kỹ thuật |
|---|:---:|---|
| **1. Player Controller** | Đang lập kế hoạch | Di chuyển trái/phải, chạy nhanh (Shift), va chạm địa hình, animation Idle/Walk/Run/Interact, camera lerp mượt mà. |
| **2. World & Maps** | Đang lập kế hoạch | Bản đồ văn phòng NexaTech, phòng Server/IT, sảnh hành lang, hiển thị đồ họa nhiều lớp (background, props, characters, lighting). |
| **3. Hệ thống NPC** | Đang lập kế hoạch | Linh, Minh, Huy, Trang, Khang có vị trí, lịch trình, trạng thái (Working, Talking, Panicking), hội thoại chân dung phân nhánh. |
| **4. Bảng nhiệm vụ & Bằng chứng** | Đang lập kế hoạch | Quest Journal theo dõi mục tiêu; Evidence Board thu thập và liên kết chứng cứ số. |
| **5. Công cụ Mini-game** | Đang lập kế hoạch | Tương tác máy trạm mở Email Header Inspector, URL Scanner, Packet Analyzer, Malware Sandbox. |
| **6. Sự kiện & Đe dọa** | Đang lập kế hoạch | EventDirector kích hoạt còi báo động, đèn đỏ, nhân viên hoảng loạn khi phát hiện xâm nhập; thanh tiến trình đe dọa (Threat Progression). |
| **7. Vertical Slice CD-01** | Đang lập kế hoạch | Nhiệm vụ hoàn chỉnh "MÃ OTP CUỐI CÙNG" (5-8 phút), 3 kết thúc (Tốt/Trung lập/Xấu), đồng bộ điểm số về backend. |
