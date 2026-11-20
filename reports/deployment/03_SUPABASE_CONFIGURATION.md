# BÁO CÁO KỸ THUẬT: HƯỚNG DẪN CẤU HÌNH SUPABASE FREE POSTGRESQL
## Quản Trị Cơ Sở Dữ Liệu An Toàn, Kết Nối SSL & Phòng Vệ Đa Tầng (RLS)

**Mã tài liệu:** `DEPLOY-SUPABASE-03`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày lập tài liệu:** 21/11/2026  
**Dịch vụ:** Supabase Free Tier (PostgreSQL 15+)  
**Chi phí:** 0 USD/tháng  

---

## 1. NGUYÊN TẮC BẢO MẬT HẠ TẦNG CƠ SỞ DỮ LIỆU

1. **Tuyệt đối không Expose Database ra Client:** Frontend Pygame WebAssembly chỉ giao tiếp duy nhất với Backend FastAPI thông qua REST JSON qua HTTPS. Trình duyệt không chứa bất kỳ Supabase API Key, JWT Service Key hay Database Password nào.
2. **Bắt buộc Mã hóa Kênh truyền (SSL/TLS Mandatory):** Mọi kết nối từ Render tới Supabase bắt buộc sử dụng `sslmode=require`.
3. **Sử dụng Transaction Pooler (Cổng 6543):** Giúp hấp thụ các đợt bùng nổ truy cập của sinh viên trong lớp học mà không làm cạn kiệt giới hạn 15 kết nối trực tiếp của gói Free.
4. **Phòng vệ theo chiều sâu (Defense-in-Depth RLS):** Thiết lập Row Level Security trên các bảng chứa thông tin người chơi, bảo đảm an toàn dữ liệu ngay cả khi API PostgREST của Supabase vô tình bị mở.

---

## 2. HƯỚNG DẪN TẠO DỰ ÁN SUPABASE FREE MỚI (TỪNG BƯỚC)

1. **Đăng nhập Dashboard Supabase:**
   - Truy cập: `https://supabase.com/dashboard`
   - Đăng nhập bằng tài khoản cá nhân của chủ dự án (hoặc GitHub).
2. **Tạo Project mới:**
   - Chọn tổ chức (Organization), nhấn **"New Project"**.
   - **Project Name:** `cyberguard-db-prod`
   - **Database Password:** Sinh mật khẩu ngẫu nhiên phức tạp (tối thiểu 20 ký tự gồm chữ hoa, chữ thường, số và ký tự đặc biệt). *Lưu ý: Lưu lại mật khẩu an toàn trên Password Manager của bạn, không gửi lên Git hay chat công khai.*
   - **Region:** Chọn `Singapore (ap-southeast-1)` để có độ trễ mạng thấp nhất tới Việt Nam và máy chủ Render Singapore.
   - **Pricing Plan:** Chọn **"Free - $0/month"**. Tuyệt đối không chọn Pro hoặc nhập thẻ tín dụng.
3. **Lấy chuỗi kết nối Database Connection String:**
   - Đi tới: **Project Settings** -> **Database**.
   - Cuộn xuống phần **Connection string** -> chọn tab **URI** -> chọn chế độ **Session mode** hoặc **Transaction mode** (Port `6543`).
   - Cú pháp chuẩn nhận được:
     ```text
     postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres
     ```
   - *Lưu ý:* Khi đưa vào cấu hình Render hoặc kịch bản migration, thay thế `[YOUR-PASSWORD]` bằng mật khẩu đã tạo ở Bước 2.

---

## 3. THIẾT LẬP PHÒNG VỆ ROW LEVEL SECURITY (RLS) & PHÂN QUYỀN

Mặc dù toàn bộ truy vấn của ứng dụng đi qua FastAPI, Supabase mặc định kích hoạt PostgREST API trên cổng 443. Để đảm bảo không có rủi ro rò rỉ dữ liệu ngoài ý muốn, ta chạy đoạn mã SQL phân quyền và kích hoạt RLS sau đây trong **SQL Editor** của Supabase:

```sql
-- ====================================================================
-- CYBERGUARD DEFENSE-IN-DEPTH: ROW LEVEL SECURITY & PERMISSION POLICIES
-- ====================================================================

-- 1. Bật RLS trên toàn bộ các bảng người chơi
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE player_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE game_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE player_decisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE score_events ENABLE ROW LEVEL SECURITY;

-- 2. Đối với các bảng dữ liệu game tĩnh (Nội dung chiến dịch, kịch bản, câu hỏi):
-- Cho phép đọc công khai (Public Read-Only) để tối ưu hiển thị
ALTER TABLE campaigns ENABLE ROW LEVEL SECURITY;
ALTER TABLE scenarios ENABLE ROW LEVEL SECURITY;
ALTER TABLE choices ENABLE ROW LEVEL SECURITY;
ALTER TABLE scenario_transitions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public read-only campaigns" ON campaigns
    FOR SELECT USING (true);

CREATE POLICY "Allow public read-only scenarios" ON scenarios
    FOR SELECT USING (true);

CREATE POLICY "Allow public read-only choices" ON choices
    FOR SELECT USING (true);

CREATE POLICY "Allow public read-only transitions" ON scenario_transitions
    FOR SELECT USING (true);

-- 3. Đối với bảng dữ liệu người chơi riêng tư:
-- Không tạo policy USING (true) cho phép đọc tự do.
-- Mặc định chặn toàn bộ các truy cập trực tiếp nặc danh qua PostgREST,
-- chỉ cho phép Backend FastAPI (kết nối qua vai trò postgres với password) truy vấn và xử lý.
```

---

## 4. QUẢN LÝ TỰ ĐỘNG NGỦ CỦA SUPABASE FREE (PROJECT PAUSE POLICY)

- **Đặc điểm Free Tier:** Supabase Free sẽ tạm dừng (pause) các dự án không có truy vấn trong vòng 7 ngày liên tục.
- **Cách khôi phục nhanh nếu bị tạm dừng:**
  1. Giảng viên hoặc người quản trị mở `https://supabase.com/dashboard`.
  2. Bấm nút **"Restore Project"** trên dự án `cyberguard-db-prod`. Quá trình khôi phục mất từ 1 đến 2 phút và toàn bộ dữ liệu 5.637 bản ghi vẫn được giữ nguyên 100%.
- **Cơ chế giữ ấm tự động (Keep-Alive):**
  - Vì dự án có tích hợp endpoint `/health/ready` gọi định kỳ hoặc khi có người chơi mở game trên Cloudflare Pages, dự án đang hoạt động bình thường sẽ không bao giờ bị rơi vào trạng thái tạm dừng.

---

## 5. DANH MỤC BIẾN CẤU HÌNH SUPABASE TRÊN RENDER

| Tên biến | Giá trị thiết lập mẫu | Ý nghĩa an ninh |
| :--- | :--- | :--- |
| `DATABASE_URL` | `postgresql+psycopg://postgres.[ref]:[pwd]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres?sslmode=require` | Điểm kết nối Pooler bảo vệ tài nguyên DB. |
| `DB_POOL_SIZE` | `5` | Giới hạn tối đa 5 kết nối tĩnh từ Render. |
| `DB_MAX_OVERFLOW` | `2` | Tối đa 2 kết nối bùng nổ khi đông người chơi. |
| `DB_POOL_TIMEOUT` | `30` | 30 giây timeout trước khi báo lỗi nghẽn. |
| `DB_POOL_RECYCLE` | `1800` | Tái tạo kết nối mỗi 30 phút để chống rò rỉ. |
