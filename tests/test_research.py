"""Owner-only results (403), lock below threshold, and no user ID in research_responses.
All researchers, surveys and answers are fictional."""

import re

import pytest
from fastapi.testclient import TestClient

from app import research
from app.db import session
from app.main import app
from app.security import hash_secret
from app.vault import now_iso
from app.web import routes

client = TestClient(app)
PASSWORD = "demo-pass-1234"
SURVEY = {
    "title": "Fictional study on online safety habits",
    "purpose_summary": "Understand which safety settings people find easy to use.",
    "consent_text": "Fictional University asks 3 short questions, about 2 minutes, anonymous.",
    "estimated_minutes": 2,
    "ethics_ref": "DEMO-ETH-001",
    "questions": [
        {
            "text": "Have you changed your Telegram privacy settings?",
            "type": "choice",
            "options": ["Yes", "No", "Not sure"],
        },
        {"text": "How safe do you feel online?", "type": "scale"},
        {"text": "One tip you would share?", "type": "text"},
    ],
}


@pytest.fixture(autouse=True)
def _reset_limits():
    routes.login_limiter.reset()


def _researcher(rid: str) -> None:
    with session() as conn:
        conn.execute(
            "INSERT INTO responders (id, role, organization_label, password_hash, is_verified, "
            "created_at) VALUES (?, 'researcher', 'Fictional University', ?, 1, ?)",
            (rid, hash_secret(PASSWORD), now_iso()),
        )
        conn.commit()


def _token(rid: str) -> dict:
    r = client.post("/api/v1/research/login", json={"researcher_id": rid, "password": PASSWORD})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _approved_survey(owner_headers: dict) -> str:
    r = client.post("/api/v1/research/surveys", json=SURVEY, headers=owner_headers)
    assert r.status_code == 201 and r.json()["status"] == "pending_review"
    survey_id = r.json()["id"]
    with session() as conn:
        conn.execute("UPDATE research_surveys SET status = 'approved' WHERE id = ?", (survey_id,))
        conn.commit()
    return survey_id


def _answer(survey_id: str, n: int) -> None:
    with session() as conn:
        for _ in range(n):
            assert research.submit_response(conn, survey_id, {"0": 1, "1": 4, "2": "Use a PIN"})


def test_non_owner_researcher_gets_403(db_path):
    _researcher("r_owner")
    _researcher("r_other")
    owner, other = _token("r_owner"), _token("r_other")
    survey_id = _approved_survey(owner)
    _answer(survey_id, 5)

    url = f"/api/v1/research/surveys/{survey_id}/responses"
    assert client.get(url, headers=other).status_code == 403
    assert client.get(url).status_code == 401
    assert client.get(url, headers=owner).status_code == 200


def test_results_locked_below_threshold(db_path):
    _researcher("r_owner")
    owner = _token("r_owner")
    survey_id = _approved_survey(owner)
    url = f"/api/v1/research/surveys/{survey_id}/responses"

    _answer(survey_id, 4)
    body = client.get(url, headers=owner).json()
    assert body["locked"] is True and body["count"] == 4 and body["threshold"] == 5
    assert "questions" not in body

    _answer(survey_id, 1)
    body = client.get(url, headers=owner).json()
    assert body["locked"] is False and body["count"] == 5
    assert body["questions"][0]["counts"] == {"Yes": 0, "No": 5, "Not sure": 0}


def test_research_responses_store_no_user_id(db_path):
    _researcher("r_owner")
    survey_id = _approved_survey(_token("r_owner"))
    _answer(survey_id, 1)

    with session() as conn:
        cols = {row[1] for row in conn.execute("PRAGMA table_info(research_responses)")}
        row = conn.execute("SELECT * FROM research_responses").fetchone()
    assert cols == {"id", "survey_id", "answers_json", "submitted_day"}
    assert not any("user" in c or "telegram" in c for c in cols)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["submitted_day"])  # date only, no time
