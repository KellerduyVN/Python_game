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
from game.rpg.minigames.iam_session_manager import IamSessionManager
from game.rpg.minigames.pbx_inspector import PbxVoipInspector
from game.rpg.minigames.url_scanner import UrlScanner
from game.rpg.minigames.packet_analyzer import PacketAnalyzer
from game.rpg.minigames.sandbox import MalwareSandbox
from game.rpg.text_util import wrap_text
from game.rules import composite_score, security_rank


class RPGScene:
    def __init__(self, api_client=None, campaign_id: str = "phishing", on_return_menu=None, on_mission_completed=None):
        self.api = api_client
        raw_cid = str(campaign_id or "phishing").lower().strip().replace("_", "-")
        if any(k in raw_cid for k in ("wifi", "cd-04", "cd04", "wireless", "rogue", "ap")):
            self.campaign_id = "wifi"
        elif any(k in raw_cid for k in ("account", "cd-02", "cd02", "iam", "fatigue", "mfa")):
            self.campaign_id = "account"
        elif any(k in raw_cid for k in ("impersonation", "cd-03", "cd03", "vishing", "pbx", "pretexting")):
            self.campaign_id = "impersonation"
        elif any(k in raw_cid for k in ("data-crisis", "data_crisis", "cd-05", "cd05", "ransomware", "crisis")):
            self.campaign_id = "data-crisis"
        else:
            self.campaign_id = "phishing"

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

        # Mini-games for CD-01 to CD-05
        self.email_inspector = EmailHeaderInspector(on_evidence_found=self._on_evidence_extracted)
        self.iam_session_manager = IamSessionManager(on_evidence_found=self._on_evidence_extracted)
        self.pbx_inspector = PbxVoipInspector(on_evidence_found=self._on_evidence_extracted)
        self.url_scanner = self.iam_session_manager  # Synchronized with IAM session manager for CD-02
        self.packet_analyzer = PacketAnalyzer(on_evidence_found=self._on_evidence_extracted)
        self.malware_sandbox = MalwareSandbox(on_evidence_found=self._on_evidence_extracted)

        # Decision & Result State
        self.decision_mode: bool = False
        self.decision_order: list[int] = [0, 1, 2]
        self.mission_completed: bool = False
        self.mission_result: dict | None = None
        self.session_id: str = str(uuid.uuid4())
        self.selected_decision_idx: int = 0

        # Mobile / Touchscreen Virtual Controls
        self.btn_touch_left = pygame.Rect(30, 535, 75, 75)
        self.btn_touch_right = pygame.Rect(115, 535, 75, 75)
        self.btn_touch_run = pygame.Rect(200, 550, 75, 45)
        self.btn_touch_interact = pygame.Rect(SCREEN_WIDTH - 215, 535, 185, 75)
        self.touch_left: bool = False
        self.touch_right: bool = False
        self.touch_run: bool = False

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
        self.world.switch_room("office")
        self.world.setup_campaign_props("phishing")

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
        self.world.switch_room("office")
        self.player.x = 100
        self.world.setup_campaign_props("account")

        linh = NPC("linh", "Linh — Trưởng nhóm SOC", "Người hướng dẫn", x=240, facing_right=True)
        linh.has_quest = True
        minh = NPC("minh", "Minh — Kế toán nội bộ", "Nạn nhân Rò rỉ", x=750, facing_right=False)
        minh.state = STATE_WORKING
        self.npc_mgr.add_npc(linh)
        self.npc_mgr.add_npc(minh)

        quest = Quest(
            quest_id="cd02_main",
            title="TÀI KHOẢN BỊ ĐE DỌA: RÒ RỈ MẬT KHẨU",
            category="ACCOUNT SECURITY & CREDENTIALS",
            description="Điều tra thông tin đăng nhập bị rò rỉ trên diễn đàn ngầm và kích hoạt xác thực đa yếu tố MFA.",
            objectives=[
                QuestObjective("obj_1", "Nhận cảnh báo từ Linh về việc phát hiện tài khoản bị rò rỉ trên Dark Web.", target_npc="linh"),
                QuestObjective("obj_2", "Đến gặp Minh để ngăn chặn chiêu trò tấn công làm kiệt sức (MFA Fatigue).", target_npc="minh"),
                QuestObjective("obj_3", "Kiểm tra máy trạm tại Bàn SOC Terminal để soi URL đăng nhập giả mạo.", target_prop="soc_terminal"),
                QuestObjective("obj_4", "Thu thập đủ bằng chứng số và nhấn [D] đưa ra quyết định thu hồi phiên truy cập.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

    def _setup_cd03_mission(self):
        self.world.switch_room("corridor")
        self.player.x = 100
        self.world.setup_campaign_props("impersonation")

        trang = NPC("trang", "Trang — Quản lý Vận hành", "Người tiếp nhận cuộc gọi", x=450, facing_right=True)
        trang.has_quest = True
        self.npc_mgr.add_npc(trang)

        quest = Quest(
            quest_id="cd03_main",
            title="KẺ GIẢ DANH: THAO TÚNG TÂM LÝ (PRETEXTING)",
            category="SOCIAL ENGINEERING DEFENSE",
            description="Phát hiện và ngăn chặn cuộc tấn công mạo danh ban điều hành đòi cấp quyền truy cập và chuyển tiền khẩn.",
            objectives=[
                QuestObjective("obj_1", "Gặp Quản lý Trang để xác minh cuộc gọi yêu cầu chuyển tiền/cấp mã OTP khẩn.", target_npc="trang"),
                QuestObjective("obj_2", "Kiểm tra Nhật ký Tổng đài NexaPhone tại Bàn Lễ tân để trích xuất số máy gọi đến.", target_prop="reception_desk"),
                QuestObjective("obj_3", "Tra cứu Lịch trình Ban Điều Hành tại Trạm Xác minh để đối chiếu chuyến bay của lãnh đạo.", target_prop="exec_schedule_terminal"),
                QuestObjective("obj_4", "Thu thập đủ bằng chứng và nhấn [D] đưa ra quyết định bảo vệ dữ liệu, chặn số kẻ mạo danh.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

    def _setup_cd04_mission(self):
        self.world.switch_room("corridor")
        self.player.x = 100
        self.world.setup_campaign_props("wifi")

        huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Hỗ trợ Mạng Không dây", x=400, facing_right=True)
        huy.has_quest = True
        self.npc_mgr.add_npc(huy)

        quest = Quest(
            quest_id="cd04_main",
            title="MẠNG WI-FI NGUY HIỂM: ĐIỂM TRUY CẬP GIẢ MẠO",
            category="NETWORK SECURITY & MITM",
            description="Phát hiện điểm phát sóng Wi-Fi Evil Twin bắt trộm mật khẩu không mã hóa tại sảnh tiếp khách.",
            objectives=[
                QuestObjective("obj_1", "Gặp Huy tại Sảnh hành lang để phân tích lưu lượng Wi-Fi.", target_npc="huy"),
                QuestObjective("obj_2", "Kiểm tra Trạm Quét AP để đối chiếu địa chỉ BSSID của các điểm phát sóng NexaTech_Guest.", target_prop="ap_scanner_terminal"),
                QuestObjective("obj_3", "Sử dụng Packet Analyzer tại Bàn Lễ tân để bắt gói tin HTTP không mã hóa.", target_prop="reception_desk"),
                QuestObjective("obj_4", "Thu thập đủ bằng chứng và nhấn [D] để ngắt kết nối mạng lạ, kích hoạt VPN an toàn.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)

    def _setup_cd05_mission(self):
        self.world.switch_room("server_room")
        self.player.x = 100
        self.world.setup_campaign_props("data-crisis")

        huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Ứng phó Mã độc", x=820, facing_right=False)
        huy.has_quest = True
        self.npc_mgr.add_npc(huy)

        quest = Quest(
            quest_id="cd05_main",
            title="KHỦNG HOẢNG DỮ LIỆU: ĐƯƠNG ĐẦU RANSOMWARE",
            category="INCIDENT RESPONSE & ISOLATION",
            description="Ngăn chặn mã độc tống tiền mã hóa hệ thống tệp và cô lập máy chủ an toàn.",
            objectives=[
                QuestObjective("obj_1", "Chạy vào Phòng Máy chủ gặp Huy xử lý tình huống ransomware đang lây lan.", target_npc="huy"),
                QuestObjective("obj_2", "Mở Malware Sandbox tại Tủ máy chủ để phân tích và cô lập tệp .pdf.exe độc hại.", target_prop="rack_1"),
                QuestObjective("obj_3", "Thu thập bằng chứng số và nhấn [D] ra quyết định cô lập mạng máy chủ an toàn.")
            ]
        )
        self.quest_mgr.add_quest(quest)
        self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
        self.camera.snap_to(self.player.x)
        self.events.subscribe("ALARM", self._on_alarm_event)

    def _on_evidence_extracted(self, clue_dict: dict):
        ev_id = clue_dict.get("id") or clue_dict.get("evidence_id") or "clue_item"
        ev_title = clue_dict.get("display_label") or clue_dict.get("title") or "Bằng chứng điều tra"
        item = EvidenceItem(
            evidence_id=ev_id,
            title=ev_title,
            category=clue_dict.get("category", clue_dict.get("app", "SOC Forensics")),
            detail=clue_dict.get("detail", ""),
            signal=clue_dict.get("signal", "CRITICAL"),
            source_app=clue_dict.get("source_app", clue_dict.get("app", "SOC Forensics"))
        )
        added = self.evidence_board.add_evidence(item)
        if added:
            self.events.show_toast(f"ĐÃ THU THẬP: {item.title}", duration=3.5, color=COLOR_GREEN)

        # Check evidence progression
        if self.evidence_board.collected_count >= 2:
            q = self.quest_mgr.active_quest
            if q and q.active_objective and not q.active_objective.target_npc and not q.active_objective.target_prop:
                self.quest_mgr.advance_objective()

            if self.campaign_id == "phishing":
                if q and q.current_objective_idx == 3:
                    self.quest_mgr.advance_objective()
                self.events.trigger("ALARM", {"source": "unauthorized_login"})
            elif self.campaign_id == "account":
                if q and q.active_objective and not q.active_objective.target_npc and not q.active_objective.target_prop:
                    self.quest_mgr.advance_objective()
                self.events.show_toast("ĐÃ ĐỦ BẰNG CHỨNG! Nhấn [D] để mở Bảng Quyết Định thu hồi phiên!", duration=5.0, color=COLOR_CYAN)
            elif self.campaign_id == "wifi":
                self.events.show_toast("ĐÃ BẮT TRỌN GÓI TIN! Nhấn [D] để ngắt kết nối mạng lạ và bật VPN!", duration=5.0, color=COLOR_GREEN)
            elif self.campaign_id == "data-crisis":
                self.events.trigger("ALARM", {"source": "ransomware_propagation"})
                self.events.show_toast("🚨 BÁO ĐỘNG ĐỎ: Mã độc đang lây lan! Nhấn [D] để cô lập máy chủ ngay!", duration=5.0, color=COLOR_RED)
            elif self.campaign_id == "impersonation":
                self.events.show_toast("ĐÃ XÁC MINH DANH TÍNH! Nhấn [D] để đưa ra quyết định!", duration=5.0, color=COLOR_CYAN)

    def _on_alarm_event(self, data: dict):
        self.world.trigger_alarm(True)
        self.camera.trigger_shake(duration=1.4, magnitude=12.0)
        self.threat.start_escalation(rate=2.5)

        # Minh panics in CD-01 or CD-02!
        minh = self.npc_mgr.get_npc("minh")
        if minh:
            minh.state = STATE_PANICKING
            minh.has_alert = True

        src = data.get("source", "unauthorized_login")
        if src == "ransomware_propagation":
            self.events.show_toast("🚨 BÁO ĐỘNG ĐỎ: Ransomware đang mã hóa dữ liệu máy chủ!", duration=5.0, color=COLOR_RED)
        else:
            self.events.show_toast("🚨 BÁO ĐỘNG ĐỎ: Phát hiện đăng nhập trái phép vào tài khoản của Minh!", duration=5.0, color=COLOR_RED)

    def handle_npc_interaction(self, npc: NPC):
        q = self.quest_mgr.active_quest

        # 1. LINH
        if npc.npc_id == "linh":
            if self.campaign_id == "account":
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Linh — Trưởng nhóm SOC",
                        speaker_id="linh",
                        text="Chào bạn! SOC vừa nhận thông tin có danh sách tài khoản NexaTech bị rao bán trên diễn đàn ngầm (Dark Web). Minh cũng đang nhận được nhiều thông báo MFA bất thường!",
                        choices=[
                            DialogueChoice(text="Tôi sẽ qua cảnh báo Minh và kiểm tra SOC Terminal ngay.", next_node_id="advice")
                        ]
                    ),
                    DialogueNode(
                        node_id="advice",
                        speaker_name="Linh — Trưởng nhóm SOC",
                        speaker_id="linh",
                        text="Hãy dặn Minh tuyệt đối không phê duyệt thông báo MFA lạ (đòn MFA Fatigue), sau đó kiểm tra Bàn SOC Terminal để soi URL đăng nhập!",
                        choices=[
                            DialogueChoice(text="Rõ, tôi đi ngay!", next_node_id=None)
                        ]
                    )
                ]
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_linh_talked_cd02)

            elif self.campaign_id == "impersonation":
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Linh — Trưởng nhóm SOC",
                        speaker_id="linh",
                        text="Trang vừa báo có cuộc gọi khẩn cấp tự xưng là Phó Tổng Giám Đốc à? Tôi vừa kiểm tra lịch trình chính thức: Phó TGĐ hiện đang trên chuyến bay quốc tế và không hề thực hiện cuộc gọi nào!",
                        choices=[
                            DialogueChoice(text="Vậy chắc chắn đây là cuộc tấn công Pretexting mạo danh lãnh đạo!", next_node_id="confirm")
                        ]
                    ),
                    DialogueNode(
                        node_id="confirm",
                        speaker_name="Linh — Trưởng nhóm SOC",
                        speaker_id="linh",
                        text="Chính xác! Tôi đã ghi nhận lịch trình đối chiếu chéo vào hồ sơ bằng chứng. Hãy mở Bảng Điều Tra hoặc nhấn [D] để ra quyết định từ chối và chặn số ngay!",
                        choices=[
                            DialogueChoice(text="Ra Quyết Định Ngay [D].", next_node_id=None)
                        ]
                    )
                ]
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_linh_talked_cd03)

            else: # CD-01 Phishing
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
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_linh_talked_cd01)

        # 2. MINH
        elif npc.npc_id == "minh":
            if self.campaign_id == "account":
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Minh — Kế toán nội bộ",
                        speaker_id="minh",
                        text="Bạn ơi cứu tôi! Điện thoại của tôi cứ 2 phút lại rung lên yêu cầu chấp thuận đăng nhập MFA! Tôi đang định bấm Đồng ý cho nó đỡ rung đây...",
                        choices=[
                            DialogueChoice(text="Tuyệt đối KHÔNG được bấm! Kẻ tấn công đang dùng chiêu MFA Fatigue để ép bạn đồng ý!", next_node_id="warn")
                        ]
                    ),
                    DialogueNode(
                        node_id="warn",
                        speaker_name="Minh — Kế toán nội bộ",
                        speaker_id="minh",
                        text="Nguy hiểm vậy sao?! Tôi vừa nhận được thông báo IP đăng nhập từ một cổng SSO lạ. Bạn kiểm tra giúp tôi tại Bàn SOC Terminal với!",
                        choices=[
                            DialogueChoice(text="Để tôi ra Bàn SOC Terminal phân tích ngay.", next_node_id=None)
                        ]
                    )
                ]
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_minh_talked_cd02)

            else: # CD-01 Phishing
                if npc.state == STATE_PANICKING:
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
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_minh_talked_cd01)

        # 3. TRANG (CD-03)
        elif npc.npc_id == "trang":
            nodes = [
                DialogueNode(
                    node_id="start",
                    speaker_name="Trang — Quản lý Vận hành",
                    speaker_id="trang",
                    text="Chào bạn! Vừa có cuộc gọi khẩn cấp tự xưng là Phó Tổng Giám Đốc giục tôi đọc mã OTP và chuyển gấp 500 triệu cho đối tác! Họ đe dọa sẽ đình chỉ công tác nếu tôi chậm trễ!",
                    choices=[
                        DialogueChoice(text="Chị giữ bình tĩnh! Đây là thủ đoạn Pretexting thao túng tâm lý. Để tôi xác minh độc lập ngay!", next_node_id="save")
                    ]
                ),
                DialogueNode(
                    node_id="save",
                    speaker_name="Trang — Quản lý Vận hành",
                    speaker_id="trang",
                    text="Tôi đã ghi lại cuộc gọi. Bạn hãy kiểm tra nhật ký tổng đài tại Bàn Lễ tân và đối chiếu lịch trình tại Màn hình Xác minh nhé!",
                    choices=[
                        DialogueChoice(text="Tôi đi đối chiếu chéo ngay.", next_node_id=None)
                    ]
                )
            ]
            self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_trang_talked_cd03)

        # 4. HUY
        elif npc.npc_id == "huy":
            if self.campaign_id == "wifi":
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Huy — Kỹ thuật viên IT",
                        speaker_id="huy",
                        text="Chào bạn! Tôi phát hiện tại sảnh tiếp khách có 2 mạng Wi-Fi cùng phát tên 'NexaTech_Guest'. Một mạng có tín hiệu mạnh bất thường nhưng không hề có mã hóa WPA3!",
                        choices=[
                            DialogueChoice(text="Có khả năng kẻ xấu dựng điểm phát sóng giả mạo (Evil Twin) để bắt lén mật khẩu!", next_node_id="sniff")
                        ]
                    ),
                    DialogueNode(
                        node_id="sniff",
                        speaker_name="Huy — Kỹ thuật viên IT",
                        speaker_id="huy",
                        text="Chính xác! Bạn hãy lại Bàn Lễ tân bật Packet Analyzer lên để bắt các gói tin HTTP không mã hóa xem kẻ tấn công đang làm gì!",
                        choices=[
                            DialogueChoice(text="Tôi sang Bàn Lễ tân kiểm tra ngay.", next_node_id=None)
                        ]
                    )
                ]
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_huy_talked_cd04)

            elif self.campaign_id == "data-crisis":
                nodes = [
                    DialogueNode(
                        node_id="start",
                        speaker_name="Huy — Kỹ thuật viên IT",
                        speaker_id="huy",
                        text="Báo động khẩn! Vừa có máy trạm tải về tệp hóa đơn độc hại và xuất hiện các tệp bị mã hóa thành đuôi '.locked'! Mã độc Ransomware đang cố gắng lây lan sang ổ mạng chung!",
                        choices=[
                            DialogueChoice(text="Bình tĩnh, không tắt máy! Để tôi kiểm tra Tủ Máy chủ Chính và mở Sandbox cách ly!", next_node_id="sandbox")
                        ]
                    ),
                    DialogueNode(
                        node_id="sandbox",
                        speaker_name="Huy — Kỹ thuật viên IT",
                        speaker_id="huy",
                        text="Nhanh lên bạn! Bạn hãy nhấn [E] vào Tủ Rack 1 để mở Malware Sandbox phân tích tệp và cô lập ngay trước khi nó mã hóa toàn bộ máy chủ!",
                        choices=[
                            DialogueChoice(text="Tiến hành cô lập tệp tại Tủ Máy chủ.", next_node_id=None)
                        ]
                    )
                ]
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_huy_talked_cd05)

            else: # CD-01 Phishing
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
                self.dialogue.start_dialogue(nodes, "start", on_finish=self._on_huy_talked_cd01)

    # Finish callbacks
    def _on_linh_talked_cd01(self):
        q = self.quest_mgr.active_quest
        if q and q.current_objective_idx == 0:
            self.quest_mgr.advance_objective()
            linh = self.npc_mgr.get_npc("linh")
            if linh:
                linh.has_quest = False
            minh = self.npc_mgr.get_npc("minh")
            if minh:
                minh.has_quest = True

    def _on_minh_talked_cd01(self):
        q = self.quest_mgr.active_quest
        if q and q.current_objective_idx == 1:
            self.quest_mgr.advance_objective()
            minh = self.npc_mgr.get_npc("minh")
            if minh:
                minh.has_quest = False

    def _on_huy_talked_cd01(self):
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

        self.open_decision_mode()

    def _on_linh_talked_cd02(self):
        q = self.quest_mgr.active_quest
        if q and q.active_objective and (q.active_objective.target_npc == "linh" or q.current_objective_idx == 0):
            self.quest_mgr.advance_objective()
            linh = self.npc_mgr.get_npc("linh")
            if linh:
                linh.has_quest = False
            minh = self.npc_mgr.get_npc("minh")
            if minh:
                minh.has_quest = True

    def _on_minh_talked_cd02(self):
        mfa_ev = EvidenceItem(
            evidence_id="account-01-mfa-fatigue",
            title="Nhật ký Spam Yêu cầu Xác thực MFA (MFA Fatigue)",
            category="AUTH LOG",
            detail="Hệ thống xác thực ghi nhận hơn 25 yêu cầu push notification MFA gửi liên tiếp tới máy nạn nhân trong 10 phút.",
            signal="CRITICAL",
            source_app="SSO Identity Portal"
        )
        self.evidence_board.add_evidence(mfa_ev)
        self.events.show_toast("ĐÃ NHẬN: Bằng chứng tấn công MFA Fatigue từ Minh", duration=3.0, color=COLOR_CYAN)

        q = self.quest_mgr.active_quest
        if q and q.active_objective and (q.active_objective.target_npc == "minh" or q.current_objective_idx == 1):
            self.quest_mgr.advance_objective()
            minh = self.npc_mgr.get_npc("minh")
            if minh:
                minh.has_quest = False

    def _on_trang_talked_cd03(self):
        call_ev = EvidenceItem(
            evidence_id="impersonation_vishing_log",
            title="Bản ghi Cuộc gọi Mạo danh Lãnh đạo (Pretexting)",
            category="CALL LOG",
            detail="Số máy ngoài giả mạo Caller ID gọi vào bộ phận vận hành tạo áp lực chuyển 500 triệu đồng và đòi mã OTP khẩn.",
            signal="CRITICAL",
            source_app="NexaPhone Voice"
        )
        self.evidence_board.add_evidence(call_ev)
        self.events.show_toast("ĐÃ NHẬN: Bản ghi cuộc gọi đáng ngờ từ Trang", duration=3.0, color=COLOR_CYAN)

        q = self.quest_mgr.active_quest
        if q and q.active_objective and (q.active_objective.target_npc == "trang" or q.current_objective_idx == 0):
            self.quest_mgr.advance_objective()
            trang = self.npc_mgr.get_npc("trang")
            if trang:
                trang.has_quest = False

    def _on_linh_talked_cd03(self):
        sched_ev = EvidenceItem(
            evidence_id="impersonation_schedule_proof",
            title="Lịch trình Đối chiếu Chéo của Ban Điều Hành",
            category="CROSS VERIFY",
            detail="Xác minh chính thức qua trợ lý và lịch bay: Phó TGĐ hiện đang trên chuyến bay quốc tế, hoàn toàn không gọi điện.",
            signal="CRITICAL",
            source_app="Executive Calendar"
        )
        self.evidence_board.add_evidence(sched_ev)
        self.events.show_toast("ĐÃ NHẬN: Bằng chứng đối chiếu chéo lịch trình từ Linh", duration=3.0, color=COLOR_GREEN)

        q = self.quest_mgr.active_quest
        if q and q.current_objective_idx == 1:
            self.quest_mgr.advance_objective()

        self.open_decision_mode()

    def _on_huy_talked_cd04(self):
        ap_ev = EvidenceItem(
            evidence_id="wifi-01-rogue-ap-log",
            title="Nhật ký BSSID Giả mạo tại Sảnh Hành lang",
            category="WI-FI AUDIT",
            detail="Bộ lọc AP nội bộ phát hiện địa chỉ MAC lạ phát sóng SSID 'NexaTech_Guest' với cường độ -32dBm bất thường.",
            signal="CRITICAL",
            source_app="Wireless Controller"
        )
        self.evidence_board.add_evidence(ap_ev)
        self.events.show_toast("ĐÃ NHẬN: Nhật ký phát hiện AP lạ từ Huy", duration=3.0, color=COLOR_CYAN)

        q = self.quest_mgr.active_quest
        if q and q.active_objective and (q.active_objective.target_npc == "huy" or q.current_objective_idx == 0):
            self.quest_mgr.advance_objective()
            huy = self.npc_mgr.get_npc("huy")
            if huy:
                huy.has_quest = False

    def _on_huy_talked_cd05(self):
        alert_ev = EvidenceItem(
            evidence_id="data-crisis-ransomware-alert",
            title="Cảnh báo Mã hóa Tệp tin Tốc độ Cao",
            category="EDR ALERT",
            detail="EDR ghi nhận tiến trình mã hóa hàng loạt tệp .xlsx và đổi tên thành .locked trên ổ chia sẻ kế toán.",
            signal="CRITICAL",
            source_app="SOC EDR Agent"
        )
        self.evidence_board.add_evidence(alert_ev)
        self.events.show_toast("ĐÃ NHẬN: Cảnh báo EDR từ Huy", duration=3.0, color=COLOR_RED)

        q = self.quest_mgr.active_quest
        if q and q.active_objective and (q.active_objective.target_npc == "huy" or q.current_objective_idx == 0):
            self.quest_mgr.advance_objective()
            huy = self.npc_mgr.get_npc("huy")
            if huy:
                huy.has_quest = False

    def handle_prop_interaction(self, prop: InteractiveProp):
        q = self.quest_mgr.active_quest

        if prop.prop_id == "desk_minh":
            if self.campaign_id == "phishing":
                self.email_inspector.open()
                if q and q.active_objective and q.active_objective.target_prop == "desk_minh":
                    self.quest_mgr.advance_objective()
            elif self.campaign_id == "account":
                self.iam_session_manager.open()
                self.events.show_toast("Máy trạm của Minh: Đang nhận dồn dập thông báo MFA! Mở IAM Session Manager để kiểm tra.", duration=4.0, color=COLOR_AMBER)
                if q and q.active_objective and q.active_objective.target_prop == "desk_minh":
                    self.quest_mgr.advance_objective()

        elif prop.prop_id == "soc_terminal":
            if self.campaign_id == "account":
                self.iam_session_manager.open()
            elif self.campaign_id == "data-crisis":
                self.malware_sandbox.tab = "network"
                self.malware_sandbox.open()
            else:
                self.url_scanner.open()
            if q and q.active_objective and q.active_objective.target_prop == "soc_terminal":
                self.quest_mgr.advance_objective()

        elif prop.prop_id == "reception_desk":
            if self.campaign_id == "impersonation":
                self.pbx_inspector.tab = "sip_trace"
                self.pbx_inspector.open()
                call_ev = EvidenceItem(
                    evidence_id="impersonation_caller_id_spoof",
                    title="Nhật ký Tổng đài NexaPhone (Caller ID Giả mạo)",
                    category="PBX LOG",
                    detail="Hệ thống tổng đài ghi nhận cuộc gọi đến từ dịch vụ VoIP ảo nước ngoài, mạo danh đầu số nội bộ của Ban Điều Hành.",
                    signal="CRITICAL",
                    source_app="NexaPhone PBX"
                )
                self.evidence_board.add_evidence(call_ev)
                self.events.show_toast("ĐÃ MỞ TỔNG ĐÀI PBX: Kiểm tra định tuyến cuộc gọi giả mạo", duration=3.5, color=COLOR_CYAN)
                if q and q.active_objective and q.active_objective.target_prop == "reception_desk":
                    self.quest_mgr.advance_objective()
                if self.evidence_board.collected_count >= 2:
                    self.events.show_toast("ĐÃ XÁC MINH DANH TÍNH! Nhấn [D] để mở Bảng Quyết Định!", duration=5.0, color=COLOR_GREEN)
            else:
                self.packet_analyzer.tab = "packets"
                self.packet_analyzer.open()
                if q and q.active_objective and q.active_objective.target_prop == "reception_desk":
                    self.quest_mgr.advance_objective()

        elif prop.prop_id == "exec_schedule_terminal":
            if self.campaign_id == "impersonation":
                self.pbx_inspector.tab = "schedule"
                self.pbx_inspector.open()
            sched_ev = EvidenceItem(
                evidence_id="impersonation_schedule_proof",
                title="Lịch trình Đối chiếu Chéo của Ban Điều Hành",
                category="CROSS VERIFY",
                detail="Xác minh chính thức qua trợ lý và lịch bay: Phó TGĐ hiện đang trên chuyến bay quốc tế, hoàn toàn không gọi điện thoại.",
                signal="CRITICAL",
                source_app="Executive Calendar"
            )
            self.evidence_board.add_evidence(sched_ev)
            self.events.show_toast("ĐÃ XÁC MINH: Phó TGĐ đang trên chuyến bay quốc tế VN384!", duration=3.5, color=COLOR_GREEN)
            if q and q.active_objective and q.active_objective.target_prop == "exec_schedule_terminal":
                self.quest_mgr.advance_objective()
            if self.evidence_board.collected_count >= 2:
                self.open_decision_mode()
                self.events.show_toast("ĐÃ ĐỦ BẰNG CHỨNG XÁC MINH! Nhấn [D] để ra quyết định!", duration=5.0, color=COLOR_GREEN)

        elif prop.prop_id == "ap_scanner_terminal":
            self.packet_analyzer.tab = "spectrum"
            self.packet_analyzer.open()
            ap_ev = EvidenceItem(
                evidence_id="packet_rogue_bssid",
                title="Điểm phát BSSID Giả mạo (Evil Twin AP)",
                category="WI-FI AUDIT",
                detail="BSSID 00:14:22:01:23:45 phát tên 'NexaTech_Guest' với tín hiệu -32dBm bất thường, không thuộc danh sách hạ tầng AP hợp lệ của SOC.",
                signal="CRITICAL",
                source_app="Wireless Controller"
            )
            self.evidence_board.add_evidence(ap_ev)
            self.events.show_toast("ĐÃ PHÁT HIỆN: BSSID 00:14:22:01:23:45 giả mạo mạng NexaTech_Guest!", duration=3.5, color=COLOR_CYAN)
            if q and q.active_objective and q.active_objective.target_prop == "ap_scanner_terminal":
                self.quest_mgr.advance_objective()
            if self.evidence_board.collected_count >= 2:
                self.events.show_toast("ĐÃ BẮT TRỌN GÓI TIN! Nhấn [D] để ngắt kết nối mạng lạ và bật VPN!", duration=5.0, color=COLOR_GREEN)

        elif prop.prop_id in ("rack_1", "rack_2"):
            if prop.prop_id == "rack_2":
                self.malware_sandbox.tab = "backup"
            else:
                self.malware_sandbox.tab = "sandbox"
            self.malware_sandbox.open()
            if q and q.active_objective and q.active_objective.target_prop in ("rack_1", "rack_2"):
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

        elif prop.prop_id in ("door_to_office", "door_to_office_2"):
            # Switch back to office
            if self.world.switch_room("office"):
                self.player.x = 1950 if prop.prop_id == "door_to_office" else 150
                self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
                self.camera.snap_to(self.player.x)

        elif prop.prop_id == "door_to_corridor":
            # Switch room to Corridor
            if self.world.switch_room("corridor"):
                self.player.x = 1550
                self.camera.set_bounds(self.world.current_room.width, SCREEN_HEIGHT)
                self.camera.snap_to(self.player.x)
                if not self.npc_mgr.get_npc("huy"):
                    huy = NPC("huy", "Huy — Kỹ thuật viên IT", "Hỗ trợ Mạng", x=800, facing_right=False)
                    huy.has_quest = (self.campaign_id == "wifi")
                    self.npc_mgr.add_npc(huy)

    def open_decision_mode(self, shuffle: bool = True):
        self.decision_mode = True
        if shuffle:
            import random
            self.decision_order = [0, 1, 2]
            random.shuffle(self.decision_order)

    def get_current_minigame(self):
        """Retrieve current campaign's active forensic minigame tool."""
        cid = str(self.campaign_id).lower()
        if cid in ("phishing", "cd-01", "cd01"):
            return getattr(self, "email_inspector", None)
        elif cid in ("account", "cd-02", "cd02"):
            return getattr(self, "iam_session_manager", None)
        elif cid in ("impersonation", "cd-03", "cd03"):
            return getattr(self, "pbx_inspector", None)
        elif cid in ("wifi", "cd-04", "cd04", "wireless", "rogue_ap"):
            return getattr(self, "packet_analyzer", None)
        elif cid in ("data-crisis", "cd-05", "cd05", "ransomware"):
            return getattr(self, "malware_sandbox", None)
        return None

    def get_minigame_score(self) -> int:
        """Retrieve actual investigation performance score from campaign minigame."""
        mg = self.get_current_minigame()
        if mg and getattr(mg, "submitted", False):
            return int(getattr(mg, "score", 100))
        # If minigame was not submitted yet (e.g. headless tests or quick decision):
        ev_count = self.evidence_board.collected_count if hasattr(self, "evidence_board") else 2
        if ev_count >= 2:
            return 95
        elif ev_count == 1:
            return 80
        return 70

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

        # Multi-layer defensive alias mapping for campaign IDs
        campaign_actions["cd-01"] = campaign_actions["cd01"] = campaign_actions["CD-01"] = campaign_actions["phishing"]
        campaign_actions["cd-02"] = campaign_actions["cd02"] = campaign_actions["CD-02"] = campaign_actions["account"]
        campaign_actions["cd-03"] = campaign_actions["cd03"] = campaign_actions["CD-03"] = campaign_actions["impersonation"]
        campaign_actions["cd-04"] = campaign_actions["cd04"] = campaign_actions["CD-04"] = campaign_actions["wifi"]
        campaign_actions["cd-05"] = campaign_actions["cd05"] = campaign_actions["CD-05"] = campaign_actions["data-crisis"]

        actions = campaign_actions.get(self.campaign_id, campaign_actions["phishing"])
        action = actions[min(choice_idx, len(actions) - 1)]

        mg_score = self.get_minigame_score()
        target_rank = action.get("rank", "S")

        if target_rank == "S":
            # Optimal SOC standard response: Comprehensive protection reflecting investigation quality
            conf = int(min(100, round(0.40 * mg_score + 58)))
            integ = int(min(100, round(0.40 * mg_score + 56)))
            avail = int(min(100, round(0.35 * mg_score + 57)))
            hygiene = int(min(100, round(0.40 * mg_score + 57)))
            risk_val = max(0, int(15 - 0.1 * mg_score))
        elif target_rank == "B":
            # Cautious / delayed response: Security preserved but availability penalized due to manual delays
            conf = int(min(100, round(0.25 * mg_score + 52)))
            integ = int(min(100, round(0.25 * mg_score + 50)))
            avail = int(min(100, round(0.20 * mg_score + 45)))
            hygiene = int(min(100, round(0.25 * mg_score + 50)))
            risk_val = int(35 + action.get("risk_delta", 8))
        else:
            # Shortcut / critical mistake: Severe breach of security triad
            conf = int(max(10, round(0.15 * mg_score + 20)))
            integ = int(max(10, round(0.15 * mg_score + 22)))
            avail = int(max(15, round(0.15 * mg_score + 30)))
            hygiene = int(max(10, round(0.15 * mg_score + 15)))
            risk_val = int(75 + action.get("risk_delta", 20))

        self.threat.scores = {
            "confidentiality": conf,
            "integrity": integ,
            "availability": avail,
            "hygiene": hygiene
        }
        self.threat.threat_level = float(risk_val)
        final_score = composite_score(self.threat.scores)
        actual_rank = security_rank(final_score)

        self.mission_completed = True
        self.mission_result = {
            "action": action,
            "score": final_score,
            "rank": actual_rank,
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
        if self.iam_session_manager.is_open:
            return self.iam_session_manager.handle_event(event)
        if self.pbx_inspector.is_open:
            return self.pbx_inspector.handle_event(event)
        if self.url_scanner.is_open and not self.iam_session_manager.is_open:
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
                    slot = event.key - pygame.K_1
                    orig_idx = self.decision_order[slot] if slot < len(self.decision_order) else slot
                    self.make_decision(orig_idx)
                    return True
                elif event.key == pygame.K_ESCAPE:
                    self.decision_mode = False
                    return True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                modal_x = (SCREEN_WIDTH - 960) // 2
                modal_y = (SCREEN_HEIGHT - 560) // 2
                for slot in range(3):
                    btn_r = pygame.Rect(modal_x + 30, modal_y + 82 + slot * 130, 900, 115)
                    if btn_r.collidepoint(mx, my):
                        orig_idx = self.decision_order[slot] if slot < len(self.decision_order) else slot
                        self.make_decision(orig_idx)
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
                self.quest_mgr.is_journal_open = not self.quest_mgr.is_journal_open
                if self.quest_mgr.is_journal_open:
                    self.quest_mgr.scroll_y = 0.0
                return True
            elif event.key == pygame.K_b:
                self.evidence_board.is_board_open = not self.evidence_board.is_board_open
                return True
            elif event.key == pygame.K_d and self.evidence_board.collected_count >= 2:
                self.open_decision_mode()
                return True
            elif event.key == pygame.K_ESCAPE and self.on_return_menu:
                self.on_return_menu()
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            # Touch Controls: Movement D-Pad
            if hasattr(self, "btn_touch_left") and self.btn_touch_left.collidepoint(mx, my):
                self.touch_left = True
                self.touch_right = False
                return True
            if hasattr(self, "btn_touch_right") and self.btn_touch_right.collidepoint(mx, my):
                self.touch_right = True
                self.touch_left = False
                return True
            # Touch Controls: Run Toggle
            if hasattr(self, "btn_touch_run") and self.btn_touch_run.collidepoint(mx, my):
                self.touch_run = not self.touch_run
                return True
            # Touch Controls: Interact Button [E]
            if hasattr(self, "btn_touch_interact") and self.btn_touch_interact.collidepoint(mx, my):
                return self.interaction.trigger_interaction(
                    on_npc_talk=self.handle_npc_interaction,
                    on_prop_interact=self.handle_prop_interaction
                )
            # Direct tap on NPC in world
            wx = mx + self.camera.x
            wy = my + self.camera.y
            for npc in self.npc_mgr.npcs.values():
                if npc.rect.collidepoint(wx, wy):
                    dist = abs(self.player.center_x - npc.center_x)
                    if dist <= 140.0:
                        return self.interaction.trigger_interaction(
                            on_npc_talk=self.handle_npc_interaction,
                            on_prop_interact=self.handle_prop_interaction
                        )

            # 1. Click on Quest Tracker HUD rect
            if hasattr(self.quest_mgr, "hud_tracker_rect") and self.quest_mgr.hud_tracker_rect.collidepoint(mx, my):
                self.quest_mgr.is_journal_open = not self.quest_mgr.is_journal_open
                if self.quest_mgr.is_journal_open:
                    self.quest_mgr.scroll_y = 0.0
                return True
            # 2. Click on bottom bar [J] Nhiệm vụ
            if hasattr(self, "_btn_journal_rect") and self._btn_journal_rect.collidepoint(mx, my):
                self.quest_mgr.is_journal_open = not self.quest_mgr.is_journal_open
                if self.quest_mgr.is_journal_open:
                    self.quest_mgr.scroll_y = 0.0
                return True
            # 3. Click on bottom bar [B] Bằng chứng
            if hasattr(self, "_btn_evidence_rect") and self._btn_evidence_rect.collidepoint(mx, my):
                self.evidence_board.is_board_open = not self.evidence_board.is_board_open
                return True
            # 4. Decision button
            if self.evidence_board.collected_count >= 2:
                dec_btn = pygame.Rect(SCREEN_WIDTH - 360, SCREEN_HEIGHT - 38, 195, 28)
                if dec_btn.collidepoint(mx, my):
                    self.open_decision_mode()
                    return True
            # 5. Esc button
            btn_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 38, 130, 28)
            if btn_rect.collidepoint(mx, my) and self.on_return_menu:
                self.on_return_menu()
                return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.touch_left = False
            self.touch_right = False

        elif event.type == pygame.MOUSEMOTION:
            if hasattr(event, "buttons") and len(event.buttons) > 0 and event.buttons[0] == 1:
                mx, my = event.pos
                if hasattr(self, "btn_touch_left") and hasattr(self, "btn_touch_right"):
                    self.touch_left = bool(self.btn_touch_left.collidepoint(mx, my))
                    self.touch_right = bool(self.btn_touch_right.collidepoint(mx, my))
            else:
                self.touch_left = False
                self.touch_right = False

        return False

    def update(self, dt: float):
        # Update World and Entities
        self.world.update(dt)
        self.npc_mgr.update(dt)
        self.events.update(dt)
        self.threat.update(dt)

        # Player input & motion (Lock when any modal is open)
        try:
            keys = pygame.key.get_pressed()
        except pygame.error:
            keys = None
        any_modal_open = (
            self.dialogue.is_active or
            self.email_inspector.is_open or
            self.iam_session_manager.is_open or
            self.pbx_inspector.is_open or
            self.url_scanner.is_open or
            self.packet_analyzer.is_open or
            self.malware_sandbox.is_open or
            self.decision_mode or
            self.mission_completed or
            self.quest_mgr.is_journal_open or
            self.evidence_board.is_board_open
        )
        self.player.can_move = not any_modal_open
        self.player.handle_input(
            keys,
            touch_left=getattr(self, "touch_left", False),
            touch_right=getattr(self, "touch_right", False),
            touch_run=getattr(self, "touch_run", False)
        )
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
        any_modal_open = (
            self.dialogue.is_active or
            self.email_inspector.is_open or
            self.iam_session_manager.is_open or
            self.pbx_inspector.is_open or
            self.url_scanner.is_open or
            self.packet_analyzer.is_open or
            self.malware_sandbox.is_open or
            self.decision_mode or
            self.mission_completed or
            self.quest_mgr.is_journal_open or
            self.evidence_board.is_board_open
        )
        if not any_modal_open:
            self.quest_mgr.draw_hud_tracker(surface, self.font_title, self.font_body, max_width=420)
            self.threat.draw_threat_meter(surface, self.font_small, x=surface.get_width() - 380, y=20)
            self.events.draw_toast(surface, self.font_title)

            # Virtual Touch Controls (D-Pad & Actions for Mobile / Touchscreens)
            # 1. Left Button ◀
            col_l = COLOR_CYAN if self.touch_left else (35, 60, 95)
            pygame.draw.rect(surface, (12, 22, 38), self.btn_touch_left, border_radius=10)
            pygame.draw.rect(surface, col_l, self.btn_touch_left, width=2 if self.touch_left else 1, border_radius=10)
            t_l = self.font_header.render("◀", True, COLOR_CYAN if self.touch_left else COLOR_WHITE)
            surface.blit(t_l, t_l.get_rect(center=self.btn_touch_left.center))

            # 2. Right Button ▶
            col_r = COLOR_CYAN if self.touch_right else (35, 60, 95)
            pygame.draw.rect(surface, (12, 22, 38), self.btn_touch_right, border_radius=10)
            pygame.draw.rect(surface, col_r, self.btn_touch_right, width=2 if self.touch_right else 1, border_radius=10)
            t_r = self.font_header.render("▶", True, COLOR_CYAN if self.touch_right else COLOR_WHITE)
            surface.blit(t_r, t_r.get_rect(center=self.btn_touch_right.center))

            # 3. Run Toggle ⚡
            col_run = COLOR_AMBER if self.touch_run else (35, 60, 95)
            pygame.draw.rect(surface, (30, 25, 12) if self.touch_run else (12, 22, 38), self.btn_touch_run, border_radius=8)
            pygame.draw.rect(surface, col_run, self.btn_touch_run, width=1, border_radius=8)
            t_run = self.font_small.render("⚡ CHẠY" if self.touch_run else "⚡ ĐI BỘ", True, COLOR_AMBER if self.touch_run else COLOR_MUTED)
            surface.blit(t_run, t_run.get_rect(center=self.btn_touch_run.center))

            # 4. Interact Button [E]
            can_interact = bool(self.interaction.active_target)
            col_act = COLOR_GREEN if can_interact else (35, 60, 95)
            bg_act = (15, 50, 32) if can_interact else (12, 22, 38)
            pygame.draw.rect(surface, bg_act, self.btn_touch_interact, border_radius=12)
            pygame.draw.rect(surface, col_act, self.btn_touch_interact, width=2 if can_interact else 1, border_radius=12)
            t_act = self.font_title.render("💬 TƯƠNG TÁC [E]", True, COLOR_GREEN if can_interact else COLOR_MUTED)
            surface.blit(t_act, t_act.get_rect(center=self.btn_touch_interact.center))

        # Bottom Controls Hint Bar & Clickable Buttons
        has_decision = self.evidence_board.collected_count >= 2
        hint_text = "[A/D] Di chuyển  ·  [Shift] Chạy nhanh  ·  [E] Tương tác"
        hint_surf = self.font_small.render(hint_text, True, COLOR_MUTED)
        surface.blit(hint_surf, (20, SCREEN_HEIGHT - 30))

        # Clickable Buttons on Bottom Bar:
        self._btn_journal_rect = pygame.Rect(440, SCREEN_HEIGHT - 38, 135, 28)
        pygame.draw.rect(surface, (18, 30, 48), self._btn_journal_rect, border_radius=4)
        pygame.draw.rect(surface, COLOR_AMBER if self.quest_mgr.is_journal_open else (35, 60, 95), self._btn_journal_rect, width=1, border_radius=4)
        j_text = self.font_small.render("📋 [J] NHIỆM VỤ", True, COLOR_AMBER)
        surface.blit(j_text, j_text.get_rect(center=self._btn_journal_rect.center))

        self._btn_evidence_rect = pygame.Rect(590, SCREEN_HEIGHT - 38, 145, 28)
        pygame.draw.rect(surface, (18, 30, 48), self._btn_evidence_rect, border_radius=4)
        pygame.draw.rect(surface, COLOR_CYAN if self.evidence_board.is_board_open else (35, 60, 95), self._btn_evidence_rect, width=1, border_radius=4)
        b_count = self.evidence_board.collected_count
        b_text = self.font_small.render(f"🗂 [B] BẰNG CHỨNG ({b_count})", True, COLOR_CYAN)
        surface.blit(b_text, b_text.get_rect(center=self._btn_evidence_rect.center))

        # Decision button on HUD if ready
        if has_decision and not any_modal_open:
            dec_btn = pygame.Rect(SCREEN_WIDTH - 360, SCREEN_HEIGHT - 38, 195, 28)
            pygame.draw.rect(surface, (15, 45, 30), dec_btn, border_radius=4)
            pygame.draw.rect(surface, COLOR_GREEN, dec_btn, width=1, border_radius=4)
            dec_text = self.font_small.render("⚖ [D] RA QUYẾT ĐỊNH", True, COLOR_GREEN)
            surface.blit(dec_text, dec_text.get_rect(center=dec_btn.center))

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
        self.iam_session_manager.draw(surface, self.font_header, self.font_title, self.font_body)
        self.pbx_inspector.draw(surface, self.font_header, self.font_title, self.font_body)
        if self.url_scanner.is_open and not self.iam_session_manager.is_open:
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

        modal_w, modal_h = 960, 560
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((12, 20, 34, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (30, 55, 90), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=6)
        pygame.draw.line(surface, COLOR_AMBER, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header - using font_title for clean presentation within boundaries
        h_s = self.font_title.render("QUYẾT ĐỊNH ỨNG PHÓ SỰ CỐ AN NINH MẠNG (INCIDENT RESPONSE)", True, COLOR_AMBER)
        surface.blit(h_s, (modal_x + 30, modal_y + 18))
        sub_s = self.font_body.render("Dựa trên bằng chứng đã thu thập, chọn phương án hành động chính xác:", True, COLOR_CYAN)
        surface.blit(sub_s, (modal_x + 30, modal_y + 48))

        campaign_decision_cards = {
            "phishing": [
                ("BÁO CÁO THƯ & CHẶN TÊN MIỀN GIẢ MẠO",
                 "Cách ly thư độc hại, cập nhật danh sách chặn DNS và thu hồi phiên xác thực để bảo vệ hòm thư kế toán."),
                ("XÁC MINH NỘI BỘ RỒI MỚI CÔ LẬP THƯ",
                 "Liên hệ trực tiếp qua điện thoại bàn để xác nhận thông tin chuyển khoản trước khi tiến hành xử lý kỹ thuật."),
                ("MỞ LIÊN KẾT ĐỂ TỰ KIỂM TRA VÀ THỬ NHẬP MÃ OTP",
                 "Truy cập vào trang liên kết trong email và nhập thử mã OTP để kiểm tra xem hệ thống có thực sự bị lỗi hay không.")
            ],
            "account": [
                ("THU HỒI PHIÊN LẠ & ĐỔI MẬT KHẨU KÈM NUMBER MATCHING",
                 "Thu hồi toàn bộ phiên đăng nhập từ IP khả nghi, đặt lại mật khẩu và kích hoạt xác thực khớp số Number Matching."),
                ("XÁC MINH CHỦ TÀI KHOẢN QUA QUẢN LÝ RỒI MỚI GIỚI HẠN",
                 "Gửi báo cáo lên cấp quản lý để xin phê duyệt tạm khóa tài khoản trước khi thực hiện các biện pháp can thiệp."),
                ("CHẤP THUẬN YÊU CẦU MFA ĐỂ DỪNG THÔNG BÁO SPAM",
                 "Bấm phê duyệt yêu cầu xác thực MFA gửi về điện thoại để chấm dứt tình trạng bị làm phiền lúc nửa đêm.")
            ],
            "impersonation": [
                ("TỪ CHỐI DUYỆT CHI & XÁC MINH ĐỘC LẬP QUA DANH BẠ NỘI BỘ",
                 "Dừng ngay giao dịch 500 triệu đồng và gọi lại số nội bộ chính thức của ban lãnh đạo theo danh bạ doanh nghiệp."),
                ("TẠM GIỮ YÊU CẦU VÀ CHỜ QUẢN LÝ XÁC MINH THỦ CÔNG",
                 "Tạm giữ lệnh chi và chờ bộ phận kế toán trưởng quay lại văn phòng để trực tiếp xác minh với lãnh đạo."),
                ("DUYỆT CHI 500 TRIỆU ĐỒNG VÀ ĐỌC OTP THEO LỆNH NGƯỜI GỌI",
                 "Thực hiện ngay lệnh chuyển khoản khẩn cấp theo yêu cầu của người tự xưng là Phó Tổng Giám Đốc để tránh bị phạt.")
            ],
            "wifi": [
                ("NGẮT MẠNG LẠ & BẬT ĐƯỜNG HẦM VPN DOANH NGHIỆP",
                 "Lập tức ngắt kết nối điểm truy cập Wi-Fi Open lạ, chuyển sang mạng bảo mật nội bộ và bật đường hầm mã hóa VPN."),
                ("DỪNG TRAO ĐỔI DỮ LIỆU RỒI XÁC MINH ĐIỂM TRUY CẬP VỚI IT",
                 "Tạm ngừng các giao dịch trực tuyến và liên hệ bộ phận IT để xác minh thông tin điểm truy cập sóng mạnh."),
                ("TIẾP TỤC TRUY CẬP VÀ ĐIỀN THÔNG TIN VÀO CỔNG CAPTIVE PORTAL LẠ",
                 "Tiếp tục kết nối vào mạng Wi-Fi sóng mạnh nhất và nhập thông tin tài khoản vào trang chào để truy cập Internet.")
            ],
            "data-crisis": [
                ("CÔ LẬP MÁY TRẠM & KHÔI PHỤC TỪ BẢN SAO LƯU OFFLINE SẠCH",
                 "Cách ly toàn bộ phân đoạn mạng bị ảnh hưởng, diệt tiến trình mã độc và khôi phục dữ liệu từ bản sao lưu sạch."),
                ("ĐÀM PHÁN VÀ CHẤP NHẬN TRẢ TIỀN CHUỘC CHO TIN TẶC",
                 "Mở kênh liên lạc ẩn danh với nhóm tin tặc để thương lượng chi phí và mua chìa khóa giải mã dữ liệu."),
                ("TẮT NGUỒN ĐỘT NGỘT TOÀN BỘ CỤM MÁY CHỦ CSDL",
                 "Ngắt nguồn điện khẩn cấp toàn bộ hệ thống máy chủ cơ sở dữ liệu để ngăn chặn mã độc tiếp tục mã hóa tập tin.")
            ]
        }

        # Multi-layer defensive alias mapping for campaign IDs
        campaign_decision_cards["cd-01"] = campaign_decision_cards["cd01"] = campaign_decision_cards["CD-01"] = campaign_decision_cards["phishing"]
        campaign_decision_cards["cd-02"] = campaign_decision_cards["cd02"] = campaign_decision_cards["CD-02"] = campaign_decision_cards["account"]
        campaign_decision_cards["cd-03"] = campaign_decision_cards["cd03"] = campaign_decision_cards["CD-03"] = campaign_decision_cards["impersonation"]
        campaign_decision_cards["cd-04"] = campaign_decision_cards["cd04"] = campaign_decision_cards["CD-04"] = campaign_decision_cards["wifi"]
        campaign_decision_cards["cd-05"] = campaign_decision_cards["cd05"] = campaign_decision_cards["CD-05"] = campaign_decision_cards["data-crisis"]

        options = campaign_decision_cards.get(self.campaign_id, campaign_decision_cards["phishing"])

        for slot_idx in range(3):
            orig_idx = self.decision_order[slot_idx] if slot_idx < len(self.decision_order) else slot_idx
            title, desc = options[orig_idx]
            card_rect = pygame.Rect(modal_x + 30, modal_y + 82 + slot_idx * 130, 900, 115)

            # Uniform neutral styling for all choices to avoid revealing the correct answer
            pygame.draw.rect(surface, (16, 26, 42), card_rect, border_radius=6)
            pygame.draw.rect(surface, (30, 52, 85), card_rect, width=1, border_radius=6)

            # Slot prefix badge and title
            badge_surf = self.font_title.render(f"[{slot_idx + 1}]", True, COLOR_CYAN)
            surface.blit(badge_surf, (card_rect.x + 16, card_rect.y + 12))

            clean_title = title.split(". ", 1)[-1] if ". " in title else title
            surface.blit(self.font_title.render(clean_title, True, COLOR_WHITE), (card_rect.x + 55, card_rect.y + 12))

            desc_lines = wrap_text(desc, self.font_body, card_rect.w - 36)
            for di, d_line in enumerate(desc_lines[:2]):
                surface.blit(self.font_body.render(d_line, True, (175, 192, 212)), (card_rect.x + 16, card_rect.y + 45 + di * 24))

        surface.blit(self.font_body.render("Nhấn phím [1], [2], [3] hoặc nhấp chuột vào khung phương án để đưa ra quyết định.", True, COLOR_MUTED), (modal_x + 30, modal_y + 505))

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
