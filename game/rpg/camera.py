"""Camera system with smooth tracking, room boundary clamping, and screen shake."""
from __future__ import annotations

import random
import pygame


class Camera:
    def __init__(self, viewport_width: int = 1280, viewport_height: int = 720):
        self.vw = viewport_width
        self.vh = viewport_height
        self.x: float = 0.0
        self.y: float = 0.0
        self.target_x: float = 0.0
        self.target_y: float = 0.0
        self.room_width: float = 1280.0
        self.room_height: float = 720.0
        self.lerp_speed: float = 8.0  # Smooth follow factor

        # Screen shake
        self.shake_duration: float = 0.0
        self.shake_magnitude: float = 0.0
        self.shake_offset_x: float = 0.0
        self.shake_offset_y: float = 0.0

    def set_bounds(self, room_width: float, room_height: float = 720.0):
        self.room_width = max(float(self.vw), room_width)
        self.room_height = max(float(self.vh), room_height)

    def snap_to(self, target_x: float, target_y: float = 360.0):
        self.target_x = target_x - self.vw / 2
        self.target_y = target_y - self.vh / 2
        self.x = self.clamp_x(self.target_x)
        self.y = self.clamp_y(self.target_y)

    def follow(self, target_x: float, target_y: float = 360.0):
        self.target_x = target_x - self.vw / 2
        self.target_y = target_y - self.vh / 2

    def trigger_shake(self, duration: float = 0.5, magnitude: float = 8.0):
        self.shake_duration = max(self.shake_duration, duration)
        self.shake_magnitude = max(self.shake_magnitude, magnitude)

    def clamp_x(self, x: float) -> float:
        max_x = max(0.0, self.room_width - self.vw)
        return max(0.0, min(x, max_x))

    def clamp_y(self, y: float) -> float:
        max_y = max(0.0, self.room_height - self.vh)
        return max(0.0, min(y, max_y))

    def update(self, dt: float):
        # Smooth camera lerp
        self.x += (self.clamp_x(self.target_x) - self.x) * min(1.0, self.lerp_speed * dt)
        self.y += (self.clamp_y(self.target_y) - self.y) * min(1.0, self.lerp_speed * dt)

        # Shake decay
        if self.shake_duration > 0:
            self.shake_duration -= dt
            offset = self.shake_magnitude * (self.shake_duration / 0.5)
            self.shake_offset_x = random.uniform(-offset, offset)
            self.shake_offset_y = random.uniform(-offset, offset)
        else:
            self.shake_offset_x = 0.0
            self.shake_offset_y = 0.0

    def to_screen_x(self, world_x: float) -> int:
        return int(world_x - self.x + self.shake_offset_x)

    def to_screen_y(self, world_y: float) -> int:
        return int(world_y - self.y + self.shake_offset_y)

    def to_screen_rect(self, rect: pygame.Rect) -> pygame.Rect:
        return pygame.Rect(
            self.to_screen_x(rect.x),
            self.to_screen_y(rect.y),
            rect.width,
            rect.height
        )
