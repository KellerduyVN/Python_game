# CYBERGUARD: DIGITAL DEFENSE — KẾ HOẠCH KIỂM THỬ TOÀN DIỆN HỆ THỐNG (SYSTEM TEST PLAN)

**Dự án:** CyberGuard: Digital Defense  
**Phiên bản:** RPG 2.0 (`feature/rpg-2.0`)  
**Ngày lập:** 20-11-2026 (ICT)  
**Tiêu chuẩn áp dụng:** ISO/IEC/IEEE 29119 Software Testing Standards  

---

## 1. MỤC TIÊU VÀ PHẠM VI KIỂM THỬ

Kế hoạch này thiết lập khung kiểm thử thực tế toàn diện cho CyberGuard:
1. Xác minh vòng đời gameplay hoàn chỉnh trên cả 5 chiến dịch (CD-01 đến CD-05).
2. Kiểm tra độ chính xác kỹ thuật của 4 mini-game điều tra số (NexaMail Forensics, URL Scanner, Packet Analyzer, Malware Sandbox).
3. Đánh giá tính toàn vẹn dữ liệu ba chiều: **Giao diện Client $\leftrightarrow$ API Backend $\leftrightarrow$ Database SQLite**.
4. Kiểm thử bảo mật (Authentication, Authorization, Data Isolation, IDOR, Input Validation) và độ ổn định (Stability, Replay, State Recovery).
5. Xác minh môi trường chạy WebAssembly (Pygbag browser runtime).

---

## 2. MA TRẬN TEST CASE CHI TIẾT

### Nhóm 1: Kiểm thử Gameplay & Nhiệm vụ RPG (GP)
| Mã Test Case | Tên Kịch Bản Kiểm Thử | Điều Kiện Đầu Vào | Kết Quả Mong Đợi |
|---|---|---|---|
| **TC-GP-01** | Khởi tạo Scene CD-01 | Chọn CD-01, bấm Bắt đầu RPG | Nhân vật spawn tại Văn phòng (x=100), Linh & Minh xuất hiện, nhiệm vụ CD-01 kích hoạt |
| **TC-GP-02** | CD-01: Tương tác Linh & Minh | Nhấn [E] nói chuyện lần lượt | Linh hướng dẫn gặp Minh; Minh phản ánh email mạo danh; mục tiêu chuyển sang máy trạm |
| **TC-GP-03** | CD-01: Khảo sát NexaMail & Cảnh báo | Mở desk_minh, thu thập 2 bằng chứng | Bằng chứng lưu vào Board; còi báo động đỏ kêu; Minh hoảng loạn; mở cửa phòng Server |
| **TC-GP-04** | CD-01: Gặp Huy & Ra Quyết Định | Chạy sang phòng Server, gặp Huy | Huy cấp log IP lạ; mở bảng quyết định; chọn phương án; hiển thị kết quả và gửi API |
| **TC-GP-05** | CD-02: Khởi tạo & Hội thoại Dark Web | CD-01 hoàn tất, chọn CD-02 | Linh cảnh báo lộ lọt mật khẩu trên diễn đàn ngầm; Minh hoảng loạn vì bị spam push MFA |
| **TC-GP-06** | CD-02: Khảo sát SOC Terminal & URL Scanner | Nhấn [E] vào bàn SOC Terminal | Mở URL Scanner; thu thập bằng chứng Punycode & SSL; mục tiêu hoàn thành; mở quyết định |
| **TC-GP-07** | CD-03: Kẻ Giả Danh (Trang & Linh) | Chọn CD-03 (Impersonation) | Gặp Trang nhận ghi âm cuộc gọi lừa đảo; gặp Linh đối chiếu chéo lịch trình bay; mở quyết định |
| **TC-GP-08** | CD-04: Mạng Wi-Fi Nguy Hiểm & Sảnh Hành Lang | Chọn CD-04 (Wi-Fi) | Spawn tại Sảnh Hành lang; Huy giải thích Evil Twin; bàn lễ tân mở Packet Analyzer; thu thập 2 bằng chứng |
| **TC-GP-09** | CD-05: Khủng Hoảng Ransomware & Tủ Máy Chủ | Chọn CD-05 (Data Crisis) | Spawn tại Phòng Server; Huy báo động LockBit; tủ rack_1 mở Sandbox; cách ly tệp; còi báo động kêu |
| **TC-GP-10** | Chuyển Phòng Hai Chiều Thông Suốt | Di chuyển qua lại giữa 3 phòng | Cửa Văn phòng $\leftrightarrow$ Server $\leftrightarrow$ Hành lang hoạt động mượt mà, vị trí spawn hợp lý |
| **TC-GP-11** | Chống Xuyên Tường & Giới Hạn Biên | Di chuyển kịch khung sang trái/phải | Collision chặn cứng ở 2 đầu phòng, không xuyên tường, camera không lệch |
| **TC-GP-12** | Khóa Chuyển Động Nhân Vật Khi Mở Cửa Sổ | Mở bất kỳ Modal, Mini-game, Dialogue | Phím A/D/Shift không làm nhân vật di chuyển khi đang đọc/thao tác |
| **TC-GP-13** | Sổ Tay Nhiệm Vụ [J] & Bảng Bằng Chứng [B] | Nhấn [J] và [B] trong game | Modal mở lên rõ ràng, chữ không tràn viền, cuộn chuột mượt mà, nhấn [ESC] đóng đúng |
| **TC-GP-14** | Chặn Ra Quyết Định Khi Thiếu Điều Kiện | Chưa thu thập đủ 2 bằng chứng | Nhấn [D] không mở quyết định; thông báo toast nhắc nhở thu thập đủ dữ liệu |
| **TC-GP-15** | Tự Động Chọn Chiến Dịch Kế Tiếp Sau Khi Hoàn Thành | Nhấn [ENTER] tại màn hình kết quả | Quay về màn hình Chiến dịch; chiến dịch tiếp theo tự động mở khóa và được chọn sẵn |

