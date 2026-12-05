"""AI provider switch. AI_MODE=off (default) or hosted (Google Gemini REST API).

Returns None, and the caller keeps the rule-based result, when: mode is off, the key is
missing, there is no consent, the request fails or times out, Google blocks the prompt,
the answer did not finish normally (finishReason != STOP), or the answer is not the
enum-only schema. Text is redacted and cut to 1000 characters here, so a caller cannot
forget. Nothing here logs text, the key or the request URL.
"""

import logging

import httpx

from app.ai.prompts import MAX_INPUT_CHARS, SYSTEM_PROMPT, build_user_part
from app.ai.redact import redact
from app.ai.schema import DeepCheckResult, parse_output, response_schema
from app.config import settings

log = logging.getLogger("gasha.ai")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
TIMEOUT_SECONDS = 8.0
# Least restrictive: abusive messages are exactly what we need classified, not blocked.
SAFETY_CATEGORIES = (
    "HARM_CATEGORY_HARASSMENT",
    "HARM_CATEGORY_HATE_SPEECH",
    "HARM_CATEGORY_SEXUALLY_EXPLICIT",
    "HARM_CATEGORY_DANGEROUS_CONTENT",
)
_transport: httpx.AsyncBaseTransport | None = None  # tests inject httpx.MockTransport


def ai_enabled() -> bool:
    return settings.ai_mode == "hosted" and bool(settings.ai_api_key)


def _supports_zero_thinking(model: str) -> bool:
    # Gemini 2.5 Flash / Flash-Lite accept thinkingBudget 0; Pro models do not.
    return "2.5-flash" in model


def build_request(text: str) -> dict:
    """The full request body. Only the redacted, cut text is included."""
    config: dict = {
        "temperature": 0,
        "responseMimeType": "application/json",
        "responseSchema": response_schema(),
    }
    if _supports_zero_thinking(settings.ai_model):
        config["thinkingConfig"] = {"thinkingBudget": 0}
    return {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [
            {"role": "user", "parts": [{"text": build_user_part(redact(text)[:MAX_INPUT_CHARS])}]}
        ],
        "generationConfig": config,
        "safetySettings": [{"category": c, "threshold": "OFF"} for c in SAFETY_CATEGORIES],
    }


def _answer_text(data: dict) -> str | None:
    if (data.get("promptFeedback") or {}).get("blockReason"):
        return None
    candidates = data.get("candidates") or []
    if not candidates or candidates[0].get("finishReason") != "STOP":
        return None
    parts = (candidates[0].get("content") or {}).get("parts") or []
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


async def deep_check(text: str, *, consent: bool) -> DeepCheckResult | None:
    """Send a redacted copy to Gemini. consent must be her explicit yes for this one use."""
    if not consent or not ai_enabled() or not text.strip():
        return None
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=_transport) as client:
            resp = await client.post(
                GEMINI_URL.format(model=settings.ai_model),
                headers={"x-goog-api-key": settings.ai_api_key},
                json=build_request(text),
            )
        resp.raise_for_status()
        raw = _answer_text(resp.json())
    except (httpx.HTTPError, ValueError, TypeError, AttributeError) as exc:
        # Type name only: exception text can contain the URL or response body.
        log.warning("deep check unavailable: %s", type(exc).__name__)
        return None
    if raw is None:
        log.warning("deep check unavailable: blocked or unfinished")
        return None
    result = parse_output(raw)
    if result is None:
        log.warning("deep check unavailable: schema")
    return result
