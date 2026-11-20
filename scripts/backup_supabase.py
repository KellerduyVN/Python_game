"""
CyberGuard: Supabase PostgreSQL Backup Utility
Project: CyberGuard: Digital Defense
Branch: feature/rpg-2.0

Creates a timestamped, structured SQL/JSON backup of all CyberGuard tables
from Supabase PostgreSQL directly to local machine storage.
Never logs passwords or commits private credentials.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
from pathlib import Path

# Ensure project root in sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, text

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


def backup(database_url: str, output_dir: Path | None = None) -> Path:
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = output_dir or (ROOT / "database" / "backups")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"cyberguard_backup_{timestamp}.json"

    print("=" * 70)
    print("CYBERGUARD: DATABASE BACKUP EXPORTER")
    print("=" * 70)
    print(f"Timestamp:  {timestamp}")
    print(f"Output:     {out_file}")

    # Normalize driver
    url, connect_args = normalize_db_url(database_url)
    engine = create_engine(url, pool_pre_ping=True, connect_args=connect_args)

    backup_payload = {
        "metadata": {
            "project": "CyberGuard: Digital Defense",
            "branch": "feature/rpg-2.0",
            "timestamp": timestamp,
            "table_count": len(TABLES_ORDER)
        },
        "tables": {}
    }

    total_records = 0
    with engine.connect() as conn:
        for tbl in TABLES_ORDER:
            # Check if table exists
            exists = conn.execute(text(f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' AND table_name = '{tbl}'
                );
            """)).scalar()

            if not exists:
                print(f"  [SKIP] Table '{tbl}' does not exist.")
                continue

            rows = conn.execute(text(f"SELECT * FROM {tbl}")).mappings().all()
            row_list = []
            for r in rows:
                row_dict = {}
                for k, v in dict(r).items():
                    if isinstance(v, (datetime.datetime, datetime.date)):
                        row_dict[k] = v.isoformat()
                    else:
                        row_dict[k] = v
                row_list.append(row_dict)

            backup_payload["tables"][tbl] = row_list
            count = len(row_list)
            total_records += count
            print(f"  [BACKED UP] {tbl:25}: {count:5} records")

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(backup_payload, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print(f"[SUCCESS] Backup completed! Total records saved: {total_records}")
    print(f"[STORAGE] Stored at: {out_file}")
    print("=" * 70)
    return out_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backup CyberGuard PostgreSQL database to JSON.")
    parser.add_argument("--url", default=os.getenv("DATABASE_URL", ""),
                        help="Database connection URL (or set DATABASE_URL env var)")
    parser.add_argument("--out-dir", default=None,
                        help="Directory to save backup file")
    args = parser.parse_args()

    db_url = args.url or os.getenv("DATABASE_URL")
    if not db_url:
        print("[ERROR] DATABASE_URL must be provided via --url or environment variable.")
        sys.exit(1)

    backup(db_url, Path(args.out_dir) if args.out_dir else None)
