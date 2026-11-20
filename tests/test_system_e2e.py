import os
import sys
import uuid
import sqlite3
from pathlib import Path
import pytest
import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from game.rpg.scene import RPGScene
from game.api import ApiClient
from backend.config import DATABASE_URL

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "cyberguard.db"
API_BASE = "http://127.0.0.1:8001"


@pytest.fixture(autouse=True)
def init_pygame():
    pygame.init()
    yield
    try:
        pygame.quit()
    except Exception:
        pass


def get_db_cursor():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    return con, cur


@pytest.mark.anyio
async def test_e2e_01_new_account_lifecycle_and_db_persistence():
    """E2E-01: Full lifecycle of a new operator from Registration to CD-01 completion and DB verification."""
    unique_suffix = uuid.uuid4().hex[:8]
    email = f"agent_{unique_suffix}@nexatech.vn"
    password = "SuperSecretPassword2026!#"
    display_name = f"Đặc Vụ {unique_suffix}"

    client = ApiClient()
    client.base_url = API_BASE

    # 1. Register new user
    reg_res = await client.request("POST", "/auth/register", {
        "email": email,
        "password": password,
        "display_name": display_name
    })
    assert reg_res["user"]["email"] == email.lower()
    assert reg_res["user"]["display_name"] == display_name

    # 2. Login to get token
    login_res = await client.request("POST", "/auth/login", {
        "email": email,
        "password": password
    })
    assert "access_token" in login_res
    client.token = login_res["access_token"]

    # 3. Verify user profile and initial campaign states
    me = await client.request("GET", "/users/me")
    assert me["email"] == email.lower()
    user_id = me["id"]

    campaigns = await client.request("GET", "/campaigns")
    assert len(campaigns) == 5
    assert campaigns[0]["id"] == "phishing"
    assert campaigns[0]["unlocked"] is True
    assert campaigns[0]["completed"] is False
    assert campaigns[1]["id"] == "account"
    assert campaigns[1]["unlocked"] is False  # CD-02 must be locked initially!

    # 4. Play CD-01 in RPG Mode
    scene = RPGScene(api_client=client, campaign_id="phishing")

    # Step 1: Talk to Linh
    linh = scene.npc_mgr.get_npc("linh")
    assert linh is not None
    scene.handle_npc_interaction(linh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.quest_mgr.active_quest.current_objective_idx == 1

    # Step 2: Talk to Minh
    minh = scene.npc_mgr.get_npc("minh")
    scene.handle_npc_interaction(minh)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.quest_mgr.active_quest.current_objective_idx == 2

    # Step 3: Open desk_minh
    desk = next(p for p in scene.world.current_room.props if p.prop_id == "desk_minh")
    scene.handle_prop_interaction(desk)
    assert scene.email_inspector.is_open is True
    assert scene.quest_mgr.active_quest.current_objective_idx == 3

    # Step 4: Extract 2 clues
    scene.email_inspector.extract_clue(0)
    scene.email_inspector.extract_clue(1)
    assert scene.evidence_board.collected_count == 2
    assert scene.quest_mgr.active_quest.current_objective_idx == 4

    # Step 5: Door to server room & talk to Huy
    door = next(p for p in scene.world.current_room.props if p.prop_id == "door_to_server")
    scene.handle_prop_interaction(door)
    assert scene.world.current_room_id == "server_room"
    huy = scene.npc_mgr.get_npc("huy")
    assert huy is not None
    scene.handle_npc_interaction(huy)
    scene.dialogue.select_choice(0)
    scene.dialogue.select_choice(0)
    assert scene.decision_mode is True

    # Step 6: Make Decision
    scene.make_decision(0)
    assert scene.mission_completed is True
    res = scene.mission_result
    assert res["rank"] in ("S", "A", "B")
    assert res["score"] >= 70

    # 5. Submit RPG completion to API
    choice_id = res["action"].get("id", "phishing-01-review")
    clues = list(scene.evidence_board.evidence_items.keys())
    submit_res = await client.request("POST", "/sessions/rpg/complete", {
        "campaign_id": "phishing",
        "choice_id": choice_id,
        "score": int(res["score"]),
        "rank": str(res["rank"]),
        "scores": res["scores"],
        "clues_inspected": clues,
        "risk": int(res.get("risk_score", 0)),
        "mistakes": 0
    })
    assert submit_res["completed"] is True
    assert submit_res["score"] == int(res["score"])

    # 6. Verify SQLite Database Records directly
    con, cur = get_db_cursor()
    try:
        # Check users table
        user_row = cur.execute("SELECT email, password_hash FROM users WHERE id=?", (user_id,)).fetchone()
        assert user_row is not None
        assert user_row[0] == email.lower()
        assert user_row[1].startswith("$argon2id$")  # Must be Argon2 hashed!

        # Check game_sessions table
        sess_row = cur.execute("SELECT id, campaign_id, completed, final_score FROM game_sessions WHERE user_id=? AND campaign_id='phishing'", (user_id,)).fetchone()
        assert sess_row is not None
        assert sess_row[1] == "phishing"
        assert sess_row[2] == 1  # completed
        assert sess_row[3] == int(res["score"])

        # Check player_progress table
        prog_row = cur.execute("SELECT completed, best_score FROM player_progress WHERE user_id=? AND campaign_id='phishing'", (user_id,)).fetchone()
        assert prog_row is not None
        assert prog_row[0] == 1
        assert prog_row[1] == int(res["score"])

        # Check player_decisions table
        dec_row = cur.execute("SELECT choice_id, score FROM player_decisions WHERE user_id=? AND choice_id=?", (user_id, choice_id)).fetchone()
        assert dec_row is not None
        assert dec_row[0] == choice_id

        # Check score_events table (4 events for C, I, A, Hygiene)
        events_count = cur.execute("SELECT count(*) FROM score_events WHERE user_id=? AND campaign_id='phishing'", (user_id,)).fetchone()[0]
        assert events_count >= 4
    finally:
        con.close()

    # 7. Verify API reflects unlocked CD-02
    updated_campaigns = await client.request("GET", "/campaigns")
    assert updated_campaigns[0]["completed"] is True
    assert updated_campaigns[0]["best_score"] == int(res["score"])
    assert updated_campaigns[1]["id"] == "account"
    assert updated_campaigns[1]["unlocked"] is True  # CD-02 is now UNLOCKED!


@pytest.mark.anyio
async def test_e2e_02_sequential_progression_cd01_to_cd05():
    """E2E-02: Play through all 5 campaigns in sequence and verify unlock progression and profile completion."""
    unique_suffix = uuid.uuid4().hex[:8]
    email = f"master_{unique_suffix}@nexatech.vn"
    password = "MasterSecretPassword2026!#"
    display_name = f"Đặc Vụ Cấp Cao {unique_suffix}"

    client = ApiClient()
    client.base_url = API_BASE

    # Register & Login
    await client.request("POST", "/auth/register", {
        "email": email, "password": password, "display_name": display_name
    })
    token = (await client.request("POST", "/auth/login", {"email": email, "password": password}))["access_token"]
    client.token = token

    campaign_sequence = ["phishing", "account", "impersonation", "wifi", "data-crisis"]

    for idx, cid in enumerate(campaign_sequence):
        # 1. Verify this campaign is unlocked
        camps = await client.request("GET", "/campaigns")
        current_camp = next(c for c in camps if c["id"] == cid)
        assert current_camp["unlocked"] is True, f"Campaign {cid} should be unlocked at step {idx}"

        # 2. Play RPG scene
        scene = RPGScene(api_client=client, campaign_id=cid)
        if cid == "phishing":
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("linh"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("minh"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "desk_minh"))
            scene.email_inspector.extract_clue(0)
            scene.email_inspector.extract_clue(1)
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "door_to_server"))
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("huy"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
        elif cid == "account":
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("linh"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("minh"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "soc_terminal"))
            scene.url_scanner.extract_clue(0)
        elif cid == "impersonation":
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("trang"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "reception_desk"))
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "exec_schedule_terminal"))
        elif cid == "wifi":
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("huy"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "ap_scanner_terminal"))
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "reception_desk"))
            scene.packet_analyzer.extract_clue(0)
        elif cid == "data-crisis":
            scene.handle_npc_interaction(scene.npc_mgr.get_npc("huy"))
            scene.dialogue.select_choice(0)
            scene.dialogue.select_choice(0)
            scene.handle_prop_interaction(next(p for p in scene.world.current_room.props if p.prop_id == "rack_1"))
            scene.malware_sandbox.quarantine_file()

        # 3. Make Decision
        scene.make_decision(0)
        assert scene.mission_completed is True
        res = scene.mission_result

        # 4. Submit to API
        choice_id = res["action"].get("id", f"{cid}-01-review")
        clues = list(scene.evidence_board.evidence_items.keys())
        await client.request("POST", "/sessions/rpg/complete", {
            "campaign_id": cid,
            "choice_id": choice_id,
            "score": int(res["score"]),
            "rank": str(res["rank"]),
            "scores": res["scores"],
            "clues_inspected": clues,
            "risk": int(res.get("risk_score", 0)),
            "mistakes": 0
        })

    # 5. Check Profile and Leaderboard after completing all 5
    prof = await client.request("GET", "/profile")
    assert prof["completed_campaigns"] == 5
    assert prof["best_score"] >= 70

    board = await client.request("GET", "/leaderboard")
    assert len(board) >= 1
    assert any(b["display_name"] == display_name for b in board)


