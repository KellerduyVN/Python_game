import os
import sys
from pathlib import Path
import pygame
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game.rpg.minigames.email_inspector import EmailHeaderInspector
from game.rpg.minigames.url_scanner import UrlScanner
from game.rpg.minigames.packet_analyzer import PacketAnalyzer
from game.rpg.minigames.sandbox import MalwareSandbox
from game.rpg.scene import RPGScene


def test_email_header_inspector_clue_extraction():
    pygame.init()
    extracted = []
    inspector = EmailHeaderInspector(on_evidence_found=lambda c: extracted.append(c["id"]))
    inspector.open()
    assert inspector.is_open is True

    # Extract clue 0 and 1
    inspector.extract_clue(0)
    inspector.extract_clue(1)
    assert "phishing-01-clue-1" in inspector.extracted_clues
    assert "phishing-01-clue-2" in inspector.extracted_clues
    assert len(extracted) == 2


def test_minigames_open_close():
    url_scan = UrlScanner()
    url_scan.open()
    assert url_scan.is_open is True
    url_scan.close()
    assert url_scan.is_open is False

    pkt_scan = PacketAnalyzer()
    pkt_scan.open()
    assert pkt_scan.is_open is True
    pkt_scan.close()
    assert pkt_scan.is_open is False

    sb = MalwareSandbox()
    sb.open()
    assert sb.is_open is True
    sb.quarantine_file()
    assert sb.is_quarantined is True


def test_vertical_slice_cd01_complete_flow():
    pygame.init()
    scene = RPGScene()
    assert scene.world.current_room_id == "office"
    assert scene.quest_mgr.active_quest.current_objective_idx == 0

    # 1. Player meets Linh
    linh = scene.npc_mgr.get_npc("linh")
    assert linh is not None
    scene.handle_npc_interaction(linh)
    assert scene.dialogue.is_active is True
    # Select choice 0 (advances to accept)
    scene.dialogue.select_choice(0)
    assert scene.dialogue.current_node.node_id == "accept"
    # Select choice 0 at accept (closes dialogue and calls on_finish)
    scene.dialogue.select_choice(0)
    assert scene.dialogue.is_active is False
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Player talks to Minh
    minh = scene.npc_mgr.get_npc("minh")
    scene.handle_npc_interaction(minh)
    scene.dialogue.select_choice(0)
    assert scene.dialogue.current_node.node_id == "check"
    scene.dialogue.select_choice(0)
    assert scene.dialogue.is_active is False
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Player inspects Minh's workstation
    prop = next(p for p in scene.world.current_room.props if p.prop_id == "desk_minh")
    scene.handle_prop_interaction(prop)
    assert scene.email_inspector.is_open is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 3

    # 4. Extract 2 clues -> triggers alarm & threat escalation
    scene.email_inspector.extract_clue(0)
    scene.email_inspector.extract_clue(1)
    scene.email_inspector.close()

    assert scene.evidence_board.collected_count == 2
    assert scene.world.current_room.alarm_active is True
    assert scene.threat.is_escalating is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 4

    # 5. Go to Server room & talk to Huy
    door = next(p for p in scene.world.current_room.props if p.prop_id == "door_to_server")
    scene.handle_prop_interaction(door)
    assert scene.world.current_room_id == "server_room"

    huy = scene.npc_mgr.get_npc("huy")
    assert huy is not None
    scene.handle_npc_interaction(huy)
    scene.dialogue.select_choice(0)
    assert scene.dialogue.current_node.node_id == "decision"
    scene.dialogue.select_choice(0)
    assert scene.dialogue.is_active is False
    # Decision mode opens
    assert scene.decision_mode is True

    # 6. Make decision: Choice 0 (Good Ending)
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result is not None
    assert scene.mission_result["rank"] in ("S", "A", "B")
    assert scene.mission_result["score"] >= 70

    # 7. Render test onto canvas
    canvas = pygame.Surface((1280, 720))
    scene.draw(canvas)
    assert canvas.get_at((640, 360)) is not None
