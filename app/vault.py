"""User opt-in, PIN/decoy PIN with lockout, Proof Box and Friends Circle storage.

Shared by the bot and the REST API. Never stores message text or images:
proof items hold only a SHA-256 hash and a code-based summary.
"""

import re
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta

from app.classifier import LEVEL_LABELS, classify_message
from app.security import encryptor, hash_key, hash_secret, sha256_hex, verify_secret

MAX_PIN_ATTEMPTS = 5
LOCK_MINUTES = 15
MAX_FRIENDS = 3
_PIN_RE = re.compile(r"\d{4,8}")


class PinLocked(Exception):
    def __init__(self, until: str):
        super().__init__("pin locked")
        self.until = until


def now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def tg_key(telegram_user_id: int | str) -> str:
    """Telegram IDs are stored only as keyed hashes."""
    return hash_key(f"tg:{telegram_user_id}")


# --- users -----------------------------------------------------------------


def get_user(conn: sqlite3.Connection, telegram_user_id: int | str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM users WHERE telegram_user_id = ?", (tg_key(telegram_user_id),)
    ).fetchone()


def get_or_create_user(
    conn: sqlite3.Connection, telegram_user_id: int | str, language: str = "en"
) -> sqlite3.Row:
    """Call only when she opts into the Proof Box or Friends Circle."""
    conn.execute(
        "INSERT OR IGNORE INTO users (id, telegram_user_id, language, created_at) "
        "VALUES (?, ?, ?, ?)",
        (uuid.uuid4().hex, tg_key(telegram_user_id), language, now_iso()),
    )
    conn.commit()
    return get_user(conn, telegram_user_id)


def set_language(conn: sqlite3.Connection, user_id: str, language: str) -> None:
    conn.execute("UPDATE users SET language = ? WHERE id = ?", (language, user_id))
    conn.commit()


def set_boundary(conn: sqlite3.Connection, user_id: str, enabled: bool) -> None:
    conn.execute("UPDATE users SET auto_buffer_enabled = ? WHERE id = ?", (int(enabled), user_id))
    conn.commit()


# --- PINs ------------------------------------------------------------------


def valid_pin(pin: str) -> bool:
    return bool(_PIN_RE.fullmatch(pin or ""))


def set_pin_hashes(
    conn: sqlite3.Connection, user_id: str, pin_hash: str, decoy_hash: str | None
) -> None:
    conn.execute(
        "UPDATE users SET pin_hash = ?, decoy_pin_hash = ?, failed_pin_attempts = 0, "
        "pin_locked_until = NULL WHERE id = ?",
        (pin_hash, decoy_hash, user_id),
    )
    conn.commit()


def set_pins(conn: sqlite3.Connection, user_id: str, pin: str, decoy: str | None = None) -> None:
    if not valid_pin(pin) or (decoy is not None and (not valid_pin(decoy) or decoy == pin)):
        raise ValueError("invalid pin")
    set_pin_hashes(conn, user_id, hash_secret(pin), hash_secret(decoy) if decoy else None)


def check_pin(conn: sqlite3.Connection, user_id: str, pin: str) -> str:
    """Return 'real', 'decoy' or 'wrong'. Raise PinLocked while locked or on the 5th miss."""
    row = conn.execute(
        "SELECT pin_hash, decoy_pin_hash, failed_pin_attempts, pin_locked_until "
        "FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if row is None or not row["pin_hash"]:
        return "wrong"
    now = datetime.now(UTC)
    locked = row["pin_locked_until"]
    if locked and datetime.fromisoformat(locked) > now:
        raise PinLocked(locked)

    mode = None
    if verify_secret(row["pin_hash"], pin):
        mode = "real"
    elif row["decoy_pin_hash"] and verify_secret(row["decoy_pin_hash"], pin):
        mode = "decoy"
    if mode:
        conn.execute(
            "UPDATE users SET failed_pin_attempts = 0, pin_locked_until = NULL WHERE id = ?",
            (user_id,),
        )
        conn.commit()
        return mode

    attempts = row["failed_pin_attempts"] + 1
    if attempts >= MAX_PIN_ATTEMPTS:
        until = (now + timedelta(minutes=LOCK_MINUTES)).isoformat(timespec="seconds")
        conn.execute(
            "UPDATE users SET failed_pin_attempts = 0, pin_locked_until = ? WHERE id = ?",
            (until, user_id),
        )
        conn.commit()
        raise PinLocked(until)
    conn.execute("UPDATE users SET failed_pin_attempts = ? WHERE id = ?", (attempts, user_id))
    conn.commit()
    return "wrong"


# --- Proof Box ---------------------------------------------------------------


def evidence_from_text(text: str) -> dict:
    """Hash the exact UTF-8 text and build a summary from classifier codes only."""
    r = classify_message(text)
    parts = [f"Level {r['level']} ({r['label']})"]
    if r["flags"]:
        parts.append("flags: " + ", ".join(r["flags"]))
    parts.append(f"{len(text)} characters of text")
    category = r["label"] if r["level"] else (r["flags"][0] if r["flags"] else "other")
    return {
        "evidence_hash": sha256_hex(text),
        "threat_level": r["level"],
        "category": category,
        "redacted_summary": "; ".join(parts),
    }


def evidence_from_bytes(data: bytes) -> dict:
    """Screenshot: hashed in RAM, the image itself is never stored."""
    return {
        "evidence_hash": sha256_hex(data),
        "threat_level": 0,
        "category": "screenshot",
        "redacted_summary": f"Screenshot, {len(data)} bytes (image not stored)",
    }


PROOF_CATEGORIES = (
    "rude",
    "sexual_harassment",
    "blackmail",
    "stalking",
    "physical_danger",
    "scam",
    "phishing",
    "telebirr_extortion",
    "other",
)
_CATEGORY_LEVEL = {"telebirr_extortion": 3} | {
    label: level for level, label in LEVEL_LABELS.items() if level
}
PHOTO_DETAILS = ("gps", "device", "time", "nudity", "caption_personal")


def evidence_from_codes(
    evidence_hash: str, category: str, source: str, size: int, details: list[str]
) -> dict:
    """Mini App item: the hash was made on her phone. The summary is built here from
    codes only, so no free text from the client is ever stored."""
    if source == "photo":
        found = ", ".join(d for d in PHOTO_DETAILS if d in details) or "none"
        summary = f"Photo, {size} bytes (image not stored); hidden details found: {found}"
    else:
        summary = f"Pasted text, {size} characters (text not stored)"
    return {
        "evidence_hash": evidence_hash,
        "threat_level": _CATEGORY_LEVEL.get(category, 0),
        "category": category,
        "redacted_summary": summary + "; added in the Mini App",
    }


def add_proof(conn: sqlite3.Connection, user_id: str, evidence: dict) -> str:
    proof_id = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO proof_items (id, user_id, threat_level, category, redacted_summary, "
        "evidence_hash, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            proof_id,
            user_id,
            evidence["threat_level"],
            evidence["category"],
            evidence["redacted_summary"],
            evidence["evidence_hash"],
            now_iso(),
        ),
    )
    conn.commit()
    return proof_id


