"""M13 social triage for comments on her shielded Telegram groups and Facebook Pages.

- Decide: level >= 3 or a red flag -> remove (Telegram delete, Facebook hide);
  level 2 or yellow -> review queue; otherwise allow.
- Optional deeper check (Gemini) runs only if she switched it on for her comments; the
  provider redacts the text, and the rule result stays the floor.
- The review queue keeps comment text in RAM only, for 24 hours at most. It is never
  written to disk, SQLite or logs. Only daily counts (category + action) are persisted,
  with no user, chat, page or comment ID.
- Gasha never drafts or sends replies to commenters.
"""

import logging
import secrets
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.ai import provider
from app.ai.merge import merge
from app.classifier import classify_message
from app.db import session
from app.security import RateLimiter

log = logging.getLogger("gasha.triage")

QUEUE_TTL = 24 * 3600
MAX_QUEUE = 100  # per owner; oldest dropped first
MAX_TEXT = 1000
SOURCES = ("telegram_group", "facebook_page")
_LEVEL_CATS = {"rude", "sexual_harassment", "blackmail", "stalking", "physical_danger"}
_deep_limiter = RateLimiter(20, 60)


@dataclass
class Item:
    id: str
    owner: int
    source: str
    place: str  # group or Page title
    category: str
    text: str  # RAM only
    ref: dict  # {"chat_id", "message_id"} or {"page_id", "comment_id"}
    expires: float
    shown: bool = False


@dataclass
class _OwnerState:
    queue: dict[str, Item] = field(default_factory=dict)
    deep: bool = False
    seen: dict[str, float] = field(default_factory=dict)  # Facebook comment IDs -> expiry
    totals: dict[str, dict[str, int]] = field(default_factory=dict)  # place -> action -> n


_owners: dict[int, _OwnerState] = {}


def _state(owner: int) -> _OwnerState:
    return _owners.setdefault(owner, _OwnerState())


# --- classify and decide -----------------------------------------------------------


def category_of(result: dict) -> str:
    return result["label"] if result["level"] else (result["flags"] or ["other"])[0]


def decide(result: dict) -> str:
    if result["level"] >= 3 or result["badge"] == "red":
        return "remove"
    if result["level"] == 2 or result["badge"] == "yellow":
        return "queue"
    return "allow"


def deep_enabled(owner: int) -> bool:
    return _state(owner).deep and provider.ai_enabled()


def set_deep(owner: int, on: bool) -> None:
    _state(owner).deep = on


async def classify(owner: int | None, text: str) -> dict:
    """Rule-based result; raised (never lowered) by Gemini only if she turned it on."""
    rule = classify_message(text)
    if owner is None or decide(rule) == "remove" or not deep_enabled(owner):
        return rule
    if not _deep_limiter.allow(f"triage:{owner}"):
        return rule
    return merge(rule, await provider.deep_check(text, consent=True))


# --- review queue (RAM only) ---------------------------------------------------------


def purge_expired() -> None:
    now = time.time()
    for st in _owners.values():
        for item_id in [k for k, it in st.queue.items() if it.expires < now]:
            item = st.queue.pop(item_id)
            record(item.source, item.category, "expired")
        for cid in [k for k, exp in st.seen.items() if exp < now]:
            del st.seen[cid]


def enqueue(owner: int, source: str, place: str, category: str, text: str, ref: dict) -> Item:
    purge_expired()
    st = _state(owner)
    while len(st.queue) >= MAX_QUEUE:
        st.queue.pop(next(iter(st.queue)))
    item = Item(
        id=secrets.token_urlsafe(6),
        owner=owner,
        source=source,
        place=place,
        category=category,
        text=text[:MAX_TEXT],
        ref=ref,
        expires=time.time() + QUEUE_TTL,
    )
    st.queue[item.id] = item
    return item


def pending(owner: int) -> list[Item]:
    purge_expired()
    return list(_state(owner).queue.values())


def take(owner: int, item_id: str) -> Item | None:
    """Remove the item from the queue (its text is dropped) and return it."""
    purge_expired()
    return _state(owner).queue.pop(item_id, None)


def seen(owner: int, comment_id: str) -> bool:
    """Facebook comments already triaged in the last 24 h are not queued twice."""
    st = _state(owner)
    if comment_id in st.seen or any(
        it.ref.get("comment_id") == comment_id for it in st.queue.values()
    ):
        return True
    st.seen[comment_id] = time.time() + QUEUE_TTL
    return False


def forget(owner: int) -> None:
    """Hide / wipe: drop her queue, settings and RAM counters."""
    _owners.pop(owner, None)


# --- counts --------------------------------------------------------------------------


def count(owner: int, source: str, place: str, category: str, action: str) -> None:
    totals = _state(owner).totals.setdefault(place, {})
    totals[action] = totals.get(action, 0) + 1
    record(source, category, action)


def totals(owner: int) -> dict[str, dict[str, int]]:
    return _state(owner).totals


def record(source: str, category: str, action: str) -> None:
    """Persist one daily count. No ID or text."""
    day = datetime.now(UTC).date().isoformat()
    try:
        with session() as conn:
            conn.execute(
                "INSERT INTO triage_counts (day, source, category, action, n) "
                "VALUES (?, ?, ?, ?, 1) ON CONFLICT (day, source, category, action) "
                "DO UPDATE SET n = n + 1",
                (day, source, category, action),
            )
            conn.commit()
    except Exception as exc:  # noqa: BLE001 - counts must never break the shield
        log.warning("triage count not saved: %s", type(exc).__name__)
