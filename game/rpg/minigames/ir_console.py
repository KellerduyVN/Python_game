"""Incident Response Console & Malware Sandbox for CD-05.

Features 4 distinct investigative sub-consoles:
A. Incident Dashboard (Timeline, Severity, Affected Host ACC-WS-021)
B. Network Isolation Console (VLAN 10 vs Server VLAN 30 isolation)
C. Malware Analysis Sandbox (Process tree, vssadmin shadow deletion, kill process, quarantine)
D. Backup Recovery Console (Offline cold backup SHA-256 verification & clean restoration)
"""
from __future__ import annotations

from typing import Callable
import pygame
from game.rpg.constants import (
    COLOR_AMBER, COLOR_CYAN, COLOR_DARK_PANEL, COLOR_GREEN,
    COLOR_MUTED, COLOR_RED, COLOR_WHITE, SCREEN_HEIGHT, SCREEN_WIDTH
)
from game.rpg.text_util import wrap_text


class MalwareSandbox:
    """Enhanced Incident Response Console for CD-05."""
    def __init__(self, on_evidence_found: Callable[[dict], None] | None = None):
        self.is_open: bool = False
        self.on_evidence_found = on_evidence_found
        self.tab: str = "dashboard"  # "dashboard", "network", "sandbox", "backup"
        self.is_host_isolated: bool = False
        self.is_process_killed: bool = False
        self.is_quarantined: bool = False
        self.selected_backup_id: str | None = None
        self.is_backup_verified: bool = False
        self.is_system_restored: bool = False
        self.extracted_clues: set[str] = set()
        self.score: int = 0
        self.score_rank: str = "N/A"
        self.submitted: bool = False
        self._clickables: list[tuple[pygame.Rect, Callable[[], None]]] = []

        # Incident Metadata
        self.incident_data = {
            "incident_id": "INC-2026-005-RANSOMWARE",
            "severity": "CRITICAL (TIER 1 INCIDENT)",
            "affected_host": "ACC-WS-021 (Máy Kế Toán)",
            "affected_vlan": "VLAN 10 (Accounting Subnet)",
            "malware_family": "Trojan.Ransom.LockBit (Mô phỏng)",
            "status": "Ứng cứu khẩn cấp đang diễn ra"
        }

        # Incident Timeline
        self.timeline = [
            ("10:30:01", "Tệp đính kèm Invoice_Q4.pdf.exe được người dùng mở", "WARNING"),
            ("10:30:08", "Tiến trình con cmd.exe được tạo ra từ explorer.exe", "WARNING"),
            ("10:30:18", "Lệnh xóa bản sao lưu: 'vssadmin.exe delete shadows /all /quiet'", "CRITICAL"),
            ("10:30:24", "Hàng loạt tệp .xlsx và .docx bị đổi tên thành .locked", "CRITICAL"),
            ("10:30:30", "EDR phát còi báo động: Phát hiện hành vi Ransomware lây lan qua SMB", "CRITICAL")
        ]

        # Backup candidates
        self.backups = [
            {
                "id": "BK-001",
                "time": "10:00 AM hôm nay",
                "type": "Online Network Share",
                "status": "AT RISK (Bị mã độc quét qua, không an toàn)",
                "hash_valid": False,
                "is_clean": False
            },
            {
                "id": "BK-002",
                "time": "Hôm qua 23:00 PM",
                "type": "Offline Cold Storage (Air-Gapped)",
                "status": "CLEAN & VERIFIED (Đạt chuẩn khôi phục sạch)",
                "hash_valid": True,
                "is_clean": True
            },
            {
                "id": "BK-003",
                "time": "3 ngày trước",
                "type": "Immutable WORM Storage",
                "status": "CLEAN (Quá cũ, mất 3 ngày dữ liệu kế toán)",
                "hash_valid": True,
                "is_clean": True
            }
        ]

        # Clues
        self.clues = [
            {
                "id": "EV-CD05-RANSOMWARE-INCIDENT",
                "display_label": "Bằng chứng Ứng cứu Khủng hoảng Ransomware",
                "detail": "Cô lập phân đoạn mạng VLAN 10, tiêu diệt tiến trình vssadmin xóa shadow copy và khôi phục từ bản sao lưu ngoại tuyến sạch BK-002.",
                "signal": "CRITICAL",
                "app": "IR Console",
                "category": "INCIDENT RESPONSE"
            },
            {
                "id": "malware_double_extension",
                "display_label": "Mã độc Đuôi Kép .pdf.exe (Ransomware Dropper)",
                "detail": "Tệp tin ngụy trang dưới dạng 'Invoice_Q4.pdf.exe', hash SHA-256 trùng khớp với mẫu LockBit.",
                "signal": "CRITICAL",
                "app": "IR Console",
                "category": "INCIDENT RESPONSE"
            },
            {
                "id": "malware_shadow_delete",
                "display_label": "Lệnh vssadmin xóa toàn bộ bản sao lưu Shadow Copies",
                "detail": "Tiến trình malware gọi 'vssadmin.exe delete shadows /all /quiet' để vô hiệu hóa cơ chế phục hồi.",
                "signal": "CRITICAL",
                "app": "IR Console",
                "category": "INCIDENT RESPONSE"
            }
        ]

    def open(self):
        self.is_open = True
        self.tab = "dashboard"

    def close(self):
        self.is_open = False

    def _cycle_tab(self):
        order = ["dashboard", "network", "sandbox", "backup"]
        idx = order.index(self.tab) if self.tab in order else 0
        self.tab = order[(idx + 1) % len(order)]

    def isolate_host(self):
        self.is_host_isolated = not self.is_host_isolated

    def kill_process(self):
        self.is_process_killed = True

    def quarantine_file(self):
        """Quarantine file and preserve backward compatibility with existing tests."""
        self.is_quarantined = True
        self.is_process_killed = True
        for c in self.clues:
            self.extracted_clues.add(c["id"])
        if self.on_evidence_found:
            self.on_evidence_found(self.clues[0])

    def select_backup(self, bk_id: str):
        self.selected_backup_id = bk_id

    def verify_and_restore(self):
        if self.selected_backup_id == "BK-002":
            self.is_backup_verified = True
            self.is_system_restored = True

    def calculate_score(self) -> int:
        pts = 0
        if self.is_host_isolated:
            pts += 25
        if self.is_process_killed:
            pts += 25
        if self.is_quarantined:
            pts += 25
        if self.selected_backup_id == "BK-002" and self.is_system_restored:
            pts += 25
        elif self.selected_backup_id == "BK-001":
            pts -= 30  # Restored from infected backup!

        pts = max(0, min(100, pts))
        self.score = pts
        if pts >= 90:
            self.score_rank = "S"
        elif pts >= 80:
            self.score_rank = "A"
        elif pts >= 65:
            self.score_rank = "B"
        elif pts >= 50:
            self.score_rank = "C"
        else:
            self.score_rank = "F"
        return pts

    def finalize_incident_response(self):
        self.calculate_score()
        self.submitted = True
        for c in self.clues:
            self.extracted_clues.add(c["id"])
        if self.on_evidence_found:
            self.on_evidence_found(self.clues[0])

    def finalize_incident(self):
        self.finalize_incident_response()

    def isolate_vlan(self, vlan_id: str = "vlan_10"):
        self.is_host_isolated = True

    def flag_command(self):
        self.is_process_killed = True

    def verify_backup(self, bk_id: str = "BK-002"):
        self.selected_backup_id = bk_id
        self.verify_and_restore()

    @property
    def isolated_vlans(self) -> set[str]:
        return {"vlan_10"} if self.is_host_isolated else set()

    @property
    def sandbox_quarantined(self) -> bool:
        return self.is_quarantined

    @property
    def sandbox_command_flagged(self) -> bool:
        return self.is_process_killed

    @property
    def verified_backup(self) -> str | None:
        return self.selected_backup_id if self.is_backup_verified else None

    def extract_clue(self, index: int):
        if 0 <= index < len(self.clues):
            c = self.clues[index]
            self.extracted_clues.add(c["id"])
            if self.on_evidence_found:
                self.on_evidence_found(c)

    def _register_click(self, rect: pygame.Rect, callback: Callable[[], None]):
        self._clickables.append((rect, callback))

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.is_open:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.close()
                return True
            elif event.key == pygame.K_TAB:
                self._cycle_tab()
                return True
            elif event.key in (pygame.K_1, pygame.K_KP1):
                if self.tab == "backup":
                    self.select_backup("BK-001")
                else:
                    self.tab = "dashboard"
                return True
            elif event.key in (pygame.K_2, pygame.K_KP2):
                if self.tab == "backup":
                    self.select_backup("BK-002")
                else:
                    self.tab = "network"
                return True
            elif event.key in (pygame.K_3, pygame.K_KP3):
                if self.tab == "backup":
                    self.select_backup("BK-003")
                else:
                    self.tab = "sandbox"
                return True
            elif event.key in (pygame.K_4, pygame.K_KP4):
                self.tab = "backup"
                return True
            elif event.key == pygame.K_SPACE:
                if self.tab == "network":
                    self.isolate_host()
                elif self.tab == "sandbox":
                    self.kill_process()
                    self.quarantine_file()
                elif self.tab == "backup":
                    if self.submitted:
                        self.close()
                    elif self.selected_backup_id:
                        self.verify_and_restore()
                        self.finalize_incident_response()
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.tab == "backup":
                    if self.submitted:
                        self.close()
                    elif self.selected_backup_id:
                        self.verify_and_restore()
                        self.finalize_incident_response()
                elif self.tab == "network":
                    self.isolate_host()
                elif self.tab == "sandbox":
                    self.kill_process()
                    self.quarantine_file()
                else:
                    self._cycle_tab()
                return True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for rect, callback in reversed(self._clickables):
                if rect.collidepoint(mx, my):
                    callback()
                    return True
            return True

        return True

    def draw(self, surface: pygame.Surface, font_header: pygame.font.Font,
             font_title: pygame.font.Font, font_body: pygame.font.Font):
        if not self.is_open:
            return

        self._clickables.clear()

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 195))
        surface.blit(dim, (0, 0))

        modal_w, modal_h = 960, 600
        modal_x = (SCREEN_WIDTH - modal_w) // 2
        modal_y = (SCREEN_HEIGHT - modal_h) // 2

        bg = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
        bg.fill((14, 18, 28, 252))
        surface.blit(bg, (modal_x, modal_y))
        pygame.draw.rect(surface, (45, 30, 40), (modal_x, modal_y, modal_w, modal_h), width=2, border_radius=8)
        pygame.draw.line(surface, COLOR_RED, (modal_x + 10, modal_y), (modal_x + 360, modal_y), 3)

        # Header Title
        h_surf = font_title.render("ỨNG CỨU SỰ CỐ RANSOMWARE (INCIDENT RESPONSE CONSOLE)", True, COLOR_RED)
        surface.blit(h_surf, (modal_x + 24, modal_y + 18))

        # Close [X] Button
        close_rect = pygame.Rect(modal_x + 920, modal_y + 12, 28, 28)
        pygame.draw.rect(surface, (20, 32, 50), close_rect, border_radius=4)
        x_txt = font_title.render("✕", True, COLOR_MUTED)
        surface.blit(x_txt, x_txt.get_rect(center=close_rect.center))
        self._register_click(close_rect, self.close)

        # Tab Bar
        tabs = [
            ("dashboard", "1. Bảng Sự Cố"),
            ("network", "2. Cô Lập Mạng"),
            ("sandbox", "3. Hộp Cát Mã Độc"),
            ("backup", "4. Khôi Phục Dữ Liệu")
        ]
        for i, (tab_id, label) in enumerate(tabs):
            tab_rect = pygame.Rect(modal_x + 24 + i * 225, modal_y + 55, 215, 34)
            is_active = (self.tab == tab_id)
            pygame.draw.rect(surface, (28, 20, 24) if is_active else (12, 18, 24), tab_rect, border_radius=4)
            pygame.draw.rect(surface, COLOR_RED if is_active else (35, 30, 40), tab_rect, width=1, border_radius=4)
            t_col = COLOR_WHITE if is_active else COLOR_MUTED
            t_surf = font_body.render(label, True, t_col)
            surface.blit(t_surf, t_surf.get_rect(center=tab_rect.center))
            self._register_click(tab_rect, lambda tid=tab_id: setattr(self, "tab", tid))

        content_box = pygame.Rect(modal_x + 24, modal_y + 98, modal_w - 48, 480)
        pygame.draw.rect(surface, (16, 20, 30), content_box, border_radius=6)
        pygame.draw.rect(surface, (32, 30, 42), content_box, width=1, border_radius=6)

        if self.tab == "dashboard":
            self._draw_dashboard(surface, content_box, font_title, font_body)
        elif self.tab == "network":
            self._draw_network(surface, content_box, font_title, font_body)
        elif self.tab == "sandbox":
            self._draw_sandbox(surface, content_box, font_title, font_body)
        elif self.tab == "backup":
            self._draw_backup(surface, content_box, font_title, font_body)

    def _draw_dashboard(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("THÔNG BÁO TÌNH HUỐNG KHẨN CẤP (INCIDENT DASHBOARD)", True, COLOR_RED), (box.x + 24, box.y + 16))

        y = box.y + 46
        for k, v in self.incident_data.items():
            surface.blit(f_title.render(f"{k.upper()}:", True, COLOR_MUTED), (box.x + 30, y))
            surface.blit(f_title.render(v, True, COLOR_RED if "CRITICAL" in v or "Kế Toán" in v else COLOR_WHITE), (box.x + 240, y))
            y += 30

        pygame.draw.line(surface, (45, 30, 40), (box.x + 20, y + 6), (box.right - 20, y + 6), 1)
        y += 18

        surface.blit(f_body.render("DÒNG THỜI GIAN LÂY LAN CỦA MÃ ĐỘC (ALERT TIMELINE):", True, COLOR_AMBER), (box.x + 30, y))
        y += 26
        for t, desc, lvl in self.timeline:
            col = COLOR_RED if lvl == "CRITICAL" else COLOR_AMBER
            surface.blit(f_body.render(t, True, COLOR_CYAN), (box.x + 30, y))
            surface.blit(f_body.render(desc, True, col), (box.x + 120, y))
            y += 23

        # Button to Network Isolation
        btn_next = pygame.Rect(box.right - 240, box.bottom - 42, 220, 32)
        pygame.draw.rect(surface, (36, 18, 24), btn_next, border_radius=4)
        pygame.draw.rect(surface, COLOR_RED, btn_next, width=1, border_radius=4)
        b_txt = f_body.render("Sang Cô Lập Mạng ▶", True, COLOR_RED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_next.center))
        self._register_click(btn_next, lambda: setattr(self, "tab", "network"))

        hint = f_body.render("⚠️ Hãy sang Tab 2 ngắt kết nối máy trạm trước khi mã độc chạm tới CSDL!", True, COLOR_AMBER)
        surface.blit(hint, (box.x + 20, box.bottom - 32))

    def _draw_network(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("SƠ ĐỒ PHÂN ĐOẠN MẠNG & CÔ LẬP CỔNG SWITCH (NETWORK ISOLATION)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        vlans = [
            ("VLAN 10: Kế toán (Accounting)", "Host ACC-WS-021 (Port Gi0/12) — ĐANG BỊ NHIỄM RANSOMWARE!", COLOR_RED),
            ("VLAN 20: Hành chính (Administration)", "32 máy trạm hoạt động bình thường", COLOR_GREEN),
            ("VLAN 30: Máy chủ & CSDL (Server Farm)", "CẢNH BÁO: HỆ THỐNG CỐT LÕI — TUYỆT ĐỐI KHÔNG NGẮT!", COLOR_AMBER),
            ("VLAN 40: Mạng khách (Guest Wi-Fi)", "Đã cách ly độc lập", COLOR_MUTED)
        ]
        y = box.y + 50
        for v_name, status, col in vlans:
            card = pygame.Rect(box.x + 24, y, box.w - 48, 64)
            pygame.draw.rect(surface, (20, 24, 34), card, border_radius=4)
            pygame.draw.rect(surface, (35, 38, 50), card, width=1, border_radius=4)
            pygame.draw.line(surface, col, (card.x, card.y), (card.x, card.bottom), 4)

            surface.blit(f_title.render(v_name, True, COLOR_WHITE), (card.x + 16, card.y + 10))
            surface.blit(f_body.render(status, True, col), (card.x + 16, card.y + 36))
            y += 72

        # Isolate button (Widened to 680px centered so label fits cleanly without overflow)
        btn_w = 680
        btn = pygame.Rect(box.x + (box.w - btn_w) // 2, box.bottom - 65, btn_w, 44)
        is_i = self.is_host_isolated
        pygame.draw.rect(surface, (20, 45, 25) if is_i else (60, 20, 20), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if is_i else COLOR_RED, btn, width=1, border_radius=4)
        lbl = "✓ ĐÃ CÔ LẬP MÁY TRẠM KHỎI PHÂN ĐOẠN VLAN 10" if is_i else "CÔ LẬP MÁY TRẠM BỊ NHIỄM (PORT Gi0/12) [SPACE]"
        t = f_title.render(lbl, True, COLOR_GREEN if is_i else COLOR_WHITE)
        surface.blit(t, t.get_rect(center=btn.center))
        self._register_click(btn, self.isolate_host)

    def _draw_sandbox(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("PHÂN TÍCH TỆP THỰC THI & CÂY TIẾN TRÌNH ĐỘC HẠI (MALWARE SANDBOX)", True, COLOR_RED), (box.x + 24, box.y + 16))

        info = [
            ("TÊN TỆP TIN:", "Invoice_Q4.pdf.exe [ĐUÔI KÉP NGUY HIỂM]"),
            ("LOẠI TỆP:", "PE32+ executable (GUI) x86-64, Windows Subsystem"),
            ("SHA-256 HASH:", "9f2a7b8c...4d81c9a0 (Trùng mẫu LockBit 3.0 Dropper)"),
            ("CÂY TIẾN TRÌNH:", "explorer.exe → cmd.exe → vssadmin.exe delete shadows"),
            ("HÀNH VI:", "Gọi lệnh vssadmin xóa Shadow Copies ngăn khôi phục!")
        ]
        y = box.y + 50
        for l, v in info:
            surface.blit(f_title.render(l, True, COLOR_CYAN), (box.x + 30, y))
            surface.blit(f_body.render(v, True, COLOR_RED if "vssadmin" in v or "LockBit" in v or ".exe" in v else COLOR_WHITE), (box.x + 225, y))
            y += 40

        # Action Kill/Quarantine button (Widened to 680px centered so label fits cleanly without overflow)
        btn_w = 680
        btn = pygame.Rect(box.x + (box.w - btn_w) // 2, box.bottom - 65, btn_w, 44)
        is_q = (self.is_process_killed and self.is_quarantined)
        pygame.draw.rect(surface, (20, 45, 25) if is_q else (60, 20, 20), btn, border_radius=4)
        pygame.draw.rect(surface, COLOR_GREEN if is_q else COLOR_RED, btn, width=1, border_radius=4)
        lbl = "✓ ĐÃ TIÊU DIỆT TIẾN TRÌNH & CÁCH LY TỆP THÀNH CÔNG" if is_q else "DIỆT TIẾN TRÌNH & CÁCH LY MÃ ĐỘC [SPACE]"
        t = f_title.render(lbl, True, COLOR_GREEN if is_q else COLOR_WHITE)
        surface.blit(t, t.get_rect(center=btn.center))
        self._register_click(btn, self.quarantine_file)

    def _draw_backup(self, surface: pygame.Surface, box: pygame.Rect, f_title: pygame.font.Font, f_body: pygame.font.Font):
        surface.blit(f_title.render("THẨM ĐỊNH TÍNH TOÀN VẸN VÀ KHÔI PHỤC SAO LƯU (BACKUP RECOVERY)", True, COLOR_CYAN), (box.x + 24, box.y + 16))

        y = box.y + 50
        for i, bk in enumerate(self.backups):
            r = pygame.Rect(box.x + 24, y, box.w - 48, 68)
            is_sel = (self.selected_backup_id == bk["id"])
            pygame.draw.rect(surface, (24, 36, 52) if is_sel else (16, 22, 32), r, border_radius=4)
            border_c = COLOR_GREEN if bk["is_clean"] else COLOR_RED
            pygame.draw.rect(surface, border_c if is_sel else (30, 40, 56), r, width=1, border_radius=4)

            surface.blit(f_title.render(f"[{i+1}] {bk['id']}  ·  {bk['time']} ({bk['type']})", True, COLOR_WHITE), (r.x + 16, r.y + 12))
            surface.blit(f_body.render(bk["status"], True, border_c), (r.x + 16, r.y + 38))
            self._register_click(r, lambda b_id=bk["id"]: self.select_backup(b_id))
            y += 78

        # Score & Summary
        res_box = pygame.Rect(box.x + 24, box.y + 295, box.w - 48, 75)
        pygame.draw.rect(surface, (20, 26, 38), res_box, border_radius=6)
        surface.blit(f_body.render(f"Trạng thái: Cô lập={self.is_host_isolated} | Diệt mã độc={self.is_process_killed} | Backup={self.selected_backup_id or 'Chưa chọn'}", True, COLOR_WHITE), (res_box.x + 16, res_box.y + 12))

        if self.submitted:
            surface.blit(f_title.render(f"ĐIỂM ĐÁNH GIÁ: {self.score}/100  ·  XẾP HẠNG: {self.score_rank}", True, COLOR_GREEN if self.score >= 80 else COLOR_AMBER), (res_box.x + 16, res_box.y + 40))
        else:
            surface.blit(f_body.render("Phân tích các bản sao lưu, lựa chọn bản sao lưu an toàn tối ưu rồi nhấn nút khôi phục [ENTER].", True, COLOR_MUTED), (res_box.x + 16, res_box.y + 40))

        # Restore & Finalize button (Widened to 740px centered so label fits cleanly without overflow)
        btn_w = 740
        btn_res = pygame.Rect(box.x + (box.w - btn_w) // 2, box.y + 385, btn_w, 50)
        can_res = bool(self.selected_backup_id and not self.submitted)
        pygame.draw.rect(surface, (0, 110, 140) if (can_res or self.submitted) else (25, 30, 40), btn_res, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if self.submitted else (COLOR_CYAN if can_res else (35, 45, 60)), btn_res, width=2, border_radius=6)
        lbl = "ĐÃ HOÀN TẤT · BẤM ĐỂ ĐÓNG [ENTER]" if self.submitted else "KHÔI PHỤC SAO LƯU SẠCH & THU THẬP BẰNG CHỨNG [ENTER]"
        b_txt = f_title.render(lbl, True, COLOR_WHITE if (can_res or self.submitted) else COLOR_MUTED)
        surface.blit(b_txt, b_txt.get_rect(center=btn_res.center))

        if can_res:
            self._register_click(btn_res, lambda: (self.verify_and_restore(), self.finalize_incident_response()))
        elif self.submitted:
            self._register_click(btn_res, self.close)


# Re-export alias for CD-05
IncidentResponseConsole = MalwareSandbox
