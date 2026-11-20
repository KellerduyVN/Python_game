"""RPGScene orchestrates all RPG Core & Systems for the Side-Scrolling 2D RPG 2.0 experience."""
from __future__ import annotations

import math
import uuid
import pygame

from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, GROUND_Y, PLAYER_HEIGHT,
    SCREEN_HEIGHT, SCREEN_WIDTH, STATE_PANICKING, STATE_WORKING
)
from game.rpg.collision import CollisionSystem
from game.rpg.camera import Camera
from game.rpg.player import Player
from game.rpg.entities import NPC, NPCManager
from game.rpg.world import WorldManager, InteractiveProp
from game.rpg.interaction import InteractionSystem
from game.rpg.dialogue import DialogueSystem, DialogueNode, DialogueChoice
from game.rpg.quest import QuestManager, Quest, QuestObjective
from game.rpg.evidence import EvidenceBoard, EvidenceItem
from game.rpg.events import EventDirector
from game.rpg.threat import ThreatProgression
from game.rpg.minigames.email_inspector import EmailHeaderInspector
from game.rpg.minigames.url_scanner import UrlScanner
from game.rpg.minigames.packet_analyzer import PacketAnalyzer
from game.rpg.minigames.sandbox import MalwareSandbox
from game.rules import composite_score, security_rank


