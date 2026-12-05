"""Support-service cases: reports from the bot, a two-way thread, and the service dashboard.

Privacy rules kept here:
- She is anonymous. A service sees a case code, Gasha's automatic level, what she chose to
  send and the thread. Never her name, number, username or Telegram ID.
- Cases are not linked to `users` (no account needed). tg_key is a keyed hash used to find
  her own cases; chat_id_enc (Fernet) is used only to deliver replies.
- Thread text is Fernet-encrypted at rest and deleted PURGE_DAYS after the case closes,
  or immediately when she runs /wipe. Message text is never logged.
- Every view, reply, contact offer and close by a service goes to service_audit, without text.
"""

import secrets
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta

from app.classifier import LEVEL_LABELS, classify_message
from app.security import encryptor, hash_secret, verify_secret
from app.vault import now_iso, tg_key

PURGE_DAYS = 30
MAX_LOGIN_ATTEMPTS = 5
LOCK_MINUTES = 15
MESSAGE_MAX = 2000
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O, 1/I

LEVEL_WORDS = {
    0: "Not rated",
    1: "Rude",
    2: "Sexual harassment",
    3: "Blackmail",
    4: "Stalking",
    5: "Physical danger",
}
FLAG_WORDS = {"scam": "Scam", "phishing": "Login-code scam", "telebirr_extortion": "Money demand"}


class ServiceError(Exception):
    def __init__(self, status: int, detail: str = ""):
        super().__init__(detail or str(status))
        self.status = status
        self.detail = detail


class AccountLocked(Exception):
    def __init__(self, until: str):
        super().__init__("account locked")
        self.until = until


# --- organizations --------------------------------------------------------------------


def apply(conn: sqlite3.Connection, name: str, email: str, documents: list[dict]) -> str:
    """Store a pending application. documents: [{filename, mime, data(bytes)}]."""
    email = email.strip().lower()
    if conn.execute("SELECT 1 FROM service_orgs WHERE email = ?", (email,)).fetchone():
        raise ServiceError(409, "exists")
    org_id = uuid.uuid4().hex
    now = now_iso()
    conn.execute(
        "INSERT INTO service_orgs (id, name, email, status, created_at) "
        "VALUES (?, ?, ?, 'pending', ?)",
        (org_id, name.strip(), email, now),
    )
    for doc in documents:
        conn.execute(
            "INSERT INTO service_documents (id, org_id, filename, mime, size_bytes, data_enc, "
            "created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                uuid.uuid4().hex,
                org_id,
                doc["filename"][:120],
                doc["mime"],
                len(doc["data"]),
                encryptor.encrypt_bytes(doc["data"]),
                now,
            ),
        )
    conn.commit()
    return org_id


def approve(conn: sqlite3.Connection, org_id: str, password: str) -> None:
    conn.execute(
        "UPDATE service_orgs SET status = 'approved', password_hash = ?, failed_attempts = 0, "
        "locked_until = NULL, reviewed_at = ? WHERE id = ?",
        (hash_secret(password), now_iso(), org_id),
    )
    conn.commit()


def create_approved(conn: sqlite3.Connection, name: str, email: str, password: str) -> str:
    """Admin shortcut (e.g. the reviewers' test account): an already-verified service."""
    org_id = apply(conn, name, email, [])
    approve(conn, org_id, password)
    return org_id


def authenticate(conn: sqlite3.Connection, email: str, password: str):
    """Return the approved org row or None. Raise AccountLocked while locked / on 5th miss."""
    row = conn.execute(
        "SELECT * FROM service_orgs WHERE email = ?", (email.strip().lower(),)
    ).fetchone()
    if row is None or not row["password_hash"]:
        return None
    now = datetime.now(UTC)
    if row["locked_until"] and datetime.fromisoformat(row["locked_until"]) > now:
        raise AccountLocked(row["locked_until"])
    if verify_secret(row["password_hash"], password):
        conn.execute(
            "UPDATE service_orgs SET failed_attempts = 0, locked_until = NULL WHERE id = ?",
            (row["id"],),
        )
        conn.commit()
        return row if row["status"] == "approved" else None
    attempts = row["failed_attempts"] + 1
    if attempts >= MAX_LOGIN_ATTEMPTS:
        until = (now + timedelta(minutes=LOCK_MINUTES)).isoformat(timespec="seconds")
        conn.execute(
            "UPDATE service_orgs SET failed_attempts = 0, locked_until = ? WHERE id = ?",
            (until, row["id"]),
        )
        conn.commit()
        raise AccountLocked(until)
    conn.execute("UPDATE service_orgs SET failed_attempts = ? WHERE id = ?", (attempts, row["id"]))
    conn.commit()
    return None


