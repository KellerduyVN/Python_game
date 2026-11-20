"""
CyberGuard: Supabase PostgreSQL Restore Utility
Project: CyberGuard: Digital Defense
Branch: feature/rpg-2.0

Restores a previously exported CyberGuard JSON backup into a fresh
or existing Supabase PostgreSQL database with dependency order and integrity checks.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, text
from backend.models import (
    Base, User, Campaign, Scenario, Choice,
    ScenarioTransition, GameSession, PlayerDecision,
    PlayerProgress, ScoreEvent
)

MODEL_MAP = {
    "campaigns": Campaign,
    "scenarios": Scenario,
    "choices": Choice,
    "scenario_transitions": ScenarioTransition,
    "users": User,
    "player_progress": PlayerProgress,
    "game_sessions": GameSession,
    "player_decisions": PlayerDecision,
    "score_events": ScoreEvent
}

TABLES_ORDER = [
    "campaigns",
    "scenarios",
    "choices",
    "scenario_transitions",
    "users",
    "player_progress",
    "game_sessions",
    "player_decisions",
    "score_events",
    "alembic_version"
]


def normalize_db_url(url: str) -> tuple[str, dict]:
    if "@@" in url:
        parts = url.split("@@", 1)
        creds_part, host_part = parts[0], parts[1]
        scheme_and_user, raw_pass = creds_part.rsplit(":", 1)
        import urllib.parse
        encoded_pass = urllib.parse.quote_plus(raw_pass + "@")
        scheme = scheme_and_user.split("://")[0] + "://"
        user = scheme_and_user.split("://")[1]
        url = f"{scheme}{user}:{encoded_pass}@{host_part}"

    prefix = "postgresql+psycopg://"
    try:
        import psycopg  # noqa: F401
    except Exception:
        try:
            import pg8000  # noqa: F401
            prefix = "postgresql+pg8000://"
        except Exception:
            pass

    if url.startswith("postgres://"):
        url = url.replace("postgres://", prefix, 1)
    elif url.startswith("postgresql://") and not url.startswith("postgresql+"):
        url = url.replace("postgresql://", prefix, 1)

    connect_args = {}
    if "pg8000" in url:
        import ssl
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE
        connect_args = {"ssl_context": ssl_ctx}
    elif "supabase" in url or "sslmode" in url:
        connect_args = {"sslmode": "require"}

    return url, connect_args


def restore(backup_path: Path, database_url: str):
    if not backup_path.exists():
        print(f"[ERROR] Backup file not found: {backup_path}")
        sys.exit(1)

    with open(backup_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    meta = data.get("metadata", {})
    tables_data = data.get("tables", {})

    print("=" * 70)
    print("CYBERGUARD: DATABASE RESTORE UTILITY")
    print("=" * 70)
    print(f"Backup File:    {backup_path}")
    print(f"Timestamp:      {meta.get('timestamp')}")
    print(f"Tables Count:   {len(tables_data)}")

    # Normalize driver
    url, connect_args = normalize_db_url(database_url)
    engine = create_engine(url, pool_pre_ping=True, connect_args=connect_args)

    print("\n[INFO] Ensuring schema exists...")
    Base.metadata.create_all(bind=engine)

    total_restored = 0
    with engine.begin() as conn:
        for tbl in TABLES_ORDER:
            rows = tables_data.get(tbl, [])
            if not rows:
                continue

            model_cls = MODEL_MAP.get(tbl)
            if not model_cls:
                if tbl == "alembic_version":
                    conn.execute(text("CREATE TABLE IF NOT EXISTS alembic_version (version_num VARCHAR(32) PRIMARY KEY)"))
                    for r in rows:
                        v = r.get("version_num")
                        conn.execute(text("INSERT INTO alembic_version (version_num) VALUES (:v) ON CONFLICT DO NOTHING"), {"v": v})
                    print(f"  [RESTORED] alembic_version          : {len(rows)} records")
                continue

            inserted = 0
            for r in rows:
                row_dict = dict(r)
                # Parse datetime
                for col_name, val in list(row_dict.items()):
                    if col_name in ("created_at", "updated_at") and isinstance(val, str):
                        if val.endswith("Z"):
                            val = val[:-1] + "+00:00"
                        row_dict[col_name] = datetime.datetime.fromisoformat(val)

                # Check if exists
                pk = row_dict.get("id")
                exists = conn.execute(text(f"SELECT 1 FROM {tbl} WHERE id = :id"), {"id": pk}).scalar()
                if not exists:
                    conn.execute(model_cls.__table__.insert().values(**row_dict))
                    inserted += 1

            total_restored += inserted
            curr_cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"  [RESTORED] {tbl:25}: {inserted:5} inserted | Total in DB: {curr_cnt}")

    print("\n" + "=" * 70)
    print(f"[SUCCESS] Restore completed! Newly inserted records: {total_restored}")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Restore CyberGuard database from JSON backup.")
    parser.add_argument("--file", required=True, help="Path to JSON backup file")
    parser.add_argument("--url", default=os.getenv("DATABASE_URL", ""),
                        help="Target PostgreSQL database URL")
    args = parser.parse_args()

    db_url = args.url or os.getenv("DATABASE_URL")
    if not db_url:
        print("[ERROR] DATABASE_URL must be specified via --url or environment variable.")
        sys.exit(1)

    restore(Path(args.file), db_url)
