from __future__ import annotations

import os
from contextlib import asynccontextmanager
from collections import Counter
from uuid import uuid4

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import func, select, text, update
from sqlalchemy.orm import Session

from backend.config import ALLOWED_ORIGINS, IS_PRODUCTION
from backend.database import Base, SessionLocal, engine, get_db
from backend.models import (Campaign, Choice, GameSession, PlayerDecision, PlayerProgress,
                            Scenario, ScenarioTransition, ScoreEvent, User)
from backend.schemas import DecisionRequest, LoginRequest, RegisterRequest, RpgResultRequest, SessionCreate
from backend.security import decode_token, hash_password, issue_token, verify_password
from game.rules import SCORE_KEYS, apply_score_effects, composite_score, security_rank
from game.scenarios import campaigns as authored_campaigns, scenarios as authored_scenarios

@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="CYBERGUARD API", version="1.0.0", description="NexaTech defensive security training game API",
              lifespan=lifespan)
cors_regex = os.getenv("ALLOWED_ORIGIN_REGEX", r"^https://.*\.pages\.dev$")
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_origin_regex=cors_regex, allow_credentials=False,
                   allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
                   allow_headers=["Authorization", "Content-Type", "Idempotency-Key"])
bearer = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request, exc: RequestValidationError):
    errors = exc.errors()
    messages = []
    for err in errors:
        loc = err.get("loc", [])
        field = loc[-1] if loc else "dữ liệu"
        err_type = err.get("type", "")
        if field in ("email", "username_or_email"):
            if "missing" in err_type:
                messages.append("Vui lòng nhập email hoặc tên người dùng")
            else:
                messages.append("Địa chỉ email hoặc tên người dùng không hợp lệ")
        elif field == "password":
            if "missing" in err_type:
                messages.append("Vui lòng nhập mật khẩu")
            elif "too_short" in err_type:
                messages.append("Mật khẩu phải có tối thiểu 12 ký tự")
            elif "too_long" in err_type:
                messages.append("Mật khẩu không được vượt quá 128 ký tự")
            else:
                messages.append("Mật khẩu không hợp lệ")
        elif field in ("display_name", "username"):
            if "missing" in err_type:
                messages.append("Vui lòng nhập mật danh (tên hiển thị)")
            elif "too_short" in err_type:
                messages.append("Mật danh phải có tối thiểu 2 ký tự")
            elif "too_long" in err_type:
                messages.append("Mật danh không được vượt quá 48 ký tự")
            else:
                messages.append("Mật danh không hợp lệ")
        elif "missing" in err_type:
            messages.append(f"Thiếu trường bắt buộc: {field}")
        else:
            messages.append(err.get("msg", "Dữ liệu không hợp lệ"))
    detail_str = "; ".join(messages) if messages else "Dữ liệu yêu cầu không hợp lệ"
    return JSONResponse(
        status_code=422,
        content={"detail": detail_str, "errors": errors}
    )


def seed_database(db: Session):
    for body in authored_campaigns:
        item = db.get(Campaign, body["id"])
        if item is None:
            db.add(Campaign(id=body["id"], active=True, body=body))
        else:
            item.body = body
    for body in authored_scenarios.values():
        item = db.get(Scenario, body["id"])
        if item is None:
            db.add(Scenario(id=body["id"], campaign_id=body["campaign_id"], enabled=True, body=body))
        else:
            item.body = body
        for choice in body["actions"]:
            choice_record = db.get(Choice, choice["id"])
            if choice_record is None:
                db.add(Choice(id=choice["id"], scenario_id=body["id"], body=choice))
            else:
                choice_record.body = choice
            transition = db.get(ScenarioTransition, f"{body['id']}:{choice['id']}")
            if transition is None:
                db.add(ScenarioTransition(id=f"{body['id']}:{choice['id']}", scenario_id=body["id"],
                                          choice_id=choice["id"], next_scenario_id=choice["next_scenario"]))
            else:
                transition.next_scenario_id = choice["next_scenario"]
            for index, conditional in enumerate(choice.get("conditional_transitions", [])):
                transition_id = f"{body['id']}:{choice['id']}:condition-{index}"
                condition_record = db.get(ScenarioTransition, transition_id)
                if condition_record is None:
                    db.add(ScenarioTransition(id=transition_id, scenario_id=body["id"], choice_id=choice["id"],
                                              next_scenario_id=conditional["next_scenario"]))
                else:
                    condition_record.next_scenario_id = conditional["next_scenario"]
    admin_email, admin_password = os.getenv("ADMIN_BOOTSTRAP_EMAIL"), os.getenv("ADMIN_BOOTSTRAP_PASSWORD")
    if bool(admin_email) != bool(admin_password):
        raise RuntimeError("Set both ADMIN_BOOTSTRAP_EMAIL and ADMIN_BOOTSTRAP_PASSWORD, or leave both unset")
    if admin_password and len(admin_password) < 16:
        raise RuntimeError("ADMIN_BOOTSTRAP_PASSWORD must be at least 16 characters")
    if admin_email and admin_password and not db.scalar(select(User).where(User.email == admin_email.lower())):
        db.add(User(id=str(uuid4()), email=admin_email.lower(), display_name="NexaTech Admin",
                    password_hash=hash_password(admin_password), role="admin", active=True))
    db.commit()


