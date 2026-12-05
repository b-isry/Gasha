"""REST routes. Request bodies are never logged."""

import logging
import uuid
from typing import Literal

import httpx
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app import vault
from app.classifier import classify_message, post_risk
from app.config import settings
from app.db import session, wipe_user
from app.pdf_export import evidence_pdf
from app.security import RateLimiter, sha256_hex, validate_init_data

log = logging.getLogger("gasha.web")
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


# --- Researcher application (public landing-page form) ---------------------------

apply_limiter = RateLimiter(5, 3600)
EMAIL_PATTERN = r"^[^@\s<>]+@[^@\s<>]+\.[A-Za-z]{2,}$"


class ApplyBody(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    institution: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=5, max_length=254, pattern=EMAIL_PATTERN)
    message: str = Field(min_length=20, max_length=2000)
    website: str = Field(default="", max_length=200)  # honeypot: humans leave it empty


async def notify_admin_new_application(app_id: str) -> None:
    """Tell the private admin chat an application arrived. No application text is sent."""
    if not (settings.bot_token and settings.admin_chat_id):
        return
    text = f"New researcher application {app_id[:8]}. Review: python scripts/review.py list"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            await client.post(
                f"https://api.telegram.org/bot{settings.bot_token}/sendMessage",
                json={"chat_id": settings.admin_chat_id, "text": text},
            )
    except httpx.HTTPError:
        log.warning("admin notification failed")


@router.post("/research/apply", status_code=201)
async def research_apply(body: ApplyBody, request: Request, background: BackgroundTasks):
    if not apply_limiter.allow("apply:" + (request.client.host if request.client else "?")):
        raise HTTPException(status_code=429, detail="Too many requests. Please try later.")
    if body.website.strip():
        return {"ok": True}  # bot filled the honeypot: look normal, store nothing
    app_id = uuid.uuid4().hex
    with session() as conn:
        conn.execute(
            "INSERT INTO researcher_applications (id, full_name, institution, email, message, "
            "created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                app_id,
                body.full_name.strip(),
                body.institution.strip(),
                body.email.strip().lower(),
                body.message.strip(),
                vault.now_iso(),
            ),
        )
        conn.commit()
    background.add_task(notify_admin_new_application, app_id)
    return {"ok": True}  # never echo the submitted text
