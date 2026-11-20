"""CyberGuard Side-Scrolling 2D RPG Core Package."""
from __future__ import annotations

from game.rpg.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_Y,
    PLAYER_WALK_SPEED, PLAYER_RUN_SPEED
)
from game.rpg.collision import CollisionSystem, RectCollider, TriggerZone
from game.rpg.camera import Camera
from game.rpg.player import Player
from game.rpg.entities import NPC, Entity, NPCManager
from game.rpg.world import WorldManager, Room, InteractiveProp
from game.rpg.interaction import InteractionSystem

__all__ = [
    "SCREEN_WIDTH", "SCREEN_HEIGHT", "GROUND_Y",
    "PLAYER_WALK_SPEED", "PLAYER_RUN_SPEED",
    "CollisionSystem", "RectCollider", "TriggerZone",
    "Camera", "Player", "NPC", "Entity", "NPCManager",
    "WorldManager", "Room", "InteractiveProp",
    "InteractionSystem"
]
