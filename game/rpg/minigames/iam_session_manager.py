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
        self._clickables: list[tuple[pygame.Rect, Callable[[], None]]] = []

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
                "device": "Python Client",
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

    def _cycle_tab(self):
        order = ["sessions", "timeline", "overview", "actions"]
        idx = order.index(self.tab) if self.tab in order else 0
        self.tab = order[(idx + 1) % len(order)]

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
                if self.tab == "actions":
                    self.toggle_number_matching()
                else:
                    self.tab = "sessions"
                return True
            elif event.key in (pygame.K_2, pygame.K_KP2):
                if self.tab == "actions":
                    self.toggle_password_reset()
                else:
                    self.tab = "timeline"
                return True
            elif event.key in (pygame.K_3, pygame.K_KP3):
                self.tab = "overview"
                return True
            elif event.key in (pygame.K_4, pygame.K_KP4):
                self.tab = "actions"
                return True
            elif event.key == pygame.K_UP:
                if self.tab == "sessions":
                    self.selected_session_idx = max(0, self.selected_session_idx - 1)
                return True
            elif event.key == pygame.K_DOWN:
                if self.tab == "sessions":
                    self.selected_session_idx = min(len(self.sessions) - 1, self.selected_session_idx + 1)
                return True
            elif event.key == pygame.K_SPACE:
                if self.tab == "sessions":
                    sid = self.sessions[self.selected_session_idx]["id"]
                    self.revoke_session(sid)
                elif self.tab == "actions":
                    if self.revoked_sessions and not self.submitted:
                        self.finalize_actions()
                    elif not self.submitted:
                        self.tab = "sessions"
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.tab == "actions":
                    if self.revoked_sessions and not self.submitted:
                        self.finalize_actions()
                    elif not self.submitted:
                        self.tab = "sessions"
                elif self.tab == "sessions":
                    sid = self.sessions[self.selected_session_idx]["id"]
                    self.revoke_session(sid)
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
        bg.fill((11, 19, 32, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (28, 52, 85), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_AMBER, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title (Concise and fits within 960px width)
        h_surf = font_title.render("QUẢN TRỊ DANH TÍNH & PHIÊN TRUY CẬP (IAM FORENSICS)", True, COLOR_AMBER)
        surface.blit(h_surf, (modal_x + 24, modal_y + 18))

        # Close [X] Button
        close_rect = pygame.Rect(modal_x + 920, modal_y + 12, 28, 28)
        pygame.draw.rect(surface, (20, 32, 50), close_rect, border_radius=4)
        x_txt = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self._register_click(close_rect, self.close)

        # Tab Bar (Shortened labels to guarantee 0% text collision)
        tabs = [
            ("sessions", "1. Phiên Truy Cập"),
            ("timeline", "2. Nhật Ký MFA"),
            ("overview", "3. Hồ Sơ Tài Khoản"),
            ("actions", "4. Biện Pháp Xử Lý")
        ]
        for i, (tab_id, label) in enumerate(tabs):
            tab_rect = pygame.Rect(modal_x + 24 + i * 225, modal_y + 55, 215, 34)
            is_active = (self.tab == tab_id)
            pygame.draw.rect(surface, (18, 30, 48) if is_active else (12, 20, 32), tab_rect, border_radius=4)
            pygame.draw.rect(surface, COLOR_AMBER if is_active else (25, 42, 68), tab_rect, width=1, border_radius=4)
            t_col = COLOR_WHITE if is_active else COLOR_MUTED
            t_surf = font_body.render(label, True, t_col)
            surface.blit(t_surf, t_surf.get_rect(center=tab_rect.center))
            self._register_click(tab_rect, lambda tid=tab_id: setattr(self, "tab", tid))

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
        surface.blit(f_body.render("DANH SÁCH PHIÊN ĐĂNG NHẬP (Click chọn / Phím Space):", True, COLOR_CYAN), (box.x + 20, box.y + 14))

        list_y = box.y + 44
        for i, s in enumerate(self.sessions):
            row_rect = pygame.Rect(box.x + 16, list_y + i * 50, 510, 44)
            is_sel = (self.selected_session_idx == i)
            is_rev = (s["id"] in self.revoked_sessions)

            bg_col = (20, 36, 58) if is_sel else (14, 22, 34)
            pygame.draw.rect(surface, bg_col, row_rect, border_radius=4)
            border_col = COLOR_AMBER if is_sel else ((28, 48, 76) if not is_rev else COLOR_RED)
            pygame.draw.rect(surface, border_col, row_rect, width=1, border_radius=4)

            # Checkbox / Revoke mark
            chk_rect = pygame.Rect(box.x + 24, list_y + i * 50 + 10, 24, 24)
            pygame.draw.rect(surface, (10, 16, 26), chk_rect, border_radius=3)
            pygame.draw.rect(surface, COLOR_RED if is_rev else COLOR_MUTED, chk_rect, width=1, border_radius=3)
            if is_rev:
                chk_txt = f_title.render("✕", True, COLOR_RED)
                surface.blit(chk_txt, chk_txt.get_rect(center=chk_rect.center))

            # Session ID
            sid_txt = f_body.render(s["id"], True, COLOR_WHITE)
            surface.blit(sid_txt, (box.x + 56, list_y + i * 50 + 13))

            # Device / OS name (Max 16 chars to avoid colliding with IP)
            dev_str = f"{s['device']}"
            if "Tor" in s["ip"]:
                dev_str = "Firefox (Linux)" if "Firefox" in s["device"] else "Python Client"
            dev_txt = f_body.render(dev_str[:16], True, COLOR_WHITE)
            surface.blit(dev_txt, (box.x + 105, list_y + i * 50 + 13))

            # IP column (Starts at box.x + 235 with space for up to 30 chars)
            ip_col = COLOR_RED if s["is_malicious"] else COLOR_GREEN
            ip_str = s["ip"]
            if len(ip_str) > 30:
                ip_str = ip_str[:28] + "..."
            ip_txt = f_body.render(ip_str, True, ip_col)
            surface.blit(ip_txt, (box.x + 235, list_y + i * 50 + 13))

            # Register click on row and checkbox
            self._register_click(row_rect, lambda idx=i: setattr(self, "selected_session_idx", idx))
            self._register_click(chk_rect, lambda sid=s["id"]: self.revoke_session(sid))

        # Right pane: Detail of selected session
        pane_x = box.x + 530
        pane_y = box.y + 14
        pane_rect = pygame.Rect(pane_x, pane_y, box.w - 544, 452)
        pygame.draw.rect(surface, (16, 26, 42), pane_rect, border_radius=6)
        pygame.draw.rect(surface, (28, 48, 78), pane_rect, width=1, border_radius=6)

        sel = self.sessions[self.selected_session_idx]
        surface.blit(f_body.render(f"CHI TIẾT PHIÊN TRUY CẬP: {sel['id']}", True, COLOR_AMBER), (pane_x + 16, pane_y + 14))

        rows = [
            ("Thiết bị / OS:", f"{sel['device']} ({sel['os']})"),
            ("Địa chỉ IP:", sel["ip"]),
            ("Thời gian đăng nhập:", sel["time"]),
            ("Trạng thái hiện tại:", "ĐÃ THU HỒI (REVOKED)" if sel["id"] in self.revoked_sessions else sel["status"])
        ]
        y = pane_y + 44
        for l, v in rows:
            surface.blit(f_body.render(l, True, COLOR_MUTED), (pane_x + 16, y))
            surface.blit(f_title.render(v, True, COLOR_RED if "Tor" in v or "REVOKED" in v else COLOR_WHITE), (pane_x + 16, y + 18))
            y += 44

        surface.blit(f_body.render("PHÂN TÍCH RỦI RO SOC:", True, COLOR_CYAN), (pane_x + 16, y + 6))
        for idx, line in enumerate(wrap_text(sel["notes"], f_body, pane_rect.w - 32)):
            surface.blit(f_body.render(line, True, COLOR_MUTED), (pane_x + 16, y + 28 + idx * 20))

        # Revoke Button (Concise label so text stays 100% inside border with ample padding)
        is_rev = (sel["id"] in self.revoked_sessions)
        btn_rev = pygame.Rect(pane_x + 14, pane_rect.bottom - 56, pane_rect.w - 28, 44)
        pygame.draw.rect(surface, (36, 18, 24) if is_rev else (48, 24, 18), btn_rev, border_radius=4)
        pygame.draw.rect(surface, COLOR_AMBER if is_rev else COLOR_RED, btn_rev, width=1, border_radius=4)
        btn_lbl = "HỦY THU HỒI [SPACE]" if is_rev else "THU HỒI PHIÊN [SPACE]"
        btn_surf = f_title.render(btn_lbl, True, COLOR_AMBER if is_rev else COLOR_RED)
        surface.blit(btn_surf, btn_surf.get_rect(center=btn_rev.center))
        self._register_click(btn_rev, lambda sid=sel["id"]: self.revoke_session(sid))

    def _draw_timeline(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("DÒNG THỜI GIAN TẤN CÔNG (MFA FATIGUE TIMELINE)", True, COLOR_CYAN), (box.x + 24, box.y + 14))

        y = box.y + 42
        for t, desc, lvl in self.timeline_events:
            col = COLOR_RED if lvl == "CRITICAL" else (COLOR_AMBER if lvl == "WARNING" else COLOR_MUTED)
            surface.blit(f_body.render(t, True, COLOR_CYAN), (box.x + 24, y))
            surface.blit(f_body.render(desc, True, col), (box.x + 110, y))
            y += 30

        # Wrapped hint box so text never clips
        box_hint = pygame.Rect(box.x + 24, box.bottom - 78, box.w - 48, 64)
        pygame.draw.rect(surface, (20, 30, 48), box_hint, border_radius=4)
        pygame.draw.rect(surface, (30, 50, 80), box_hint, width=1, border_radius=4)

        hint_lines = [
            "NHẬN ĐỊNH SOC: Kẻ tấn công có mật khẩu và cố tình spam yêu cầu xác thực MFA lúc nửa đêm để ép phê duyệt!",
            "Hãy sang tab '4. Biện Pháp Xử Lý' để thu hồi phiên lạ và kích hoạt Number Matching MFA."
        ]
        hy = box_hint.y + 8
        for h_line in hint_lines:
            for wrapped in wrap_text(h_line, f_body, box_hint.w - 24):
                surface.blit(f_body.render(wrapped, True, COLOR_AMBER if "NHẬN ĐỊNH" in h_line else COLOR_WHITE), (box_hint.x + 12, hy))
                hy += 18

    def _draw_overview(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("HỒ SƠ TÀI KHOẢN NGƯỜI DÙNG (ACCOUNT OVERVIEW)", True, COLOR_CYAN), (box.x + 24, box.y + 18))

        y = box.y + 55
        for k, v in self.account_info.items():
            surface.blit(f_title.render(f"{k.upper()}:", True, COLOR_MUTED), (box.x + 30, y))
            surface.blit(f_title.render(v, True, COLOR_WHITE if "Active" not in v else COLOR_AMBER), (box.x + 220, y))
            y += 42

        # Button to Remediation
        btn_next = pygame.Rect(box.right - 260, box.bottom - 44, 240, 34)
        pygame.draw.rect(surface, (18, 36, 56), btn_next, border_radius=4)
        pygame.draw.rect(surface, COLOR_AMBER, btn_next, width=1, border_radius=4)
        b_txt = f_body.render("Sang Biện Pháp Xử Lý ▶", True, COLOR_AMBER)
        surface.blit(b_txt, b_txt.get_rect(center=btn_next.center))
        self._register_click(btn_next, lambda: setattr(self, "tab", "actions"))

    def _draw_actions(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("TRIỂN KHAI BIỆN PHÁP KHẮC PHỤC & BẢO VỆ TÀI KHOẢN (REMEDIATION)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        # Checkbox 1: Number Matching MFA
        c1 = pygame.Rect(box.x + 24, box.y + 52, box.w - 48, 68)
        pygame.draw.rect(surface, (18, 30, 46) if self.enforced_number_matching else (14, 22, 34), c1, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.enforced_number_matching else (28, 48, 76), c1, width=1, border_radius=6)

        chk1 = pygame.Rect(c1.x + 16, c1.y + 20, 24, 24)
        pygame.draw.rect(surface, (10, 16, 26), chk1, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if self.enforced_number_matching else COLOR_MUTED, chk1, width=1, border_radius=4)
        if self.enforced_number_matching:
            surface.blit(f_title.render("✓", True, COLOR_GREEN), (chk1.x + 6, chk1.y + 2))
        surface.blit(f_title.render("1. KÍCH HOẠT XÁC THỰC MÃ SỐ (NUMBER MATCHING MFA) [Phím 1]", True, COLOR_WHITE), (c1.x + 55, c1.y + 12))
        surface.blit(f_body.render("Buộc người dùng nhìn mã 2 số và nhập lại vào điện thoại, vô hiệu hóa hoàn toàn MFA Fatigue.", True, COLOR_MUTED), (c1.x + 55, c1.y + 38))
        self._register_click(c1, self.toggle_number_matching)

        # Checkbox 2: Force Password Reset
        c2 = pygame.Rect(box.x + 24, box.y + 128, box.w - 48, 68)
        pygame.draw.rect(surface, (18, 30, 46) if self.forced_password_reset else (14, 22, 34), c2, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.forced_password_reset else (28, 48, 76), c2, width=1, border_radius=6)

        chk2 = pygame.Rect(c2.x + 16, c2.y + 20, 24, 24)
        pygame.draw.rect(surface, (10, 16, 26), chk2, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if self.forced_password_reset else COLOR_MUTED, chk2, width=1, border_radius=4)
        if self.forced_password_reset:
            surface.blit(f_title.render("✓", True, COLOR_GREEN), (chk2.x + 6, chk2.y + 2))
        surface.blit(f_title.render("2. BẮT BUỘC ĐỔI MẬT KHẨU TÀI KHOẢN (FORCE PASSWORD RESET) [Phím 2]", True, COLOR_WHITE), (c2.x + 55, c2.y + 12))
        surface.blit(f_body.render("Vô hiệu hóa mật khẩu cũ bị lộ trên Dark Web, buộc đặt mật khẩu phức tạp qua kênh an toàn.", True, COLOR_MUTED), (c2.x + 55, c2.y + 38))
        self._register_click(c2, self.toggle_password_reset)

        # Summary of revoked sessions
        rev_box = pygame.Rect(box.x + 24, box.y + 206, box.w - 48, 146)
        pygame.draw.rect(surface, (16, 24, 38), rev_box, border_radius=6)
        pygame.draw.rect(surface, (28, 48, 76), rev_box, width=1, border_radius=6)

        surface.blit(f_body.render("TỔNG HỢP PHIÊN TRUY CẬP ĐÃ CHỌN THU HỒI:", True, COLOR_AMBER), (rev_box.x + 16, rev_box.y + 14))
        rev_txt = ", ".join(self.revoked_sessions) if self.revoked_sessions else "Chưa chọn phiên nào (Hãy sang Tab 1 để chọn thu hồi S-03 & S-04)"
        surface.blit(f_body.render(f"Phiên bị ngắt kết nối: {rev_txt}", True, COLOR_WHITE), (rev_box.x + 16, rev_box.y + 38))

        if self.submitted:
            surface.blit(f_title.render(f"ĐIỂM ĐÁNH GIÁ: {self.score}/100  ·  XẾP HẠNG: {self.score_rank}", True, COLOR_GREEN if self.score >= 80 else COLOR_AMBER), (rev_box.x + 16, rev_box.y + 70))
            surface.blit(f_body.render("ĐÃ XÁC LẬP BẰNG CHỨNG: EV-CD02-ACCOUNT-COMPROMISE!", True, COLOR_CYAN), (rev_box.x + 16, rev_box.y + 102))
        else:
            note_lines = [
                "Hướng dẫn: Sang Tab 1 để click thu hồi phiên lạ (S-03, S-04), tích chọn 2 biện pháp bảo vệ ở trên,",
                "sau đó bấm nút xác nhận bên dưới hoặc phím [ENTER] để hoàn tất điều tra."
            ]
            ny = rev_box.y + 68
            for nl in note_lines:
                surface.blit(f_body.render(nl, True, COLOR_MUTED), (rev_box.x + 16, ny))
                ny += 22

        # Finalize button (Widened to 740px with balanced padding to ensure 0% text spill!)
        btn_w = 740
        btn_sub = pygame.Rect(box.x + (box.w - btn_w) // 2, box.y + 368, btn_w, 52)
        can_sub = bool(self.revoked_sessions and not self.submitted)
        pygame.draw.rect(surface, (0, 110, 140) if (can_sub or self.submitted) else (22, 34, 52), btn_sub, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.submitted else (COLOR_AMBER if can_sub else (35, 55, 85)), btn_sub, width=2, border_radius=6)
        lbl = "ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]" if self.submitted else "ÁP DỤNG BẢO VỆ TÀI KHOẢN & THU THẬP BẰNG CHỨNG [ENTER]"
        b_txt = f_title.render(lbl, True, COLOR_WHITE if (can_sub or self.submitted) else COLOR_MUTED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_sub.center))

        if can_sub:
            self._register_click(btn_sub, self.finalize_actions)
        elif self.submitted:
            self._register_click(btn_sub, self.close)
        else:
            self._register_click(btn_sub, lambda: setattr(self, "tab", "sessions"))
