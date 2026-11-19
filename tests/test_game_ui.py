import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game"))

import pygame
from main import CyberGuard, display_flags
from ui import font, font_file
import ui
from game.scenarios import scenarios


def test_web_display_uses_fixed_surface_while_desktop_remains_resizable():
    assert display_flags("emscripten") == 0
    assert display_flags("win32") == pygame.RESIZABLE


def test_bundled_ui_font_renders_vietnamese_diacritics():
    pygame.font.init()
    game_font = font(24)
    assert font_file().is_file()
    rendered = game_font.render("ĐĂNG NHẬP  ·  BẢO MẬT", True, (255, 255, 255))
    assert rendered.get_width() > 100
    assert game_font.metrics("ĐĂNG NHẬP Ắ Ộ Ỹ") is not None
    assert all(metric is not None for metric in game_font.metrics("ĐĂNG NHẬP Ắ Ộ Ỹ"))


def test_login_field_click_uses_event_position(monkeypatch):
    app = CyberGuard()
    app.scene = "login"
    app.active_field = "email"
    app.controls = [(pygame.Rect(728, 222, 404, 57),
                     lambda: setattr(app, "active_field", "display_name"))]
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (0, 0))
    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": 1, "pos": (900, 250)})
    app.handle_event(event)
    assert app.active_field == "display_name"
    pygame.quit()


def test_all_twelve_game_scenes_render_and_expose_controls():
    app = CyberGuard()
    app.user = {"id": "preview", "display_name": "Agent", "email": "agent@example.com", "role": "player"}
    scenario = scenarios["phishing-01"]
    app.campaigns = [{"id": "phishing", "code": "CD-01", "title": "CHIẾC EMAIL BÍ ẨN", "category": "PHISHING",
                      "subtitle": "Điều tra thư giả mạo.", "story": "Điều tra một thư đáng ngờ.",
                      "objective": "Bảo vệ tài khoản.", "unlocked": True, "completed": False, "best_score": 0}]
    app.selected_campaign = app.campaigns[0]
    app.scenario = scenario
    app.session = {"id": "preview", "campaign_id": "phishing", "scenario_id": scenario["id"],
                   "scenario": scenario, "score": 70, "rank": "B", "scores": {"confidentiality": 70,
                   "integrity": 70, "availability": 70, "hygiene": 70}, "risk": 0, "mistakes": 0,
                   "inspected": [scenario["clues"][0]["id"], scenario["clues"][1]["id"]], "completed": False}
    app.evidence_details = {clue["id"]: clue for clue in scenario["clues"][:2]}
    app.pending_result = {"score": 70, "rank": "B", "scores": app.session["scores"], "score_delta": 0,
                          "risk_score": 0, "mistakes": 0, "completed": False,
                          "action": scenario["actions"][0], "learning_explanation": scenario["learning_explanation"],
                          "scenario": scenario}
    app.profile_data = {"completed_campaigns": 0, "best_score": 0}
    app.leaderboard_data = []
    app.admin_data = {"active_users": 1, "sessions": 1, "completion_rate": 100, "average_score": 70,
                      "common_mistakes": [], "risk_distribution": {"low": 1, "medium": 0, "high": 0}}
    app.admin_campaigns = []
    app.admin_scenarios = []
    app.admin_users = []
    scenes = ["splash", "login", "menu", "campaigns", "briefing", "simulation", "decision", "feedback",
              "results", "profile", "admin", "settings"]
    for scene in scenes:
        app.scene = scene
        app.draw()
        assert app.canvas.get_size() == (1280, 720)
        assert app.controls, f"{scene} has no interactive controls"
    pygame.quit()