### Nhóm 2: Kiểm thử Mini-game Điều Tra Số (MG)
| Mã Test Case | Tên Kịch Bản | Kết Quả Mong Đợi |
|---|---|---|
| **TC-MG-01** | NexaMail Forensics: Chuyển Tab Header/Body | Chuyển đổi tab trơn tru, nội dung email hiển thị đúng, font tiếng Việt chuẩn |
| **TC-MG-02** | NexaMail: Thu Thập 3 Bằng Chứng | Nhấp từng nút lưu bằng chứng; không bị lưu trùng ID; hiển thị trạng thái đã lưu |
| **TC-MG-03** | URL Scanner: Phân Tích Punycode & SSL | Hiển thị URL chuyển đổi Cyrillic Punycode và chứng thư TLS Self-signed rõ ràng |
| **TC-MG-04** | URL Scanner: Lưu Bằng Chứng Độc Lập | Lưu 2 bằng chứng riêng biệt vào Evidence Board; không lỗi crash |
| **TC-MG-05** | Packet Analyzer: Bảng Gói Tin & Phân Tích | Bảng gói tin DNS/TCP/HTTP hiển thị đúng hàng cột; chi tiết payload hiển thị đỏ |
| **TC-MG-06** | Packet Analyzer: Thu Thập 2 Manh Mối | Lưu bằng chứng Plaintext HTTP và BSSID giả mạo thành công |
| **TC-MG-07** | Malware Sandbox: Metadata Tệp Độc Hại | Hiển thị hash SHA-256, đuôi kép `.pdf.exe`, kết quả cảnh báo VirusTotal |
| **TC-MG-08** | Malware Sandbox: Thao Tác Cách Ly Tệp | Bấm nút cô lập chuyển sang màu xanh; trích xuất 2 bằng chứng phân tích mã độc |

