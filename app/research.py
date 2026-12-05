"""Researcher accounts, pull-only surveys, anonymous responses and owner-only results.

- research_responses never stores a user or Telegram ID; submitted_day is date-only.
- Results are aggregated per question (no per-person rows) and stay locked until the survey
  has at least min_results_threshold responses.
"""

import json
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta

from app.security import verify_secret
from app.vault import now_iso

MAX_LOGIN_ATTEMPTS = 5
LOCK_MINUTES = 15
TEXT_ANSWER_MAX = 500
SCALE = range(1, 6)


class AccountLocked(Exception):
    def __init__(self, until: str):
        super().__init__("account locked")
        self.until = until


# --- researcher login -------------------------------------------------------------


def authenticate(conn: sqlite3.Connection, researcher_id: str, password: str):
    """Return the responder row, or None. Raise AccountLocked while locked / on 5th miss."""
    row = conn.execute(
        "SELECT * FROM responders WHERE id = ? AND is_active = 1", (researcher_id,)
    ).fetchone()
    if row is None:
        return None
    now = datetime.now(UTC)
    if row["locked_until"] and datetime.fromisoformat(row["locked_until"]) > now:
        raise AccountLocked(row["locked_until"])
    if verify_secret(row["password_hash"], password):
        conn.execute(
            "UPDATE responders SET failed_attempts = 0, locked_until = NULL WHERE id = ?",
            (row["id"],),
        )
        conn.commit()
        return row
    attempts = row["failed_attempts"] + 1
    if attempts >= MAX_LOGIN_ATTEMPTS:
        until = (now + timedelta(minutes=LOCK_MINUTES)).isoformat(timespec="seconds")
        conn.execute(
            "UPDATE responders SET failed_attempts = 0, locked_until = ? WHERE id = ?",
            (until, row["id"]),
        )
        conn.commit()
        raise AccountLocked(until)
    conn.execute("UPDATE responders SET failed_attempts = ? WHERE id = ?", (attempts, row["id"]))
    conn.commit()
    return None


def get_responder(conn: sqlite3.Connection, responder_id: str):
    return conn.execute(
        "SELECT * FROM responders WHERE id = ? AND is_active = 1", (responder_id,)
    ).fetchone()


# --- surveys ---------------------------------------------------------------------------


def create_survey(conn: sqlite3.Connection, researcher_id: str, data: dict) -> str:
    survey_id = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO research_surveys (id, researcher_id, title, purpose_summary, consent_text, "
        "estimated_minutes, ethics_ref, questions_json, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending_review', ?)",
        (
            survey_id,
            researcher_id,
            data["title"],
            data["purpose_summary"],
            data["consent_text"],
            data["estimated_minutes"],
            data.get("ethics_ref"),
            json.dumps(data["questions"], ensure_ascii=False),
            now_iso(),
        ),
    )
    conn.commit()
    return survey_id


def get_survey(conn: sqlite3.Connection, survey_id: str):
    return conn.execute("SELECT * FROM research_surveys WHERE id = ?", (survey_id,)).fetchone()


def response_count(conn: sqlite3.Connection, survey_id: str) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM research_responses WHERE survey_id = ?", (survey_id,)
    ).fetchone()[0]


def my_surveys(conn: sqlite3.Connection, researcher_id: str) -> list[dict]:
    rows = conn.execute(
        "SELECT id, title, status, min_results_threshold, created_at FROM research_surveys "
        "WHERE researcher_id = ? ORDER BY created_at DESC",
        (researcher_id,),
    ).fetchall()
    return [dict(r) | {"responses": response_count(conn, r["id"])} for r in rows]


def approved_surveys(conn: sqlite3.Connection) -> list[dict]:
    """Surveys the bot may list (pull-only). No researcher contact details."""
    rows = conn.execute(
        "SELECT s.id, s.title, s.purpose_summary, s.consent_text, s.estimated_minutes, "
        "s.questions_json, r.organization_label FROM research_surveys s "
        "JOIN responders r ON r.id = s.researcher_id "
        "WHERE s.status = 'approved' ORDER BY s.reviewed_at"
    ).fetchall()
    return [dict(r) | {"questions": json.loads(r["questions_json"])} for r in rows]


# --- anonymous responses ----------------------------------------------------------------


def clean_answers(questions: list[dict], answers: dict) -> dict:
    """Keep only valid answers; every question is optional (skipped = absent)."""
    out = {}
    for i, q in enumerate(questions):
        value = answers.get(str(i))
        if value is None:
            continue
        if q["type"] == "choice" and isinstance(value, int) and 0 <= value < len(q["options"]):
            out[str(i)] = value
        elif q["type"] == "scale" and isinstance(value, int) and value in SCALE:
            out[str(i)] = value
        elif q["type"] == "text" and isinstance(value, str) and value.strip():
            out[str(i)] = value.strip()[:TEXT_ANSWER_MAX]
    return out


def submit_response(conn: sqlite3.Connection, survey_id: str, answers: dict) -> bool:
    """Store answers with no user/Telegram ID and a date-only day. Approved surveys only."""
    survey = get_survey(conn, survey_id)
    if survey is None or survey["status"] != "approved":
        return False
    cleaned = clean_answers(json.loads(survey["questions_json"]), answers)
    conn.execute(
        "INSERT INTO research_responses (id, survey_id, answers_json, submitted_day) "
        "VALUES (?, ?, ?, ?)",
        (
            uuid.uuid4().hex,
            survey_id,
            json.dumps(cleaned, ensure_ascii=False),
            datetime.now(UTC).date().isoformat(),
        ),
    )
    conn.commit()
    return True


# --- owner-only results -------------------------------------------------------------


def results(conn: sqlite3.Connection, survey) -> dict:
    """Aggregates per question. Locked below the threshold. Caller enforces ownership."""
    count = response_count(conn, survey["id"])
    threshold = survey["min_results_threshold"]
    base = {
        "survey_id": survey["id"],
        "title": survey["title"],
        "count": count,
        "threshold": threshold,
    }
    if count < threshold:
        return base | {"locked": True}

    questions = json.loads(survey["questions_json"])
    # Random uuid order: text answers come back in no meaningful time order.
    rows = conn.execute(
        "SELECT answers_json FROM research_responses WHERE survey_id = ? ORDER BY id",
        (survey["id"],),
    ).fetchall()
    answers = [json.loads(r[0]) for r in rows]
    summary = []
    for i, q in enumerate(questions):
        given = [a[str(i)] for a in answers if str(i) in a]
        item = {
            "text": q["text"],
            "type": q["type"],
            "answered": len(given),
            "skipped": count - len(given),
        }
        if q["type"] == "choice":
            item["counts"] = {opt: given.count(k) for k, opt in enumerate(q["options"])}
        elif q["type"] == "scale":
            item["counts"] = {str(k): given.count(k) for k in SCALE}
        else:
            item["answers"] = given
        summary.append(item)
    return base | {"locked": False, "questions": summary}
