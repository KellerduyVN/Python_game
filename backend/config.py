from __future__ import annotations

import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(ROOT / 'database' / 'cyberguard.db').as_posix()}")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
SECRET_KEY = os.getenv("SECRET_KEY") or "cyberguard-secret-key-stable-local-development-2026"
TOKEN_TTL_MINUTES = int(os.getenv("TOKEN_TTL_MINUTES", "5256000"))
ALLOWED_ORIGINS = [origin.strip() for origin in os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000,http://localhost:8080,http://127.0.0.1:8080"
).split(",") if origin.strip()]
IS_PRODUCTION = os.getenv("ENVIRONMENT", "development").lower() == "production"
if IS_PRODUCTION and not os.getenv("SECRET_KEY"):
    raise RuntimeError("SECRET_KEY must be configured in production")
if IS_PRODUCTION and not os.getenv("ALLOWED_ORIGINS"):
    raise RuntimeError("ALLOWED_ORIGINS must be explicitly configured in production")
if IS_PRODUCTION and not os.getenv("DATABASE_URL"):
    raise RuntimeError("DATABASE_URL must point to PostgreSQL in production")
if IS_PRODUCTION and not DATABASE_URL.startswith("postgresql+"):
    raise RuntimeError("Production persistence must use PostgreSQL")
if IS_PRODUCTION and not (os.getenv("ADMIN_BOOTSTRAP_EMAIL") and os.getenv("ADMIN_BOOTSTRAP_PASSWORD")):
    raise RuntimeError("ADMIN_BOOTSTRAP_EMAIL and ADMIN_BOOTSTRAP_PASSWORD are required in production")
