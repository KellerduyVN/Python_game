"""Malware Sandbox and File Quarantine mini-game."""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class MalwareSandbox:
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.is_quarantined: bool = False
        self.extracted_clues: set[str] = set()

    def open(self):
        self.is_open = True

    def close(self):
        self.is_open = False

    def quarantine_file(self):
        self.is_quarantined = True
        clues = [
            {
                "id": "malware_double_extension",
                "display_label": "Mã độc Đuôi Kép .pdf.exe (Ransomware Dropper)",
                "detail": "Tệp tin ngụy trang dưới dạng 'Bao_cao_tai_chinh.pdf.exe', hash SHA-256 trùng khớp với mẫu LockBit 3.0.",
                "signal": "CRITICAL",
                "app": "Sandbox"
            },
            {
                "id": "malware_shadow_delete",
                "display_label": "Lệnh vssadmin xóa toàn bộ bản sao lưu Shadow Copies",
                "detail": "Tiến trình malware gọi 'vssadmin.exe delete shadows /all /quiet' để vô hiệu hóa hoàn toàn cơ chế phục hồi tệp của hệ thống.",
                "signal": "CRITICAL",
                "app": "Sandbox"
            }
        ]
        for clue in clues:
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
            btn_rect = pygame.Rect(modal_x + 30, modal_y + 360, 780, 80)
            if btn_rect.collidepoint(mx, my):
                self.quarantine_file()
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
        pygame.draw.line(surface, COLOR_RED, (modal_x + 10, modal_y), (modal_x + 300, modal_y), 3)

        h_surf = font_header.render("HỘP CÁCH LY MÃ ĐỘC (MALWARE SANDBOX FORENSICS)", True, COLOR_RED)
        surface.blit(h_surf, (modal_x + 30, modal_y + 22))

        # File Analysis Box
        box = pygame.Rect(modal_x + 30, modal_y + 65, modal_w - 60, 260)
        pygame.draw.rect(surface, (16, 26, 44), box, border_radius=4)
        pygame.draw.rect(surface, (28, 48, 78), box, width=1, border_radius=4)

        info = [
            ("TÊN TỆP TIN:", "Bao_cao_luong_thuong_Q4.pdf.exe [ĐUÔI KÉP NGUY HIỂM]"),
            ("LOẠI TỆP:", "PE32+ executable (GUI) x86-64, for MS Windows"),
            ("SHA-256 HASH:", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
            ("KẾT QUẢ VIRUSTOTAL:", "64/72 Engines phát hiện mã độc (Trojan.Ransom.Lockbit)"),
            ("HÀNH VI PHÂN TÍCH:", "Thử truy cập Volume Shadow Copy để vô hiệu hóa khôi phục hệ thống.")
        ]
        ty = box.y + 14
        for l, v in info:
            l_s = font_body.render(l, True, COLOR_CYAN)
            surface.blit(l_s, (box.x + 16, ty))
            v_col = COLOR_RED if "[ĐUÔI" in v or "Trojan" in v else COLOR_WHITE
            v_lines = wrap_text(v, font_body, box.w - 210)[:2]
            for vi, v_line in enumerate(v_lines):
                surface.blit(font_body.render(v_line, True, v_col), (box.x + 195, ty + vi * 20))
            ty += 44

        # Quarantine Button
        btn = pygame.Rect(modal_x + 30, modal_y + 360, modal_w - 60, 80)
        btn_bg = (20, 50, 35) if self.is_quarantined else (60, 20, 30)
        pygame.draw.rect(surface, btn_bg, btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if self.is_quarantined else COLOR_RED, btn, width=2, border_radius=4)

        btn_text = "✓ ĐÃ CÔ LẬP MÃ ĐỘC VÀ LƯU BẰNG CHỨNG" if self.is_quarantined else "🚨 CÔ LẬP FILE NGAY LẬP TỨC (QUARANTINE TO EVIDENCE BOARD)"
        btn_lines = wrap_text(btn_text, font_title, btn.w - 40)[:2]
        btn_start_y = btn.y + (btn.h - len(btn_lines) * 24) // 2
        for bi, b_line in enumerate(btn_lines):
            surface.blit(font_title.render(b_line, True, COLOR_WHITE), (btn.x + 20, btn_start_y + bi * 24))
