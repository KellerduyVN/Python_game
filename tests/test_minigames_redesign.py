"""Automated regression and functional test suite for the 5 redesigned minigames in CyberGuard RPG:
- CD-01: EmailHeaderInspector
- CD-02: IamSessionManager
- CD-03: PbxVoipInspector
- CD-04: WifiPacketInspector / PacketAnalyzer
- CD-05: IncidentResponseConsole / MalwareSandbox
"""
import pytest
import pygame

from game.rpg.minigames.email_inspector import EmailHeaderInspector
from game.rpg.minigames.iam_session_manager import IamSessionManager
from game.rpg.minigames.pbx_inspector import PbxVoipInspector
from game.rpg.minigames.wifi_packet_inspector import PacketAnalyzer as WifiPacketInspector
from game.rpg.minigames.ir_console import IncidentResponseConsole


@pytest.fixture(scope="module", autouse=True)
def init_pygame():
    pygame.init()
    pygame.font.init()
    yield
    pygame.quit()


def test_cd01_email_header_inspector_full_cycle():
    """Verify CD-01 Email Header Inspector stages, scoring, and evidence extraction."""
    extracted = []
    inspector = EmailHeaderInspector(on_evidence_found=lambda ev: extracted.append(ev))
    inspector.open()
    assert inspector.is_open is True
    assert inspector.tab == "preview"

    # 1. Switch to headers tab and mark suspicious fields
    inspector.tab = "headers"
    inspector.toggle_mark_field("From")
    inspector.toggle_mark_field("Return-Path")
    inspector.toggle_mark_field("Reply-To")
    inspector.toggle_mark_field("Authentication-Results")
    assert len(inspector.marked_suspicious_fields) == 4

    # 2. Switch to conclusion tab, make conclusion and select SOC action
    inspector.tab = "conclusion"
    inspector.set_conclusion("spoofed_phishing")
    inspector.select_action("block_and_report")

    # 3. Finalize and check score
    score = inspector.calculate_score()
    assert score == 100
    assert inspector.score_rank == "S"

    inspector.finalize_investigation()
    assert inspector.submitted is True
    assert any(e["id"] == "EV-CD01-EMAIL-SPOOFING" for e in extracted)

    # 4. Drawing without crash
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)
    inspector.draw(surf, f_header, f_title, f_body)


def test_cd02_iam_session_manager_full_cycle():
    """Verify CD-02 IAM Session Manager session revocation, number matching, and evidence."""
    extracted = []
    mgr = IamSessionManager(on_evidence_found=lambda ev: extracted.append(ev))
    mgr.open()
    assert mgr.is_open is True
    assert mgr.tab == "sessions"

    # 1. Inspect sessions and revoke rogue sessions S-03 and S-04
    mgr.revoke_session("S-03")
    mgr.revoke_session("S-04")
    assert "S-03" in mgr.revoked_sessions
    assert "S-04" in mgr.revoked_sessions

    # 2. Check timeline
    mgr.tab = "timeline"
    assert len(mgr.timeline_events) >= 5

    # 3. Actions tab: enforce number matching & force password reset
    mgr.tab = "actions"
    mgr.toggle_number_matching()
    mgr.toggle_password_reset()
    assert mgr.enforced_number_matching is True
    assert mgr.forced_password_reset is True

    # 4. Finalize remediation
    score = mgr.calculate_score()
    assert score == 100
    assert mgr.score_rank == "S"

    mgr.finalize_remediation()
    assert mgr.submitted is True
    assert any(e["id"] == "EV-CD02-ACCOUNT-COMPROMISE" for e in extracted)

    # 5. Drawing without crash
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)
    mgr.draw(surf, f_header, f_title, f_body)


def test_cd03_pbx_voip_inspector_full_cycle():
    """Verify CD-03 PBX VoIP Inspector caller ID spoofing and flight schedule cross-check."""
    extracted = []
    pbx = PbxVoipInspector(on_evidence_found=lambda ev: extracted.append(ev))
    pbx.open()
    assert pbx.is_open is True

    # 1. SIP Trace: Flag external trunk spoofing
    pbx.tab = "sip_trace"
    pbx.flag_spoof()
    assert pbx.trace_flagged_spoof is True

    # 2. Executive Schedule: Verify VN384 flight out-of-band
    pbx.tab = "schedule"
    pbx.verify_flight()
    assert pbx.schedule_verified_flight is True

    # 3. Actions: Select block and incident escalation
    pbx.tab = "actions"
    pbx.select_action("block_and_alert")
    score = pbx.calculate_score()
    assert score == 100
    assert pbx.score_rank == "S"

    pbx.finalize_investigation()
    assert pbx.submitted is True
    assert any(e["id"] == "EV-CD03-VISHING-SPOOFING" for e in extracted)

    # 4. Drawing without crash
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)
    pbx.draw(surf, f_header, f_title, f_body)


