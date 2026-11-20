"""Threat progression system evaluating CIA triad and Business Impact."""
from __future__ import annotations

import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_GREEN, COLOR_MUTED, COLOR_RED, COLOR_WHITE
)


class ThreatProgression:
    def __init__(self):
        self.threat_level: float = 0.0  # 0 to 100
        self.is_escalating: bool = False
        self.escalation_rate: float = 1.5  # points per second during active incident
        self.scores: dict[str, int] = {
            "confidentiality": 70,
            "integrity": 70,
            "availability": 70,
            "hygiene": 70
        }
        self.business_impact: int = 15  # % operational degradation

    def start_escalation(self, rate: float = 2.0):
        self.is_escalating = True
        self.escalation_rate = rate

    def stop_escalation(self):
        self.is_escalating = False

    def add_threat(self, amount: float):
        self.threat_level = max(0.0, min(100.0, self.threat_level + amount))

    def update(self, dt: float):
        if self.is_escalating:
            self.threat_level = min(100.0, self.threat_level + self.escalation_rate * dt)
            # Slowly erode availability and hygiene under sustained uncontained attack
            if self.threat_level > 50:
                self.business_impact = min(100, int(self.threat_level * 0.8))

    def apply_action_effect(self, effects: dict[str, int], risk_delta: int = 0):
        for k, v in effects.items():
            if k in self.scores:
                self.scores[k] = max(0, min(100, self.scores[k] + v))
        self.add_threat(risk_delta)

    def draw_threat_meter(self, surface: pygame.Surface, font_small: pygame.font.Font, x: int | None = None, y: int = 20):
        box_w, box_h = 360, 52
        if x is None:
            x = surface.get_width() - box_w - 20
        # Safeguard: prevent overlap with Quest Tracker on the left (keep at least 460px from left)
        x = max(int(x), 460)
        bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg.fill((12, 22, 38, 210))
        surface.blit(bg, (x, y))
        pygame.draw.rect(surface, (25, 45, 75), (x, y, box_w, box_h), width=1, border_radius=4)

        # Threat Label
        color = COLOR_RED if self.threat_level > 60 else (COLOR_AMBER if self.threat_level > 30 else COLOR_CYAN)
        label_surf = font_small.render(f"MỨC ĐỘ NGUY CƠ: {int(self.threat_level)}%  ·  ẢNH HƯỞNG: {self.business_impact}%", True, color)
        surface.blit(label_surf, (x + 12, y + 8))

        # Progress bar
        bar_x, bar_y = x + 12, y + 30
        bar_w, bar_h = box_w - 24, 12
        pygame.draw.rect(surface, (20, 30, 48), (bar_x, bar_y, bar_w, bar_h), border_radius=2)
        fill_w = int((self.threat_level / 100.0) * bar_w)
        if fill_w > 0:
            pygame.draw.rect(surface, color, (bar_x, bar_y, fill_w, bar_h), border_radius=2)
