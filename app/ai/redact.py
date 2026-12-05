"""Remove personal details before any text leaves the server.

Replaces links, emails, phone numbers, @handles and long digit runs (IDs, account and
transaction numbers) with fixed placeholders. Names cannot be found reliably by rules,
so the consent text must say that names may remain.
"""

import re

# Order matters: full URLs, then emails, then bare domains, then phones and digit runs.
_RULES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"(?i)\b(?:https?://|www\.)\S+"), "[LINK]"),
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
    (
        re.compile(
            r"(?i)\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|et|info|xyz|top|online|site|"
            r"click|link|app|io|me|ly|co|biz|live|shop)\b(?:/\S*)?"
        ),
        "[LINK]",
    ),
    (re.compile(r"(?<!\w)@[A-Za-z0-9_]{4,32}\b"), "[HANDLE]"),
    # Ethiopian and international phone numbers, with spaces or dashes.
    (re.compile(r"(?<!\w)(?:\+|00)?\d[\d\s-]{7,16}\d(?!\w)"), "[PHONE]"),
    # Transaction / reference codes: mixed upper-case letters and digits, 8+ chars.
    (re.compile(r"\b(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{8,}\b"), "[CODE]"),
    (re.compile(r"\d{4,}"), "[NUMBER]"),
]


def redact(text: str) -> str:
    for pattern, placeholder in _RULES:
        text = pattern.sub(placeholder, text)
    return text
