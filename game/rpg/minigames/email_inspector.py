"""Interactive Email Header Inspector mini-game."""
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
        self.tab: str = "headers"  # "headers" or "body"
        self.selected_clue_idx: int = 0
        self.extracted_clues: set[str] = set()

        self.clues = [
            {
                "id": "phishing-01-clue-1",
                "field": "Return-Path",
                "value": "account-notice@external-mail-sender.top",
                "display_label": "Người gửi thực tế (Return-Path Spoofing)",
                "detail": "Địa chỉ hiển thị 'From: ceo@nexatech.vn' nhưng Return-Path trỏ ra tên miền ngoài 'external-mail-sender.top'.",
                "signal": "CRITICAL",
                "app": "NexaMail"
            },
            {
                "id": "phishing-01-clue-2",
                "field": "Authentication",
                "value": "spf=fail (sender IP 194.26.29.11 not authorized); dkim=none",
                "display_label": "Xác thực SPF / DKIM Thất bại",
                "detail": "Máy chủ gửi thư không được ủy quyền trong bản ghi SPF của nexatech.vn; thiếu chữ ký số DKIM.",
                "signal": "CRITICAL",
                "app": "NexaMail"
            },
            {
                "id": "phishing-01-clue-3",
                "field": "Link đích & Thời hạn",
                "value": "http://nexatech-portal-verify.biz/login?otp_req=1",
                "display_label": "Tên miền giả mạo & Áp lực 15 phút",
                "detail": "Tên miền lừa đảo typosquatting đuôi .biz và đe dọa khóa tài khoản sau 15 phút để giục chia sẻ OTP.",
                "signal": "WARNING",
                "app": "NexaMail"
            }
        ]

    def open(self):
        self.is_open = True
        self.tab = "headers"

    def close(self):
        self.is_open = False

    def extract_clue(self, index: int):
        if 0 <= index < len(self.clues):
            clue = self.clues[index]
            self.extracted_clues.add(clue["id"])
            if self.on_evidence_found:
                self.on_evidence_found(clue)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.is_open:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.close()
                return True
            elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                idx = event.key - pygame.K_1
                self.extract_clue(idx)
                return True
            elif event.key == pygame.K_TAB:
                self.tab = "body" if self.tab == "headers" else "headers"
                return True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            modal_x = (SCREEN_WIDTH - 980) // 2
            modal_y = (SCREEN_HEIGHT - 580) // 2

            # Close button
            if pygame.Rect(modal_x + 940, modal_y + 15, 24, 24).collidepoint(mx, my):
                self.close()
                return True

            # Extract buttons
            btn_start_y = modal_y + 390
            for i in range(len(self.clues)):
                btn_rect = pygame.Rect(modal_x + 30 + i * 310, btn_start_y, 290, 115)
                if btn_rect.collidepoint(mx, my):
                    self.extract_clue(i)
                    return True

        return True

    def draw(self, surface: pygame.Surface, font_header: pygame.font.Font,
             font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_open:
            return

        # Dim
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 180))
        surface.blit(dim, (0, 0))

        # Modal Window
        modal_w, modal_h = 980, 580
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((12, 20, 34, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title
        h_surf = font_header.render("CÔNG CỤ PHÂN TÍCH EMAIL HEADER (NEXAMAIL FORENSICS)", True, COLOR_CYAN)
        surface.blit(h_surf, (modal_x + 30, modal_y + 20))

        # Close button [X]
        close_surf = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(close_surf, (modal_x + 945, modal_y + 18))

        # Email Metadata Box
        box_rect = pygame.Rect(modal_x + 30, modal_y + 65, modal_w - 60, 270)
        pygame.draw.rect(surface, (16, 26, 44), box_rect, border_radius=4)
        pygame.draw.rect(surface, (28, 48, 78), box_rect, width=1, border_radius=4)

        rows = [
            ("TIÊU ĐỀ:", "YÊU CẦU XÁC MINH MÃ OTP KHẨN CẤP · CẬP NHẬT TÀI KHOẢN NEXATECH"),
            ("HIỂN THỊ (FROM):", "Ban Điều Hành NexaTech <ceo@nexatech.vn>"),
            ("RETURN-PATH:", "account-notice@external-mail-sender.top [NGHI VẤN]"),
            ("KẾT QUẢ SPF / DKIM:", "spf=fail (IP 194.26.29.11 not in SPF); dkim=none [CẢNH BÁO]"),
            ("LIÊN KẾT NHẬP OTP:", "http://nexatech-portal-verify.biz/login?otp_req=1 [ĐỘC HẠI]"),
            ("NỘI DUNG:", "Tài khoản của bạn sẽ bị tạm khóa trong 15 phút nếu không nhấp vào link và nhập mã OTP...")
        ]

        text_y = box_rect.y + 14
        for label, val in rows:
            l_surf = font_body.render(label, True, COLOR_CYAN)
            surface.blit(l_surf, (box_rect.x + 16, text_y))

            val_color = COLOR_RED if "[CẢNH BÁO]" in val or "[ĐỘC HẠI]" in val else (COLOR_AMBER if "[NGHI VẤN]" in val else COLOR_WHITE)
            v_lines = wrap_text(val, font_body, box_rect.w - 210)[:2]
            for vi, v_line in enumerate(v_lines):
                v_surf = font_body.render(v_line, True, val_color)
                surface.blit(v_surf, (box_rect.x + 190, text_y + vi * 20))
            text_y += 38

        # Clue Extraction Section
        sub_surf = font_title.render("THU THẬP BẰNG CHỨNG ĐỂ MỞ KHÓA BẢNG ĐIỀU TRA:", True, COLOR_AMBER)
        surface.blit(sub_surf, (modal_x + 30, modal_y + 355))

        btn_y = modal_y + 390
        for i, clue in enumerate(self.clues):
            btn_rect = pygame.Rect(modal_x + 30 + i * 310, btn_y, 290, 115)
            is_extracted = (clue["id"] in self.extracted_clues)

            bg_color = (20, 45, 35) if is_extracted else (18, 30, 52)
            pygame.draw.rect(surface, bg_color, btn_rect, border_radius=4)
            border_color = COLOR_GREEN if is_extracted else (COLOR_AMBER if i == 0 else COLOR_CYAN)
            pygame.draw.rect(surface, border_color, btn_rect, width=2 if is_extracted else 1, border_radius=4)

            # Button text
            tag_text = "✓ ĐÃ THU THẬP" if is_extracted else f"[{i + 1}] BẤM ĐỂ LƯU BẰNG CHỨNG"
            tag_color = COLOR_GREEN if is_extracted else COLOR_CYAN
            t_surf = font_body.render(tag_text, True, tag_color)
            surface.blit(t_surf, (btn_rect.x + 12, btn_rect.y + 10))

            lbl_lines = wrap_text(clue["display_label"], font_body, btn_rect.w - 24)
            for li, line in enumerate(lbl_lines[:2]):
                lbl_surf = font_body.render(line, True, COLOR_WHITE)
                surface.blit(lbl_surf, (btn_rect.x + 12, btn_rect.y + 34 + li * 20))

            sig_color = COLOR_RED if clue["signal"] == "CRITICAL" else COLOR_AMBER
            sig_surf = font_body.render(f"Mức rủi ro: {clue['signal']}", True, sig_color)
            surface.blit(sig_surf, (btn_rect.x + 12, btn_rect.bottom - 24))

        # Bottom instruction
        inst_surf = font_body.render("Thu thập tối thiểu 2 bằng chứng để kích hoạt phản ứng khẩn cấp. Nhấn [ESC] để quay lại máy trạm.", True, COLOR_MUTED)
        surface.blit(inst_surf, (modal_x + 30, modal_y + 530))
