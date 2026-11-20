# BÁO CÁO KỸ THUẬT: QUY TRÌNH SAO LƯU & KHÔI PHỤC DỮ LIỆU ĐỘC LẬP
## Bảo Vệ Dữ Liệu Bền Vững Cho Supabase Free PostgreSQL & Phòng Chống Thất Thoát

**Mã tài liệu:** `DEPLOY-BACKUP-06`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày chuẩn bị:** 21/11/2026  
**Công cụ hỗ trợ:** `scripts/backup_supabase.py`, `scripts/restore_supabase.py`, `pg_dump`  
**Mục tiêu:** Đảm bảo 100% dữ liệu người chơi và điểm số có thể khôi phục mọi lúc, độc lập hoàn toàn với chu kỳ sống của dịch vụ đám mây.

---

## 1. NGUYÊN TẮC BẢO VỆ DỮ LIỆU BẮT BUỘC

1. **Không Phụ Thuộc Vào Cloud Backup Miễn Phí:** Supabase Free Tier không cung cấp tính năng Automatic Daily Point-in-time Backups như gói trả phí. Do đó, chủ dự án phải chủ động xuất backup định kỳ về máy tính cá nhân.
2. **Không Đưa Mật Khẩu Vào Logs Hay Lịch Sử Terminal:** Sử dụng biến môi trường hoặc file cấu hình an toàn, không commit password vào Git.
3. **Không Lưu File Backup Trong Thư Mục Frontend Công Khai:** Thư mục lưu trữ backup là `database/backups/`, đã được đưa vào `.gitignore` để tránh đưa thông tin người chơi lên Git công khai.
4. **Quy Tắc Đóng Dấu Thời Gian (Timestamping):** Mọi file backup đều có tên dạng `cyberguard_backup_YYYYMMDD_HHMMSS.[json/sql]`.

---

## 2. LỊCH SAO LƯU KHUYẾN NGHỊ (BACKUP SCHEDULE)

| Thời điểm | Mức độ ưu tiên | Hành động khuyến nghị |
| :--- | :---: | :--- |
| **Trước mỗi đợt Release / Deploy mới** | **CRITICAL** | Chạy `backup_supabase.py` để lưu trạng thái hiện tại. |
| **Trước mỗi lần chạy Migration Schema** | **CRITICAL** | Tự động tạo bản sao lưu snapshot trước khi thay đổi bảng. |
| **Trước ngày Giảng viên kiểm tra / Đánh giá** | **HIGH** | Xuất một bản sao lưu lưu trữ an toàn trên Google Drive cá nhân hoặc ổ cứng. |
| **Định kỳ hàng tuần (khi lớp học đang diễn ra)** | **MEDIUM** | Xuất dữ liệu tích lũy của sinh viên sau mỗi buổi thực hành. |

---

## 3. HƯỚNG DẪN SAO LƯU (BACKUP PROCEDURES)

### Cách 1: Sử dụng Công cụ Tự Động Python của Dự Án (Khuyên dùng)
Kịch bản `scripts/backup_supabase.py` sử dụng SQLAlchemy và thư viện JSON có sẵn trong dự án, không cần cài đặt thêm công cụ dòng lệnh PostgreSQL:

```powershell
# Thiết lập chuỗi kết nối Supabase (hoặc truyền qua --url)
$env:DATABASE_URL = "postgresql+psycopg://postgres.[PROJECT-REF]:[PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres?sslmode=require"

# Thực thi sao lưu
.\.venv\Scripts\python.exe scripts\backup_supabase.py
```
- **Kết quả:** Xuất file JSON có cấu trúc đầy đủ 10 bảng vào `database/backups/cyberguard_backup_{timestamp}.json`.
- **Thông tin xác nhận:** Kịch bản in bảng thống kê chi tiết số lượng bản ghi của từng bảng.

### Cách 2: Sử dụng Công cụ Chuẩn `pg_dump`
Nếu máy chủ quản trị có sẵn PostgreSQL Client:
```powershell
# Thiết lập mật khẩu qua biến môi trường an toàn (không lộ trên command line)
$env:PGPASSWORD = "[YOUR_DATABASE_PASSWORD]"

# Xuất toàn bộ schema và dữ liệu
pg_dump -h aws-0-ap-southeast-1.pooler.supabase.com -p 6543 -U postgres.[PROJECT-REF] -d postgres -F c -b -v -f "database/backups/cyberguard_supabase_$(Get-Date -Format 'yyyyMMdd_HHmmss').dump"
```

---

## 4. HƯỚNG DẪN KHÔI PHỤC DỮ LIỆU (RESTORE PROCEDURES)

Khi cần khôi phục lại dữ liệu (ví dụ: sang một project Supabase mới hoặc phục hồi sau sự cố):

### Bước 1: Chuẩn bị Cơ sở Dữ liệu Đích
Tạo một project Supabase mới (hoặc database PostgreSQL trống). Lấy chuỗi kết nối `NEW_DATABASE_URL`.

### Bước 2: Chạy Công cụ Khôi phục Tự Động
```powershell
.\.venv\Scripts\python.exe scripts\restore_supabase.py --file "database/backups/cyberguard_backup_20261121_040020.json" --url "$env:NEW_DATABASE_URL"
```

Quá trình khôi phục thực hiện tự động:
1. Tạo schema bảng nếu chưa có (`Base.metadata.create_all`).
2. Nạp dữ liệu tuần tự theo đúng thứ tự phụ thuộc khóa ngoại.
3. Kiểm tra tính toàn vẹn và thông báo tổng số bản ghi được phục hồi.

### Bước 3: Kiểm toán Tính Toàn Vẹn Sau Phục Hồi (Integrity Audit)
Chạy kịch bản kiểm tra:
```powershell
.\.venv\Scripts\python.exe scripts\migrate_sqlite_to_postgres.py --dry-run
```
Kiểm tra rằng toàn bộ tài khoản người chơi đăng nhập bình thường và điểm số, tiến trình hiển thị chính xác trên game.

---

## 5. KẾT LUẬN

Hệ thống sao lưu và khôi phục của CyberGuard hoàn toàn độc lập, an toàn và dễ sử dụng chỉ với 1 dòng lệnh, bảo đảm tính bền vững tuyệt đối cho dữ liệu học tập của sinh viên.
