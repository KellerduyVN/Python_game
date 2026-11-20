# BỘ TÀI LIỆU BÀN GIAO LỚP HỌC (CLASSROOM HANDOVER DOSSIER)
## Hướng Dẫn Dành Cho Giảng Viên & Quản Trị Khóa Học

**Mã tài liệu:** `DEPLOY-HANDOVER-09`  
**Dự án:** CyberGuard: Digital Defense  
**Học phần áp dụng:** An toàn Thông tin, Phòng thủ An ninh Mạng, Điều tra Số (SOC & Incident Response)  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày bàn giao:** 21/11/2026  

---

## 1. THÔNG TIN TRUY CẬP HỆ THỐNG CÔNG KHAI

- **Địa chỉ Game dành cho Giảng viên & Sinh viên:**  
  `https://cyberguard.pages.dev`
- **Địa chỉ Kiểm tra Sức khỏe Máy chủ (Backend Health):**  
  `https://cyberguard-api.onrender.com/health`
- **Địa chỉ Kiểm tra Sẵn sàng Cơ sở Dữ liệu (Database Readiness):**  
  `https://cyberguard-api.onrender.com/health/ready`

> [!NOTE]
> **Lưu ý về Hiện tượng Cold Start trên Gói Free:**  
> Nếu máy chủ Render chưa nhận lượt truy cập nào trong 15 phút trước đó, lượt truy cập đầu tiên sẽ mất khoảng **30 - 45 giây** để máy chủ thức dậy. Màn hình game sẽ hiển thị thông báo rõ ràng: *"ĐANG KẾT NỐI MÁY CHỦ..."*. Sau khi máy chủ đã thức dậy, toàn bộ các thao tác tiếp theo diễn ra mượt mà tức thì.

---

## 2. HƯỚNG DẪN TẠO TÀI KHOẢN & ĐĂNG NHẬP

1. **Dành cho Sinh viên:**
   - Mở link game trên trình duyệt (Chrome, Edge, Firefox, Safari).
   - Tại màn hình **XÁC THỰC DANH TÍNH**, bấm nút **"TẠO TÀI KHOẢN MỚI"**.
   - Điền Tên hiển thị (ví dụ: `Nguyễn Văn A - B21DCAT001`), Email hoặc Mật danh, và Mật khẩu (tối thiểu 12 ký tự).
   - Bấm **"TẠO TÀI KHOẢN"** để vào phòng điều khiển SOC và bắt đầu nhiệm vụ.
2. **Dành cho Giảng viên (Tài khoản Đánh giá Demo):**
   - Tài khoản demo được cung cấp riêng biệt qua kênh bàn giao nội bộ (không lưu trên Git công khai).
   - Tài khoản có quyền truy cập **BẢNG ĐIỀU KHIỂN QUẢN TRỊ (ADMIN DASHBOARD)** để theo dõi danh sách sinh viên, tỷ lệ hoàn thành các chiến dịch và các lỗi phân tích phổ biến nhất.

---

## 3. SƠ ĐỒ THỰC THỂ CƠ SỞ DỮ LIỆU (ERD)

```mermaid
erDiagram
    users ||--o{ player_progress : "has"
    users ||--o{ game_sessions : "participates"
    users ||--o{ player_decisions : "makes"
    users ||--o{ score_events : "earns"
    campaigns ||--o{ scenarios : "contains"
    campaigns ||--o{ player_progress : "tracked_in"
    campaigns ||--o{ game_sessions : "initiated_in"
    scenarios ||--o{ choices : "offers"
    scenarios ||--o{ scenario_transitions : "branches"
    choices ||--o{ scenario_transitions : "triggers"
    game_sessions ||--o{ player_decisions : "records"
    game_sessions ||--o{ score_events : "accumulates"

    users {
        string id PK
        string email UK
        string display_name
        string password_hash
        string role
        boolean active
        timestamp created_at
    }

    campaigns {
        string id PK
        boolean active
        json body
    }

    player_progress {
        string id PK
        string user_id FK
        string campaign_id FK
        int best_score
        boolean completed
        timestamp updated_at
    }

    game_sessions {
        string id PK
        string user_id FK
        string campaign_id FK
        string scenario_id FK
        json scores
        json flags
        json inspected
        int risk
        int mistakes
        boolean completed
        int final_score
        timestamp created_at
        timestamp updated_at
    }
```

---

## 4. HƯỚNG DẪN GIẢNG VIÊN XEM KẾT QUẢ CỦA SINH VIÊN

Giảng viên có 2 cách thuận tiện để đánh giá điểm số của cả lớp:

### Cách 1: Xem trực tiếp trong Game (Giao diện Admin Dashboard)
1. Đăng nhập bằng tài khoản Quản trị viên (`role: admin`).
2. Tại màn hình **OPERATIONS HUB**, chọn mục **"04 BẢNG ĐIỀU KHIỂN QUẢN TRỊ"**.
3. Màn hình hiển thị:
   - Tổng số sinh viên tham gia (`active_users`).
   - Tỷ lệ hoàn thành nhiệm vụ (`completion_rate`).
   - Điểm số trung bình (`average_score`).
   - Phân bố rủi ro (Thấp, Trung bình, Cao).
   - Thống kê các sai lầm an ninh mạng phổ biến nhất (Common Mistakes) để giảng viên giảng giải lại trên lớp.
