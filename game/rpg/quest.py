"""Quest Manager and Quest Journal System."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)


@dataclass
class QuestObjective:
    objective_id: str
    description: str
    target_npc: str | None = None
    target_prop: str | None = None
    is_completed: bool = False
    is_optional: bool = False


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


class QuestManager:
    def __init__(self):
        self.quests: dict[str, Quest] = {}
        self.active_quest_id: str | None = None
        self.is_journal_open: bool = False
        self.on_objective_complete: Callable[[str, str], None] | None = None
        self.on_quest_complete: Callable[[str], None] | None = None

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
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_j:
                self.is_journal_open = not self.is_journal_open
                return True
            elif event.key == pygame.K_ESCAPE and self.is_journal_open:
                self.is_journal_open = False
                return True
        return False

    def draw_hud_tracker(self, surface: pygame.Surface, font_title: pygame.font.Font, font_body: pygame.font.Font):
        """Draw active quest objective in top-left HUD corner."""
        quest = self.active_quest
        if not quest or quest.is_completed or not quest.active_objective:
            return

        box_w, box_h = 360, 68
        box_x, box_y = 20, 20

        bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg.fill((12, 22, 38, 210))
        surface.blit(bg, (box_x, box_y))
        pygame.draw.rect(surface, (25, 45, 75), (box_x, box_y, box_w, box_h), width=1, border_radius=4)
        pygame.draw.line(surface, COLOR_AMBER, (box_x, box_y), (box_x + 4, box_y + box_h), 4)

        # Title
        title_surf = font_title.render(f"NHIỆM VỤ: {quest.title}", True, COLOR_AMBER)
        surface.blit(title_surf, (box_x + 14, box_y + 8))

        # Objective
        obj_text = f"▶ {quest.active_objective.description}"
        obj_surf = font_body.render(obj_text, True, COLOR_WHITE)
        surface.blit(obj_surf, (box_x + 14, box_y + 34))

    def draw_journal_modal(self, surface: pygame.Surface, font_header: pygame.font.Font,
                           font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_journal_open:
            return

        # Dim background
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        surface.blit(dim, (0, 0))

        # Modal window
        modal_w, modal_h = 800, 520
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((12, 22, 38, 250))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 10, modal_y), (modal_x + 300, modal_y), 3)

        # Header
        header_surf = font_header.render("SỔ TAY NHIỆM VỤ (QUEST JOURNAL) [J]", True, COLOR_CYAN)
        surface.blit(header_surf, (modal_x + 30, modal_y + 24))

        quest = self.active_quest
        if quest:
            # Quest Title & Category
            title_surf = font_title.render(f"CHIẾN DỊCH: {quest.title}", True, COLOR_AMBER)
            cat_surf = font_body.render(f"LĨNH VỰC: {quest.category}", True, COLOR_MUTED)
            surface.blit(title_surf, (modal_x + 30, modal_y + 68))
            surface.blit(cat_surf, (modal_x + 30, modal_y + 96))

            desc_surf = font_body.render(quest.description, True, COLOR_WHITE)
            surface.blit(desc_surf, (modal_x + 30, modal_y + 124))

            # Objectives list
            obj_start_y = modal_y + 165
            subhead = font_title.render("CÁC MỤC TIÊU CẦN THỰC HIỆN:", True, COLOR_CYAN)
            surface.blit(subhead, (modal_x + 30, obj_start_y))

            for i, obj in enumerate(quest.objectives):
                row_y = obj_start_y + 36 + i * 40
                is_active = (i == quest.current_objective_idx and not quest.is_completed)

                check_color = COLOR_GREEN if obj.is_completed else (COLOR_AMBER if is_active else COLOR_MUTED)
                check_char = "✓" if obj.is_completed else ("▶" if is_active else "○")

                char_surf = font_title.render(check_char, True, check_color)
                surface.blit(char_surf, (modal_x + 36, row_y))

                desc_color = COLOR_WHITE if (is_active or obj.is_completed) else COLOR_MUTED
                text_surf = font_body.render(obj.description, True, desc_color)
                surface.blit(text_surf, (modal_x + 65, row_y + 2))

        # Close hint
        close_hint = font_body.render("Nhấn [J] hoặc [ESC] để đóng", True, COLOR_MUTED)
        surface.blit(close_hint, (modal_x + modal_w - 240, modal_y + modal_h - 35))