def get_org(conn: sqlite3.Connection, org_id: str):
    return conn.execute(
        "SELECT * FROM service_orgs WHERE id = ? AND status = 'approved'", (org_id,)
    ).fetchone()


def approved_orgs(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT id, name FROM service_orgs WHERE status = 'approved' ORDER BY name"
    ).fetchall()
    return [dict(r) for r in rows]


# --- cases: her side (bot) --------------------------------------------------------------


def _new_code(conn: sqlite3.Connection) -> str:
    while True:
        code = "GS-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(4))
        if not conn.execute("SELECT 1 FROM service_cases WHERE case_code = ?", (code,)).fetchone():
            return code


def create_case(
    conn: sqlite3.Connection,
    *,
    org_id: str,
    telegram_user_id: int | str | None,
    text: str,
    about_child: bool,
    language: str = "en",
    evidence: dict | None = None,
    is_demo: bool = False,
    created_at: str | None = None,
) -> dict:
    """Create a case from her report. Level and flags come from the rule-based classifier."""
    if not get_org(conn, org_id):
        raise ServiceError(404, "service not found")
    text = text.strip()[:MESSAGE_MAX]
    result = classify_message(text)
    level, flags = result["level"], list(result["flags"])
    if evidence and evidence.get("threat_level", 0) > level:
        level = evidence["threat_level"]
    category = LEVEL_LABELS[level] if level else (flags[0] if flags else "other")
    now = created_at or now_iso()
    case_id = uuid.uuid4().hex
    code = _new_code(conn)
    conn.execute(
        "INSERT INTO service_cases (id, case_code, org_id, tg_key, chat_id_enc, language, level, "
        "category, flags, about_child, evidence_hash, status, is_demo, last_activity_at, "
        "created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?, ?, ?)",
        (
            case_id,
            code,
            org_id,
            tg_key(telegram_user_id) if telegram_user_id is not None else "demo",
            encryptor.encrypt(str(telegram_user_id)) if telegram_user_id is not None else None,
            language,
            level,
            category,
            ",".join(flags),
            int(about_child),
            (evidence or {}).get("evidence_hash"),
            int(is_demo),
            now,
            now,
        ),
    )
    _add_message(conn, case_id, "her", text, created_at=now)
    conn.commit()
    return {"id": case_id, "case_code": code, "level": level}


def her_case(conn: sqlite3.Connection, telegram_user_id: int | str, code: str):
    """Her own case by code, or None. Ownership is checked through the keyed hash."""
    return conn.execute(
        "SELECT * FROM service_cases WHERE case_code = ? AND tg_key = ?",
        (code.strip().upper(), tg_key(telegram_user_id)),
    ).fetchone()


def her_open_cases(conn: sqlite3.Connection, telegram_user_id: int | str) -> list[dict]:
    rows = conn.execute(
        "SELECT c.case_code, c.status, o.name AS org_name FROM service_cases c "
        "JOIN service_orgs o ON o.id = c.org_id "
        "WHERE c.tg_key = ? AND c.status != 'closed' ORDER BY c.created_at",
        (tg_key(telegram_user_id),),
    ).fetchall()
    return [dict(r) for r in rows]


def add_her_message(conn: sqlite3.Connection, case_row, text: str) -> None:
    if case_row["status"] == "closed":
        raise ServiceError(409, "closed")
    _add_message(conn, case_row["id"], "her", text.strip()[:MESSAGE_MAX])
    conn.commit()


def set_contact(conn: sqlite3.Connection, case_row, contact: str) -> None:
    """Her explicit choice: how the service may reach her directly."""
    if case_row["status"] == "closed":
        raise ServiceError(409, "closed")
    conn.execute(
        "UPDATE service_cases SET contact_enc = ? WHERE id = ?",
        (encryptor.encrypt(contact.strip()[:120]), case_row["id"]),
    )
    _add_message(conn, case_row["id"], "system", "She shared how you can reach her.")
    conn.commit()


