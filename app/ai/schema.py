"""Enum-only model output. Free text from the model is never accepted or shown.

level and scam_type and confidence must be valid enum values or the whole answer is
rejected. Category items outside the enum are dropped one by one. Unknown keys reject
the answer (the model was told to return exactly these four).
"""

import json
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class Level(StrEnum):
    """0 = nothing found, then the classifier's 5 levels."""

    none = "0"
    rude = "1"
    sexual_harassment = "2"
    blackmail = "3"
    stalking = "4"
    physical_danger = "5"


class Category(StrEnum):
    rude = "rude"
    sexual_harassment = "sexual_harassment"
    blackmail = "blackmail"
    stalking = "stalking"
    physical_danger = "physical_danger"
    scam = "scam"
    phishing = "phishing"
    telebirr_extortion = "telebirr_extortion"


class ScamType(StrEnum):
    none = "none"
    job_or_scholarship = "job_or_scholarship"
    prize_or_lottery = "prize_or_lottery"
    investment = "investment"
    login_code = "login_code"
    fake_link = "fake_link"
    telebirr_extortion = "telebirr_extortion"


class Confidence(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"


class DeepCheckResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    level: Level
    categories: list[Category] = Field(default_factory=list, max_length=8)
    scam_type: ScamType = ScamType.none
    confidence: Confidence

    @field_validator("categories", mode="before")
    @classmethod
    def _drop_unknown(cls, value):
        if not isinstance(value, list):
            return []
        known = {c.value for c in Category}
        return list(dict.fromkeys(v for v in value if isinstance(v, str) and v in known))


def response_schema() -> dict:
    """Gemini responseSchema (OpenAPI subset). Enums must be strings there."""

    def enum(e):
        return {"type": "STRING", "enum": [m.value for m in e]}

    return {
        "type": "OBJECT",
        "properties": {
            "level": enum(Level),
            "categories": {"type": "ARRAY", "items": enum(Category)},
            "scam_type": enum(ScamType),
            "confidence": enum(Confidence),
        },
        "required": ["level", "categories", "scam_type", "confidence"],
        "propertyOrdering": ["level", "categories", "scam_type", "confidence"],
    }


def parse_output(raw: str) -> DeepCheckResult | None:
    """Strictly parse model JSON. Free text, wrong types or unknown keys -> None."""
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            return None
        return DeepCheckResult.model_validate(data)
    except (ValueError, TypeError, ValidationError):
        return None
