"""Branching dialogue system with NPC portraits, memory flags, and event callbacks."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Any
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)


@dataclass
class DialogueChoice:
    text: str
    next_node_id: str | None = None
    set_flags: list[str] = field(default_factory=list)
    trigger_event: str | None = None
    action_id: str | None = None  # Maps to scenario action if this choice makes a decision


@dataclass
class DialogueNode:
    node_id: str
    speaker_name: str
    speaker_id: str  # "linh", "minh", "huy", "trang", "khang", "player"
    text: str
    choices: list[DialogueChoice] = field(default_factory=list)
    on_enter_event: str | None = None


class DialogueSystem:
    def __init__(self):
        self.is_active: bool = False
        self.current_tree: dict[str, DialogueNode] = {}
        self.current_node: DialogueNode | None = None
        self.selected_choice: int = 0
        self.flags: set[str] = set()
        self.on_event_callback: Callable[[str, dict], None] | None = None
        self.on_dialogue_finish: Callable[[], None] | None = None
        self.anim_timer: float = 0.0

    def start_dialogue(self, nodes: list[DialogueNode], start_node_id: str = "start",
                       on_finish: Callable[[], None] | None = None):
        self.current_tree = {node.node_id: node for node in nodes}
        if start_node_id not in self.current_tree:
            return
        self.is_active = True
        self.selected_choice = 0
        self.on_dialogue_finish = on_finish
        self._goto_node(start_node_id)

    def _goto_node(self, node_id: str):
        node = self.current_tree.get(node_id)
        if node is None:
            self.close()
            return

        self.current_node = node
        self.selected_choice = 0
        self.anim_timer = 0.0

        if node.on_enter_event and self.on_event_callback:
            self.on_event_callback(node.on_enter_event, {"node_id": node_id})

        # If no choices, create a default "Tiếp tục" choice to advance or close
        if not node.choices:
            node.choices = [DialogueChoice(text="[Tiếp tục...]")]

    def select_choice(self, index: int):
        if not self.current_node or not (0 <= index < len(self.current_node.choices)):
            return

        choice = self.current_node.choices[index]
        for flag in choice.set_flags:
            self.flags.add(flag)

        if choice.trigger_event and self.on_event_callback:
            self.on_event_callback(choice.trigger_event, {
                "choice_text": choice.text,
                "action_id": choice.action_id
            })

        if choice.next_node_id:
            self._goto_node(choice.next_node_id)
        else:
            self.close()

    def close(self):
        self.is_active = False
        self.current_node = None
        if self.on_dialogue_finish:
            cb = self.on_dialogue_finish
            self.on_dialogue_finish = None
            cb()

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Returns True if the event was consumed by the dialogue system."""
        if not self.is_active or not self.current_node:
            return False

        if event.type == pygame.KEYDOWN:
            num_choices = len(self.current_node.choices)
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_choice = (self.selected_choice - 1) % num_choices
                return True
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_choice = (self.selected_choice + 1) % num_choices
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self.select_choice(self.selected_choice)
                return True
            elif pygame.K_1 <= event.key <= pygame.K_9:
                idx = event.key - pygame.K_1
                if idx < num_choices:
                    self.select_choice(idx)
                    return True
            elif event.key == pygame.K_ESCAPE:
                self.close()
                return True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check click on choice buttons
            mx, my = event.pos
            box_y = SCREEN_HEIGHT - 220
            choices_start_y = box_y + 105
            for i, _ in enumerate(self.current_node.choices):
                choice_rect = pygame.Rect(180, choices_start_y + i * 28, 900, 24)
                if choice_rect.collidepoint(mx, my):
                    self.select_choice(i)
                    return True

        return True  # Consume all other inputs when dialogue is open

    def update(self, dt: float):
        if self.is_active:
            self.anim_timer += dt

    def draw(self, surface: pygame.Surface, font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_active or not self.current_node:
            return

        box_w = 1180
        box_h = 220
        box_x = (SCREEN_WIDTH - box_w) // 2
        box_y = SCREEN_HEIGHT - box_h - 20

        # Semi-transparent dark cyber panel
        bg_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg_surf.fill((10, 18, 32, 245))
        surface.blit(bg_surf, (box_x, box_y))
        pygame.draw.rect(surface, (25, 45, 75), (box_x, box_y, box_w, box_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_CYAN, (box_x + 10, box_y), (box_x + 280, box_y), 3)

        # Speaker Portrait Box
        portrait_rect = pygame.Rect(box_x + 20, box_y + 20, 110, 110)
        pygame.draw.rect(surface, (16, 28, 48), portrait_rect, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, portrait_rect, width=1, border_radius=4)
        self._draw_speaker_portrait(surface, self.current_node.speaker_id, portrait_rect)

        # Speaker Name Tag
        name_surf = font_title.render(self.current_node.speaker_name, True, COLOR_CYAN)
        surface.blit(name_surf, (box_x + 150, box_y + 18))

        # Dialogue Text
        text_x = box_x + 150
        text_y = box_y + 48
        # Wrap words
        words = self.current_node.text.split(" ")
        lines = []
        current_line = []
        for word in words:
            test_line = " ".join(current_line + [word])
            if font_body.size(test_line)[0] < box_w - 180:
                current_line.append(word)
            else:
                lines.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            lines.append(" ".join(current_line))

        for line in lines[:3]:  # Up to 3 lines
            line_surf = font_body.render(line, True, COLOR_WHITE)
            surface.blit(line_surf, (text_x, text_y))
            text_y += 22

        # Choices list
        choices_y = box_y + 115
        for i, choice in enumerate(self.current_node.choices[:3]):
            is_selected = (i == self.selected_choice)
            color = COLOR_AMBER if is_selected else COLOR_MUTED
            prefix = "▶ " if is_selected else f"{i + 1}. "
            choice_text = f"{prefix}{choice.text}"

            choice_surf = font_body.render(choice_text, True, color)
            choice_bg = pygame.Rect(text_x - 6, choices_y + i * 28 - 2, 850, 24)
            if is_selected:
                pygame.draw.rect(surface, (20, 38, 64), choice_bg, border_radius=3)
                pygame.draw.rect(surface, COLOR_AMBER, choice_bg, width=1, border_radius=3)
            surface.blit(choice_surf, (text_x, choices_y + i * 28))

    def _draw_speaker_portrait(self, surface: pygame.Surface, speaker_id: str, rect: pygame.Rect):
        cx, cy = rect.centerx, rect.centery
        if speaker_id == "linh":
            pygame.draw.circle(surface, (245, 210, 185), (cx, cy - 8), 24)
            pygame.draw.rect(surface, (20, 18, 25), (cx - 26, cy - 32, 52, 28), border_radius=10)
            pygame.draw.rect(surface, (20, 48, 85), (cx - 28, cy + 16, 56, 38), border_radius=6)
            pygame.draw.circle(surface, COLOR_CYAN, (cx - 18, cy - 6), 5)
        elif speaker_id == "minh":
            pygame.draw.circle(surface, (242, 205, 180), (cx, cy - 8), 24)
            pygame.draw.rect(surface, (35, 25, 20), (cx - 24, cy - 30, 48, 20), border_radius=8)
            pygame.draw.rect(surface, (100, 150, 210), (cx - 26, cy + 16, 52, 38), border_radius=6)
            pygame.draw.rect(surface, (30, 30, 30), (cx - 16, cy - 12, 32, 8), width=2, border_radius=2)
        elif speaker_id == "huy":
            pygame.draw.circle(surface, (235, 195, 170), (cx, cy - 8), 24)
            pygame.draw.rect(surface, (25, 30, 35), (cx - 24, cy - 32, 48, 22), border_radius=8)
            pygame.draw.rect(surface, (30, 40, 50), (cx - 28, cy + 16, 56, 38), border_radius=6)
            pygame.draw.arc(surface, COLOR_AMBER, (cx - 26, cy - 2, 52, 24), 0, 3.14, 4)
        else:
            pygame.draw.circle(surface, (235, 200, 175), (cx, cy - 8), 24)
            pygame.draw.rect(surface, (22, 38, 62), (cx - 28, cy + 16, 56, 38), border_radius=6)
