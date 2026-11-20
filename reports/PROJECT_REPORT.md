# CYBERGUARD: DIGITAL DEFENSE — BẢN ĐỒ DỰ ÁN DỄ HIỂU

**Ngày rà soát:** 20-11-2026 (ICT)
**Đối tượng đọc:** Người mới tìm hiểu dự án, không cần biết lập trình
**Phạm vi:** Mã nguồn và tài liệu trong `game/`, `backend/`, `database/`, `deployment/`, `tests/`, `docs/`, `assets/`, `UI_screen/` và `reports/`. Không rà nội dung bí mật trong `.env`, thư viện cài ở `.venv/` hay lịch sử Git.

> **Tóm tắt trong một câu:** CyberGuard là trò chơi huấn luyện an toàn thông tin: người chơi điều tra dấu hiệu đáng ngờ, thu thập bằng chứng rồi chọn cách xử lý; ứng dụng lưu tiến độ và tính điểm qua máy chủ.

## 1. Nhìn nhanh toàn bộ hệ thống

```mermaid
flowchart LR
    P[Người chơi] --> G[Game Pygame CE<br/>máy tính hoặc trình duyệt]
    G -->|HTTPS / HTTP API| A[FastAPI<br/>đăng nhập, phiên chơi, điểm]
    A --> D[(Cơ sở dữ liệu<br/>SQLite khi phát triển<br/>PostgreSQL khi triển khai)]
    C[Kịch bản tiếng Việt<br/>campaigns.json] --> G
    C --> A
    O[Quản trị viên] -->|API quản trị| A
    T[Kiểm thử và smoke test] -. kiểm tra .-> G
    T -. kiểm tra .-> A
```

**Cách đọc:** Game là phần người chơi nhìn thấy. API là người điều phối và ghi nhận kết quả. Cơ sở dữ liệu là nơi lưu tài khoản/tiến độ. File kịch bản cung cấp các vụ việc mà cả game lẫn API cùng hiểu.

## 2. Người chơi làm gì?

```mermaid
flowchart TD
    S[Mở game] --> L[Đăng nhập hoặc tạo tài khoản]
    L --> C[Chọn một trong 5 chiến dịch]
    C --> M{Chọn cách trải nghiệm}
    M -->|Điều tra máy trạm| W[Mở email, trình duyệt, chat, tệp và cảnh báo]
    M -->|RPG đi cảnh| R[Di chuyển trong văn phòng, gặp nhân vật, làm nhiệm vụ]
    W --> E[Kiểm tra manh mối]
    R --> E
    E --> Q[Chọn phương án xử lý]
    Q --> F[Nhận hậu quả, bài học và điểm]
    F --> P[Hồ sơ, tiến độ, bảng xếp hạng]
```

Trò chơi mô phỏng các chủ đề như email lừa đảo, bảo vệ tài khoản, giả danh nhân viên, Wi-Fi nguy hiểm và ứng phó sự cố dữ liệu. Trong chế độ máy trạm, người chơi cần xem đủ bằng chứng trước khi gửi quyết định. Trong chế độ RPG, người chơi khám phá môi trường, tương tác với NPC, làm nhiệm vụ và dùng mini-game điều tra.

## 3. Hai chế độ chơi và các thành phần

| Thành phần | Nói đơn giản là gì? | Nằm ở đâu? |
|---|---|---|
| Game chính | Màn hình, nút bấm, luồng đăng nhập/chiến dịch/kết quả | `game/main.py`, `game/ui.py` |
| Mô phỏng máy trạm | Điều tra email, web, chat, tệp và cảnh báo như một máy tính công ty | `game/main.py` |
| RPG đi cảnh | Nhân vật, va chạm, camera, phòng, NPC và tương tác | `game/rpg/` |
| Nhiệm vụ và bằng chứng | Hội thoại, mục tiêu, bảng chứng cứ, sự kiện và tiến triển rủi ro | `game/rpg/dialogue.py`, `quest.py`, `evidence.py`, `events.py`, `threat.py` |
| Mini-game | Công cụ thực hành phân tích email, URL, gói mạng và tệp đáng ngờ | `game/rpg/minigames/` |
| Kịch bản | Nội dung chiến dịch, tình huống, manh mối và lựa chọn | `game/scenario_authoring.py`, `game/data/campaigns.json` |
| API | Tài khoản, chiến dịch, phiên, quyết định, bảng xếp hạng và quản trị | `backend/app.py` |
| Dữ liệu | Tài khoản, phiên, lựa chọn, điểm và tiến độ | `backend/models.py`, `backend/database.py` |
| Nâng cấp cấu trúc dữ liệu | Lịch sử thay đổi bảng dữ liệu | `database/migrations/`, Alembic |
| Đưa game lên web | Dựng WebAssembly và các bước xuất bản | `deployment/` |
| Kiểm tra | Kiểm thử logic, giao diện, API và luồng RPG | `tests/`, `deployment/*smoke.py` |

### Luồng tin cậy khi ra quyết định

```mermaid
sequenceDiagram
    actor N as Người chơi
    participant G as Game
    participant API as Máy chủ API
    participant DB as Cơ sở dữ liệu
    N->>G: Xem bằng chứng, chọn hành động
    G->>API: Gửi mã lựa chọn và mã phiên
    API->>API: Kiểm tra đăng nhập, chủ phiên, bằng chứng
    API->>API: Tự tính điểm và bước tiếp theo
    API->>DB: Lưu lựa chọn, điểm, tiến độ
    DB-->>API: Đã lưu
    API-->>G: Trả kết quả và bài học
    G-->>N: Hiển thị phản hồi
```

