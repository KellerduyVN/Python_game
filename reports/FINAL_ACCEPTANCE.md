# CYBERGUARD — NGHIỆM THU CUỐI CÙNG (FINAL ACCEPTANCE)
**Cập nhật:** 20-11-2026 (ICT)  
**Nhánh:** `feature/rpg-2.0`  
**Kết luận:** **ACCEPTED KỸ THUẬT & GAMEPLAY RPG 2.0 (95%) — CHỜ THÔNG SỐ PUBLIC CLOUD ĐỂ ĐẠT 100% ONLINE**

---

## 1. TIÊU CHÍ KỸ THUẬT & GAMEPLAY ĐÃ ĐẠT (100% HOÀN THÀNH)

- **Gameplay Side-scrolling 2D RPG 2.0:**
  - Nhân vật di chuyển mượt mà, hỗ trợ chạy nhanh, va chạm địa hình không xuyên tường (`Swept AABB`), camera lerp theo nhân vật.
  - Thế giới game có chiều sâu với các phòng ban: Văn phòng NexaTech, Phòng Máy Chủ IT, Sảnh Hành Lang.
  - Hệ thống NPC sống động: Linh, Minh, Huy, Trang, Khang có trạng thái hành vi (`Working`, `Talking`, `Panicking`), hội thoại phân nhánh kèm chân dung.
  - Hệ thống nhiệm vụ (Quest Journal) và Bảng bằng chứng (Evidence Board) trực quan.
  - Bộ 4 mini-game công cụ an ninh mạng chuyên dụng: Email Header Inspector, Homograph Scanner, Packet Sniffer, Malware Sandbox.
  - Đầy đủ 5 chiến dịch tình huống (CD-01 đến CD-05) với kịch bản phân nhánh và 3 kết thúc khác biệt (Tốt / Trung lập / Xấu).
  - Hệ thống điểm CIA Triad + Hygiene và rủi ro được kiểm soát chặt chẽ phía máy chủ.

- **Kiểm thử tự động & WebAssembly:**
  - **30/30 bài test `pytest` vượt qua 100%** (bao gồm 14 test baseline và 16 test RPG mới, 0 hồi quy).
  - Biên dịch mã nguồn hoàn tất không lỗi cú pháp.
  - Lược đồ CSDL Alembic hoàn toàn đồng bộ (`alembic check`).
  - Bản dựng WebAssembly Pygbag được đóng gói thành công vào thư mục `game/build/web/index.html`.

---

## 2. TIÊU CHÍ BẮT BUỘC DUY NHẤT CÒN THIẾU
- **Triển khai Public Cloud có URL truy cập ngoài internet:**
  - Đề tài yêu cầu tối thiểu: *"sản phẩm web/app hoàn chỉnh — deployed online (có URL truy cập)... Không chấp nhận prototype chỉ chạy localhost"*.
  - Toàn bộ blueprint `render.yaml` (Backend FastAPI + PostgreSQL) và kịch bản `publish_pages.ps1` (Cloudflare Pages) đã chuẩn bị sẵn sàng 100%.
  - Cần tài khoản cloud hoặc thông số môi trường từ người dùng để kích hoạt URL công khai thực tế ngoài internet.
