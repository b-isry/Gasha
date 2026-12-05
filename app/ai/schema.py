"""Enum-only model output. Free text from the model is never accepted or shown."""

import json
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Badge(StrEnum):
    green = "green"
    yellow = "yellow"
    red = "red"


class Category(StrEnum):
    none = "none"
    rude = "rude"
    sexual_harassment = "sexual_harassment"
    blackmail = "blackmail"
    stalking = "stalking"
    physical_danger = "physical_danger"
    scam = "scam"
    phishing = "phishing"
    telebirr_extortion = "telebirr_extortion"
    impersonation = "impersonation"


class Confidence(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"


class DeepCheckResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    badge: Badge
    categories: list[Category] = Field(default_factory=list, max_length=5)
    confidence: Confidence


def response_schema() -> dict:
    """Gemini responseSchema (OpenAPI subset) matching DeepCheckResult."""

    def enum(e):
        return {"type": "STRING", "enum": [m.value for m in e]}

    return {
        "type": "OBJECT",
        "properties": {
            "badge": enum(Badge),
            "categories": {"type": "ARRAY", "items": enum(Category), "maxItems": 5},
            "confidence": enum(Confidence),
        },
        "required": ["badge", "categories", "confidence"],
    }


def parse_output(raw: str) -> DeepCheckResult | None:
    """Strictly parse model JSON. Anything else (extra keys, free text) -> None."""
    try:
        return DeepCheckResult.model_validate(json.loads(raw))
    except (ValueError, TypeError, ValidationError):
        return None
