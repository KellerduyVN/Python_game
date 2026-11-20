"""URL & Homograph Scanner mini-game."""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class UrlScanner:
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.extracted_clues: set[str] = set()
        self.clues = [
            {
                "id": "url_scanner_punycode",
                "display_label": "Ký tự Đồng hình (Homograph / Punycode)",
                "detail": "Ký tự 'a' trong 'nexаtech.vn' là ký tự Cyrillic U+0430 (xn--nextech-8fg.vn), giả mạo thương hiệu tinh vi.",
                "signal": "CRITICAL",
                "app": "Trình duyệt"
            },
            {
                "id": "url_scanner_ssl",
                "display_label": "Chứng chỉ SSL Tự ký (Self-Signed)",
                "detail": "Chứng chỉ TLS không được cấp bởi CA uy tín, có dấu hiệu chặn bắt gói tin Man-in-the-Middle (MitM).",
                "signal": "WARNING",
                "app": "Trình duyệt"
            }
        ]

    def open(self):
        self.is_open = True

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
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()
            return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            modal_x = (SCREEN_WIDTH - 840) // 2
            modal_y = (SCREEN_HEIGHT - 500) // 2
            if pygame.Rect(modal_x + 800, modal_y + 15, 24, 24).collidepoint(mx, my):
                self.close()
                return True
            for i in range(len(self.clues)):
                btn_rect = pygame.Rect(modal_x + 30 + i * 390, modal_y + 320, 370, 100)
                if btn_rect.collidepoint(mx, my):
                    self.extract_clue(i)
                    return True
        return True

    def draw(self, surface: pygame.Surface, font_header: pygame.font.Font,
             font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_open:
            return

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 180))
        surface.blit(dim, (0, 0))

        modal_w, modal_h = 840, 500
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((12, 20, 34, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 10, modal_y), (modal_x + 300, modal_y), 3)

        h_surf = font_header.render("KÍNH LÚP SOI TÊN MIỀN & CHỨNG CHỈ (HOMOGRAPH SCANNER)", True, COLOR_CYAN)
        surface.blit(h_surf, (modal_x + 30, modal_y + 22))

        # URL Box
        box = pygame.Rect(modal_x + 30, modal_y + 70, modal_w - 60, 220)
        pygame.draw.rect(surface, (16, 26, 44), box, border_radius=4)
        pygame.draw.rect(surface, (28, 48, 78), box, width=1, border_radius=4)

        info = [
            ("URL ĐẦU VÀO:", "https://portal-sso.nexаtech.vn/auth/session"),
            ("PUNYCODE CONVERT:", "https://portal-sso.xn--nextech-8fg.vn/auth/session [PHÁT HIỆN KÝ TỰ LẠ]"),
            ("CHỨNG CHỈ SSL:", "CN=nexаtech.vn | Issuer=Self-Signed untrusted CA [RỦI RO CAO]"),
            ("ĐÁNH GIÁ SOC:", "Tấn công giả mạo tên miền kết hợp bắt lén chứng thư số.")
        ]
        ty = box.y + 16
        for l, v in info:
            l_s = font_body.render(l, True, COLOR_CYAN)
            surface.blit(l_s, (box.x + 16, ty))
            v_col = COLOR_RED if "[RỦI RO" in v or "[PHÁT" in v else COLOR_WHITE
            v_lines = wrap_text(v, font_body, box.w - 220)[:2]
            for vi, v_line in enumerate(v_lines):
                surface.blit(font_body.render(v_line, True, v_col), (box.x + 205, ty + vi * 20))
            ty += 46

        # Buttons
        for i, clue in enumerate(self.clues):
            btn_rect = pygame.Rect(modal_x + 30 + i * 390, modal_y + 320, 370, 100)
            is_ext = clue["id"] in self.extracted_clues
            bg_col = (20, 45, 35) if is_ext else (18, 30, 52)
            pygame.draw.rect(surface, bg_col, btn_rect, border_radius=4)
            pygame.draw.rect(surface, COLOR_GREEN if is_ext else COLOR_AMBER, btn_rect, width=2 if is_ext else 1, border_radius=4)

            tag = "✓ ĐÃ LƯU BẰNG CHỨNG" if is_ext else f"[{i+1}] BẤM ĐỂ LƯU BẰNG CHỨNG"
            surface.blit(font_body.render(tag, True, COLOR_GREEN if is_ext else COLOR_CYAN), (btn_rect.x + 12, btn_rect.y + 10))

            lbl_lines = wrap_text(clue["display_label"], font_body, btn_rect.w - 24)[:2]
            for li, line in enumerate(lbl_lines):
                surface.blit(font_body.render(line, True, COLOR_WHITE), (btn_rect.x + 12, btn_rect.y + 32 + li * 20))

            sig_color = COLOR_RED if clue["signal"] == "CRITICAL" else COLOR_AMBER
            sig_surf = font_body.render(f"Mức rủi ro: {clue['signal']}", True, sig_color)
            surface.blit(sig_surf, (btn_rect.x + 12, btn_rect.bottom - 24))