### Nhóm 3: Kiểm thử Frontend, UI & Nhập Liệu (FE)
| Mã Test Case | Tên Kịch Bản | Kết Quả Mong Đợi |
|---|---|---|
| **TC-FE-01** | Đăng ký & Đăng nhập Hợp Lệ | Nhập thông tin, kết nối máy trạm thành công, chuyển sang màn hình Menu |
| **TC-FE-02** | Nhập liệu: Paste Clipboard (Ctrl+V) | Dán được chuỗi mật khẩu/tài khoản từ clipboard ngoài vào ô nhập liệu |
| **TC-FE-03** | Nhập liệu: Bôi đen toàn bộ (Ctrl+A) | Bôi đen toàn bộ text trong ô; gõ phím mới hoặc Backspace xóa sạch ngay |
| **TC-FE-04** | Nhập liệu: Giữ phím Xóa liên tục | Kích hoạt `pygame.key.set_repeat(300, 35)`, xóa nhanh nhiều ký tự |
| **TC-FE-05** | Nhập liệu: Nút Xóa Nhanh [✕] | Click nút [✕] xóa sạch nội dung ô hiện tại |
| **TC-FE-06** | Bố cục Giao diện không Tràn Chữ | Không có hiện tượng tràn viền tại Quest Journal, HUD, Mini-games, Results |
| **TC-FE-07** | Điều hướng Bàn phím & Chuột | Hoạt động song song: Tab, Phím mũi tên, Enter, Click chuột mọi nút |
| **TC-FE-08** | Màn hình Hồ Sơ Đặc Vụ (Profile) | Hiển thị đúng Mật danh, Xếp hạng cao nhất, Điểm cao nhất, Số chiến dịch hoàn thành |
| **TC-FE-09** | Bảng Xếp Hạng Toàn Cầu (Leaderboard) | Xếp hạng người chơi theo điểm giảm dần; cập nhật ngay sau khi hoàn thành |
| **TC-FE-10** | Chuyển đổi qua lại giữa RPG và Simulation | Dữ liệu không bị ghi đè lẫn nhau, chuyển Scene sạch sẽ |

### Nhóm 4: Kiểm thử Backend API & Xác Thực (API)
| Mã Test Case | Endpoint | Phương Thức | Mục Tiêu Kiểm Thử |
|---|---|---|---|
| **TC-API-01** | `/health` | GET | Kiểm tra tình trạng hoạt động của service |
| **TC-API-02** | `/auth/register` | POST | Đăng ký tài khoản mới; kiểm tra trùng email/tên người dùng |
| **TC-API-03** | `/auth/login` | POST | Xác thực mật khẩu qua Argon2; cấp JWT Bearer token |
| **TC-API-04** | `/users/me` | GET | Trả về thông tin đặc vụ đăng nhập hiện tại; từ chối khi không có token (401) |
| **TC-API-05** | `/campaigns` | GET | Trả về danh sách 5 chiến dịch kèm trạng thái unlocked, completed, best_score |
| **TC-API-06** | `/sessions` | POST | Khởi tạo phiên chơi mới; từ chối nếu chiến dịch chưa mở khóa (403) |
| **TC-API-07** | `/sessions/{id}/inspect/{clue}` | POST | Đánh dấu manh mối đã kiểm tra trong phiên mô phỏng |
| **TC-API-08** | `/sessions/{id}/decision` | POST | Ghi nhận quyết định trong chế độ mô phỏng với Idempotency-Key |
| **TC-API-09** | `/sessions/rpg/complete` | POST | Ghi nhận kết quả hoàn thành chế độ RPG 2D; cập nhật PlayerProgress |
| **TC-API-10** | `/profile` | GET | Lấy thống kê cá nhân và huy hiệu |
| **TC-API-11** | `/leaderboard` | GET | Lấy bảng xếp hạng điểm số cao nhất |
| **TC-API-12** | `/admin/analytics` | GET | Chỉ tài khoản Admin mới được phép truy cập (403 với user thường) |

