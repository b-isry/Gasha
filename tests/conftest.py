"""Test env: a throwaway SQLite file and a fake bot token. Set before app imports."""

import hashlib
import hmac
import json
import os
import tempfile
import time
from pathlib import Path
from urllib.parse import urlencode

import pytest

_TMP = Path(tempfile.mkdtemp(prefix="gasha-test-"))
os.environ["GASHA_SKIP_DOTENV"] = "1"  # tests never read a developer's .env
os.environ["GASHA_DB_PATH"] = str(_TMP / "test.db")
os.environ["TELEGRAM_BOT_TOKEN"] = "123456:TEST-TOKEN"
os.environ["GASHA_KEY_SALT"] = "test-salt"
os.environ.pop("GASHA_WEBHOOK_URL", None)
os.environ.pop("RENDER_EXTERNAL_URL", None)
os.environ["GASHA_LINK_LOOKUPS"] = "0"  # link checks stay offline unless a test mocks them
os.environ["GASHA_PHISHING_LIST"] = str(_TMP / "no-feed.txt")
os.environ["AI_MODE"] = "off"


@pytest.fixture
def db_path():
    from app.db import init_db

    path = Path(os.environ["GASHA_DB_PATH"])
    for suffix in ("", "-wal", "-shm"):
        Path(str(path) + suffix).unlink(missing_ok=True)
    init_db()
    return path


def make_init_data(user_id: int, token: str = "123456:TEST-TOKEN") -> str:
    """Build valid Telegram Mini App initData for a synthetic user."""
    params = {
        "auth_date": str(int(time.time())),
        "user": json.dumps({"id": user_id, "first_name": "Demo"}),
    }
    check = "\n".join(f"{k}={v}" for k, v in sorted(params.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    params["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(params)
