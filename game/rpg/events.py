"""Event Director for scripted cinematic events, emergency alarms, and environmental drama."""
from __future__ import annotations

from typing import Callable, Any
import pygame


class EventDirector:
    def __init__(self):
        self.listeners: dict[str, list[Callable[[dict], None]]] = {}
        self.active_events: set[str] = set()
        self.toast_message: str = ""
        self.toast_timer: float = 0.0
        self.toast_color: tuple[int, int, int] = (0, 212, 255)

    def subscribe(self, event_name: str, handler: Callable[[dict], None]):
        self.listeners.setdefault(event_name, []).append(handler)

    def trigger(self, event_name: str, payload: dict | None = None):
        data = payload or {}
        self.active_events.add(event_name)
        if event_name in self.listeners:
            for handler in self.listeners[event_name]:
                handler(data)

    def show_toast(self, message: str, duration: float = 4.0, color: tuple[int, int, int] = (0, 212, 255)):
        self.toast_message = message
        self.toast_timer = duration
        self.toast_color = color

    def update(self, dt: float):
        if self.toast_timer > 0:
            self.toast_timer -= dt
            if self.toast_timer <= 0:
                self.toast_message = ""

    def draw_toast(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.toast_message or self.toast_timer <= 0:
            return

        text_surf = font.render(self.toast_message, True, self.toast_color)
        pad_x, pad_y = 20, 10
        box_w = text_surf.get_width() + pad_x * 2
        box_h = text_surf.get_height() + pad_y * 2
        box_x = (surface.get_width() - box_w) // 2
        box_y = 35

        bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg.fill((12, 20, 36, 240))
        surface.blit(bg, (box_x, box_y))
        pygame.draw.rect(surface, self.toast_color, (box_x, box_y, box_w, box_h), width=2, border_radius=5)
        surface.blit(text_surf, (box_x + pad_x, box_y + pad_y))
