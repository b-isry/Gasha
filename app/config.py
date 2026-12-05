"""Environment settings. Secrets come from env vars only; never hard-code them."""

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def load_dotenv(path: Path = ROOT_DIR / ".env") -> None:
    """Load KEY=VALUE lines from .env. Real env vars win; empty values count as unset.
    Set GASHA_SKIP_DOTENV=1 to skip (tests do)."""
    if os.getenv("GASHA_SKIP_DOTENV") == "1" or not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.removeprefix("export ").split("=", 1)
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if key and value and key not in os.environ:
            os.environ[key] = value


load_dotenv()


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
    # On Render, RENDER_EXTERNAL_URL (set by the platform) is used when this is unset.
    webhook_url: str = field(
        default_factory=lambda: (
            os.getenv("GASHA_WEBHOOK_URL") or os.getenv("RENDER_EXTERNAL_URL", "")
        )
    )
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
    # Optional AI deep check. Anything but "hosted" means off (rule-based only).
    ai_mode: str = field(
        default_factory=lambda: "hosted" if os.getenv("AI_MODE", "off") == "hosted" else "off"
    )
    ai_api_key: str = field(default_factory=lambda: os.getenv("AI_API_KEY", ""))
    ai_model: str = field(default_factory=lambda: os.getenv("AI_MODEL", "gemini-2.5-flash"))
    deep_rate_limit: int = field(default_factory=lambda: int(os.getenv("GASHA_DEEP_LIMIT", "5")))
    # Link check: follow redirects and look up domain age (RDAP). "0" = offline rules only.
    link_lookups: bool = field(default_factory=lambda: os.getenv("GASHA_LINK_LOOKUPS", "1") == "1")
    phishing_list_path: str = field(
        default_factory=lambda: os.getenv(
            "GASHA_PHISHING_LIST", str(ROOT_DIR / "data" / "phishing_domains.txt")
        )
    )
    link_rate_limit: int = field(default_factory=lambda: int(os.getenv("GASHA_LINK_LIMIT", "10")))


settings = Settings()
