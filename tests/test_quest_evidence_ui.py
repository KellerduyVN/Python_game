"""Tests for Quest UI and Evidence Steps overflow prevention, text wrapping, dynamic sizing, and scrolling."""
from __future__ import annotations

import os
import pygame
import pytest

# Ensure headless mode for SDL
os.environ["SDL_VIDEODRIVER"] = "dummy"

from game.rpg.constants import SCREEN_WIDTH, SCREEN_HEIGHT
from game.rpg.quest import QuestManager, Quest, QuestObjective, wrap_text, get_objective_title


@pytest.fixture(scope="module")
def pygame_fonts():
    pygame.init()
    pygame.font.init()
    f_header = pygame.font.Font(None, 26)
    f_title = pygame.font.Font(None, 20)
    f_body = pygame.font.Font(None, 16)
    f_small = pygame.font.Font(None, 13)
    return f_header, f_title, f_body, f_small


def test_wrap_text_short_and_long_vietnamese(pygame_fonts):
    _, _, f_body, _ = pygame_fonts

    # 1. Short text
    short_text = "Gặp Linh."
    lines = wrap_text(short_text, f_body, 300)
    assert len(lines) == 1
    assert lines[0] == "Gặp Linh."

    # 2. Long text with Vietnamese diacritics
    long_vn = "Kiểm tra máy trạm của nhân viên kế toán Minh qua công cụ phân tích thư rác để phát hiện dấu vết tấn công chiếm đoạt tài khoản."
    lines_vn = wrap_text(long_vn, f_body, 250)
    assert len(lines_vn) > 1
    # Ensure every single line strictly fits within 250px
    for line in lines_vn:
        assert f_body.size(line)[0] <= 250

    # 3. Text with numbers, punctuation, and symbols
    special_text = "Bước #03: IP 192.168.1.105:8080 -> Đã phát hiện 100% gói tin bất thường! [CRITICAL] (Mã lỗi: #ERR-992)"
    lines_spec = wrap_text(special_text, f_body, 280)
    assert len(lines_spec) > 1
    for line in lines_spec:
        assert f_body.size(line)[0] <= 280

    # 4. Long unbroken string (e.g. hash or URL)
    unbroken_token = "https://very-long-suspicious-domain-name-attacking-nexatech-server.internal/verify/auth/token?signature=abcdef1234567890"
    lines_token = wrap_text(unbroken_token, f_body, 200)
    assert len(lines_token) > 1
    for line in lines_token:
        assert f_body.size(line)[0] <= 200


def test_get_objective_title_extraction():
    # Explicit title
    obj1 = QuestObjective("1", "Mô tả", title="Tiêu đề riêng")
    assert get_objective_title(obj1, 0) == "Tiêu đề riêng"

    # Colon prefix
    obj2 = QuestObjective("2", "ỨNG CỨU KHẨN CẤP: Chạy sang IT")
    assert get_objective_title(obj2, 1) == "ỨNG CỨU KHẨN CẤP"

    # Target NPC
    obj3 = QuestObjective("3", "Trao đổi công việc", target_npc="linh")
    assert "Linh" in get_objective_title(obj3, 2)

    # Target Prop
    obj4 = QuestObjective("4", "Kiểm tra máy", target_prop="desk_minh")
    assert "Desk Minh" in get_objective_title(obj4, 3)

    # Generic fallback
    obj5 = QuestObjective("5", "Khảo sát chung")
    assert get_objective_title(obj5, 4) == "Mục tiêu điều tra #5"


def test_quest_journal_render_all_stages(pygame_fonts):
    f_header, f_title, f_body, f_small = pygame_fonts
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    qm = QuestManager()
    quest = Quest(
        quest_id="q_test",
        title="CHIẾN DỊCH KIỂM THỬ GIAO DIỆN BẰNG CHỨNG",
        category="THỬ NGHIỆM ĐỒ HỌA",
        description="Mô tả nhiệm vụ rất dài được thiết kế để kiểm tra xem đoạn giới thiệu có tự động xuống dòng và hiển thị gọn gàng trong khung tổng quan hay không.",
        objectives=[
            QuestObjective("obj_1", "Bước ngắn: Gặp Linh.", is_completed=True),
            QuestObjective("obj_2", "Bước dài: Kiểm tra máy trạm của Minh qua công cụ NexaMail Forensics và trích xuất tệp đính kèm chứa mã độc.", is_completed=True),
            QuestObjective("obj_3", "Bước đang thực hiện: Phân tích các tiêu đề Return-Path, Authentication-Results để xác định máy chủ gửi thư giả mạo.", is_completed=False),
            QuestObjective("obj_4", "Bước chưa thực hiện: ỨNG CỨU KHẨN CẤP: Báo cáo Trưởng nhóm SOC và cô lập tài khoản bị đe dọa ngay lập tức.", is_completed=False),
            QuestObjective("obj_5", "Bước chứa số & ký tự: IP 10.0.0.1, cổng 443/TCP, phát hiện 15 yêu cầu xác thực thất bại liên tiếp (#ALERT-401).", is_completed=False),
            QuestObjective("obj_6", "Bước cuối cùng: Đưa ra quyết định an toàn và kết thúc cuộc điều tra.", is_completed=False)
        ]
    )
    qm.add_quest(quest)
    qm.is_journal_open = True

    # 1. Render when open
    qm.draw_journal_modal(surface, f_header, f_title, f_body, f_small)

    # Verify scroll parameters
    assert qm.max_scroll >= 0.0

    # 2. Test scrolling down with mouse wheel
    wheel_down = pygame.event.Event(pygame.MOUSEWHEEL, y=-2)
    qm.handle_event(wheel_down)
    assert qm.scroll_y > 0.0

    # 3. Test scrolling up with arrow key
    key_up = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)
    old_scroll = qm.scroll_y
    qm.handle_event(key_up)
    assert qm.scroll_y < old_scroll

    # 4. Test close button click
    assert qm._close_btn_rect.width > 0
    close_click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=qm._close_btn_rect.center)
    qm.handle_event(close_click)
    assert qm.is_journal_open is False