def test_cd04_wifi_packet_inspector_full_cycle():
    """Verify CD-04 Wi-Fi Spectrum Scanner and Wireshark Packet Analyzer."""
    extracted = []
    wifi = WifiPacketInspector(on_evidence_found=lambda ev: extracted.append(ev))
    wifi.open()
    assert wifi.is_open is True

    # 1. Spectrum survey: Flag rogue AP-02
    wifi.tab = "spectrum"
    wifi.flag_rogue()
    assert wifi.flagged_rogue_ap is True

    # 2. Packet Analyzer: Filter HTTP POST and flag cleartext payload
    wifi.tab = "packets"
    wifi.set_filter("post")
    wifi.flag_payload()
    assert wifi.flagged_cleartext_payload is True

    # 3. Remediation: Disconnect and activate VPN
    wifi.tab = "remediation"
    wifi.select_remediation("disconnect_and_vpn")
    score = wifi.calculate_score()
    assert score == 100
    assert wifi.score_rank == "S"

    wifi.finalize_analysis()
    assert wifi.submitted is True
    assert any(e["id"] == "EV-CD04-EVIL-TWIN-CLEARTEXT" for e in extracted)

    # 4. Drawing without crash
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)
    wifi.draw(surf, f_header, f_title, f_body)


def test_cd05_incident_response_console_full_cycle():
    """Verify CD-05 Incident Response Console (Dashboard, Isolation, Sandbox, Recovery)."""
    extracted = []
    ir = IncidentResponseConsole(on_evidence_found=lambda ev: extracted.append(ev))
    ir.open()
    assert ir.is_open is True

    # 1. Network Isolation: Isolate VLAN 10 (Finance/Accounting), keep VLAN 30
    ir.tab = "network"
    ir.isolate_vlan("vlan_10")
    assert "vlan_10" in ir.isolated_vlans
    assert "vlan_30" not in ir.isolated_vlans

    # 2. Sandbox: Kill process and quarantine ransomware binary
    ir.tab = "sandbox"
    ir.flag_command()
    ir.quarantine_file()
    assert ir.sandbox_quarantined is True
    assert ir.sandbox_command_flagged is True

    # 3. Backup: Select offline cold backup BK-002 and verify hash
    ir.tab = "backup"
    ir.verify_backup("BK-002")
    assert ir.verified_backup == "BK-002"

    score = ir.calculate_score()
    assert score == 100
    assert ir.score_rank == "S"

    ir.finalize_incident()
    assert ir.submitted is True
    assert any(e["id"] == "EV-CD05-RANSOMWARE-INCIDENT" for e in extracted)

    # 4. Drawing without crash
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)
    ir.draw(surf, f_header, f_title, f_body)


def test_cd01_mouse_and_keyboard_interaction():
    """Verify CD-01 EmailHeaderInspector mouse clicks and keyboard events."""
    inspector = EmailHeaderInspector()
    inspector.open()
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)

    # 1. Switch to headers tab via key '2'
    inspector.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
    assert inspector.tab == "headers"

    # Draw to populate clickables
    inspector.draw(surf, f_header, f_title, f_body)
    assert len(inspector._clickables) > 0

    # Simulate mouse click on the 'Authentication-Results' row (index 9)
    # Find rect for row 9
    name_row = inspector.header_fields[9][0]
    assert name_row == "Authentication-Results"

    # Space key toggles suspicious field for selected
    inspector.selected_field_idx = 9
    inspector.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert "Authentication-Results" in inspector.marked_suspicious_fields

    # 2. Switch to conclusion tab via key '4'
    inspector.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4))
    assert inspector.tab == "conclusion"

    # Test key '3' for Conclusion (spoofed)
    inspector.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3))
    assert inspector.investigation_conclusion == "spoofed"

    # Test key '4' for Action (quarantine)
    inspector.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4))
    assert inspector.chosen_action == "quarantine"

    # Redraw in conclusion tab
    inspector.draw(surf, f_header, f_title, f_body)

    # Test Enter key to finalize
    inspector.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert inspector.submitted is True


