"""M13 caption helper: her draft in, a safer suggestion out.

Masks phone numbers, ID/account numbers, @handles and address phrases with "•••".
Rule-based and in memory only; the draft is never stored or logged. Gasha posts only
after she taps Confirm.
"""

import re

from app.classifier import ADDRESS_TERMS, LOCATION_TERMS

MASK = "•••"
_PHONE = re.compile(r"(?<!\w)(?:\+|00)?\d[\d\s-]{7,16}\d(?!\w)")
_ID = re.compile(r"\b\d{6,}\b")
_HANDLE = re.compile(r"(?<![\w@])@[A-Za-z0-9_]{4,32}\b")
_GEEZ = re.compile(r"[ሀ-፿]")


def _term_rx(term: str) -> str:
    if _GEEZ.search(term):
        return re.escape(term)
    return r"(?<!\w)" + re.escape(term) + r"(?!\w)"


_TERMS = [t for table in (ADDRESS_TERMS, LOCATION_TERMS) for ts in table.values() for t in ts]
# The address word and the rest of its clause (up to punctuation, at most ~60 chars).
_ADDRESS = re.compile(
    r"(?i)(?:" + "|".join(_term_rx(t) for t in sorted(_TERMS, key=len, reverse=True)) + r")"
    r"[^.,!?;:\n።፣፤]{0,60}"
)


def suggest(text: str) -> dict:
    """Return {"text": suggestion, "changed": [reason codes]}."""
    out, changed = text, []
    for code, rx in (
        ("phone_number", _PHONE),
        ("id_number", _ID),
        ("handle", _HANDLE),
        ("address", _ADDRESS),
    ):
        out, n = rx.subn(MASK, out)
        if n:
            changed.append(code)
    out = re.sub(r"(?:•••\s*){2,}", MASK + " ", out).strip()
    return {"text": out, "changed": changed}
