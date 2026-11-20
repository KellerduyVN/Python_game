"""Wi-Fi Spectrum Scanner & Interactive Packet Analyzer for CD-04.

Features 2 integrated forensic tools:
Tool 1: Wi-Fi Spectrum Scanner (BSSID, RSSI, Channel, WPA3 vs Open rogue AP)
Tool 2: Interactive Packet Analyzer (Wireshark-like filtering, packet details, ASCII cleartext payload)
"""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class PacketAnalyzer:
    """Wi-Fi Spectrum & Packet Analyzer for CD-04."""
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.tab: str = "spectrum"  # "spectrum", "packets", "payload", "remediation"
        self.selected_ap_idx: int = 1  # default to AP-02
        self.selected_packet_idx: int = 4  # default to HTTP POST
        self.current_filter: str = "all"  # "all", "http", "post"
        self.flagged_rogue_ap: bool = False
        self.flagged_cleartext_payload: bool = False
        self.chosen_remediation: str | None = None
        self.extracted_clues: set[str] = set()
        self.score: int = 0
        self.score_rank: str = "N/A"
        self.submitted: bool = False
        self._clickables: list[tuple[pygame.Rect, Callable[[], None]]] = []

        # AP Survey Data
        self.access_points = [
            {
                "id": "AP-01",
                "ssid": "NexaTech_Guest",
                "bssid": "00:1A:2B:3C:4D:5E",
                "rssi": "-65 dBm (Tiêu chuẩn)",
                "channel": "6 (2.4 GHz)",
                "security": "WPA3-Enterprise (802.1X)",
                "status": "Approved (Hạ tầng hợp lệ NexaTech)",
                "is_rogue": False,
                "notes": "Điểm phát sóng chính thức được IT quản lý qua Wireless Controller."
            },
            {
                "id": "AP-02",
                "ssid": "NexaTech_Guest",
                "bssid": "00:14:22:01:23:45",
                "rssi": "-30 dBm (Sóng cực mạnh)",
                "channel": "11 (2.4 GHz)",
                "security": "Open (Không có mã hóa/mật khẩu)",
                "status": "Unknown (Điểm phát lạ / Evil Twin AP)",
                "is_rogue": True,
                "notes": "Kẻ tấn công mang thiết bị phát Wi-Fi giả vào sảnh để dụ nạn nhân kết nối!"
            }
        ]

        # Packets List
        self.all_packets = [
            {"no": 1, "time": "0.001", "src": "10.10.10.25", "dst": "8.8.8.8", "proto": "DNS", "info": "Standard query 0x12a4 A training-portal.nexatech.local", "is_post": False},
            {"no": 2, "time": "0.024", "src": "8.8.8.8", "dst": "10.10.10.25", "proto": "DNS", "info": "Standard query response 0x12a4 A 10.10.10.50", "is_post": False},
            {"no": 3, "time": "0.045", "src": "10.10.10.25", "dst": "10.10.10.50", "proto": "TCP", "info": "49152 → 80 [SYN] Seq=0 Win=64240 Len=0", "is_post": False},
            {"no": 4, "time": "0.050", "src": "10.10.10.50", "dst": "10.10.10.25", "proto": "TCP", "info": "80 → 49152 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0", "is_post": False},
            {"no": 5, "time": "0.082", "src": "10.10.10.25", "dst": "10.10.10.50", "proto": "HTTP", "info": "POST /api/v1/auth/login HTTP/1.1 (application/x-www-form-urlencoded)", "is_post": True},
            {"no": 6, "time": "0.095", "src": "10.10.10.50", "dst": "10.10.10.25", "proto": "HTTP", "info": "HTTP/1.1 200 OK (text/json)", "is_post": False},
            {"no": 7, "time": "0.140", "src": "10.10.10.25", "dst": "142.250.200.46", "proto": "TLSv1.3", "info": "Client Hello (SNI=www.google.com)", "is_post": False},
            {"no": 8, "time": "0.180", "src": "10.10.10.25", "dst": "10.10.10.50", "proto": "TCP", "info": "49152 → 80 [ACK] Seq=458 Ack=210 Win=64030", "is_post": False}
        ]

        # Clues
        self.clues = [
            {
                "id": "packet_plaintext_credential",
                "display_label": "Mật khẩu truyền dưới dạng Plaintext qua HTTP",
                "detail": "Bắt được gói tin POST mang payload 'user=minh.test&pass=DemoPass123' trên mạng Wi-Fi không có WPA3/VPN.",
                "signal": "CRITICAL",
                "app": "Wi-Fi Analyzer",
                "category": "NETWORK DEFENSE"
            },
            {
                "id": "packet_rogue_bssid",
                "display_label": "Điểm phát BSSID Giả mạo (Evil Twin AP)",
                "detail": "BSSID 00:14:22:01:23:45 phát tên 'NexaTech_Guest' với tín hiệu lạ, không thuộc danh sách hạ tầng AP hợp lệ của SOC.",
                "signal": "CRITICAL",
                "app": "Wi-Fi Analyzer",
                "category": "NETWORK DEFENSE"
            },
            {
                "id": "EV-CD04-EVIL-TWIN-CLEARTEXT",
                "display_label": "Bằng chứng Evil Twin AP & Lộ Mật Khẩu HTTP",
                "detail": "Điểm phát BSSID 00:14:22:01:23:45 giả mạo mạng khách NexaTech và bắt lén mật khẩu qua giao thức HTTP không mã hóa.",
                "signal": "CRITICAL",
                "app": "Wi-Fi Analyzer",
                "category": "NETWORK DEFENSE"
            }
        ]

    def open(self):
        self.is_open = True
        self.tab = "spectrum"

    def close(self):
        self.is_open = False

    def _cycle_tab(self):
        order = ["spectrum", "packets", "payload", "remediation"]
        idx = order.index(self.tab) if self.tab in order else 0
        self.tab = order[(idx + 1) % len(order)]

    def flag_rogue(self):
        self.flagged_rogue_ap = True

    def flag_payload(self):
        self.flagged_cleartext_payload = True

    def set_filter(self, filter_name: str):
        self.current_filter = filter_name

    def select_remediation(self, rem_id: str):
        self.chosen_remediation = rem_id

    def calculate_score(self) -> int:
        pts = 0
        if self.flagged_rogue_ap:
            pts += 30
        if self.flagged_cleartext_payload:
            pts += 30

        if self.chosen_remediation == "disconnect_and_vpn":
            pts += 40
        elif self.chosen_remediation == "stop_data":
            pts += 20
        elif self.chosen_remediation == "keep_using_strong_ap":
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

    def finalize_analysis(self):
        self.calculate_score()
        self.submitted = True
        ev = next((c for c in self.clues if c["id"] == "EV-CD04-EVIL-TWIN-CLEARTEXT"), self.clues[0])
        for c in self.clues:
            self.extracted_clues.add(c["id"])
        if self.on_evidence_found:
            self.on_evidence_found(ev)

    finalize_investigation = finalize_analysis

    def extract_clue(self, index: int):
        if 0 <= index < len(self.clues):
            c = self.clues[index]
            self.extracted_clues.add(c["id"])
            if self.on_evidence_found:
                self.on_evidence_found(c)

    def _register_click(self, rect: pygame.Rect, callback: Callable[[], None]):
        self._clickables.append((rect, callback))

    def _get_filtered_packets(self):
        if self.current_filter == "http":
            return [p for p in self.all_packets if p["proto"] == "HTTP"]
        elif self.current_filter == "post":
            return [p for p in self.all_packets if p["is_post"]]
        return self.all_packets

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
                if self.tab == "remediation":
                    self.select_remediation("disconnect_and_vpn")
                elif self.tab == "spectrum":
                    self.selected_ap_idx = 0
                elif self.tab == "packets":
                    self.set_filter("all")
                else:
                    self.tab = "spectrum"
                return True
            elif event.key in (pygame.K_2, pygame.K_KP2):
                if self.tab == "remediation":
                    self.select_remediation("stop_data")
                elif self.tab == "spectrum":
                    self.selected_ap_idx = 1
                elif self.tab == "packets":
                    self.set_filter("http")
                else:
                    self.tab = "packets"
                return True
            elif event.key in (pygame.K_3, pygame.K_KP3):
                if self.tab == "remediation":
                    self.select_remediation("keep_using_strong_ap")
                elif self.tab == "packets":
                    self.set_filter("post")
                else:
                    self.tab = "payload"
                return True
            elif event.key in (pygame.K_4, pygame.K_KP4):
                self.tab = "remediation"
                return True
            elif event.key == pygame.K_SPACE:
                if self.tab == "spectrum":
                    self.flag_rogue()
                elif self.tab == "payload":
                    self.flag_payload()
                elif self.tab == "remediation":
                    if self.submitted:
                        self.close()
                    elif self.chosen_remediation:
                        self.finalize_analysis()
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.tab == "remediation":
                    if self.submitted:
                        self.close()
                    elif self.chosen_remediation:
                        self.finalize_analysis()
                elif self.tab == "spectrum":
                    self.flag_rogue()
                elif self.tab == "payload":
                    self.flag_payload()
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
        bg.fill((10, 18, 30, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (25, 48, 75), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_GREEN, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title
        h_surf = font_title.render("KHẢO SÁT WI-FI & BẮT GÓI TIN MẠNG (PACKET SNIFFER FORENSICS)", True, COLOR_GREEN)
        surface.blit(h_surf, (modal_x + 24, modal_y + 18))

        # Close [X] Button
        close_rect = pygame.Rect(modal_x + 920, modal_y + 12, 28, 28)
        pygame.draw.rect(surface, (20, 32, 50), close_rect, border_radius=4)
        x_txt = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self._register_click(close_rect, self.close)

        # Tab Bar
        tabs = [
            ("spectrum", "1. Khảo Sát AP"),
            ("packets", "2. Bắt Gói Tin"),
            ("payload", "3. Payload ASCII"),
            ("remediation", "4. Biện Pháp Xử Lý")
        ]
        for i, (tab_id, label) in enumerate(tabs):
            tab_rect = pygame.Rect(modal_x + 24 + i * 225, modal_y + 55, 215, 34)
            is_active = (self.tab == tab_id)
            pygame.draw.rect(surface, (18, 30, 48) if is_active else (12, 20, 32), tab_rect, border_radius=4)
            pygame.draw.rect(surface, COLOR_GREEN if is_active else (25, 42, 68), tab_rect, width=1, border_radius=4)
            t_col = COLOR_WHITE if is_active else COLOR_MUTED
            t_surf = font_body.render(label, True, t_col)
            surface.blit(t_surf, t_surf.get_rect(center=tab_rect.center))
            self._register_click(tab_rect, lambda tid=tab_id: setattr(self, "tab", tid))

        content_box = pygame.Rect(modal_x + 24, modal_y + 98, modal_w - 48, 480)
        pygame.draw.rect(surface, (14, 22, 36), content_box, border_radius=6)
        pygame.draw.rect(surface, (24, 40, 64), content_box, width=1, border_radius=6)

        if self.tab == "spectrum":
            self._draw_spectrum(surface, content_box, font_title, font_body)
        elif self.tab == "packets":
            self._draw_packets(surface, content_box, font_title, font_body)
        elif self.tab == "payload":
            self._draw_payload(surface, content_box, font_title, font_body)
        elif self.tab == "remediation":
            self._draw_remediation(surface, content_box, font_title, font_body)

    def _draw_spectrum(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_body.render("DANH SÁCH ĐIỂM TRUY CẬP WI-FI (Space để gắn cờ Rogue):", True, COLOR_CYAN), (box.x + 16, box.y + 14))

        y = box.y + 44
        for i, ap in enumerate(self.access_points):
            r = pygame.Rect(box.x + 16, y, 480, 95)
            is_sel = (self.selected_ap_idx == i)
            pygame.draw.rect(surface, (20, 36, 58) if is_sel else (14, 22, 34), r, border_radius=4)
            border_c = COLOR_RED if ap["is_rogue"] else COLOR_GREEN
            pygame.draw.rect(surface, border_c if is_sel else (28, 48, 76), r, width=1, border_radius=4)

            surface.blit(f_title.render(f"SSID: {ap['ssid']}", True, COLOR_WHITE), (r.x + 16, r.y + 10))
            surface.blit(f_title.render(ap["id"], True, border_c), (r.right - 80, r.y + 10))
            surface.blit(f_body.render(f"BSSID (MAC): {ap['bssid']}", True, COLOR_AMBER if ap["is_rogue"] else COLOR_MUTED), (r.x + 16, r.y + 36))
            surface.blit(f_body.render(f"Sóng (RSSI): {ap['rssi']}  ·  Kênh: {ap['channel']}", True, COLOR_MUTED), (r.x + 16, r.y + 56))
            surface.blit(f_body.render(f"Bảo mật: {ap['security']}", True, COLOR_RED if "Open" in ap["security"] else COLOR_GREEN), (r.x + 16, r.y + 74))
            self._register_click(r, lambda idx=i: setattr(self, "selected_ap_idx", idx))
            y += 110

        # Right pane
        p_x = box.x + 515
        p_y = box.y + 14
        p_rect = pygame.Rect(p_x, p_y, box.w - 530, 450)
        pygame.draw.rect(surface, (16, 26, 42), p_rect, border_radius=6)
        pygame.draw.rect(surface, (28, 48, 78), p_rect, width=1, border_radius=6)

        sel_ap = self.access_points[self.selected_ap_idx]
        surface.blit(f_body.render(f"PHÂN TÍCH KỸ THUẬT: {sel_ap['id']}", True, COLOR_CYAN), (p_x + 16, p_y + 14))

        rows = [
            ("SSID Tên Mạng:", sel_ap["ssid"]),
            ("BSSID Địa Chỉ Vật Lý:", sel_ap["bssid"]),
            ("Mức Sóng Đo Được:", sel_ap["rssi"]),
            ("Chuẩn Mã Hóa:", sel_ap["security"]),
            ("Trạng Thái Hồ Sơ:", sel_ap["status"])
        ]
        yy = p_y + 44
        for l, v in rows:
            surface.blit(f_body.render(l, True, COLOR_MUTED), (p_x + 16, yy))
            surface.blit(f_title.render(v, True, COLOR_RED if "Open" in v or "Unknown" in v else COLOR_WHITE), (p_x + 16, yy + 18))
            yy += 42

        surface.blit(f_body.render("ĐÁNH GIÁ CHUYÊN MÔN SOC:", True, COLOR_AMBER), (p_x + 16, yy + 8))
        for idx, line in enumerate(wrap_text(sel_ap["notes"], f_body, p_rect.w - 32)):
            surface.blit(f_body.render(line, True, COLOR_MUTED), (p_x + 16, yy + 30 + idx * 20))

        # Flag button - using f_body so label fits generously inside 350px hitbox
        btn = pygame.Rect(p_x + 16, p_rect.bottom - 54, p_rect.w - 32, 42)
        is_f = self.flagged_rogue_ap
        pygame.draw.rect(surface, (20, 40, 24) if is_f else (48, 20, 20), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if is_f else COLOR_RED, btn, width=1, border_radius=4)
        lbl = "✓ ĐÃ XÁC NHẬN: EVIL TWIN ROGUE AP" if is_f else "ĐÁNH DẤU AP NÀY LÀ EVIL TWIN [SPACE]"
        t = f_body.render(lbl, True, COLOR_GREEN if is_f else COLOR_WHITE)
        surface.blit(t, t.get_rect(center=btn.center))
        self._register_click(btn, self.flag_rogue)

    def _draw_packets(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_body.render("BỘ LỌC HIỂN THỊ (DISPLAY FILTER):", True, COLOR_CYAN), (box.x + 20, box.y + 14))
        filters = [("all", "Tất cả"), ("http", "Chỉ HTTP"), ("post", "http.request.method == 'POST'")]
        for i, (f_id, f_lbl) in enumerate(filters):
            btn_f = pygame.Rect(box.x + 280 + i * 200, box.y + 10, 190, 28)
            is_active = (self.current_filter == f_id)
            pygame.draw.rect(surface, (18, 36, 56) if is_active else (12, 20, 32), btn_f, border_radius=3)
            pygame.draw.rect(surface, COLOR_CYAN if is_active else (25, 42, 68), btn_f, width=1, border_radius=3)
            col = COLOR_CYAN if is_active else COLOR_MUTED
            surface.blit(f_body.render(f_lbl, True, col), (btn_f.x + 8, btn_f.y + 6))
            self._register_click(btn_f, lambda fid=f_id: self.set_filter(fid))

        # Table Header
        t_y = box.y + 48
        cols = [("NO.", 50), ("TIME", 80), ("SOURCE", 140), ("DESTINATION", 140), ("PROTO", 80), ("INFO", 380)]
        x = box.x + 20
        for h, w in cols:
            surface.blit(f_title.render(h, True, COLOR_WHITE), (x, t_y))
            x += w
        pygame.draw.line(surface, (28, 48, 76), (box.x + 20, t_y + 24), (box.right - 20, t_y + 24), 1)

        # Packet Rows
        displayed = self._get_filtered_packets()
        y = t_y + 28
        for p in displayed:
            r = pygame.Rect(box.x + 16, y, box.w - 32, 32)
            is_sel = (self.selected_packet_idx == (p["no"] - 1))
            bg_c = (20, 36, 58) if is_sel else ((16, 24, 38) if p["is_post"] else (12, 18, 28))
            pygame.draw.rect(surface, bg_c, r, border_radius=3)
            if is_sel:
                pygame.draw.rect(surface, COLOR_CYAN, r, width=1, border_radius=3)

            col = COLOR_AMBER if p["is_post"] else (COLOR_CYAN if p["proto"] == "HTTP" else COLOR_MUTED)
            px = box.x + 20
            surface.blit(f_body.render(str(p["no"]), True, col), (px, y + 6)); px += 50
            surface.blit(f_body.render(p["time"], True, col), (px, y + 6)); px += 80
            surface.blit(f_body.render(p["src"], True, col), (px, y + 6)); px += 140
            surface.blit(f_body.render(p["dst"], True, col), (px, y + 6)); px += 140
            surface.blit(f_title.render(p["proto"], True, col), (px, y + 6)); px += 80
            surface.blit(f_body.render(p["info"][:44], True, col), (px, y + 6))
            self._register_click(r, lambda pno=p["no"]: setattr(self, "selected_packet_idx", pno - 1))
            y += 36

        # Button to Payload
        btn_next = pygame.Rect(box.right - 240, box.bottom - 42, 220, 32)
        pygame.draw.rect(surface, (18, 36, 56), btn_next, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn_next, width=1, border_radius=4)
        b_txt = f_body.render("Sang Payload ASCII ▶", True, COLOR_CYAN)
        surface.blit(b_txt, b_txt.get_rect(center=btn_next.center))
        self._register_click(btn_next, lambda: setattr(self, "tab", "payload"))

        hint = f_body.render("💡 Hãy bấm gói tin số 5 (HTTP POST) rồi sang Tab 3 để đọc dữ liệu bị lộ!", True, COLOR_AMBER)
        surface.blit(hint, (box.x + 20, box.bottom - 32))

    def _draw_payload(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("PHÂN TÍCH NỘI DUNG GÓI TIN HTTP POST (ASCII & HEX PAYLOAD DECODE)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        p_lines = [
            "POST /api/v1/auth/login HTTP/1.1",
            "Host: training-portal.nexatech.local:80",
            "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Content-Type: application/x-www-form-urlencoded",
            "Content-Length: 48",
            "Connection: keep-alive",
            "",
            "[PAYLOAD DỮ LIỆU ĐĂNG NHẬP TRUYỀN DẠNG TRẦN (CLEARTEXT):]",
            "  username=minh.test&password=DemoPass123&client_id=web_guest",
            "",
            "ĐÁNH GIÁ SOC: Kẻ tấn công trên mạng Wi-Fi Open dễ dàng bắt trọn tài khoản và mật khẩu",
            "của nhân viên vì dịch vụ sử dụng giao thức HTTP (cổng 80) không được mã hóa TLS/HTTPS!"
        ]
        y = box.y + 52
        for line in p_lines:
            col = COLOR_RED if "password=" in line or "CLEARTEXT" in line or "cổng 80" in line else COLOR_WHITE
            surface.blit(f_body.render(line, True, col), (box.x + 30, y))
            y += 23

        # Flag button (Widened to 680px to safely enclose full Vietnamese label without overflow)
        btn = pygame.Rect(box.x + (box.w - 680) // 2, box.bottom - 65, 680, 46)
        is_f = self.flagged_cleartext_payload
        pygame.draw.rect(surface, (20, 40, 24) if is_f else (48, 20, 20), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if is_f else COLOR_RED, btn, width=1, border_radius=4)
        lbl = "✓ ĐÃ XÁC NHẬN: MẬT KHẨU BỊ LỘ TRUYỀN QUA HTTP" if is_f else "ĐÁNH DẤU DỮ LIỆU ĐĂNG NHẬP KHÔNG MÃ HÓA [SPACE]"
        t = f_title.render(lbl, True, COLOR_GREEN if is_f else COLOR_RED)
        surface.blit(t, t.get_rect(center=btn.center))
        self._register_click(btn, self.flag_payload)

    def _draw_remediation(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("BIỆN PHÁP KHẮC PHỤC SỰ CỐ MẠNG KHÔNG DÂY (REMEDIATION)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        opts = [
            ("disconnect_and_vpn", "1. Ngắt kết nối mạng lạ, chuyển sang mạng WPA3 và kích hoạt VPN (Khuyến nghị) [Phím 1]"),
            ("stop_data", "2. Dừng trao đổi dữ liệu rồi xác minh với IT nội bộ [Phím 2]"),
            ("keep_using_strong_ap", "3. Tiếp tục dùng mạng mạnh nhất (-30dBm) vì có trang đăng nhập đẹp [Phím 3]")
        ]
        y = box.y + 52
        for rid, label in opts:
            r = pygame.Rect(box.x + 24, y, box.w - 48, 46)
            is_sel = (self.chosen_remediation == rid)
            pygame.draw.rect(surface, (24, 38, 60) if is_sel else (14, 20, 32), r, border_radius=4)
            pygame.draw.rect(surface, COLOR_GREEN if is_sel else (26, 42, 66), r, width=1, border_radius=4)
            surface.blit(f_body.render(label, True, COLOR_GREEN if is_sel else COLOR_WHITE), (r.x + 14, r.y + 12))
            self._register_click(r, lambda r_id=rid: self.select_remediation(r_id))
            y += 54

        # Score & Summary
        res_box = pygame.Rect(box.x + 24, box.y + 225, box.w - 48, 135)
        pygame.draw.rect(surface, (18, 28, 44), res_box, border_radius=6)
        pygame.draw.rect(surface, (30, 50, 80), res_box, width=1, border_radius=6)

        surface.blit(f_body.render(f"Trạng thái điều tra: Phát hiện Rogue AP={self.flagged_rogue_ap} | Bắt gói Plaintext={self.flagged_cleartext_payload} | Biện pháp={self.chosen_remediation or 'Chưa chọn'}", True, COLOR_WHITE), (res_box.x + 16, res_box.y + 14))

        if self.submitted:
            surface.blit(f_title.render(f"ĐIỂM ĐÁNH GIÁ: {self.score}/100  ·  XẾP HẠNG: {self.score_rank}", True, COLOR_GREEN if self.score >= 80 else COLOR_AMBER), (res_box.x + 16, res_box.y + 50))
            surface.blit(f_body.render("ĐÃ XÁC LẬP BẰNG CHỨNG: EV-CD04-EVIL-TWIN-CLEARTEXT!", True, COLOR_CYAN), (res_box.x + 16, res_box.y + 82))
        else:
            surface.blit(f_body.render("Đối chiếu AP, lọc gói tin và chọn biện pháp rồi bấm nút bên dưới.", True, COLOR_MUTED), (res_box.x + 16, res_box.y + 56))

        # Finalize button (Widened to 720px so label fits with generous padding)
        btn_sub = pygame.Rect(box.x + (box.w - 720) // 2, box.y + 372, 720, 52)
        can_sub = bool(self.chosen_remediation and not self.submitted)
        pygame.draw.rect(surface, (0, 110, 140) if (can_sub or self.submitted) else (22, 34, 52), btn_sub, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.submitted else (COLOR_GREEN if can_sub else (35, 55, 85)), btn_sub, width=2, border_radius=6)
        lbl = "ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]" if self.submitted else "XÁC NHẬN BÁO CÁO WI-FI & THU THẬP BẰNG CHỨNG [ENTER]"
        b_txt = f_title.render(lbl, True, COLOR_WHITE if (can_sub or self.submitted) else COLOR_MUTED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_sub.center))

        if can_sub:
            self._register_click(btn_sub, self.finalize_analysis)
        elif self.submitted:
            self._register_click(btn_sub, self.close)