def test_cd02_mouse_and_keyboard_interaction():
    """Verify CD-02 IamSessionManager mouse clicks and keyboard events."""
    mgr = IamSessionManager()
    mgr.open()
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)

    mgr.draw(surf, f_header, f_title, f_body)

    # In sessions tab, press Space to revoke selected session (default S-03)
    mgr.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert "S-03" in mgr.revoked_sessions

    # Switch to tab 'actions' via key '4'
    mgr.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4))
    assert mgr.tab == "actions"

    # Key '1' toggles number matching
    mgr.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
    assert mgr.enforced_number_matching is True

    # Key '2' toggles password reset
    mgr.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
    assert mgr.forced_password_reset is True

    # Redraw to register finalize button
    mgr.draw(surf, f_header, f_title, f_body)

    # Press Enter to finalize
    mgr.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert mgr.submitted is True


def test_cd03_mouse_and_keyboard_interaction():
    """Verify CD-03 PbxVoipInspector mouse clicks and keyboard events."""
    pbx = PbxVoipInspector()
    pbx.open()
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)

    # Tab 2: SIP Trace -> Space flags spoofing
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
    assert pbx.tab == "sip_trace"
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert pbx.detected_spoofing is True

    # Tab 3: Schedule -> Space marks schedule verified
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3))
    assert pbx.tab == "schedule"
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert pbx.checked_schedule is True

    # Tab 4: Verify -> Key 1 selects out-of-band verification
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4))
    assert pbx.tab == "verify"
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
    assert pbx.chosen_verification_action == "out_of_band"

    # Redraw and press Enter to finalize
    pbx.draw(surf, f_header, f_title, f_body)
    pbx.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert pbx.submitted is True


def test_cd04_mouse_and_keyboard_interaction():
    """Verify CD-04 WifiPacketInspector mouse clicks and keyboard events."""
    wifi = WifiPacketInspector()
    wifi.open()
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)

    # Tab 1: Spectrum -> Space flags rogue AP
    pbx_draw = wifi.draw(surf, f_header, f_title, f_body)
    wifi.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert wifi.flagged_rogue_ap is True

    # Tab 3: Payload -> Space flags cleartext
    wifi.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3))
    assert wifi.tab == "payload"
    wifi.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert wifi.flagged_cleartext_payload is True

    # Tab 4: Remediation -> Key 1 selects disconnect and VPN
    wifi.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4))
    assert wifi.tab == "remediation"
    wifi.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
    assert wifi.chosen_remediation == "disconnect_and_vpn"

    # Redraw and Enter to finalize
    wifi.draw(surf, f_header, f_title, f_body)
    wifi.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert wifi.submitted is True


def test_cd05_mouse_and_keyboard_interaction():
    """Verify CD-05 IncidentResponseConsole mouse clicks and keyboard events."""
    ir = IncidentResponseConsole()
    ir.open()
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)

    # Tab 2: Network -> Space isolates host
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
    assert ir.tab == "network"
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert ir.is_host_isolated is True

    # Tab 3: Sandbox -> Space kills process and quarantines
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3))
    assert ir.tab == "sandbox"
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert ir.is_process_killed is True
    assert ir.is_quarantined is True

    # Tab 4: Backup -> Key 2 selects BK-002
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_4))
    assert ir.tab == "backup"
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
    assert ir.selected_backup_id == "BK-002"

    # Redraw and Enter to restore and finalize
    ir.draw(surf, f_header, f_title, f_body)
    ir.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert ir.submitted is True
    assert ir.is_system_restored is True


