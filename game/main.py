from __future__ import annotations

import asyncio
import json
import os
import sys
import time
import types
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

# Ensure 'game' package is resolvable under both Desktop and Pygbag WebAssembly runtime
if "game" not in sys.modules:
    game_pkg = types.ModuleType("game")
    game_pkg.__path__ = [str(ROOT)]
    game_pkg.__file__ = str(ROOT / "__init__.py")
    sys.modules["game"] = game_pkg
else:
    game_pkg = sys.modules["game"]
    if not hasattr(game_pkg, "__path__") or not game_pkg.__path__:
        game_pkg.__path__ = [str(ROOT)]
    elif str(ROOT) not in game_pkg.__path__:
        game_pkg.__path__.append(str(ROOT))

import pygame

try:
    from game.api import ApiClient, ApiError, get_clipboard_text
except ImportError:
    from api import ApiClient, ApiError, get_clipboard_text
try:
    from game.rules import security_rank
except ImportError:
    from rules import security_rank
from ui import (AMBER, BASE, CYAN, GREEN, H, LINE, MUTED, PANEL, PANEL_ALT, RED,
                VOID, W, WHITE, background, button, draw_text, hud, meter, panel, paragraph)

TITLE = "CYBERGUARD: DIGITAL DEFENSE"

STARTUP_INITIALIZING = "INITIALIZING"
STARTUP_CHECKING_BACKEND = "CHECKING_BACKEND"
STARTUP_CHECKING_AUTH = "CHECKING_AUTH"
STARTUP_UNAUTHENTICATED = "UNAUTHENTICATED"
STARTUP_AUTHENTICATED = "AUTHENTICATED"
STARTUP_INITIALIZATION_ERROR = "INITIALIZATION_ERROR"


def display_flags(platform_name=None):
    """Pygbag scales fixed-size displays; browser RESIZABLE modes are unreliable."""
    platform_name = platform_name or sys.platform
    return 0 if platform_name == "emscripten" else pygame.RESIZABLE