def list_proofs(conn: sqlite3.Connection, user_id: str) -> list[dict]:
    rows = conn.execute(
        "SELECT threat_level, category, redacted_summary, evidence_hash, created_at "
        "FROM proof_items WHERE user_id = ? ORDER BY created_at",
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


# --- Recipes (behind the double-PIN step) ----------------------------------------

MAX_RECIPE_CHARS = 4000


def add_recipe(conn: sqlite3.Connection, user_id: str, text: str) -> str:
    """Store her recipe Fernet-encrypted. Never logged, never classified."""
    recipe_id = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO recipes (id, user_id, body_enc, created_at) VALUES (?, ?, ?, ?)",
        (recipe_id, user_id, encryptor.encrypt(text.strip()[:MAX_RECIPE_CHARS]), now_iso()),
    )
    conn.commit()
    return recipe_id


def list_recipe_titles(conn: sqlite3.Connection, user_id: str) -> list[str]:
    rows = conn.execute(
        "SELECT body_enc FROM recipes WHERE user_id = ? ORDER BY created_at", (user_id,)
    ).fetchall()
    bodies = [encryptor.decrypt(r[0]) for r in rows]
    return [b.splitlines()[0][:64] for b in bodies if b]


# --- Friends Circle -----------------------------------------------------------


def list_friends(conn: sqlite3.Connection, user_id: str) -> list[dict]:
    rows = conn.execute(
        "SELECT friend_label, status FROM friends_circle WHERE user_id = ? ORDER BY created_at",
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def create_invite(conn: sqlite3.Connection, user_id: str, label: str) -> str | None:
    """Create a pending slot; the friend fills it by accepting. None if the circle is full."""
    count = conn.execute(
        "SELECT COUNT(*) FROM friends_circle WHERE user_id = ?", (user_id,)
    ).fetchone()[0]
    if count >= MAX_FRIENDS:
        return None
    invite_id = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO friends_circle (id, user_id, friend_label, friend_telegram_id_enc, status, "
        "created_at) VALUES (?, ?, ?, ?, 'pending', ?)",
        (invite_id, user_id, label[:32], encryptor.encrypt(""), now_iso()),
    )
    conn.commit()
    return invite_id


def accept_invite(conn: sqlite3.Connection, invite_id: str, friend_telegram_id: int | str) -> bool:
    cur = conn.execute(
        "UPDATE friends_circle SET friend_telegram_id_enc = ?, status = 'accepted' "
        "WHERE id = ? AND status = 'pending'",
        (encryptor.encrypt(str(friend_telegram_id)), invite_id),
    )
    conn.commit()
    return cur.rowcount == 1


def invite_is_pending(conn: sqlite3.Connection, invite_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM friends_circle WHERE id = ? AND status = 'pending'", (invite_id,)
    ).fetchone()
    return row is not None


def accepted_friend_ids(conn: sqlite3.Connection, user_id: str) -> list[str]:
    rows = conn.execute(
        "SELECT friend_telegram_id_enc FROM friends_circle "
        "WHERE user_id = ? AND status = 'accepted'",
        (user_id,),
    ).fetchall()
    ids = [encryptor.decrypt(r[0]) for r in rows]
    return [i for i in ids if i]
