"""Quest Manager and Quest Journal System with dynamic text wrapping, cards, and scrolling."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)


def wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
    """Break text into lines that strictly fit within max_width using the given pygame font.
    Handles Vietnamese diacritics, punctuation, and breaks unbroken tokens that exceed max_width.
    """
    if max_width <= 20:
        return [str(text)]
    lines: list[str] = []
    for paragraph in str(text).splitlines() or [""]:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        cur = ""
        for w in words:
            # Handle exceptionally long words/tokens that exceed max_width by themselves
            if font.size(w)[0] > max_width:
                if cur:
                    lines.append(cur)
                    cur = ""
                sub_w = ""
                for char in w:
                    if font.size(sub_w + char)[0] > max_width:
                        lines.append(sub_w)
                        sub_w = char
                    else:
                        sub_w += char
                cur = sub_w
                continue

            candidate = f"{cur} {w}".strip() if cur else w
            if cur and font.size(candidate)[0] > max_width:
                lines.append(cur)
                cur = w
            else:
                cur = candidate
        if cur:
            lines.append(cur)
    return lines or [""]


@dataclass
class QuestObjective:
    objective_id: str
    description: str
    target_npc: str | None = None
    target_prop: str | None = None
    is_completed: bool = False
    is_optional: bool = False
    title: str = ""


@dataclass
class Quest:
    quest_id: str
    title: str
    category: str
    description: str
    objectives: list[QuestObjective] = field(default_factory=list)
    current_objective_idx: int = 0
    is_completed: bool = False
    reward_score: int = 100

    @property
    def active_objective(self) -> QuestObjective | None:
        if self.is_completed or self.current_objective_idx >= len(self.objectives):
            return None
        return self.objectives[self.current_objective_idx]


def get_objective_title(obj: QuestObjective, index: int) -> str:
    """Return a concise, informative title for an evidence step / quest objective."""
    if obj.title:
        return obj.title
    # If description contains a colon prefix (e.g. "ỨNG CỨU KHẨN CẤP: Chạy sang...")
    if ":" in obj.description and len(obj.description.split(":", 1)[0]) < 28:
        prefix = obj.description.split(":", 1)[0].strip()
        return prefix
    if obj.target_npc:
        return f"Gặp gỡ & Phối hợp: {obj.target_npc.capitalize()}"
    if obj.target_prop:
        clean_prop = obj.target_prop.replace("_", " ").title()
        return f"Khảo sát thiết bị: {clean_prop}"
    return f"Mục tiêu điều tra #{index + 1}"


class QuestManager:
    def __init__(self):
        self.quests: dict[str, Quest] = {}
        self.active_quest_id: str | None = None
        self.is_journal_open: bool = False
        self.scroll_y: float = 0.0
        self.max_scroll: float = 0.0
        self.on_objective_complete: Callable[[str, str], None] | None = None
        self.on_quest_complete: Callable[[str], None] | None = None
        self._close_btn_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._scrollbar_track: pygame.Rect = pygame.Rect(0, 0, 0, 0)

    def add_quest(self, quest: Quest, set_active: bool = True):
        self.quests[quest.quest_id] = quest
        if set_active or self.active_quest_id is None:
            self.active_quest_id = quest.quest_id

    @property
    def active_quest(self) -> Quest | None:
        if not self.active_quest_id:
            return None
        return self.quests.get(self.active_quest_id)

    def advance_objective(self, quest_id: str | None = None) -> bool:
        qid = quest_id or self.active_quest_id
        quest = self.quests.get(qid) if qid else None
        if not quest or quest.is_completed:
            return False

        idx = quest.current_objective_idx
        if idx < len(quest.objectives):
            obj = quest.objectives[idx]
            obj.is_completed = True
            quest.current_objective_idx += 1

            if self.on_objective_complete:
                self.on_objective_complete(quest.quest_id, obj.objective_id)

            if quest.current_objective_idx >= len(quest.objectives):
                quest.is_completed = True
                if self.on_quest_complete:
                    self.on_quest_complete(quest.quest_id)
            return True
        return False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.is_journal_open:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_j:
                self.is_journal_open = True
                self.scroll_y = 0.0
                return True
            return False

        # When journal modal is open
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_j, pygame.K_ESCAPE):
                self.is_journal_open = False
                return True
            elif event.key == pygame.K_UP:
                self.scroll_y = max(0.0, self.scroll_y - 45.0)
                return True
            elif event.key == pygame.K_DOWN:
                self.scroll_y = min(self.max_scroll, self.scroll_y + 45.0)
                return True
            elif event.key == pygame.K_PAGEUP:
                self.scroll_y = max(0.0, self.scroll_y - 140.0)
                return True
            elif event.key == pygame.K_PAGEDOWN:
                self.scroll_y = min(self.max_scroll, self.scroll_y + 140.0)
                return True
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0.0, min(self.max_scroll, self.scroll_y - event.y * 36.0))
            return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self._close_btn_rect.collidepoint(mx, my):
                self.is_journal_open = False
                return True
            if self._scrollbar_track.width > 0 and self._scrollbar_track.collidepoint(mx, my) and self.max_scroll > 0:
                rel_y = my - self._scrollbar_track.y
                pct = max(0.0, min(1.0, rel_y / max(1, self._scrollbar_track.height)))
                self.scroll_y = pct * self.max_scroll
                return True
            return True
        return False

    def draw_hud_tracker(self, surface: pygame.Surface, font_title: pygame.font.Font, font_body: pygame.font.Font):
        """Draw active quest objective in top-left HUD corner with auto-wrapping."""
        quest = self.active_quest
        if not quest or quest.is_completed or not quest.active_objective:
            return

        box_w = 380
        box_x, box_y = 20, 20

        # Wrap active objective description
        obj_text = f"▶ {quest.active_objective.description}"
        desc_lines = wrap_text(obj_text, font_body, box_w - 32)[:3]  # Max 3 lines in HUD
        box_h = max(68, 34 + len(desc_lines) * 20 + 8)

        bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg.fill((12, 22, 38, 220))
        surface.blit(bg, (box_x, box_y))
        pygame.draw.rect(surface, (25, 45, 75), (box_x, box_y, box_w, box_h), width=1, border_radius=4)
        pygame.draw.line(surface, COLOR_AMBER, (box_x, box_y), (box_x, box_y + box_h), 4)

        # Title
        title_surf = font_title.render(f"NHIỆM VỤ: {quest.title}", True, COLOR_AMBER)
        surface.blit(title_surf, (box_x + 14, box_y + 8))

        # Objective lines
        for li, line in enumerate(desc_lines):
            line_surf = font_body.render(line, True, COLOR_WHITE)
            surface.blit(line_surf, (box_x + 14, box_y + 32 + li * 20))

    def draw_journal_modal(self, surface: pygame.Surface, font_header: pygame.font.Font,
                           font_title: pygame.font.Font, font_body: pygame.font.Font,
                           font_small: pygame.font.Font | None = None):
        if not self.is_journal_open:
            return

        f_small = font_small or font_body

        # 1. Dim background
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 185))
        surface.blit(dim, (0, 0))

        # 2. Modal window frame
        modal_w, modal_h = 880, 560
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((11, 20, 34, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 15, modal_y), (modal_x + 380, modal_y), 3)
        pygame.draw.line(surface, COLOR_AMBER, (modal_x + 390, modal_y), (modal_x + 480, modal_y), 2)

        # 3. Header bar
        header_surf = font_header.render("SỔ TAY NHIỆM VỤ // QUEST JOURNAL [J]", True, COLOR_CYAN)
        surface.blit(header_surf, (modal_x + 28, modal_y + 18))

        self._close_btn_rect = pygame.Rect(modal_x + modal_w - 110, modal_y + 18, 85, 28)
        pygame.draw.rect(surface, (18, 32, 52), self._close_btn_rect, border_radius=4)
        pygame.draw.rect(surface, (45, 75, 115), self._close_btn_rect, width=1, border_radius=4)
        close_lbl = f_small.render("[✕ ĐÓNG]", True, COLOR_WHITE)
        surface.blit(close_lbl, close_lbl.get_rect(center=self._close_btn_rect.center))

        quest = self.active_quest
        if not quest:
            empty_surf = font_title.render("Hiện tại chưa có nhiệm vụ nào đang kích hoạt.", True, COLOR_MUTED)
            surface.blit(empty_surf, (modal_x + 40, modal_y + 180))
            return

        # 4. Quest Overview Panel
        box_r = pygame.Rect(modal_x + 24, modal_y + 56, modal_w - 48, 88)
        pygame.draw.rect(surface, (15, 26, 44), box_r, border_radius=6)
        pygame.draw.rect(surface, (28, 50, 80), box_r, width=1, border_radius=6)
        pygame.draw.line(surface, COLOR_AMBER, (box_r.x, box_r.y), (box_r.x, box_r.bottom), 4)

        # Row 1: Title, Category & Progress
        completed_count = sum(1 for o in quest.objectives if o.is_completed)
        total_count = len(quest.objectives)
        is_all_done = (completed_count == total_count and total_count > 0)

        title_surf = font_title.render(f"CHIẾN DỊCH: {quest.title}", True, COLOR_AMBER)
        surface.blit(title_surf, (box_r.x + 14, box_r.y + 10))

        cat_surf = f_small.render(f"[{quest.category}]", True, COLOR_CYAN)
        surface.blit(cat_surf, (box_r.x + 14 + title_surf.get_width() + 12, box_r.y + 13))

        prog_color = COLOR_GREEN if is_all_done else COLOR_AMBER
        prog_surf = font_title.render(f"TIẾN ĐỘ: {completed_count}/{total_count} BƯỚC", True, prog_color)
        surface.blit(prog_surf, (box_r.right - prog_surf.get_width() - 14, box_r.y + 10))

        # Row 2: Wrapped Quest Description
        desc_lines = wrap_text(quest.description, font_body, box_r.width - 32)[:2]
        for d_i, d_line in enumerate(desc_lines):
            d_surf = font_body.render(d_line, True, COLOR_WHITE)
            surface.blit(d_surf, (box_r.x + 14, box_r.y + 38 + d_i * 20))

        # 5. Section Header
        sec_y = modal_y + 152
        sec_title = font_title.render("CÁC BƯỚC BẰNG CHỨNG & MỤC TIÊU ĐIỀU TRA (EVIDENCE STEPS)", True, COLOR_CYAN)
        surface.blit(sec_title, (modal_x + 26, sec_y))

        sec_sub = f_small.render(f"({completed_count}/{total_count} BƯỚC ĐÃ XÁC MINH)", True, COLOR_GREEN if is_all_done else COLOR_MUTED)
        surface.blit(sec_sub, (modal_x + 26 + sec_title.get_width() + 12, sec_y + 3))

        # 6. Scrollable Evidence Steps List Area
        list_rect = pygame.Rect(modal_x + 24, modal_y + 180, modal_w - 48, 330)
        gap = 10

        # Pre-wrap descriptions and calculate dynamic heights for all cards
        card_data = []
        total_content_h = 0
        card_w_full = list_rect.width

        for i, obj in enumerate(quest.objectives):
            # Text area width inside card: padding left 20, padding right 18 -> w - 38
            # If scrollbar might be present, reserve 16px
            text_max_w = card_w_full - 54
            lines = wrap_text(obj.description, font_body, text_max_w)
            card_h = max(66, 36 + len(lines) * 20 + 8)
            card_data.append((obj, lines, card_h))
            total_content_h += card_h + gap

        if card_data:
            total_content_h -= gap

        has_scroll = total_content_h > list_rect.height
        self.max_scroll = max(0.0, float(total_content_h - list_rect.height)) if has_scroll else 0.0
        self.scroll_y = max(0.0, min(self.scroll_y, self.max_scroll))

        card_w = list_rect.width - (16 if has_scroll else 0)

        # Draw cards with clipping
        surface.set_clip(list_rect)

        cur_y = list_rect.y - int(self.scroll_y)
        for i, (obj, lines, card_h) in enumerate(card_data):
            card_r = pygame.Rect(list_rect.x, cur_y, card_w, card_h)

            # Render only if within visible list area
            if card_r.bottom >= list_rect.top and card_r.top <= list_rect.bottom:
                is_active = (i == quest.current_objective_idx and not quest.is_completed)
                is_completed = obj.is_completed

                if is_completed:
                    bg_color = (13, 28, 38)
                    border_color = (25, 75, 55)
                    accent_color = COLOR_GREEN
                    badge_tag = "[✓ ĐÃ HOÀN THÀNH]"
                    badge_color = COLOR_GREEN
                    desc_color = (185, 230, 205)
                    title_color = COLOR_GREEN
                elif is_active:
                    bg_color = (16, 32, 54)
                    border_color = COLOR_CYAN
                    accent_color = COLOR_CYAN
                    badge_tag = "[▶ ĐANG ĐIỀU TRA]"
                    badge_color = COLOR_CYAN
                    desc_color = COLOR_WHITE
                    title_color = COLOR_WHITE
                else:
                    bg_color = (11, 20, 32)
                    border_color = (24, 40, 60)
                    accent_color = (35, 55, 80)
                    badge_tag = "[○ CHƯA THỰC HIỆN]"
                    badge_color = COLOR_MUTED
                    desc_color = COLOR_MUTED
                    title_color = COLOR_MUTED

                # Card box & border
                pygame.draw.rect(surface, bg_color, card_r, border_radius=5)
                pygame.draw.rect(surface, border_color, card_r, width=2 if is_active else 1, border_radius=5)
                pygame.draw.line(surface, accent_color, (card_r.x, card_r.y), (card_r.x, card_r.bottom), 4)

                # Card Header Row
                badge_surf = f_small.render(badge_tag, True, badge_color)
                surface.blit(badge_surf, (card_r.x + 16, card_r.y + 9))

                step_title = get_objective_title(obj, i)
                title_surf = font_title.render(f"BƯỚC {i + 1:02d} · {step_title}", True, title_color)
                surface.blit(title_surf, (card_r.x + 16 + badge_surf.get_width() + 12, card_r.y + 7))

                # Target Info Tag on right
                if obj.target_npc:
                    target_str = f"MỤC TIÊU: {obj.target_npc.upper()}"
                    t_col = COLOR_CYAN if is_active else COLOR_MUTED
                elif obj.target_prop:
                    target_str = f"THIẾT BỊ: {obj.target_prop.upper()}"
                    t_col = COLOR_AMBER if is_active else COLOR_MUTED
                else:
                    target_str = "AN TOÀN SỐ"
                    t_col = COLOR_MUTED

                target_surf = f_small.render(target_str, True, t_col)
                surface.blit(target_surf, (card_r.right - target_surf.get_width() - 14, card_r.y + 9))

                # Card Description Lines (Guaranteed 0 overflow)
                for li, line in enumerate(lines):
                    line_surf = font_body.render(line, True, desc_color)
                    surface.blit(line_surf, (card_r.x + 18, card_r.y + 34 + li * 20))

            cur_y += card_h + gap

        # Remove clipping
        surface.set_clip(None)

        # 7. Draw Scrollbar if content exceeds view area
        if has_scroll and self.max_scroll > 0:
            self._scrollbar_track = pygame.Rect(list_rect.right - 8, list_rect.y, 6, list_rect.height)
            pygame.draw.rect(surface, (16, 28, 44), self._scrollbar_track, border_radius=3)
            pygame.draw.rect(surface, (28, 48, 72), self._scrollbar_track, width=1, border_radius=3)

            thumb_h = max(32, int(list_rect.height * (list_rect.height / total_content_h)))
            thumb_y = list_rect.y + int((list_rect.height - thumb_h) * (self.scroll_y / self.max_scroll))
            pygame.draw.rect(surface, COLOR_CYAN, (self._scrollbar_track.x, thumb_y, 6, thumb_h), border_radius=3)
        else:
            self._scrollbar_track = pygame.Rect(0, 0, 0, 0)

        # 8. Footer Bar
        sep_y = modal_y + modal_h - 42
        pygame.draw.line(surface, (25, 45, 70), (modal_x + 24, sep_y), (modal_x + modal_w - 24, sep_y), 1)

        hint_surf = f_small.render("[Cuộn chuột / Phím ↑↓] Cuộn danh sách bước  ·  [J] hoặc [ESC] Đóng sổ tay", True, COLOR_MUTED)
        surface.blit(hint_surf, (modal_x + 26, modal_y + modal_h - 28))

        # Mini Progress Bar
        bar_w, bar_h = 150, 8
        bar_x = modal_x + modal_w - 26 - bar_w
        bar_y = modal_y + modal_h - 24
        pygame.draw.rect(surface, (18, 30, 48), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
        pygame.draw.rect(surface, (30, 52, 80), (bar_x, bar_y, bar_w, bar_h), width=1, border_radius=4)

        if total_count > 0 and completed_count > 0:
            fill_w = int(bar_w * (completed_count / total_count))
            fill_col = COLOR_GREEN if is_all_done else COLOR_CYAN
            pygame.draw.rect(surface, fill_col, (bar_x, bar_y, fill_w, bar_h), border_radius=4)