class CyberGuard:
    def __init__(self):
        pygame.init()
        pygame.key.start_text_input()
        pygame.display.set_caption(TITLE)
        self.display = pygame.display.set_mode((W, H), display_flags(sys.platform))
        self.canvas = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.api = ApiClient()
        self.assets = {}
        for key, filename in (("logo", "shield_logo.png"), ("linh", "linh_mentor.png"),
                              ("background", "command_center_background.png")):
            try:
                self.assets[key] = pygame.image.load(str(ROOT / filename)).convert_alpha()
            except (pygame.error, OSError):
                self.assets[key] = None
        self.scene = "splash"
        self.scene_since = time.monotonic()
        self.startup_state = STARTUP_INITIALIZING
        self.startup_error = ""
        self.startup_status = "ĐANG KHỞI TẠO MÔI TRƯỜNG PHÒNG THỦ..."
        self.startup_task_started = False
        self.user = None
        self.campaigns = []
        self.selected_campaign = None
        self.session = None
        self.scenario = None
        self.pending_result = None
        self.evidence_details = {}
        self.active_app = "NexaMail"
        self.open_apps = {"NexaMail"}
        self.user_fields = {"email": "", "password": "", "display_name": ""}
        self.active_field = "email"
        self.register_mode = False
        self.busy = False
        self.notice = ""
        self.notice_error = False
        self.controls = []
        self.focus_index = 0
        self.scanlines = True
        self.fullscreen = False
        self.admin_data = None
        self.admin_tab = "analytics"
        self.admin_page = 0
        self.tutorial_tab = 0
        self.last_campaigns_refresh = 0
        self.rpg_scene = None
        self.field_selected_all = False
        self.last_activity_time = time.time()
        self.keepalive_task_started = False
        try:
            pygame.key.set_repeat(300, 35)
        except Exception:
            pass

    @property
    def display_name(self):
        return self.user["display_name"] if self.user else "GUEST"

    @property
    def score(self):
        if self.pending_result:
            return int(self.pending_result.get("score", 0))
        if self.session and self.session.get("score"):
            return int(self.session.get("score", 0))
        if self.campaigns:
            return max((int(c.get("best_score", 0)) for c in self.campaigns), default=0)
        return 0

    @property
    def rank(self):
        if self.pending_result:
            return self.pending_result.get("rank", "—")
        if self.session and self.session.get("rank"):
            return self.session.get("rank", "—")
        sc = self.score
        if sc > 0:
            return security_rank(sc)
        return "—"

    def add_button(self, rect, label, callback, enabled=True, accent=CYAN, size=16, align_left=False, selected=False):
        index = len(self.controls)
        selected = selected or index == self.focus_index
        button(self.canvas, rect, label, self.logical_mouse(), enabled=enabled, accent=accent,
               selected=selected, size=size, align_left=align_left)
        self.controls.append((pygame.Rect(rect), callback if enabled else None))

    def add_control(self, rect, callback):
        self.controls.append((pygame.Rect(rect), callback))

    def add_field(self, rect, key, label, placeholder, masked=False):
        rect = pygame.Rect(rect)
        selected = self.active_field == key
        is_all_selected = selected and getattr(self, "field_selected_all", False)
        panel(self.canvas, rect, (7, 14, 29), CYAN if selected else (48, 71, 92), cut=6, active=selected)
        draw_text(self.canvas, label.upper(), rect.x+13, rect.y+7, 10, MUTED, True, mono=True)
        value = self.user_fields[key]
        shown = "•" * len(value) if masked else value

        # Visual highlight when text is "bôi đen" (selected all)
        if is_all_selected and value:
            tw = max(12, len(shown) * 9 + 8)
            sel_w = min(tw, rect.w - 52)
            sel_box = pygame.Rect(rect.x + 11, rect.y + 24, sel_w, 24)
            pygame.draw.rect(self.canvas, (20, 80, 150), sel_box, border_radius=3)
            pygame.draw.rect(self.canvas, CYAN, sel_box, width=1, border_radius=3)
            draw_text(self.canvas, shown, rect.x+13, rect.y+27, 15, WHITE)
        else:
            draw_text(self.canvas, shown or placeholder, rect.x+13, rect.y+27, 15, WHITE if value else (83, 104, 124))

        # Field click handler
        def _activate(k=key, lbl=label):
            self.active_field = k
            self.field_selected_all = False
            # Check if running on mobile browser (touchscreen)
            if sys.platform == "emscripten" or os.name == "emscripten":
                try:
                    import platform
                    is_touch = bool(platform.window.eval(
                        "('ontouchstart' in window) || (navigator.maxTouchPoints > 0) || /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent)"
                    ))
                    if is_touch:
                        cur = self.user_fields[k]
                        prompt_msg = f"Nhập {lbl}:"
                        val = platform.window.prompt(prompt_msg, cur)
                        if val is not None:
                            limit = 128 if k == "password" else 64
                            self.user_fields[k] = (str(val).strip() if k != "password" else str(val))[:limit]
                except Exception:
                    pass
        self.controls.append((rect, _activate))

        # Mobile input trigger button [⌨]
        kb_x = rect.right - 36 if not (selected and value) else rect.right - 68
        kb_rect = pygame.Rect(kb_x, rect.y + 12, 28, 32)
        draw_text(self.canvas, "⌨", kb_rect.centerx, kb_rect.centery, 13, CYAN if selected else MUTED, align="center")
        def _prompt_mobile(k=key, lbl=label):
            self.active_field = k
            self.field_selected_all = False
            if sys.platform == "emscripten" or os.name == "emscripten":
                try:
                    import platform
                    cur = self.user_fields[k]
                    val = platform.window.prompt(f"Nhập {lbl}:", cur)
                    if val is not None:
                        limit = 128 if k == "password" else 64
                        self.user_fields[k] = (str(val).strip() if k != "password" else str(val))[:limit]
                except Exception:
                    pass
        self.controls.append((kb_rect, _prompt_mobile))

        # Clear button [✕] - appended AFTER rect so reversed(controls) checks it FIRST
        if selected and value:
            clear_rect = pygame.Rect(rect.right - 36, rect.y + 12, 28, 32)
            draw_text(self.canvas, "✕", clear_rect.centerx, clear_rect.centery, 13, AMBER, align="center")
            def _clear(k=key):
                self.user_fields[k] = ""
                self.field_selected_all = False
            self.controls.append((clear_rect, _clear))

    def logical_mouse(self, position=None):
        mx, my = position if position is not None else pygame.mouse.get_pos()
        dw, dh = self.display.get_size()
        scale = min(dw / W, dh / H)
        offset_x = (dw - W*scale) / 2
        offset_y = (dh - H*scale) / 2
        return ((mx-offset_x)/scale, (my-offset_y)/scale)

    def run_async(self, awaitable):
        if self.busy:
            awaitable.close()
            return
        self.busy = True
        self.notice = "ĐANG KẾT NỐI MÁY CHỦ..."
        self.notice_error = False
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self._run_request(awaitable))
        except RuntimeError:
            try:
                awaitable.close()
            except Exception:
                pass
            self.busy = False

    async def _run_request(self, awaitable):
        try:
            await awaitable
        except ApiError as error:
            self.notice = str(error)
            self.notice_error = True
        except Exception as error:
            self.notice = f"Không thể hoàn tất thao tác: {error}"
            self.notice_error = True
        finally:
            self.busy = False

    async def run_startup_sequence(self):
        self.startup_state = STARTUP_INITIALIZING
        self.startup_status = "ĐANG KHỞI TẠO HỆ THỐNG AN NINH..."
        self.startup_error = ""
        self.notice = ""
        self.notice_error = False
        self.scene = "splash"
        self.scene_since = time.monotonic()
        await asyncio.sleep(0.3)

        # 1. CHECKING_BACKEND
        self.startup_state = STARTUP_CHECKING_BACKEND
        self.startup_status = "KIỂM TRA KẾT NỐI MÁY CHỦ BẢO MẬT (API)..."
        try:
            health = await self.api.check_health(timeout=5.0)
            if not isinstance(health, dict) or health.get("status") != "ok":
                raise ApiError(f"Phản hồi trạng thái máy chủ không hợp lệ: {health}")
        except Exception as error:
            self.startup_state = STARTUP_INITIALIZATION_ERROR
            self.startup_error = f"Không thể kết nối đến máy chủ API ({self.api.base_url}).\nChi tiết: {error}"
            self.scene = "startup_error"
            return

        # 2. CHECKING_AUTH
        self.startup_state = STARTUP_CHECKING_AUTH
        self.startup_status = "KIỂM TRA PHIÊN LÀM VIỆC..."
        saved_token = self.api.load_token()
        if saved_token:
            self.api.token = saved_token
            try:
                user_info = await self.api.request("GET", "/users/me", timeout=5.0)
                self.user = user_info
                self.campaigns = await self.api.request("GET", "/campaigns", timeout=5.0)
                self.startup_state = STARTUP_AUTHENTICATED
                self.startup_status = "XÁC THỰC THÀNH CÔNG · ĐANG VÀO TRUNG TÂM SOC..."
                self.notice = "PHIÊN LÀM VIỆC ĐÃ ĐƯỢC KHÔI PHỤC"
                self.notice_error = False
                await asyncio.sleep(0.2)
                self.scene = "menu"
                return
            except Exception:
                self.api.clear_token()
                self.api.token = None
                self.user = None
                self.notice = "Phiên làm việc trước đó đã hết hạn. Vui lòng đăng nhập lại."
                self.notice_error = False

        # 3. UNAUTHENTICATED
        self.startup_state = STARTUP_UNAUTHENTICATED
        self.startup_status = "CHƯA ĐĂNG NHẬP"
        self.scene = "login"

    def toggle_register_mode(self):
        self.register_mode = not self.register_mode
        self.user_fields["password"] = ""
        self.notice = ""
        self.notice_error = False
        if self.register_mode:
            self.active_field = "display_name"
        else:
            self.active_field = "email"

    async def authenticate(self):
        email, password = self.user_fields["email"].strip(), self.user_fields["password"]
        if self.register_mode:
            name = self.user_fields["display_name"].strip()
            if not name or len(name) < 2:
                raise ApiError("Mật danh phải có tối thiểu 2 ký tự")
            if not email or "@" not in email:
                raise ApiError("Vui lòng nhập email hợp lệ (ví dụ: user@nexatech.vn)")
            if len(password) < 12:
                raise ApiError("Mật khẩu phải có tối thiểu 12 ký tự")
            response = await self.api.request("POST", "/auth/register", {
                "email": email, "password": password, "display_name": name,
            })
        else:
            if not email or not password:
                raise ApiError("Vui lòng nhập tài khoản (email hoặc mật danh) và mật khẩu")
            response = await self.api.request("POST", "/auth/login", {"email": email, "password": password})
        self.api.save_token(response["access_token"])
        self.user = response["user"]
        self.campaigns = await self.api.request("GET", "/campaigns")
        self.notice = "ĐÃ XÁC THỰC · KẾT NỐI AN TOÀN"
        self.notice_error = False
        self.startup_state = STARTUP_AUTHENTICATED
        self.scene = "menu"

    def record_activity(self):
        """Record player gameplay activity (movement, keypress, click, decision)."""
        self.last_activity_time = time.time()

    async def session_keepalive_loop(self):
        """Continuous background task: automatically refreshes the session as long as the user is active."""
        while True:
            try:
                await asyncio.sleep(60)
                if not getattr(self, "api", None) or not self.api.token or not self.user:
                    continue
                # Determine idle duration (allow active gameplay session to persist up to 24h idle)
                idle_seconds = time.time() - getattr(self, "last_activity_time", time.time())
                if idle_seconds < 86400:
                    try:
                        res = await self.api.request("POST", "/auth/heartbeat", timeout=5.0)
                        if res and "access_token" in res:
                            self.api.save_token(res["access_token"])
                    except Exception:
                        # Graceful retry on next cycle - never disrupt gameplay for momentary hiccups
                        pass
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(10)

    async def refresh_campaigns(self):
        self.campaigns = await self.api.request("GET", "/campaigns")
        self.last_campaigns_refresh = time.monotonic()

    async def start_campaign(self):
        if not self.selected_campaign:
            raise ApiError("Hãy chọn một chiến dịch")
        self.session = await self.api.request("POST", "/sessions", {"campaign_id": self.selected_campaign["id"]})
        self.scenario = self.session["scenario"]
        self.evidence_details = {}
        self.open_apps = {"NexaMail"}
        self.active_app = "NexaMail"
        self.pending_result = None
        self.scene = "briefing"

    async def inspect_clue(self, clue):
        details = await self.api.request("POST", f"/sessions/{self.session['id']}/inspect/{clue['id']}")
        self.evidence_details[clue["id"]] = details
        self.session["inspected"] = details["inspected"]
        self.notice = "BẰNG CHỨNG ĐÃ LƯU VÀO HỒ SƠ"
        self.notice_error = False

    async def choose_action(self, action):
        result = await self.api.request("POST", f"/sessions/{self.session['id']}/decision", {
            "choice_id": action["id"],
        }, headers={"Idempotency-Key": str(uuid.uuid4())})
        self.pending_result = result
        self.session.update({"score": result["score"], "rank": result["rank"], "scores": result["scores"],
                             "risk": result["risk_score"], "mistakes": result["mistakes"],
                             "completed": result["completed"], "final_score": result["score"] if result["completed"] else None})
        self.scenario = result.get("scenario")
        self.scene = "feedback"

    async def load_profile(self):
        self.profile_data = await self.api.request("GET", "/profile")
        self.leaderboard_data = await self.api.request("GET", "/leaderboard")
        self.scene = "profile"

    async def load_admin(self):
        try:
            self.admin_data = await self.api.request("GET", "/admin/analytics")
        except ApiError as error:
            if error.status == 403:
                self.admin_data = None
                self.scene = "admin"
                return
            raise
        self.admin_users = await self.api.request("GET", "/admin/users")
        self.admin_campaigns = await self.api.request("GET", "/admin/campaigns")
        self.admin_scenarios = await self.api.request("GET", "/admin/scenarios")
        self.scene = "admin"

    async def admin_toggle(self, kind, item_id, active):
        if kind == "campaign":
            await self.api.request("PATCH", f"/admin/campaigns/{item_id}/active?active={str(not active).lower()}")
        elif kind == "scenario":
            await self.api.request("PATCH", f"/admin/scenarios/{item_id}/enabled?enabled={str(not active).lower()}")
        elif kind == "user":
            await self.api.request("PATCH", f"/admin/users/{item_id}/active?active={str(not active).lower()}")
        await self.load_admin()

    def back(self):
        route = {"login": "splash", "menu": "campaigns", "campaigns": "menu", "briefing": "campaigns",
                 "simulation": "briefing", "decision": "simulation", "feedback": "simulation",
                 "results": "campaigns", "profile": "menu", "admin": "menu", "settings": "menu",
                 "rpg": "campaigns"}
        target = route.get(self.scene)
        if target:
            self.scene = target

    def handle_key(self, event):
        if event.key == pygame.K_F11:
            self.toggle_fullscreen()
            return
        if event.key == pygame.K_ESCAPE:
            self.back()
            return
        if self.scene == "login" and self.active_field:
            mods = pygame.key.get_mods() | getattr(event, "mod", 0)
            is_ctrl = bool(mods & (pygame.KMOD_CTRL | pygame.KMOD_META))

            # 1. Select All (Ctrl+A / Cmd+A)
            if is_ctrl and event.key == pygame.K_a:
                if self.user_fields[self.active_field]:
                    self.field_selected_all = True
                return

            # 2. Paste (Ctrl+V / Cmd+V)
            elif is_ctrl and event.key == pygame.K_v:
                pasted = get_clipboard_text()
                if pasted:
                    limit = 128 if self.active_field == "password" else 64
                    clean_paste = "".join(ch for ch in pasted if ch not in "\r\n\t")
                    if getattr(self, "field_selected_all", False):
                        self.user_fields[self.active_field] = clean_paste[:limit]
                        self.field_selected_all = False
                    else:
                        cur = self.user_fields[self.active_field]
                        self.user_fields[self.active_field] = (cur + clean_paste)[:limit]
                return

            # 3. Backspace
            elif event.key == pygame.K_BACKSPACE:
                if getattr(self, "field_selected_all", False):
                    self.user_fields[self.active_field] = ""
                    self.field_selected_all = False
                elif is_ctrl:
                    self.user_fields[self.active_field] = ""
                else:
                    self.user_fields[self.active_field] = self.user_fields[self.active_field][:-1]
                return

            # 4. Delete
            elif event.key == pygame.K_DELETE:
                self.user_fields[self.active_field] = ""
                self.field_selected_all = False
                return

            # 5. Return / Enter
            elif event.key == pygame.K_RETURN:
                self.field_selected_all = False
                if self.register_mode:
                    if self.active_field == "display_name":
                        self.active_field = "email"
                    elif self.active_field == "email":
                        self.active_field = "password"
                    else:
                        self.run_async(self.authenticate())
                else:
                    if self.active_field == "email":
                        self.active_field = "password"
                    else:
                        self.run_async(self.authenticate())
                return

            # 6. Tab
            elif event.key == pygame.K_TAB:
                self.field_selected_all = False
                if self.register_mode:
                    order = ["display_name", "email", "password"]
                    idx = order.index(self.active_field) if self.active_field in order else 0
                    self.active_field = order[(idx + 1) % len(order)]
                else:
                    self.active_field = "password" if self.active_field == "email" else "email"
                return
            return
        if event.key in (pygame.K_TAB, pygame.K_DOWN, pygame.K_RIGHT):
            self.focus_index = (self.focus_index + 1) % max(1, len(self.controls))
        elif event.key in (pygame.K_UP, pygame.K_LEFT):
            self.focus_index = (self.focus_index - 1) % max(1, len(self.controls))
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.controls:
            _, callback = self.controls[self.focus_index % len(self.controls)]
            if callback:
                try:
                    callback()
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    self.notice = f"Thao tác không thành công: {e}"
                    self.notice_error = True

    def start_rpg_mode(self):
        try:
            from game.rpg.scene import RPGScene
            cid = self.selected_campaign.get("id", "phishing") if self.selected_campaign else "phishing"

            def _on_rpg_complete(res):
                async def _submit():
                    try:
                        choice_id = res["action"].get("id", f"{cid}-01-review")
                        clues = list(self.rpg_scene.evidence_board.evidence_items.keys()) if self.rpg_scene else []
                        await self.api.request("POST", "/sessions/rpg/complete", {
                            "campaign_id": cid,
                            "choice_id": choice_id,
                            "score": int(res["score"]),
                            "rank": str(res["rank"]),
                            "scores": res["scores"],
                            "clues_inspected": clues,
                            "risk": int(res.get("risk_score", 0)),
                            "mistakes": 0 if res["rank"] in ("S", "A") else 1
                        })
                        await self.refresh_campaigns()
                        self.notice = f"ĐÃ LƯU TIẾN ĐỘ VÀO HỒ SƠ: {res['score']} ĐIỂM (HẠNG {res['rank']})"
                        self.notice_error = False
                    except Exception as e:
                        import traceback
                        traceback.print_exc()
                        self.notice = f"Không thể lưu kết quả RPG lên máy chủ: {e}"
                        self.notice_error = True
                self.run_async(_submit())

            def _on_rpg_return():
                self.scene = "campaigns"
                async def _refresh_and_advance():
                    await self.refresh_campaigns()
                    # Tự động chọn chiến dịch tiếp theo đã mở khóa nhưng chưa hoàn thành
                    for camp in (self.campaigns or []):
                        if camp.get("unlocked") and not camp.get("completed"):
                            self.selected_campaign = camp
                            break
                self.run_async(_refresh_and_advance())

            self.rpg_scene = RPGScene(
                api_client=self.api,
                campaign_id=cid,
                on_return_menu=_on_rpg_return,
                on_mission_completed=_on_rpg_complete
            )
            self.scene = "rpg"
            self.notice = "ĐÃ VÀO CHẾ ĐỘ NHẬP VAI 2D RPG"
            self.notice_error = False
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.notice = f"Không thể vào RPG 2D: {e}"
            self.notice_error = True

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False

        # Keepalive: record activity on user interaction
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.TEXTINPUT):
            self.record_activity()
        elif event.type == pygame.MOUSEMOTION and hasattr(event, "rel"):
            if abs(event.rel[0]) > 2 or abs(event.rel[1]) > 2:
                self.record_activity()

        if self.scene == "rpg" and self.rpg_scene:
            try:
                if hasattr(event, "pos"):
                    logical_pos = self.logical_mouse(event.pos)
                    ev_dict = event.__dict__.copy()
                    ev_dict["pos"] = logical_pos
                    event = pygame.event.Event(event.type, ev_dict)
                if self.rpg_scene.handle_event(event):
                    return True
            except Exception as e:
                import traceback
                traceback.print_exc()
                self.notice = f"Lỗi sự kiện RPG: {e}"
                self.notice_error = True
        if event.type == pygame.VIDEORESIZE and not self.fullscreen and display_flags(sys.platform):
            self.display = pygame.display.set_mode((max(640, event.w), max(360, event.h)), pygame.RESIZABLE)
        elif event.type == pygame.KEYDOWN:
            self.handle_key(event)
        elif event.type == pygame.TEXTINPUT and self.scene == "login" and self.active_field:
            limit = 128 if self.active_field == "password" else 64
            if getattr(self, "field_selected_all", False):
                self.user_fields[self.active_field] = event.text[:limit]
                self.field_selected_all = False
            elif len(self.user_fields[self.active_field]) < limit:
                self.user_fields[self.active_field] += event.text
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = self.logical_mouse(event.pos)
            for rect, callback in reversed(self.controls):
                if rect.collidepoint(pos) and callback:
                    try:
                        callback()
                    except Exception as e:
                        import traceback
                        traceback.print_exc()
                        self.notice = f"Thao tác không thành công: {e}"
                        self.notice_error = True
                    break
        return True

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN) if self.fullscreen else pygame.display.set_mode((W, H), display_flags(sys.platform))

    def draw_base(self, title, cinematic=False):
        background(self.canvas, self.assets.get("background") if cinematic else None, self.scanlines)
        hud(self.canvas, title, self.display_name, self.score, self.rank)
        draw_text(self.canvas, "NEXATECH // INTERNAL SIMULATION", 26, 692, 10, MUTED, True, mono=True)
        draw_text(self.canvas, "16:9  ·  F11 FULLSCREEN  ·  ESC BACK", 1254, 692, 10, MUTED, True, mono=True, align="topright")

    def draw_notice(self):
        if self.notice:
            color = RED if self.notice_error else (AMBER if self.busy else GREEN)
            rect = pygame.Rect(330, 648, 620, 31)
            panel(self.canvas, rect, (8, 18, 33), color, cut=5)
            draw_text(self.canvas, self.notice[:94], rect.centerx, rect.centery, 12, color, True, mono=True, align="center")

    def draw_splash(self):
        background(self.canvas, self.assets.get("background"), self.scanlines)
        logo = self.assets.get("logo")
        if logo:
            icon = pygame.transform.smoothscale(logo, (142, 142))
            self.canvas.blit(icon, (569, 112))
        panel(self.canvas, (320, 265, 640, 270), (8, 17, 33), CYAN, cut=16, active=True)
        draw_text(self.canvas, "CYBERGUARD", 640, 310, 43, WHITE, True, align="midtop")
        draw_text(self.canvas, "DIGITAL DEFENSE", 640, 365, 23, CYAN, True, mono=True, align="midtop")
        draw_text(self.canvas, "NEXATECH SECURITY OPERATIONS CENTER", 640, 413, 12, MUTED, True, mono=True, align="midtop")
        meter(self.canvas, (400, 470, 480, 10), min(100, int((time.monotonic()-self.scene_since)*80)), CYAN)
        draw_text(self.canvas, self.startup_status, 640, 492, 11, MUTED, mono=True, align="midtop")
        self.add_button((528, 546, 224, 36), "BỎ QUA GIỚI THIỆU",
                        lambda: setattr(self, "scene", "login" if self.startup_state == STARTUP_UNAUTHENTICATED else "menu"), size=10)

    def draw_startup_error(self):
        self.draw_base("01 / KHỞI TẠO THẤT BẠI", cinematic=True)
        panel(self.canvas, (260, 130, 760, 460), (14, 20, 36), RED, cut=16, active=True)
        draw_text(self.canvas, "MÁY CHỦ BẢO MẬT KHÔNG PHẢN HỒI", 640, 165, 24, WHITE, True, align="midtop")
        draw_text(self.canvas, "TRẠNG THÁI: INITIALIZATION_ERROR", 640, 205, 12, RED, True, mono=True, align="midtop")

        panel(self.canvas, (300, 245, 680, 140), (8, 14, 26), (60, 80, 100), cut=8)
        paragraph(self.canvas, self.startup_error or "Không thể thiết lập liên kết an toàn tới API.",
                  320, 265, 640, 14, MUTED, line_height=22, max_lines=4)
        draw_text(self.canvas, f"ĐỊA CHỈ API: {self.api.base_url}", 320, 355, 11, CYAN, True, mono=True)

        self.add_button((330, 415, 290, 48), "THỬ LẠI KẾT NỐI",
                        lambda: self.run_async(self.run_startup_sequence()), accent=GREEN, size=14)
        self.add_button((660, 415, 290, 48), "CHUYỂN SANG ĐĂNG NHẬP",
                        lambda: setattr(self, "scene", "login"), accent=CYAN, size=13)

        hint = "Lưu ý: Nếu dùng máy chủ đám mây (Render Free), có thể mất 30-50s để khởi động lại (Cold Start)." if "127.0.0.1" not in self.api.base_url else "Gợi ý: Kiểm tra Backend FastAPI đang chạy trên cổng 8001 (uvicorn backend.app:app --port 8001)"
        draw_text(self.canvas, hint,
                  640, 530, 11, MUTED, mono=True, align="midtop")
        self.draw_notice()

    def draw_login(self):
        self.draw_base("02 / WORKSTATION ACCESS", cinematic=True)
        panel(self.canvas, (105, 112, 530, 506), (7, 15, 30), (0, 112, 143), cut=16, active=True)
        draw_text(self.canvas, "CỔNG XÁC THỰC SOC", 150, 145, 13, CYAN, True, mono=True)
        draw_text(self.canvas, "XÁC THỰC DANH TÍNH", 150, 178, 28, WHITE, True)
        paragraph(self.canvas, "Đăng nhập vào mạng nội bộ NexaTech để tiếp tục nhiệm vụ và lưu tiến độ an toàn. Tương thích hoàn chỉnh trên máy tính và điện thoại thông minh.", 150, 222, 425, 14, MUTED, line_height=22)
        draw_text(self.canvas, "TLS 1.3  ·  ARGON2  ·  ROLE-BASED ACCESS", 150, 310, 10, GREEN, True, mono=True)
        draw_text(self.canvas, "📱 ĐIỆN THOẠI: BẤM [⚡ VÀO NHANH] HOẶC CHẠM [⌨] ĐỂ NHẬP", 150, 480, 10, CYAN, True, mono=True)
        draw_text(self.canvas, "BẢO VỆ THÔNG TIN ĐĂNG NHẬP CỦA BẠN", 150, 538, 10, MUTED, True, mono=True)
        panel(self.canvas, (685, 112, 490, 506), (11, 21, 40), (53, 82, 101), cut=12, active=False)
        draw_text(self.canvas, "ĐĂNG KÝ TÀI KHOẢN" if self.register_mode else "ĐĂNG NHẬP", 728, 142, 20, WHITE, True)
        draw_text(self.canvas, "PLAYER ACCESS // NEXATECH ID", 728, 172, 11, MUTED, True, mono=True)

        def _quick_demo():
            self.register_mode = False
            self.user_fields["email"] = "testuser123@nexatech.vn"
            self.user_fields["password"] = "Password123456!"
            self.run_async(self.authenticate())

        def _paste_clipboard():
            p = get_clipboard_text()
            if p and self.active_field:
                limit = 128 if self.active_field == "password" else 64
                self.user_fields[self.active_field] = str(p)[:limit]

        if self.register_mode:
            yy = 196
            self.add_field((728, yy, 404, 50), "display_name", "Mật danh (Username)", "Nhập mật danh")
            yy += 60
            self.add_field((728, yy, 404, 50), "email", "Địa chỉ Email", "ten@nexatech.vn")
            yy += 60
            self.add_field((728, yy, 404, 50), "password", "Mật khẩu · tối thiểu 12 ký tự", "••••••••••••", masked=True)
            yy += 66
            self.add_button((728, yy, 404, 44), "TẠO TÀI KHOẢN MỚI",
                            lambda: self.run_async(self.authenticate()), enabled=not self.busy, accent=CYAN, size=14)
            yy += 52
            self.add_button((728, yy, 404, 38), "← QUAY LẠI ĐĂNG NHẬP",
                            self.toggle_register_mode, size=12)
        else:
            yy = 202
            self.add_field((728, yy, 404, 52), "email", "Tài khoản (Email hoặc Mật danh)", "ten@nexatech.vn hoặc mật danh")
            yy += 62
            self.add_field((728, yy, 404, 52), "password", "Mật khẩu · tối thiểu 12 ký tự", "••••••••••••", masked=True)
            yy += 64
            self.add_button((728, yy, 404, 44), "KẾT NỐI MÁY TRẠM",
                            lambda: self.run_async(self.authenticate()), enabled=not self.busy, accent=CYAN, size=14)
            yy += 50
            self.add_button((728, yy, 404, 38), "⚡ VÀO NHANH (TÀI KHOẢN MẪU)",
                            _quick_demo, enabled=not self.busy, accent=GREEN, size=13)
            yy += 44
            self.add_button((728, yy, 195, 34), "📋 DÁN CLIPBOARD",
                            _paste_clipboard, accent=AMBER, size=11)
            self.add_button((937, yy, 195, 34), "TẠO TÀI KHOẢN MỚI",
                            self.toggle_register_mode, size=11)

        draw_text(self.canvas, "API  " + self.api.base_url[:50], 728, 574, 10, MUTED, mono=True)
        self.draw_notice()

    def draw_menu(self):
        self.draw_base("03 / OPERATIONS HUB", cinematic=True)
        panel(self.canvas, (52, 105, 710, 532), (7, 16, 31), (0, 111, 141), cut=16, active=True)
        draw_text(self.canvas, "NEXATECH // SOC COMMAND", 90, 139, 13, CYAN, True, mono=True)
        draw_text(self.canvas, f"CHÀO MỪNG, {self.display_name.upper()}", 90, 183, 29, WHITE, True)
        paragraph(self.canvas, "Một số tín hiệu bất thường cần được xác minh. Chọn chiến dịch để bắt đầu điều tra; mọi hành động sẽ ảnh hưởng đến trạng thái sự cố và hồ sơ của bạn.", 90, 229, 594, 17, MUTED, line_height=27)
        if self.assets.get("linh"):
            portrait = pygame.transform.smoothscale(self.assets["linh"], (106, 106))
            self.canvas.blit(portrait, (91, 386))
            panel(self.canvas, (207, 387, 470, 106), PANEL_ALT, LINE, cut=8)
            draw_text(self.canvas, "LINH  /  SENIOR SOC ANALYST", 228, 404, 13, CYAN, True, mono=True)
            paragraph(self.canvas, "“Điều tra bằng chứng trước. Một quyết định nhỏ có thể thay đổi toàn bộ sự cố.”", 228, 432, 423, 15, WHITE, line_height=22)
        totals = f"{sum(bool(c.get('completed')) for c in self.campaigns)} / {len(self.campaigns) or 5} CHIẾN DỊCH HOÀN TẤT"
        draw_text(self.canvas, totals, 92, 543, 12, GREEN, True, mono=True)
        self.add_button((800, 130, 408, 61), "01   CHIẾN DỊCH", lambda: self.go_campaigns(), size=17, align_left=True)
        self.add_button((800, 210, 408, 61), "02   HỒ SƠ & XẾP HẠNG", lambda: self.run_async(self.load_profile()), size=15, align_left=True)
        self.add_button((800, 290, 408, 61), "03   CÀI ĐẶT & HƯỚNG DẪN", lambda: setattr(self, "scene", "settings"), size=14, align_left=True)
        self.add_button((800, 370, 408, 61), "04   BẢNG ĐIỀU KHIỂN QUẢN TRỊ", lambda: self.run_async(self.load_admin()), size=13, align_left=True)
        self.add_button((800, 450, 408, 61), "05   ĐĂNG XUẤT", self.logout, accent=AMBER, size=15, align_left=True)
        self.draw_notice()

    def logout(self):
        self.api.clear_token()
        self.api.token = None
        self.user = None
        self.session = None
        self.pending_result = None
        self.user_fields = {"email": "", "password": "", "display_name": ""}
        self.active_field = "email"
        self.startup_state = STARTUP_UNAUTHENTICATED
        self.notice = "ĐÃ ĐĂNG XUẤT AN TOÀN"
        self.notice_error = False
        self.scene = "login"

    def go_campaigns(self):
        self.scene = "campaigns"
        self.run_async(self.refresh_campaigns())

    def draw_campaigns(self):
        self.draw_base("04 / CAMPAIGN ARCHIVE")
        draw_text(self.canvas, "CHIẾN DỊCH ĐIỀU TRA", 52, 79, 26, WHITE, True)
        draw_text(self.canvas, "CHỌN HỒ SƠ  /  CHIẾN DỊCH BỊ KHÓA SẼ MỞ SAU KHI HOÀN TẤT CHIẾN DỊCH TRƯỚC", 54, 115, 11, MUTED, True, mono=True)
        colors = [CYAN, AMBER, RED, GREEN, (116, 152, 255)]
        cards = self.campaigns or [{"id": "pending", "title": "ĐANG TẢI HỒ SƠ", "code": "CD-??", "category": "SYNC", "subtitle": "Kết nối máy chủ để đọc chiến dịch", "unlocked": False, "best_score": 0, "completed": False}]
        for i, item in enumerate(cards[:5]):
            col, row = i % 2, i // 2
            x = 52 + col*395
            y = 151 + row*150
            accent = colors[i % len(colors)]
            locked = not item.get("unlocked", False)
            selected = self.selected_campaign and self.selected_campaign.get("id") == item.get("id")
            panel(self.canvas, (x, y, 375, 132), PANEL if not locked else (8, 14, 26), accent if selected else LINE, cut=10, active=bool(selected))
            draw_text(self.canvas, item.get("code", "CD-??"), x+16, y+10, 10, accent, True, mono=True)
            draw_text(self.canvas, item.get("category", "NEXATECH"), x+355, y+13, 8, MUTED, True, mono=True, align="topright")
            draw_text(self.canvas, item.get("title", ""), x+16, y+32, 14, WHITE if not locked else MUTED, True)
            paragraph(self.canvas, item.get("subtitle", ""), x+16, y+54, 338, 11, MUTED, line_height=15, max_lines=2)
            status = "HOÀN TẤT" if item.get("completed") else ("SẴN SÀNG" if not locked else "ĐANG KHÓA")
            draw_text(self.canvas, f"{status}  ·  ĐIỂM {item.get('best_score',0):03d}", x+16, y+83, 9, GREEN if item.get("completed") else accent if not locked else MUTED, True, mono=True)
            self.add_button((x+15, y+101, 344, 25), "MỞ HỒ SƠ" if not locked else "HOÀN TẤT NHIỆM VỤ TRƯỚC", lambda item=item: self.select_campaign(item),
                            enabled=not locked and not self.busy, accent=accent, size=9)
        panel(self.canvas, (858, 151, 370, 407), (8, 17, 33), (0, 80, 106), cut=10)
        draw_text(self.canvas, "TÌNH HÌNH CHIẾN DỊCH", 882, 177, 12, CYAN, True, mono=True)
        if self.selected_campaign:
            draw_text(self.canvas, self.selected_campaign["title"], 882, 216, 17, WHITE, True)
            paragraph(self.canvas, self.selected_campaign.get("story", ""), 882, 254, 315, 13, MUTED, line_height=20, max_lines=7)
            draw_text(self.canvas, "MỤC TIÊU", 882, 426, 10, AMBER, True, mono=True)
            paragraph(self.canvas, self.selected_campaign.get("objective", ""), 882, 448, 315, 12, WHITE, line_height=18, max_lines=4)
        else:
            paragraph(self.canvas, "Chọn một hồ sơ đang hoạt động để đọc bối cảnh, mục tiêu và điều kiện mở khóa.", 882, 220, 315, 14, MUTED, line_height=22)
        self.add_button((898, 573, 330, 51), "TIẾP TỤC ĐẾN BRIEFING", lambda: self.run_async(self.start_campaign()),
                        enabled=bool(self.selected_campaign and not self.busy), accent=CYAN, size=13)
        self.add_button((52, 598, 270, 42), "←  VỀ TRUNG TÂM", lambda: setattr(self, "scene", "menu"), size=12)
        self.draw_notice()

    def select_campaign(self, item):
        self.selected_campaign = item

    def draw_briefing(self):
        self.draw_base("05 / MISSION BRIEFING")
        campaign = self.selected_campaign or {}
        scenario = self.session.get("scenario", {}) if self.session else {}
        panel(self.canvas, (52, 89, 750, 535), PANEL, (0, 101, 131), cut=14, active=True)
        draw_text(self.canvas, f"{campaign.get('code','CD-00')}  /  MISSION DOSSIER", 88, 120, 12, CYAN, True, mono=True)
        draw_text(self.canvas, campaign.get("title", "NHIỆM VỤ"), 88, 158, 27, WHITE, True)
        paragraph(self.canvas, campaign.get("story", ""), 88, 213, 664, 17, WHITE, line_height=27, max_lines=5)
        draw_text(self.canvas, "MỤC TIÊU NHIỆM VỤ", 88, 369, 12, AMBER, True, mono=True)
        paragraph(self.canvas, campaign.get("objective", ""), 88, 395, 656, 15, MUTED, line_height=22, max_lines=3)
        draw_text(self.canvas, "QUY TRÌNH TÁC CHIẾN", 88, 478, 12, CYAN, True, mono=True)
        for i, label in enumerate(("Thu thập tối thiểu hai bằng chứng.", "So sánh nguồn gửi, đường dẫn và cảnh báo.", "Chọn hành động; theo dõi hậu quả và điểm CIA.")):
            draw_text(self.canvas, f"{i+1:02d}  {label}", 90, 510+i*30, 14, WHITE)
        panel(self.canvas, (831, 89, 396, 535), PANEL_ALT, LINE, cut=12)
        draw_text(self.canvas, "LINH  /  BRIEFING", 864, 112, 12, CYAN, True, mono=True)
        if self.assets.get("linh"):
            self.canvas.blit(pygame.transform.smoothscale(self.assets["linh"], (80, 80)), (864, 138))
        draw_text(self.canvas, "“Đừng mở tệp chỉ vì", 958, 150, 13, WHITE, True)
        draw_text(self.canvas, "người gửi thúc giục.”", 958, 172, 13, WHITE, True)
        paragraph(self.canvas, "Hãy kiểm tra dấu hiệu, dùng kênh xác minh độc lập và ghi nhận quyết định trong hồ sơ.", 864, 230, 335, 13, MUTED, line_height=19)
        draw_text(self.canvas, "CHỌN CHẾ ĐỘ TRẢI NGHIỆM", 864, 310, 11, AMBER, True, mono=True)
        self.add_button((864, 335, 332, 54), "🎮  BẮT ĐẦU NHẬP VAI 2D RPG", self.start_rpg_mode, accent=CYAN, size=12)
        paragraph(self.canvas, "Di chuyển trong văn phòng NexaTech, tương tác NPC, khám phá phòng ban và điều tra thực tế.", 864, 395, 332, 11, MUTED, line_height=16, max_lines=2)
        self.add_button((864, 442, 332, 48), "💻  MÁY TRẠM CỔ ĐIỂN (SIMULATION)", lambda: setattr(self, "scene", "simulation"), accent=LINE, size=11)
        paragraph(self.canvas, "Giao diện máy trạm phân tích hộp thư, web và nhật ký sự cố dạng văn bản truyền thống.", 864, 496, 332, 11, MUTED, line_height=16, max_lines=2)
        draw_text(self.canvas, "MỤC TIÊU: BÍ MẬT · TOÀN VẸN · KHẢ DỤNG", 864, 550, 10, GREEN, True, mono=True)
        self.add_button((52, 633, 232, 38), "←  VỀ CHIẾN DỊCH", lambda: setattr(self, "scene", "campaigns"), size=11)
        self.draw_notice()

    def clue_color(self, clue):
        return RED if clue.get("signal") == "CRITICAL" else AMBER if clue.get("signal") == "WARNING" else CYAN

    def app_lines(self):
        mapping = {
            "NexaMail": ("HỘP THƯ ĐẾN · 1 THƯ ĐÁNH DẤU", "Mở từng hồ sơ thư để xác minh người gửi, tiêu đề và các yêu cầu bất thường."),
            "Trình duyệt": ("NEAX // PRIVATE WEB", "Quan sát tên miền, chứng chỉ và nơi dữ liệu được gửi tới trước khi đăng nhập."),
            "Tin nhắn": ("NEXA CHAT · SOC TEAM", "Trao đổi với đồng nghiệp bằng kênh đã xác thực. Cảnh giác yêu cầu chuyển sang kênh cá nhân."),
            "Tệp": ("HỒ SƠ ĐÍNH KÈM · SANDBOX", "Tệp đang được giữ trong vùng giả lập. Không có tài liệu thật nào được mở."),
            "Bảo mật": ("NEXA SECURITY CENTER", "Nhật ký đăng nhập, cảnh báo thiết bị và chính sách bảo vệ đang chờ xem xét."),
            "Thông báo": ("SYSTEM NOTIFICATIONS · 3 MỚI", "Cảnh báo MFA, phiên hoạt động và thay đổi chính sách được ghi tại đây."),
        }
        return mapping[self.active_app]

    def draw_simulation(self):
        self.draw_base("06 / NEXADESK INVESTIGATION")
        if not self.scenario:
            self.add_button((450, 320, 360, 55), "TẢI LẠI PHIÊN CHƠI", lambda: self.run_async(self.start_campaign()))
            return
        draw_text(self.canvas, f"INCIDENT  /  {self.scenario['title']}", 27, 72, 18, WHITE, True)
        draw_text(self.canvas, f"BẰNG CHỨNG ĐÃ XEM {len(self.session.get('inspected', []))}/3", 1250, 78, 11,
                  GREEN if len(self.session.get('inspected', [])) >= 2 else AMBER, True, mono=True, align="topright")
        # Desktop app rail and active window create a real multi-window investigation surface.
        panel(self.canvas, (28, 111, 205, 526), (7, 15, 29), (36, 68, 89), cut=7)
        draw_text(self.canvas, "ỨNG DỤNG", 48, 128, 10, MUTED, True, mono=True)
        apps = ["NexaMail", "Trình duyệt", "Tin nhắn", "Tệp", "Bảo mật", "Thông báo"]
        for i, app in enumerate(apps):
            self.add_button((42, 153+i*58, 175, 48), f"{i+1:02d}  {app}", lambda app=app: self.select_app(app),
                            accent=CYAN if app == self.active_app else MUTED, size=12, align_left=True)
        panel(self.canvas, (246, 111, 638, 526), (10, 20, 37), (0, 105, 135), cut=9, active=True)
        topbar = pygame.Rect(247, 112, 636, 39)
        pygame.draw.rect(self.canvas, (15, 30, 49), topbar)
        draw_text(self.canvas, f"●  {self.active_app.upper()}  /  NEXATECH ENDPOINT", 267, 124, 11, CYAN, True, mono=True)
        self.add_button((831, 117, 38, 28), "×", lambda: self.close_app(self.active_app), size=16, accent=RED)
        title, desc = self.app_lines()
        draw_text(self.canvas, title, 274, 171, 15, WHITE, True)
        paragraph(self.canvas, desc, 274, 198, 575, 13, MUTED, line_height=19, max_lines=2)
        clues = self.scenario.get("clues", [])
        if self.active_app in ("NexaMail", "Trình duyệt", "Bảo mật"):
            index = {"NexaMail": 0, "Trình duyệt": 1, "Bảo mật": 2}[self.active_app]
            clue = clues[index]
            inspected = clue["id"] in self.session.get("inspected", [])
            panel(self.canvas, (270, 260, 586, 221), PANEL_ALT, self.clue_color(clue) if not inspected else GREEN, cut=9)
            draw_text(self.canvas, "BẰNG CHỨNG ĐÃ THU THẬP" if inspected else "HỒ SƠ CHƯA XEM", 294, 282, 10, GREEN if inspected else AMBER, True, mono=True)
            draw_text(self.canvas, clue["title"], 294, 313, 16, WHITE, True)
            detail = self.evidence_details.get(clue["id"], {}).get("detail")
            if detail:
                paragraph(self.canvas, detail, 294, 351, 520, 15, WHITE, line_height=24, max_lines=4)
                draw_text(self.canvas, f"SOURCE  {clue.get('app','SOC')}  ·  {clue.get('signal','INFO')}", 294, 439, 10, CYAN, True, mono=True)
            else:
                paragraph(self.canvas, "Chọn MỞ HỒ SƠ để đọc dữ liệu giả lập và đưa bằng chứng vào biên bản điều tra.", 294, 354, 515, 14, MUTED, line_height=22, max_lines=3)
                self.add_button((294, 420, 256, 42), "MỞ HỒ SƠ BẰNG CHỨNG", lambda clue=clue: self.run_async(self.inspect_clue(clue)), enabled=not self.busy, size=11)
        else:
            panel(self.canvas, (270, 260, 586, 221), PANEL_ALT, LINE, cut=9)
            draw_text(self.canvas, "WORKSTATION SANDBOX", 294, 282, 10, CYAN, True, mono=True)
            if self.active_app == "Tệp":
                files = ["bao_gia_Q3.xlsm  ·  84 KB  ·  ĐÍNH KÈM MÔ PHỎNG", "readme.txt  ·  2 KB  ·  CHƯA KIỂM TRA"]
            elif self.active_app == "Tin nhắn":
                files = ["Linh / SOC: Hãy kiểm tra nguồn yêu cầu độc lập.", "Mai / IT: Không gửi OTP qua tin nhắn."]
            else:
                files = ["Cảnh báo: hoạt động đăng nhập bất thường.", "MFA: 1 yêu cầu đang chờ xác minh."]
            for i, line in enumerate(files):
                self.add_button((293, 321+i*55, 535, 42), line, lambda line=line: self.set_notice(line), size=11, align_left=True)
            paragraph(self.canvas, "Chỉ dữ liệu minh họa trong máy trạm giả lập. Không có kết nối mạng hoặc tệp thật.", 294, 433, 525, 13, MUTED, line_height=19)
        # Mentor side panel and a second independent evidence card.
        panel(self.canvas, (902, 111, 350, 526), (8, 17, 33), (40, 70, 90), cut=9)
        draw_text(self.canvas, "LINH  /  PHÂN TÍCH SOC", 927, 133, 11, CYAN, True, mono=True)
        if self.assets.get("linh"):
            self.canvas.blit(pygame.transform.smoothscale(self.assets["linh"], (70, 70)), (927, 165))
        paragraph(self.canvas, "Đừng dựa vào tên hiển thị. So sánh nhiều nguồn và kiểm tra đường dẫn thật.", 1008, 170, 220, 13, WHITE, line_height=20, max_lines=4)
        draw_text(self.canvas, "BẰNG CHỨNG KHÁC", 927, 259, 10, AMBER, True, mono=True)
        for i, clue in enumerate(clues):
            inspected = clue["id"] in self.session.get("inspected", [])
            card_y = 284+i*67
            panel(self.canvas, (924, card_y, 303, 55), (12, 24, 42), GREEN if inspected else LINE, cut=6)
            draw_text(self.canvas, f"{i+1:02d}  {clue['app'].upper()}", 940, card_y+9, 9, GREEN if inspected else CYAN, True, mono=True)
            draw_text(self.canvas, clue["title"][:32], 940, card_y+26, 11, WHITE, True)
            self.add_control((924, card_y, 303, 55),
                             lambda clue=clue: (self.select_app_by_clue(clue), self.run_async(self.inspect_clue(clue)))
                             if not self.busy and clue["id"] not in self.session.get("inspected", []) else None)
        self.add_button((924, 501, 303, 45), "BÁO CÁO SỰ CỐ", lambda: self.set_notice("BÁO CÁO ĐÃ SẴN SÀNG · CHỌN HÀNH ĐỘNG ĐỂ GỬI SOC"), size=12)
        self.add_button((924, 555, 303, 56), "MỞ GIAO DIỆN QUYẾT ĐỊNH →", lambda: setattr(self, "scene", "decision"),
                        enabled=len(self.session.get("inspected", [])) >= 2 and not self.busy, accent=GREEN, size=11)
        self.add_button((28, 646, 230, 34), "←  VỀ BRIEFING", lambda: setattr(self, "scene", "briefing"), size=11)
        self.draw_notice()

    def select_app(self, app):
        self.active_app = app
        self.open_apps.add(app)

    def select_app_by_clue(self, clue):
        source = clue.get("app", "NexaMail")
        self.active_app = "Bảo mật" if source == "Trung tâm bảo mật" else source
        self.open_apps.add(self.active_app)

    def close_app(self, app):
        self.open_apps.discard(app)
        remaining = [name for name in ("NexaMail", "Trình duyệt", "Tin nhắn", "Tệp", "Bảo mật", "Thông báo") if name in self.open_apps]
        self.active_app = remaining[-1] if remaining else "NexaMail"
        self.open_apps.add(self.active_app)

    def set_notice(self, text):
        self.notice = text
        self.notice_error = False

    def draw_decision(self):
        self.draw_base("07 / TACTICAL DECISION")
        scenario = self.scenario or {}
        draw_text(self.canvas, "HỘI ĐỒNG QUYẾT ĐỊNH", 48, 78, 26, WHITE, True)
        draw_text(self.canvas, scenario.get("title", ""), 50, 116, 13, CYAN, True, mono=True)
        paragraph(self.canvas, scenario.get("description", ""), 50, 146, 1155, 15, MUTED, line_height=22, max_lines=2)
        draw_text(self.canvas, "CHỌN HÀNH ĐỘNG  /  MỖI LỰA CHỌN CÓ HẬU QUẢ ĐẾN BÍ MẬT, TOÀN VẸN, KHẢ DỤNG VÀ VỆ SINH SỐ", 50, 204, 11, AMBER, True, mono=True)
        actions = scenario.get("actions", [])
        for i, action in enumerate(actions[:3]):
            x = 50 + i*398
            color = GREEN if action["risk"] == "LOW" else AMBER if action["risk"] == "MEDIUM" else RED
            panel(self.canvas, (x, 242, 365, 320), PANEL, color, cut=14)
            draw_text(self.canvas, f"PHƯƠNG ÁN 0{i+1}", x+23, 265, 11, color, True, mono=True)
            draw_text(self.canvas, f"RISK / {action['risk']}", x+342, 266, 10, color, True, mono=True, align="topright")
            paragraph(self.canvas, action["title"], x+24, 304, 315, 18, WHITE, True, line_height=27, max_lines=4)
            paragraph(self.canvas, action.get("description", ""), x+24, 392, 312, 13, MUTED, line_height=20, max_lines=4)
            panel(self.canvas, (x+21, 470, 323, 48), (8, 17, 31), (39, 68, 85), cut=5)
            draw_text(self.canvas, "HẬU QUẢ SẼ ĐƯỢC GHI NHẬN SAU KHI CHỌN", x+35, 488, 9, MUTED, True, mono=True)
            self.add_button((x+21, 528, 323, 44), "XÁC NHẬN HÀNH ĐỘNG", lambda action=action: self.run_async(self.choose_action(action)),
                            enabled=not self.busy, accent=color, size=11)
        self.add_button((50, 592, 365, 45), "←  QUAY LẠI MÁY TRẠM", lambda: setattr(self, "scene", "simulation"), size=12)
        self.draw_notice()

    def draw_feedback(self):
        self.draw_base("08 / CONSEQUENCE & FEEDBACK")
        result = self.pending_result or {}
        action = result.get("action", {})
        accent = GREEN if action.get("risk") == "LOW" else AMBER if action.get("risk") == "MEDIUM" else RED
        panel(self.canvas, (64, 93, 746, 529), PANEL, accent, cut=15, active=True)
        draw_text(self.canvas, "HẬU QUẢ QUYẾT ĐỊNH", 102, 126, 12, accent, True, mono=True)
        draw_text(self.canvas, action.get("title", ""), 102, 168, 25, WHITE, True)
        paragraph(self.canvas, action.get("consequences", ""), 102, 218, 655, 17, WHITE, line_height=28, max_lines=5)
        draw_text(self.canvas, "GIẢI THÍCH KIẾN THỨC", 102, 371, 12, CYAN, True, mono=True)
        paragraph(self.canvas, result.get("learning_explanation", ""), 102, 402, 655, 14, MUTED, line_height=22, max_lines=5)
        panel(self.canvas, (845, 93, 369, 529), PANEL_ALT, LINE, cut=12)
        draw_text(self.canvas, "SOC TELEMETRY", 876, 128, 12, CYAN, True, mono=True)
        draw_text(self.canvas, f"{result.get('score',0):03d}", 876, 174, 44, GREEN if result.get("score_delta",0)>=0 else RED, True, mono=True)
        delta = result.get("score_delta", 0)
        draw_text(self.canvas, f"{delta:+d}  ĐIỂM", 1044, 198, 14, GREEN if delta >= 0 else RED, True, mono=True)
        for i, (key, label) in enumerate((("confidentiality", "BÍ MẬT"), ("integrity", "TOÀN VẸN"),
                                          ("availability", "KHẢ DỤNG"), ("hygiene", "VỆ SINH SỐ"))):
            val = result.get("scores", {}).get(key, 0)
            yy = 266 + i*66
            draw_text(self.canvas, f"{label}  {val:03d}%", 876, yy, 11, WHITE, True, mono=True)
            meter(self.canvas, (876, yy+22, 295, 11), val, CYAN if val >= 60 else AMBER)
        self.add_button((876, 535, 296, 52), "TIẾP TỤC ĐIỀU TRA →", self.continue_after_feedback, size=13)
        self.add_button((64, 638, 250, 34), "VỀ TRUNG TÂM", lambda: setattr(self, "scene", "menu"), size=11)
        self.draw_notice()

    def continue_after_feedback(self):
        if self.pending_result and self.pending_result.get("completed"):
            self.scene = "results"
        else:
            self.evidence_details = {}
            self.active_app = "NexaMail"
            self.open_apps = {"NexaMail"}
            self.scene = "simulation"

    def draw_results(self):
        self.draw_base("09 / MISSION RESULTS")
        result = self.pending_result or {}
        score = int(result.get("score", 0))
        panel(self.canvas, (52, 100, 384, 520), PANEL, GREEN if score >= 70 else AMBER, cut=15, active=True)
        draw_text(self.canvas, "NHIỆM VỤ HOÀN TẤT", 83, 137, 12, CYAN, True, mono=True)
        draw_text(self.canvas, "S" if score >= 90 else ("A" if score >= 80 else ("B" if score >= 70 else "C")), 244, 204, 102, GREEN if score >= 70 else AMBER, True, align="center")
        draw_text(self.canvas, f"{score:03d} / 100", 244, 330, 25, WHITE, True, mono=True, align="center")
        draw_text(self.canvas, result.get("ending_text", "Chiến dịch đã hoàn tất."), 82, 393, 14, WHITE, True)
        paragraph(self.canvas, "Kết quả được máy chủ xác thực và lưu vào hồ sơ của bạn.", 82, 430, 316, 14, MUTED, line_height=22)
        draw_text(self.canvas, f"LỖI RỦI RO CAO  {result.get('mistakes',0)}", 82, 528, 11, AMBER, True, mono=True)
        panel(self.canvas, (462, 100, 766, 520), PANEL_ALT, LINE, cut=14)
        draw_text(self.canvas, "ĐIỂM SỐ AN TOÀN THÔNG TIN", 500, 138, 13, CYAN, True, mono=True)
        colors = {"confidentiality": CYAN, "integrity": GREEN, "availability": AMBER, "hygiene": (132, 162, 255)}
        labels = {"confidentiality": "BÍ MẬT / CONFIDENTIALITY", "integrity": "TOÀN VẸN / INTEGRITY",
                  "availability": "KHẢ DỤNG / AVAILABILITY", "hygiene": "VỆ SINH SỐ / SECURITY HYGIENE"}
        for i, key in enumerate(("confidentiality", "integrity", "availability", "hygiene")):
            val = result.get("scores", {}).get(key, 0)
            y = 195 + i*77
            draw_text(self.canvas, labels[key], 500, y, 11, WHITE, True, mono=True)
            draw_text(self.canvas, f"{val:03d}%", 1174, y, 13, colors[key], True, mono=True, align="topright")
            meter(self.canvas, (500, y+27, 670, 13), val, colors[key])
        draw_text(self.canvas, "SCORE = 0.30 C + 0.25 I + 0.20 A + 0.25 SECURITY HYGIENE", 500, 518, 11, MUTED, True, mono=True)
        self.add_button((500, 552, 310, 44), "XEM HỒ SƠ & XẾP HẠNG", lambda: self.run_async(self.load_profile()), size=12)
        self.add_button((834, 552, 338, 44), "VỀ CHIẾN DỊCH", self.return_campaigns, accent=GREEN, size=12)
        self.draw_notice()

    def return_campaigns(self):
        self.pending_result = None
        self.session = None
        self.scene = "campaigns"
        self.run_async(self.refresh_campaigns())

    def draw_profile(self):
        self.draw_base("10 / PLAYER DOSSIER")
        data = getattr(self, "profile_data", {})
        board = getattr(self, "leaderboard_data", [])
        panel(self.canvas, (48, 93, 395, 529), PANEL, (0, 111, 141), cut=13, active=True)
        draw_text(self.canvas, "HỒ SƠ ĐẶC VỤ", 82, 128, 12, CYAN, True, mono=True)
        draw_text(self.canvas, self.display_name.upper(), 82, 180, 24, WHITE, True)
        draw_text(self.canvas, self.user.get("email", "") if self.user else "", 82, 216, 13, MUTED)
        draw_text(self.canvas, "RANK / ACTIVE OPERATOR", 82, 275, 10, MUTED, True, mono=True)
        draw_text(self.canvas, self.rank, 82, 300, 43, GREEN, True)
        draw_text(self.canvas, f"CHIẾN DỊCH HOÀN TẤT  {data.get('completed_campaigns',0)} / 5", 82, 383, 12, WHITE, True, mono=True)
        draw_text(self.canvas, f"ĐIỂM CAO NHẤT  {data.get('best_score',0):03d}", 82, 417, 12, CYAN, True, mono=True)
        achievements = [item for item in data.get("achievements", []) if item.get("earned")]
        draw_text(self.canvas, "HUY HIỆU", 82, 468, 10, AMBER, True, mono=True)
        draw_text(self.canvas, "  ·  ".join(item["title"] for item in achievements[:2]) or "Chưa có huy hiệu", 82, 490, 10, WHITE if achievements else MUTED, True)
        recommendation = (data.get("learning_recommendations") or ["Hoàn thành nhiệm vụ để nhận gợi ý."])[0]
        paragraph(self.canvas, recommendation, 82, 520, 314, 11, MUTED, line_height=17, max_lines=4)
        panel(self.canvas, (377, 93, 850, 529), PANEL_ALT, LINE, cut=12)
        draw_text(self.canvas, "BẢNG XẾP HẠNG NEXATECH", 415, 128, 13, CYAN, True, mono=True)
        draw_text(self.canvas, "HẠNG", 424, 178, 10, MUTED, True, mono=True)
        draw_text(self.canvas, "ĐẶC VỤ", 500, 178, 10, MUTED, True, mono=True)
        draw_text(self.canvas, "CHIẾN DỊCH", 956, 178, 10, MUTED, True, mono=True)
        draw_text(self.canvas, "HỘI HIỆU", 1054, 178, 10, MUTED, True, mono=True, align="midtop")
        draw_text(self.canvas, "ĐIỂM CAO", 1154, 178, 10, MUTED, True, mono=True, align="topright")
        for i, row in enumerate(board[:10]):
            y = 202+i*37
            panel(self.canvas, (410, y, 785, 31), (12, 24, 42) if i % 2 == 0 else (8, 18, 34), LINE, cut=3)
            draw_text(self.canvas, f"#{i+1:02d}", 423, y+8, 11, AMBER if i == 0 else CYAN, True, mono=True)
            draw_text(self.canvas, row["display_name"][:34], 500, y+7, 12, WHITE)
            draw_text(self.canvas, str(row["completed_campaigns"]), 1000, y+7, 12, MUTED, mono=True, align="center")
            draw_text(self.canvas, f"◆ {row.get('achievements',0)}", 1054, y+7, 11, AMBER, True, mono=True, align="midtop")
            draw_text(self.canvas, f"{row['best_score']:03d}", 1156, y+7, 12, GREEN, True, mono=True, align="topright")
        if not board:
            paragraph(self.canvas, "Chưa có chiến dịch nào được ghi nhận trên bảng xếp hạng.", 420, 225, 720, 15, MUTED)
        self.add_button((48, 642, 250, 36), "←  VỀ TRUNG TÂM", lambda: setattr(self, "scene", "menu"), size=11)
        self.draw_notice()

    def draw_admin(self):
        self.draw_base("11 / ADMIN CONTROL")
        data = getattr(self, "admin_data", None)
        if not data:
            panel(self.canvas, (250, 175, 780, 350), PANEL, RED, cut=14)
            draw_text(self.canvas, "TRUY CẬP QUẢN TRỊ BỊ TỪ CHỐI", 640, 235, 22, RED, True, align="midtop")
            draw_text(self.canvas, "Tài khoản hiện tại không có vai trò ADMIN.", 640, 285, 16, WHITE, align="midtop")
            draw_text(self.canvas, "RBAC được xác thực ở API trên mỗi yêu cầu.", 640, 326, 13, MUTED, align="midtop")
            self.add_button((450, 405, 380, 50), "←  QUAY LẠI", lambda: setattr(self, "scene", "menu"), size=13)
            return
        draw_text(self.canvas, "LEARNING ANALYTICS  /  QUẢN TRỊ NEXATECH", 48, 80, 25, WHITE, True)
        metrics = [("NGƯỜI DÙNG", data["active_users"], CYAN), ("PHIÊN CHƠI", data["sessions"], (123, 156, 255)),
                   ("TỶ LỆ HOÀN TẤT", f"{data['completion_rate']}%", GREEN), ("ĐIỂM TRUNG BÌNH", data["average_score"], AMBER)]
        for i, (label, value, color) in enumerate(metrics):
            x = 48+i*300
            panel(self.canvas, (x, 130, 270, 105), PANEL, color, cut=10)
            draw_text(self.canvas, label, x+18, 150, 10, MUTED, True, mono=True)
            draw_text(self.canvas, str(value), x+18, 179, 27, color, True, mono=True)
        tabs = [("analytics", "PHÂN TÍCH"), ("campaigns", "CHIẾN DỊCH"),
                ("scenarios", "TÌNH HUỐNG"), ("users", "NGƯỜI DÙNG")]
        for i, (key, label) in enumerate(tabs):
            self.add_button((48+i*297, 252, 270, 38), label, lambda key=key: setattr(self, "admin_tab", key),
                            selected=key == self.admin_tab, size=11)
        panel(self.canvas, (48, 303, 1184, 305), PANEL_ALT, LINE, cut=11)
        if self.admin_tab == "campaigns":
            draw_text(self.canvas, "CHIẾN DỊCH  /  TRẠNG THÁI PHÁT HÀNH", 77, 327, 11, CYAN, True, mono=True)
            for i, item in enumerate(getattr(self, "admin_campaigns", [])[:5]):
                y = 362+i*43
                draw_text(self.canvas, item["title"][:38], 80, y+10, 12, WHITE)
                self.add_button((910, y, 270, 34), "ACTIVE · TẮT" if item["active"] else "PAUSED · BẬT",
                                lambda item=item: self.run_async(self.admin_toggle("campaign", item["id"], item["active"])),
                                accent=GREEN if item["active"] else RED, size=10)
        elif self.admin_tab == "scenarios":
            rows = getattr(self, "admin_scenarios", [])
            start = self.admin_page*5
            for i, item in enumerate(rows[start:start+5]):
                y = 329+i*44
                draw_text(self.canvas, f"{item['id']}  /  {item['title'][:35]}", 78, y+10, 11, WHITE, mono=True)
                self.add_button((910, y, 270, 34), "ENABLED · TẮT" if item["enabled"] else "DISABLED · BẬT",
                                lambda item=item: self.run_async(self.admin_toggle("scenario", item["id"], item["enabled"])),
                                accent=GREEN if item["enabled"] else RED, size=10)
            self.add_button((78, 561, 210, 31), "← TÌNH HUỐNG TRƯỚC", lambda: setattr(self, "admin_page", max(0, self.admin_page-1)),
                            enabled=self.admin_page > 0, size=9)
            self.add_button((972, 561, 210, 31), "TÌNH HUỐNG TIẾP →", lambda: setattr(self, "admin_page", min((len(rows)-1)//5, self.admin_page+1)),
                            enabled=self.admin_page < (len(rows)-1)//5, size=9)
        elif self.admin_tab == "users":
            draw_text(self.canvas, "NGƯỜI DÙNG  /  ROLE-BASED ACCESS", 78, 327, 11, CYAN, True, mono=True)
            for i, item in enumerate(getattr(self, "admin_users", [])[:5]):
                y = 362+i*43
                draw_text(self.canvas, f"{item['display_name'][:22]}  ·  {item['email'][:37]}  ·  {item['role'].upper()}", 80, y+10, 11, WHITE)
                self.add_button((910, y, 270, 34), "ACTIVE · VÔ HIỆU HÓA" if item["active"] else "INACTIVE · KÍCH HOẠT",
                                lambda item=item: self.run_async(self.admin_toggle("user", item["id"], item["active"])),
                                enabled=item["id"] != (self.user or {}).get("id"),
                                accent=GREEN if item["active"] else RED, size=9)
        else:
            draw_text(self.canvas, "COMMON MISTAKES  /  LỰA CHỌN RỦI RO CAO", 78, 327, 11, AMBER, True, mono=True)
            mistakes = data.get("common_mistakes", [])
            if mistakes:
                for i, item in enumerate(mistakes[:5]):
                    scenario = next((s for s in getattr(self, "admin_scenarios", []) if s["id"] == item["scenario_id"]), None)
                    draw_text(self.canvas, scenario["title"][:40] if scenario else item["scenario_id"], 80, 365+i*39, 12, WHITE)
                    draw_text(self.canvas, f"{item['count']}×", 1188, 365+i*39, 12, RED, True, mono=True, align="topright")
            else:
                draw_text(self.canvas, "Chưa ghi nhận lựa chọn rủi ro cao.", 80, 370, 13, MUTED)
            dist = data.get("risk_distribution", {})
            draw_text(self.canvas, f"RISK EVENTS  /  LOW {dist.get('low',0)}  ·  MEDIUM {dist.get('medium',0)}  ·  HIGH {dist.get('high',0)}", 80, 553, 10, MUTED, True, mono=True)
        self.add_button((870, 616, 325, 37), "LÀM MỚI PHÂN TÍCH", lambda: self.run_async(self.load_admin()), size=10)
        self.add_button((48, 622, 260, 39), "←  VỀ TRUNG TÂM", lambda: setattr(self, "scene", "menu"), size=11)
        self.draw_notice()

    def draw_settings(self):
        self.draw_base("12 / SETTINGS & TUTORIAL")
        draw_text(self.canvas, "CÀI ĐẶT & HƯỚNG DẪN", 54, 83, 27, WHITE, True)
        draw_text(self.canvas, "BỘ CÔNG CỤ ĐIỀU TRA SOC", 56, 120, 11, CYAN, True, mono=True)
        titles = ["01  KIỂM TRA NGƯỜI GỬI", "02  XEM URL THỰC", "03  KIỂM TRA CẢNH BÁO", "04  BÁO CÁO SỰ CỐ"]
        descriptions = ["Đối chiếu địa chỉ đầy đủ, Reply-To và chữ ký xác thực. Tên hiển thị không đủ để xác minh.",
                        "Di chuột hoặc mở thuộc tính liên kết để nhận ra tên miền giả và trang đăng nhập bất thường.",
                        "Kiểm tra máy chủ gửi, chứng chỉ và nhật ký bảo mật trước khi thay đổi trạng thái thiết bị.",
                        "Giữ nguyên bằng chứng, báo đúng nhóm hỗ trợ và ghi lại thời điểm hành động."]
        for i, (title, desc) in enumerate(zip(titles, descriptions)):
            x = 54+(i%2)*395
            y = 157+(i//2)*156
            panel(self.canvas, (x, y, 363, 126), PANEL, CYAN if i == self.tutorial_tab else LINE, cut=10, active=i == self.tutorial_tab)
            draw_text(self.canvas, title, x+20, y+18, 11, CYAN, True, mono=True)
            paragraph(self.canvas, desc, x+20, y+49, 320, 13, MUTED, line_height=20, max_lines=3)
            self.add_control((x, y, 363, 126), lambda i=i: setattr(self, "tutorial_tab", i))
        panel(self.canvas, (872, 157, 356, 437), PANEL_ALT, LINE, cut=11)
        draw_text(self.canvas, "TÙY CHỌN HIỂN THỊ", 900, 185, 12, CYAN, True, mono=True)
        draw_text(self.canvas, "Scanlines CRT", 900, 235, 14, WHITE, True)
        self.add_button((1096, 221, 100, 38), "BẬT" if self.scanlines else "TẮT", lambda: setattr(self, "scanlines", not self.scanlines), size=11)
        draw_text(self.canvas, "CỬA SỔ", 900, 291, 11, MUTED, True, mono=True)
        self.add_button((900, 320, 296, 43), "BẬT TOÀN MÀN HÌNH  (F11)", self.toggle_fullscreen, size=11)
        draw_text(self.canvas, "ĐIỀU KHIỂN", 900, 392, 11, MUTED, True, mono=True)
        for i, item in enumerate(("Mouse: chọn và mở hồ sơ", "Enter: kích hoạt nút đang chọn", "Tab / mũi tên: chuyển tiêu điểm", "Esc: quay lại màn hình trước")):
            draw_text(self.canvas, item, 900, 420+i*28, 12, WHITE)
        panel(self.canvas, (54, 501, 758, 93), (8, 17, 33), (0, 79, 105), cut=8)
        draw_text(self.canvas, "PHÒNG THỰC HÀNH AN TOÀN", 78, 520, 11, GREEN, True, mono=True)
        paragraph(self.canvas, "Tất cả email, máy chủ, người dùng và sự cố trong game đều là dữ liệu mô phỏng. Không phát sinh kết nối tấn công hay truy cập hệ thống bên ngoài.", 78, 546, 710, 12, MUTED, line_height=18, max_lines=2)
        self.add_button((54, 622, 270, 39), "←  VỀ TRUNG TÂM", lambda: setattr(self, "scene", "menu"), size=11)
        self.draw_notice()

    def draw(self):
        self.controls = []
        if self.scene == "splash":
            self.draw_splash()
        elif self.scene == "startup_error":
            self.draw_startup_error()
        elif self.scene == "login":
            self.draw_login()
        elif self.scene == "menu":
            self.draw_menu()
        elif self.scene == "campaigns":
            self.draw_campaigns()
        elif self.scene == "briefing":
            self.draw_briefing()
        elif self.scene == "simulation":
            self.draw_simulation()
        elif self.scene == "decision":
            self.draw_decision()
        elif self.scene == "feedback":
            self.draw_feedback()
        elif self.scene == "results":
            self.draw_results()
        elif self.scene == "profile":
            self.draw_profile()
        elif self.scene == "admin":
            self.draw_admin()
        elif self.scene == "rpg" and self.rpg_scene:
            self.rpg_scene.draw(self.canvas)
            self.controls = [(pygame.Rect(0, 0, W, H), lambda: None)]
        else:
            self.draw_settings()
        if self.controls:
            self.focus_index %= len(self.controls)
        dw, dh = self.display.get_size()
        scale = min(dw/W, dh/H)
        size = (int(W*scale), int(H*scale))
        rendered = pygame.transform.smoothscale(self.canvas, size)
        self.display.fill((0, 0, 0))
        self.display.blit(rendered, ((dw-size[0])//2, (dh-size[1])//2))
        pygame.display.flip()

    async def mainloop(self):
        alive = True
        last_time = time.monotonic()
        while alive:
            now = time.monotonic()
            dt = min(0.05, max(0.001, now - last_time))
            last_time = now
            if not self.startup_task_started:
                self.startup_task_started = True
                asyncio.create_task(self.run_startup_sequence())
            if not getattr(self, "keepalive_task_started", False):
                self.keepalive_task_started = True
                asyncio.create_task(self.session_keepalive_loop())
            for event in pygame.event.get():
                alive = self.handle_event(event) and alive
            if self.scene == "rpg" and self.rpg_scene:
                try:
                    self.rpg_scene.update(dt)
                except Exception as err:
                    import traceback
                    traceback.print_exc()
                    self.notice = f"Lỗi cập nhật RPG: {err}"
                    self.notice_error = True
                    self.scene = "campaigns"
            try:
                self.draw()
            except Exception as err:
                import traceback
                traceback.print_exc()
                if self.scene == "rpg":
                    self.scene = "campaigns"
                    self.notice = f"Lỗi hiển thị RPG: {err}"
                    self.notice_error = True
            self.clock.tick(60)
            await asyncio.sleep(0)
        pygame.quit()


async def main():
    await CyberGuard().mainloop()


if __name__ == "__main__":
    asyncio.run(main())
