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


def test_cd01_full_gameplay_flow():
    pygame.init()
    scene = RPGScene(campaign_id="phishing")

    # 1. Talk to Linh
    linh = scene.npc_mgr.get_npc("linh")
    assert linh is not None
    scene.handle_npc_interaction(linh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Talk to Minh
    minh = scene.npc_mgr.get_npc("minh")
    scene.handle_npc_interaction(minh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Open desk_minh
    prop = next(p for p in scene.world.current_room.props if p.prop_id == "desk_minh")
    scene.handle_prop_interaction(prop)
    assert scene.email_inspector.is_open is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 3

    # 4. Extract 2 clues
    scene.email_inspector.extract_clue(0)
    scene.email_inspector.extract_clue(1)
    assert scene.evidence_board.collected_count == 2
    assert scene.quest_mgr.active_quest.current_objective_idx == 4

    # 5. Enter server room and talk to Huy
    door = next(p for p in scene.world.current_room.props if p.prop_id == "door_to_server")
    scene.handle_prop_interaction(door)
    assert scene.world.current_room_id == "server_room"
    huy = scene.npc_mgr.get_npc("huy")
    assert huy is not None
    scene.handle_npc_interaction(huy)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.decision_mode is True

    # 6. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["rank"] in ("S", "A", "B")


def test_cd02_full_gameplay_flow():
    pygame.init()
    scene = RPGScene(campaign_id="account")

    # 1. Talk to Linh
    linh = scene.npc_mgr.get_npc("linh")
    scene.handle_npc_interaction(linh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Talk to Minh
    minh = scene.npc_mgr.get_npc("minh")
    scene.handle_npc_interaction(minh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.collected_count == 1
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Inspect soc_terminal
    term = next(p for p in scene.world.current_room.props if p.prop_id == "soc_terminal")
    scene.handle_prop_interaction(term)
    assert scene.url_scanner.is_open is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 3

    # 4. Extract clues in url_scanner
    scene.url_scanner.extract_clue(0)
    assert scene.evidence_board.collected_count >= 2

    # 5. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["rank"] in ("S", "A", "B")


def test_cd03_full_gameplay_flow():
    pygame.init()
    scene = RPGScene(campaign_id="impersonation")

    # Verify Linh is NOT present in CD-03
    assert scene.npc_mgr.get_npc("linh") is None
    assert scene.world.current_room_id == "corridor"

    # 1. Talk to Trang
    trang = scene.npc_mgr.get_npc("trang")
    assert trang is not None
    scene.handle_npc_interaction(trang)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.collected_count == 1
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Check PBX logs at reception_desk
    desk = next(p for p in scene.world.current_room.props if p.prop_id == "reception_desk")
    scene.handle_prop_interaction(desk)
    assert scene.evidence_board.collected_count == 2
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Check executive schedule terminal
    term = next(p for p in scene.world.current_room.props if p.prop_id == "exec_schedule_terminal")
    scene.handle_prop_interaction(term)
    assert scene.evidence_board.collected_count == 3
    assert scene.decision_mode is True

    # 4. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["rank"] in ("S", "A", "B")


def test_cd04_full_gameplay_flow():
    pygame.init()
    scene = RPGScene(campaign_id="wifi")
    assert scene.world.current_room_id == "corridor"

    # 1. Talk to Huy in corridor
    huy = scene.npc_mgr.get_npc("huy")
    assert huy is not None
    scene.handle_npc_interaction(huy)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.collected_count == 1
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Scan AP BSSID at ap_scanner_terminal
    scanner = next(p for p in scene.world.current_room.props if p.prop_id == "ap_scanner_terminal")
    scene.handle_prop_interaction(scanner)
    assert scene.evidence_board.collected_count == 2
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Inspect reception_desk with Packet Analyzer
    desk = next(p for p in scene.world.current_room.props if p.prop_id == "reception_desk")
    scene.handle_prop_interaction(desk)
    assert scene.packet_analyzer.is_open is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 3

    # 4. Extract clue in packet_analyzer
    scene.packet_analyzer.extract_clue(0)
    assert scene.evidence_board.collected_count >= 2

    # 5. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["rank"] in ("S", "A", "B")


def test_cd05_full_gameplay_flow():
    pygame.init()
    scene = RPGScene(campaign_id="data-crisis")
    assert scene.world.current_room_id == "server_room"

    # 1. Talk to Huy in server room
    huy = scene.npc_mgr.get_npc("huy")
    assert huy is not None
    scene.handle_npc_interaction(huy)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.collected_count == 1
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Inspect rack_1
    rack = next(p for p in scene.world.current_room.props if p.prop_id == "rack_1")
    scene.handle_prop_interaction(rack)
    assert scene.malware_sandbox.is_open is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Quarantine file in malware_sandbox
    scene.malware_sandbox.quarantine_file()
    assert scene.evidence_board.collected_count >= 2

    # 4. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["rank"] in ("S", "A", "B")
