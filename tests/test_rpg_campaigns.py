import os
import sys
from pathlib import Path
import pygame
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game.rpg.scene import RPGScene


@pytest.mark.parametrize("campaign_id,expected_prefix", [
    ("phishing", "cd01"),
    ("account", "cd02"),
    ("impersonation", "cd03"),
    ("wifi", "cd04"),
    ("data-crisis", "cd05")
])
def test_all_five_campaigns_initialize_in_rpg(campaign_id, expected_prefix):
    pygame.init()
    scene = RPGScene(campaign_id=campaign_id)
    assert scene.campaign_id == campaign_id
    quest = scene.quest_mgr.active_quest
    assert quest is not None
    assert expected_prefix in quest.quest_id

    # Test decision making for each campaign
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result is not None
    assert scene.mission_result["rank"] in ("S", "A", "B")
    assert len(scene.mission_result["learning_explanation"]) > 10