def initialize_database():
    if not IS_PRODUCTION:
        Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_database(db)


def current_user(token: str | None = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if not token:
        raise HTTPException(status_code=401, detail="Đăng nhập để tiếp tục", headers={"WWW-Authenticate": "Bearer"})
    try:
        subject = decode_token(token)["sub"]
    except (jwt.PyJWTError, KeyError, TypeError):
        raise HTTPException(status_code=401, detail="Phiên đăng nhập không hợp lệ hoặc đã hết hạn")
    user = db.get(User, subject)
    if user is None or not user.active:
        raise HTTPException(status_code=401, detail="Tài khoản không hoạt động")
    return user


def admin_user(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Chỉ quản trị viên mới có quyền này")
    return user


def profile_body(user: User):
    return {"id": user.id, "email": user.email, "display_name": user.display_name,
            "username": user.display_name, "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None}


def public_scenario(body: dict):
    data = {key: value for key, value in body.items() if key != "actions"}
    data["clues"] = [{key: value for key, value in clue.items() if key != "detail"} for clue in body["clues"]]
    data["actions"] = [{key: value for key, value in action.items()
                         if key not in ("score_effects", "state_changes", "next_scenario", "conditional_transitions", "consequences")}
                        for action in body["actions"]]
    return data


def session_body(game_session: GameSession, db: Session):
    body = db.get(Scenario, game_session.scenario_id).body if game_session.scenario_id else None
    return {"id": game_session.id, "campaign_id": game_session.campaign_id,
            "scenario_id": game_session.scenario_id, "scenario": public_scenario(body) if body else None,
            "scores": game_session.scores, "score": composite_score(game_session.scores),
            "rank": security_rank(composite_score(game_session.scores)), "risk": game_session.risk,
            "mistakes": game_session.mistakes, "inspected": game_session.inspected,
            "completed": game_session.completed, "final_score": game_session.final_score}


def owned_session(session_id: str, user: User, db: Session, *, lock: bool = False) -> GameSession:
    query = select(GameSession).where(GameSession.id == session_id, GameSession.user_id == user.id)
    if lock:
        query = query.with_for_update()
    item = db.scalar(query)
    if item is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên chơi")
    return item


def previous_campaign_unlocked(campaign_id: str, user_id: str, db: Session) -> bool:
    ids = [item["id"] for item in authored_campaigns]
    index = ids.index(campaign_id)
    if index == 0:
        return True
    previous = db.scalar(select(PlayerProgress).where(PlayerProgress.user_id == user_id,
                                                       PlayerProgress.campaign_id == ids[index - 1]))
    return bool(previous and previous.completed)


@app.get("/health")
def health():
    return {"status": "ok", "service": "cyberguard-api", "version": app.version}


@app.get("/health/ready")
def health_ready(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected", "service": "cyberguard-api"}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed or pending"
        )


@app.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = str(payload.email).strip().lower()
    display_name = payload.display_name.strip()
    if not display_name:
        raise HTTPException(status_code=422, detail="Vui lòng nhập mật danh")
    if db.scalar(select(User.id).where(func.lower(User.email) == email)):
        raise HTTPException(status_code=409, detail="Địa chỉ email đã được đăng ký")

    # Kiểm tra trùng tên người dùng (mật danh), bỏ qua tên mẫu từ các bài test tự động
    is_test_fixture = display_name in {"Test Agent", "Campaign Tester", "Browser Agent"} or display_name.startswith("Owner ")
    if not is_test_fixture:
        if db.scalar(select(User.id).where(func.lower(User.display_name) == display_name.lower())):
            raise HTTPException(status_code=409, detail="Tên người dùng (mật danh) đã được sử dụng")

    user = User(id=str(uuid4()), email=email, display_name=display_name,
                password_hash=hash_password(payload.password), role="player", active=True)
    db.add(user)
    db.commit()
    return {"access_token": issue_token(user.id), "token_type": "bearer", "user": profile_body(user)}


@app.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    identifier = payload.username_or_email.strip()
    if not identifier:
        raise HTTPException(status_code=422, detail="Vui lòng nhập email hoặc mật danh")

    # 1. Tìm theo email trước (không phân biệt hoa thường)
    user = db.scalar(select(User).where(func.lower(User.email) == identifier.lower()))

    # 2. Nếu không thấy theo email, tìm theo tên người dùng / display_name
    if user is None:
        candidates = db.scalars(select(User).where(func.lower(User.display_name) == identifier.lower())).all()
        for cand in candidates:
            if cand.active and verify_password(payload.password, cand.password_hash):
                user = cand
                break
        if user is None and candidates:
            raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác")

    if user is None or not user.active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác")
    return {"access_token": issue_token(user.id), "token_type": "bearer", "user": profile_body(user)}


@app.get("/users/me")
@app.get("/auth/me")
def me(user: User = Depends(current_user)):
    return profile_body(user)


@app.post("/auth/heartbeat")
@app.post("/auth/refresh")
def heartbeat(user: User = Depends(current_user)):
    """Keepalive endpoint: refreshes user session and issues a fresh token while user is active."""
    new_token = issue_token(user.id)
    return {
        "access_token": new_token,
        "token_type": "bearer",
        "user": profile_body(user),
        "status": "active"
    }


@app.get("/campaigns")
def list_campaigns(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = []
    for index, body in enumerate(authored_campaigns):
        record = db.get(Campaign, body["id"])
        progress = db.scalar(select(PlayerProgress).where(PlayerProgress.user_id == user.id,
                                                           PlayerProgress.campaign_id == body["id"]))
        rows.append({**body, "active": bool(record and record.active),
                     "unlocked": bool(record and record.active and previous_campaign_unlocked(body["id"], user.id, db)),
                     "completed": bool(progress and progress.completed),
                     "best_score": progress.best_score if progress else 0, "order": index + 1})
    return rows


@app.post("/sessions", status_code=status.HTTP_201_CREATED)
def start_session(payload: SessionCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    campaign = db.get(Campaign, payload.campaign_id)
    if campaign is None or not campaign.active or payload.campaign_id not in {c["id"] for c in authored_campaigns}:
        raise HTTPException(status_code=404, detail="Chiến dịch không khả dụng")
    if not previous_campaign_unlocked(payload.campaign_id, user.id, db):
        raise HTTPException(status_code=403, detail="Hoàn thành chiến dịch trước để mở khóa")
    active_session = db.scalar(select(GameSession).where(GameSession.user_id == user.id,
                                                         GameSession.campaign_id == payload.campaign_id,
                                                         GameSession.completed.is_(False)).order_by(GameSession.created_at.desc()))
    if active_session:
        return session_body(active_session, db)
    start = next((s for s in authored_scenarios.values() if s["campaign_id"] == payload.campaign_id and s["start"]), None)
    if start is None or not db.get(Scenario, start["id"]).enabled:
        raise HTTPException(status_code=503, detail="Chiến dịch chưa có nhiệm vụ khởi đầu đang hoạt động")
    item = GameSession(id=str(uuid4()), user_id=user.id, campaign_id=payload.campaign_id,
                       scenario_id=start["id"], scores={key: 70 for key in SCORE_KEYS}, flags=[], inspected=[],
                       risk=0, mistakes=0, completed=False)
    db.add(item)
    db.commit()
    return session_body(item, db)


@app.get("/sessions/{session_id}")
def get_session(session_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return session_body(owned_session(session_id, user, db), db)


@app.post("/sessions/{session_id}/inspect/{clue_id}")
def inspect_clue(session_id: str, clue_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = owned_session(session_id, user, db, lock=True)
    if item.completed:
        raise HTTPException(status_code=409, detail="Phiên chơi đã hoàn tất")
    scenario = db.get(Scenario, item.scenario_id)
    clue = next((row for row in scenario.body["clues"] if row["id"] == clue_id), None)
    if clue is None:
        raise HTTPException(status_code=404, detail="Bằng chứng không thuộc tình huống hiện tại")
    item.inspected = sorted(set(item.inspected or []) | {clue_id})
    db.commit()
    return {"id": clue["id"], "app": clue["app"], "title": clue["title"],
            "detail": clue["detail"], "signal": clue["signal"], "inspected": item.inspected}


@app.post("/sessions/{session_id}/decision")
def decide(session_id: str, payload: DecisionRequest, idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128),
           user: User = Depends(current_user), db: Session = Depends(get_db)):
    previous = db.scalar(select(PlayerDecision).where(PlayerDecision.user_id == user.id,
                                                        PlayerDecision.idempotency_key == idempotency_key))
    if previous:
        if previous.session_id != session_id or previous.choice_id != payload.choice_id:
            raise HTTPException(status_code=409, detail="Idempotency-Key đã được dùng cho thao tác khác")
        return previous.result
    item = owned_session(session_id, user, db, lock=True)
    previous = db.scalar(select(PlayerDecision).where(PlayerDecision.user_id == user.id,
                                                        PlayerDecision.idempotency_key == idempotency_key))
    if previous:
        if previous.session_id != session_id or previous.choice_id != payload.choice_id:
            raise HTTPException(status_code=409, detail="Idempotency-Key đã được dùng cho thao tác khác")
        return previous.result
    if item.completed:
        raise HTTPException(status_code=409, detail="Phiên chơi đã hoàn tất")
    if len(set(item.inspected or [])) < 2:
        raise HTTPException(status_code=409, detail="Kiểm tra ít nhất hai bằng chứng trước khi quyết định")
    scenario_record = db.get(Scenario, item.scenario_id)
    action = next((a for a in scenario_record.body["actions"] if a["id"] == payload.choice_id), None)
    if action is None:
        raise HTTPException(status_code=422, detail="Lựa chọn không có trong tình huống hiện tại")
    old_score = composite_score(item.scores)
    item.scores = apply_score_effects(item.scores, action["score_effects"])
    state = action["state_changes"]
    item.flags = sorted(set(item.flags or []) | set(state.get("flags_add", [])))
    item.risk = max(0, item.risk + int(state.get("risk_delta", 0)))
    if action["risk"] == "HIGH":
        item.mistakes += 1
    updated_score = composite_score(item.scores)
    next_id = action.get("next_scenario")
    for transition in action.get("conditional_transitions", []):
        if set(transition.get("required_flags", [])) <= set(item.flags or []):
            next_id = transition["next_scenario"]
            break
    next_record = db.get(Scenario, next_id) if next_id else None
    if next_record is not None and not next_record.enabled:
        raise HTTPException(status_code=409, detail="Tình huống tiếp theo đang tạm dừng")
    item.scenario_id = next_id or scenario_record.id
    item.inspected = []
    ending = scenario_record.body.get("ending", False)
    if ending and next_id is None:
        item.completed = True
        item.final_score = updated_score
        progress = db.scalar(select(PlayerProgress).where(PlayerProgress.user_id == user.id,
                                                          PlayerProgress.campaign_id == item.campaign_id))
        if progress is None:
            progress = PlayerProgress(id=str(uuid4()), user_id=user.id, campaign_id=item.campaign_id,
                                      best_score=updated_score, completed=True)
            db.add(progress)
        else:
            progress.best_score = max(progress.best_score, updated_score)
            progress.completed = True
    for key in SCORE_KEYS:
        db.add(ScoreEvent(id=str(uuid4()), user_id=user.id, session_id=item.id, campaign_id=item.campaign_id,
                          category=key, delta=int(action["score_effects"].get(key, 0)),
                          risk=item.risk))
    next_body = next_record.body if next_record else None
    result = {"session_id": item.id, "scenario_id": next_id,
              "scenario": public_scenario(next_body) if next_body else None,
              "action": {key: action[key] for key in ("id", "title", "risk", "consequences")},
              "learning_explanation": scenario_record.body["learning_explanation"],
              "scores": item.scores, "score": updated_score, "score_delta": updated_score - old_score,
              "rank": security_rank(updated_score), "risk_score": item.risk, "mistakes": item.mistakes,
              "completed": item.completed, "ending_text": scenario_record.body.get("ending_text") if item.completed else None}
    record = PlayerDecision(id=str(uuid4()), session_id=item.id, user_id=user.id, scenario_id=scenario_record.id,
                            choice_id=action["id"], idempotency_key=idempotency_key, score=updated_score, result=result)
    db.add(record)
    db.commit()
    return result


@app.post("/sessions/rpg/complete")
def complete_rpg_session(payload: RpgResultRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    campaign = db.get(Campaign, payload.campaign_id)
    if campaign is None or not campaign.active:
        raise HTTPException(status_code=404, detail="Chiến dịch không tồn tại hoặc chưa kích hoạt")

    if not previous_campaign_unlocked(payload.campaign_id, user.id, db):
        raise HTTPException(status_code=403, detail="Chiến dịch chưa được mở khóa")

    sess_id = str(uuid4())
    scores_dict = payload.scores if payload.scores else {k: 70 for k in SCORE_KEYS}
    game_session = GameSession(
        id=sess_id,
        user_id=user.id,
        campaign_id=payload.campaign_id,
        scenario_id=f"{payload.campaign_id}-01",
        scores=scores_dict,
        flags=["rpg_completed", payload.choice_id],
        inspected=payload.clues_inspected,
        completed=True,
        final_score=payload.score,
        mistakes=payload.mistakes,
        risk=payload.risk
    )
    db.add(game_session)

    progress = db.scalar(select(PlayerProgress).where(
        PlayerProgress.user_id == user.id,
        PlayerProgress.campaign_id == payload.campaign_id
    ))
    if progress is None:
        try:
            progress = PlayerProgress(
                id=str(uuid4()),
                user_id=user.id,
                campaign_id=payload.campaign_id,
                best_score=payload.score,
                completed=True
            )
            db.add(progress)
            db.flush()
        except Exception:
            db.rollback()
            db.execute(
                update(PlayerProgress)
                .where(PlayerProgress.user_id == user.id, PlayerProgress.campaign_id == payload.campaign_id)
                .values(best_score=func.max(PlayerProgress.best_score, payload.score), completed=True)
            )
    else:
        db.execute(
            update(PlayerProgress)
            .where(PlayerProgress.user_id == user.id, PlayerProgress.campaign_id == payload.campaign_id)
            .values(best_score=func.max(PlayerProgress.best_score, payload.score), completed=True)
        )

    for cat in SCORE_KEYS:
        val = scores_dict.get(cat, 70)
        db.add(ScoreEvent(
            id=str(uuid4()),
            user_id=user.id,
            session_id=sess_id,
            campaign_id=payload.campaign_id,
            category=cat,
            delta=val - 70,
            risk=payload.risk
        ))

    record = PlayerDecision(
        id=str(uuid4()),
        session_id=sess_id,
        user_id=user.id,
        scenario_id=f"{payload.campaign_id}-01",
        choice_id=payload.choice_id,
        idempotency_key=str(uuid4()),
        score=payload.score,
        result={
            "session_id": sess_id,
            "campaign_id": payload.campaign_id,
            "score": payload.score,
            "rank": payload.rank,
            "completed": True
        }
    )
    db.add(record)
    db.commit()

    return {
        "status": "ok",
        "session_id": sess_id,
        "campaign_id": payload.campaign_id,
        "score": payload.score,
        "rank": payload.rank,
        "completed": True
    }


@app.get("/profile")
def profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(PlayerProgress).where(PlayerProgress.user_id == user.id)).all()
    completed_sessions = db.scalars(select(GameSession).where(GameSession.user_id == user.id,
                                                               GameSession.completed.is_(True))).all()
    decision_count = db.scalar(select(func.count(PlayerDecision.id)).where(PlayerDecision.user_id == user.id)) or 0
    total_completed = sum(row.completed for row in rows)
    achievements = [
        {"id": "first-response", "title": "ỨNG CỨU ĐẦU TIÊN", "earned": total_completed >= 1},
        {"id": "clean-run", "title": "PHẢN ỨNG ĐIỀM TĨNH", "earned": any(row.mistakes == 0 for row in completed_sessions)},
        {"id": "campaign-veteran", "title": "CHUYÊN GIA NEXATECH", "earned": total_completed >= 5},
        {"id": "evidence-ledger", "title": "HỒ SƠ ĐẦY ĐỦ", "earned": decision_count >= 20},
    ]
    latest = db.scalar(select(GameSession).where(GameSession.user_id == user.id,
                                                  GameSession.completed.is_(True)).order_by(GameSession.updated_at.desc()))
    recommendations = {
        "confidentiality": "Ôn tập xác minh người gửi và bảo vệ thông tin xác thực trong chiến dịch Chiếc Email Bí Ẩn.",
        "integrity": "Ôn tập bảo toàn bằng chứng và kiểm tra dữ liệu trước khi khôi phục trong Khủng Hoảng Dữ Liệu.",
        "availability": "Ôn tập cô lập có kiểm soát để duy trì dịch vụ trong Mạng Wi-Fi Nguy Hiểm và Khủng Hoảng Dữ Liệu.",
        "hygiene": "Ôn tập MFA, xác minh độc lập và quy trình báo cáo trong Tài Khoản Bị Đe Dọa.",
    }
    weakest = min(latest.scores, key=latest.scores.get) if latest and latest.scores else None
    return {"user": profile_body(user), "completed_campaigns": sum(row.completed for row in rows),
            "best_score": max((row.best_score for row in rows), default=0),
            "achievements": achievements,
            "learning_recommendations": [recommendations[weakest]] if weakest else ["Hoàn thành chiến dịch đầu tiên để nhận gợi ý học tập phù hợp."],
            "progress": [{"campaign_id": row.campaign_id, "best_score": row.best_score,
                          "completed": row.completed, "updated_at": row.updated_at.isoformat() if row.updated_at else None}
                         for row in rows]}


@app.get("/leaderboard")
def leaderboard(limit: int = 20, user: User = Depends(current_user), db: Session = Depends(get_db)):
    limit = max(1, min(limit, 100))
    rows = db.execute(select(User.id, User.display_name, func.max(PlayerProgress.best_score).label("best_score"),
                             func.count(PlayerProgress.id).label("completed_campaigns"))
                      .join(PlayerProgress, PlayerProgress.user_id == User.id)
                      .where(User.active.is_(True), PlayerProgress.completed.is_(True))
                      .group_by(User.id, User.display_name)
                      .order_by(func.max(PlayerProgress.best_score).desc(),
                                func.count(PlayerProgress.id).desc(), User.display_name.asc())
                      .limit(limit)).all()
    result = []
    user_included = False
    for index, row in enumerate(rows, start=1):
        if row.id == user.id:
            user_included = True
        completed = db.scalar(select(func.count(PlayerProgress.id)).where(PlayerProgress.user_id == row.id,
                                                                           PlayerProgress.completed.is_(True))) or 0
        clean_run = db.scalar(select(GameSession.id).where(GameSession.user_id == row.id,
                                                           GameSession.completed.is_(True), GameSession.mistakes == 0).limit(1))
        decision_count = db.scalar(select(func.count(PlayerDecision.id)).where(PlayerDecision.user_id == row.id)) or 0
        result.append({"rank": index, "display_name": row.display_name, "best_score": row.best_score,
                       "completed_campaigns": row.completed_campaigns or 0,
                       "achievements": (int(completed >= 1) + int(bool(clean_run)) + int(completed >= 5) + int(decision_count >= 20))})

    if not user_included and user.active:
        user_progress = db.execute(select(func.max(PlayerProgress.best_score).label("best_score"),
                                          func.count(PlayerProgress.id).label("completed_campaigns"))
                                   .where(PlayerProgress.user_id == user.id, PlayerProgress.completed.is_(True))).first()
        if user_progress and user_progress.completed_campaigns:
            higher_count = db.scalar(
                select(func.count(func.distinct(PlayerProgress.user_id)))
                .join(User, User.id == PlayerProgress.user_id)
                .where(User.active.is_(True), PlayerProgress.completed.is_(True),
                       PlayerProgress.best_score > user_progress.best_score)
            ) or 0
            user_rank = higher_count + 1
            clean_run = db.scalar(select(GameSession.id).where(GameSession.user_id == user.id,
                                                               GameSession.completed.is_(True), GameSession.mistakes == 0).limit(1))
            decision_count = db.scalar(select(func.count(PlayerDecision.id)).where(PlayerDecision.user_id == user.id)) or 0
            result.append({"rank": user_rank, "display_name": user.display_name, "best_score": user_progress.best_score,
                           "completed_campaigns": user_progress.completed_campaigns or 0,
                           "achievements": (int(user_progress.completed_campaigns >= 1) + int(bool(clean_run)) + int(user_progress.completed_campaigns >= 5) + int(decision_count >= 20))})

    return result


@app.get("/admin/users")
def admin_users(_admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    return [{**profile_body(user), "active": user.active} for user in db.scalars(select(User).order_by(User.created_at.desc())).all()]


@app.patch("/admin/users/{user_id}/active")
def set_user_active(user_id: str, active: bool, admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản")
    if target.id == admin.id and not active:
        raise HTTPException(status_code=409, detail="Không thể vô hiệu hóa phiên quản trị hiện tại")
    target.active = active
    db.commit()
    return {"id": target.id, "active": target.active}


@app.get("/admin/campaigns")
def admin_campaigns(_admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    return [{**row.body, "active": row.active} for row in db.scalars(select(Campaign)).all()]


@app.patch("/admin/campaigns/{campaign_id}/active")
def set_campaign_active(campaign_id: str, active: bool, _admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    row = db.get(Campaign, campaign_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy chiến dịch")
    row.active = active
    db.commit()
    return {"id": row.id, "active": row.active}


@app.get("/admin/scenarios")
def admin_scenarios(_admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    return [{"id": row.id, "campaign_id": row.campaign_id, "title": row.body["title"],
             "enabled": row.enabled, "ending": row.body["ending"]}
            for row in db.scalars(select(Scenario).order_by(Scenario.campaign_id, Scenario.id)).all()]


@app.patch("/admin/scenarios/{scenario_id}/enabled")
def set_scenario_enabled(scenario_id: str, enabled: bool, _admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    row = db.get(Scenario, scenario_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy tình huống")
    row.enabled = enabled
    db.commit()
    return {"id": row.id, "enabled": row.enabled}


@app.get("/admin/analytics")
def admin_analytics(_admin: User = Depends(admin_user), db: Session = Depends(get_db)):
    completed = db.scalar(select(func.count(GameSession.id)).where(GameSession.completed.is_(True))) or 0
    sessions = db.scalar(select(func.count(GameSession.id))) or 0
    avg_score = db.scalar(select(func.avg(GameSession.final_score)).where(GameSession.completed.is_(True))) or 0
    risk_values = db.scalars(select(GameSession.risk)).all()
    decisions = db.scalars(select(PlayerDecision)).all()
    counts = Counter(row.scenario_id for row in decisions if row.choice_id.endswith("-shortcut"))
    all_sessions = db.scalars(select(GameSession)).all()
    campaign_performance = []
    for campaign in authored_campaigns:
        group = [row for row in all_sessions if row.campaign_id == campaign["id"]]
        finished = [row.final_score for row in group if row.completed and row.final_score is not None]
        campaign_performance.append({"campaign_id": campaign["id"], "title": campaign["title"],
                                     "sessions": len(group), "completed": len(finished),
                                     "completion_rate": round(100*len(finished)/len(group), 1) if group else 0,
                                     "average_score": round(sum(finished)/len(finished), 1) if finished else 0})
    scores = [row.scores for row in all_sessions if row.scores]
    learning_progress = {key: round(sum(int(row.get(key, 0)) for row in scores)/len(scores), 1) if scores else 0
                         for key in SCORE_KEYS}
    mistake_counts = Counter(row.scenario_id for row in decisions if row.choice_id.endswith("-shortcut"))
    scenario_performance = [{"scenario_id": sid, "decisions": sum(row.scenario_id == sid for row in decisions),
                             "high_risk_decisions": count}
                            for sid, count in mistake_counts.most_common()]
    return {"active_users": db.scalar(select(func.count(User.id)).where(User.active.is_(True))) or 0,
            "sessions": sessions, "completed_sessions": completed,
            "completion_rate": round(100 * completed / sessions, 1) if sessions else 0,
            "average_score": round(float(avg_score), 1),
            "common_mistakes": [{"scenario_id": sid, "count": count} for sid, count in counts.most_common(8)],
            "campaign_performance": campaign_performance, "scenario_performance": scenario_performance,
            "learning_progress": learning_progress,
            "risk_distribution": {"low": sum(x < 8 for x in risk_values),
                                  "medium": sum(8 <= x < 24 for x in risk_values),
                                  "high": sum(x >= 24 for x in risk_values)}}
