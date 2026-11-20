"""Constants and configuration for the CyberGuard 2D RPG mode."""
from __future__ import annotations

# Screen & World Dimensions
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
GROUND_Y = 560  # Default floor height in side-scrolling view
ROOM_HEIGHT = 720

# Player Movement
PLAYER_WALK_SPEED = 220.0  # pixels per second
PLAYER_RUN_SPEED = 380.0   # pixels per second
PLAYER_WIDTH = 48
PLAYER_HEIGHT = 80
INTERACTION_RADIUS = 75.0

# Colors (Cyberpunk / Clean Corporate Security aesthetic)
COLOR_FLOOR = (18, 28, 45)
COLOR_FLOOR_LINE = (35, 60, 95)
COLOR_WALL_BG = (10, 16, 28)
COLOR_WALL_ACCENT = (20, 36, 62)
COLOR_CYAN = (0, 212, 255)
COLOR_GREEN = (0, 245, 155)
COLOR_AMBER = (255, 183, 3)
COLOR_RED = (255, 64, 105)
COLOR_WHITE = (235, 242, 255)
COLOR_MUTED = (140, 160, 185)
COLOR_DARK_PANEL = (12, 22, 38, 220)
COLOR_ALARM_TINT = (255, 30, 60, 65)

# NPC States
STATE_IDLE = "IDLE"
STATE_WALK = "WALK"
STATE_RUN = "RUN"
STATE_PATROL = "PATROL"
STATE_WORKING = "WORKING"
STATE_TALKING = "TALKING"
STATE_PANICKING = "PANICKING"
STATE_INTERACT = "INTERACT"
