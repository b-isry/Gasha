"""AI provider switch. AI_MODE=off (default) or hosted (Gemini).

Missing key, mode off, no consent, timeout or bad output all return None: the caller
keeps the rule-based result and never shows an error. Text is redacted here, so a
caller cannot forget. Nothing here logs text.
"""

import logging

import httpx

from app.ai.prompts import SYSTEM_PROMPT, build_user_part
from app.ai.redact import redact
from app.ai.schema import DeepCheckResult, parse_output, response_schema
from app.config import settings

log = logging.getLogger("gasha.ai")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
TIMEOUT_SECONDS = 10


def ai_enabled() -> bool:
    return settings.ai_mode == "hosted" and bool(settings.ai_api_key)


async def deep_check(text: str, *, consent: bool) -> DeepCheckResult | None:
    """Send a redacted copy to the hosted model. consent must be this use's explicit yes."""
    if not consent or not ai_enabled() or not text.strip():
        return None
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": build_user_part(redact(text))}]}],
        "generationConfig": {
            "temperature": 0,
            "responseMimeType": "application/json",
            "responseSchema": response_schema(),
        },
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            resp = await client.post(
                GEMINI_URL.format(model=settings.ai_model),
                headers={"x-goog-api-key": settings.ai_api_key},
                json=body,
            )
        resp.raise_for_status()
        raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        log.warning("deep check unavailable: %s", type(exc).__name__)
        return None
    return parse_output(raw)
