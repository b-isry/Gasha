"""REST routes. Request bodies are never logged."""

from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.classifier import classify_message, post_risk
from app.config import settings
from app.security import RateLimiter

router = APIRouter(prefix="/api/v1")

analyze_limiter = RateLimiter(settings.analyze_rate_limit, settings.analyze_rate_window)


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    # "incoming": a message she received. "post": a caption she plans to post.
    kind: Literal["incoming", "post"] = "incoming"


def _client_key(request: Request) -> str:
    return "analyze:" + (request.client.host if request.client else "unknown")


@router.post("/analyze/message")
async def analyze_message(body: AnalyzeRequest, request: Request):
    if not analyze_limiter.allow(_client_key(request)):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a moment.")
    result = classify_message(body.text)
    if body.kind == "post":
        result["post_risk"] = post_risk(body.text)
    return result
