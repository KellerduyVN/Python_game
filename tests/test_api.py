from uuid import uuid4

from fastapi.testclient import TestClient

from backend.app import app
from backend.database import SessionLocal
from backend.models import PlayerDecision
from backend.models import User
from backend.security import hash_password, issue_token
from sqlalchemy import select


def test_registration_rbac_progress_and_idempotent_decision():
    suffix = uuid4().hex[:10]
    email = f"agent-{suffix}@example.com"
    headers = {"Idempotency-Key": f"decision-{uuid4()}"}
    with TestClient(app) as client:
        assert client.get("/users/me").status_code == 401
        created = client.post("/auth/register", json={"email": email, "password": "secure-demo-password-2026", "display_name": "Test Agent"})
        assert created.status_code == 201
        token = created.json()["access_token"]
        auth = {"Authorization": f"Bearer {token}"}
        assert created.json()["user"]["role"] == "player"
        assert client.get("/admin/analytics", headers=auth).status_code == 403
        campaigns = client.get("/campaigns", headers=auth).json()
        assert len(campaigns) == 5 and campaigns[0]["unlocked"]
        start = client.post("/sessions", headers=auth, json={"campaign_id": "phishing", "score": 100000}).json()
        assert start["score"] == 70
        assert "score_effects" not in start["scenario"]["actions"][0]
        sid = start["id"]
        clue1, clue2 = start["scenario"]["clues"][:2]
        assert client.post(f"/sessions/{sid}/decision", headers={**auth, **headers},
                           json={"choice_id": start["scenario"]["actions"][0]["id"]}).status_code == 409
        for clue in (clue1, clue2):
            response = client.post(f"/sessions/{sid}/inspect/{clue['id']}", headers=auth)
            assert response.status_code == 200 and response.json()["detail"]
        action = start["scenario"]["actions"][0]
        first = client.post(f"/sessions/{sid}/decision", headers={**auth, **headers}, json={"choice_id": action["id"]})
        assert first.status_code == 200
        replay = client.post(f"/sessions/{sid}/decision", headers={**auth, **headers}, json={"choice_id": action["id"]})
        assert replay.json() == first.json()
        with SessionLocal() as db:
            decisions = db.scalars(select(PlayerDecision).where(PlayerDecision.session_id == sid)).all()
            assert len(decisions) == 1


def test_session_ownership_is_enforced():
    suffix = uuid4().hex[:10]
    with TestClient(app) as client:
        tokens = []
        for i in range(2):
            response = client.post("/auth/register", json={"email": f"owner-{suffix}-{i}@example.com",
                                      "password": "secure-demo-password-2026", "display_name": f"Owner {i}"})
            tokens.append(response.json()["access_token"])
        owner = {"Authorization": f"Bearer {tokens[0]}"}
        stranger = {"Authorization": f"Bearer {tokens[1]}"}
        session = client.post("/sessions", headers=owner, json={"campaign_id": "phishing"}).json()
        assert client.get(f"/sessions/{session['id']}", headers=stranger).status_code == 404


def test_branching_campaign_completes_and_unlocks_next_campaign():
    suffix = uuid4().hex[:10]
    with TestClient(app) as client:
        created = client.post("/auth/register", json={"email": f"campaign-{suffix}@example.com",
                                "password": "secure-demo-password-2026", "display_name": "Campaign Tester"})
        headers = {"Authorization": f"Bearer {created.json()['access_token']}"}
        session = client.post("/sessions", headers=headers, json={"campaign_id": "phishing"}).json()
        last_result = None
        visited = []
        for step in range(7):
            scenario = session["scenario"]
            visited.append(scenario["id"])
            for clue in scenario["clues"][:2]:
                assert client.post(f"/sessions/{session['id']}/inspect/{clue['id']}", headers=headers).status_code == 200
            action = scenario["actions"][-1] if step == 0 else scenario["actions"][1] if scenario["id"].endswith("-05") else scenario["actions"][0]
            last_result = client.post(f"/sessions/{session['id']}/decision",
                                      headers={**headers, "Idempotency-Key": str(uuid4())},
                                      json={"choice_id": action["id"]})
            assert last_result.status_code == 200, last_result.text
            if last_result.json()["completed"]:
                break
            session["scenario"] = last_result.json()["scenario"]
        assert last_result.json()["completed"]
        assert "phishing-02" in visited and "phishing-07" in visited
        campaigns = client.get("/campaigns", headers=headers).json()
        assert campaigns[1]["unlocked"]
        profile = client.get("/profile", headers=headers).json()
        assert profile["completed_campaigns"] == 1
        assert profile["progress"][0]["completed"]
        assert profile["achievements"][0]["earned"]
        assert profile["learning_recommendations"]
        board = client.get("/leaderboard", headers=headers).json()
        row = next(row for row in board if row["display_name"] == "Campaign Tester")
        assert row["achievements"] >= 1