@pytest.mark.anyio
async def test_e2e_03_multi_user_isolation_and_security():
    """E2E-03: Verify strict data isolation and authorization between two distinct users."""
    user_a_email = f"user_a_{uuid.uuid4().hex[:8]}@nexatech.vn"
    user_b_email = f"user_b_{uuid.uuid4().hex[:8]}@nexatech.vn"
    user_a_name = f"User Alpha {uuid.uuid4().hex[:6]}"
    user_b_name = f"User Beta {uuid.uuid4().hex[:6]}"
    pwd = "IsolationPassword2026!#"

    client_a = ApiClient()
    client_a.base_url = API_BASE
    client_b = ApiClient()
    client_b.base_url = API_BASE

    # Register both
    await client_a.request("POST", "/auth/register", {"email": user_a_email, "password": pwd, "display_name": user_a_name})
    client_a.token = (await client_a.request("POST", "/auth/login", {"email": user_a_email, "password": pwd}))["access_token"]

    await client_b.request("POST", "/auth/register", {"email": user_b_email, "password": pwd, "display_name": user_b_name})
    client_b.token = (await client_b.request("POST", "/auth/login", {"email": user_b_email, "password": pwd}))["access_token"]

    # User A completes CD-01
    await client_a.request("POST", "/sessions/rpg/complete", {
        "campaign_id": "phishing",
        "choice_id": "phishing-01-review",
        "score": 92,
        "rank": "S",
        "scores": {"confidentiality": 95, "integrity": 90, "availability": 85, "hygiene": 95},
        "clues_inspected": ["phishing-01-clue-1", "phishing-01-clue-2"],
        "risk": 0,
        "mistakes": 0
    })

    # Verify User A has CD-02 unlocked
    camps_a = await client_a.request("GET", "/campaigns")
    assert camps_a[0]["completed"] is True
    assert camps_a[1]["unlocked"] is True

    # Verify User B CANNOT see User A's progress
    camps_b = await client_b.request("GET", "/campaigns")
    assert camps_b[0]["completed"] is False
    assert camps_b[0]["best_score"] == 0
    assert camps_b[1]["unlocked"] is False  # CD-02 must be LOCKED for User B!

    # Verify User B cannot start or complete CD-02 (Must be 403 Forbidden)
    with pytest.raises(Exception) as excinfo:
        await client_b.request("POST", "/sessions", {"campaign_id": "account"})
    assert "403" in str(excinfo.value) or "khóa" in str(excinfo.value)

    with pytest.raises(Exception) as excinfo2:
        await client_b.request("POST", "/sessions/rpg/complete", {
            "campaign_id": "account",
            "choice_id": "account-01-review",
            "score": 85,
            "rank": "A",
            "scores": {},
            "clues_inspected": [],
            "risk": 0,
            "mistakes": 0
        })
    assert "403" in str(excinfo2.value) or "khóa" in str(excinfo2.value)


