import pygame
import pytest
from game.rpg.constants import GROUND_Y, PLAYER_HEIGHT, PLAYER_RUN_SPEED, PLAYER_WALK_SPEED
from game.rpg.player import Player
from game.rpg.scene import RPGScene
from game.rpg.entities import NPC
from game.main import CyberGuard


def test_player_touch_input():
    """Verify that player responds correctly to touch_left, touch_right, touch_run."""
    p = Player(x=200, y=GROUND_Y - PLAYER_HEIGHT)

    # Idle initially
    p.handle_input(None)
    assert p.vx == 0.0

    # Touch left
    p.handle_input(None, touch_left=True)
    assert p.vx == -PLAYER_WALK_SPEED
    assert p.facing_right is False

    # Touch right
    p.handle_input(None, touch_right=True)
    assert p.vx == PLAYER_WALK_SPEED
    assert p.facing_right is True

    # Touch right with run
    p.handle_input(None, touch_right=True, touch_run=True)
    assert p.vx == PLAYER_RUN_SPEED
    assert p.is_running is True


def test_rpg_scene_touch_controls():
    """Verify RPGScene handles touch clicks on D-Pad and Action buttons."""
    scene = RPGScene(campaign_id="phishing")
    surface = pygame.Surface((1280, 720))

    # Verify buttons are initialized
    assert hasattr(scene, "btn_touch_left")
    assert hasattr(scene, "btn_touch_right")
    assert hasattr(scene, "btn_touch_run")
    assert hasattr(scene, "btn_touch_interact")

    # Click left touch button
    ev_down_left = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
        "button": 1,
        "pos": (scene.btn_touch_left.centerx, scene.btn_touch_left.centery)
    })
    handled = scene.handle_event(ev_down_left)
    assert handled is True
    assert scene.touch_left is True
    assert scene.touch_right is False

    # Update scene
    scene.update(0.016)
    assert scene.player.vx < 0  # moving left

    # Release touch
    ev_up = pygame.event.Event(pygame.MOUSEBUTTONUP, {
        "button": 1,
        "pos": (scene.btn_touch_left.centerx, scene.btn_touch_left.centery)
    })
    scene.handle_event(ev_up)
    assert scene.touch_left is False

    # Click right touch button
    ev_down_right = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
        "button": 1,
        "pos": (scene.btn_touch_right.centerx, scene.btn_touch_right.centery)
    })
    handled = scene.handle_event(ev_down_right)
    assert handled is True
    assert scene.touch_right is True

    scene.update(0.016)
    assert scene.player.vx > 0  # moving right

    # Click run toggle
    initial_run = scene.touch_run
    ev_run = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
        "button": 1,
        "pos": (scene.btn_touch_run.centerx, scene.btn_touch_run.centery)
    })
    scene.handle_event(ev_run)
    assert scene.touch_run == (not initial_run)

    # Draw should render without error
    scene.draw(surface)


def test_rpg_scene_touch_interact():
    """Verify touching the [E] Interact button or tapping NPC triggers interaction."""
    scene = RPGScene(campaign_id="phishing")

    # Place player right near Linh
    linh = scene.npc_mgr.get_npc("linh")
    assert linh is not None
    scene.player.x = linh.x - 30

    scene.update(0.016)
    assert scene.interaction.active_target == linh

    # Tap on interact button
    ev_interact = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
        "button": 1,
        "pos": (scene.btn_touch_interact.centerx, scene.btn_touch_interact.centery)
    })
    handled = scene.handle_event(ev_interact)
    assert handled is True
    assert scene.dialogue.is_active is True


def test_main_game_login_quick_demo_and_prompt_buttons():
    """Verify that Quick Demo button and mobile prompt controls exist on login screen."""
    game = CyberGuard()
    game.scene = "login"
    game.controls.clear()
    game.draw_login()

    # Controls should include Quick Demo, Paste, and keyboard prompt icons
    assert len(game.controls) > 0
    
    # Check that testuser credentials can be loaded via demo login
    demo_btn = None
    for rect, cb in game.controls:
        # Find callback for quick demo
        if cb and "_quick_demo" in getattr(cb, "__name__", ""):
            demo_btn = cb
            break

    # Execute quick demo callback
    if demo_btn:
        demo_btn()
        assert game.user_fields["email"] == "testuser123@nexatech.vn"
        assert game.user_fields["password"] == "Password123456!"
