"""Anonymous-first case sharing with responders (P2).

She creates a share from her unlocked Proof Box and gives the case code + access code to a
helper she chooses (out-of-band). The responder sees only dates, categories, summaries and
fingerprints. Her contact is revealed only if she explicitly types it in (Fernet-encrypted).
The first responder to open a case claims it; nobody else can open it afterwards.
"""

import secrets
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta

from app import vault
from app.security import encryptor, hash_secret, verify_secret

CASE_TTL_DAYS = 7


class CaseError(Exception):
    def __init__(self, status: int):
        super().__init__(str(status))
        self.status = status


def create_share(conn: sqlite3.Connection, user_id: str) -> dict:
    case_code = "GSH-" + secrets.token_hex(4).upper()
    access_code = secrets.token_hex(4)
    expires = datetime.now(UTC) + timedelta(days=CASE_TTL_DAYS)
    conn.execute(
        "INSERT INTO case_shares (id, case_code, user_id, access_code_hash, expires_at, "
        "created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (
            uuid.uuid4().hex,
            case_code,
            user_id,
            hash_secret(access_code),
            expires.isoformat(timespec="seconds"),
            vault.now_iso(),
        ),
    )
    conn.commit()
    return {"case_code": case_code, "access_code": access_code, "expires": expires.date()}


def _active_clause() -> tuple[str, str]:
    return "revoked_at IS NULL AND expires_at > ?", datetime.now(UTC).isoformat(timespec="seconds")


def share_contact(conn: sqlite3.Connection, user_id: str, contact: str) -> int:
    """Explicit opt-in reveal: attach her typed contact to all active shares."""
    clause, now = _active_clause()
    cur = conn.execute(
        f"UPDATE case_shares SET consented_contact_enc = ?, identity_shared = 1 "
        f"WHERE user_id = ? AND {clause}",
        (encryptor.encrypt(contact.strip()[:120]), user_id, now),
    )
    conn.commit()
    return cur.rowcount


def revoke_all(conn: sqlite3.Connection, user_id: str) -> int:
    cur = conn.execute(
        "UPDATE case_shares SET revoked_at = ?, consented_contact_enc = NULL, "
        "identity_shared = 0 WHERE user_id = ? AND revoked_at IS NULL",
        (vault.now_iso(), user_id),
    )
    conn.commit()
    return cur.rowcount


def open_case(conn: sqlite3.Connection, responder_id: str, case_code: str, access_code: str):
    row = conn.execute(
        "SELECT * FROM case_shares WHERE case_code = ?", (case_code.strip().upper(),)
    ).fetchone()
    now = datetime.now(UTC)
    if row is None or row["revoked_at"] or datetime.fromisoformat(row["expires_at"]) <= now:
        raise CaseError(404)
    if not verify_secret(row["access_code_hash"], access_code.strip()):
        raise CaseError(403)
    if row["responder_id"] and row["responder_id"] != responder_id:
        raise CaseError(403)
    if not row["responder_id"]:
        conn.execute(
            "UPDATE case_shares SET responder_id = ? WHERE id = ?", (responder_id, row["id"])
        )
        conn.commit()

    timeline = [
        {
            "date": p["created_at"][:10],
            "level": p["threat_level"],
            "category": p["category"],
            "summary": p["redacted_summary"],
            "sha256": p["evidence_hash"],
        }
        for p in vault.list_proofs(conn, row["user_id"])
    ]
    contact = None
    if row["identity_shared"] and row["consented_contact_enc"]:
        contact = encryptor.decrypt(row["consented_contact_enc"])
    return {
        "case_code": row["case_code"],
        "expires": row["expires_at"][:10],
        "timeline": timeline,
        "contact": contact,
        "notice": "Fingerprints show a file is unchanged only if the survivor still has the "
        "original. Gasha has not verified the content.",
    }
