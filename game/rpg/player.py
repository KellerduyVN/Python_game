"""Player controller with 2D side-scrolling physics, animations, and input handling."""
from __future__ import annotations

import math
import pygame
from game.rpg.constants import (
    COLOR_CYAN, COLOR_MUTED, COLOR_WHITE, GROUND_Y,
    PLAYER_HEIGHT, PLAYER_RUN_SPEED, PLAYER_WALK_SPEED, PLAYER_WIDTH,
    STATE_IDLE, STATE_INTERACT, STATE_RUN, STATE_WALK
)
from game.rpg.collision import CollisionSystem


class Player:
    def __init__(self, x: float = 100.0, y: float = GROUND_Y - PLAYER_HEIGHT):
        self.x: float = x
        self.y: float = y
        self.width: int = PLAYER_WIDTH
        self.height: int = PLAYER_HEIGHT
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.facing_right: bool = True
        self.state: str = STATE_IDLE
        self.anim_time: float = 0.0
        self.is_running: bool = False
        self.can_move: bool = True
        self.name: str = "ĐIỀU TRA VIÊN"

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2

    def handle_input(self, keys: pygame.key.ScancodeWrapper | dict[int, bool] | None = None,
                     touch_left: bool = False, touch_right: bool = False, touch_run: bool = False):
        if not self.can_move:
            self.vx = 0.0
            if self.state not in (STATE_INTERACT, STATE_IDLE):
                self.state = STATE_IDLE
            return

        k_left = bool(keys and (keys[pygame.K_LEFT] or keys[pygame.K_a]))
        k_right = bool(keys and (keys[pygame.K_RIGHT] or keys[pygame.K_d]))
        k_shift = bool(keys and (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]))

        left = k_left or touch_left
        right = k_right or touch_right
        self.is_running = bool(k_shift or touch_run)

        speed = PLAYER_RUN_SPEED if self.is_running else PLAYER_WALK_SPEED

        if left and not right:
            self.vx = -speed
            self.facing_right = False
            self.state = STATE_RUN if self.is_running else STATE_WALK
        elif right and not left:
            self.vx = speed
            self.facing_right = True
            self.state = STATE_RUN if self.is_running else STATE_WALK
        else:
            self.vx = 0.0
            if self.state != STATE_INTERACT:
                self.state = STATE_IDLE

    def update(self, dt: float, collision_system: CollisionSystem | None = None):
        self.anim_time += dt

        # Apply horizontal movement with collision resolution
        dx = self.vx * dt
        if collision_system and dx != 0:
            dx = collision_system.resolve_horizontal_movement(self.rect, dx)
        self.x += dx

        # Maintain ground alignment
        self.y = GROUND_Y - self.height

        if collision_system:
            collision_system.update_triggers(self.rect)

    def draw(self, surface: pygame.Surface, cam_to_screen):
        """Render animated cyber-defense agent character."""
        sx = cam_to_screen(self.x, self.y)
        screen_x, screen_y = sx[0], sx[1]

        # Shadow
        shadow_rect = pygame.Rect(screen_x + 6, screen_y + self.height - 4, self.width - 12, 8)
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 90), (0, 0, shadow_rect.width, shadow_rect.height))
        surface.blit(shadow_surf, shadow_rect)

        # Animation offsets
        stride = 0.0
        bob = 0.0
        if self.state in (STATE_WALK, STATE_RUN):
            freq = 14.0 if self.state == STATE_RUN else 9.0
            stride = math.sin(self.anim_time * freq) * (14.0 if self.state == STATE_RUN else 9.0)
            bob = abs(math.cos(self.anim_time * freq)) * 3.5
        elif self.state == STATE_IDLE:
            bob = math.sin(self.anim_time * 2.5) * 1.5

        cy = screen_y - bob

        # Body Colors
        COLOR_JACKET = (22, 38, 62)
        COLOR_JACKET_SHADOW = (14, 25, 42)
        COLOR_PANTS = (12, 18, 28)
        COLOR_SKIN = (240, 200, 175)
        COLOR_HAIR = (30, 28, 35)

        facing = 1 if self.facing_right else -1

        # Legs (Walking/Running Stride)
        leg_w = 9
        leg_h = 28
        left_foot_x = screen_x + 14 - stride
        right_foot_x = screen_x + 26 + stride
        pygame.draw.rect(surface, COLOR_PANTS, (left_foot_x, cy + 50, leg_w, leg_h), border_radius=3)
        pygame.draw.rect(surface, COLOR_PANTS, (right_foot_x, cy + 50, leg_w, leg_h), border_radius=3)
        # Shoes
        pygame.draw.rect(surface, (8, 12, 20), (left_foot_x - 1, cy + 74, leg_w + 3, 6), border_radius=2)
        pygame.draw.rect(surface, (8, 12, 20), (right_foot_x - 1, cy + 74, leg_w + 3, 6), border_radius=2)

        # Torso (Tech Jacket)
        torso_rect = pygame.Rect(screen_x + 10, cy + 24, 28, 30)
        pygame.draw.rect(surface, COLOR_JACKET, torso_rect, border_radius=4)
        pygame.draw.rect(surface, COLOR_JACKET_SHADOW, (screen_x + 10, cy + 24, 8, 30), border_radius=2)

        # Tactical Cyber Accent Line / Lanyard
        pygame.draw.line(surface, COLOR_CYAN, (screen_x + 18, cy + 25), (screen_x + 22, cy + 42), 2)
        # SOC Agent Badge
        pygame.draw.rect(surface, COLOR_CYAN, (screen_x + 21, cy + 36, 5, 7), border_radius=1)

        # Head & Hair
        head_cx = screen_x + 24 + facing * 2
        head_cy = cy + 14
        pygame.draw.circle(surface, COLOR_SKIN, (int(head_cx), int(head_cy)), 11)
        # Hair
        pygame.draw.arc(surface, COLOR_HAIR, (head_cx - 12, head_cy - 14, 24, 18), 0, math.pi, 6)
        pygame.draw.rect(surface, COLOR_HAIR, (head_cx - 10, head_cy - 12, 20, 8), border_radius=2)

        # Cyber Visor / Smart Glasses
        visor_x = head_cx - 2 if self.facing_right else head_cx - 9
        pygame.draw.rect(surface, COLOR_CYAN, (visor_x, head_cy - 2, 10, 4), border_radius=1)

        # Arms (Typing if interact, swinging if walk/run)
        arm_w = 7
        arm_h = 24
        if self.state == STATE_INTERACT:
            # Reaching forward / typing gesture
            hand_x = screen_x + (34 if self.facing_right else 6)
            pygame.draw.line(surface, COLOR_JACKET, (screen_x + 24, cy + 28), (hand_x, cy + 36), 6)
            pygame.draw.circle(surface, COLOR_SKIN, (int(hand_x), int(cy + 36)), 3)
        else:
            arm_offset = -stride * 0.7
            pygame.draw.rect(surface, COLOR_JACKET, (screen_x + 11 + arm_offset * 0.4, cy + 26, arm_w, arm_h), border_radius=3)
