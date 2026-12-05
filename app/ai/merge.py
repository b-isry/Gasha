"""Combine the rule-based result with an optional deep-check answer.

The rule-based level is the floor: the AI can raise the level or add scam flags, never
lower or remove anything. A low-confidence answer changes nothing. Only enum values are
used, so every word she sees comes from Gasha's own i18n templates.
"""

from app.ai.schema import Confidence, DeepCheckResult, ScamType
from app.classifier import LEVEL_LABELS, message_badge

_LEVEL_OF = {label: level for level, label in LEVEL_LABELS.items()}
_FLAG_CATEGORIES = ("scam", "phishing", "telebirr_extortion")
_SCAM_FLAG = {
    ScamType.job_or_scholarship: "scam",
    ScamType.prize_or_lottery: "scam",
    ScamType.investment: "scam",
    ScamType.login_code: "phishing",
    ScamType.fake_link: "phishing",
    ScamType.telebirr_extortion: "telebirr_extortion",
}


def merge(rule: dict, ai: DeepCheckResult | None) -> dict:
    """Return a new result dict with deep = "ok" or "unavailable" and deep_raised."""
    out = {**rule, "flags": list(rule["flags"]), "categories": list(rule["categories"])}
    if ai is None:
        return {**out, "deep": "unavailable", "deep_raised": False}
    if ai.confidence == Confidence.low:
        return {**out, "deep": "ok", "deep_raised": False}

    cats = [c.value for c in ai.categories]
    level = max(
        rule["level"],
        int(ai.level.value),
        *(_LEVEL_OF[c] for c in cats if c in _LEVEL_OF),
    )
    new_flags = {c for c in cats if c in _FLAG_CATEGORIES}
    if ai.scam_type in _SCAM_FLAG:
        new_flags.add(_SCAM_FLAG[ai.scam_type])
    flags = out["flags"] + [f for f in _FLAG_CATEGORIES if f in new_flags and f not in out["flags"]]

    if level > rule["level"] and LEVEL_LABELS[level] not in out["categories"]:
        out["categories"].append(LEVEL_LABELS[level])
    raised = level > rule["level"] or len(flags) > len(rule["flags"])
    return {
        **out,
        "level": level,
        "label": LEVEL_LABELS[level],
        "flags": flags,
        "badge": message_badge(level, flags),
        "deep": "ok",
        "deep_raised": raised,
    }
