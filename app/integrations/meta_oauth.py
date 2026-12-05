"""Meta OAuth for Facebook Pages (P2): official consent flow, publish, hide abusive comments.

- Gasha never sees her Facebook password: she logs in on facebook.com and grants scopes.
- OAuth `state` is random, single-use, expires in 10 minutes, kept in memory only.
- Page tokens are Fernet-encrypted in meta_connections and deleted on disconnect or /wipe.
- Works for app-role test accounts until Meta app review. Instagram is roadmap.
Tokens and comment text are never logged (httpx logging is muted in app.main).
"""

import json
import secrets
import sqlite3
import time
import uuid
from urllib.parse import urlencode

import httpx

from app import triage
from app.config import settings
from app.security import encryptor
from app.vault import now_iso

GRAPH = "https://graph.facebook.com"
SCOPES = "pages_show_list,pages_manage_posts,pages_read_engagement,pages_manage_engagement"
STATE_TTL = 600
PLATFORM = "facebook_page"

_states: dict[str, tuple[str, float]] = {}


def redirect_uri() -> str:
    if settings.meta_redirect_uri:
        return settings.meta_redirect_uri
    if settings.webhook_url:
        return settings.webhook_url.rstrip("/") + "/api/v1/meta/callback"
    return ""


def enabled() -> bool:
    return bool(settings.meta_app_id and settings.meta_app_secret and redirect_uri())


def _graph(path: str) -> str:
    return f"{GRAPH}/{settings.meta_graph_version}/{path.lstrip('/')}"


def start_auth(telegram_user_id: int | str) -> str:
    now = time.time()
    for key in [k for k, (_, exp) in _states.items() if exp < now]:
        del _states[key]
    state = secrets.token_urlsafe(24)
    _states[state] = (str(telegram_user_id), now + STATE_TTL)
    query = urlencode(
        {
            "client_id": settings.meta_app_id,
            "redirect_uri": redirect_uri(),
            "state": state,
            "scope": SCOPES,
            "response_type": "code",
        }
    )
    return f"https://www.facebook.com/{settings.meta_graph_version}/dialog/oauth?{query}"


def pop_state(state: str) -> str | None:
    entry = _states.pop(state, None)
    if not entry or entry[1] < time.time():
        return None
    return entry[0]


async def exchange_code_for_pages(code: str) -> list[dict]:
    """code -> short user token -> long-lived user token -> Page tokens."""
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(
            _graph("oauth/access_token"),
            params={
                "client_id": settings.meta_app_id,
                "client_secret": settings.meta_app_secret,
                "redirect_uri": redirect_uri(),
                "code": code,
            },
        )
        r.raise_for_status()
        short = r.json()["access_token"]
        r = await client.get(
            _graph("oauth/access_token"),
            params={
                "grant_type": "fb_exchange_token",
                "client_id": settings.meta_app_id,
                "client_secret": settings.meta_app_secret,
                "fb_exchange_token": short,
            },
        )
        r.raise_for_status()
        long_lived = r.json()["access_token"]
        r = await client.get(
            _graph("me/accounts"),
            params={"fields": "id,name,access_token", "access_token": long_lived},
        )
        r.raise_for_status()
        return [
            {"id": p["id"], "name": p.get("name", "Page"), "token": p["access_token"]}
            for p in r.json().get("data", [])
        ]


# --- storage (encrypted) ------------------------------------------------------------


def save_pages(conn: sqlite3.Connection, user_id: str, pages: list[dict]) -> None:
    conn.execute(
        "DELETE FROM meta_connections WHERE user_id = ? AND platform = ?", (user_id, PLATFORM)
    )
    for page in pages:
        conn.execute(
            "INSERT INTO meta_connections (id, user_id, platform, encrypted_token, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (uuid.uuid4().hex, user_id, PLATFORM, encryptor.encrypt(json.dumps(page)), now_iso()),
        )
    conn.commit()


def get_pages(conn: sqlite3.Connection, user_id: str) -> list[dict]:
    rows = conn.execute(
        "SELECT encrypted_token FROM meta_connections "
        "WHERE user_id = ? AND platform = ? AND revoked_at IS NULL ORDER BY created_at",
        (user_id, PLATFORM),
    ).fetchall()
    pages = []
    for r in rows:
        raw = encryptor.decrypt(r[0])
        if raw:
            pages.append(json.loads(raw))
    return pages


def disconnect(conn: sqlite3.Connection, user_id: str) -> None:
    conn.execute("DELETE FROM meta_connections WHERE user_id = ?", (user_id,))
    conn.commit()


# --- actions ---------------------------------------------------------------------------


async def publish(page: dict, message: str) -> bool:
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(
            _graph(f"{page['id']}/feed"),
            data={"message": message, "access_token": page["token"]},
        )
        return r.status_code == 200


async def hide_comment(page: dict, comment_id: str) -> bool:
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(
            _graph(comment_id), data={"is_hidden": "true", "access_token": page["token"]}
        )
        return r.status_code == 200


async def triage_comments(page: dict, owner: int, posts: int = 10) -> dict:
    """M13: hide level >= 3 / red, queue level 2 / yellow for her review (RAM only).

    Returns counts and comment times only (for the raid digest); never text.
    """
    out = {"checked": 0, "hidden": 0, "queued": 0, "ok": True, "cats": {}, "times": []}
    source, place = "facebook_page", page.get("name", "Page")
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(
            _graph(f"{page['id']}/posts"),
            params={
                "fields": "comments.limit(50){id,message,is_hidden,created_time}",
                "limit": posts,
                "access_token": page["token"],
            },
        )
        if r.status_code != 200:
            return {**out, "ok": False}
        for post in r.json().get("data", []):
            for c in post.get("comments", {}).get("data", []):
                if c.get("is_hidden") or not c.get("message") or triage.seen(owner, c["id"]):
                    continue
                out["checked"] += 1
                result = await triage.classify(owner, c["message"])
                action = triage.decide(result)
                if action == "allow":
                    continue
                cat = triage.category_of(result)
                if action == "remove":
                    h = await client.post(
                        _graph(c["id"]),
                        data={"is_hidden": "true", "access_token": page["token"]},
                    )
                    if h.status_code != 200:
                        continue
                    out["hidden"] += 1
                    triage.count(owner, source, place, cat, "removed")
                else:
                    ref = {"page_id": page["id"], "comment_id": c["id"]}
                    triage.enqueue(owner, source, place, cat, c["message"], ref)
                    out["queued"] += 1
                    triage.count(owner, source, place, cat, "queued")
                out["cats"][cat] = out["cats"].get(cat, 0) + 1
                if c.get("created_time"):
                    out["times"].append(c["created_time"])
    return out
