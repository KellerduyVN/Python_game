"""Tests for RPG 2D Mode Selection, Transition, Return to Menu, and Exception Handling."""
from __future__ import annotations

import os
import sys
from pathlib import Path
import pygame
import pytest

# Ensure headless mode for SDL
os.environ["SDL_VIDEODRIVER"] = "dummy"

from game.main import CyberGuard
from game.rpg.scene import RPGScene


@pytest.fixture
def game_instance():
    game = CyberGuard()
    game.selected_campaign = {
        "id": "phishing",
        "title": "CHIẾC EMAIL BÍ ẨN",
        "code": "CD-01",
        "story": "Test story",
        "objective": "Test objective"
    }
    game.scene = "briefing"
    return game


def test_start_rpg_mode_success(game_instance):
    """Verify that start_rpg_mode transitions from briefing to rpg cleanly."""
    assert game_instance.scene == "briefing"
    assert game_instance.rpg_scene is None

    game_instance.start_rpg_mode()

    assert game_instance.scene == "rpg"
    assert isinstance(game_instance.rpg_scene, RPGScene)
    assert game_instance.rpg_scene.campaign_id == "phishing"
    assert game_instance.notice_error is False


def test_rpg_mode_return_to_menu_via_escape(game_instance):
    """Verify that pressing ESC in RPG mode safely returns to campaigns scene."""
    game_instance.start_rpg_mode()
    assert game_instance.scene == "rpg"

    # Simulate ESC key event
    escape_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
    handled = game_instance.handle_event(escape_event)

    assert handled is True
    assert game_instance.scene == "campaigns"


def test_rpg_mode_return_to_menu_via_button_click(game_instance):
    """Verify that clicking the [ESC] VỀ MENU button in RPG mode returns to campaigns scene."""
    game_instance.start_rpg_mode()
    assert game_instance.scene == "rpg"

    # Button is located at (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 38, 130, 28)
    # i.e., x in [1130, 1260], y in [682, 710]
    click_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(1200, 695))
    handled = game_instance.handle_event(click_event)

    assert handled is True
    assert game_instance.scene == "campaigns"


def test_switch_between_rpg_and_simulation_modes(game_instance):
    """Verify that the player can enter simulation mode, return, and enter RPG mode without interference."""
    # 1. Enter Simulation mode
    game_instance.scene = "simulation"
    assert game_instance.scene == "simulation"

    # 2. Return to briefing/campaigns
    game_instance.scene = "briefing"

    # 3. Enter RPG mode
    game_instance.start_rpg_mode()
    assert game_instance.scene == "rpg"
    assert isinstance(game_instance.rpg_scene, RPGScene)

    # 4. Return from RPG mode
    escape_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
    game_instance.handle_event(escape_event)
    assert game_instance.scene == "campaigns"


def test_start_rpg_mode_exception_safety(game_instance, monkeypatch):
    """Verify that if an error occurs during RPG initialization, it does not crash and displays a notice."""
    def broken_init(*args, **kwargs):
        raise RuntimeError("Simulated initialization failure")

    monkeypatch.setattr(RPGScene, "__init__", broken_init)

    game_instance.start_rpg_mode()

    # The game should remain on briefing and show an error notice
    assert game_instance.scene == "briefing"
    assert game_instance.notice_error is True
    assert "Không thể vào RPG 2D" in game_instance.notice


def test_rpg_draw_and_update_without_exceptions(game_instance):
    """Verify that draw() and update() run without exceptions in RPG mode."""
    game_instance.start_rpg_mode()
    assert game_instance.scene == "rpg"

    # Run update with dt=0.016
    game_instance.rpg_scene.update(0.016)

    # Run draw
    game_instance.draw()

    # Should stay in rpg scene
    assert game_instance.scene == "rpg"