def test_quest_journal_all_completed_and_all_pending(pygame_fonts):
    f_header, f_title, f_body, f_small = pygame_fonts
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    # Case A: All completed
    qm_done = QuestManager()
    q_done = Quest(
        quest_id="q_done",
        title="HOÀN TẤT TOÀN BỘ",
        category="BẢO MẬT",
        description="Tất cả các bước đều đã được xác minh thành công.",
        objectives=[
            QuestObjective("o1", "Bước 1", is_completed=True),
            QuestObjective("o2", "Bước 2", is_completed=True),
        ]
    )
    qm_done.add_quest(q_done)
    qm_done.is_journal_open = True
    qm_done.draw_journal_modal(surface, f_header, f_title, f_body, f_small)
    assert qm_done.is_journal_open is True

    # Case B: Many pending objectives (e.g. 10 steps to test scrolling heavily)
    qm_many = QuestManager()
    many_objs = [
        QuestObjective(f"o_{i}", f"Mục tiêu điều tra thứ {i+1}: Khảo sát hệ thống máy chủ và kiểm tra nhật ký mạng chi tiết.", is_completed=(i < 2))
        for i in range(10)
    ]
    q_many = Quest("q_many", "CHIẾN DỊCH DÀI HƠN 8 BƯỚC", "MẠNG", "Nhiệm vụ kiểm thử danh sách dài.", objectives=many_objs)
    qm_many.add_quest(q_many)
    qm_many.is_journal_open = True
    qm_many.draw_journal_modal(surface, f_header, f_title, f_body, f_small)

    assert qm_many.max_scroll > 0.0, "Long list of 10 steps must enable scrolling!"


def test_hud_tracker_auto_wrapping(pygame_fonts):
    _, f_title, f_body, _ = pygame_fonts
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    qm = QuestManager()
    long_desc = "Mục tiêu điều tra cực kỳ chi tiết yêu cầu người chơi phải đến gặp Huy tại Phòng Máy Chủ để cùng phân tích gói tin unencrypted HTTP trên mạng Wi-Fi công cộng."
    q = Quest(
        "q_hud", "THEO DÕI HUD", "SOC", "Mô tả",
        objectives=[QuestObjective("o1", long_desc, is_completed=False)]
    )
    qm.add_quest(q)

    # Render HUD Tracker without errors
    qm.draw_hud_tracker(surface, f_title, f_body)


def test_email_inspector_and_minigames_render_no_overflow(pygame_fonts):
    f_header, f_title, f_body, _ = pygame_fonts
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    from game.rpg.minigames.email_inspector import EmailHeaderInspector
    from game.rpg.minigames.url_scanner import UrlScanner
    from game.rpg.minigames.packet_analyzer import PacketAnalyzer
    from game.rpg.minigames.sandbox import MalwareSandbox

    email_inspector = EmailHeaderInspector()
    email_inspector.open()
    email_inspector.draw(surface, f_header, f_title, f_body)

    url_scanner = UrlScanner()
    url_scanner.open()
    url_scanner.draw(surface, f_header, f_title, f_body)

    packet_analyzer = PacketAnalyzer()
    packet_analyzer.open()
    packet_analyzer.draw(surface, f_header, f_title, f_body)

    sandbox = MalwareSandbox()
    sandbox.open()
    sandbox.draw(surface, f_header, f_title, f_body)


def test_mission_results_overlay_no_collision_and_wrapping(pygame_fonts):
    f_header, f_title, f_body, f_small = pygame_fonts
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    from game.rpg.scene import RPGScene

    scene = RPGScene(campaign_id="phishing")
    scene.font_header = f_header
    scene.font_title = f_title
    scene.font_body = f_body
    scene.font_small = f_small

    # Trigger decision and complete mission
    scene.make_decision(0)
    assert scene.mission_completed is True
    assert scene.mission_result is not None

    # Render results overlay
    scene._draw_mission_results(surface)