def test_admin_can_view_analytics_and_manage_scenario_status():
    admin_id = str(uuid4())
    with SessionLocal() as db:
        db.add(User(id=admin_id, email=f"admin-{uuid4().hex[:8]}@example.com", display_name="Test Admin",
                    password_hash=hash_password("secure-demo-password-2026"), role="admin", active=True))
        db.commit()
    headers = {"Authorization": f"Bearer {issue_token(admin_id)}"}
    with TestClient(app) as client:
        analytics = client.get("/admin/analytics", headers=headers)
        assert analytics.status_code == 200
        assert {"campaign_performance", "scenario_performance", "learning_progress"} <= analytics.json().keys()
        scenarios = client.get("/admin/scenarios", headers=headers).json()
        assert len(scenarios) == 35
        scenario_id = scenarios[0]["id"]
        assert client.patch(f"/admin/scenarios/{scenario_id}/enabled?enabled=false", headers=headers).status_code == 200
        assert client.patch(f"/admin/scenarios/{scenario_id}/enabled?enabled=true", headers=headers).status_code == 200


def test_rpg_session_complete_persists_score_and_leaderboard():
    suffix = uuid4().hex[:10]
    email = f"rpg-{suffix}@example.com"
    with TestClient(app) as client:
        # 1. Register new player
        reg = client.post("/auth/register", json={
            "email": email, "password": "secure-demo-password-2026", "display_name": f"RPG Hero {suffix[:4]}"
        })
        assert reg.status_code == 201
        token = reg.json()["access_token"]
        auth = {"Authorization": f"Bearer {token}"}

        # 2. Initially campaigns are not completed
        camps = client.get("/campaigns", headers=auth).json()
        assert camps[0]["id"] == "phishing" and camps[0]["completed"] is False
        assert camps[1]["unlocked"] is False

        # 3. Submit RPG complete result
        rpg_payload = {
            "campaign_id": "phishing",
            "choice_id": "phishing-01-review",
            "score": 85,
            "rank": "A",
            "scores": {"confidentiality": 88, "integrity": 84, "availability": 80, "hygiene": 88},
            "clues_inspected": ["return_path_mismatch", "spf_dkim_fail"],
            "risk": 5,
            "mistakes": 0
        }
        res = client.post("/sessions/rpg/complete", headers=auth, json=rpg_payload)
        assert res.status_code == 200
        assert res.json()["completed"] is True
        assert res.json()["score"] == 85

        # 4. Campaigns endpoint must show completed and unlock campaign 2
        camps_after = client.get("/campaigns", headers=auth).json()
        assert camps_after[0]["completed"] is True
        assert camps_after[0]["best_score"] == 85
        assert camps_after[1]["unlocked"] is True

        # 5. Profile endpoint must reflect score and progress
        prof = client.get("/profile", headers=auth).json()
        assert prof["completed_campaigns"] >= 1
        assert prof["best_score"] >= 85

        # 6. Leaderboard must contain this player with best_score
        board = client.get("/leaderboard", headers=auth).json()
        match = next((row for row in board if row["display_name"] == f"RPG Hero {suffix[:4]}"), None)
        assert match is not None
        assert match["best_score"] == 85


def test_health_and_readiness_endpoints():
    with TestClient(app) as client:
        # Liveness probe
        res_live = client.get("/health")
        assert res_live.status_code == 200
        assert res_live.json()["status"] == "ok"
        assert res_live.json()["service"] == "cyberguard-api"

        # Readiness probe (Database ping)
        res_ready = client.get("/health/ready")
        assert res_ready.status_code == 200
        assert res_ready.json()["status"] == "ready"
        assert res_ready.json()["database"] == "connected"


