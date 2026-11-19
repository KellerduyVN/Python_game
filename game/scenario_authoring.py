"""Authoring source for the shipped Vietnamese campaign and branching scenario data."""
from __future__ import annotations

import json
from pathlib import Path

CAMPAIGN_SPECS = [
    {
        "id": "phishing", "code": "CD-01", "title": "CHIẾC EMAIL BÍ ẨN", "category": "PHISHING",
        "subtitle": "Lần theo dấu vết trước khi một cú nhấp chuột mở cửa cho kẻ lạ.",
        "story": "Một thư mời họp bất thường xuất hiện trong hộp thư NexaTech. Đội SOC cần xác minh nguồn gửi, bảo vệ thông tin đăng nhập và ngăn chiến dịch lan tới đồng nghiệp.",
        "objective": "Nhận diện thư giả mạo, bảo toàn thông tin đăng nhập và báo cáo đúng quy trình.",
        "safe": "Báo cáo thư và chặn miền giả mạo", "contain": "Xác minh qua kênh nội bộ rồi cô lập thư",
        "risky": "Mở liên kết để tự kiểm tra", "safe_effect": {"confidentiality": 2, "integrity": 1, "availability": 0, "hygiene": 3},
        "contain_effect": {"confidentiality": 1, "integrity": 1, "availability": -1, "hygiene": 2}, "domain": "thư điện tử giả mạo",
        "stages": [
            ("Lời mời họp khẩn", "Một lời mời họp mang danh ban điều hành yêu cầu xem ngay tài liệu lương thưởng.", ["Tên miền giống thương hiệu nhưng thừa ký tự", "Liên kết rút gọn che địa chỉ đích", "Thời hạn 15 phút tạo áp lực bất thường"]),
            ("Đường dẫn sau nút Xem tài liệu", "Một đồng nghiệp chuyển tiếp liên kết và hỏi liệu trang đăng nhập có đáng tin.", ["Tên miền đích mới đăng ký ngoài NexaTech", "Chứng chỉ không khớp tên tổ chức", "Địa chỉ yêu cầu mật khẩu và mã MFA cùng lúc"]),
            ("Người gửi có vẻ quen", "Thư trả lời đến từ một địa chỉ gần giống quản lý trực tiếp, nhưng chuỗi thư không khớp.", ["Địa chỉ Reply-To khác địa chỉ From", "Máy chủ gửi không thuộc miền công ty", "Chữ ký DKIM không hợp lệ"]),
            ("Dấu vết đăng nhập", "Nhật ký mô phỏng ghi nhận một tài khoản đã nhập mật khẩu lên trang giả lập.", ["Đăng nhập phát sinh từ vị trí lạ", "Trang giả mạo lưu thông tin vừa nhập", "Phiên hợp lệ vẫn đang hoạt động trên thiết bị công ty"]),
            ("Cô lập chiến dịch", "Các hộp thư khác bắt đầu nhận cùng mẫu thư với tiêu đề khác nhau.", ["Mẫu URL xuất hiện ở nhiều hộp thư", "Một máy trạm tải tệp HTML đáng ngờ", "Cổng thư có chức năng thu hồi theo miền"]),
            ("Thông báo cho người bị ảnh hưởng", "SOC cần phối hợp với người nhận và bộ phận hỗ trợ trước khi khôi phục quyền truy cập.", ["Có ba người dùng mở thư", "Một người dùng báo cáo trước khi nhấp", "Trưởng nhóm cần bản tóm tắt sự cố"]),
            ("Báo cáo kết thúc", "Nhóm tổng hợp bằng chứng để ngăn biến thể của chiến dịch quay lại.", ["Nhật ký máy chủ lưu dấu thời gian", "Danh sách miền có thể chặn tập trung", "Bài học cần chia sẻ toàn công ty"]),
        ],
    },
    {
        "id": "account", "code": "CD-02", "title": "TÀI KHOẢN BỊ ĐE DỌA", "category": "ACCOUNT SECURITY",
        "subtitle": "Khôi phục quyền kiểm soát mà không khóa nhầm người dùng hợp lệ.",
        "story": "Một tài khoản nhân sự phát sinh đăng nhập trái vùng địa lý và liên tục bị yêu cầu xác thực. SOC phải chặn chiếm quyền, giữ bằng chứng và khôi phục truy cập an toàn.",
        "objective": "Bảo vệ bí mật xác thực, thu hồi phiên lạ và khôi phục MFA đáng tin cậy.",
        "safe": "Thu hồi phiên lạ và đặt lại thông tin xác thực", "contain": "Xác minh chủ tài khoản qua quản lý rồi giới hạn phiên",
        "risky": "Chấp thuận yêu cầu MFA để dừng thông báo", "safe_effect": {"confidentiality": 2, "integrity": 2, "availability": 1, "hygiene": 3},
        "contain_effect": {"confidentiality": 1, "integrity": 1, "availability": -1, "hygiene": 2}, "domain": "bảo vệ tài khoản",
        "stages": [
            ("Đăng nhập từ nơi lạ", "Bảng điều khiển nhận phiên đăng nhập từ quốc gia người dùng chưa từng tới.", ["Địa chỉ IP thuộc dịch vụ lưu trữ ẩn danh", "Thiết bị không nằm trong danh mục đã đăng ký", "Mật khẩu đúng nhưng vị trí và giờ đăng nhập bất thường"]),
            ("Mật khẩu bị tái sử dụng", "Nhân viên xác nhận đã dùng cùng mật khẩu trên một dịch vụ bên ngoài.", ["Dấu vân tay mật khẩu trùng nguồn rò rỉ công khai", "Tài khoản có quyền truy cập dữ liệu nhân sự", "Lần đổi mật khẩu gần nhất đã quá lâu"]),
            ("MFA bị làm phiền", "Điện thoại người dùng liên tục nhận yêu cầu phê duyệt mà họ không khởi tạo.", ["Mười hai yêu cầu MFA trong hai phút", "Người dùng xác nhận không đăng nhập", "Thông báo có nút từ chối và báo cáo"]),
            ("Thu hồi phiên bị chiếm", "SOC có thể đăng xuất tất cả phiên hoặc chỉ phiên đáng ngờ.", ["Hai phiên đang hoạt động từ hai thiết bị", "Phiên lạ vừa truy cập thư nội bộ", "Hệ thống hỗ trợ thu hồi token tức thời"]),
            ("Khôi phục yếu tố xác thực", "Tài khoản cần thiết lập lại MFA sau khi danh tính được xác minh.", ["Mã dự phòng đã từng được tải xuống", "Bộ phận hỗ trợ có quy trình xác minh hai người", "Thiết bị mới chưa được đăng ký"]),
            ("Kiểm tra quyền truy cập", "Nhóm rà soát dữ liệu nào đã bị xem trong thời gian phiên lạ còn hiệu lực.", ["Có lần xuất danh sách nhân viên", "Nhật ký cho thấy một tệp đã được mở", "Phạm vi quyền có thể thu hẹp"]),
            ("Đóng sự cố tài khoản", "Chủ tài khoản đã xác minh danh tính và cần hướng dẫn phòng ngừa tái diễn.", ["Mật khẩu mới là duy nhất và dài", "MFA chống lừa đảo đã kích hoạt", "Các phiên cũ đã bị vô hiệu hóa"]),
        ],
    },
    {
        "id": "impersonation", "code": "CD-03", "title": "KẺ GIẢ DANH", "category": "SOCIAL ENGINEERING",
        "subtitle": "Xác minh yêu cầu cấp bách qua một kênh độc lập.",
        "story": "Một người tự xưng là lãnh đạo đề nghị gửi mã OTP và xử lý khoản thanh toán kín. Nhóm cần làm chậm yêu cầu, xác minh danh tính và bảo vệ người gọi khỏi áp lực.",
        "objective": "Không chia sẻ OTP, kiểm tra yêu cầu đặc quyền và lưu bằng chứng đúng cách.",
        "safe": "Từ chối chia sẻ mã và gọi lại số nội bộ đã xác thực", "contain": "Tạm giữ yêu cầu và nhờ quản lý xác minh độc lập",
        "risky": "Đọc OTP để xác nhận nhanh danh tính", "safe_effect": {"confidentiality": 2, "integrity": 2, "availability": 1, "hygiene": 3},
        "contain_effect": {"confidentiality": 1, "integrity": 2, "availability": -1, "hygiene": 2}, "domain": "lừa đảo giả danh",
        "stages": [
            ("Cuộc gọi từ ban điều hành", "Người gọi nói đang họp kín và yêu cầu giữ bí mật với phần còn lại của nhóm.", ["Số gọi đến không có trong danh bạ nội bộ", "Giọng nói quen thuộc không chứng minh danh tính", "Yêu cầu bỏ qua quy trình phê duyệt"]),
            ("Mã OTP trong tin nhắn", "Người gọi đề nghị đọc mã vừa được gửi tới điện thoại của nhân viên.", ["Mã OTP được gửi khi nhân viên không đăng nhập", "Thông báo ghi rõ không chia sẻ mã", "Người gọi tạo cảm giác hậu quả sẽ xảy ra ngay"]),
            ("Yêu cầu thanh toán kín", "Một email từ địa chỉ gần giống giám đốc yêu cầu chuyển phí cho nhà cung cấp mới.", ["Tài khoản nhận tiền mới được tạo hôm nay", "Quy trình yêu cầu hai người duyệt", "Nội dung thúc ép bỏ qua bước gọi xác minh"]),
            ("Xác minh người yêu cầu", "Nhóm cần kiểm tra yêu cầu qua danh bạ nội bộ thay vì trả lời trực tiếp tin nhắn.", ["Số máy lẻ chính thức có trong thư mục", "Tin nhắn yêu cầu dùng kênh cá nhân", "Lịch họp cho thấy lãnh đạo đang ở nơi khác"]),
            ("Bảo vệ đồng nghiệp", "Nhân viên lễ tân cũng nhận được cuộc gọi có cùng kịch bản giả danh.", ["Hai phòng ban nhận cùng một câu chuyện", "Người gọi hỏi sơ đồ báo cáo", "Có kênh cảnh báo SOC dành cho toàn công ty"]),
            ("Thu thập bằng chứng", "Tin nhắn thoại và email cần được lưu mà không chuyển tiếp thông tin nhạy cảm.", ["Tiêu đề thư có mã Message-ID", "Bản ghi cuộc gọi cần hạn chế người truy cập", "Nhật ký lưu thời điểm yêu cầu OTP"]),
            ("Chốt quy trình xác minh", "Nhóm chuẩn hóa cách phản hồi các yêu cầu đặc quyền khẩn cấp.", ["Danh bạ nội bộ được cập nhật", "Phê duyệt hai người đã được áp dụng", "Nhân viên cần kịch bản từ chối lịch sự"]),
        ],
    },
    {
        "id": "wifi", "code": "CD-04", "title": "MẠNG WI-FI NGUY HIỂM", "category": "NETWORK DEFENSE",
        "subtitle": "Phân biệt điểm truy cập giả và giữ dữ liệu trên đường truyền an toàn.",
        "story": "Nhân viên làm việc ngoài văn phòng thấy hai mạng cùng tên NexaGuest. Một thiết bị đăng nhập được sau khi kết nối mạng lạ; SOC phải bảo vệ phiên và xác minh thiết bị.",
        "objective": "Tránh điểm truy cập giả, dùng VPN và giảm rủi ro khi kết nối ngoài văn phòng.",
        "safe": "Ngắt mạng lạ và kết nối qua VPN đã xác thực", "contain": "Dừng trao đổi dữ liệu rồi xác minh điểm truy cập với IT",
        "risky": "Tiếp tục dùng mạng mạnh nhất vì có trang đăng nhập", "safe_effect": {"confidentiality": 3, "integrity": 1, "availability": 1, "hygiene": 3},
        "contain_effect": {"confidentiality": 2, "integrity": 1, "availability": -1, "hygiene": 2}, "domain": "mạng không dây công cộng",
        "stages": [
            ("Hai điểm phát cùng tên", "Tại quán cà phê xuất hiện hai mạng NexaGuest với cường độ tín hiệu khác nhau.", ["BSSID của một mạng chưa đăng ký", "Nhân viên quán không biết ai quản lý mạng", "Điểm phát lạ vừa được bật gần đây"]),
            ("Cổng đăng nhập bất thường", "Một trang yêu cầu email công ty và mật khẩu để truy cập Wi-Fi miễn phí.", ["Chứng chỉ TLS không thuộc NexaTech", "Trang đăng nhập yêu cầu mật khẩu doanh nghiệp", "Chính sách công ty không dùng cổng này"]),
            ("Chứng chỉ bị cảnh báo", "Trình duyệt báo chứng chỉ không tin cậy khi nhân viên mở cổng nội bộ.", ["Tên miền chứng chỉ không khớp máy chủ", "Cảnh báo bị bỏ qua sẽ lộ phiên", "VPN công ty chưa kết nối"]),
            ("Phiên làm việc qua VPN", "Thiết bị có thể chuyển sang mạng di động rồi kết nối đường hầm bảo mật.", ["VPN có xác minh chứng chỉ máy chủ", "Đường hầm chưa bật tự động", "Ứng dụng nội bộ chứa dữ liệu khách hàng"]),
            ("Thiết bị gửi lưu lượng lạ", "Trung tâm giám sát nhận thấy DNS của máy trạm đi tới máy chủ chưa biết.", ["DNS phản hồi từ điểm truy cập công cộng", "Máy trạm đang có phiên đăng nhập", "Chính sách cho phép ngắt mạng từ xa"]),
            ("Đánh giá dữ liệu truyền", "SOC rà soát lưu lượng đã trao đổi trước khi cảnh báo được tạo.", ["Không thấy tệp tải lên", "Một phiên web chưa hết hạn", "Nhật ký VPN giữ được dấu thời gian"]),
            ("Cập nhật hướng dẫn di động", "Đội ngũ cần quyết định cách hỗ trợ nhân viên thường xuyên đi công tác.", ["Danh sách hotspot công ty cần kiểm tra", "VPN luôn bật có thể triển khai", "Nhân viên cần hướng dẫn xử lý chứng chỉ"]),
        ],
    },
    {
        "id": "data-crisis", "code": "CD-05", "title": "KHỦNG HOẢNG DỮ LIỆU", "category": "INCIDENT RESPONSE",
        "subtitle": "Khoanh vùng sự cố, giữ bằng chứng và khôi phục từ nguồn sạch.",
        "story": "Một máy trạm hiển thị thông báo tống tiền giả lập sau khi mở tệp đính kèm. Đội phản ứng sự cố cần ngăn lây lan, bảo toàn bằng chứng và khôi phục dịch vụ đã kiểm chứng.",
        "objective": "Cô lập an toàn, bảo toàn bằng chứng và khôi phục dữ liệu có thể xác minh.",
        "safe": "Cô lập máy qua công cụ quản trị và giữ nguyên bằng chứng", "contain": "Ngắt kết nối mạng có kiểm soát rồi báo đội ứng cứu",
        "risky": "Khởi động lại máy và xóa tệp đáng ngờ", "safe_effect": {"confidentiality": 1, "integrity": 3, "availability": 2, "hygiene": 3},
        "contain_effect": {"confidentiality": 1, "integrity": 2, "availability": 0, "hygiene": 2}, "domain": "ứng phó sự cố dữ liệu",
        "stages": [
            ("Tệp đính kèm lạ", "Một hóa đơn bất ngờ yêu cầu bật macro để xem nội dung đầy đủ.", ["Người gửi không có trong danh bạ nhà cung cấp", "Tệp yêu cầu bật macro không cần thiết", "Dấu vân tay tệp trùng cảnh báo nội bộ"]),
            ("Cảnh báo trên máy trạm", "Nhân viên nhìn thấy nhiều tệp đổi phần mở rộng và thông báo đòi tiền.", ["Tiến trình mã hóa chạy từ thư mục tạm", "Máy trạm còn kết nối mạng chia sẻ", "Công cụ EDR có lệnh cô lập máy"]),
            ("Bảo toàn hiện trường", "Nhóm có thể thu thập nhật ký trước khi thay đổi trạng thái thiết bị.", ["Bộ nhớ tạm có thể chứa dấu vết", "Tệp nhật ký chưa được sao lưu", "Khởi động lại sẽ làm mất dữ liệu dễ bay hơi"]),
            ("Khoanh vùng lây lan", "Một máy chủ tệp nhận kết nối bất thường từ máy trạm bị nhiễm.", ["Tài khoản người dùng có quyền ghi rộng", "Máy chủ có bản sao lưu tách biệt", "Chính sách cho phép chặn phân đoạn mạng"]),
            ("Thông báo và phối hợp", "Đội phản ứng cần cập nhật quản lý, pháp chế và người dùng bị ảnh hưởng.", ["Danh sách người nhận dữ liệu đã được xác định", "Kênh báo cáo sự cố an toàn đã sẵn sàng", "Thông tin công khai cần được duyệt"]),
            ("Khôi phục có kiểm chứng", "Bản sao lưu gần nhất cần được quét trước khi đưa dịch vụ trở lại.", ["Bản sao lưu ngoại tuyến có checksum", "Môi trường khôi phục đã được vá", "Tài khoản dịch vụ cần xoay vòng khóa"]),
            ("Đánh giá sau sự cố", "Dịch vụ đã ổn định và nhóm cần giảm khả năng tái diễn.", ["Nguyên nhân ban đầu là macro", "Bản vá bảo vệ đã có sẵn", "Diễn tập quy trình giúp giảm thời gian phản ứng"]),
        ],
    },
]

