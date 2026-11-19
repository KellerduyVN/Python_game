# CYBERGUARD: DIGITAL DEFENSE — HỒ SƠ ĐÓNG GÓI DỰ ÁN GAME 2D & TÀI NGUYÊN PYGAME CE
**Phiên bản:** v1.4.2-STABLE | **Độ phân giải mục tiêu:** 1280 × 720 px (16:9 Landscape) | **Engine:** Python Pygame Community Edition (Pygame CE)

---

## 1. TỔNG QUAN HỆ THỐNG 12 MÀN HÌNH GAMEPLAY
Toàn bộ 12 màn hình giao diện đã hoàn thiện mỹ thuật, bố cục layout chuẩn Rect và bản địa hóa 100% tiếng Việt chuyên ngành an toàn thông tin:

* **Màn hình 01 (Splash Screen):** Khởi động hệ thống phòng thủ NexaTech, nạp module lõi 85%, Logo Cyber Shield Neon Cyan.
* **Màn hình 02 (Đăng Nhập Máy Trạm / Workstation Login):** Cổng xác thực danh tính chuyên viên SOC, trường email/mật khẩu, kiểm tra quy chuẩn an toàn.
* **Màn hình 03 (Menu Chính Tác Chiến / Main Menu):** Bảng điều hành chiến dịch với Mentor Linh (Senior SOC Analyst), cây lệnh và chỉ số trực chiến.
* **Màn hình 04 (Chọn Chiến Dịch / Campaign Gallery):** Thư viện 5 chiến dịch thực tế (CD-01 Phishing -> CD-05 Ransomware), mở khóa lũy tiến.
* **Màn hình 05 (Nhận Lệnh Nhiệm Vụ / Mission Briefing):** Tiếp nhận hồ sơ tình huống khẩn cấp, đối thoại chỉ đạo từ Mentor Linh, checklist mục tiêu CIA.
* **Màn hình 06 (Mô Phỏng Hệ Điều Hành / NexaTech OS Investigation):** *Gameplay cốt lõi* — Giao diện hòm thư NexaMail Client v3.2, soi header SPF/DKIM, bóc tách URL ẩn, trợ lý Mentor Linh thời gian thực.
* **Màn hình 07 (Giao Diện Quyết Định / Tactical Decision):** Phân tích dossier bằng chứng, lựa chọn 3 nhánh hành động [A / B / C] trước áp lực đếm ngược.
* **Màn hình 08 (Phản Hồi & Hệ Quả / Consequence Feedback):** Đánh giá quyết định từ Mentor Linh, viễn trắc SOC Telemetry, mở khóa chiến thuật phụ.
* **Màn hình 09 (Tổng Kết Điểm Số & Chiến Tích / Mission Results):** Đánh giá Rank S, biểu đồ 4 trụ cột An toàn (Bảo mật C, Toàn vẹn I, Khả dụng A, Vệ sinh số D), mở khóa danh hiệu & EXP.
* **Màn hình 10 (Hồ Sơ Đặc Viên & Bảng Xếp Hạng / Leaderboard):** Thẻ thông tin Đặc viên Cấp 42 Kim Cương II, bộ huy hiệu chiến đấu, Leaderboard toàn cầu / nội bộ.
* **Màn hình 11 (Admin Dashboard Quản Trị / Learning Analytics):** Thống kê đào tạo doanh nghiệp, phân tích top lỗ hổng nhận thức, công cụ xuất báo cáo ISO/IEC 27001.
* **Màn hình 12 (Cài Đặt & Hướng Dẫn Kỹ Năng / Settings & Tutorial):** 4 thẻ kỹ thuật điều tra thực chiến + Cài đặt âm thanh, scanlines CRT, đồ họa khóa 60 FPS.

---

## 2. BẢNG MÃ MÀU & DESIGN TOKENS CHUẨN (HEX & RGB CHO PYGAME)
Đã đồng bộ tuyệt đối phong cách **Tactical Cyberpunk Dark HUD**:
* **Background Deep Navy:** `#070E1D` -> `(7, 14, 29)` / `#0C1322` -> `(12, 19, 34)`
* **Surface Container / Cards:** `#0F172A` -> `(15, 23, 42)` / `#131D33` -> `(19, 29, 51)`
* **Primary Neon Cyan (Accent):** `#00D4FF` -> `(0, 212, 255)`
* **Success Safe Green:** `#10B981` -> `(16, 185, 129)`
* **Alert / Phishing Warning:** `#EF4444` -> `(239, 68, 68)`
* **Caution Amber:** `#F59E0B` -> `(245, 158, 11)`
* **Text High-Contrast:** `#FFFFFF` -> `(255, 255, 255)` / `#E2E8F0` -> `(226, 232, 240)`
* **Text Dim / Monospace:** `#64748B` -> `(100, 116, 139)` / `#94A3B8` -> `(148, 163, 184)`

---

## 3. CẤU TRÚC DỰ ÁN & STATE MACHINE GỢI Ý TRONG PYGAME CE
```python
# Cấu trúc thư mục dự án Pygame CE:
# cyberguard_game/
# ├── assets/
# │   ├── images/       # logo_shield.png, linh_mentor.png, command_center_bg.png
# │   ├── fonts/        # SpaceGrotesk-Bold.ttf, JetBrainsMono-Regular.ttf
# │   └── sfx/          # click.wav, alert.wav, success.wav, typing.wav
# ├── src/
# │   ├── scenes/       # splash.py, login.py, menu.py, campaign.py, briefing.py,
# │   │                 # os_sim.py, decision.py, feedback.py, results.py,
# │   │                 # profile.py, admin.py, settings.py
# │   ├── ui/           # button.py, card.py, modal.py, text_hud.py
# │   └── constants.py  # MÃ MÀU RGB, SCREEN_WIDTH=1280, SCREEN_HEIGHT=720
# └── main.py

from enum import Enum, auto

class GameScene(Enum):
    SPLASH = 1
    LOGIN = 2
    MAIN_MENU = 3
    CAMPAIGN_SELECT = 4
    MISSION_BRIEFING = 5
    OS_SIMULATION = 6      # Màn hình điều tra email cốt lõi
    DECISION_INTERFACE = 7 # Màn hình ra quyết định
    FEEDBACK = 8
    MISSION_RESULTS = 9
    PLAYER_PROFILE = 10
    ADMIN_DASHBOARD = 11
    SETTINGS_TUTORIAL = 12
```

---
*Dự án đã sẵn sàng bàn giao cho đội ngũ kỹ thuật triển khai trực tiếp vào mã nguồn game!*