Điểm quan trọng: API là bên quyết định điểm và nhánh tiếp theo; game không được tự gửi điểm để máy chủ tin theo. API còn kiểm tra quyền sở hữu phiên và dùng khóa chống ghi nhận lặp khi một quyết định bị gửi lại.

## 4. Quy mô nội dung và chấm điểm

- **5 chiến dịch**, **35 tình huống**, **105 lựa chọn**, **105 manh mối** trong dữ liệu kịch bản hiện tại.
- Mỗi tình huống có manh mối và phương án xử lý; luồng kịch bản có thể phân nhánh và có kết thúc.
- Điểm gồm 4 mặt: bảo mật thông tin (**30%**), toàn vẹn (**25%**), khả dụng (**20%**) và vệ sinh bảo mật (**25%**).
- Chỉ số được giới hạn từ 0 đến 100. Xếp hạng: **S** từ 90, **A** từ 80, **B** từ 70, **C** từ 55, thấp hơn là **D**.
- Có kiểm tra đồ thị kịch bản để phát hiện nhánh sai, tình huống không tới được hoặc kết thúc không hợp lệ.

## 5. Tài khoản, bảo mật và lưu trữ

- Tài khoản được xác thực bằng mật khẩu băm Argon2 và token JWT có hạn sử dụng.
- Hai vai trò chính: người chơi và quản trị viên. Tài khoản đăng ký công khai là người chơi; tài khoản quản trị được khởi tạo từ cấu hình môi trường.
- Cổng API hỗ trợ hồ sơ, tiến độ, bảng xếp hạng, thống kê và thao tác bật/tắt người dùng, chiến dịch, tình huống dành cho quản trị viên.
- Khi phát triển cục bộ, mặc định dùng SQLite. Cấu hình production yêu cầu PostgreSQL, khóa ký, origin được phép và thông tin khởi tạo quản trị viên.
- Alembic quản lý schema. `render.yaml` mô tả dịch vụ API; script dựng web và xuất bản Pages nằm trong `deployment/`.

## 6. Bản đồ thư mục

```text
CyberGuard/
├── game/                  Game Pygame, UI, kịch bản và RPG
│   ├── data/              Dữ liệu 5 chiến dịch
│   └── rpg/minigames/     4 mini-game điều tra
├── backend/               API, xác thực, quy tắc phiên chơi
├── database/migrations/   Lịch sử cấu trúc cơ sở dữ liệu
├── deployment/            Dựng WebAssembly, xuất bản, kiểm tra trình duyệt
├── tests/                 Kiểm thử tự động
├── docs/                  Sơ đồ kiến trúc và mô tả API
├── assets/                Hình ảnh dùng chung
├── UI_screen/             Tư liệu thiết kế giao diện
└── reports/               Báo cáo dự án và kết quả công việc
```

## 7. Trạng thái có thể kết luận từ mã nguồn

| Hạng mục | Kết luận sau khi rà soát |
|---|---|
| Game máy tính | Có mã nguồn Pygame CE và luồng chiến dịch/điều tra |
| Chơi trên trình duyệt | Có cấu hình và script dựng Pygbag/WebAssembly; cần URL API HTTPS khi dựng bản triển khai |
| API và lưu trữ | Có FastAPI, SQLAlchemy, Alembic; SQLite cho local và cấu hình bắt buộc PostgreSQL khi production |
| Nội dung | Dữ liệu có 5 chiến dịch, 35 tình huống, 105 lựa chọn và 105 manh mối |
| Chế độ RPG | Có hệ thống đi cảnh, nhiệm vụ, hội thoại, NPC, bằng chứng và 4 mini-game |
| Kiểm thử | Có nhiều bộ test và script kiểm tra trình duyệt; báo cáo này không chạy lại test nên không xác nhận kết quả mới nhất |
| Phát hành công khai | Có cấu hình/script triển khai; trong mã nguồn đã rà soát không thấy bằng chứng xác nhận game/API hiện có URL công khai đang hoạt động |

**Lưu ý về báo cáo cũ:** `PROJECT_REPORT.md` trước đây mô tả game chủ yếu là mô phỏng máy trạm và ghi trạng thái/điểm test theo một lần chạy cũ. Bản này thay thế phần tổng quan đó. Muốn biết test hiện tại có chạy qua hay không, cần chạy test riêng và ghi nhận log của lần chạy mới.

## 8. Cách chạy thử trên máy cá nhân

Cần Python 3.12 và cài dependencies từ `dev-requirements.txt`. Tạo `.env` từ `.env.example` và đặt `SECRET_KEY` riêng trước khi dùng đăng nhập cục bộ.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r dev-requirements.txt
Copy-Item .env.example .env
```

Mở một cửa sổ PowerShell để chạy API:

```powershell
alembic upgrade head
uvicorn backend.app:app --host 127.0.0.1 --port 8001
```

Mở cửa sổ khác để chạy game:

```powershell
python game\main.py
```

API có tài liệu tương tác tại `http://127.0.0.1:8001/docs`. Nếu muốn chơi bản trình duyệt cục bộ, xem hướng dẫn trong `README.md` và dùng script `deployment/build_web.py`.

## 9. Việc còn cần làm để người khác chơi online

1. Cấp/cấu hình PostgreSQL production và các biến môi trường bí mật.
2. Đưa API lên hosting, cấu hình HTTPS và origin của website.
3. Dựng game WebAssembly với `GAME_API_URL` trỏ tới API HTTPS.
4. Xuất bản thư mục web lên static hosting.
5. Mở URL công khai để kiểm tra đăng nhập, chơi một nhiệm vụ, lưu kết quả và đọc bảng xếp hạng.

**Kết luận dễ nhớ:** Phần sản phẩm và đường triển khai đã có trong dự án; bước phát hành chỉ được coi là hoàn tất sau khi URL công khai hoạt động và được kiểm tra đầu cuối.
