"""Evidence collection, linking, and Evidence Board UI."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.quest import wrap_text


@dataclass
class EvidenceItem:
    evidence_id: str
    title: str
    category: str  # "EMAIL", "NETWORK", "LOG", "MALWARE", "TESTIMONY"
    detail: str
    signal: str = "INFO"  # "INFO", "WARNING", "CRITICAL"
    source_app: str = "NexaMail"
    is_verified: bool = False
    connected_ids: list[str] = field(default_factory=list)


class EvidenceBoard:
    def __init__(self):
        self.evidence_items: dict[str, EvidenceItem] = {}
        self.selected_id: str | None = None
        self.is_board_open: bool = False
        self.connections: list[tuple[str, str]] = []  # pairs of connected evidence IDs
        self.on_evidence_linked: Callable[[str, str], None] | None = None

    def add_evidence(self, item: EvidenceItem) -> bool:
        if item.evidence_id not in self.evidence_items:
            self.evidence_items[item.evidence_id] = item
            if not self.selected_id:
                self.selected_id = item.evidence_id
            return True
        return False

    def has_evidence(self, evidence_id: str) -> bool:
        return evidence_id in self.evidence_items

    @property
    def collected_count(self) -> int:
        return len(self.evidence_items)

    def link_evidence(self, id_a: str, id_b: str):
        if id_a in self.evidence_items and id_b in self.evidence_items and id_a != id_b:
            pair = (min(id_a, id_b), max(id_a, id_b))
            if pair not in self.connections:
                self.connections.append(pair)
                if self.on_evidence_linked:
                    self.on_evidence_linked(id_a, id_b)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_b:
                self.is_board_open = not self.is_board_open
                return True
            elif event.key == pygame.K_ESCAPE and self.is_board_open:
                self.is_board_open = False
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.is_board_open:
            # Check click on evidence cards
            mx, my = event.pos
            modal_x = (SCREEN_WIDTH - 960) // 2
            modal_y = (SCREEN_HEIGHT - 560) // 2
            cards_start_y = modal_y + 80
            for i, ev_id in enumerate(self.evidence_items.keys()):
                card_rect = pygame.Rect(modal_x + 30, cards_start_y + i * 75, 420, 65)
                if card_rect.collidepoint(mx, my):
                    if self.selected_id and self.selected_id != ev_id:
                        # Auto link when clicking another card
                        self.link_evidence(self.selected_id, ev_id)
                    self.selected_id = ev_id
                    return True
        return False

    def draw_board_modal(self, surface: pygame.Surface, font_header: pygame.font.Font,
                         font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_board_open:
            return

        # Dim background
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 175))
        surface.blit(dim, (0, 0))

        # Modal pinboard
        modal_w, modal_h = 960, 560
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((10, 18, 30, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (25, 45, 75), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_AMBER, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header
        header_surf = font_header.render(f"BẢNG BẰNG CHỨNG ĐIỀU TRA (EVIDENCE BOARD) [B]  ·  {len(self.evidence_items)} MANH MỐI", True, COLOR_AMBER)
        surface.blit(header_surf, (modal_x + 30, modal_y + 24))

        if not self.evidence_items:
            empty_surf = font_title.render("Chưa có bằng chứng nào được thu thập. Hãy tương tác với máy trạm và nhân vật!", True, COLOR_MUTED)
            surface.blit(empty_surf, (modal_x + 60, modal_y + 180))
            return

        # Left Column: Evidence Cards List
        cards_y = modal_y + 80
        for i, (ev_id, item) in enumerate(self.evidence_items.items()):
            is_selected = (ev_id == self.selected_id)
            card_rect = pygame.Rect(modal_x + 30, cards_y + i * 75, 420, 65)

            # Signal color indicator
            sig_color = COLOR_RED if item.signal == "CRITICAL" else (COLOR_AMBER if item.signal == "WARNING" else COLOR_CYAN)

            card_bg = (18, 32, 54) if is_selected else (14, 24, 40)
            pygame.draw.rect(surface, card_bg, card_rect, border_radius=4)
            border_color = COLOR_AMBER if is_selected else (30, 50, 80)
            pygame.draw.rect(surface, border_color, card_rect, width=2 if is_selected else 1, border_radius=4)
            pygame.draw.line(surface, sig_color, (card_rect.x, card_rect.y), (card_rect.x + 4, card_rect.y + card_rect.h), 4)

            # Text
            cat_surf = font_body.render(f"[{item.category}] · {item.source_app}", True, sig_color)
            surface.blit(cat_surf, (card_rect.x + 14, card_rect.y + 8))

            title_lines = wrap_text(item.title, font_body, card_rect.w - 28)[:2]
            for t_i, t_line in enumerate(title_lines):
                title_surf = font_body.render(t_line, True, COLOR_WHITE)
                surface.blit(title_surf, (card_rect.x + 14, card_rect.y + 26 + t_i * 18))

        # Right Column: Detail View of Selected Evidence
        if self.selected_id and self.selected_id in self.evidence_items:
            sel_item = self.evidence_items[self.selected_id]
            detail_x = modal_x + 480
            detail_y = modal_y + 80
            detail_w = 450
            detail_h = 420

            detail_bg = pygame.Surface((detail_w, detail_h), pygame.SRCALPHA)
            detail_bg.fill((16, 28, 46, 230))
            surface.blit(detail_bg, (detail_x, detail_y))
            pygame.draw.rect(surface, (35, 60, 95), (detail_x, detail_y, detail_w, detail_h), width=1, border_radius=4)

            sig_color = COLOR_RED if sel_item.signal == "CRITICAL" else COLOR_AMBER
            h_lines = wrap_text(sel_item.title, font_title, detail_w - 40)[:2]
            for h_i, h_line in enumerate(h_lines):
                h_surf = font_title.render(h_line, True, COLOR_CYAN)
                surface.blit(h_surf, (detail_x + 20, detail_y + 14 + h_i * 24))

            src_y = detail_y + 18 + len(h_lines) * 24
            src_surf = font_body.render(f"Nguồn: {sel_item.source_app}  ·  Mức độ: {sel_item.signal}", True, sig_color)
            surface.blit(src_surf, (detail_x + 20, src_y))

            sep_y = src_y + 24
            pygame.draw.line(surface, (35, 55, 85), (detail_x + 20, sep_y), (detail_x + detail_w - 20, sep_y), 1)

            # Multi-line detail with safe word-wrapping
            d_lines = wrap_text(sel_item.detail, font_body, detail_w - 40)
            for li, line_text in enumerate(d_lines[:12]):
                line_surf = font_body.render(line_text, True, COLOR_WHITE)
                surface.blit(line_surf, (detail_x + 20, sep_y + 10 + li * 22))

            # Connected clues info
            linked_pairs = [p for p in self.connections if self.selected_id in p]
            if linked_pairs:
                conn_header = font_title.render(f"Đã liên kết với {len(linked_pairs)} bằng chứng khác:", True, COLOR_GREEN)
                surface.blit(conn_header, (detail_x + 20, detail_y + 280))

        # Close hint
        close_hint = font_body.render("Nhấn [B] hoặc [ESC] để đóng", True, COLOR_MUTED)
        surface.blit(close_hint, (modal_x + modal_w - 240, modal_y + modal_h - 35))
