"""Mini-Wireshark Packet Analyzer for unencrypted traffic and Wi-Fi sniffing simulation."""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_GREEN, COLOR_MUTED, COLOR_RED, COLOR_WHITE,
    SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class PacketAnalyzer:
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.extracted_clues: set[str] = set()
        self.clues = [
            {
                "id": "packet_plaintext_credential",
                "display_label": "Mật khẩu truyền dưới dạng Plaintext qua HTTP",
                "detail": "Bắt được gói tin POST /api/login mang payload 'user=minh&pass=Secret2026' trên mạng Wi-Fi không có WPA3/VPN.",
                "signal": "CRITICAL",
                "app": "Wi-Fi Analyzer"
            },
            {
                "id": "packet_rogue_bssid",
                "display_label": "Điểm phát BSSID Giả mạo (Evil Twin AP)",
                "detail": "BSSID 00:14:22:01:23:45 phát tên 'NexaTech_Guest' với tín hiệu lạ, không thuộc danh sách hạ tầng AP hợp lệ của SOC.",
                "signal": "CRITICAL",
                "app": "Wi-Fi Analyzer"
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
            modal_x = (SCREEN_WIDTH - 860) // 2
            modal_y = (SCREEN_HEIGHT - 520) // 2
            if pygame.Rect(modal_x + 820, modal_y + 15, 24, 24).collidepoint(mx, my):
                self.close()
                return True
            for i in range(len(self.clues)):
                btn_rect = pygame.Rect(modal_x + 30 + i * 405, modal_y + 390, 395, 75)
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

        modal_w, modal_h = 860, 520
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((10, 18, 30, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (25, 45, 75), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_GREEN, (modal_x + 10, modal_y), (modal_x + 300, modal_y), 3)

        h_surf = font_header.render("BỘ PHÂN TÍCH GÓI TIN MẠNG (PACKET SNIFFER FORENSICS)", True, COLOR_GREEN)
        surface.blit(h_surf, (modal_x + 30, modal_y + 20))

        # Packet Table
        table_rect = pygame.Rect(modal_x + 30, modal_y + 65, modal_w - 60, 300)
        pygame.draw.rect(surface, (14, 22, 36), table_rect, border_radius=4)
        pygame.draw.rect(surface, (25, 45, 75), table_rect, width=1, border_radius=4)

        headers = ["NO.", "TIME", "SOURCE", "DESTINATION", "PROTO", "INFO"]
        hx = [table_rect.x + 10, table_rect.x + 50, table_rect.x + 120, table_rect.x + 280, table_rect.x + 440, table_rect.x + 520]
        for h, x in zip(headers, hx):
            surface.blit(font_title.render(h, True, COLOR_CYAN), (x, table_rect.y + 12))

        pygame.draw.line(surface, (30, 50, 80), (table_rect.x, table_rect.y + 40), (table_rect.right, table_rect.y + 40), 1)

        packets = [
            ("1", "0.001", "192.168.1.105", "8.8.8.8", "DNS", "Standard query 0x12a4 A portal.nexatech.vn"),
            ("2", "0.024", "192.168.1.105", "194.26.29.11", "TCP", "44321 → 80 [SYN] Seq=0 Win=64240"),
            ("3", "0.048", "192.168.1.105", "194.26.29.11", "HTTP", "POST /api/login (application/x-www-form-urlencoded) [LỘ MẬT KHẨU!]")
        ]

        py = table_rect.y + 55
        for p in packets:
            is_bad = "[LỘ" in p[5]
            row_color = COLOR_RED if is_bad else COLOR_WHITE
            if is_bad:
                pygame.draw.rect(surface, (45, 18, 26), (table_rect.x + 4, py - 4, table_rect.w - 8, 30), border_radius=2)
            for val, x in zip(p, hx):
                surface.blit(font_body.render(val, True, row_color), (x, py))
            py += 40

        # Detail of packet 3
        d_text = "PAYLOAD GÓI TIN SỐ 3: user=minh_finance&password=SafePass2026!&otp=839201"
        d_lines = wrap_text(d_text, font_body, table_rect.w - 24)[:2]
        for di, d_line in enumerate(d_lines):
            d_surf = font_body.render(d_line, True, COLOR_AMBER)
            surface.blit(d_surf, (table_rect.x + 12, table_rect.y + 240 + di * 20))

        # Extract buttons (2 clues)
        for i, clue in enumerate(self.clues):
            btn = pygame.Rect(modal_x + 30 + i * 405, modal_y + 390, 395, 75)
            is_ext = clue["id"] in self.extracted_clues
            pygame.draw.rect(surface, (20, 45, 35) if is_ext else (18, 30, 52), btn, border_radius=4)
            pygame.draw.rect(surface, COLOR_GREEN if is_ext else COLOR_AMBER, btn, width=2 if is_ext else 1, border_radius=4)

            t_lbl = f"[✓ ĐÃ LƯU] {clue['display_label']}" if is_ext else f"[{i + 1}] BẤM LƯU BẰNG CHỨNG:\n{clue['display_label']}"
            btn_lines = wrap_text(t_lbl, font_title, btn.w - 24)[:2]
            btn_start_y = btn.y + (btn.h - len(btn_lines) * 22) // 2
            for bi, b_line in enumerate(btn_lines):
                c_lbl = COLOR_GREEN if is_ext else COLOR_WHITE
                surface.blit(font_title.render(b_line, True, c_lbl), (btn.x + 14, btn_start_y + bi * 22))