4. Chọn mục **"02 HỒ SƠ & XẾP HẠNG"** để xem Bảng xếp hạng vinh danh (Leaderboard) theo thứ hạng S, A, B, C, D của từng sinh viên.

### Cách 2: Xem trực tiếp trong Supabase SQL Editor
Giảng viên có thể chạy câu lệnh SQL tổng hợp nhanh:
```sql
SELECT 
    u.display_name AS "Sinh Viên",
    u.email AS "Mã SV / Email",
    p.campaign_id AS "Chiến Dịch",
    p.best_score AS "Điểm Cao Nhất",
    CASE WHEN p.completed THEN 'Đã hoàn thành' ELSE 'Đang làm' END AS "Trạng Thái",
    p.updated_at AS "Thời Gian Nộp"
FROM player_progress p
JOIN users u ON u.id = p.user_id
ORDER BY p.best_score DESC, p.updated_at ASC;
```

---

## 5. DANH SÁCH 5 CHIẾN DỊCH ĐÃ ĐƯỢC KIỂM THỬ THỰC TẾ

| Mã Chiến Dịch | Tên Nhiệm Vụ | Kỹ Năng Rèn Luyện | Công Cụ Chuyên Sâu |
| :---: | :--- | :--- | :--- |
| **CD-01** | Chiếc Email Bí Ẩn: Mã OTP Cuối Cùng | Phân tích Email Header, bóc tách SPF/DKIM/DMARC giả mạo | `EmailHeaderInspector` |
| **CD-02** | Tài Khoản Bị Đe Dọa: Rò Rỉ Mật Khẩu | Quản trị phiên IAM, truy vết Tor Exit Node, chống tấn công MFA Fatigue | `IamSessionManager` |
| **CD-03** | Kẻ Giả Danh: Thao Túng Tâm Lý (Pretexting) | Điều tra VoIP/PBX, phát hiện Caller ID Spoofing, xác minh chéo Out-of-band | `PbxVoipInspector` |
| **CD-04** | Mạng Wi-Fi Nguy Hiểm: Điểm Truy Cập Giả Mạo | Quét sóng phổ Wi-Fi, phát hiện Evil Twin AP, phân tích bắt gói tin HTTP Plaintext | `WifiPacketInspector` |
| **CD-05** | Khủng Hoảng Dữ Liệu: Đương Đầu Ransomware | Phân đoạn mạng VLAN, cô lập cổng switch, diệt tiến trình mã độc và khôi phục backup | `IncidentResponseConsole` |

---

## 6. DANH MỤC API ENDPOINTS PHỤC VỤ GIẢNG DẠY

| Phương thức | Đường dẫn Endpoint | Quyền hạn | Chức năng |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | Public | Kiểm tra trạng thái hoạt động của tiến trình backend. |
| `GET` | `/health/ready` | Public | Kiểm tra kết nối sẵn sàng tới cơ sở dữ liệu PostgreSQL. |
| `POST` | `/auth/register` | Public | Đăng ký tài khoản người chơi / sinh viên mới. |
| `POST` | `/auth/login` | Public | Xác thực thông tin đăng nhập, cấp JWT token. |
| `POST` | `/auth/heartbeat` | Bearer | Duy trì phiên làm việc không bị gián đoạn. |
| `GET` | `/auth/me` | Bearer | Lấy thông tin tài khoản và vai trò hiện tại. |
| `GET` | `/campaigns` | Bearer | Lấy danh sách chiến dịch và trạng thái hoàn thành. |
| `POST` | `/game/session` | Bearer | Khởi tạo phiên điều tra chiến dịch mới. |
| `POST` | `/game/decision` | Bearer | Nộp quyết định ứng phó sự cố (có khóa chống trùng lặp). |
| `GET` | `/game/leaderboard` | Bearer | Xem bảng xếp hạng sinh viên đạt điểm cao nhất. |
| `GET` | `/admin/analytics` | Admin | Thống kê phân tích lỗi và hiệu suất toàn khóa học. |
| `GET` | `/admin/users` | Admin | Quản lý danh sách tài khoản sinh viên. |

---

## 7. BẢNG TỔNG HỢP GIỚI HẠN GÓI MIỄN PHÍ (FREE TIER LIMITS)

| Dịch vụ | Đặc điểm vận hành | Hạn mức Free | Khuyến nghị cho Giảng viên |
| :--- | :--- | :--- | :--- |
| **Render Free** | Tự động ngủ sau 15 phút không dùng. | 750 giờ/tháng (đủ dùng 24/7 cho 1 web service) | Trước giờ học 2 phút, giảng viên chỉ cần bấm mở URL để máy chủ khởi động sẵn cho cả lớp. |
| **Supabase Free** | Tự động tạm dừng nếu không dùng trong 7 ngày liên tục. | 500 MB dung lượng (dữ liệu hiện tại chỉ ~4 MB) | Bấm "Restore Project" trên dashboard nếu lâu ngày không dùng; chạy backup định kỳ sau mỗi kỳ thi. |
| **Cloudflare Pages** | Không bao giờ ngủ, tải tức thì toàn cầu. | Không giới hạn băng thông | Hoạt động 100% ổn định cho mọi thiết bị. |