ROUTES = ["review", "verify", "shortcut"]


def build_payload():
    campaigns = []
    scenarios = []
    for spec in CAMPAIGN_SPECS:
        cid = spec["id"]
        campaigns.append({key: spec[key] for key in ("id", "code", "title", "category", "subtitle", "story", "objective")})
        ids = [f"{cid}-{n:02d}" for n in range(1, 8)]
        for n, (title, description, clue_texts) in enumerate(spec["stages"], 1):
            sid = ids[n - 1]
            if n == 1:
                nexts = [ids[1], ids[2], ids[1]]
            elif n in (2, 3):
                nexts = [ids[3]] * 3
            elif n == 4:
                nexts = [ids[4]] * 3
            elif n == 5:
                nexts = [ids[5], ids[5], ids[6]]
            else:
                nexts = [None] * 3
            actions = []
            for ix, (route, label) in enumerate(zip(ROUTES, (spec["safe"], spec["contain"], spec["risky"]))):
                if ix == 0:
                    effect = spec["safe_effect"]
                    consequence = f"Nhóm chọn quy trình an toàn cho tình huống «{title}». {spec['domain'].capitalize()} được xử lý có kiểm soát; bằng chứng và người dùng được bảo vệ."
                    flags = ["verified", "contained"]
                elif ix == 1:
                    effect = spec["contain_effect"]
                    consequence = f"Nhóm giảm rủi ro trong «{title}», nhưng việc xác minh thêm làm chậm một phần công việc. Tiếp tục theo dõi và ghi lại quyết định."
                    flags = ["contained"]
                else:
                    effect = {"confidentiality": -12, "integrity": -8, "availability": -5, "hygiene": -14}
                    consequence = f"Quyết định ở «{title}» tạo thêm cơ hội cho đối tượng xấu. SOC phát hiện dấu hiệu mới và phải dành nguồn lực để khắc phục."
                    flags = ["exposed"]
                actions.append({
                    "id": f"{sid}-{route}", "title": label, "description": f"Áp dụng trong tình huống: {title}",
                    "consequences": consequence, "score_effects": effect,
                    "state_changes": {"flags_add": flags, "last_route": route, "risk_delta": 0 if ix == 0 else (8 if ix == 1 else 24)},
                    "next_scenario": nexts[ix], "risk": "LOW" if ix == 0 else ("MEDIUM" if ix == 1 else "HIGH"),
                })
                if n == 5 and ix == 1:
                    actions[-1]["conditional_transitions"] = [{"required_flags": ["exposed"], "next_scenario": ids[6]}]
            clues = [{"id": f"{sid}-clue-{k}", "app": ("NexaMail" if k == 1 else ("Trình duyệt" if k == 2 else "Trung tâm bảo mật")), "title": f"{('Người gửi' if k == 1 else ('Liên kết / thiết bị' if k == 2 else 'Nhật ký SOC'))} · {title}", "detail": clue_texts[k - 1], "signal": ("WARNING" if k == 1 else ("CRITICAL" if k == 2 else "INFO"))} for k in range(1, 4)]
            scenarios.append({
                "id": sid, "campaign_id": cid, "title": title, "description": description,
                "difficulty": min(5, 1 + (n - 1) // 2), "start": n == 1, "ending": n in (6, 7),
                "preconditions": {"required_flags": []}, "clues": clues, "actions": actions,
                "learning_explanation": f"{spec['objective']} Hãy đối chiếu ít nhất hai bằng chứng trong máy trạm trước khi chọn hành động. Ưu tiên xác minh độc lập, giới hạn phạm vi ảnh hưởng và ghi lại quyết định.",
                "ending_text": (f"Kết cục {('kiểm soát tốt' if n == 6 else 'cần khắc phục')}: {spec['domain']} đã được đưa về trạng thái {'ổn định' if n == 6 else 'theo dõi tăng cường'}." if n in (6, 7) else None),
            })
    return {"version": 1, "campaigns": campaigns, "scenarios": scenarios}


if __name__ == "__main__":
    output = Path(__file__).resolve().parent / "data" / "campaigns.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(build_payload(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
