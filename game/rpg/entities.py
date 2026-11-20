"""NPC entities, behaviors, and visual character renderings."""
from __future__ import annotations

import math
from typing import Any
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_GREEN, COLOR_MUTED, COLOR_RED, COLOR_WHITE,
    GROUND_Y, PLAYER_HEIGHT, PLAYER_WIDTH, STATE_IDLE, STATE_PANICKING,
    STATE_PATROL, STATE_TALKING, STATE_WORKING
)


class Entity:
    def __init__(self, x: float, y: float, width: int = PLAYER_WIDTH, height: int = PLAYER_HEIGHT):
        self.x: float = x
        self.y: float = y
        self.width: int = width
        self.height: int = height
        self.facing_right: bool = True
        self.anim_time: float = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2


class NPC(Entity):
    def __init__(self, npc_id: str, name: str, role: str, x: float,
                 y: float = GROUND_Y - PLAYER_HEIGHT, facing_right: bool = True):
        super().__init__(x, y)
        self.npc_id: str = npc_id
        self.name: str = name
        self.role: str = role
        self.facing_right: bool = facing_right
        self.state: str = STATE_IDLE
        self.has_quest: bool = False
        self.has_alert: bool = False
        self.dialogue_tree_id: str | None = None
        self.waypoints: list[float] = [x]
        self.current_waypoint_idx: int = 0
        self.patrol_speed: float = 80.0
        self.idle_timer: float = 0.0

    def update(self, dt: float):
        self.anim_time += dt

        if self.state == STATE_PANICKING:
            # Shake in place nervously or pace back and forth
            self.x += math.sin(self.anim_time * 18.0) * 0.8
        elif self.state == STATE_PATROL and len(self.waypoints) > 1:
            target_x = self.waypoints[self.current_waypoint_idx]
            dist = target_x - self.x
            if abs(dist) < 5.0:
                self.current_waypoint_idx = (self.current_waypoint_idx + 1) % len(self.waypoints)
            else:
                self.facing_right = dist > 0
                step = math.copysign(min(abs(dist), self.patrol_speed * dt), dist)
                self.x += step

    def draw(self, surface: pygame.Surface, cam_to_screen):
        sx = cam_to_screen(self.x, self.y)
        screen_x, screen_y = sx[0], sx[1]

        # Shadow
        shadow_rect = pygame.Rect(screen_x + 6, screen_y + self.height - 4, self.width - 12, 8)
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 80), (0, 0, shadow_rect.width, shadow_rect.height))
        surface.blit(shadow_surf, shadow_rect)

        # Subtle idle bobbing
        bob = math.sin(self.anim_time * 3.0) * 1.5 if self.state != STATE_PANICKING else math.sin(self.anim_time * 16.0) * 2.0
        cy = screen_y - bob

        # Render specific NPC visually
        if self.npc_id == "linh":
            self._draw_linh(surface, screen_x, cy)
        elif self.npc_id == "minh":
            self._draw_minh(surface, screen_x, cy)
        elif self.npc_id == "huy":
            self._draw_huy(surface, screen_x, cy)
        elif self.npc_id == "trang":
            self._draw_trang(surface, screen_x, cy)
        elif self.npc_id == "khang":
            self._draw_khang(surface, screen_x, cy)
        else:
            self._draw_generic(surface, screen_x, cy)

        # Floating Indicator (Quest mark '!' or Warning '!')
        if self.has_quest or self.has_alert:
            float_y = screen_y - 24 + math.sin(self.anim_time * 4.0) * 4.0
            mark_color = COLOR_RED if self.has_alert else COLOR_AMBER
            # Badge background
            badge_rect = pygame.Rect(screen_x + self.width // 2 - 10, int(float_y), 20, 20)
            pygame.draw.rect(surface, (14, 25, 45), badge_rect, border_radius=10)
            pygame.draw.rect(surface, mark_color, badge_rect, width=2, border_radius=10)
            # Exclamation
            pygame.draw.line(surface, mark_color, (badge_rect.centerx, badge_rect.y + 4),
                             (badge_rect.centerx, badge_rect.y + 11), 2)
            pygame.draw.circle(surface, mark_color, (badge_rect.centerx, badge_rect.y + 15), 1)

    def _draw_linh(self, surface: pygame.Surface, x: float, cy: float):
        """Linh: SOC Team Lead — Navy Blue Blazer, Cyan Comms Headset, Confident stance."""
        # Legs
        pygame.draw.rect(surface, (15, 22, 35), (x + 13, cy + 50, 9, 28), border_radius=3)
        pygame.draw.rect(surface, (15, 22, 35), (x + 26, cy + 50, 9, 28), border_radius=3)
        # Blazer (Navy blue)
        pygame.draw.rect(surface, (20, 48, 85), (x + 10, cy + 24, 28, 30), border_radius=4)
        pygame.draw.polygon(surface, COLOR_WHITE, [(x + 20, cy + 24), (x + 28, cy + 24), (x + 24, cy + 38)])
        # Head & Hair (Long black hair with cyan ear piece)
        pygame.draw.circle(surface, (245, 210, 185), (int(x + 24), int(cy + 14)), 11)
        pygame.draw.rect(surface, (20, 18, 25), (x + 10, cy + 2, 28, 14), border_radius=5)
        pygame.draw.rect(surface, (20, 18, 25), (x + 9, cy + 12, 6, 20), border_radius=2)
        # SOC Headset
        pygame.draw.arc(surface, COLOR_CYAN, (x + 12, cy + 4, 24, 20), 0.2, math.pi * 0.8, 2)
        pygame.draw.circle(surface, COLOR_CYAN, (int(x + 14), int(cy + 16)), 3)

    def _draw_minh(self, surface: pygame.Surface, x: float, cy: float):
        """Minh: Office Worker — Light Blue Shirt, Khaki Pants, Anxious/Sweat when panicking."""
        # Khaki Pants
        pygame.draw.rect(surface, (70, 60, 45), (x + 13, cy + 50, 9, 28), border_radius=3)
        pygame.draw.rect(surface, (70, 60, 45), (x + 26, cy + 50, 9, 28), border_radius=3)
        # Light Blue Shirt
        pygame.draw.rect(surface, (100, 150, 210), (x + 10, cy + 24, 28, 30), border_radius=4)
        # Tie
        pygame.draw.line(surface, (180, 50, 50), (x + 24, cy + 26), (x + 24, cy + 44), 3)
        # Head
        pygame.draw.circle(surface, (242, 205, 180), (int(x + 24), int(cy + 14)), 11)
        pygame.draw.rect(surface, (35, 25, 20), (x + 12, cy + 3, 24, 10), border_radius=4)
        # Glasses
        pygame.draw.rect(surface, (30, 30, 30), (x + 17, cy + 12, 14, 4), width=1, border_radius=1)
        # Panic sweat drop
        if self.state == STATE_PANICKING:
            pygame.draw.circle(surface, COLOR_CYAN, (int(x + 36), int(cy + 10)), 3)

    def _draw_huy(self, surface: pygame.Surface, x: float, cy: float):
        """Huy: IT Technician — Dark Tech Hoodie with Green Accents, Headphones."""
        pygame.draw.rect(surface, (20, 25, 35), (x + 13, cy + 50, 9, 28), border_radius=3)
        pygame.draw.rect(surface, (20, 25, 35), (x + 26, cy + 50, 9, 28), border_radius=3)
        # Hoodie
        pygame.draw.rect(surface, (30, 40, 50), (x + 9, cy + 24, 30, 30), border_radius=5)
        pygame.draw.line(surface, COLOR_GREEN, (x + 16, cy + 28), (x + 16, cy + 46), 2)
        # Head
        pygame.draw.circle(surface, (235, 195, 170), (int(x + 24), int(cy + 14)), 11)
        pygame.draw.rect(surface, (25, 30, 35), (x + 11, cy + 2, 26, 12), border_radius=3)
        # Headphones around neck
        pygame.draw.arc(surface, COLOR_AMBER, (x + 12, cy + 18, 24, 12), 0, math.pi, 3)

    def _draw_trang(self, surface: pygame.Surface, x: float, cy: float):
        """Trang: Operations Manager — Crimson Blazer, Sharp Business Stance."""
        pygame.draw.rect(surface, (18, 20, 28), (x + 14, cy + 50, 8, 28), border_radius=3)
        pygame.draw.rect(surface, (18, 20, 28), (x + 26, cy + 50, 8, 28), border_radius=3)
        # Crimson Blazer
        pygame.draw.rect(surface, (140, 30, 50), (x + 10, cy + 24, 28, 30), border_radius=4)
        # Head & Hair
        pygame.draw.circle(surface, (245, 210, 185), (int(x + 24), int(cy + 14)), 11)
        pygame.draw.rect(surface, (40, 20, 20), (x + 10, cy + 2, 28, 14), border_radius=6)

    def _draw_khang(self, surface: pygame.Surface, x: float, cy: float):
        """Khang: IT Director — Dark Charcoal Suit, Silver Hair Highlights."""
        pygame.draw.rect(surface, (25, 28, 35), (x + 13, cy + 50, 9, 28), border_radius=3)
        pygame.draw.rect(surface, (25, 28, 35), (x + 26, cy + 50, 9, 28), border_radius=3)
        # Suit
        pygame.draw.rect(surface, (40, 45, 55), (x + 9, cy + 23, 30, 31), border_radius=4)
        pygame.draw.polygon(surface, COLOR_CYAN, [(x + 22, cy + 26), (x + 26, cy + 26), (x + 24, cy + 42)])
        # Head & Grey hair
        pygame.draw.circle(surface, (230, 195, 175), (int(x + 24), int(cy + 14)), 11)
        pygame.draw.rect(surface, (120, 130, 140), (x + 11, cy + 2, 26, 11), border_radius=4)

    def _draw_generic(self, surface: pygame.Surface, x: float, cy: float):
        pygame.draw.rect(surface, (20, 25, 35), (x + 13, cy + 50, 9, 28), border_radius=3)
        pygame.draw.rect(surface, (20, 25, 35), (x + 26, cy + 50, 9, 28), border_radius=3)
        pygame.draw.rect(surface, (45, 60, 80), (x + 10, cy + 24, 28, 30), border_radius=4)
        pygame.draw.circle(surface, (235, 200, 175), (int(x + 24), int(cy + 14)), 11)


class NPCManager:
    def __init__(self):
        self.npcs: dict[str, NPC] = {}

    def add_npc(self, npc: NPC):
        self.npcs[npc.npc_id] = npc

    def get_npc(self, npc_id: str) -> NPC | None:
        return self.npcs.get(npc_id)

    def update(self, dt: float):
        for npc in self.npcs.values():
            npc.update(dt)

    def draw(self, surface: pygame.Surface, cam_to_screen):
        for npc in self.npcs.values():
            npc.draw(surface, cam_to_screen)

    def get_nearest_npc(self, px: float, py: float, max_dist: float = 90.0) -> NPC | None:
        nearest = None
        min_d = max_dist
        for npc in self.npcs.values():
            d = math.hypot(npc.center_x - px, npc.center_y - py)
            if d < min_d:
                min_d = d
                nearest = npc
        return nearest