class RPGScene:
    def __init__(self, api_client=None, on_return_menu=None):
        self.api = api_client
        self.on_return_menu = on_return_menu

        # Core Systems
        self.collision = CollisionSystem()
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.world = WorldManager(self.collision)
        self.player = Player(x=120, y=GROUND_Y - PLAYER_HEIGHT)
        self.npc_mgr = NPCManager()
        self.interaction = InteractionSystem()

        # Gameplay Systems
        self.dialogue = DialogueSystem()
        self.quest_mgr = QuestManager()
        self.evidence_board = EvidenceBoard()
        self.events = EventDirector()
        self.threat = ThreatProgression()

        # Mini-games
        self.email_inspector = EmailHeaderInspector(on_evidence_found=self._on_evidence_extracted)
        self.url_scanner = UrlScanner(on_evidence_found=self._on_evidence_extracted)
        self.packet_analyzer = PacketAnalyzer(on_evidence_found=self._on_evidence_extracted)
        self.malware_sandbox = MalwareSandbox(on_evidence_found=self._on_evidence_extracted)

        # Decision & Result State
        self.decision_mode: bool = False
        self.mission_completed: bool = False
        self.mission_result: dict | None = None
        self.session_id: str = str(uuid.uuid4())
        self.selected_decision_idx: int = 0

        # Setup Fonts
        self._init_fonts()

        # Build initial mission: CD-01 ("MÃ OTP CUỐI CÙNG")
        self._setup_cd01_mission()

    def _init_fonts(self):
        pygame.font.init()
        from game.ui import font
        self.font_header = font(26, bold=True)
        self.font_title = font(20, bold=True)
        self.font_body = font(16, bold=False)
        self.font_small = font(13, bold=False)

    def _setup_cd01_mission(self):
        # 1. Spawn NPCs
        linh = NPC("linh", "Linh — Trưởng nhóm SOC", "Người hướng dẫn", x=240, facing_right=True)
        linh.has_quest = True
        minh = NPC("minh", "Minh — Kế toán nội bộ", "Nạn nhân Phishing", x=820, facing_right=False)
        minh.state = STATE_WORKING
        huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Hỗ trợ Kỹ thuật", x=820, facing_right=False)
        huy.state = STATE_WORKING

        self.npc_mgr.add_npc(linh)
        self.npc_mgr.add_npc(minh)

        # 2. Setup Quest
        quest = Quest(
            quest_id="cd01_main",
            title="CHIẾC EMAIL BÍ ẨN: MÃ OTP CUỐI CÙNG",
            category="EMAIL PHISHING & SPOOFING",
            description="Điều tra thư mạo danh ban điều hành và bảo vệ tài khoản nhân viên Minh khỏi cuộc tấn công chiếm quyền.",
            objectives=[
                QuestObjective("obj_1", "Gặp Trưởng nhóm SOC Linh để nhận chỉ thị công tác.", target_npc="linh"),
                QuestObjective("obj_2", "Đến bàn làm việc của Minh để lắng nghe phản ánh.", target_npc="minh"),
                QuestObjective("obj_3", "Kiểm tra máy trạm của Minh qua công cụ NexaMail Forensics.", target_prop="desk_minh"),
                QuestObjective("obj_4", "Thu thập ít nhất 2 bằng chứng số vào Bảng Bằng Chứng [B]."),
                QuestObjective("obj_5", "ỨNG CỨU KHẨN CẤP: Chạy sang Phòng Máy Chủ IT phối hợp cùng Huy!", target_npc="huy"),
                QuestObjective("obj_6", "Mở Bảng Bằng Chứng [B] và đưa ra Quyết định Ứng cứu cuối cùng.")
            ]
        )
        self.quest_mgr.add_quest(quest)

        # 3. Setup Camera bounds
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

        # 4. Subscribe to Event Director
        self.events.subscribe("ALARM", self._on_alarm_event)

    def _on_evidence_extracted(self, clue_dict: dict):
        item = EvidenceItem(
            evidence_id=clue_dict["id"],
            title=clue_dict["display_label"],
            category=clue_dict.get("app", "EMAIL"),
            detail=clue_dict["detail"],
            signal=clue_dict.get("signal", "CRITICAL"),
            source_app=clue_dict.get("app", "NexaMail")
        )
        added = self.evidence_board.add_evidence(item)
        if added:
            self.events.show_toast(f"ĐÃ THU THẬP: {item.title}", duration=3.5, color=COLOR_GREEN)

        # Advance objective if 2 clues collected
        if self.evidence_board.collected_count >= 2:
            q = self.quest_mgr.active_quest
            if q and q.current_objective_idx == 3:
                self.quest_mgr.advance_objective()
                # Trigger Emergency Event!
                self.events.trigger("ALARM", {"source": "unauthorized_login"})

    def _on_alarm_event(self, data: dict):
        self.world.trigger_alarm(True)
        self.camera.trigger_shake(duration=1.4, magnitude=12.0)
        self.threat.start_escalation(rate=2.5)

        # Minh panics!
        minh = self.npc_mgr.get_npc("minh")
        if minh:
            minh.state = STATE_PANICKING
            minh.has_alert = True

        self.events.show_toast("🚨 BÁO ĐỘNG ĐỎ: Phát hiện đăng nhập trái phép vào tài khoản của Minh!", duration=5.0, color=COLOR_RED)

    def handle_npc_interaction(self, npc: NPC):
        q = self.quest_mgr.active_quest
        if not q:
            return

        if npc.npc_id == "linh":
            nodes = [
                DialogueNode(
                    node_id="start",
                    speaker_name="Linh — Trưởng nhóm SOC",
                    speaker_id="linh",
                    text="Chào bạn! Nhóm SOC vừa nhận cảnh báo thư đáng ngờ gửi tới phòng kế toán. Minh đang rất bối rối vì email yêu cầu OTP gấp.",
                    choices=[
                        DialogueChoice(text="Tôi sẽ qua bàn của Minh kiểm tra ngay.", next_node_id="accept"),
                        DialogueChoice(text="Có dấu hiệu gì bất thường trong email không chị?", next_node_id="details")
                    ]
                ),
                DialogueNode(
                    node_id="details",
                    speaker_name="Linh — Trưởng nhóm SOC",
                    speaker_id="linh",
                    text="Kẻ tấn công mạo danh Tổng Giám Đốc, tạo áp lực 15 phút. Hãy kiểm tra kỹ Return-Path và kết quả SPF/DKIM!",
                    choices=[
                        DialogueChoice(text="Rõ, tôi sẽ điều tra máy trạm của Minh.", next_node_id="accept")
                    ]
                ),
                DialogueNode(
                    node_id="accept",
                    speaker_name="Linh — Trưởng nhóm SOC",
                    speaker_id="linh",
                    text="Tốt lắm. Hãy đến máy trạm của Minh và nhấn [E] để soi email header. Cẩn thận đừng nhấp vào link!",
                    choices=[
                        DialogueChoice(text="Bắt đầu nhiệm vụ.", next_node_id=None)
                    ]
                )
            ]
            self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_linh_talked)

        elif npc.npc_id == "minh":
            if minh_is_panicking := (npc.state == STATE_PANICKING):
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Minh — Kế toán nội bộ",
                        speaker_id="minh",
                        text="Trời ơi! Máy tôi vừa hiện thông báo có người đang đăng nhập từ một địa chỉ IP lạ ở nước ngoài! Tôi phải làm sao đây?!",
                        choices=[
                            DialogueChoice(text="Bình tĩnh, không cung cấp thêm OTP! Tôi sẽ qua phòng IT gặp Huy phối hợp cô lập tài khoản.", next_node_id="calm")
                        ]
                    ),
                    DialogueNode(
                        node_id="calm",
                        speaker_name="Minh — Kế toán nội bộ",
                        speaker_id="minh",
                        text="Cảm ơn bạn! Hãy chạy ngay qua cửa bên phải để sang phòng Máy chủ gặp Huy nhé!",
                        choices=[DialogueChoice(text="Tôi đi ngay!", next_node_id=None)]
                    )
                ]
            else:
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Minh — Kế toán nội bộ",
                        speaker_id="minh",
                        text="May quá có bạn ở đây! Tôi vừa nhận email này từ Giám đốc bảo cập nhật OTP nội bộ gấp, nếu không sẽ bị khóa tài khoản trong 15 phút.",
                        choices=[
                            DialogueChoice(text="Đừng bấm gì cả! Để tôi mở máy trạm của bạn kiểm tra Email Header.", next_node_id="check")
                        ]
                    ),
                    DialogueNode(
                        node_id="check",
                        speaker_name="Minh — Kế toán nội bộ",
                        speaker_id="minh",
                        text="Vâng, máy trạm của tôi đang mở sẵn ứng dụng NexaMail đấy. Bạn nhấn [E] vào máy tính để kiểm tra nhé!",
                        choices=[DialogueChoice(text="Kiểm tra máy trạm của Minh.", next_node_id=None)]
                    )
                ]
            self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_minh_talked)

        elif npc.npc_id == "huy":
            nodes = [
                DialogueNode(
                    node_id="start",
                    speaker_name="Huy — Kỹ thuật viên IT",
                    speaker_id="huy",
                    text="Tôi vừa bắt được gói tin và log đăng nhập từ IP 194.26.29.11! Kẻ tấn công đang cố vượt qua xác thực bước hai. Chúng ta cần quyết định phương án xử lý ngay!",
                    choices=[
                        DialogueChoice(text="Mở Bảng Bằng Chứng [B] để chọn phương án ứng cứu sự cố.", next_node_id="decision")
                    ]
                ),
                DialogueNode(
                    node_id="decision",
                    speaker_name="Huy — Kỹ thuật viên IT",
                    speaker_id="huy",
                    text="Được rồi! Bạn hãy cân nhắc giữa: (1) Báo cáo & Chặn miền lập tức, (2) Xác minh nội bộ chậm rãi, hoặc (3) Thử nhấp link để test.",
                    choices=[DialogueChoice(text="Ra Quyết Định Ngay [D].", next_node_id=None)]
                )
            ]
            self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_huy_talked)

    def _on_linh_talked(self):
        q = self.quest_mgr.active_quest
        if q and q.current_objective_idx == 0:
            self.quest_mgr.advance_objective()
            linh = self.npc_mgr.get_npc("linh")
            if linh:
                linh.has_quest = False
            minh = self.npc_mgr.get_npc("minh")
            if minh:
                minh.has_quest = True

    def _on_minh_talked(self):
        q = self.quest_mgr.active_quest
        if q and q.current_objective_idx == 1:
            self.quest_mgr.advance_objective()
            minh = self.npc_mgr.get_npc("minh")
            if minh:
                minh.has_quest = False

    def _on_huy_talked(self):
        # Add network log evidence
        log_ev = EvidenceItem(
            evidence_id="phishing-01-log-ip",
            title="Nhật ký Đăng nhập Bất thường (IP 194.26.29.11)",
            category="NETWORK LOG",
            detail="Firewall phát hiện IP lạ từ Đông Âu cố gắng gửi request xác thực OTP liên tục vào cổng SSO NexaTech.",
            signal="CRITICAL",
            source_app="SOC Security Center"
        )
        self.evidence_board.add_evidence(log_ev)
        self.events.show_toast("ĐÃ NHẬN: Nhật ký đăng nhập IP lạ từ Huy", duration=3.0, color=COLOR_CYAN)

        q = self.quest_mgr.active_quest
        if q and q.current_objective_idx == 4:
            self.quest_mgr.advance_objective()

        # Open Decision Mode
        self.decision_mode = True

    def handle_prop_interaction(self, prop: InteractiveProp):
        if prop.prop_id == "desk_minh":
            self.email_inspector.open()
            q = self.quest_mgr.active_quest
            if q and q.current_objective_idx == 2:
                self.quest_mgr.advance_objective()

        elif prop.prop_id == "door_to_server":
            # Switch room to Server Room
            if self.world.switch_room("server_room"):
                self.player.x = 100
                self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
                self.camera.snap_to(self.player.x)
                # Spawn Huy in server room if not already
                if not self.npc_mgr.get_npc("huy"):
                    huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Hỗ trợ Kỹ thuật", x=820, facing_right=False)
                    huy.has_quest = True
                    self.npc_mgr.add_npc(huy)
                else:
                    self.npc_mgr.get_npc("huy").has_quest = True

        elif prop.prop_id == "door_to_office":
            # Switch back to office
            if self.world.switch_room("office"):
                self.player.x = 1950
                self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
                self.camera.snap_to(self.player.x)

        elif prop.prop_id == "soc_terminal":
            self.url_scanner.open()

    def make_decision(self, choice_idx: int):
        self.decision_mode = False
        self.threat.stop_escalation()
        self.world.trigger_alarm(False)

        # 3 Canonical Actions according to CD-01:
        actions = [
            {
                "id": "phishing-01-review",
                "title": "Báo cáo thư và chặn miền giả mạo",
                "consequences": "Nhóm chọn quy trình an toàn chuẩn SOC. Thư giả mạo bị chặn toàn diện, bằng chứng được bảo toàn, tài khoản của Minh được bảo vệ an toàn 100%.",
                "score_effects": {"confidentiality": 2, "integrity": 1, "availability": 0, "hygiene": 3},
                "risk_delta": 0,
                "risk": "LOW",
                "rank": "S"
            },
            {
                "id": "phishing-01-verify",
                "title": "Xác minh qua kênh nội bộ rồi cô lập thư",
                "consequences": "Nhóm giảm rủi ro nhưng việc chần chừ xác minh thủ công làm chậm tiến độ và tạo cơ hội để kẻ tấn công thử brute-force OTP.",
                "score_effects": {"confidentiality": 1, "integrity": 1, "availability": -1, "hygiene": 2},
                "risk_delta": 8,
                "risk": "MEDIUM",
                "rank": "B"
            },
            {
                "id": "phishing-01-shortcut",
                "title": "Mở liên kết để tự kiểm tra và thử nhập mã OTP",
                "consequences": "Sai lầm nghiêm trọng! Kẻ tấn công thu thập được mã OTP theo thời gian thực và chiếm đoạt hoàn toàn tài khoản nội bộ của Minh.",
                "score_effects": {"confidentiality": -12, "integrity": -8, "availability": -5, "hygiene": -14},
                "risk_delta": 24,
                "risk": "HIGH",
                "rank": "D"
            }
        ]

        action = actions[min(choice_idx, len(actions) - 1)]
        self.threat.apply_action_effect(action["score_effects"], action["risk_delta"])
        final_score = composite_score(self.threat.scores)

        self.mission_completed = True
        self.mission_result = {
            "action": action,
            "score": final_score,
            "rank": security_rank(final_score),
            "scores": dict(self.threat.scores),
            "risk_score": int(self.threat.threat_level),
            "learning_explanation": "Nhận diện thư giả mạo (Phishing): Luôn đối chiếu địa chỉ Return-Path với From, kiểm tra bản ghi SPF/DKIM và tuyệt đối không bao giờ chia sẻ mã OTP qua bất kỳ liên kết lạ nào!"
        }

        # Advance quest to completion
        q = self.quest_mgr.active_quest
        if q:
            q.is_completed = True

        self.events.show_toast(f"NHIỆM VỤ HOÀN TẤT! XẾP HẠNG: HẠNG {self.mission_result['rank']}", duration=6.0, color=COLOR_GREEN)

    def handle_event(self, event: pygame.event.Event) -> bool:
        # 1. Modals handle first
        if self.email_inspector.is_open:
            return self.email_inspector.handle_event(event)
        if self.url_scanner.is_open:
            return self.url_scanner.handle_event(event)
        if self.packet_analyzer.is_open:
            return self.packet_analyzer.handle_event(event)
        if self.malware_sandbox.is_open:
            return self.malware_sandbox.handle_event(event)
        if self.dialogue.is_active:
            return self.dialogue.handle_event(event)
        if self.quest_mgr.is_journal_open:
            return self.quest_mgr.handle_event(event)
        if self.evidence_board.is_board_open:
            return self.evidence_board.handle_event(event)

        # 2. Decision Mode Keyboard Navigation
        if self.decision_mode:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.make_decision(event.key - pygame.K_1)
                    return True
                elif event.key == pygame.K_ESCAPE:
                    self.decision_mode = False
                    return True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                modal_x = (SCREEN_WIDTH - 840) // 2
                modal_y = (SCREEN_HEIGHT - 480) // 2
                for i in range(3):
                    btn_r = pygame.Rect(modal_x + 30, modal_y + 110 + i * 95, 780, 80)
                    if btn_r.collidepoint(mx, my):
                        self.make_decision(i)
                        return True
            return True

        # 3. Mission Completed Screen
        if self.mission_completed:
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    if self.on_return_menu:
                        self.on_return_menu()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.on_return_menu:
                        self.on_return_menu()
            return True

        # 4. In-world hotkeys & interactions
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_e, pygame.K_SPACE):
                return self.interaction.trigger_interaction(
                    on_npc_talk=self.handle_npc_interaction,
                    on_prop_interact=self.handle_prop_interaction
                )
            elif event.key == pygame.K_j:
                self.quest_mgr.is_journal_open = True
                return True
            elif event.key == pygame.K_b:
                self.evidence_board.is_board_open = True
                return True
            elif event.key == pygame.K_d and self.evidence_board.collected_count >= 2:
                self.decision_mode = True
                return True
            elif event.key == pygame.K_ESCAPE and self.on_return_menu:
                self.on_return_menu()
                return True

        return False

    def update(self, dt: float):
        # Update World and Entities
        self.world.update(dt)
        self.npc_mgr.update(dt)
        self.events.update(dt)
        self.threat.update(dt)

        # Player input & motion
        keys = pygame.key.get_pressed()
        self.player.can_move = not (self.dialogue.is_active or self.email_inspector.is_open or
                                    self.decision_mode or self.mission_completed or
                                    self.quest_mgr.is_journal_open or self.evidence_board.is_board_open)
        self.player.handle_input(keys)
        self.player.update(dt, collision_system=self.collision)

        # Camera follow
        self.camera.follow(self.player.center_x, 360)
        self.camera.update(dt)

        # Interaction queries
        nearest_npc = self.npc_mgr.get_nearest_npc(self.player.center_x, self.player.center_y)
        nearest_prop = self.world.get_nearest_prop(self.player.center_x, self.player.center_y)
        self.interaction.update(self.player.center_x, self.player.center_y, nearest_npc, nearest_prop)

    def draw(self, surface: pygame.Surface):
        cam_to_screen = lambda wx, wy: (self.camera.to_screen_x(wx), self.camera.to_screen_y(wy))

        # 1. World background and architectural props
        self.world.draw(surface, cam_to_screen)

        # 2. NPCs
        self.npc_mgr.draw(surface, cam_to_screen)

        # 3. Player
        self.player.draw(surface, cam_to_screen)

        # 4. Emergency Ambient Lighting Overlay
        self.world.draw_lighting(surface)

        # 5. In-world interaction prompt
        if not (self.dialogue.is_active or self.decision_mode or self.mission_completed):
            self.interaction.draw_prompt(surface, self.font_body, cam_to_screen)

        # 6. HUD elements (Quest Tracker, Threat Meter, Toast)
        self.quest_mgr.draw_hud_tracker(surface, self.font_title, self.font_body)
        self.threat.draw_threat_meter(surface, self.font_small, x=SCREEN_WIDTH - 400, y=20)
        self.events.draw_toast(surface, self.font_title)

        # Bottom Controls Hint Bar
        hint_surf = self.font_small.render("[A/D] Di chuyển  ·  [Shift] Chạy nhanh  ·  [E] Tương tác  ·  [J] Nhiệm vụ  ·  [B] Bằng chứng  ·  [ESC] Menu", True, COLOR_MUTED)
        surface.blit(hint_surf, (20, SCREEN_HEIGHT - 30))

        # 7. Modals / Dialogue Windows
        self.dialogue.draw(surface, self.font_title, self.font_body)
        self.quest_mgr.draw_journal_modal(surface, self.font_header, self.font_title, self.font_body)
        self.evidence_board.draw_board_modal(surface, self.font_header, self.font_title, self.font_body)
        self.email_inspector.draw(surface, self.font_header, self.font_title, self.font_body)
        self.url_scanner.draw(surface, self.font_header, self.font_title, self.font_body)
        self.packet_analyzer.draw(surface, self.font_header, self.font_title, self.font_body)
        self.malware_sandbox.draw(surface, self.font_header, self.font_title, self.font_body)

        # 8. Decision Selection Window
        if self.decision_mode:
            self._draw_decision_window(surface)

        # 9. Mission Results Overlay
        if self.mission_completed and self.mission_result:
            self._draw_mission_results(surface)

    def _draw_decision_window(self, surface: pygame.Surface):
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 190))
        surface.blit(dim, (0, 0))

        modal_w, modal_h = 840, 500
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((12, 20, 34, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_AMBER, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header
        h_s = self.font_header.render("QUYẾT ĐỊNH ỨNG PHÓ SỰ CỐ AN NINH MẠNG (INCIDENT RESPONSE)", True, COLOR_AMBER)
        surface.blit(h_s, (modal_x + 30, modal_y + 20))
        sub_s = self.font_body.render("Dựa trên bằng chứng đã thu thập, chọn phương án hành động chính xác:", True, COLOR_CYAN)
        surface.blit(sub_s, (modal_x + 30, modal_y + 55))

        options = [
            ("1. BÁO CÁO THƯ & CHẶN TÊN MIỀN GIẢ MẠO [KHUYẾN NGHỊ]",
             "Quy trình chuẩn SOC: Cách ly thư, cập nhật blacklist DNS, bảo vệ tài khoản của Minh 100%."),
            ("2. XÁC MINH NỘI BỘ RỒI MỚI CÔ LẬP THƯ",
             "Chần chừ mất thời gian, tạo cơ hội cho kẻ tấn công brute-force thử OTP."),
            ("3. MỞ LIÊN KẾT ĐỂ TỰ KIỂM TRA VÀ THỬ NHẬP MÃ OTP",
             "RỦI RO CAO: Kẻ tấn công đánh cắp mã OTP ngay lập tức và chiếm quyền tài khoản!")
        ]

        for i, (title, desc) in enumerate(options):
            card_rect = pygame.Rect(modal_x + 30, modal_y + 95 + i * 115, 780, 95)
            card_color = (20, 42, 35) if i == 0 else ((35, 30, 20) if i == 1 else (45, 18, 25))
            pygame.draw.rect(surface, card_color, card_rect, border_radius=4)
            border_c = COLOR_GREEN if i == 0 else (COLOR_AMBER if i == 1 else COLOR_RED)
            pygame.draw.rect(surface, border_c, card_rect, width=2, border_radius=4)

            surface.blit(self.font_title.render(f"[{i + 1}] {title}", True, border_c), (card_rect.x + 16, card_rect.y + 14))
            surface.blit(self.font_body.render(desc, True, COLOR_WHITE), (card_rect.x + 16, card_rect.y + 48))

        surface.blit(self.font_body.render("Nhấn phím [1], [2], [3] hoặc nhấp chuột để đưa ra quyết định.", True, COLOR_MUTED), (modal_x + 30, modal_y + 455))

    def _draw_mission_results(self, surface: pygame.Surface):
        res = self.mission_result
        if not res:
            return

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 210))
        surface.blit(dim, (0, 0))

        modal_w, modal_h = 860, 560
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((10, 18, 32, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_CYAN, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Title
        h_s = self.font_header.render("KẾT QUẢ ĐIỀU TRA CHIẾN DỊCH: MÃ OTP CUỐI CÙNG", True, COLOR_CYAN)
        surface.blit(h_s, (modal_x + 30, modal_y + 24))

        # Big Rank Badge
        rank_rect = pygame.Rect(modal_x + modal_w - 150, modal_y + 24, 110, 90)
        pygame.draw.rect(surface, (16, 28, 48), rank_rect, border_radius=6)
        rank_color = COLOR_GREEN if res["rank"] == "S" else (COLOR_AMBER if res["rank"] in ("A", "B") else COLOR_RED)
        pygame.draw.rect(surface, rank_color, rank_rect, width=3, border_radius=6)
        r_txt = self.font_header.render(f"HẠNG {res['rank']}", True, rank_color)
        surface.blit(r_txt, (rank_rect.centerx - r_txt.get_width() // 2, rank_rect.y + 15))
        s_txt = self.font_body.render(f"{res['score']} ĐIỂM", True, COLOR_WHITE)
        surface.blit(s_txt, (rank_rect.centerx - s_txt.get_width() // 2, rank_rect.y + 54))

        # Action Chosen
        surface.blit(self.font_title.render("HÀNH ĐỘNG ĐÃ CHỌN:", True, COLOR_AMBER), (modal_x + 30, modal_y + 75))
        surface.blit(self.font_body.render(f"▶ {res['action']['title']}", True, COLOR_WHITE), (modal_x + 30, modal_y + 105))

        # Consequences
        surface.blit(self.font_title.render("HẬU QUẢ VẬN HÀNH THỰC TẾ:", True, COLOR_CYAN), (modal_x + 30, modal_y + 145))
        # Word wrap consequences
        words = res["action"]["consequences"].split(" ")
        lines = []
        cur = []
        for w in words:
            t = " ".join(cur + [w])
            if self.font_body.size(t)[0] < modal_w - 80:
                cur.append(w)
            else:
                lines.append(" ".join(cur))
                cur = [w]
        if cur:
            lines.append(" ".join(cur))
        for li, l_text in enumerate(lines[:3]):
            surface.blit(self.font_body.render(l_text, True, COLOR_WHITE), (modal_x + 30, modal_y + 175 + li * 24))

        # CIA Triad Breakdown
        cia_y = modal_y + 265
        surface.blit(self.font_title.render("ĐÁNH GIÁ CHỈ SỐ AN TOÀN THÔNG TIN (CIA TRIAD):", True, COLOR_AMBER), (modal_x + 30, cia_y))

        metrics = [
            ("Bảo mật (C):", res["scores"]["confidentiality"], "30%"),
            ("Toàn vẹn (I):", res["scores"]["integrity"], "25%"),
            ("Khả dụng (A):", res["scores"]["availability"], "20%"),
            ("Vệ sinh an ninh (H):", res["scores"]["hygiene"], "25%")
        ]

        for idx, (label, val, weight) in enumerate(metrics):
            bx = modal_x + 30 + idx * 200
            by = cia_y + 35
            b_rect = pygame.Rect(bx, by, 185, 70)
            pygame.draw.rect(surface, (16, 26, 44), b_rect, border_radius=4)
            pygame.draw.rect(surface, (28, 48, 78), b_rect, width=1, border_radius=4)

            surface.blit(self.font_small.render(f"{label} ({weight})", True, COLOR_CYAN), (bx + 10, by + 10))
            c_val = COLOR_GREEN if val >= 70 else (COLOR_AMBER if val >= 55 else COLOR_RED)
            surface.blit(self.font_title.render(f"{val} / 100", True, c_val), (bx + 10, by + 35))

        # Learning Explanation
        lexp_y = modal_y + 395
        surface.blit(self.font_title.render("BÀI HỌC KINH NGHIỆM:", True, COLOR_GREEN), (modal_x + 30, lexp_y))
        surface.blit(self.font_body.render(res["learning_explanation"], True, COLOR_WHITE), (modal_x + 30, lexp_y + 30))

        # Continue Button
        btn = pygame.Rect(modal_x + modal_w // 2 - 160, modal_y + modal_h - 60, 320, 42)
        pygame.draw.rect(surface, (20, 50, 75), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn, width=2, border_radius=4)
        lbl = self.font_title.render("TIẾP TỤC [ENTER]", True, COLOR_WHITE)
        surface.blit(lbl, (btn.centerx - lbl.get_width() // 2, btn.y + 10))
