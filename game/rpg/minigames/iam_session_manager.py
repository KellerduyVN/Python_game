"""IAM Session Manager mini-game for CD-02.

Features 5 distinct areas:
A. Account Overview (User ID, Role, Department, Status)
B. Session Monitor (S-01 to S-04 with Tor Exit Node identification)
C. Authentication Timeline (Detection of MFA Fatigue attack)
D. Risk Analysis (IP, Geolocation, Device mismatch)
E. Security Actions (Revoke Session, Enforce Number Matching MFA, Force Reset)
"""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class IamSessionManager:
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.tab: str = "sessions"  # "overview", "sessions", "timeline", "actions"
        self.selected_session_idx: int = 2  # default to S-03
        self.revoked_sessions: set[str] = set()
        self.enforced_number_matching: bool = False
        self.forced_password_reset: bool = False
        self.extracted_clues: set[str] = set()
        self.score: int = 0
        self.score_rank: str = "N/A"
        self.submitted: bool = False

        # Account Data
        self.account_info = {
            "username": "minh.accounting",
            "user_id": "NT-ACC-021",
            "department": "Accounting (Phòng Kế Toán)",
            "role": "Staff Accountant",
            "mfa_method": "Push Notification (Mobile)",
            "status": "Active (Cảnh báo rủi ro cao)",
            "last_login": "09:41 AM (Từ thiết bị lạ)"
        }

        # Sessions List
        self.sessions = [
            {
                "id": "S-01",
                "device": "Chrome Desktop",
                "os": "Windows 11",
                "ip": "14.162.145.22 (Hà Nội, VN)",
                "time": "08:15 AM",
                "status": "Active",
                "is_malicious": False,
                "notes": "Máy trạm văn phòng NexaTech hợp lệ."
            },
            {
                "id": "S-02",
                "device": "Mobile App",
                "os": "iOS 17.4",
                "ip": "14.162.145.22 (Hà Nội, VN)",
                "time": "08:22 AM",
                "status": "Active",
                "is_malicious": False,
                "notes": "Điện thoại cá nhân của Minh đã đăng ký MDM."
            },
            {
                "id": "S-03",
                "device": "Firefox Browser",
                "os": "Linux x86_64",
                "ip": "185.220.101.5 (Tor Exit Node)",
                "time": "09:41 AM",
                "status": "Active",
                "is_malicious": True,
                "notes": "Phiên đăng nhập từ mạng ẩn danh Tor! Cần thu hồi ngay."
            },
            {
                "id": "S-04",
                "device": "Unknown Python-Client",
                "os": "Linux",
                "ip": "185.220.101.5 (Tor Exit Node)",
                "time": "09:43 AM",
                "status": "Pending MFA",
                "is_malicious": True,
                "notes": "Script tự động liên tục kích hoạt yêu cầu xác thực MFA."
            }
        ]

        # Timeline Events (MFA Fatigue Log)
        self.timeline_events = [
            ("09:41:02", "Login attempt from unknown device (Firefox/Linux - IP 185.220.101.5)", "WARNING"),
            ("09:41:03", "Password authentication SUCCESSFUL (Thông tin đăng nhập bị lộ từ Dark Web)", "CRITICAL"),
            ("09:42:15", "MFA Push notification sent to Minh's iPhone", "INFO"),
            ("09:42:20", "MFA Push DENIED by user (Minh từ chối lần 1)", "INFO"),
            ("09:43:10", "MFA Push notification sent (Tấn công dồn dập)", "WARNING"),
            ("09:44:05", "MFA Push DENIED by user (Minh từ chối lần 2)", "INFO"),
            ("09:45:00", "MFA Push notification sent (Lần thứ 12)", "CRITICAL"),
            ("09:46:22", "MFA Push notification sent (Lần thứ 18)", "CRITICAL"),
            ("09:47:50", "MFA Push notification sent (Lần thứ 25 trong 10 phút - MFA Fatigue)", "CRITICAL")
        ]

        # Clues provided upon completion
        self.clues = [
            {
                "id": "url_scanner_punycode",
                "display_label": "Cổng xác thực SSO giả mạo (Punycode)",
                "detail": "Kẻ tấn công dựng cổng SSO giả mạo kết hợp đòn tấn công MFA.",
                "signal": "CRITICAL",
                "app": "IAM Console",
                "category": "ACCOUNT SECURITY"
            },
            {
                "id": "url_scanner_ssl",
                "display_label": "Chứng chỉ xác thực giả lập",
                "detail": "Phiên truy cập từ Tor không có chữ ký số nội bộ hợp lệ.",
                "signal": "WARNING",
                "app": "IAM Console",
                "category": "ACCOUNT SECURITY"
            },
            {
                "id": "EV-CD02-ACCOUNT-COMPROMISE",
                "display_label": "Bằng chứng Xâm phạm Tài khoản & MFA Fatigue",
                "detail": "Kẻ tấn công sử dụng mật khẩu rò rỉ từ Tor IP 185.220.101.5 và spam 25 thông báo MFA để ép người dùng phê duyệt.",
                "signal": "CRITICAL",
                "app": "IAM Console",
                "category": "ACCOUNT SECURITY"
            },
            {
                "id": "account-01-mfa-fatigue",
                "display_label": "Nhật ký Spam Yêu cầu Xác thực MFA (MFA Fatigue)",
                "detail": "Hệ thống xác thực ghi nhận hơn 25 yêu cầu push notification MFA gửi liên tiếp tới máy nạn nhân.",
                "signal": "CRITICAL",
                "app": "IAM Console",
                "category": "ACCOUNT SECURITY"
            }
        ]

    def open(self):
        self.is_open = True
        self.tab = "sessions"

    def close(self):
        self.is_open = False

    def revoke_session(self, session_id: str):
        if session_id in self.revoked_sessions:
            self.revoked_sessions.remove(session_id)
        else:
            self.revoked_sessions.add(session_id)

    def toggle_number_matching(self):
        self.enforced_number_matching = not self.enforced_number_matching

    def toggle_password_reset(self):
        self.forced_password_reset = not self.forced_password_reset

    def calculate_score(self) -> int:
        pts = 0
        # 1. Correct revocation: S-03 and S-04
        if "S-03" in self.revoked_sessions:
            pts += 25
        if "S-04" in self.revoked_sessions:
            pts += 25

        # Penalty for revoking valid employee sessions
        if "S-01" in self.revoked_sessions:
            pts -= 15
        if "S-02" in self.revoked_sessions:
            pts -= 15

        # 2. Enforcing Number Matching MFA (stops push fatigue)
        if self.enforced_number_matching:
            pts += 25

        # 3. Forcing password reset due to credential leak
        if self.forced_password_reset:
            pts += 25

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

    def finalize_actions(self):
        self.calculate_score()
        self.submitted = True
        ev = next((c for c in self.clues if c["id"] == "EV-CD02-ACCOUNT-COMPROMISE"), self.clues[0])
        for c in self.clues:
            self.extracted_clues.add(c["id"])
        if self.on_evidence_found:
            self.on_evidence_found(ev)

    finalize_remediation = finalize_actions

    def extract_clue(self, index: int):
        """Backward compatibility for existing automated tests."""
        if 0 <= index < len(self.clues):
            c = self.clues[index]
            self.extracted_clues.add(c["id"])
            if self.on_evidence_found:
                self.on_evidence_found(c)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.is_open:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.close()
                return True
            elif event.key == pygame.K_UP:
                self.selected_session_idx = max(0, self.selected_session_idx - 1)
                return True
            elif event.key == pygame.K_DOWN:
                self.selected_session_idx = min(len(self.sessions) - 1, self.selected_session_idx + 1)
                return True
            elif event.key == pygame.K_SPACE and self.tab == "sessions":
                sid = self.sessions[self.selected_session_idx]["id"]
                self.revoke_session(sid)
                return True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            modal_x = (SCREEN_WIDTH - 960) // 2
            modal_y = (SCREEN_HEIGHT - 600) // 2

            # Close [X]
            if pygame.Rect(modal_x + 920, modal_y + 12, 28, 28).collidepoint(mx, my):
                self.close()
                return True

            # Tab Bar (4 tabs)
            tabs = [("sessions", "1. Quản Trị Phiên (Sessions)"), ("timeline", "2. Nhật Ký MFA Fatigue"), ("overview", "3. Hồ Sơ Tài Khoản"), ("actions", "4. Biện Pháp Khắc Phục")]
            for i, (tab_id, _) in enumerate(tabs):
                tab_rect = pygame.Rect(modal_x + 24 + i * 225, modal_y + 55, 215, 34)
                if tab_rect.collidepoint(mx, my):
                    self.tab = tab_id
                    return True

            # Tab Sessions
            if self.tab == "sessions":
                list_y = modal_y + 140
                for i, s in enumerate(self.sessions):
                    row_rect = pygame.Rect(modal_x + 24, list_y + i * 50, 530, 44)
                    if row_rect.collidepoint(mx, my):
                        self.selected_session_idx = i
                        chk = pygame.Rect(modal_x + 32, list_y + i * 50 + 10, 24, 24)
                        if chk.collidepoint(mx, my):
                            self.revoke_session(s["id"])
                        return True

                btn_rev = pygame.Rect(modal_x + 580, modal_y + 400, 340, 44)
                if btn_rev.collidepoint(mx, my):
                    sid = self.sessions[self.selected_session_idx]["id"]
                    self.revoke_session(sid)
                    return True

            # Tab Actions
            elif self.tab == "actions":
                # Toggle number matching
                r_nm = pygame.Rect(modal_x + 40, modal_y + 130, 420, 50)
                if r_nm.collidepoint(mx, my):
                    self.toggle_number_matching()
                    return True

                # Toggle password reset
                r_pr = pygame.Rect(modal_x + 40, modal_y + 200, 420, 50)
                if r_pr.collidepoint(mx, my):
                    self.toggle_password_reset()
                    return True

                # Finalize button
                btn_sub = pygame.Rect(modal_x + 280, modal_y + 490, 400, 48)
                if btn_sub.collidepoint(mx, my) and not self.submitted:
                    self.finalize_actions()
                    return True

        return True

    def draw(self, surface: pygame.Surface, font_header: pygame.font.Font,
             font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_open:
            return

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 195))
        surface.blit(dim, (0, 0))

        modal_w, modal_h = 960, 600
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((11, 19, 32, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (28, 52, 85), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_AMBER, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title
        h_surf = font_header.render("BẢNG ĐIỀU KHIỂN QUẢN TRỊ DANH TÍNH & PHIÊN (IAM SESSION MANAGER)", True, COLOR_AMBER)
        surface.blit(h_surf, (modal_x + 24, modal_y + 18))

        # Close [X]
        pygame.draw.rect(surface, (20, 32, 50), (modal_x + 920, modal_y + 12, 28, 28), border_radius=4)
        x_txt = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(x_txt, x_txt.get_rect(center=(modal_x + 934, modal_y + 26)))

        # Tab Bar
        tabs = [("sessions", "1. Quản Trị Phiên (Sessions)"), ("timeline", "2. Nhật Ký MFA Fatigue"), ("overview", "3. Hồ Sơ Tài Khoản"), ("actions", "4. Biện Pháp Khắc Phục")]
        for i, (tab_id, label) in enumerate(tabs):
            tab_rect = pygame.Rect(modal_x + 24 + i * 225, modal_y + 55, 215, 34)
            is_active = (self.tab == tab_id)
            pygame.draw.rect(surface, (18, 30, 48) if is_active else (12, 20, 32), tab_rect, border_radius=4)
            pygame.draw.rect(surface, COLOR_AMBER if is_active else (25, 42, 68), tab_rect, width=1, border_radius=4)
            t_col = COLOR_WHITE if is_active else COLOR_MUTED
            t_surf = font_title.render(label, True, t_col)
            surface.blit(t_surf, t_surf.get_rect(center=tab_rect.center))

        content_box = pygame.Rect(modal_x + 24, modal_y + 98, modal_w - 48, 480)
        pygame.draw.rect(surface, (14, 22, 36), content_box, border_radius=6)
        pygame.draw.rect(surface, (24, 40, 64), content_box, width=1, border_radius=6)

        if self.tab == "sessions":
            self._draw_sessions(surface, content_box, font_title, font_body)
        elif self.tab == "timeline":
            self._draw_timeline(surface, content_box, font_title, font_body)
        elif self.tab == "overview":
            self._draw_overview(surface, content_box, font_title, font_body)
        elif self.tab == "actions":
            self._draw_actions(surface, content_box, font_title, font_body)

    def _draw_sessions(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("DANH SÁCH PHIÊN ĐĂNG NHẬP ĐANG HOẠT ĐỘNG (SESSION MONITOR)", True, COLOR_CYAN), (box.x + 20, box.y + 14))

        list_y = box.y + 44
        for i, s in enumerate(self.sessions):
            row_rect = pygame.Rect(box.x + 16, list_y + i * 50, 520, 44)
            is_sel = (self.selected_session_idx == i)
            is_rev = (s["id"] in self.revoked_sessions)

            bg_col = (20, 36, 58) if is_sel else (14, 22, 34)
            pygame.draw.rect(surface, bg_col, row_rect, border_radius=4)
            border_col = COLOR_AMBER if is_sel else ((28, 48, 76) if not is_rev else COLOR_RED)
            pygame.draw.rect(surface, border_col, row_rect, width=1, border_radius=4)

            # Checkbox / Revoke mark
            chk_rect = pygame.Rect(box.x + 26, list_y + i * 50 + 10, 24, 24)
            pygame.draw.rect(surface, (10, 16, 26), chk_rect, border_radius=3)
            pygame.draw.rect(surface, COLOR_RED if is_rev else COLOR_MUTED, chk_rect, width=1, border_radius=3)
            if is_rev:
                chk_txt = f_title.render("✕", True, COLOR_RED)
                surface.blit(chk_txt, chk_txt.get_rect(center=chk_rect.center))

            sid_txt = f_title.render(s["id"], True, COLOR_WHITE)
            surface.blit(sid_txt, (box.x + 60, list_y + i * 50 + 12))

            dev_txt = f_body.render(f"{s['device']} ({s['os']})", True, COLOR_WHITE)
            surface.blit(dev_txt, (box.x + 120, list_y + i * 50 + 13))

            ip_col = COLOR_RED if s["is_malicious"] else COLOR_GREEN
            ip_txt = f_body.render(s["ip"], True, ip_col)
            surface.blit(ip_txt, (box.x + 320, list_y + i * 50 + 13))

        # Right pane: Detail of selected session
        pane_x = box.x + 550
        pane_y = box.y + 14
        pane_rect = pygame.Rect(pane_x, pane_y, box.w - 565, 450)
        pygame.draw.rect(surface, (16, 26, 42), pane_rect, border_radius=6)
        pygame.draw.rect(surface, (28, 48, 78), pane_rect, width=1, border_radius=6)

        sel = self.sessions[self.selected_session_idx]
        surface.blit(f_title.render(f"CHI TIẾT PHIÊN: {sel['id']}", True, COLOR_AMBER), (pane_x + 16, pane_y + 16))

        rows = [
            ("Thiết bị / OS:", f"{sel['device']} ({sel['os']})"),
            ("Địa chỉ IP:", sel["ip"]),
            ("Thời gian đăng nhập:", sel["time"]),
            ("Trạng thái hiện tại:", "ĐÃ THU HỒI (REVOKED)" if sel["id"] in self.revoked_sessions else sel["status"])
        ]
        y = pane_y + 50
        for l, v in rows:
            surface.blit(f_body.render(l, True, COLOR_MUTED), (pane_x + 16, y))
            surface.blit(f_title.render(v, True, COLOR_RED if "Tor" in v or "REVOKED" in v else COLOR_WHITE), (pane_x + 16, y + 20))
            y += 48

        surface.blit(f_title.render("PHÂN TÍCH RỦI RO SOC:", True, COLOR_CYAN), (pane_x + 16, y + 10))
        for idx, line in enumerate(wrap_text(sel["notes"], f_body, pane_rect.w - 32)):
            surface.blit(f_body.render(line, True, COLOR_MUTED), (pane_x + 16, y + 36 + idx * 20))

        # Revoke Button
        is_rev = (sel["id"] in self.revoked_sessions)
        btn_rev = pygame.Rect(pane_x + 16, pane_y + 380, pane_rect.w - 32, 44)
        pygame.draw.rect(surface, (36, 18, 24) if is_rev else (48, 24, 18), btn_rev, border_radius=4)
        pygame.draw.rect(surface, COLOR_AMBER if is_rev else COLOR_RED, btn_rev, width=1, border_radius=4)
        btn_lbl = "HỦY THU HỒI PHIÊN NÀY [SPACE]" if is_rev else "THU HỒI PHIÊN TRUY CẬP (REVOKE) [SPACE]"
        btn_surf = f_title.render(btn_lbl, True, COLOR_AMBER if is_rev else COLOR_RED)
        surface.blit(btn_surf, btn_surf.get_rect(center=btn_rev.center))

    def _draw_timeline(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("DÒNG THỜI GIAN TẤN CÔNG (AUTHENTICATION & MFA FATIGUE TIMELINE)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        y = box.y + 55
        for t, desc, lvl in self.timeline_events:
            col = COLOR_RED if lvl == "CRITICAL" else (COLOR_AMBER if lvl == "WARNING" else COLOR_MUTED)
            surface.blit(f_title.render(t, True, COLOR_CYAN), (box.x + 24, y))
            surface.blit(f_body.render(desc, True, col), (box.x + 120, y))
            y += 42

        box_hint = pygame.Rect(box.x + 24, box.bottom - 70, box.w - 48, 55)
        pygame.draw.rect(surface, (20, 30, 48), box_hint, border_radius=4)
        surface.blit(f_title.render("NHẬN ĐỊNH SOC: Kẻ tấn công có mật khẩu và cố tình gửi thông báo dồn dập lúc nửa đêm để ép người dùng bấm Chấp thuận!", True, COLOR_AMBER), (box_hint.x + 12, box_hint.y + 10))
        surface.blit(f_body.render("Hãy sang tab '4. Biện Pháp Khắc Phục' để thu hồi phiên và kích hoạt Number Matching MFA.", True, COLOR_WHITE), (box_hint.x + 12, box_hint.y + 32))

    def _draw_overview(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("HỒ SƠ TÀI KHOẢN NGƯỜI DÙNG (ACCOUNT OVERVIEW)", True, COLOR_CYAN), (box.x + 24, box.y + 20))

        y = box.y + 60
        for k, v in self.account_info.items():
            surface.blit(f_title.render(f"{k.upper()}:", True, COLOR_MUTED), (box.x + 30, y))
            surface.blit(f_title.render(v, True, COLOR_WHITE if "Active" not in v else COLOR_AMBER), (box.x + 220, y))
            y += 42

    def _draw_actions(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("TRIỂN KHAI BIỆN PHÁP KHẮC PHỤC & BẢO VỆ TÀI KHOẢN (REMEDIATION)", True, COLOR_CYAN), (box.x + 24, box.y + 18))

        # Checkbox 1: Number Matching MFA
        c1 = pygame.Rect(box.x + 24, box.y + 65, box.w - 48, 65)
        pygame.draw.rect(surface, (18, 30, 46) if self.enforced_number_matching else (14, 22, 34), c1, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.enforced_number_matching else (28, 48, 76), c1, width=1, border_radius=6)

        chk1 = pygame.Rect(c1.x + 16, c1.y + 18, 24, 24)
        pygame.draw.rect(surface, (10, 16, 26), chk1, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if self.enforced_number_matching else COLOR_MUTED, chk1, width=1, border_radius=4)
        if self.enforced_number_matching:
            surface.blit(f_title.render("✓", True, COLOR_GREEN), (chk1.x + 6, chk1.y + 2))
        surface.blit(f_title.render("1. KÍCH HOẠT XÁC THỰC MÃ SỐ (ENFORCE NUMBER MATCHING MFA)", True, COLOR_WHITE), (c1.x + 55, c1.y + 12))
        surface.blit(f_body.render("Buộc người dùng phải nhìn mã 2 số trên màn hình và gõ lại vào điện thoại, vô hiệu hóa hoàn toàn đòn MFA Fatigue.", True, COLOR_MUTED), (c1.x + 55, c1.y + 36))

        # Checkbox 2: Force Password Reset
        c2 = pygame.Rect(box.x + 24, box.y + 145, box.w - 48, 65)
        pygame.draw.rect(surface, (18, 30, 46) if self.forced_password_reset else (14, 22, 34), c2, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.forced_password_reset else (28, 48, 76), c2, width=1, border_radius=6)

        chk2 = pygame.Rect(c2.x + 16, c2.y + 18, 24, 24)
        pygame.draw.rect(surface, (10, 16, 26), chk2, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if self.forced_password_reset else COLOR_MUTED, chk2, width=1, border_radius=4)
        if self.forced_password_reset:
            surface.blit(f_title.render("✓", True, COLOR_GREEN), (chk2.x + 6, chk2.y + 2))
        surface.blit(f_title.render("2. BẮT BUỘC ĐỔI MẬT KHẨU TÀI KHOẢN (FORCE PASSWORD RESET)", True, COLOR_WHITE), (c2.x + 55, c2.y + 12))
        surface.blit(f_body.render("Vô hiệu hóa mật khẩu cũ đã bị lộ trên Dark Web, buộc đặt mật khẩu mới phức tạp qua kênh an toàn.", True, COLOR_MUTED), (c2.x + 55, c2.y + 36))

        # Summary of revoked sessions
        rev_box = pygame.Rect(box.x + 24, box.y + 230, box.w - 48, 140)
        pygame.draw.rect(surface, (16, 24, 38), rev_box, border_radius=6)
        pygame.draw.rect(surface, (28, 48, 76), rev_box, width=1, border_radius=6)

        surface.blit(f_title.render("TỔNG HỢP PHIÊN TRUY CẬP ĐÃ CHỌN THU HỒI:", True, COLOR_AMBER), (rev_box.x + 16, rev_box.y + 14))
        rev_txt = ", ".join(self.revoked_sessions) if self.revoked_sessions else "Chưa chọn phiên nào (Hãy sang tab 1 để chọn S-03 & S-04)"
        surface.blit(f_body.render(f"Phiên bị ngắt kết nối: {rev_txt}", True, COLOR_WHITE), (rev_box.x + 16, rev_box.y + 40))

        if self.submitted:
            surface.blit(f_title.render(f"ĐIỂM ĐÁNH GIÁ: {self.score}/100  ·  XẾP HẠNG: {self.score_rank}", True, COLOR_GREEN if self.score >= 80 else COLOR_AMBER), (rev_box.x + 16, rev_box.y + 72))
            surface.blit(f_body.render("ĐÃ XÁC LẬP BẰNG CHỨNG: EV-CD02-ACCOUNT-COMPROMISE!", True, COLOR_CYAN), (rev_box.x + 16, rev_box.y + 104))
        else:
            surface.blit(f_body.render("Nhấn nút bên dưới để áp dụng chính sách bảo mật cho tài khoản của Minh.", True, COLOR_MUTED), (rev_box.x + 16, rev_box.y + 80))

        # Finalize button
        btn_sub = pygame.Rect(box.x + (box.w - 420) // 2, box.y + 395, 420, 50)
        can_sub = bool(self.revoked_sessions and not self.submitted)
        pygame.draw.rect(surface, (0, 110, 140) if can_sub else (20, 30, 44), btn_sub, border_radius=6)
        pygame.draw.rect(surface, COLOR_AMBER if can_sub else (30, 48, 72), btn_sub, width=2, border_radius=6)
        lbl = "ĐÃ ÁP DỤNG BẢO VỆ TÀI KHOẢN" if self.submitted else "ÁP DỤNG CHÍNH SÁCH BẢO MẬT & THU THẬP BẰNG CHỨNG"
        b_txt = f_title.render(lbl, True, COLOR_WHITE if can_sub or self.submitted else COLOR_MUTED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_sub.center))
