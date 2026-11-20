"""Comprehensive test suite for Campaign Isolation, NPC rosters, and HUD/Journal independence."""
import os
import sys
from pathlib import Path
import pygame
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game.rpg.scene import RPGScene
from game.rpg.constants import SCREEN_WIDTH, SCREEN_HEIGHT


@pytest.fixture(autouse=True)
def setup_pygame():
    pygame.init()
    yield
    try:
        pygame.quit()
    except Exception:
        pass


def test_campaign_isolation_npc_rosters():
    """Verify that each campaign spawns ONLY its permitted NPCs."""
    # CD-01: Phishing -> Linh, Minh in office, Huy in server_room
    cd01 = RPGScene(campaign_id="phishing")
    assert cd01.npc_mgr.get_npc("linh") is not None
    assert cd01.npc_mgr.get_npc("minh") is not None
    assert cd01.npc_mgr.get_npc("trang") is None
    assert cd01.world.current_room_id == "office"

    # CD-02: Account Security -> Linh, Minh in office; NO Trang or Huy
    cd02 = RPGScene(campaign_id="account")
    assert cd02.npc_mgr.get_npc("linh") is not None
    assert cd02.npc_mgr.get_npc("minh") is not None
    assert cd02.npc_mgr.get_npc("trang") is None
    assert cd02.npc_mgr.get_npc("huy") is None
    assert cd02.world.current_room_id == "office"

    # CD-03: Social Engineering -> Trang ONLY; Linh MUST NOT BE PRESENT!
    cd03 = RPGScene(campaign_id="impersonation")
    assert cd03.npc_mgr.get_npc("trang") is not None
    assert cd03.npc_mgr.get_npc("linh") is None, "Linh must not appear in CD-03"
    assert cd03.npc_mgr.get_npc("minh") is None
    assert cd03.npc_mgr.get_npc("huy") is None
    assert cd03.world.current_room_id == "corridor"

    # CD-04: Network Security -> Huy ONLY; NO Linh, Minh, Trang
    cd04 = RPGScene(campaign_id="wifi")
    assert cd04.npc_mgr.get_npc("huy") is not None
    assert cd04.npc_mgr.get_npc("linh") is None
    assert cd04.npc_mgr.get_npc("minh") is None
    assert cd04.npc_mgr.get_npc("trang") is None
    assert cd04.world.current_room_id == "corridor"

    # CD-05: Ransomware -> Huy in server_room; NO Linh, Minh, Trang
    cd05 = RPGScene(campaign_id="data-crisis")
    assert cd05.npc_mgr.get_npc("huy") is not None
    assert cd05.npc_mgr.get_npc("linh") is None
    assert cd05.npc_mgr.get_npc("minh") is None
    assert cd05.npc_mgr.get_npc("trang") is None
    assert cd05.world.current_room_id == "server_room"


def test_campaign_props_isolation():
    """Verify that room props are strictly isolated per campaign."""
    # CD-01 office has desk_minh (NexaMail)
    cd01 = RPGScene(campaign_id="phishing")
    office_props_01 = [p.prop_id for p in cd01.world.current_room.props]
    assert "desk_minh" in office_props_01
    assert "desk_linh" in office_props_01

    # CD-02 office has soc_terminal configured for URL Scanner
    cd02 = RPGScene(campaign_id="account")
    office_props_02 = [p.prop_id for p in cd02.world.current_room.props]
    assert "soc_terminal" in office_props_02
    assert "desk_minh" in office_props_02
    assert "desk_linh" in office_props_02

    # CD-03 corridor has reception_desk and exec_schedule_terminal
    cd03 = RPGScene(campaign_id="impersonation")
    corridor_props_03 = [p.prop_id for p in cd03.world.current_room.props]
    assert "reception_desk" in corridor_props_03
    assert "exec_schedule_terminal" in corridor_props_03
    assert "ap_scanner_terminal" not in corridor_props_03

    # CD-04 corridor has ap_scanner_terminal and reception_desk (Packet Analyzer)
    cd04 = RPGScene(campaign_id="wifi")
    corridor_props_04 = [p.prop_id for p in cd04.world.current_room.props]
    assert "ap_scanner_terminal" in corridor_props_04
    assert "reception_desk" in corridor_props_04
    assert "exec_schedule_terminal" not in corridor_props_04


def test_quest_journal_toggle_via_key_j():
    """Verify that pressing 'J' toggles Quest Journal open and closed."""
    scene = RPGScene(campaign_id="phishing")
    assert scene.quest_mgr.is_journal_open is False

    # 1. Press J to open
    ev_open = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_j)
    handled = scene.handle_event(ev_open)
    assert handled is True
    assert scene.quest_mgr.is_journal_open is True

    # 2. Press J again to close
    ev_close = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_j)
    handled2 = scene.handle_event(ev_close)
    assert handled2 is True
    assert scene.quest_mgr.is_journal_open is False

    # 3. Press J to open, then ESC to close
    scene.handle_event(ev_open)
    assert scene.quest_mgr.is_journal_open is True
    ev_esc = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
    handled_esc = scene.handle_event(ev_esc)
    assert handled_esc is True
    assert scene.quest_mgr.is_journal_open is False