@pytest.mark.anyio
async def test_e2e_04_session_idempotency_and_security():
    """
    Test 4: Xác thực bảo mật, xử lý Idempotency, Token không hợp lệ và tính bất biến của điểm số cao nhất.
    """
    uid = uuid.uuid4().hex[:6]
    email = f"sec_user_{uid}@nexatech.vn"
    name = f"SecTester_{uid}"
    pwd = "SecPassword123!@"

    client = ApiClient()
    client.base_url = API_BASE

    # 1. Thử truy cập API bảo vệ khi chưa đăng nhập -> Phải nhận 401 Unauthorized
    with pytest.raises(Exception) as exc_unauth:
        await client.request("GET", "/campaigns")
    assert "Đăng nhập để tiếp tục" in str(exc_unauth.value) or "401" in str(exc_unauth.value)

    # 2. Thử truy cập với token giả mạo -> Phải nhận 401
    client.token = "fake.jwt.token_signature_invalid"
    with pytest.raises(Exception) as exc_fake:
        await client.request("GET", "/campaigns")
    assert "hết hạn" in str(exc_fake.value) or "không hợp lệ" in str(exc_fake.value) or "401" in str(exc_fake.value)
    client.token = None

    # 3. Đăng ký thông tin không hợp lệ -> 422 Validation Error
    with pytest.raises(Exception) as exc_invalid:
        await client.request("POST", "/auth/register", {"email": "not-an-email", "password": "123", "display_name": ""})
    assert "422" in str(exc_invalid.value) or "hợp lệ" in str(exc_invalid.value) or "ký tự" in str(exc_invalid.value)

    # 4. Đăng ký tài khoản hợp lệ
    reg = await client.request("POST", "/auth/register", {"email": email, "password": pwd, "display_name": name})
    client.token = reg["access_token"]

    # 5. Khởi tạo phiên chơi mô phỏng CD-01
    session_data = await client.request("POST", "/sessions", {"campaign_id": "phishing"})
    session_id = session_data["id"]
    assert session_id is not None

    # 6. Kiểm tra điều kiện: Chưa soi đủ 2 bằng chứng mà đã quyết định -> 409 Conflict
    idemp_key = f"idemp_{uuid.uuid4().hex}"
    with pytest.raises(Exception) as exc_clues:
        await client.request("POST", f"/sessions/{session_id}/decision",
                             payload={"choice_id": "phishing-01-review"},
                             headers={"Idempotency-Key": idemp_key})
    assert "409" in str(exc_clues.value) or "hai bằng chứng" in str(exc_clues.value)

    # Soi 2 bằng chứng
    await client.request("POST", f"/sessions/{session_id}/inspect/phishing-01-clue-1")
    await client.request("POST", f"/sessions/{session_id}/inspect/phishing-01-clue-2")

    # Quyết định hợp lệ lần đầu với Idempotency-Key
    res_1 = await client.request("POST", f"/sessions/{session_id}/decision",
                                 payload={"choice_id": "phishing-01-review"},
                                 headers={"Idempotency-Key": idemp_key})
    assert "scores" in res_1 or "score" in res_1 or "summary" in res_1

    # Gửi lại chính xác Idempotency-Key đó -> Phải trả về kết quả cũ nguyên vẹn (Idempotent)
    res_2 = await client.request("POST", f"/sessions/{session_id}/decision",
                                 payload={"choice_id": "phishing-01-review"},
                                 headers={"Idempotency-Key": idemp_key})
    assert res_1 == res_2

    # Gửi Idempotency-Key đó nhưng đổi choice_id -> 409 Conflict
    with pytest.raises(Exception) as exc_conflict:
        await client.request("POST", f"/sessions/{session_id}/decision",
                             payload={"choice_id": "phishing-01-verify"},
                             headers={"Idempotency-Key": idemp_key})
    assert "Idempotency-Key" in str(exc_conflict.value) or "409" in str(exc_conflict.value)

    # 7. Tính bảo toàn điểm số (Monotonicity of best_score):
    # Hoàn thành CD-01 RPG với điểm cao 95
    await client.request("POST", "/sessions/rpg/complete", {
        "campaign_id": "phishing",
        "choice_id": "phishing-01-review",
        "score": 95,
        "rank": "S",
        "scores": {"confidentiality": 95, "integrity": 95, "availability": 95, "hygiene": 95},
        "clues_inspected": ["phishing-01-clue-1", "phishing-01-clue-2"],
        "risk": 0,
        "mistakes": 0
    })
    camps = await client.request("GET", "/campaigns")
    assert camps[0]["best_score"] == 95

    # Chơi lại CD-01 RPG với điểm thấp hơn (50) -> best_score vẫn phải giữ nguyên 95
    await client.request("POST", "/sessions/rpg/complete", {
        "campaign_id": "phishing",
        "choice_id": "phishing-01-shortcut",
        "score": 50,
        "rank": "D",
        "scores": {"confidentiality": 50, "integrity": 50, "availability": 50, "hygiene": 50},
        "clues_inspected": ["phishing-01-clue-1"],
        "risk": 40,
        "mistakes": 1
    })
    camps_recheck = await client.request("GET", "/campaigns")
    assert camps_recheck[0]["best_score"] == 95, "Điểm cao nhất (best_score) không được phép bị giảm khi chơi điểm thấp hơn!"


