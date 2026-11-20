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
from game.rpg.text_util import wrap_text
from game.rules import composite_score, security_rank


class RPGScene:
    def __init__(self, api_client=None, campaign_id: str = "phishing", on_return_menu=None, on_mission_completed=None):
        self.api = api_client
        self.campaign_id = campaign_id
        self.on_return_menu = on_return_menu
        self.on_mission_completed = on_mission_completed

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

        # Build campaign mission
        self._setup_mission(self.campaign_id)

    def _setup_mission(self, campaign_id: str):
        if campaign_id == "account":
            self._setup_cd02_mission()
        elif campaign_id == "impersonation":
            self._setup_cd03_mission()
        elif campaign_id == "wifi":
            self._setup_cd04_mission()
        elif campaign_id == "data-crisis":
            self._setup_cd05_mission()
        else:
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
        self.events.subscribe("ALARM", self._on_alarm_event)

    def _setup_cd02_mission(self):
        linh = NPC("linh", "Linh — Trưởng nhóm SOC", "Người hướng dẫn", x=240, facing_right=True)
        linh.has_quest = True
        minh = NPC("minh", "Minh — Kế toán nội bộ", "Nạn nhân Rò rỉ", x=820, facing_right=False)
        minh.state = STATE_WORKING
        self.npc_mgr.add_npc(linh)
        self.npc_mgr.add_npc(minh)

        quest = Quest(
            quest_id="cd02_main",
            title="TÀI KHOẢN BỊ ĐE DỌA: RÒ RỈ MẬT KHẨU",
            category="ACCOUNT SECURITY & CREDENTIALS",
            description="Điều tra thông tin đăng nhập bị rò rỉ trên diễn đàn ngầm và kích hoạt xác thực đa yếu tố MFA.",
            objectives=[
                QuestObjective("obj_1", "Nhận cảnh báo từ Linh về việc phát hiện mật khẩu rò rỉ.", target_npc="linh"),
                QuestObjective("obj_2", "Kiểm tra máy trạm tại Bàn SOC Terminal để soi URL đăng nhập.", target_prop="soc_terminal"),
                QuestObjective("obj_3", "Thu thập bằng chứng và đưa ra quyết định thu hồi phiên truy cập.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

    def _setup_cd03_mission(self):
        trang = NPC("trang", "Trang — Quản lý Vận hành", "Người yêu cầu gấp", x=400, facing_right=True)
        trang.has_quest = True
        self.npc_mgr.add_npc(trang)

        quest = Quest(
            quest_id="cd03_main",
            title="KẺ GIẢ DANH: THAO TÚNG TÂM LÝ (PRETEXTING)",
            category="SOCIAL ENGINEERING DEFENSE",
            description="Phát hiện và ngăn chặn cuộc tấn công mạo danh ban điều hành đòi cấp quyền truy cập khẩn cấp.",
            objectives=[
                QuestObjective("obj_1", "Gặp Trang để xác minh cuộc gọi yêu cầu chuyển tiền/cấp mã OTP.", target_npc="trang"),
                QuestObjective("obj_2", "Xác minh độc lập qua kênh phụ và đưa ra quyết định bảo vệ dữ liệu.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

    def _setup_cd04_mission(self):
        if self.world.switch_room("corridor"):
            self.player.x = 100
        huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Hỗ trợ Mạng", x=800, facing_right=False)
        huy.has_quest = True
        self.npc_mgr.add_npc(huy)

        quest = Quest(
            quest_id="cd04_main",
            title="MẠNG WI-FI NGUY HIỂM: ĐIỂM TRUY CẬP GIẢ MẠO",
            category="NETWORK SECURITY & MITM",
            description="Phát hiện điểm phát sóng Wi-Fi Evil Twin bắt trộm mật khẩu không mã hóa tại sảnh tiếp khách.",
            objectives=[
                QuestObjective("obj_1", "Gặp Huy tại Sảnh hành lang để phân tích lưu lượng Wi-Fi.", target_npc="huy"),
                QuestObjective("obj_2", "Sử dụng Packet Analyzer để bắt gói tin unencrypted HTTP.", target_prop="reception_desk"),
                QuestObjective("obj_3", "Ngắt kết nối mạng lạ và chuyển sang đường hầm VPN an toàn.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

    def _setup_cd05_mission(self):
        if self.world.switch_room("server_room"):
            self.player.x = 100
        huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Ứng phó Mã độc", x=820, facing_right=False)
        huy.has_quest = True
        self.npc_mgr.add_npc(huy)

        quest = Quest(
            quest_id="cd05_main",
            title="KHỦNG HOẢNG DỮ LIỆU: ĐƯƠNG ĐẦU RANSOMWARE",
            category="INCIDENT RESPONSE & ISOLATION",
            description="Ngăn chặn mã độc tống tiền mã hóa hệ thống tệp và cô lập máy chủ an toàn.",
            objectives=[
                QuestObjective("obj_1", "Chạy vào Phòng Máy chủ gặp Huy xử lý sự cố ransomware.", target_npc="huy"),
                QuestObjective("obj_2", "Mở Malware Sandbox để phân tích và cô lập tệp .pdf.exe độc hại.", target_prop="rack_1"),
                QuestObjective("obj_3", "Đưa ra quyết định cô lập mạng máy chủ giữ nguyên bằng chứng số.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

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

        campaign_actions = {
            "phishing": [
                {"id": "phishing-01-review", "title": "Báo cáo thư và chặn miền giả mạo",
                 "consequences": "Nhóm chọn quy trình an toàn chuẩn SOC. Thư giả mạo bị chặn toàn diện, bằng chứng được bảo toàn, tài khoản của Minh được bảo vệ an toàn 100%.",
                 "score_effects": {"confidentiality": 2, "integrity": 1, "availability": 0, "hygiene": 3}, "risk_delta": 0, "risk": "LOW", "rank": "S",
                 "learning_explanation": "Nhận diện thư giả mạo (Phishing): Luôn đối chiếu địa chỉ Return-Path với From, kiểm tra bản ghi SPF/DKIM và tuyệt đối không bao giờ chia sẻ mã OTP qua liên kết lạ!"},
                {"id": "phishing-01-verify", "title": "Xác minh qua kênh nội bộ rồi cô lập thư",
                 "consequences": "Nhóm giảm rủi ro nhưng việc chần chừ xác minh thủ công làm chậm tiến độ và tạo cơ hội để kẻ tấn công thử brute-force OTP.",
                 "score_effects": {"confidentiality": 1, "integrity": 1, "availability": -1, "hygiene": 2}, "risk_delta": 8, "risk": "MEDIUM", "rank": "B",
                 "learning_explanation": "Xác minh nội bộ là cần thiết nhưng cần cô lập thư độc hại song song để tránh kẻ tấn công kịp khai thác."},
                {"id": "phishing-01-shortcut", "title": "Mở liên kết để tự kiểm tra và thử nhập mã OTP",
                 "consequences": "Sai lầm nghiêm trọng! Kẻ tấn công thu thập được mã OTP theo thời gian thực và chiếm đoạt hoàn toàn tài khoản nội bộ của Minh.",
                 "score_effects": {"confidentiality": -12, "integrity": -8, "availability": -5, "hygiene": -14}, "risk_delta": 24, "risk": "HIGH", "rank": "D",
                 "learning_explanation": "Tuyệt đối không bao giờ nhập mã xác thực OTP vào các trang web lạ hoặc qua liên kết được gửi từ email chưa được kiểm chứng!"}
            ],
            "account": [
                {"id": "account-01-review", "title": "Thu hồi phiên lạ và đặt lại thông tin xác thực",
                 "consequences": "Các phiên đăng nhập từ IP lạ bị hủy bỏ ngay lập tức, mật khẩu được đổi mới qua kênh an toàn, kích hoạt thành công MFA.",
                 "score_effects": {"confidentiality": 3, "integrity": 2, "availability": 0, "hygiene": 3}, "risk_delta": 0, "risk": "LOW", "rank": "S",
                 "learning_explanation": "Khi phát hiện rò rỉ tài khoản, hành động đầu tiên phải là thu hồi token phiên (Revoke Sessions) và kích hoạt MFA."},
                {"id": "account-01-verify", "title": "Xác minh chủ tài khoản qua quản lý rồi giới hạn phiên",
                 "consequences": "Bảo vệ được tài khoản nhưng thời gian xác minh kéo dài làm gián đoạn công việc của bộ phận kế toán.",
                 "score_effects": {"confidentiality": 1, "integrity": 1, "availability": -1, "hygiene": 2}, "risk_delta": 8, "risk": "MEDIUM", "rank": "B",
                 "learning_explanation": "Cần có cơ chế tự động tạm khóa tài khoản khi có cảnh báo rò rỉ thay vì chờ phê duyệt thủ công."},
                {"id": "account-01-shortcut", "title": "Chấp thuận yêu cầu MFA để dừng thông báo",
                 "consequences": "Hacker vượt qua xác thực bước hai và truy cập trực tiếp vào hệ thống quản trị nội bộ!",
                 "score_effects": {"confidentiality": -10, "integrity": -8, "availability": -4, "hygiene": -12}, "risk_delta": 22, "risk": "HIGH", "rank": "D",
                 "learning_explanation": "MFA Fatigue Attack: Kẻ tấn công spam yêu cầu MFA để người dùng bấm chấp thuận trong vô thức. Tuyệt đối không phê duyệt nếu không phải do mình thao tác!"}
            ],
            "impersonation": [
                {"id": "impersonation-01-review", "title": "Từ chối chia sẻ mã và gọi lại số nội bộ đã xác thực",
                 "consequences": "Đòn tấn công tâm lý bị vô hiệu hóa hoàn toàn, kẻ mạo danh bị nhận diện và đưa vào danh sách đen.",
                 "score_effects": {"confidentiality": 3, "integrity": 2, "availability": 0, "hygiene": 3}, "risk_delta": 0, "risk": "LOW", "rank": "S",
                 "learning_explanation": "Social Engineering / Pretexting: Luôn xác minh chéo qua kênh chính thức (Out-of-band verification) trước bất kỳ yêu cầu khẩn cấp nào."},
                {"id": "impersonation-01-verify", "title": "Tạm giữ yêu cầu và nhờ quản lý xác minh độc lập",
                 "consequences": "Quy trình an toàn được tuân thủ nhưng việc chuyển tiếp xử lý thủ công gây ách tắc công việc tạm thời.",
                 "score_effects": {"confidentiality": 1, "integrity": 1, "availability": -1, "hygiene": 2}, "risk_delta": 8, "risk": "MEDIUM", "rank": "B",
                 "learning_explanation": "Chủ động kiểm tra danh bạ nội bộ thay vì phụ thuộc hoàn toàn vào phê duyệt của cấp quản lý."},
                {"id": "impersonation-01-shortcut", "title": "Đọc OTP để xác nhận nhanh danh tính",
                 "consequences": "Kẻ mạo danh chiếm quyền tài khoản và trích xuất danh sách khách hàng doanh nghiệp ra bên ngoài!",
                 "score_effects": {"confidentiality": -14, "integrity": -9, "availability": -4, "hygiene": -15}, "risk_delta": 25, "risk": "HIGH", "rank": "D",
                 "learning_explanation": "Nhân viên IT hoặc lãnh đạo thật sự không bao giờ yêu cầu nhân viên đọc mã OTP cá nhân!"}
            ],
            "wifi": [
                {"id": "wifi-01-review", "title": "Ngắt mạng lạ và kết nối qua VPN đã xác thực",
                 "consequences": "Lưu lượng truy cập được mã hóa toàn diện qua đường hầm an toàn, ngăn chặn 100% cuộc tấn công nghe lén (Sniffing).",
                 "score_effects": {"confidentiality": 3, "integrity": 2, "availability": 1, "hygiene": 3}, "risk_delta": 0, "risk": "LOW", "rank": "S",
                 "learning_explanation": "Wi-Fi công cộng luôn tiềm ẩn rủi ro Evil Twin. Luôn luôn bật VPN trước khi truy cập bất kỳ tài nguyên nội bộ nào!"},
                {"id": "wifi-01-verify", "title": "Dừng trao đổi dữ liệu rồi xác minh điểm truy cập với IT",
                 "consequences": "Tránh được rủi ro lộ lọt dữ liệu nhạy cảm nhưng công việc từ xa bị tạm dừng chờ xác thực kỹ thuật.",
                 "score_effects": {"confidentiality": 1, "integrity": 1, "availability": -2, "hygiene": 2}, "risk_delta": 6, "risk": "MEDIUM", "rank": "B",
                 "learning_explanation": "Dừng truyền dữ liệu là đúng đắn, nhưng cần có sẵn mạng 4G/5G dự phòng an toàn."},
                {"id": "wifi-01-shortcut", "title": "Tiếp tục dùng mạng mạnh nhất vì có trang đăng nhập",
                 "consequences": "Mật khẩu và session cookies bị kẻ tấn công trên điểm Wi-Fi Evil Twin bắt trọn dạng plaintext!",
                 "score_effects": {"confidentiality": -12, "integrity": -8, "availability": -5, "hygiene": -14}, "risk_delta": 24, "risk": "HIGH", "rank": "D",
                 "learning_explanation": "Portal đăng nhập Wi-Fi giả mạo rất dễ bị làm nhái. Không bao giờ tin tưởng tên mạng Wi-Fi chỉ vì nó trùng tên quán cafe hay công ty!"}
            ],
            "data-crisis": [
                {"id": "data-crisis-01-review", "title": "Cô lập máy qua công cụ quản trị và giữ nguyên bằng chứng",
                 "consequences": "Mã độc tống tiền bị chặn đứng lây lan qua mạng nội bộ, máy chủ dữ liệu chính được bảo toàn nguyên vẹn 100%.",
                 "score_effects": {"confidentiality": 3, "integrity": 3, "availability": 1, "hygiene": 3}, "risk_delta": 0, "risk": "LOW", "rank": "S",
                 "learning_explanation": "Phản ứng sự cố Ransomware: Cô lập máy trạm ngay lập tức (Disconnect Network) nhưng KHÔNG tắt nguồn để bảo toàn dữ liệu trên RAM phục vụ điều tra số (Forensics)."},
                {"id": "data-crisis-01-verify", "title": "Ngắt kết nối mạng có kiểm soát rồi báo đội ứng cứu",
                 "consequences": "Ngăn được lây nhiễm diện rộng nhưng một số thư mục tạm thời bị khóa do phản ứng chậm hơn vài phút.",
                 "score_effects": {"confidentiality": 1, "integrity": 0, "availability": -2, "hygiene": 1}, "risk_delta": 10, "risk": "MEDIUM", "rank": "B",
                 "learning_explanation": "Tốc độ là yếu tố sống còn khi xử lý mã độc mã hóa dữ liệu. Mỗi giây chậm trễ đều có thể dẫn đến mất mát dữ liệu."},
                {"id": "data-crisis-01-shortcut", "title": "Khởi động lại máy và xóa tệp đáng ngờ",
                 "consequences": "Thảm họa! Khởi động lại kích hoạt tiến trình mã hóa toàn bộ ổ đĩa và xóa sạch các bản sao lưu Shadow Copies!",
                 "score_effects": {"confidentiality": -15, "integrity": -15, "availability": -12, "hygiene": -16}, "risk_delta": 30, "risk": "HIGH", "rank": "D",
                 "learning_explanation": "Tuyệt đối không tự ý khởi động lại máy khi bị nhiễm mã độc vì có thể kích hoạt các payload mã hóa khởi động cùng hệ thống (Persistence)."}
            ]
        }

        actions = campaign_actions.get(self.campaign_id, campaign_actions["phishing"])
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
            "learning_explanation": action.get("learning_explanation", "")
        }

        # Advance quest to completion
        q = self.quest_mgr.active_quest
        if q:
            q.is_completed = True

        self.events.show_toast(f"NHIỆM VỤ HOÀN TẤT! XẾP HẠNG: HẠNG {self.mission_result['rank']}", duration=6.0, color=COLOR_GREEN)
        if self.on_mission_completed:
            try:
                self.on_mission_completed(self.mission_result)
            except Exception as e:
                import traceback
                traceback.print_exc()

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
                modal_y = (SCREEN_HEIGHT - 500) // 2
                for i in range(3):
                    btn_r = pygame.Rect(modal_x + 30, modal_y + 95 + i * 115, 780, 95)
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
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            btn_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 38, 130, 28)
            if btn_rect.collidepoint(mx, my) and self.on_return_menu:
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

        # Bottom Controls Hint Bar & Return Button
        hint_surf = self.font_small.render("[A/D] Di chuyển  ·  [Shift] Chạy nhanh  ·  [E] Tương tác  ·  [J] Nhiệm vụ  ·  [B] Bằng chứng", True, COLOR_MUTED)
        surface.blit(hint_surf, (20, SCREEN_HEIGHT - 30))
        btn_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 38, 130, 28)
        pygame.draw.rect(surface, (14, 27, 51), btn_rect, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn_rect, width=1, border_radius=4)
        esc_text = self.font_small.render("[ESC] VỀ MENU", True, COLOR_CYAN)
        surface.blit(esc_text, esc_text.get_rect(center=btn_rect.center))

        # 7. Modals / Dialogue Windows
        self.dialogue.draw(surface, self.font_title, self.font_body)
        self.quest_mgr.draw_journal_modal(surface, self.font_header, self.font_title, self.font_body, self.font_small)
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

            # Strip leading number prefix to avoid duplicate '[1] 1.'
            clean_title = title.split(". ", 1)[-1] if ". " in title else title
            surface.blit(self.font_title.render(f"[{i + 1}] {clean_title}", True, border_c), (card_rect.x + 16, card_rect.y + 12))

            desc_lines = wrap_text(desc, self.font_body, card_rect.w - 32)
            for di, d_line in enumerate(desc_lines[:2]):
                surface.blit(self.font_body.render(d_line, True, COLOR_WHITE), (card_rect.x + 16, card_rect.y + 42 + di * 22))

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

        # Big Rank Badge (Top-right)
        rank_rect = pygame.Rect(modal_x + modal_w - 150, modal_y + 20, 110, 85)
        pygame.draw.rect(surface, (16, 28, 48), rank_rect, border_radius=6)
        rank_color = COLOR_GREEN if res["rank"] == "S" else (COLOR_AMBER if res["rank"] in ("A", "B") else COLOR_RED)
        pygame.draw.rect(surface, rank_color, rank_rect, width=3, border_radius=6)
        r_txt = self.font_header.render(f"HẠNG {res['rank']}", True, rank_color)
        surface.blit(r_txt, (rank_rect.centerx - r_txt.get_width() // 2, rank_rect.y + 12))
        s_txt = self.font_body.render(f"{res['score']} ĐIỂM", True, COLOR_WHITE)
        surface.blit(s_txt, (rank_rect.centerx - s_txt.get_width() // 2, rank_rect.y + 50))

        # Title: Cleanly structured on 2 lines so it never collides with Rank Badge
        h_s1 = self.font_header.render("KẾT QUẢ ĐIỀU TRA CHIẾN DỊCH", True, COLOR_CYAN)
        surface.blit(h_s1, (modal_x + 30, modal_y + 20))

        mission_names = {
            "phishing": "CHIẾC EMAIL BÍ ẨN: MÃ OTP CUỐI CÙNG",
            "account": "TÀI KHOẢN BỊ ĐE DỌA: RÒ RỈ MẬT KHẨU",
            "impersonation": "KẺ GIẢ DANH: THAO TÚNG TÂM LÝ (PRETEXTING)",
            "wifi": "MẠNG WI-FI NGUY HIỂM: ĐIỂM TRUY CẬP GIẢ MẠO",
            "data-crisis": "KHỦNG HOẢNG DỮ LIỆU: ĐƯƠNG ĐẦU RANSOMWARE"
        }
        m_name = mission_names.get(self.campaign_id, "ỨNG CỨU SỰ CỐ AN NINH MẠNG")
        h_s2 = self.font_title.render(f"▶ {m_name}", True, COLOR_AMBER)
        surface.blit(h_s2, (modal_x + 30, modal_y + 52))

        # Action Chosen
        act_y = modal_y + 88
        surface.blit(self.font_title.render("HÀNH ĐỘNG ĐÃ CHỌN:", True, COLOR_AMBER), (modal_x + 30, act_y))
        surface.blit(self.font_body.render(f"▶ {res['action']['title']}", True, COLOR_WHITE), (modal_x + 30, act_y + 24))

        # Consequences (Safely wrapped)
        conseq_y = act_y + 56
        surface.blit(self.font_title.render("HẬU QUẢ VẬN HÀNH THỰC TẾ:", True, COLOR_CYAN), (modal_x + 30, conseq_y))
        conseq_lines = wrap_text(res["action"]["consequences"], self.font_body, modal_w - 60)
        for li, l_text in enumerate(conseq_lines[:2]):
            surface.blit(self.font_body.render(l_text, True, COLOR_WHITE), (modal_x + 30, conseq_y + 24 + li * 20))

        # CIA Triad Breakdown
        cia_y = conseq_y + 74
        surface.blit(self.font_title.render("ĐÁNH GIÁ CHỈ SỐ AN TOÀN THÔNG TIN (CIA TRIAD):", True, COLOR_AMBER), (modal_x + 30, cia_y))

        metrics = [
            ("Bảo mật (C):", res["scores"]["confidentiality"], "30%"),
            ("Toàn vẹn (I):", res["scores"]["integrity"], "25%"),
            ("Khả dụng (A):", res["scores"]["availability"], "20%"),
            ("Vệ sinh an ninh (H):", res["scores"]["hygiene"], "25%")
        ]

        for idx, (label, val, weight) in enumerate(metrics):
            bx = modal_x + 30 + idx * 200
            by = cia_y + 28
            b_rect = pygame.Rect(bx, by, 185, 62)
            pygame.draw.rect(surface, (16, 26, 44), b_rect, border_radius=4)
            pygame.draw.rect(surface, (28, 48, 78), b_rect, width=1, border_radius=4)

            surface.blit(self.font_small.render(f"{label} ({weight})", True, COLOR_CYAN), (bx + 10, by + 8))
            c_val = COLOR_GREEN if val >= 70 else (COLOR_AMBER if val >= 55 else COLOR_RED)
            surface.blit(self.font_title.render(f"{val} / 100", True, c_val), (bx + 10, by + 30))

        # Learning Explanation (Safely wrapped to modal width, guaranteed 0 overflow)
        lexp_y = cia_y + 100
        surface.blit(self.font_title.render("BÀI HỌC KINH NGHIỆM:", True, COLOR_GREEN), (modal_x + 30, lexp_y))
        lexp_lines = wrap_text(res["learning_explanation"], self.font_body, modal_w - 60)
        for li, l_text in enumerate(lexp_lines[:3]):
            surface.blit(self.font_body.render(l_text, True, COLOR_WHITE), (modal_x + 30, lexp_y + 26 + li * 20))

        # Continue Button
        btn = pygame.Rect(modal_x + modal_w // 2 - 160, modal_y + modal_h - 52, 320, 38)
        pygame.draw.rect(surface, (20, 50, 75), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN, btn, width=2, border_radius=4)
        lbl = self.font_title.render("TIẾP TỤC [ENTER]", True, COLOR_WHITE)
        surface.blit(lbl, (btn.centerx - lbl.get_width() // 2, btn.y + 8))
