import os
import sys
from pathlib import Path
import pygame
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game.rpg.constants import (
    GROUND_Y, PLAYER_HEIGHT, PLAYER_RUN_SPEED, PLAYER_WALK_SPEED,
    STATE_IDLE, STATE_RUN, STATE_WALK, STATE_PANICKING
)
from game.rpg.collision import CollisionSystem
from game.rpg.camera import Camera
from game.rpg.player import Player
from game.rpg.entities import NPC, NPCManager
from game.rpg.world import WorldManager, InteractiveProp
from game.rpg.interaction import InteractionSystem


def test_player_movement_and_collision():
    pygame.init()
    collision = CollisionSystem()
    # Add a solid wall at x = 300, width = 40
    collision.add_solid(300, 0, 40, 720)

    player = Player(x=200, y=GROUND_Y - PLAYER_HEIGHT)
    assert player.state == STATE_IDLE

    # Move right towards the wall
    player.vx = PLAYER_WALK_SPEED
    player.update(dt=0.2, collision_system=collision)
    assert player.x > 200

    # Continue moving into the wall - should be stopped at x = 300 - player.width
    player.update(dt=1.0, collision_system=collision)
    assert player.rect.right <= 300


def test_camera_tracking_and_clamping():
    cam = Camera(viewport_width=1280, viewport_height=720)
    cam.set_bounds(room_width=2400, room_height=720)

    # Follow target at center of room
    cam.follow(target_x=1200)
    cam.update(dt=1.0)
    assert cam.x > 0
    assert cam.x <= 2400 - 1280

    # Follow target near start of room -> clamped at 0
    cam.follow(target_x=100)
    cam.update(dt=1.0)
    assert cam.x >= 0.0


def test_npc_manager_and_interaction():
    npc_mgr = NPCManager()
    linh = NPC("linh", "Linh — SOC Lead", "Mentor", x=300)
    minh = NPC("minh", "Minh — Office", "Victim", x=700)
    npc_mgr.add_npc(linh)
    npc_mgr.add_npc(minh)

    # Nearest NPC to x=320 is Linh
    nearest = npc_mgr.get_nearest_npc(px=320, py=GROUND_Y - 40)
    assert nearest is not None
    assert nearest.npc_id == "linh"

    # InteractionSystem detects Linh within interaction radius
    interaction = InteractionSystem()
    interaction.update(player_x=310, player_y=GROUND_Y - 40, nearest_npc=nearest, nearest_prop=None)
    assert interaction.active_target == linh
    assert "Linh" in interaction.prompt_text


def test_world_rooms_and_alarm_state():
    collision = CollisionSystem()
    world = WorldManager(collision)
    assert world.current_room_id == "office"

    # Switch room to server room
    success = world.switch_room("server_room")
    assert success is True
    assert world.current_room_id == "server_room"

    # Trigger alarm
    world.trigger_alarm(True)
    assert world.current_room.alarm_active is True
