# CYBERGUARD: DIGITAL DEFENSE

Game mô phỏng điều tra an toàn thông tin 2D bằng Pygame CE, có API FastAPI, lưu tiến độ và triển khai WebAssembly bằng pygbag.

## Chạy tại máy

Yêu cầu Python 3.12 và Windows/macOS/Linux có SDL hỗ trợ Pygame CE.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r dev-requirements.txt
Copy-Item .env.example .env
```

Trong `.env`, đặt `SECRET_KEY` thành chuỗi ngẫu nhiên riêng cho máy này. Để có màn hình quản trị, đặt `ADMIN_BOOTSTRAP_EMAIL` và `ADMIN_BOOTSTRAP_PASSWORD` (ít nhất 16 ký tự). Cấu hình mặc định dùng SQLite cho phát triển cục bộ; production bắt buộc PostgreSQL.

Khởi động API ở cửa sổ PowerShell thứ nhất:

```powershell
.\.venv\Scripts\Activate.ps1
alembic upgrade head
uvicorn backend.app:app --host 127.0.0.1 --port 8001
```

Khởi động game trên desktop ở cửa sổ thứ hai:

```powershell
.\.venv\Scripts\Activate.ps1
python game\main.py
```

Hoặc dựng và mở phiên bản trong trình duyệt ở `http://localhost:8000`:

```powershell
.\.venv\Scripts\Activate.ps1
python deployment\build_web.py
python -m pygbag game
```

API lắng nghe cổng 8001 để không xung đột với máy chủ phát triển pygbag ở cổng 8000. Có thể mở toàn màn hình bằng F11; dùng chuột, Tab/mũi tên, Enter và Esc để điều khiển.

## Kiểm thử

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
python -m compileall -q game backend database
alembic check
```

Để kiểm tra bản đang chạy trong Chromium, cài browser bằng `python -m playwright install chromium`, rồi khởi động API và pygbag như trên trước khi chạy `python deployment\browser_smoke.py`.

Để kiểm tra luồng API qua giao diện WebAssembly (đăng ký, tải chiến dịch, tạo phiên, kiểm tra chứng cứ và gửi quyết định), giữ API ở cổng 8001 và pygbag ở cổng 8000 rồi chạy `python deployment\browser_api_smoke.py`. Script chỉ chấp nhận URL localhost và tạo một tài khoản kiểm thử trong database phát triển.

Pygbag proof-of-concept tối thiểu:

```powershell
python -m pygbag --build deployment\wasm_probe
```

Dựng bản game WebAssembly:

```powershell
python deployment\build_web.py
```

Kết quả nằm trong `game/build/web/`. Script tự bật UTF-8 cho Pygbag trên Windows để đọc source tiếng Việt.

## Dữ liệu và kiến trúc

- `game/`: Pygame CE client, 12 màn hình, 5 chiến dịch và 35 tình huống.
- `game/data/campaigns.json`: nội dung tình huống; `game/scenario_authoring.py` là nguồn sinh JSON.
- `backend/`: REST API, Argon2 password hashing, JWT, Player/Admin RBAC, xác thực sở hữu phiên và chấm điểm phía server.
- `database/migrations/`: Alembic schema migrations. Production phải áp dụng migration trước khi khởi động.
- `tests/`: kiểm thử graph chiến dịch, điểm, UI, auth, quyền, ghi tiến độ, idempotency, analytics và campaign flow.
- `UI_screen/stitch_cyberguard_game_ui_screens.zip`: archive gốc được giữ nguyên; bản giải nén nằm cạnh archive.

API docs và kiến trúc: [docs/API.md](docs/API.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Chuẩn bị triển khai

Backend blueprint dùng Render và PostgreSQL URL cấu hình sẵn từ dịch vụ PostgreSQL mà chủ dự án cung cấp. Không tạo database, tài khoản cloud hoặc dịch vụ tính phí tự động. Khai báo `DATABASE_URL`, `ALLOWED_ORIGINS`, `ADMIN_BOOTSTRAP_EMAIL` và `ADMIN_BOOTSTRAP_PASSWORD` trong môi trường production; `SECRET_KEY` được Render tạo riêng.

Sau khi có HTTPS URL backend và Pages project, đặt origin Pages trong `ALLOWED_ORIGINS`, rồi build lại game với URL API công khai:

```powershell
$env:GAME_API_URL = 'https://<backend-host>'
python deployment\build_web.py --deploy
.\deployment\publish_pages.ps1
```

Pages URL chỉ được coi là đã triển khai sau khi Wrangler hoàn tất và `/health`, đăng nhập, ghi tiến độ cùng leaderboard được kiểm tra trên URL công khai.
