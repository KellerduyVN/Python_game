"""World, Room architectures, detailed props, and atmospheric lighting."""
from __future__ import annotations

import math
import random
import pygame
from game.rpg.constants import (
    COLOR_ALARM_TINT, COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL,
    COLOR_FLOOR, COLOR_FLOOR_LINE, COLOR_GREEN, COLOR_MUTED,
    COLOR_RED, COLOR_WALL_ACCENT, COLOR_WALL_BG, COLOR_WHITE,
    GROUND_Y, ROOM_HEIGHT, SCREEN_WIDTH
)
from game.rpg.collision import CollisionSystem


class InteractiveProp:
    """An in-world interactive workstation, terminal, server rack, or door."""
    def __init__(self, prop_id: str, name: str, x: float, y: float, w: int, h: int,
                 prompt: str, prop_type: str = "workstation", data: dict | None = None):
        self.prop_id: str = prop_id
        self.name: str = name
        self.x: float = x
        self.y: float = y
        self.w: int = w
        self.h: int = h
        self.prompt: str = prompt
        self.prop_type: str = prop_type
        self.data: dict = data or {}
        self.is_active: bool = True
        self.anim_time: float = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    @property
    def center_x(self) -> float:
        return self.x + self.w / 2

    @property
    def center_y(self) -> float:
        return self.y + self.h / 2

    def update(self, dt: float):
        self.anim_time += dt

    def draw(self, surface: pygame.Surface, cam_to_screen):
        sx = cam_to_screen(self.x, self.y)
        screen_x, screen_y = sx[0], sx[1]

        if self.prop_type == "workstation":
            # Office Desk
            desk_color = (25, 36, 52)
            pygame.draw.rect(surface, desk_color, (screen_x, screen_y + 35, self.w, 45), border_radius=3)
            pygame.draw.line(surface, (45, 65, 95), (screen_x, screen_y + 35), (screen_x + self.w, screen_y + 35), 2)
            # Legs
            pygame.draw.rect(surface, (18, 25, 38), (screen_x + 8, screen_y + 50, 8, 30))
            pygame.draw.rect(surface, (18, 25, 38), (screen_x + self.w - 16, screen_y + 50, 8, 30))

            # Dual Monitors
            mon_w = (self.w - 20) // 2
            mon_h = 32
            # Left Monitor (Email / Docs)
            pygame.draw.rect(surface, (15, 20, 30), (screen_x + 8, screen_y + 4, mon_w, mon_h), border_radius=2)
            pygame.draw.rect(surface, (0, 160, 220), (screen_x + 10, screen_y + 6, mon_w - 4, mon_h - 4))
            # Screen glow / text lines
            for i in range(3):
                pygame.draw.line(surface, COLOR_WHITE, (screen_x + 14, screen_y + 11 + i * 6),
                                 (screen_x + 14 + (mon_w - 14) * 0.7, screen_y + 11 + i * 6), 1)

            # Right Monitor (SOC / Network Terminal)
            screen2_color = (10, 40, 35) if not self.data.get("alarm") else (60, 15, 25)
            line_color = COLOR_GREEN if not self.data.get("alarm") else COLOR_RED
            pygame.draw.rect(surface, (15, 20, 30), (screen_x + 12 + mon_w, screen_y + 4, mon_w, mon_h), border_radius=2)
            pygame.draw.rect(surface, screen2_color, (screen_x + 14 + mon_w, screen_y + 6, mon_w - 4, mon_h - 4))
            # Blinking terminal pulse
            if int(self.anim_time * 4) % 2 == 0:
                pygame.draw.rect(surface, line_color, (screen_x + 18 + mon_w, screen_y + 12, 5, 2))

            # Desktop Tower
            pygame.draw.rect(surface, (20, 26, 38), (screen_x + self.w - 24, screen_y + 45, 18, 32), border_radius=2)
            pygame.draw.circle(surface, COLOR_CYAN, (int(screen_x + self.w - 15), int(screen_y + 52)), 2)

        elif self.prop_type == "server_rack":
            # Server Rack Cabinet
            pygame.draw.rect(surface, (15, 22, 34), (screen_x, screen_y, self.w, self.h), border_radius=4)
            pygame.draw.rect(surface, (30, 45, 68), (screen_x, screen_y, self.w, self.h), width=2, border_radius=4)
            # Units / Rack Slots
            slots = 5
            slot_h = (self.h - 16) // slots
            for s in range(slots):
                sy = screen_y + 8 + s * slot_h
                pygame.draw.rect(surface, (22, 32, 48), (screen_x + 6, sy, self.w - 12, slot_h - 4), border_radius=2)
                # Flickering Activity LEDs
                for led in range(6):
                    led_color = random.choice([COLOR_CYAN, COLOR_GREEN, (10, 80, 120)])
                    pygame.draw.circle(surface, led_color, (screen_x + 14 + led * 8, sy + (slot_h - 4) // 2), 2)

        elif self.prop_type == "terminal":
            # Sleek Security Kiosk / Verification Terminal
            term_bg = (18, 28, 44)
            pygame.draw.rect(surface, (14, 22, 34), (screen_x + 15, screen_y + 40, self.w - 30, self.h - 40), border_radius=3)
            pygame.draw.rect(surface, term_bg, (screen_x, screen_y, self.w, 46), border_radius=4)
            pygame.draw.rect(surface, COLOR_CYAN, (screen_x, screen_y, self.w, 46), width=1, border_radius=4)
            pygame.draw.rect(surface, (8, 20, 32), (screen_x + 4, screen_y + 4, self.w - 8, 38))
            # Glowing terminal screen
            pulse_c = COLOR_GREEN if int(self.anim_time * 3) % 2 == 0 else COLOR_CYAN
            for i in range(3):
                pygame.draw.line(surface, pulse_c, (screen_x + 8, screen_y + 10 + i * 8), (screen_x + int((self.w - 16) * 0.8), screen_y + 10 + i * 8), 1)
            # Keypad
            pygame.draw.rect(surface, (25, 38, 58), (screen_x + 10, screen_y + 50, self.w - 20, 16), border_radius=2)

        elif self.prop_type == "door":
            # Electronic Sliding Door
            door_color = (25, 42, 65)
            frame_color = COLOR_CYAN if self.is_active else COLOR_MUTED
            pygame.draw.rect(surface, (10, 16, 26), (screen_x, screen_y, self.w, self.h))
            pygame.draw.rect(surface, door_color, (screen_x + 4, screen_y + 4, self.w - 8, self.h - 4), border_radius=2)
            pygame.draw.rect(surface, frame_color, (screen_x, screen_y, self.w, self.h), width=3, border_radius=2)
            # Access Keypad Sensor
            sensor_color = COLOR_GREEN if self.is_active else COLOR_RED
            pygame.draw.rect(surface, sensor_color, (screen_x + self.w - 8, screen_y + self.h // 2 - 10, 5, 12), border_radius=1)


class Room:
    def __init__(self, room_id: str, title: str, width: int = 2400):
        self.room_id: str = room_id
        self.title: str = title
        self.width: int = width
        self.height: int = ROOM_HEIGHT
        self.props: list[InteractiveProp] = []
        self.alarm_active: bool = False
        self.alarm_timer: float = 0.0

    def add_prop(self, prop: InteractiveProp):
        self.props.append(prop)

    def clear_props(self):
        self.props.clear()

    def update(self, dt: float):
        for p in self.props:
            p.update(dt)
        if self.alarm_active:
            self.alarm_timer += dt

    def draw_background(self, surface: pygame.Surface, cam_to_screen):
        # 1. Base Wall Background
        surface.fill(COLOR_WALL_BG)

        # 2. Tech Architecture Wall Panels (Parallax or Grid)
        panel_w = 200
        for px in range(0, self.width, panel_w):
            sx = cam_to_screen(px, 0)[0]
            pygame.draw.line(surface, COLOR_WALL_ACCENT, (sx, 0), (sx, GROUND_Y), 1)
            # Wall accent lights
            pygame.draw.rect(surface, (18, 30, 50), (sx + 20, 80, panel_w - 40, 180), border_radius=4)
            pygame.draw.line(surface, (25, 45, 75), (sx + 20, 95), (sx + panel_w - 20, 95), 1)

        # 3. Ceiling Cable Trays & LED Lighting Rails
        for px in range(0, self.width, 300):
            sx = cam_to_screen(px, 0)[0]
            light_color = COLOR_RED if self.alarm_active else COLOR_CYAN
            pygame.draw.line(surface, light_color, (sx + 40, 20), (sx + 260, 20), 3)

        # 4. Solid Cyber Floor
        screen_ground_y = cam_to_screen(0, GROUND_Y)[1]
        floor_h = ROOM_HEIGHT - GROUND_Y
        pygame.draw.rect(surface, COLOR_FLOOR, (0, screen_ground_y, SCREEN_WIDTH, floor_h))
        pygame.draw.line(surface, COLOR_FLOOR_LINE, (0, screen_ground_y), (SCREEN_WIDTH, screen_ground_y), 3)
        # Perspective floor tiles
        for tx in range(0, self.width, 100):
            stx = cam_to_screen(tx, GROUND_Y)[0]
            pygame.draw.line(surface, (25, 40, 65), (stx, screen_ground_y), (stx - 40, ROOM_HEIGHT), 1)

        # 5. Draw Props
        for prop in self.props:
            prop.draw(surface, cam_to_screen)

    def draw_lighting_overlay(self, surface: pygame.Surface):
        """Emergency alarm red ambient pulse overlay."""
        if self.alarm_active:
            pulse = (math.sin(self.alarm_timer * 6.0) + 1.0) / 2.0  # 0.0 to 1.0
            alpha = int(35 + pulse * 65)
            alarm_surf = pygame.Surface((SCREEN_WIDTH, ROOM_HEIGHT), pygame.SRCALPHA)
            alarm_surf.fill((255, 20, 45, alpha))
            surface.blit(alarm_surf, (0, 0))


class WorldManager:
    def __init__(self, collision_system: CollisionSystem):
        self.collision = collision_system
        self.rooms: dict[str, Room] = {}
        self.current_room_id: str = "office"
        self._build_default_world()

    @property
    def current_room(self) -> Room:
        return self.rooms[self.current_room_id]

    def switch_room(self, room_id: str) -> bool:
        if room_id in self.rooms:
            self.current_room_id = room_id
            self._rebuild_collisions_for_room()
            return True
        return False

    def trigger_alarm(self, active: bool = True):
        for room in self.rooms.values():
            room.alarm_active = active

    def _build_default_world(self):
        # 1. Văn phòng NexaTech (Main Office)
        office = Room("office", "VĂN PHÒNG ĐIỀU HÀNH NEXATECH", width=2200)
        # Linh's Command Desk
        office.add_prop(InteractiveProp("desk_linh", "Bàn Trưởng nhóm SOC Linh", 240, GROUND_Y - 80, 140, 80,
                                        "Nói chuyện với Linh", prop_type="workstation"))
        # Minh's Desk (Phishing Incident)
        office.add_prop(InteractiveProp("desk_minh", "Máy trạm của Minh (NexaMail)", 780, GROUND_Y - 80, 140, 80,
                                        "Kiểm tra máy trạm của Minh", prop_type="workstation"))
        # Central Security Display
        office.add_prop(InteractiveProp("soc_terminal", "Bảng giám sát an ninh NexaTech", 1320, GROUND_Y - 90, 160, 90,
                                        "Kiểm tra nhật ký SOC", prop_type="workstation"))
        # Door to Server Room
        office.add_prop(InteractiveProp("door_to_server", "Cửa phòng Máy chủ IT", 2050, GROUND_Y - 140, 70, 140,
                                        "Đi vào Phòng Máy chủ", prop_type="door"))
        # Door to Corridor
        office.add_prop(InteractiveProp("door_to_corridor", "Cửa ra Sảnh Hành lang", 50, GROUND_Y - 140, 70, 140,
                                        "Đi ra Sảnh Hành lang", prop_type="door"))
        self.rooms["office"] = office

        # 2. Phòng Máy chủ IT (Server Room)
        server_room = Room("server_room", "TRUNG TÂM DỮ LIỆU & PHÒNG IT", width=1600)
        # Server Racks
        server_room.add_prop(InteractiveProp("rack_1", "Tủ máy chủ Chính (Core Alpha)", 260, GROUND_Y - 180, 90, 180,
                                             "Kiểm tra trạng thái Tủ Rack", prop_type="server_rack"))
        server_room.add_prop(InteractiveProp("rack_2", "Tủ máy chủ Sao lưu (Backup Beta)", 420, GROUND_Y - 180, 90, 180,
                                             "Kiểm tra ổ sao lưu", prop_type="server_rack"))
        # Huy's IT Workbench
        server_room.add_prop(InteractiveProp("desk_huy", "Bàn kỹ thuật IT của Huy", 850, GROUND_Y - 80, 140, 80,
                                             "Trao đổi với kỹ thuật viên Huy", prop_type="workstation"))
        # Door back to Office
        server_room.add_prop(InteractiveProp("door_to_office", "Cửa về Văn phòng", 60, GROUND_Y - 140, 70, 140,
                                             "Quay lại Văn phòng", prop_type="door"))
        self.rooms["server_room"] = server_room

        # 3. Sảnh Hành lang & Tiếp khách (Corridor)
        corridor = Room("corridor", "SẢNH TIẾP KHÁCH & HÀNH LANG TÒA NHÀ", width=1800)
        corridor.add_prop(InteractiveProp("reception_desk", "Bàn lễ tân tòa nhà", 600, GROUND_Y - 80, 160, 80,
                                           "Hỏi thông tin khách viếng thăm", prop_type="workstation"))
        corridor.add_prop(InteractiveProp("door_to_office_2", "Cửa vào Văn phòng", 1680, GROUND_Y - 140, 70, 140,
                                           "Vào Văn phòng NexaTech", prop_type="door"))
        self.rooms["corridor"] = corridor

        self._rebuild_collisions_for_room()

    def setup_campaign_props(self, campaign_id: str):
        """Configure room props strictly isolated for each campaign scenario."""
        for room in self.rooms.values():
            room.clear_props()

        if campaign_id == "phishing":
            # Office (CD-01)
            self.rooms["office"].add_prop(InteractiveProp("desk_linh", "Bàn Trưởng nhóm SOC Linh", 240, GROUND_Y - 80, 140, 80,
                                                          "Nói chuyện với Linh", prop_type="workstation"))
            self.rooms["office"].add_prop(InteractiveProp("desk_minh", "Máy trạm của Minh (NexaMail)", 780, GROUND_Y - 80, 140, 80,
                                                          "Kiểm tra máy trạm của Minh", prop_type="workstation"))
            self.rooms["office"].add_prop(InteractiveProp("soc_terminal", "Bảng giám sát an ninh NexaTech", 1320, GROUND_Y - 90, 160, 90,
                                                          "Kiểm tra nhật ký SOC", prop_type="workstation"))
            self.rooms["office"].add_prop(InteractiveProp("door_to_server", "Cửa phòng Máy chủ IT", 2050, GROUND_Y - 140, 70, 140,
                                                          "Đi vào Phòng Máy chủ", prop_type="door"))
            self.rooms["office"].add_prop(InteractiveProp("door_to_corridor", "Cửa ra Sảnh Hành lang", 50, GROUND_Y - 140, 70, 140,
                                                          "Đi ra Sảnh Hành lang", prop_type="door"))
            # Server Room (CD-01)
            self.rooms["server_room"].add_prop(InteractiveProp("rack_1", "Tủ máy chủ Chính (Core Alpha)", 260, GROUND_Y - 180, 90, 180,
                                                               "Kiểm tra trạng thái Tủ Rack", prop_type="server_rack"))
            self.rooms["server_room"].add_prop(InteractiveProp("rack_2", "Tủ máy chủ Sao lưu (Backup Beta)", 420, GROUND_Y - 180, 90, 180,
                                                               "Kiểm tra ổ sao lưu", prop_type="server_rack"))
            self.rooms["server_room"].add_prop(InteractiveProp("desk_huy", "Bàn kỹ thuật IT của Huy", 850, GROUND_Y - 80, 140, 80,
                                                               "Trao đổi với kỹ thuật viên Huy", prop_type="workstation"))
            self.rooms["server_room"].add_prop(InteractiveProp("door_to_office", "Cửa về Văn phòng", 60, GROUND_Y - 140, 70, 140,
                                                               "Quay lại Văn phòng", prop_type="door"))

        elif campaign_id == "account":
            # Office (CD-02 - Dedicated Credential Leak & URL Scanner investigation)
            self.rooms["office"].add_prop(InteractiveProp("desk_linh", "Bàn Trưởng nhóm SOC Linh", 240, GROUND_Y - 80, 140, 80,
                                                          "Nói chuyện với Linh", prop_type="workstation"))
            self.rooms["office"].add_prop(InteractiveProp("desk_minh", "Máy trạm xác thực của Minh", 750, GROUND_Y - 80, 140, 80,
                                                          "Xem thông báo MFA trên máy trạm của Minh", prop_type="workstation"))
            self.rooms["office"].add_prop(InteractiveProp("soc_terminal", "Máy trạm SOC: Phân tích URL & SSL", 1200, GROUND_Y - 90, 160, 90,
                                                          "Mở công cụ URL Scanner", prop_type="workstation"))

        elif campaign_id == "impersonation":
            # Corridor / Sảnh Tiếp tân (CD-03 - Social Engineering / Vishing investigation)
            self.rooms["corridor"].add_prop(InteractiveProp("reception_desk", "Hệ thống Tổng đài NexaPhone", 600, GROUND_Y - 80, 160, 80,
                                                            "Kiểm tra nhật ký cuộc gọi lạ (Caller ID)", prop_type="workstation"))
            self.rooms["corridor"].add_prop(InteractiveProp("exec_schedule_terminal", "Màn hình Lịch trình Ban Điều Hành", 1150, GROUND_Y - 120, 120, 120,
                                                            "Tra cứu lịch công tác của lãnh đạo", prop_type="terminal"))

        elif campaign_id == "wifi":
            # Corridor / Sảnh Tiếp khách (CD-04 - Evil Twin / Packet Sniffing investigation)
            self.rooms["corridor"].add_prop(InteractiveProp("ap_scanner_terminal", "Trạm Quét Điểm Phát Wi-Fi", 700, GROUND_Y - 120, 120, 120,
                                                            "Quét và đối chiếu BSSID mạng khách", prop_type="terminal"))
            self.rooms["corridor"].add_prop(InteractiveProp("reception_desk", "Bàn Lễ tân: Bộ Bắt Gói Tin", 1250, GROUND_Y - 80, 160, 80,
                                                            "Mở Packet Analyzer bắt gói tin HTTP", prop_type="workstation"))

        elif campaign_id == "data-crisis":
            # Server Room (CD-05 - Ransomware Incident Response)
            self.rooms["server_room"].add_prop(InteractiveProp("rack_1", "Tủ máy chủ Chính (Core Alpha)", 260, GROUND_Y - 180, 90, 180,
                                                               "Mở Malware Sandbox phân tích tệp", prop_type="server_rack"))
            self.rooms["server_room"].add_prop(InteractiveProp("rack_2", "Tủ máy chủ Sao lưu (Backup Beta)", 420, GROUND_Y - 180, 90, 180,
                                                               "Kiểm tra trạng thái ổ sao lưu", prop_type="server_rack"))
            self.rooms["server_room"].add_prop(InteractiveProp("desk_huy", "Bàn kỹ thuật IT của Huy", 850, GROUND_Y - 80, 140, 80,
                                                               "Trao đổi với kỹ thuật viên Huy", prop_type="workstation"))

        self._rebuild_collisions_for_room()

    def _rebuild_collisions_for_room(self):
        self.collision.clear()
        room = self.current_room
        # Left boundary wall
        self.collision.add_solid(-40, 0, 40, ROOM_HEIGHT, tag="wall_left")
        # Right boundary wall
        self.collision.add_solid(room.width, 0, 40, ROOM_HEIGHT, tag="wall_right")

    def update(self, dt: float):
        self.current_room.update(dt)

    def draw(self, surface: pygame.Surface, cam_to_screen):
        self.current_room.draw_background(surface, cam_to_screen)

    def draw_lighting(self, surface: pygame.Surface):
        self.current_room.draw_lighting_overlay(surface)

    def get_nearest_prop(self, px: float, py: float, max_dist: float = 90.0) -> InteractiveProp | None:
        nearest = None
        min_d = max_dist
        for p in self.current_room.props:
            d = math.hypot(p.center_x - px, p.center_y - py)
            if d < min_d:
                min_d = d
                nearest = p
        return nearest
