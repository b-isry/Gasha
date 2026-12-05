"""Environment settings. Secrets come from env vars only; never hard-code them."""

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    db_path: str = field(default_factory=lambda: os.getenv("GASHA_DB_PATH", "gasha.db"))
    schema_path: str = str(ROOT_DIR / "schema.sql")
    # Fernet key (urlsafe base64, 32 bytes). Empty -> ephemeral dev key.
    fernet_key: str = field(default_factory=lambda: os.getenv("GASHA_FERNET_KEY", ""))
    # Secret used to HMAC rate-limit keys so raw IPs / Telegram IDs are never stored.
    key_salt: str = field(default_factory=lambda: os.getenv("GASHA_KEY_SALT", "dev-salt-change-me"))
    webhook_secret: str = field(default_factory=lambda: os.getenv("TELEGRAM_WEBHOOK_SECRET", ""))
    bot_token: str = field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    # Private Telegram chat that gets "new researcher application" notices.
    admin_chat_id: str = field(default_factory=lambda: os.getenv("GASHA_ADMIN_CHAT_ID", ""))
    # Public HTTPS base URL. Empty -> the bot uses long polling (local demo).
    webhook_url: str = field(default_factory=lambda: os.getenv("GASHA_WEBHOOK_URL", ""))
    # Meta OAuth (P2). Works for app-role test accounts until Meta app review.
    meta_app_id: str = field(default_factory=lambda: os.getenv("META_APP_ID", ""))
    meta_app_secret: str = field(default_factory=lambda: os.getenv("META_APP_SECRET", ""))
    meta_redirect_uri: str = field(default_factory=lambda: os.getenv("META_REDIRECT_URI", ""))
    meta_graph_version: str = field(
        default_factory=lambda: os.getenv("META_GRAPH_VERSION", "v23.0")
    )
    analyze_rate_limit: int = field(
        default_factory=lambda: int(os.getenv("GASHA_ANALYZE_LIMIT", "30"))
    )
    analyze_rate_window: int = field(
        default_factory=lambda: int(os.getenv("GASHA_ANALYZE_WINDOW", "60"))
    )


settings = Settings()
