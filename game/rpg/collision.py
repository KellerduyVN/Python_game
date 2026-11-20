"""Collision and trigger zone management."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Any
import pygame


@dataclass
class RectCollider:
    x: float
    y: float
    width: float
    height: float
    is_solid: bool = True
    tag: str = "solid"

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), int(self.width), int(self.height))


@dataclass
class TriggerZone:
    zone_id: str
    x: float
    y: float
    width: float
    height: float
    on_enter: Callable[[Any], None] | None = None
    on_exit: Callable[[Any], None] | None = None
    prompt: str = ""
    tag: str = "trigger"
    active: bool = True

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), int(self.width), int(self.height))

    def contains_point(self, px: float, py: float) -> bool:
        if not self.active:
            return False
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def overlaps_rect(self, rect: pygame.Rect) -> bool:
        if not self.active:
            return False
        return self.rect.colliderect(rect)


class CollisionSystem:
    def __init__(self):
        self.solids: list[RectCollider] = []
        self.triggers: list[TriggerZone] = []
        self._active_triggers: set[str] = set()

    def add_solid(self, x: float, y: float, w: float, h: float, tag: str = "solid") -> RectCollider:
        c = RectCollider(x, y, w, h, is_solid=True, tag=tag)
        self.solids.append(c)
        return c

    def add_trigger(self, zone_id: str, x: float, y: float, w: float, h: float,
                    prompt: str = "", on_enter: Callable[[Any], None] | None = None,
                    on_exit: Callable[[Any], None] | None = None) -> TriggerZone:
        t = TriggerZone(zone_id=zone_id, x=x, y=y, width=w, height=h,
                        prompt=prompt, on_enter=on_enter, on_exit=on_exit)
        self.triggers.append(t)
        return t

    def clear(self):
        self.solids.clear()
        self.triggers.clear()
        self._active_triggers.clear()

    def resolve_horizontal_movement(self, rect: pygame.Rect, dx: float) -> float:
        """Resolve horizontal collision with swept AABB to prevent tunneling."""
        if dx == 0:
            return 0.0

        if dx > 0:
            swept_rect = pygame.Rect(rect.left, rect.top, rect.width + int(dx) + 1, rect.height)
            for solid in self.solids:
                if not solid.is_solid:
                    continue
                if swept_rect.colliderect(solid.rect) and rect.right <= solid.x:
                    dx = min(dx, max(0.0, float(solid.x - rect.right)))
        elif dx < 0:
            swept_rect = pygame.Rect(rect.left + int(dx) - 1, rect.top, rect.width - int(dx) + 1, rect.height)
            for solid in self.solids:
                if not solid.is_solid:
                    continue
                if swept_rect.colliderect(solid.rect) and rect.left >= solid.x + solid.width:
                    dx = max(dx, min(0.0, float((solid.x + solid.width) - rect.left)))

        return dx

    def update_triggers(self, player_rect: pygame.Rect, context: Any = None):
        """Update overlapping triggers and fire enter/exit callbacks."""
        current_overlaps = set()
        for t in self.triggers:
            if t.overlaps_rect(player_rect):
                current_overlaps.add(t.zone_id)
                if t.zone_id not in self._active_triggers:
                    self._active_triggers.add(t.zone_id)
                    if t.on_enter:
                        t.on_enter(context)
        exited = self._active_triggers - current_overlaps
        for zone_id in exited:
            self._active_triggers.remove(zone_id)
            t = next((item for item in self.triggers if item.zone_id == zone_id), None)
            if t and t.on_exit:
                t.on_exit(context)
