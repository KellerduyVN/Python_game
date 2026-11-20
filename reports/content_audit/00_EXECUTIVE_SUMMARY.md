# BÁO CÁO TỔNG QUAN KIỂM TOÁN NỘI DUNG 5 CHIẾN DỊCH (EXECUTIVE SUMMARY)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh kiểm toán:** `feature/rpg-2.0`  
**Ngày lập báo cáo:** 21/11/2026  
**Phạm vi kiểm toán:** Nội dung giáo dục, cốt truyện, NPC, đối thoại, nhiệm vụ, bằng chứng, minigames và cơ chế gameplay của toàn bộ 5 chiến dịch (CD-01, CD-02, CD-03, CD-04, CD-05).  
**Nguyên tắc thực hiện:** Kiểm toán độc lập (Independent Audit), KHÔNG sửa code, KHÔNG can thiệp nội dung, căn cứ trên bằng chứng thực tế từ mã nguồn và trải nghiệm người dùng.

---

## 1. KẾT LUẬN TỔNG QUAN VÀ BẢN CHẤT VẤN ĐỀ

Qua quá trình rà soát chi tiết mã nguồn (`game/rpg/scene.py`, `game/rpg/minigames/`, `game/scenarios.py`, `game/data/campaigns.json`, `game/scenario_authoring.py`) và chạy thử nghiệm gameplay thực tế, nhóm kiểm toán đưa ra kết luận cốt lõi:

> **Hệ thống CyberGuard hiện tại có một khung kỹ thuật (technical engine) vận hành ổn định và đạt chuẩn 80/80 test, nhưng nội dung gameplay đang gặp vấn đề nghiêm trọng về tính rập khuôn (formulaic repetition), chiều sâu điều tra nông (shallow investigation), và sự mất cân bằng lớn giữa các chiến dịch.**

Người chơi chưa cảm nhận được 5 tình huống an ninh mạng độc lập có tính thách thức trí tuệ, mà thực chất đang trải nghiệm **cùng một công thức tuyến tính được lặp lại 5 lần**:
1. Nói chuyện với NPC số 1 (chọn 1-2 câu thoại định sẵn).
2. Chạy tới vật thể (Prop) hoặc NPC số 2.
3. Bấm phím `[E]` để nhận bằng chứng tự động (hoặc mở modal bấm 1-2 nút định sẵn).
4. Nhấn phím `[D]` để mở bảng quyết định.
5. Luôn chọn phương án đầu tiên (Review/Safe Action) để đạt hạng S tuyệt đối và hoàn thành màn chơi.

---

## 2. BẢNG TỔNG HỢP ĐIỂM SỐ VÀ PHÂN LOẠI CHẤT LƯỢNG

Thang điểm 100 được áp dụng độc lập cho từng chiến dịch theo 8 tiêu chí chuẩn mực:
- **C1: Cốt truyện & bối cảnh** (15 điểm)
- **C2: Tính khác biệt** (15 điểm)
- **C3: NPC & hội thoại** (15 điểm)
- **C4: Nhiệm vụ & objective** (15 điểm)
- **C5: Gameplay & tương tác** (15 điểm)
- **C6: Bằng chứng & tính logic** (10 điểm)
- **C7: Kiến thức an ninh mạng** (10 điểm)
- **C8: Nhịp độ & trải nghiệm** (5 điểm)

| Chiến dịch | Mã | Chủ đề chuyên môn | Điểm tổng (/100) | Xếp loại chất lượng | Đề xuất định hướng |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Chiếc Email Bí Ẩn** | **CD-01** | Email Phishing & Spoofing | **82 / 100** | Khá (Good Baseline) | **REWORK / REFINE** (Giữ làm chuẩn) |
| **Tài Khoản Bị Đe Dọa** | **CD-02** | Credential Leak & MFA Fatigue | **58 / 100** | Yếu (Weak Identity) | **REWRITE** (Viết lại lớn) |
| **Kẻ Giả Danh** | **CD-03** | Social Engineering & Pretexting | **48 / 100** | Không đạt (Incomplete) | **REWRITE** (Viết lại từ đầu) |
| **Mạng Wi-Fi Nguy Hiểm** | **CD-04** | Evil Twin AP & Network Sniffing | **61 / 100** | Yếu (Shallow Mechanics) | **REWORK / EXPAND** (Thiết kế lại) |
| **Khủng Hoảng Dữ Liệu** | **CD-05** | Ransomware & Incident Response | **52 / 100** | Yếu (Rushed / 15s clear) | **REWRITE** (Viết lại từ đầu) |
| **ĐIỂM TRUNG BÌNH TOÀN HỆ THỐNG** | | | **60.2 / 100** | **TRUNG BÌNH YẾU** | **CẦN TÁI THIẾT KẾ NỘI DUNG TOÀN DIỆN** |

---

## 3. CÁC LỖI NỘI DUNG VÀ KIẾN TRÚC NGHIÊM TRỌNG NHẤT