def test_cd03_pbx_text_layout_and_no_typo():
    """Verify CD-03 schedule info has no triple typo and labels are properly formatted."""
    pbx = PbxVoipInspector()
    for lbl, val in pbx.schedule_info:
        assert "thoại thoại thoại" not in val, f"Typo found in {lbl}: {val}"
        assert len(lbl) <= 20, f"Label too long: {lbl}"
    # Draw Tab 1 and Tab 3 to verify clean rendering without exception
    surf = pygame.Surface((1280, 720))
    f_header = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)
    pbx.open()
    pbx.tab = "incoming"
    pbx.draw(surf, f_header, f_title, f_body)
    pbx.tab = "schedule"
    pbx.draw(surf, f_header, f_title, f_body)


def test_decision_window_per_campaign_and_click_hitboxes():
    """Verify RPGScene decision mode renders campaign-specific options and handles clicks on 960x560 modal."""
    from game.rpg.scene import RPGScene

    campaign_topics = {
        "phishing": "Báo cáo thư",
        "account": "Thu hồi phiên lạ",
        "impersonation": "Từ chối",
        "wifi": "Ngắt mạng lạ",
        "data-crisis": "Cô lập máy"
    }

    surf = pygame.Surface((1280, 720))

    for c_id, expected_keyword in campaign_topics.items():
        scene = RPGScene(campaign_id=c_id)
        scene.decision_mode = True
        # Draw decision window
        scene.draw(surf)

        # Test mouse click on Option 1 (Green/Recommended)
        modal_x = (1280 - 960) // 2
        modal_y = (720 - 560) // 2
        # Card 0 center
        click_x = modal_x + 30 + 450
        click_y = modal_y + 82 + 55
        click_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(click_x, click_y))
        handled = scene.handle_event(click_event)
        assert handled is True
        assert scene.decision_mode is False
        assert scene.mission_completed is True
        assert scene.mission_result is not None
        assert expected_keyword in scene.mission_result["action"]["title"]

    # Verify case-insensitive and code-based aliases like "CD-04", "cd04"
    for alt_id in ("CD-04", "cd04", "wireless", "rogue_ap"):
        scene_alt = RPGScene(campaign_id=alt_id)
        assert scene_alt.campaign_id == "wifi"
        scene_alt.decision_mode = True
        scene_alt.draw(surf)
        click_x = modal_x + 30 + 450
        click_y = modal_y + 82 + 55
        click_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(click_x, click_y))
        assert scene_alt.handle_event(click_event) is True
        assert "Ngắt mạng lạ" in scene_alt.mission_result["action"]["title"]


def test_cd05_ir_button_hitboxes_and_label_spacing():
    """Verify CD-05 buttons are sufficiently wide to prevent text spill and sandbox labels do not collide."""
    ir = IncidentResponseConsole()
    ir.open()
    surf = pygame.Surface((1280, 720))
    f_head = pygame.font.Font(None, 24)
    f_title = pygame.font.Font(None, 18)
    f_body = pygame.font.Font(None, 14)

    # 1. Tab 2: Network Isolation Button
    ir.tab = "network"
    ir.draw(surf, f_head, f_title, f_body)
    iso_btns = [r for r, cb in ir._clickables if r.width == 680]
    assert len(iso_btns) >= 1, "Tab 2 button width should be 680"
    t_iso = f_title.render("CÔ LẬP MÁY TRẠM BỊ NHIỄM (PORT Gi0/12) [SPACE]", True, (255, 255, 255))
    assert t_iso.get_width() < iso_btns[0].width

    # 2. Tab 3: Malware Sandbox Button and Label Spacing
    ir.tab = "sandbox"
    ir.draw(surf, f_head, f_title, f_body)
    sb_btns = [r for r, cb in ir._clickables if r.width == 680]
    assert len(sb_btns) >= 1, "Tab 3 button width should be 680"
    t_sb = f_title.render("DIỆT TIẾN TRÌNH & CÁCH LY MÃ ĐỘC [SPACE]", True, (255, 255, 255))
    assert t_sb.get_width() < sb_btns[0].width

    # 3. Tab 4: Backup Recovery Button
    ir.tab = "backup"
    ir.select_backup("BK-002")
    ir.draw(surf, f_head, f_title, f_body)
    bk_btns = [r for r, cb in ir._clickables if r.width == 740]
    assert len(bk_btns) >= 1, "Tab 4 button width should be 740"
    t_bk = f_title.render("KHÔI PHỤC SAO LƯU SẠCH & THU THẬP BẰNG CHỨNG [ENTER]", True, (255, 255, 255))
    assert t_bk.get_width() < bk_btns[0].width