@pytest.mark.anyio
async def test_e2e_05_rpg_and_simulation_mode_coexistence():
    """
    Test 5: Kiểm tra tính tương thích và đồng bộ dữ liệu song song giữa 2 chế độ RPG 2D và Mô phỏng (Simulation).
    """
    uid = uuid.uuid4().hex[:6]
    email = f"coexist_{uid}@nexatech.vn"
    name = f"CoexistTester_{uid}"
    pwd = "CoexistPassword123!@"

    client = ApiClient()
    client.base_url = API_BASE

    reg = await client.request("POST", "/auth/register", {"email": email, "password": pwd, "display_name": name})
    client.token = reg["access_token"]

    # 1. Chơi CD-01 bằng chế độ RPG 2D
    rpg_res = await client.request("POST", "/sessions/rpg/complete", {
        "campaign_id": "phishing",
        "choice_id": "phishing-01-review",
        "score": 88,
        "rank": "A",
        "scores": {"confidentiality": 90, "integrity": 85, "availability": 85, "hygiene": 90},
        "clues_inspected": ["phishing-01-clue-1", "phishing-01-clue-2"],
        "risk": 5,
        "mistakes": 0
    })
    assert rpg_res["status"] == "ok"

    # 2. Kiểm tra chế độ Mô phỏng nhận biết CD-01 đã hoàn tất và CD-02 đã mở khóa
    camps = await client.request("GET", "/campaigns")
    assert camps[0]["completed"] is True
    assert camps[0]["best_score"] == 88
    assert camps[1]["unlocked"] is True

    # 3. Tiếp tục chơi CD-02 bằng chế độ Mô phỏng (Simulation)
    sim_sess = await client.request("POST", "/sessions", {"campaign_id": "account"})
    sim_id = sim_sess["id"]
    assert sim_sess["campaign_id"] == "account"

    # Soi bằng chứng trong chế độ mô phỏng
    await client.request("POST", f"/sessions/{sim_id}/inspect/account-01-clue-1")
    await client.request("POST", f"/sessions/{sim_id}/inspect/account-01-clue-2")

    # Đưa ra quyết định trong mô phỏng
    sim_dec = await client.request("POST", f"/sessions/{sim_id}/decision",
                                   payload={"choice_id": "account-01-review"},
                                   headers={"Idempotency-Key": f"sim_idemp_{uid}"})
    assert sim_dec is not None

    # 4. Kiểm tra hồ sơ cá nhân (Profile) và Leaderboard
    prof = await client.request("GET", "/profile")
    assert prof["user"]["display_name"] == name
    assert len(prof["progress"]) >= 1

    leaderboard = await client.request("GET", "/leaderboard")
    assert isinstance(leaderboard, list)
    user_entry = next((item for item in leaderboard if item["display_name"] == name), None)
    assert user_entry is not None, "Người dùng phải xuất hiện trên bảng xếp hạng với tổng điểm tích lũy!"

