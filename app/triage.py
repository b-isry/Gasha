"""M13 social triage for comments on her shielded Telegram groups and Facebook Pages.

- Decide: level >= 3 or a red flag -> remove (Telegram delete, Facebook hide);
  level 2 or yellow -> review queue; otherwise allow.
- Optional deeper check (Gemini) runs only if she switched it on for her comments; the
  provider redacts the text, and the rule result stays the floor.
- The review queue keeps comment text in RAM only, for 24 hours at most. It is never
  written to disk, SQLite or logs. Only daily counts (category + action) are persisted,
  with no user, chat, page or comment ID.
- Raid digest: flagged comments on one group/Page are grouped into bursts (a burst ends
  after 10 quiet minutes). One calm, counts-only summary per burst; a burst counts as a
  raid when 5+ flagged comments land within 10 minutes.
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
BURST_QUIET = 600  # seconds without a flagged comment that end a burst
RAID_WINDOW = 600
RAID_MIN = 5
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
class Burst:
    times: list[float] = field(default_factory=list)
    cats: dict[str, int] = field(default_factory=dict)
    removed: int = 0
    queued: int = 0


@dataclass
class _OwnerState:
    queue: dict[str, Item] = field(default_factory=dict)
    deep: bool = False
    seen: dict[str, float] = field(default_factory=dict)  # Facebook comment IDs -> expiry
    totals: dict[str, dict[str, int]] = field(default_factory=dict)  # place -> action -> n
    bursts: dict[str, Burst] = field(default_factory=dict)  # place -> open burst
    digests: dict[str, dict] = field(default_factory=dict)  # place -> last digest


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


# --- raid digest (heuristics, counts only) -------------------------------------------


def burst_stats(times: list[float]) -> dict:
    """n, duration in minutes, busiest 10-minute window, raid yes/no."""
    times = sorted(times)
    peak, lo = 0, 0
    for hi, ts in enumerate(times):
        while ts - times[lo] > RAID_WINDOW:
            lo += 1
        peak = max(peak, hi - lo + 1)
    minutes = round((times[-1] - times[0]) / 60) if times else 0
    return {"n": len(times), "minutes": max(minutes, 1), "peak": peak, "raid": peak >= RAID_MIN}


def note(owner: int, place: str, category: str, action: str, ts: float | None = None) -> bool:
    """Add one flagged comment to the open burst. True if this started a new burst."""
    st = _state(owner)
    burst = st.bursts.get(place)
    new = burst is None
    if new:
        burst = st.bursts[place] = Burst()
    burst.times.append(ts or time.time())
    burst.cats[category] = burst.cats.get(category, 0) + 1
    if action == "removed":
        burst.removed += 1
    else:
        burst.queued += 1
    return new


def burst_wait(owner: int, place: str) -> float | None:
    """Seconds until the open burst counts as over; None if there is none."""
    burst = _state(owner).bursts.get(place)
    if burst is None:
        return None
    return max(burst.times) + BURST_QUIET - time.time()


def _digest(burst: Burst) -> dict:
    return {
        **burst_stats(burst.times),
        "cats": dict(burst.cats),
        "removed": burst.removed,
        "queued": burst.queued,
        "ended": time.time(),
    }


def close_burst(owner: int, place: str) -> dict | None:
    st = _state(owner)
    burst = st.bursts.get(place)
    if burst is None or max(burst.times) + BURST_QUIET > time.time():
        return None
    del st.bursts[place]
    st.digests[place] = _digest(burst)
    return st.digests[place]


def digest_from_scan(owner: int, place: str, scan: dict) -> dict | None:
    """Facebook scans: one digest per scan, timed by the comments' created_time."""
    times = []
    for raw in scan.get("times", []):
        try:
            times.append(datetime.fromisoformat(raw.replace("+0000", "+00:00")).timestamp())
        except ValueError:
            continue
    if not scan.get("cats"):
        return None
    burst = Burst(times=times or [time.time()], cats=dict(scan["cats"]))
    burst.removed, burst.queued = scan.get("hidden", 0), scan.get("queued", 0)
    _state(owner).digests[place] = _digest(burst)
    return _state(owner).digests[place]


def overview(owner: int) -> dict:
    """For /summary: totals per place, open bursts and the last digest per place."""
    st = _state(owner)
    return {
        "totals": st.totals,
        "open": {p: _digest(b) for p, b in st.bursts.items()},
        "digests": st.digests,
    }