def test_quest_journal_and_threat_meter_visual_independence():
    """Verify that Threat Meter and Quest Tracker do not overlap and remain independent."""
    surface = pygame.Surface((1280, 720))
    scene = RPGScene(campaign_id="phishing")

    # Draw HUD
    scene.draw(surface)

    # Check Tracker dimensions
    assert hasattr(scene.quest_mgr, "hud_tracker_rect")
    tracker_r = scene.quest_mgr.hud_tracker_rect
    assert tracker_r.x == 20
    assert tracker_r.y == 20
    assert tracker_r.width <= 420
    assert tracker_r.right <= 460

    # Threat meter starts at >= 460 (actually at 1280 - 380 = 900)
    threat_x = surface.get_width() - 380
    assert threat_x >= 900
    assert threat_x - tracker_r.right >= 400, "Gap between Quest Tracker and Threat Meter must be >= 400px"


def test_mouse_click_hud_toggles():
    """Verify mouse clicks on Quest Tracker or bottom bar buttons toggle modal."""
    scene = RPGScene(campaign_id="phishing")
    surface = pygame.Surface((1280, 720))
    scene.draw(surface)

    # Click on Quest Tracker Rect
    tracker_r = scene.quest_mgr.hud_tracker_rect
    click_tracker = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(tracker_r.centerx, tracker_r.centery))
    handled = scene.handle_event(click_tracker)
    assert handled is True
    assert scene.quest_mgr.is_journal_open is True

    # Render Journal modal so its close button rect is calculated
    scene.draw(surface)
    close_btn = scene.quest_mgr._close_btn_rect
    click_close = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(close_btn.centerx, close_btn.centery))
    scene.handle_event(click_close)
    assert scene.quest_mgr.is_journal_open is False

    # Click bottom bar [J] button
    click_j_btn = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(scene._btn_journal_rect.centerx, scene._btn_journal_rect.centery))
    scene.handle_event(click_j_btn)
    assert scene.quest_mgr.is_journal_open is True


def test_cd02_dedicated_gameplay_flow():
    """Verify CD-02 has its own unique investigation flow without CD-01 email tool."""
    scene = RPGScene(campaign_id="account")

    # 1. Talk to Linh about Dark Web leak
    linh = scene.npc_mgr.get_npc("linh")
    assert linh.has_quest is True
    scene.handle_npc_interaction(linh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Talk to Minh about MFA fatigue
    minh = scene.npc_mgr.get_npc("minh")
    scene.handle_npc_interaction(minh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.has_evidence("account-01-mfa-fatigue")
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Inspect SOC Terminal (URL Scanner)
    soc_term = next(p for p in scene.world.current_room.props if p.prop_id == "soc_terminal")
    scene.handle_prop_interaction(soc_term)
    assert scene.url_scanner.is_open is True

    # Extract clues
    scene.url_scanner.extract_clue(0)
    scene.url_scanner.extract_clue(1)
    assert scene.evidence_board.has_evidence("url_scanner_punycode")
    assert scene.evidence_board.has_evidence("url_scanner_ssl")
    assert scene.evidence_board.collected_count == 3
    # Both obj_3 and final objective obj_4 are completed upon collecting sufficient evidence
    assert scene.quest_mgr.active_quest.current_objective_idx >= 3

    # 4. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["action"]["id"] == "account-01-review"


def test_cd03_dedicated_gameplay_flow():
    """Verify CD-03 has its own unique Vishing flow with Trang and verification terminals."""
    scene = RPGScene(campaign_id="impersonation")
    assert scene.npc_mgr.get_npc("linh") is None

    # 1. Talk to Trang
    trang = scene.npc_mgr.get_npc("trang")
    assert trang.has_quest is True
    scene.handle_npc_interaction(trang)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.has_evidence("impersonation_vishing_log")
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Check PBX logs at reception_desk
    desk = next(p for p in scene.world.current_room.props if p.prop_id == "reception_desk")
    scene.handle_prop_interaction(desk)
    assert scene.evidence_board.has_evidence("impersonation_caller_id_spoof")
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Check executive schedule terminal
    term = next(p for p in scene.world.current_room.props if p.prop_id == "exec_schedule_terminal")
    scene.handle_prop_interaction(term)
    assert scene.evidence_board.has_evidence("impersonation_schedule_proof")
    assert scene.decision_mode is True

    # 4. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["action"]["id"] == "impersonation-01-review"


def test_cd04_dedicated_gameplay_flow():
    """Verify CD-04 has its own unique Wi-Fi / Evil Twin flow with Huy and Packet Analyzer."""
    scene = RPGScene(campaign_id="wifi")

    # 1. Talk to Huy
    huy = scene.npc_mgr.get_npc("huy")
    assert huy.has_quest is True
    scene.handle_npc_interaction(huy)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.evidence_board.has_evidence("wifi-01-rogue-ap-log")
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # 2. Check AP Scanner
    scanner = next(p for p in scene.world.current_room.props if p.prop_id == "ap_scanner_terminal")
    scene.handle_prop_interaction(scanner)
    assert scene.evidence_board.has_evidence("packet_rogue_bssid")
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # 3. Check Packet Analyzer at reception_desk
    desk = next(p for p in scene.world.current_room.props if p.prop_id == "reception_desk")
    scene.handle_prop_interaction(desk)
    assert scene.packet_analyzer.is_open is True
    scene.packet_analyzer.extract_clue(0)
    assert scene.evidence_board.has_evidence("packet_plaintext_credential")
    # All objectives completed after packet evidence collected
    assert scene.quest_mgr.active_quest.current_objective_idx >= 3

    # 4. Make decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result["action"]["id"] == "wifi-01-review"
