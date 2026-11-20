import os
import sys
from pathlib import Path
import pygame
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game.rpg.dialogue import DialogueSystem, DialogueNode, DialogueChoice
from game.rpg.quest import QuestManager, Quest, QuestObjective
from game.rpg.evidence import EvidenceBoard, EvidenceItem
from game.rpg.events import EventDirector
from game.rpg.threat import ThreatProgression


def test_dialogue_system_branching_and_flags():
    pygame.init()
    dialogue = DialogueSystem()

    nodes = [
        DialogueNode(
            node_id="start",
            speaker_name="Linh",
            speaker_id="linh",
            text="Chào bạn, hãy kiểm tra máy trạm của Minh.",
            choices=[
                DialogueChoice(text="Tôi đi ngay", next_node_id="accept", set_flags=["ready_to_help"]),
                DialogueChoice(text="Có chuyện gì vậy?", next_node_id="info")
            ]
        ),
        DialogueNode(
            node_id="accept",
            speaker_name="Linh",
            speaker_id="linh",
            text="Cảm ơn bạn. Hãy cẩn thận với email lạ!"
        )
    ]

    dialogue.start_dialogue(nodes, "start")
    assert dialogue.is_active is True
    assert dialogue.current_node.node_id == "start"

    # Select first choice -> advances to accept and sets flag
    dialogue.select_choice(0)
    assert "ready_to_help" in dialogue.flags
    assert dialogue.current_node.node_id == "accept"


def test_quest_manager_progression():
    qm = QuestManager()
    quest = Quest(
        quest_id="test_quest",
        title="Nhiệm vụ Test",
        category="Test",
        description="Mô tả test",
        objectives=[
            QuestObjective(objective_id="obj_1", description="Bước 1"),
            QuestObjective(objective_id="obj_2", description="Bước 2")
        ]
    )
    qm.add_quest(quest)
    assert qm.active_quest.current_objective_idx == 0
    assert qm.active_quest.active_objective.objective_id == "obj_1"

    # Advance objective
    advanced = qm.advance_objective()
    assert advanced is True
    assert qm.active_quest.current_objective_idx == 1
    assert qm.active_quest.active_objective.objective_id == "obj_2"

    # Complete last objective
    qm.advance_objective()
    assert qm.active_quest.is_completed is True


def test_evidence_board_collection_and_linking():
    board = EvidenceBoard()
    ev1 = EvidenceItem("ev_1", "Thư mạo danh", "EMAIL", "Chi tiết 1", signal="CRITICAL")
    ev2 = EvidenceItem("ev_2", "URL rút gọn", "NETWORK", "Chi tiết 2", signal="WARNING")

    board.add_evidence(ev1)
    board.add_evidence(ev2)
    assert board.collected_count == 2
    assert board.has_evidence("ev_1")

    # Link evidence
    board.link_evidence("ev_1", "ev_2")
    assert len(board.connections) == 1


def test_event_director_and_threat_progression():
    director = EventDirector()
    received = []
    director.subscribe("ALARM", lambda data: received.append(data.get("msg")))

    director.trigger("ALARM", {"msg": "red_alert"})
    assert received == ["red_alert"]

    # Threat progression
    tp = ThreatProgression()
    assert tp.threat_level == 0.0
    tp.start_escalation(rate=10.0)
    tp.update(dt=1.0)
    assert tp.threat_level >= 10.0
