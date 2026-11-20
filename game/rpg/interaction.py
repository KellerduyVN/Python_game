"""Interaction manager for props, NPCs, and interactive triggers."""
from __future__ import annotations

import math
from typing import Callable, Any
import pygame
from game.rpg.constants import (
    COLOR_CYAN, COLOR_DARK_PANEL, COLOR_MUTED, COLOR_WHITE, INTERACTION_RADIUS
)
from game.rpg.entities import NPC
from game.rpg.world import InteractiveProp


class InteractionSystem:
    def __init__(self):
        self.active_target: NPC | InteractiveProp | None = None
        self.prompt_text: str = ""
        self.custom_callbacks: dict[str, Callable[[], None]] = {}

    def register_callback(self, target_id: str, callback: Callable[[], None]):
        self.custom_callbacks[target_id] = callback

    def update(self, player_x: float, player_y: float, nearest_npc: NPC | None, nearest_prop: InteractiveProp | None):
        """Determine what the player is closest to and can interact with."""
        d_npc = math.hypot(nearest_npc.center_x - player_x, nearest_npc.center_y - player_y) if nearest_npc else 9999.0
        d_prop = math.hypot(nearest_prop.center_x - player_x, nearest_prop.center_y - player_y) if nearest_prop else 9999.0

        if d_npc <= INTERACTION_RADIUS and d_npc <= d_prop:
            self.active_target = nearest_npc
            self.prompt_text = f"[E] Nói chuyện với {nearest_npc.name.split('—')[0].strip()}"
        elif d_prop <= INTERACTION_RADIUS:
            self.active_target = nearest_prop
            self.prompt_text = f"[E] {nearest_prop.prompt}"
        else:
            self.active_target = None
            self.prompt_text = ""

    def trigger_interaction(self, on_npc_talk: Callable[[NPC], None] | None = None,
                            on_prop_interact: Callable[[InteractiveProp], None] | None = None) -> bool:
        if not self.active_target:
            return False

        target_id = getattr(self.active_target, "npc_id", None) or getattr(self.active_target, "prop_id", None)
        if target_id and target_id in self.custom_callbacks:
            self.custom_callbacks[target_id]()
            return True

        if isinstance(self.active_target, NPC) and on_npc_talk:
            on_npc_talk(self.active_target)
            return True
        elif isinstance(self.active_target, InteractiveProp) and on_prop_interact:
            on_prop_interact(self.active_target)
            return True

        return False

    def draw_prompt(self, surface: pygame.Surface, font: pygame.font.Font, cam_to_screen):
        if not self.active_target or not self.prompt_text:
            return

        tx = self.active_target.center_x
        ty = self.active_target.y - 20
        sx, sy = cam_to_screen(tx, ty)

        # Floating interactive prompt box
        text_surf = font.render(self.prompt_text, True, COLOR_WHITE)
        pad_x, pad_y = 12, 6
        box_w = text_surf.get_width() + pad_x * 2
        box_h = text_surf.get_height() + pad_y * 2
        box_rect = pygame.Rect(sx - box_w // 2, sy - box_h, box_w, box_h)

        # Panel styling
        bg_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg_surf.fill((12, 22, 38, 230))
        surface.blit(bg_surf, box_rect)
        pygame.draw.rect(surface, COLOR_CYAN, box_rect, width=1, border_radius=4)
        surface.blit(text_surf, (box_rect.x + pad_x, box_rect.y + pad_y))
