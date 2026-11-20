# BÁO CÁO KỸ THUẬT: CHUẨN BỊ BACKEND CHO RENDER FREE
## Tối Ưu Hóa FastAPI, Quản Lý Kết Nối & Giám Sát Sẵn Sàng (Health & Readiness)

**Mã tài liệu:** `DEPLOY-BACKEND-04`  
**Dự án:** CyberGuard: Digital Defense  
**Nhánh Git:** `feature/rpg-2.0`  
**Ngày chuẩn bị:** 21/11/2026  
**Nền tảng:** Render Free Tier (Web Service Container)  
**Chi phí:** 0 USD/tháng  

---

## 1. NGUYÊN TẮC VẬN HÀNH RENDER FREE TIER

1. **Vòng đời Container Vô trạng thái (Stateless Ephemeral):** Đĩa cứng của Render Free sẽ bị xóa và làm mới mỗi khi container khởi động lại hoặc deploy bản mới. Do đó:
   - **Tuyệt đối không lưu SQLite trên Render.**
   - **100% dữ liệu người chơi, tiến trình và phiên làm việc lưu tại Supabase PostgreSQL.**
2. **Quản lý hiện tượng Ngủ đông (Spin down / Cold Start):** Render Free tự động chuyển container sang chế độ ngủ sau 15 phút không nhận được HTTP request. Khi có request mới, container mất khoảng 30 đến 50 giây để khởi động lại.
   - Backend phải khởi động nhanh, không chạy migration nặng khi startup.
   - Endpoint `/health` phản hồi tức thì để Render xác nhận container đã sẵn sàng định tuyến lưu lượng.
3. **Giới hạn Kết nối:** Render Free chỉ chạy 1 single instance, hoàn toàn phù hợp với pool size giới hạn 5 kết nối tới Supabase Free.

---

## 2. KIẾN TRÚC HEALTH CHECK CHUẨN PRODUCTION

Tách biệt rõ ràng 2 tầng kiểm tra sức khỏe hệ thống:

```mermaid
flowchart LR
    A["Render Load Balancer"] -->|Ping liveness| B["GET /health"]
    A -->|Ping readiness| C["GET /health/ready"]
    B -->|Process active| D["HTTP 200 OK"]
    C -->|SELECT 1 ping| E["Supabase PostgreSQL"]
    E -->|Success| F["HTTP 200 Ready"]
    E -->|Timeout/Error| G["HTTP 503 Unavailable"]
```

### 2.1. Liveness Probe: `GET /health`
- **Mục đích:** Báo hiệu tiến trình Python Uvicorn đang sống và nhận diện phiên bản phần mềm.
- **Phản hồi:**
  ```json
  {
    "status": "ok",
    "service": "cyberguard-api",
    "version": "1.0.0"
  }
  ```
- **Thời gian phản hồi:** < 5ms.

### 2.2. Readiness Probe: `GET /health/ready`
- **Mục đích:** Kiểm tra kết nối thực tế tới cơ sở dữ liệu Supabase PostgreSQL trước khi nhận request từ người chơi.
- **Thực thi:** Chạy truy vấn nhẹ `SELECT 1;`.
- **An toàn bảo mật:** Tuyệt đối không trả về chuỗi kết nối, thông tin máy chủ hoặc stack trace khi gặp lỗi. Chỉ trả về `503 Service Unavailable` kèm thông điệp ngắn gọn:
  ```json
  {
    "status": "ready",
    "database": "connected",
    "service": "cyberguard-api"
  }
  ```

---

## 3. CẤU HÌNH HOST, PORT & CONNECTION POOL

### 3.1. Lệnh Khởi Động (Start Command)
Render truyền cổng lắng nghe qua biến môi trường `$PORT`. Lệnh khởi động chuẩn:
```bash
uvicorn backend.app:app --host 0.0.0.0 --port $PORT
```

### 3.2. Cấu hình Connection Pool cho PostgreSQL
Trong `backend/database.py`, thiết lập các tham số pool tĩnh:
- `pool_size = 5`: Tối đa 5 kết nối mở sẵn.
- `max_overflow = 2`: Cho phép mở thêm 2 kết nối khẩn cấp khi lớp học cùng nộp bài.
- `pool_timeout = 30`: Chờ tối đa 30 giây trước khi báo timeout.
- `pool_recycle = 1800`: Làm mới kết nối mỗi 30 phút để tránh bị firewall đóng kết nối idle.
- `pool_pre_ping = True`: Tự động kiểm tra tính sống của kết nối trước khi trao cho request.

### 3.3. Cấu hình CORS Đa Tầng (Cross-Origin Resource Sharing)
Hỗ trợ cả danh sách cứng và regex động cho Cloudflare Pages:
```python
cors_regex = os.getenv("ALLOWED_ORIGIN_REGEX", r"^https://.*\.pages\.dev$")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=cors_regex,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"]
)
```

---

## 4. TỆP CẤU HÌNH RENDER BLUEPRINT (`render.yaml`)

Dự án cung cấp tệp cấu hình khai báo cơ sở hạ tầng dạng mã (`Infrastructure as Code`):

```yaml
services:
  - type: web
    name: cyberguard-api
    runtime: python
    plan: free
    region: singapore
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn backend.app:app --host 0.0.0.0 --port $PORT
    healthCheckPath: /health
    envVars:
      - key: PYTHON_VERSION
        value: 3.12.10
      - key: ENVIRONMENT
        value: production
      - key: DATABASE_URL
        sync: false
      - key: SECRET_KEY
        generateValue: true
      - key: ALLOWED_ORIGINS
        value: http://localhost:8000,http://127.0.0.1:8000
      - key: ALLOWED_ORIGIN_REGEX
        value: ^https://.*\.pages\.dev$
      - key: TOKEN_TTL_MINUTES
        value: 5256000
      - key: ADMIN_BOOTSTRAP_EMAIL
        sync: false
      - key: ADMIN_BOOTSTRAP_PASSWORD
        sync: false
```

---

## 5. KẾT LUẬN

Backend FastAPI đã được chuẩn bị đầy đủ các điều kiện cần thiết để vận hành ổn định trên môi trường Render Free, kết nối an toàn với Supabase PostgreSQL và phục vụ liên tục cho các buổi học.