def decline_contact(conn: sqlite3.Connection, case_row) -> None:
    if case_row["status"] == "closed":
        return
    _add_message(conn, case_row["id"], "system", "She chose not to share contact details.")
    conn.commit()


def close_by_her(conn: sqlite3.Connection, case_row) -> None:
    if case_row["status"] == "closed":
        return
    _close(conn, case_row["id"], "her")
    _add_message(conn, case_row["id"], "system", "She closed this case in Telegram.")
    conn.commit()


def wipe_her_cases(conn: sqlite3.Connection, telegram_user_id: int | str) -> int:
    """/wipe: delete her cases and threads (cascade)."""
    cur = conn.execute("DELETE FROM service_cases WHERE tg_key = ?", (tg_key(telegram_user_id),))
    conn.commit()
    return cur.rowcount


# --- cases: service side (dashboard) ----------------------------------------------------


def _add_message(
    conn: sqlite3.Connection,
    case_id: str,
    sender: str,
    text: str,
    delivered: bool = True,
    created_at: str | None = None,
) -> str:
    msg_id = uuid.uuid4().hex
    now = created_at or now_iso()
    conn.execute(
        "INSERT INTO service_messages (id, case_id, sender, body_enc, delivered, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (msg_id, case_id, sender, encryptor.encrypt(text), int(delivered), now),
    )
    conn.execute("UPDATE service_cases SET last_activity_at = ? WHERE id = ?", (now, case_id))
    return msg_id


def _close(conn: sqlite3.Connection, case_id: str, by: str) -> None:
    conn.execute(
        "UPDATE service_cases SET status = 'closed', closed_by = ?, closed_at = ? WHERE id = ?",
        (by, now_iso(), case_id),
    )


def audit(conn: sqlite3.Connection, org_id: str, case_code: str, action: str) -> None:
    conn.execute(
        "INSERT INTO service_audit (id, org_id, case_code, action, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (uuid.uuid4().hex, org_id, case_code, action, now_iso()),
    )
    conn.commit()


def _flags(raw: str) -> list[str]:
    return [f for f in raw.split(",") if f]


def _last_sender(conn: sqlite3.Connection, case_id: str) -> str | None:
    row = conn.execute(
        "SELECT sender FROM service_messages WHERE case_id = ? AND sender != 'system' "
        "ORDER BY created_at DESC, rowid DESC LIMIT 1",
        (case_id,),
    ).fetchone()
    return row["sender"] if row else None


def _first_message(conn: sqlite3.Connection, case_id: str) -> str:
    row = conn.execute(
        "SELECT body_enc FROM service_messages WHERE case_id = ? AND sender = 'her' "
        "ORDER BY created_at, rowid LIMIT 1",
        (case_id,),
    ).fetchone()
    return (encryptor.decrypt(row["body_enc"]) or "") if row else ""


def _summary_line(text: str, limit: int = 110) -> str:
    line = " ".join(text.split())
    return line if len(line) <= limit else line[: limit - 1].rstrip() + "…"


def _case_header(conn: sqlite3.Connection, row) -> dict:
    last = _last_sender(conn, row["id"])
    if row["status"] == "closed":
        state = "closed by her" if row["closed_by"] == "her" else "closed"
    elif row["status"] == "new":
        state = "new"
    else:
        state = "she replied" if last == "her" else "replied"
    return {
        "case_code": row["case_code"],
        "level": row["level"],
        "level_words": LEVEL_WORDS.get(row["level"], "Not rated"),
        "category": row["category"],
        "flags": [FLAG_WORDS.get(f, f) for f in _flags(row["flags"])],
        "about_child": bool(row["about_child"]),
        "status": row["status"],
        "state": state,
        "closed_by": row["closed_by"],
        "is_demo": bool(row["is_demo"]),
        "created_at": row["created_at"],
        "last_activity_at": row["last_activity_at"],
    }


