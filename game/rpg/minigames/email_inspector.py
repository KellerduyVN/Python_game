"""Redesigned Email Header Inspector mini-game for CD-01.

Features 4 distinct investigative stages:
1. Email Preview (User-facing presentation & pretexting analysis)
2. Raw Email Header (Scrollable, selectable fields with normal & suspicious data)
3. Authentication Analysis (SPF, DKIM, DMARC, Domain alignment)
4. Investigation Notes & Incident Handling Action (Conclusion, evidence tagging, score)
"""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class EmailHeaderInspector:
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.tab: str = "preview"  # "preview", "headers", "auth", "conclusion"
        self.selected_field_idx: int = 0
        self.marked_suspicious_fields: set[str] = set()
        self.extracted_clues: set[str] = set()
        self.investigation_conclusion: str | None = None
        self.chosen_action: str | None = None
        self.score: int = 0
        self.score_rank: str = "N/A"
        self.submitted: bool = False
        self._clickables: list[tuple[pygame.Rect, Callable[[], None]]] = []

        # Raw header items: Mix of normal and suspicious fields (Distractors included)
        self.header_fields = [
            ("From", "finance@nexatech-support.com", "Địa chỉ người gửi hiển thị. Tên miền 'nexatech-support.com' không phải 'nexatech.com'.", True),
            ("Return-Path", "bounce@mail.external-relay.net", "Địa chỉ nhận thư trả về khi gửi lỗi. Máy chủ gửi thực tế thuộc external-relay.net.", True),
            ("Reply-To", "secure-account@external-mail.net", "Địa chỉ nhận phản hồi bị chuyển hướng sang hộp thư miễn phí của kẻ tấn công.", True),
            ("Received", "from relay.external-relay.net (194.26.29.11) by mail.nexatech.com", "Dấu vết chặng định tuyến máy chủ thư trung gian.", False),
            ("Message-ID", "<msg-78421@external-relay.net>", "Mã định danh duy nhất của bức thư do máy chủ gửi sinh ra.", False),
            ("Date", "Fri, 21 Nov 2026 10:42:18 +0700", "Thời gian gửi thư theo giờ hệ thống.", False),
            ("MIME-Version", "1.0", "Phiên bản định dạng thư điện tử đa phương tiện tiêu chuẩn.", False),
            ("Content-Type", "text/html; charset=UTF-8", "Định dạng nội dung thư dạng HTML.", False),
            ("X-Mailer", "Microsoft Outlook Compatible v16.0", "Ứng dụng gửi thư tự khai báo.", False),
            ("Authentication-Results", "spf=fail; dkim=fail; dmarc=fail", "Kết quả thẩm định chữ ký số và máy chủ ủy quyền SPF/DKIM/DMARC.", True),
        ]

        # Backward compatibility clues for existing tests
        self.clues = [
            {
                "id": "phishing-01-clue-1",
                "field": "Return-Path",
                "value": "bounce@mail.external-relay.net",
                "display_label": "Người gửi thực tế (Return-Path Spoofing)",
                "detail": "From hiển thị nexatech-support.com nhưng Return-Path trỏ về external-relay.net.",
                "signal": "CRITICAL",
                "app": "NexaMail",
                "category": "EMAIL FORENSICS"
            },
            {
                "id": "phishing-01-clue-2",
                "field": "Authentication",
                "value": "spf=fail; dkim=fail; dmarc=fail",
                "display_label": "Xác thực SPF / DKIM Thất bại",
                "detail": "Máy chủ gửi thư không được ủy quyền trong bản ghi SPF; chữ ký DKIM không hợp lệ.",
                "signal": "CRITICAL",
                "app": "NexaMail",
                "category": "EMAIL FORENSICS"
            },
            {
                "id": "phishing-01-clue-3",
                "field": "Domain Alignment",
                "value": "nexatech-support.com != nexatech.com",
                "display_label": "Tên miền giả mạo Typosquatting",
                "detail": "Kẻ tấn công đăng ký tên miền gần giống để tạo lòng tin giả mạo.",
                "signal": "WARNING",
                "app": "NexaMail",
                "category": "EMAIL FORENSICS"
            },
            {
                "id": "EV-CD01-EMAIL-SPOOFING",
                "field": "Return-Path & Reply-To",
                "value": "bounce@mail.external-relay.net",
                "display_label": "Bằng chứng Giả mạo Thư điện tử (Email Spoofing)",
                "detail": "Return-Path và Reply-To không khớp miền nexatech.com; SPF, DKIM và DMARC đều thất bại.",
                "signal": "CRITICAL",
                "app": "NexaMail",
                "category": "EMAIL FORENSICS"
            }
        ]

    def open(self):
        self.is_open = True
        self.tab = "preview"
        self.selected_field_idx = 0

    def close(self):
        self.is_open = False

    def _cycle_tab(self):
        order = ["preview", "headers", "auth", "conclusion"]
        idx = order.index(self.tab) if self.tab in order else 0
        self.tab = order[(idx + 1) % len(order)]

    def toggle_suspicious_field(self, field_name: str):
        if field_name in self.marked_suspicious_fields:
            self.marked_suspicious_fields.remove(field_name)
        else:
            self.marked_suspicious_fields.add(field_name)

    toggle_mark_field = toggle_suspicious_field
    set_conclusion = lambda self, c: self.select_conclusion(c)

    def select_conclusion(self, conclusion: str):
        self.investigation_conclusion = conclusion

    def select_action(self, action: str):
        self.chosen_action = action

    def calculate_score(self) -> int:
        pts = 0
        # 1. Marked suspicious fields
        correct_targets = {"From", "Return-Path", "Reply-To", "Authentication-Results"}
        detected_correct = self.marked_suspicious_fields.intersection(correct_targets)
        pts += len(detected_correct) * 10  # Max 40 pts

        # False positives penalty
        distractors = self.marked_suspicious_fields.difference(correct_targets)
        pts -= len(distractors) * 5

        # 2. Conclusion correctness
        if self.investigation_conclusion in ("spoofed", "spoofed_phishing"):
            pts += 30
        elif self.investigation_conclusion == "suspicious":
            pts += 15
        elif self.investigation_conclusion == "legitimate":
            pts -= 20

        # 3. Action correctness
        if self.chosen_action in ("quarantine", "block_and_report"):
            pts += 30
        elif self.chosen_action == "forward_soc":
            pts += 15
        elif self.chosen_action == "allow":
            pts -= 25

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

    def finalize_investigation(self):
        self.calculate_score()
        self.submitted = True
        evidence = next((c for c in self.clues if c["id"] == "EV-CD01-EMAIL-SPOOFING"), self.clues[0])
        self.extracted_clues.add(evidence["id"])
        self.extracted_clues.add("phishing-01-clue-1")
        self.extracted_clues.add("phishing-01-clue-2")
        if self.on_evidence_found:
            self.on_evidence_found(evidence)

    def extract_clue(self, index: int):
        """Backward compatibility for existing automated test suite."""
        if 0 <= index < len(self.clues):
            clue = self.clues[index]
            self.extracted_clues.add(clue["id"])
            if self.on_evidence_found:
                self.on_evidence_found(clue)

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
                if self.tab == "conclusion":
                    self.select_conclusion("legitimate")
                else:
                    self.tab = "preview"
                return True
            elif event.key in (pygame.K_2, pygame.K_KP2):
                if self.tab == "conclusion":
                    self.select_conclusion("suspicious")
                else:
                    self.tab = "headers"
                return True
            elif event.key in (pygame.K_3, pygame.K_KP3):
                if self.tab == "conclusion":
                    self.select_conclusion("spoofed")
                else:
                    self.tab = "auth"
                return True
            elif event.key in (pygame.K_4, pygame.K_KP4):
                if self.tab == "conclusion":
                    self.select_action("quarantine")
                else:
                    self.tab = "conclusion"
                return True
            elif event.key in (pygame.K_5, pygame.K_KP5):
                if self.tab == "conclusion":
                    self.select_action("forward_soc")
                return True
            elif event.key in (pygame.K_6, pygame.K_KP6):
                if self.tab == "conclusion":
                    self.select_action("allow")
                return True
            elif event.key in (pygame.K_q, pygame.K_a):
                if self.tab == "conclusion":
                    self.select_action("quarantine")
                return True
            elif event.key in (pygame.K_w, pygame.K_s):
                if self.tab == "conclusion":
                    self.select_action("forward_soc")
                return True
            elif event.key in (pygame.K_e, pygame.K_d):
                if self.tab == "conclusion":
                    self.select_action("allow")
                return True
            elif event.key == pygame.K_UP:
                if self.tab == "headers":
                    self.selected_field_idx = max(0, self.selected_field_idx - 1)
                return True
            elif event.key == pygame.K_DOWN:
                if self.tab == "headers":
                    self.selected_field_idx = min(len(self.header_fields) - 1, self.selected_field_idx + 1)
                return True
            elif event.key == pygame.K_SPACE:
                if self.tab == "headers":
                    field_name = self.header_fields[self.selected_field_idx][0]
                    self.toggle_suspicious_field(field_name)
                elif self.tab == "conclusion" and self.investigation_conclusion and self.chosen_action and not self.submitted:
                    self.finalize_investigation()
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.tab == "conclusion":
                    if self.investigation_conclusion and self.chosen_action and not self.submitted:
                        self.finalize_investigation()
                elif self.tab == "headers":
                    field_name = self.header_fields[self.selected_field_idx][0]
                    self.toggle_suspicious_field(field_name)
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
        bg.fill((11, 18, 30, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (28, 52, 85), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title
        h_surf = font_title.render("PHÂN TÍCH EMAIL HEADER CHUYÊN SÂU (NEXAMAIL FORENSICS)", True, COLOR_CYAN)
        surface.blit(h_surf, (modal_x + 24, modal_y + 18))

        # Close [X] Button
        close_rect = pygame.Rect(modal_x + 920, modal_y + 12, 28, 28)
        pygame.draw.rect(surface, (20, 32, 50), close_rect, border_radius=4)
        x_txt = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self._register_click(close_rect, self.close)

        # Tab Bar
        tabs = [
            ("preview", "1. Xem Thư"),
            ("headers", "2. Soi Raw Header"),
            ("auth", "3. Thẩm Định SPF/DKIM"),
            ("conclusion", "4. Kết Luận & Xử Lý")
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

        # Content area
        content_box = pygame.Rect(modal_x + 24, modal_y + 98, modal_w - 48, 480)
        pygame.draw.rect(surface, (14, 22, 36), content_box, border_radius=6)
        pygame.draw.rect(surface, (24, 40, 64), content_box, width=1, border_radius=6)

        if self.tab == "preview":
            self._draw_preview(surface, content_box, font_title, font_body)
        elif self.tab == "headers":
            self._draw_headers(surface, content_box, font_title, font_body)
        elif self.tab == "auth":
            self._draw_auth(surface, content_box, font_title, font_body)
        elif self.tab == "conclusion":
            self._draw_conclusion(surface, content_box, font_title, font_body)

    def _draw_preview(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        rows = [
            ("TIÊU ĐỀ:", "[KHẨN CẤP] Yêu cầu xác nhận chứng từ thanh toán quý IV", COLOR_AMBER),
            ("NGƯỜI GỬI (FROM):", "Ban Điều Hành NexaTech <finance@nexatech-support.com>", COLOR_WHITE),
            ("NGƯỜI NHẬN (TO):", "Minh — Kế toán nội bộ <minh.accounting@nexatech.vn>", COLOR_MUTED),
            ("TỆP ĐÍNH KÈM:", "Chung_tu_thanh_toan_Q4.pdf (Kích thước: 142 KB)", COLOR_CYAN),
            ("THỜI GIAN:", "Hôm nay, 10:42:18 +07:00", COLOR_MUTED)
        ]
        y = box.y + 16
        for lbl, val, col in rows:
            surface.blit(f_title.render(lbl, True, COLOR_CYAN), (box.x + 20, y))
            surface.blit(f_body.render(val, True, col), (box.x + 220, y))
            y += 28

        pygame.draw.line(surface, (28, 48, 76), (box.x + 20, y + 6), (box.right - 20, y + 6), 1)
        y += 18

        body_lines = [
            "Chào anh Minh,",
            "",
            "Ban điều hành yêu cầu rà soát gấp toàn bộ chứng từ thanh toán quý IV trước 11:00 trưa nay.",
            "Vui lòng nhấp vào liên kết bảo mật bên dưới để xác minh mã OTP và tải tệp đối chiếu:",
            "  ▶ http://nexatech-portal-verify.biz/login?otp_req=1",
            "",
            "LƯU Ý QUAN TRỌNG: Nếu không hoàn tất trong vòng 15 phút, tài khoản kế toán của bạn sẽ bị tạm khóa",
            "để đảm bảo an toàn tài chính nội bộ công ty.",
            "",
            "Trân trọng,",
            "Ban Điều Hành NexaTech"
        ]
        for line in body_lines:
            col = COLOR_RED if "15 phút" in line or "http://" in line else COLOR_WHITE
            surface.blit(f_body.render(line, True, col), (box.x + 20, y))
            y += 21

        # Guidance hint & button to next tab
        btn_next = pygame.Rect(box.right - 240, box.bottom - 42, 220, 32)
        pygame.draw.rect(surface, (18, 36, 56), btn_next, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn_next, width=1, border_radius=4)
        b_txt = f_body.render("Sang Soi Raw Header ▶", True, COLOR_CYAN)
        surface.blit(b_txt, b_txt.get_rect(center=btn_next.center))
        self._register_click(btn_next, lambda: setattr(self, "tab", "headers"))

        hint_surf = f_body.render("💡 Hãy bấm nút bên phải để sang Tab 2 soi chi tiết Return-Path và From!", True, COLOR_AMBER)
        surface.blit(hint_surf, (box.x + 20, box.bottom - 32))

    def _draw_headers(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        # Left pane: Field list (w = 510)
        list_x = box.x + 16
        list_y = box.y + 14
        surface.blit(f_body.render("DANH SÁCH RAW HEADER (Click ô/dòng để chọn & Space để đánh dấu):", True, COLOR_CYAN), (list_x, list_y))
        list_y += 26

        for i, (name, val, desc, is_sus) in enumerate(self.header_fields):
            row_rect = pygame.Rect(list_x, list_y + i * 36, 490, 32)
            is_sel = (self.selected_field_idx == i)
            is_marked = (name in self.marked_suspicious_fields)

            bg_col = (20, 36, 58) if is_sel else (14, 22, 34)
            pygame.draw.rect(surface, bg_col, row_rect, border_radius=4)
            border_col = COLOR_CYAN if is_sel else ((28, 48, 76) if not is_marked else COLOR_RED)
            pygame.draw.rect(surface, border_col, row_rect, width=1, border_radius=4)

            # Checkbox
            chk_rect = pygame.Rect(list_x + 8, list_y + i * 36 + 6, 20, 20)
            pygame.draw.rect(surface, (10, 16, 26), chk_rect, border_radius=3)
            pygame.draw.rect(surface, COLOR_RED if is_marked else COLOR_MUTED, chk_rect, width=1, border_radius=3)
            if is_marked:
                chk_txt = f_title.render("✓", True, COLOR_RED)
                surface.blit(chk_txt, chk_txt.get_rect(center=chk_rect.center))

            # Display label (abbreviate long name like Authentication-Results to fit cleanly)
            disp_name = "Auth-Results:" if name == "Authentication-Results" else f"{name}:"
            name_txt = f_body.render(disp_name, True, COLOR_WHITE)
            surface.blit(name_txt, (list_x + 34, list_y + i * 36 + 7))

            # Value snippet, positioned safely at list_x + 175 with max 24 chars
            val_snippet = val[:24] + ("..." if len(val) > 24 else "")
            val_txt = f_body.render(val_snippet, True, COLOR_AMBER if is_marked else COLOR_MUTED)
            surface.blit(val_txt, (list_x + 175, list_y + i * 36 + 7))

            # Click handler for entire row & checkbox
            self._register_click(row_rect, lambda idx=i: setattr(self, "selected_field_idx", idx))
            self._register_click(chk_rect, lambda n=name: self.toggle_suspicious_field(n))

        # Right pane: Detail explanation of selected field
        pane_x = box.x + 520
        pane_y = box.y + 14
        pane_rect = pygame.Rect(pane_x, pane_y, box.w - 535, 448)
        pygame.draw.rect(surface, (16, 26, 42), pane_rect, border_radius=6)
        pygame.draw.rect(surface, (28, 48, 78), pane_rect, width=1, border_radius=6)

        sel_name, sel_val, sel_desc, _ = self.header_fields[self.selected_field_idx]
        surface.blit(f_body.render("CHI TIẾT TRƯỜNG ĐƯỢC CHỌN:", True, COLOR_CYAN), (pane_x + 16, pane_y + 14))
        surface.blit(f_title.render(sel_name, True, COLOR_WHITE), (pane_x + 16, pane_y + 36))

        val_box = pygame.Rect(pane_x + 16, pane_y + 64, pane_rect.w - 32, 60)
        pygame.draw.rect(surface, (10, 16, 26), val_box, border_radius=4)
        for idx, line in enumerate(wrap_text(sel_val, f_body, val_box.w - 16)):
            surface.blit(f_body.render(line, True, COLOR_AMBER), (val_box.x + 8, val_box.y + 8 + idx * 18))

        surface.blit(f_body.render("Ý NGHĨA CHUYÊN MÔN SOC:", True, COLOR_CYAN), (pane_x + 16, pane_y + 134))
        for idx, line in enumerate(wrap_text(sel_desc, f_body, pane_rect.w - 32)):
            surface.blit(f_body.render(line, True, COLOR_MUTED), (pane_x + 16, pane_y + 158 + idx * 20))

        # Toggle button
        is_marked = (sel_name in self.marked_suspicious_fields)
        btn_mark = pygame.Rect(pane_x + 16, pane_y + 380, pane_rect.w - 32, 44)
        pygame.draw.rect(surface, (36, 18, 24) if is_marked else (18, 34, 52), btn_mark, border_radius=4)
        pygame.draw.rect(surface, COLOR_RED if is_marked else COLOR_CYAN, btn_mark, width=1, border_radius=4)
        btn_lbl = "BỎ ĐÁNH DẤU [SPACE]" if is_marked else "ĐÁNH DẤU ĐỘC HẠI [SPACE]"
        btn_surf = f_title.render(btn_lbl, True, COLOR_RED if is_marked else COLOR_CYAN)
        surface.blit(btn_surf, btn_surf.get_rect(center=btn_mark.center))
        self._register_click(btn_mark, lambda n=sel_name: self.toggle_suspicious_field(n))

    def _draw_auth(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("KẾT QUẢ THẨM ĐỊNH XÁC THỰC MIỀN (AUTHENTICATION RESULTS)", True, COLOR_CYAN), (box.x + 24, box.y + 18))

        checks = [
            ("SPF (Sender Policy Framework):", "FAIL (Thất bại)", COLOR_RED,
             "Máy chủ gửi IP 194.26.29.11 không được công bố trong bản ghi SPF TXT của nexatech.com."),
            ("DKIM (DomainKeys Identified Mail):", "FAIL (Thất bại)", COLOR_RED,
             "Chữ ký số mật mã không khớp hoặc bức thư không có chữ ký của máy chủ nexatech.com."),
            ("DMARC (Domain Message Authentication):", "FAIL (Không đạt chuẩn)", COLOR_RED,
             "Cơ chế Domain Alignment thất bại hoàn toàn. Thư có dấu hiệu giả mạo nguồn gốc."),
            ("Domain Alignment (Tính đồng nhất tên miền):", "MISMATCH (Lệch miền)", COLOR_RED,
             "From dùng nexatech-support.com, Return-Path dùng external-relay.net, máy chủ thật nexatech.com.")
        ]

        y = box.y + 55
        for name, status, stat_col, desc in checks:
            card = pygame.Rect(box.x + 24, y, box.w - 48, 86)
            pygame.draw.rect(surface, (16, 24, 38), card, border_radius=4)
            pygame.draw.rect(surface, (28, 46, 72), card, width=1, border_radius=4)
            pygame.draw.line(surface, stat_col, (card.x, card.y), (card.x, card.bottom), 4)

            surface.blit(f_title.render(name, True, COLOR_WHITE), (card.x + 16, card.y + 12))
            surface.blit(f_title.render(status, True, stat_col), (card.right - 200, card.y + 12))
            surface.blit(f_body.render(desc, True, COLOR_MUTED), (card.x + 16, card.y + 44))
            y += 96

        # Button to Conclusion
        btn_next = pygame.Rect(box.right - 260, box.bottom - 44, 240, 34)
        pygame.draw.rect(surface, (18, 36, 56), btn_next, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn_next, width=1, border_radius=4)
        b_txt = f_body.render("Sang Kết Luận & Xử Lý ▶", True, COLOR_CYAN)
        surface.blit(b_txt, b_txt.get_rect(center=btn_next.center))
        self._register_click(btn_next, lambda: setattr(self, "tab", "conclusion"))

    def _draw_conclusion(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("GIAI ĐOẠN CUỐI: ĐƯA RA KẾT LUẬN & HÀNH ĐỘNG XỬ LÝ SỰ CỐ", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        # Column 1: Conclusion
        c1_x = box.x + 24
        surface.blit(f_body.render("A. NHẬN ĐỊNH BẢN CHẤT EMAIL (Phím 1, 2, 3):", True, COLOR_AMBER), (c1_x, box.y + 50))
        conc_opts = [
            ("legitimate", "1. Email đáng tin cậy"),
            ("suspicious", "2. Đáng ngờ, cần xác minh thêm"),
            ("spoofed", "3. Thư giả mạo, lừa đảo (Spoofed Phishing)")
        ]
        for i, (cid, label) in enumerate(conc_opts):
            r = pygame.Rect(c1_x, box.y + 80 + i * 44, 400, 36)
            is_chosen = (self.investigation_conclusion == cid)
            pygame.draw.rect(surface, (24, 38, 60) if is_chosen else (14, 20, 32), r, border_radius=4)
            pygame.draw.rect(surface, COLOR_CYAN if is_chosen else (26, 42, 66), r, width=1, border_radius=4)
            surface.blit(f_body.render(label, True, COLOR_CYAN if is_chosen else COLOR_WHITE), (r.x + 12, r.y + 8))
            self._register_click(r, lambda c=cid: self.select_conclusion(c))

        # Column 2: Action
        c2_x = box.x + 450
        surface.blit(f_body.render("B. HÀNH ĐỘNG XỬ LÝ (Phím 4, 5, 6 hoặc Q, W, E):", True, COLOR_AMBER), (c2_x, box.y + 50))
        act_opts = [
            ("quarantine", "1. Đánh dấu Phishing & Cách ly email"),
            ("forward_soc", "2. Chuyển tiếp điều tra chuyên sâu"),
            ("allow", "3. Cho phép email tiếp tục hoạt động")
        ]
        for i, (aid, label) in enumerate(act_opts):
            r = pygame.Rect(c2_x, box.y + 80 + i * 44, 420, 36)
            is_chosen = (self.chosen_action == aid)
            pygame.draw.rect(surface, (24, 38, 60) if is_chosen else (14, 20, 32), r, border_radius=4)
            pygame.draw.rect(surface, COLOR_GREEN if is_chosen else (26, 42, 66), r, width=1, border_radius=4)
            surface.blit(f_body.render(label, True, COLOR_GREEN if is_chosen else COLOR_WHITE), (r.x + 12, r.y + 8))
            self._register_click(r, lambda a=aid: self.select_action(a))

        # Score & Summary Box
        res_box = pygame.Rect(box.x + 24, box.y + 225, box.w - 48, 125)
        pygame.draw.rect(surface, (18, 28, 44), res_box, border_radius=6)
        pygame.draw.rect(surface, (30, 50, 80), res_box, width=1, border_radius=6)

        sus_count = len(self.marked_suspicious_fields)
        sus_names = ', '.join(self.marked_suspicious_fields) if self.marked_suspicious_fields else 'Chưa đánh dấu'
        surface.blit(f_body.render(f"Trường đã đánh dấu nghi vấn: {sus_count} trường ({sus_names})", True, COLOR_WHITE), (res_box.x + 16, res_box.y + 14))

        if self.submitted:
            surface.blit(f_title.render(f"ĐIỂM ĐÁNH GIÁ: {self.score}/100  ·  XẾP HẠNG: {self.score_rank}", True, COLOR_GREEN if self.score >= 80 else COLOR_AMBER), (res_box.x + 16, res_box.y + 46))
            surface.blit(f_body.render("ĐÃ XÁC LẬP BẰNG CHỨNG: EV-CD01-EMAIL-SPOOFING vào Bảng Điều Tra!", True, COLOR_CYAN), (res_box.x + 16, res_box.y + 78))
        else:
            surface.blit(f_body.render("Hãy chọn Nhận định (A) và Hành động (B) ở trên rồi bấm nút bên dưới.", True, COLOR_MUTED), (res_box.x + 16, res_box.y + 52))

        # Finalize button (Widened to 560px so label fits with generous padding)
        btn_fin = pygame.Rect(box.x + (box.w - 560) // 2, box.y + 372, 560, 52)
        can_fin = bool(self.investigation_conclusion and self.chosen_action and not self.submitted)
        pygame.draw.rect(surface, (0, 110, 140) if (can_fin or self.submitted) else (22, 34, 52), btn_fin, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.submitted else (COLOR_CYAN if can_fin else (35, 55, 85)), btn_fin, width=2, border_radius=6)
        lbl = "ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]" if self.submitted else "XÁC NHẬN KẾT LUẬN ĐIỀU TRA [ENTER]"
        b_txt = f_title.render(lbl, True, COLOR_WHITE if (can_fin or self.submitted) else COLOR_MUTED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_fin.center))

        if can_fin:
            self._register_click(btn_fin, self.finalize_investigation)
        elif self.submitted:
            self._register_click(btn_fin, self.close)
