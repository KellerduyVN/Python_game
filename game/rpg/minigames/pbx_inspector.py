"""PBX / VoIP Inspector mini-game for CD-03.

Features 4 distinct investigative areas:
A. Incoming Call Details & Audio/Transcript Log
B. SIP Routing Trace (Caller ID Spoofing analysis via SIP From & Trunk)
C. Identity Verification & Executive Schedule Dossier (Cross-check out-of-band)
D. Incident Response Handling & Verification Actions
"""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class PbxVoipInspector:
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.tab: str = "incoming"  # "incoming", "sip_trace", "schedule", "verify"
        self.detected_spoofing: bool = False
        self.checked_schedule: bool = False
        self.chosen_verification_action: str | None = None
        self.extracted_clues: set[str] = set()
        self.score: int = 0
        self.score_rank: str = "N/A"
        self.submitted: bool = False
        self._clickables: list[tuple[pygame.Rect, Callable[[], None]]] = []

        # Incoming Call Data
        self.call_data = {
            "caller_id": "+84 24 3999 8888 (Số hiển thị trên màn hình)",
            "claimed_identity": "Phó Tổng Giám Đốc NexaTech",
            "time": "10:15 AM",
            "duration": "02:34",
            "status": "Đã ghi âm & bóc tách lời thoại",
            "urgency": "Tối khẩn: Đòi 500 triệu đồng và mã OTP trong 15 phút!"
        }

        # SIP Routing Trace Fields
        self.sip_trace = [
            ("SIP Call-ID:", "NX-2026-00182-VOIP"),
            ("SIP From Header:", "<sip:+842439998888@sip.freepbx-relay.org> [NGHI VẤN!]"),
            ("SIP To Header:", "<sip:reception@nexatech.vn>"),
            ("P-Asserted-Identity:", "None (Không có chữ ký xác thực nhà mạng PSTN)"),
            ("SIP Trunk Cổng Vào:", "Unknown External Trunk (relay.voip-cloud-transit.net)"),
            ("Máy chủ chuyển tiếp:", "185.192.110.42 (Hạ tầng FreePBX công cộng ở Đông Âu)"),
            ("Trạng thái thẩm định:", "CALLER ID SPOOFING — Số hiển thị là nội bộ nhưng nguồn SIP từ nước ngoài!")
        ]

        # Executive Schedule Dossier
        self.schedule_info = [
            ("LÃNH ĐẠO:", "Phó Tổng Giám Đốc NexaTech"),
            ("LỊCH TRÌNH:", "Chuyến bay VN384 (Hà Nội → Tokyo Narita)"),
            ("THỜI GIAN:", "09:30 AM — 16:00 PM (Đang bay trên không phận quốc tế)"),
            ("LIÊN LẠC:", "Chế độ máy bay (Không thể nghe gọi di động thông thường)"),
            ("TÀI CHÍNH ERP:", "0 đề xuất chuyển tiền phát sinh trong ngày")
        ]

        # Clues
        self.clues = [
            {
                "id": "EV-CD03-VISHING-SPOOFING",
                "display_label": "Bằng chứng Tấn công Mạo danh & Caller ID Spoofing",
                "detail": "Kẻ tấn công sử dụng SIP Trunk ngoài để giả mạo đầu số nội bộ +84 24 3999 8888 trong khi lãnh đạo đang trên chuyến bay.",
                "signal": "CRITICAL",
                "app": "PBX Voice",
                "category": "SOCIAL ENGINEERING"
            },
            {
                "id": "impersonation_vishing_log",
                "display_label": "Bản ghi Cuộc gọi Mạo danh Lãnh đạo",
                "detail": "Cuộc gọi tạo áp lực chuyển 500 triệu đồng và đòi mã OTP khẩn.",
                "signal": "CRITICAL",
                "app": "PBX Voice",
                "category": "SOCIAL ENGINEERING"
            },
            {
                "id": "impersonation_caller_id_spoof",
                "display_label": "Nhật ký Tổng đài NexaPhone (Caller ID Giả mạo)",
                "detail": "SIP From trỏ ra FreePBX chuyển tiếp từ nước ngoài thay vì gateway nội bộ.",
                "signal": "CRITICAL",
                "app": "PBX Voice",
                "category": "SOCIAL ENGINEERING"
            },
            {
                "id": "impersonation_schedule_proof",
                "display_label": "Lịch trình Đối chiếu Chéo của Ban Điều Hành",
                "detail": "Phó TGĐ đang trên chuyến bay VN384 không thể gọi điện thoại.",
                "signal": "CRITICAL",
                "app": "Executive Calendar",
                "category": "CROSS VERIFY"
            }
        ]

    def open(self):
        self.is_open = True
        self.tab = "incoming"

    def close(self):
        self.is_open = False

    def _cycle_tab(self):
        order = ["incoming", "sip_trace", "schedule", "verify"]
        idx = order.index(self.tab) if self.tab in order else 0
        self.tab = order[(idx + 1) % len(order)]

    def flag_spoofing(self):
        self.detected_spoofing = True

    flag_spoof = flag_spoofing
    verify_flight = lambda self: self.mark_schedule_checked()

    @property
    def trace_flagged_spoof(self) -> bool:
        return self.detected_spoofing

    @property
    def schedule_verified_flight(self) -> bool:
        return self.checked_schedule

    def mark_schedule_checked(self):
        self.checked_schedule = True

    def select_action(self, action_id: str):
        self.chosen_verification_action = action_id

    def calculate_score(self) -> int:
        pts = 0
        if self.detected_spoofing:
            pts += 30
        if self.checked_schedule:
            pts += 30

        if self.chosen_verification_action in ("out_of_band", "block_and_alert"):
            pts += 40
        elif self.chosen_verification_action == "ask_employee_code":
            pts += 20
        elif self.chosen_verification_action == "transfer_first":
            pts -= 40

        pts = max(0, min(100, pts))
        self.score = pts
        if pts >= 90:
            self.score_rank = "S"
        elif pts >= 80:
            self.score_rank = "A"
        elif pts >= 65:
            self.score_rank = "B"
        elif pts >= 50:
            self.score_rank = "C"
        else:
            self.score_rank = "F"
        return pts

    def finalize_verification(self):
        self.calculate_score()
        self.submitted = True
        ev = next((c for c in self.clues if c["id"] == "EV-CD03-VISHING-SPOOFING"), self.clues[0])
        for c in self.clues:
            self.extracted_clues.add(c["id"])
        if self.on_evidence_found:
            self.on_evidence_found(ev)

    finalize_investigation = finalize_verification

    def extract_clue(self, index: int):
        """Backward compatibility for existing automated tests."""
        if 0 <= index < len(self.clues):
            c = self.clues[index]
            self.extracted_clues.add(c["id"])
            if self.on_evidence_found:
                self.on_evidence_found(c)

    def _register_click(self, rect: pygame.Rect, callback: Callable[[], None]):
        self._clickables.append((rect, callback))

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.is_open:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.close()
                return True
            elif event.key == pygame.K_TAB:
                self._cycle_tab()
                return True
            elif event.key in (pygame.K_1, pygame.K_KP1):
                if self.tab == "verify":
                    self.select_action("out_of_band")
                else:
                    self.tab = "incoming"
                return True
            elif event.key in (pygame.K_2, pygame.K_KP2):
                if self.tab == "verify":
                    self.select_action("ask_employee_code")
                else:
                    self.tab = "sip_trace"
                return True
            elif event.key in (pygame.K_3, pygame.K_KP3):
                if self.tab == "verify":
                    self.select_action("transfer_first")
                else:
                    self.tab = "schedule"
                return True
            elif event.key in (pygame.K_4, pygame.K_KP4):
                self.tab = "verify"
                return True
            elif event.key == pygame.K_SPACE:
                if self.tab == "sip_trace":
                    self.flag_spoofing()
                elif self.tab == "schedule":
                    self.mark_schedule_checked()
                elif self.tab == "verify":
                    if self.submitted:
                        self.close()
                    elif self.chosen_verification_action:
                        self.finalize_verification()
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.tab == "verify":
                    if self.submitted:
                        self.close()
                    elif self.chosen_verification_action:
                        self.finalize_verification()
                elif self.tab == "sip_trace":
                    self.flag_spoofing()
                elif self.tab == "schedule":
                    self.mark_schedule_checked()
                else:
                    self._cycle_tab()
                return True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for rect, callback in reversed(self._clickables):
                if rect.collidepoint(mx, my):
                    callback()
                    return True
            return True

        return True

    def draw(self, surface: pygame.Surface, font_header: pygame.font.Font,
             font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_open:
            return

        self._clickables.clear()

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 195))
        surface.blit(dim, (0, 0))

        modal_w, modal_h = 960, 600
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((11, 20, 34, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (28, 52, 85), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title
        h_surf = font_title.render("PHÂN TÍCH TỔNG ĐÀI PBX & TRUY VẾT VISHING (VOIP FORENSICS)", True, COLOR_CYAN)
        surface.blit(h_surf, (modal_x + 24, modal_y + 18))

        # Close [X] Button
        close_rect = pygame.Rect(modal_x + 920, modal_y + 12, 28, 28)
        pygame.draw.rect(surface, (20, 32, 50), close_rect, border_radius=4)
        x_txt = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self._register_click(close_rect, self.close)

        # Tab Bar
        tabs = [
            ("incoming", "1. Chi Tiết Cuộc Gọi"),
            ("sip_trace", "2. Định Tuyến SIP"),
            ("schedule", "3. Lịch Trình Lãnh Đạo"),
            ("verify", "4. Xác Minh Đa Kênh")
        ]
        for i, (tab_id, label) in enumerate(tabs):
            tab_rect = pygame.Rect(modal_x + 24 + i * 225, modal_y + 55, 215, 34)
            is_active = (self.tab == tab_id)
            pygame.draw.rect(surface, (18, 30, 48) if is_active else (12, 20, 32), tab_rect, border_radius=4)
            pygame.draw.rect(surface, COLOR_CYAN if is_active else (25, 42, 68), tab_rect, width=1, border_radius=4)
            t_col = COLOR_WHITE if is_active else COLOR_MUTED
            t_surf = font_body.render(label, True, t_col)
            surface.blit(t_surf, t_surf.get_rect(center=tab_rect.center))
            self._register_click(tab_rect, lambda tid=tab_id: setattr(self, "tab", tid))

        content_box = pygame.Rect(modal_x + 24, modal_y + 98, modal_w - 48, 480)
        pygame.draw.rect(surface, (14, 22, 36), content_box, border_radius=6)
        pygame.draw.rect(surface, (24, 40, 64), content_box, width=1, border_radius=6)

        if self.tab == "incoming":
            self._draw_incoming(surface, content_box, font_title, font_body)
        elif self.tab == "sip_trace":
            self._draw_sip_trace(surface, content_box, font_title, font_body)
        elif self.tab == "schedule":
            self._draw_schedule(surface, content_box, font_title, font_body)
        elif self.tab == "verify":
            self._draw_verify(surface, content_box, font_title, font_body)

    def _draw_incoming(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("THÔNG TIN BẢN GHI CUỘC GỌI ĐẾN (INCOMING CALL METADATA)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        labels_map = {
            "caller_id": "SỐ GỌI ĐẾN:",
            "claimed_identity": "DANH XƯNG:",
            "time": "THỜI ĐIỂM:",
            "duration": "THỜI LƯỢNG:",
            "status": "TÌNH TRẠNG:",
            "urgency": "MỨC ĐỘ KHẨN:"
        }

        y = box.y + 46
        for k, v in self.call_data.items():
            lbl = labels_map.get(k, f"{k.upper()}:")
            surface.blit(f_title.render(lbl, True, COLOR_MUTED), (box.x + 30, y))
            surface.blit(f_title.render(v, True, COLOR_AMBER if "khẩn" in v or "8888" in v else COLOR_WHITE), (box.x + 200, y))
            y += 30

        pygame.draw.line(surface, (28, 48, 76), (box.x + 20, y + 6), (box.right - 20, y + 6), 1)
        y += 18

        surface.blit(f_body.render("TRÍCH ĐOẠN LỜI THOẠI ĐƯỢC BÓC TÁCH TỰ ĐỘNG (CALL TRANSCRIPT):", True, COLOR_CYAN), (box.x + 30, y))
        y += 26
        transcript = [
            "“Trang đó phải không? Tôi là Phó Tổng Giám Đốc đây! Tôi đang ngồi với đối tác lớn.”",
            "“Có một khoản thanh toán mật 500 triệu đồng cần chuyển gấp trước 10:30 để hoàn tất hợp đồng.”",
            "“Kế toán đi vắng cả rồi. Cô vào hệ thống duyệt chi ngay, tôi sẽ gửi mã OTP qua tin nhắn.”",
            "“Tuyệt đối KHÔNG ĐƯỢC GỌI LẠI hỏi linh tinh hay báo kế toán làm lộ thông tin mật!”",
            "“Nếu chậm trễ làm hỏng hợp đồng chiến lược này, cô sẽ bị đình chỉ công tác ngay hôm nay!”"
        ]
        for line in transcript:
            col = COLOR_RED if "đình chỉ" in line or "500 triệu" in line or "KHÔNG ĐƯỢC" in line else COLOR_WHITE
            surface.blit(f_body.render(line, True, col), (box.x + 30, y))
            y += 23

        # Button to SIP trace
        btn_next = pygame.Rect(box.right - 240, box.bottom - 42, 220, 32)
        pygame.draw.rect(surface, (18, 36, 56), btn_next, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn_next, width=1, border_radius=4)
        b_txt = f_body.render("Sang Định Tuyến SIP ▶", True, COLOR_CYAN)
        surface.blit(b_txt, b_txt.get_rect(center=btn_next.center))
        self._register_click(btn_next, lambda: setattr(self, "tab", "sip_trace"))

        hint = f_body.render("💡 Dấu hiệu Pretexting! Bấm nút bên phải để sang Tab 2 kiểm tra SIP.", True, COLOR_AMBER)
        surface.blit(hint, (box.x + 20, box.bottom - 32))

    def _draw_sip_trace(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("TRUY VẾT BẢN TIN KHỞI TẠO PHIÊN SIP (SIP ROUTING TRACE FORENSICS)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        y = box.y + 48
        for header, val in self.sip_trace:
            surface.blit(f_body.render(header, True, COLOR_CYAN), (box.x + 30, y))
            col = COLOR_RED if "NGHI VẤN" in val or "SPOOFING" in val or "FreePBX" in val else COLOR_WHITE
            surface.blit(f_body.render(val, True, col), (box.x + 220, y))
            y += 40

        # Flag Spoofing button (Widened to 580px with concise label so it never spills)
        btn_w = 580
        btn = pygame.Rect(box.x + 40, box.bottom - 65, btn_w, 44)
        is_f = self.detected_spoofing
        pygame.draw.rect(surface, (20, 40, 24) if is_f else (18, 32, 50), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if is_f else COLOR_CYAN, btn, width=1, border_radius=4)
        lbl = "✓ ĐÃ XÁC NHẬN: CALLER ID SPOOFING" if is_f else "ĐÁNH DẤU CALLER ID SPOOFING [SPACE]"
        t = f_title.render(lbl, True, COLOR_GREEN if is_f else COLOR_CYAN)
        surface.blit(t, t.get_rect(center=btn.center))
        self._register_click(btn, self.flag_spoofing)

    def _draw_schedule(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("HỒ SƠ ĐỐI CHIẾU CHÉO LỊCH TRÌNH LÃNH ĐẠO (EXECUTIVE SCHEDULE)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        y = box.y + 52
        for l, v in self.schedule_info:
            surface.blit(f_title.render(l, True, COLOR_MUTED), (box.x + 30, y))
            surface.blit(f_title.render(v, True, COLOR_AMBER if "VN384" in v or "0 đề xuất" in v else COLOR_WHITE), (box.x + 200, y))
            y += 42

        # Check button (Widened to 580px with concise label so it never spills)
        btn_w = 580
        btn = pygame.Rect(box.x + 40, box.bottom - 65, btn_w, 44)
        is_c = self.checked_schedule
        pygame.draw.rect(surface, (20, 40, 24) if is_c else (18, 32, 50), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if is_c else COLOR_CYAN, btn, width=1, border_radius=4)
        lbl = "✓ ĐÃ ĐỐI CHIẾU: ĐANG TRÊN CHUYẾN BAY" if is_c else "XÁC NHẬN MÂU THUẪN LỊCH TRÌNH [SPACE]"
        t = f_title.render(lbl, True, COLOR_GREEN if is_c else COLOR_CYAN)
        surface.blit(t, t.get_rect(center=btn.center))
        self._register_click(btn, self.mark_schedule_checked)

    def _draw_verify(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("QUY TRÌNH XÁC MINH KÊNH ĐỘC LẬP (OUT-OF-BAND VERIFICATION)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        actions = [
            ("out_of_band", "1. Tạm dừng & Gọi lại số nội bộ đã lưu trong danh bạ (Khuyến nghị) [Phím 1]"),
            ("ask_employee_code", "2. Yêu cầu người gọi đọc mã nhân viên để kiểm tra [Phím 2]"),
            ("transfer_first", "3. Chuyển tiền trước rồi xác minh sau để tránh đình chỉ [Phím 3]")
        ]
        y = box.y + 52
        for aid, label in actions:
            r = pygame.Rect(box.x + 24, y, box.w - 48, 46)
            is_sel = (self.chosen_verification_action == aid)
            pygame.draw.rect(surface, (24, 38, 60) if is_sel else (14, 20, 32), r, border_radius=4)
            pygame.draw.rect(surface, COLOR_CYAN if is_sel else (26, 42, 66), r, width=1, border_radius=4)
            surface.blit(f_body.render(label, True, COLOR_CYAN if is_sel else COLOR_WHITE), (r.x + 14, r.y + 12))
            self._register_click(r, lambda a=aid: self.select_action(a))
            y += 54

        # Score & Summary
        res_box = pygame.Rect(box.x + 24, box.y + 225, box.w - 48, 135)
        pygame.draw.rect(surface, (18, 28, 44), res_box, border_radius=6)
        pygame.draw.rect(surface, (30, 50, 80), res_box, width=1, border_radius=6)

        surface.blit(f_body.render(f"Trạng thái điều tra: Spoofing={self.detected_spoofing} | Lịch trình={self.checked_schedule} | Hành động={self.chosen_verification_action or 'Chưa chọn'}", True, COLOR_WHITE), (res_box.x + 16, res_box.y + 14))

        if self.submitted:
            surface.blit(f_title.render(f"ĐIỂM ĐÁNH GIÁ: {self.score}/100  ·  XẾP HẠNG: {self.score_rank}", True, COLOR_GREEN if self.score >= 80 else COLOR_AMBER), (res_box.x + 16, res_box.y + 50))
            surface.blit(f_body.render("ĐÃ XÁC LẬP BẰNG CHỨNG: EV-CD03-VISHING-SPOOFING!", True, COLOR_CYAN), (res_box.x + 16, res_box.y + 82))
        else:
            surface.blit(f_body.render("Đối chiếu SIP Trace, Lịch trình lãnh đạo và chọn hành động rồi bấm nút bên dưới.", True, COLOR_MUTED), (res_box.x + 16, res_box.y + 56))

        # Finalize button (Widened to 740px with balanced padding to ensure 0% text spill and enable instant close when submitted)
        btn_w = 740
        btn_sub = pygame.Rect(box.x + (box.w - btn_w) // 2, box.y + 372, btn_w, 52)
        can_sub = bool(self.chosen_verification_action and not self.submitted)
        pygame.draw.rect(surface, (0, 110, 140) if (can_sub or self.submitted) else (22, 34, 52), btn_sub, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.submitted else (COLOR_CYAN if can_sub else (35, 55, 85)), btn_sub, width=2, border_radius=6)
        lbl = "ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]" if self.submitted else "XÁC NHẬN BÁO CÁO VISHING & THU THẬP BẰNG CHỨNG [ENTER]"
        b_txt = f_title.render(lbl, True, COLOR_WHITE if (can_sub or self.submitted) else COLOR_MUTED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_sub.center))

        if can_sub:
            self._register_click(btn_sub, self.finalize_verification)
        elif self.submitted:
            self._register_click(btn_sub, self.close)
