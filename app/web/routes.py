"""REST routes. Request bodies are never logged."""

from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app import vault
from app.classifier import classify_message, post_risk
from app.config import settings
from app.db import session, wipe_user
from app.pdf_export import evidence_pdf
from app.security import RateLimiter, sha256_hex, validate_init_data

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


# --- Proof Box & wipe (Mini App / web: Telegram initData + PIN) -------------------

proof_limiter = RateLimiter(20, 60)


class PinBody(BaseModel):
    pin: str = Field(min_length=4, max_length=8)


class ProofBody(PinBody):
    text: str = Field(min_length=1, max_length=4000)


def _telegram_user(request: Request) -> str:
    tg_id = validate_init_data(request.headers.get("X-Telegram-Init-Data"))
    if not tg_id:
        raise HTTPException(status_code=401, detail="unauthorized")
    if not proof_limiter.allow(f"proof:{tg_id}"):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a moment.")
    return tg_id


def _auth(conn, tg_id: str, pin: str):
    """Return (user, mode). 423 while locked, 401 on a wrong PIN or no Proof Box."""
    user = vault.get_user(conn, tg_id)
    if not user or not user["pin_hash"]:
        raise HTTPException(status_code=401, detail="unauthorized")
    try:
        mode = vault.check_pin(conn, user["id"], pin)
    except vault.PinLocked as exc:
        raise HTTPException(
            status_code=423,
            detail="Locked. Try again later.",
            headers={"X-Locked-Until": exc.until},
        ) from None
    if mode == "wrong":
        raise HTTPException(status_code=401, detail="unauthorized")
    return user, mode


@router.post("/proof")
async def add_proof(body: ProofBody, request: Request):
    tg_id = _telegram_user(request)
    evidence = vault.evidence_from_text(body.text)
    with session() as conn:
        user, mode = _auth(conn, tg_id, body.pin)
        if mode == "real":  # decoy PIN: look normal, store nothing
            vault.add_proof(conn, user["id"], evidence)
    return {"saved": True, "evidence_hash": evidence["evidence_hash"]}


@router.get("/proof/export.pdf")
async def export_proof(request: Request):
    tg_id = _telegram_user(request)
    with session() as conn:
        user, mode = _auth(conn, tg_id, request.headers.get("X-Gasha-Pin", ""))
        items = vault.list_proofs(conn, user["id"]) if mode == "real" else []
    pdf = evidence_pdf(items)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="record.pdf"',
            "X-PDF-SHA256": sha256_hex(pdf),
            "Cache-Control": "no-store",
        },
    )


@router.post("/user/wipe")
async def wipe(body: PinBody, request: Request):
    tg_id = _telegram_user(request)
    with session() as conn:
        user, mode = _auth(conn, tg_id, body.pin)
        if mode == "real":  # decoy PIN: report success, change nothing
            wipe_user(conn, user["id"])
    return {"wiped": True}
