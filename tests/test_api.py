"""API: analyze endpoint returns badges and enforces 429."""

from fastapi.testclient import TestClient

from app.main import app
from app.web import routes

client = TestClient(app)  # no lifespan: analyze needs no DB


def test_analyze_returns_badge_and_post_risk():
    routes.analyze_limiter.reset()
    r = client.post("/api/v1/analyze/message", json={"text": "I will kill you"})
    assert r.status_code == 200
    assert r.json()["level"] == 5 and r.json()["badge"] == "red"

    r = client.post("/api/v1/analyze/message", json={"text": "Call 0911234567", "kind": "post"})
    assert r.json()["post_risk"]["badge"] == "red"


def test_analyze_rate_limit_429(monkeypatch):
    monkeypatch.setattr(routes.analyze_limiter, "limit", 3)
    routes.analyze_limiter.reset()
    for _ in range(3):
        assert client.post("/api/v1/analyze/message", json={"text": "hi"}).status_code == 200
    assert client.post("/api/v1/analyze/message", json={"text": "hi"}).status_code == 429
    routes.analyze_limiter.reset()
