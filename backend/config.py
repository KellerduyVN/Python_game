from __future__ import annotations

import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def _normalize_database_url(url: str) -> str:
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
    return url


DATABASE_URL = _normalize_database_url(os.getenv("DATABASE_URL", f"sqlite:///{(ROOT / 'database' / 'cyberguard.db').as_posix()}"))
SECRET_KEY = os.getenv("SECRET_KEY") or "cyberguard-secret-key-stable-local-development-2026"
TOKEN_TTL_MINUTES = int(os.getenv("TOKEN_TTL_MINUTES", "5256000"))
ALLOWED_ORIGINS = [origin.strip() for origin in (
    os.getenv("ALLOWED_ORIGINS") or os.getenv("CORS_ORIGINS") or "http://localhost:8000,http://127.0.0.1:8000,http://localhost:8080,http://127.0.0.1:8080"
).split(",") if origin.strip()]
IS_PRODUCTION = os.getenv("ENVIRONMENT", "development").lower() == "production"
if IS_PRODUCTION and not os.getenv("SECRET_KEY"):
    raise RuntimeError("SECRET_KEY must be configured in production")
if IS_PRODUCTION and not (os.getenv("ALLOWED_ORIGINS") or os.getenv("CORS_ORIGINS")):
    raise RuntimeError("ALLOWED_ORIGINS or CORS_ORIGINS must be explicitly configured in production")
if IS_PRODUCTION and not os.getenv("DATABASE_URL"):
    raise RuntimeError("DATABASE_URL must point to PostgreSQL in production")
if IS_PRODUCTION and not DATABASE_URL.startswith("postgresql+"):
    raise RuntimeError("Production persistence must use PostgreSQL")
if IS_PRODUCTION and not (os.getenv("ADMIN_BOOTSTRAP_EMAIL") and os.getenv("ADMIN_BOOTSTRAP_PASSWORD")):
    raise RuntimeError("ADMIN_BOOTSTRAP_EMAIL and ADMIN_BOOTSTRAP_PASSWORD are required in production")