def list_cases(conn: sqlite3.Connection, org_id: str, status: str) -> dict:
    """Cases for one service, by Gasha's automatic level (highest first), then newest first."""
    counts = {"new": 0, "open": 0, "closed": 0}
    for r in conn.execute(
        "SELECT status, COUNT(*) AS n FROM service_cases WHERE org_id = ? GROUP BY status",
        (org_id,),
    ):
        counts[r["status"]] = r["n"]
    rows = conn.execute(
        "SELECT * FROM service_cases WHERE org_id = ? AND status = ? "
        "ORDER BY level DESC, created_at DESC",
        (org_id, status),
    ).fetchall()
    items = []
    for r in rows:
        item = _case_header(conn, r)
        item["summary"] = _summary_line(_first_message(conn, r["id"]))
        items.append(item)
    return {"counts": counts, "cases": items}


def _org_case(conn: sqlite3.Connection, org_id: str, code: str):
    row = conn.execute(
        "SELECT * FROM service_cases WHERE case_code = ? AND org_id = ?",
        (code.strip().upper(), org_id),
    ).fetchone()
    if row is None:  # another service's case looks exactly like a missing one
        raise ServiceError(404, "not found")
    return row


def case_detail(conn: sqlite3.Connection, org_id: str, code: str, log_view: bool) -> dict:
    row = _org_case(conn, org_id, code)
    if log_view:
        audit(conn, org_id, row["case_code"], "view")
    messages = [
        {
            "id": m["id"],
            "sender": m["sender"],
            "text": encryptor.decrypt(m["body_enc"]) or "",
            "delivered": bool(m["delivered"]),
            "at": m["created_at"],
        }
        for m in conn.execute(
            "SELECT * FROM service_messages WHERE case_id = ? ORDER BY created_at, rowid",
            (row["id"],),
        )
    ]
    detail = _case_header(conn, row)
    detail.update(
        {
            "what_she_sent": _first_message(conn, row["id"]),
            "evidence_hash": row["evidence_hash"],
            "contact": encryptor.decrypt(row["contact_enc"]) if row["contact_enc"] else None,
            "messages": messages,
            "purge_days": PURGE_DAYS,
        }
    )
    return detail


def delivery_target(conn: sqlite3.Connection, org_id: str, code: str) -> dict:
    """Return what the web layer needs to message her; raises if closed."""
    row = _org_case(conn, org_id, code)
    if row["status"] == "closed":
        raise ServiceError(409, "closed")
    chat_id = encryptor.decrypt(row["chat_id_enc"]) if row["chat_id_enc"] else None
    return {"row": row, "chat_id": chat_id, "language": row["language"]}


def add_service_reply(conn: sqlite3.Connection, org_id: str, row, text: str, delivered: bool):
    _add_message(conn, row["id"], "service", text.strip()[:MESSAGE_MAX], delivered)
    if row["status"] == "new":
        conn.execute("UPDATE service_cases SET status = 'open' WHERE id = ?", (row["id"],))
    conn.commit()
    audit(conn, org_id, row["case_code"], "reply")


def record_contact_offer(conn: sqlite3.Connection, org_id: str, row, delivered: bool) -> None:
    _add_message(
        conn,
        row["id"],
        "system",
        "You offered to receive her contact. It is her choice.",
        delivered,
    )
    if row["status"] == "new":
        conn.execute("UPDATE service_cases SET status = 'open' WHERE id = ?", (row["id"],))
    conn.commit()
    audit(conn, org_id, row["case_code"], "offer_contact")


def close_by_service(conn: sqlite3.Connection, org_id: str, row, delivered: bool) -> None:
    _close(conn, row["id"], "service")
    _add_message(conn, row["id"], "system", "You closed this case. She was told in Telegram.",
                 delivered)
    conn.commit()
    audit(conn, org_id, row["case_code"], "close")


# --- retention ----------------------------------------------------------------------------


def purge_expired(conn: sqlite3.Connection, days: int = PURGE_DAYS) -> int:
    """Delete closed cases (and, by cascade, their threads) `days` after they closed."""
    cutoff = (datetime.now(UTC) - timedelta(days=days)).isoformat(timespec="seconds")
    cur = conn.execute(
        "DELETE FROM service_cases WHERE status = 'closed' AND closed_at < ?", (cutoff,)
    )
    conn.commit()
    return cur.rowcount
