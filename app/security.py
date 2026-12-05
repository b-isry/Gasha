"""Security primitives: Argon2id, Fernet, SHA-256, hashed-key rate limiter, webhook secret."""

import hashlib
import hmac
import json
import logging
import threading
import time
from collections import deque
from urllib.parse import parse_qsl

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from cryptography.fernet import Fernet, InvalidToken

from app.config import settings

log = logging.getLogger("gasha.security")

INIT_DATA_MAX_AGE = 24 * 3600

# argon2-cffi defaults to Argon2id.
_hasher = PasswordHasher()


def hash_secret(secret: str) -> str:
    """Argon2id hash for PINs, decoy PINs and responder/researcher passwords."""
    return _hasher.hash(secret)


def verify_secret(stored_hash: str, secret: str) -> bool:
    try:
        return _hasher.verify(stored_hash, secret)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def sha256_hex(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def hash_key(raw: str) -> str:
    """Keyed hash for rate-limit scopes; raw IPs / Telegram IDs are never kept."""
    return hmac.new(settings.key_salt.encode(), raw.encode(), hashlib.sha256).hexdigest()


class Encryptor:
    """Fernet wrapper for sensitive fields (friend IDs, consented contacts, tokens)."""

    def __init__(self, key: str = ""):
        if not key:
            log.warning("GASHA_FERNET_KEY not set; using an ephemeral dev key")
            key = Fernet.generate_key().decode()
        self._fernet = Fernet(key.encode() if isinstance(key, str) else key)

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode()

    def encrypt_bytes(self, data: bytes) -> bytes:
        return self._fernet.encrypt(data)

    def decrypt_bytes(self, token: bytes) -> bytes | None:
        try:
            return self._fernet.decrypt(token)
        except (InvalidToken, ValueError):
            return None

    def decrypt(self, token: str, ttl: int | None = None) -> str | None:
        try:
            return self._fernet.decrypt(token.encode(), ttl=ttl).decode("utf-8")
        except (InvalidToken, ValueError):
            return None


encryptor = Encryptor(settings.fernet_key)

SESSION_TTL = 8 * 3600


def make_session_token(responder_id: str, role: str) -> str:
    """Stateless, encrypted and time-limited session token (researcher, admin or service)."""
    return encryptor.encrypt(json.dumps({"rid": responder_id, "role": role}))


def read_session_token(token: str | None) -> dict | None:
    if not token:
        return None
    raw = encryptor.decrypt(token, ttl=SESSION_TTL)
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return None


class RateLimiter:
    """In-memory sliding-window limiter. Keys are hashed before storage."""

    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, raw_key: str) -> bool:
        key = hash_key(raw_key)
        now = time.monotonic()
        cutoff = now - self.window
        with self._lock:
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            if len(self._hits) > 10_000:
                self._purge(cutoff)
            return True

    def _purge(self, cutoff: float) -> None:
        for k in [k for k, v in self._hits.items() if not v or v[-1] <= cutoff]:
            del self._hits[k]

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


def validate_init_data(init_data: str | None, bot_token: str | None = None) -> str | None:
    """Validate Telegram Mini App initData; return the Telegram user id or None."""
    bot_token = settings.bot_token if bot_token is None else bot_token
    if not init_data or not bot_token:
        return None
    params = dict(parse_qsl(init_data, keep_blank_values=True))
    received = params.pop("hash", "")
    check = "\n".join(f"{k}={v}" for k, v in sorted(params.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(received, expected):
        return None
    try:
        if time.time() - int(params.get("auth_date", "0")) > INIT_DATA_MAX_AGE:
            return None
        return str(json.loads(params["user"])["id"])
    except (KeyError, ValueError, TypeError):
        return None


def verify_webhook_secret(received: str | None, expected: str | None = None) -> bool:
    """Constant-time check of Telegram's X-Telegram-Bot-Api-Secret-Token header."""
    expected = settings.webhook_secret if expected is None else expected
    if not expected or not received:
        return False
    return hmac.compare_digest(received.encode(), expected.encode())