### 3.1. Lỗi "Công cụ không khớp chủ đề" (Tool-Theme Mismatch) trong CD-02
- **Thực tế:** CD-02 mang tên "TÀI KHOẢN BỊ ĐE DỌA" với bối cảnh rò rỉ mật khẩu trên Dark Web và tấn công làm phiền MFA (MFA Fatigue).
- **Nghịch lý Gameplay:** Người chơi được giao nhiệm vụ đến bàn làm việc SOC mở công cụ `UrlScanner` để soi tên miền Homograph/Punycode (`nexаtech.vn`). Hoàn toàn **không có bất kỳ công cụ nào để điều tra rò rỉ mật khẩu, không có tra cứu hash mật khẩu, không có nhật ký đăng nhập IAM hay phân tích tài khoản bị thỏa hiệp**. Chủ đề rò rỉ tài khoản bị biến tướng thành một bài kiểm tra URL thứ hai sau CD-01.

### 3.2. Lỗi "Biến mất Minigame" (Absent Gameplay) trong CD-03
- **Thực tế:** CD-03 về tấn công mạo danh (Social Engineering / Vishing).
- **Nghịch lý Gameplay:** Đây là chiến dịch duy nhất **hoàn toàn không có bất kỳ minigame hoặc giao diện điều tra số nào**. Người chơi chỉ đi từ vị trí $x=100$ gặp Trang ở $x=450$, sau đó chạy sang bàn lễ tân nhấn [E] (nhận 1 thông báo toast), chạy sang trạm xác minh nhấn [E] (nhận thêm 1 toast), rồi bấm phím [D] để chiến thắng. Thời gian hoàn thành chưa tới 20 giây mà không cần tư duy hay suy luận logic.

### 3.3. Lỗi "Tốc độ tên lửa" (Rushed Pacing / 15s Clear) trong CD-05
- **Thực tế:** CD-05 là trận đánh trùm cuối (Final Incident Response) về mã độc tống tiền Ransomware nguy hiểm đe dọa toàn bộ máy chủ doanh nghiệp.
- **Nghịch lý Gameplay:** Người chơi vào phòng server, gặp Huy nói 2 câu thoại, đi sang Tủ Rack 1 nhấn [E] mở `MalwareSandbox`. Trong hộp thoại Sandbox, người chơi bấm **đúng 1 nút "Cách ly tệp"** thì hệ thống tự động nhét cả 2 bằng chứng vào túi và bật thông báo mở bảng quyết định. Toàn bộ cuộc khủng hoảng dữ liệu quy mô doanh nghiệp kết thúc sau chưa đầy 15 giây.

### 3.4. Sự trùng lặp cấu trúc mẫu công nghiệp trong Chế độ Mô phỏng Cổ điển (Classical Simulation)
- Qua kiểm toán tệp `game/scenario_authoring.py` và `game/data/campaigns.json`, phát hiện cả 35 kịch bản (7 kịch bản $\times$ 5 chiến dịch) được sinh tự động theo **một khuôn mẫu định sẵn**:
  - Mọi kịch bản đều có 3 nguồn bằng chứng cố định là: `NexaMail`, `Trình duyệt`, `Trung tâm bảo mật` (kể cả chiến dịch Wi-Fi và Ransomware!).
  - Mọi kịch bản trong cùng một chiến dịch đều có chung 3 nhãn hành động (Safe, Contain, Risky) lặp đi lặp lại qua 7 màn chơi.
  - Cấu trúc đồ thị chuyển tiếp (DAG) của cả 5 chiến dịch giống nhau 100%.

---

## 4. KHUYẾN NGHỊ ĐỊNH HƯỚNG VÀ THỨ TỰ ƯU TIÊN

1. **Giữ nguyên CD-01 làm mốc tham chiếu chuẩn (Baseline Anchor):** CD-01 có mạch truyện hợp lý, công cụ phân tích Email Header có tính tương tác cao và có sự chuyển cảnh từ Văn phòng sang Phòng Máy chủ tạo được sự hồi hộp. Cần giữ lại và nâng cấp tính suy luận.
2. **Viết lại từ đầu CD-03 và CD-05 (Priority 1):**
   - CD-03 cần một công cụ âm thanh/nhật ký đàm thoại VoIP (Audio Forensics) hoặc cây đối thoại phân nhánh điều tra thực sự để người chơi tự vạch trần kẻ mạo danh.
   - CD-05 cần một quy trình Incident Response bài bản: nhận diện mã độc -> cô lập mạng VLAN -> phân tích tệp dump bộ nhớ/tiến trình -> khôi phục từ bản sao lưu ngoại tuyến sạch (Clean Backup).
3. **Tái cấu trúc CD-02 và CD-04 (Priority 2):**
   - CD-02 phải có giao diện điều tra tài khoản người dùng (IAM Console / Credential Audit) thay vì dùng ké `UrlScanner`.
   - CD-04 cần mở rộng bảng phân tích gói tin (`PacketAnalyzer`) để người chơi tự lọc bộ lọc Wireshark (ví dụ: `http.request.method == "POST"`) thay vì chỉ hiển thị bảng tĩnh.

*(Chi tiết kiểm toán từng chiến dịch và giải pháp tái thiết kế được trình bày trong các báo cáo từ 01 đến 09).*
