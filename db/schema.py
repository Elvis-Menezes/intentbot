"""Redis client and initialization for call logs and intents."""

import os
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DEFAULT_REDIS_URL = "redis://localhost:6379/0"


def get_db_path() -> Path:
    """Return a placeholder path for API compatibility (storage is Redis)."""
    return Path("/redis")


def get_client(url: Optional[str] = None):
    """Return a redis.Redis instance. Uses REDIS_URL env var or default."""
    import redis
    u = url or os.environ.get("REDIS_URL") or DEFAULT_REDIS_URL
    return redis.from_url(u, decode_responses=True)


def init_db(db_path: Optional[Path] = None) -> None:
    """Ensure Redis connectivity (no-op for schema; ping on first use if desired)."""
    client = get_client()
    client.ping()