### Nhóm 5: Kiểm thử Cơ sở Dữ liệu & Toàn vẹn Dữ liệu (DB)
| Mã Test Case | Bảng Dữ Liệu | Mục Tiêu Kiểm Thử |
|---|---|---|
| **TC-DB-01** | `users` | Mật khẩu lưu dưới dạng chuỗi băm Argon2 `$argon2id$...`, không lộ plaintext |
| **TC-DB-02** | `game_sessions` | Lưu đúng `user_id`, `campaign_id`, `scores` (JSON), `completed=True`, `final_score` |
| **TC-DB-03** | `player_progress` | Cập nhật `best_score` và `completed=True` sau mỗi chiến dịch hoàn tất |
| **TC-DB-04** | `score_events` | Ghi nhận delta từng tiêu chí (confidentiality, integrity, availability, hygiene) |
| **TC-DB-05** | `player_decisions` | Lưu quyết định của người chơi kèm idempotency key |
| **TC-DB-06** | Tính Độc Lập Giữa Các User | User B đăng nhập không nhìn thấy tiến độ và điểm số của User A |
| **TC-DB-07** | Tính Bền Vững Khi Khởi Động Lại | Dữ liệu phiên và tiến độ vẫn tồn tại sau khi Restart backend và F5 trình duyệt |

### Nhóm 6: Kiểm thử Tích Hợp Đầu-Cuối (E2E)
- **E2E-01:** Vòng đời tài khoản mới (Register $\rightarrow$ Login $\rightarrow$ CD-01 $\rightarrow$ Save DB $\rightarrow$ F5 Reload $\rightarrow$ Check progress).
- **E2E-02:** Chuỗi chiến dịch tuần tự (CD-01 $\rightarrow$ CD-02 $\rightarrow$ CD-03 $\rightarrow$ CD-04 $\rightarrow$ CD-05).
- **E2E-03:** Cách ly nhiều tài khoản (Multi-tenancy isolation).
- **E2E-04:** Khả năng chịu lỗi mất mạng tạm thời (Resilience).
- **E2E-05:** F5 Reload và khôi phục phiên từ localStorage.
- **E2E-06:** Chuyển đổi qua lại giữa RPG 2D và Máy trạm Cổ điển (Simulation).

### Nhóm 7: Kiểm thử Bảo Mật & Ổn Định (SEC & STAB)
- **TC-SEC-01:** Broken Access Control / IDOR (User thường truy cập route admin hoặc session của user khác).
- **TC-SEC-02:** Client-side Score Tampering / Fake Completion (Gửi điểm tùy ý hoặc campaign chưa unlock).
- **TC-SEC-03:** JWT Signature & Expiration Validation.
- **TC-SEC-04:** SQL Injection & XSS resistance.
- **TC-STAB-01:** Chuyển đổi Scene liên tục (Menu $\leftrightarrow$ Campaign $\leftrightarrow$ RPG).
- **TC-STAB-02:** Mở/đóng liên tục các Modal và Mini-game.
- **TC-STAB-03:** Kiểm tra rò rỉ bộ nhớ (Memory leak) qua Pygame font cache.

---

## 3. TIÊU CHÍ ĐÁNH GIÁ VÀ NGHIỆM THU

- **PASS — READY FOR ACCEPTANCE:** 100% test case P0 và P1 đạt yêu cầu, không có lỗi nghiêm trọng làm tắc nghẽn luồng người chơi, toàn bộ 5 chiến dịch hoàn thành mượt mà, kết quả lưu chuẩn vào database.
- **CONDITIONAL PASS:** Các luồng cốt lõi hoạt động tốt nhưng còn một số điểm cải thiện nhỏ (P2/P3) không ảnh hưởng chức năng chính.
- **FAIL — NOT READY:** Còn lỗi P0/P1 gây crash, không thể hoàn thành nhiệm vụ hoặc mất dữ liệu.
