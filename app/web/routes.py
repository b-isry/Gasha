"""REST routes. Request bodies are never logged."""

import base64
import binascii
import logging
import uuid
from typing import Annotated, Literal

import httpx
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, model_validator

from app import link_tools, relay, research, services, vault
from app.ai import provider
from app.ai.merge import merge
from app.classifier import classify_message, post_risk
from app.config import settings
from app.db import session, wipe_user
from app.pdf_export import evidence_pdf, policy_brief_pdf
from app.security import (
    RateLimiter,
    make_session_token,
    read_session_token,
    sha256_hex,
    validate_init_data,
)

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


link_limiter = RateLimiter(settings.link_rate_limit, 60)


class LinkRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)  # a link, or an SMS / message with links


@router.post("/analyze/link")
async def analyze_link(body: LinkRequest, request: Request):
    """Link verdict + number format. Echoes no link, number or text back."""
    if not link_limiter.allow("link:" + (request.client.host if request.client else "?")):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a moment.")
    result = await link_tools.check_links(body.text)
    return {
        "badge": result["badge"],
        "reasons": result["reasons"],
        "links": [{"badge": x["badge"], "reasons": x["reasons"]} for x in result["links"]],
        "numbers": link_tools.check_numbers(body.text),
    }


deep_limiter = RateLimiter(settings.deep_rate_limit, 60)


class DeepRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    # Her explicit yes for this one use: a redacted copy goes to Google's Gemini API.
    consent: bool = False


@router.post("/analyze/deep")
async def analyze_deep(body: DeepRequest, request: Request):
    """Rule-based result, raised (never lowered) by an optional consented deep check."""
    if not deep_limiter.allow("deep:" + (request.client.host if request.client else "?")):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a moment.")
    if body.consent is not True:
        raise HTTPException(status_code=400, detail="consent required")
    rule = classify_message(body.text)
    if provider.ai_enabled():
        result = merge(rule, await provider.deep_check(body.text, consent=True))
    else:
        result = {**rule, "deep": "off", "deep_raised": False}
    if link_tools.extract_urls(body.text):
        link = await link_tools.check_links(body.text)
        result["link"] = {"badge": link["badge"], "reasons": link["reasons"]}
    result["numbers"] = link_tools.check_numbers(body.text)
    return result


# --- Proof Box & wipe (Mini App / web: Telegram initData + PIN) -------------------

proof_limiter = RateLimiter(20, 60)


class PinBody(BaseModel):
    pin: str = Field(min_length=4, max_length=8)


class ProofBody(PinBody):
    # Either the text (bot/web: hashed here, never stored) or, from the Mini App, a
    # SHA-256 made on her phone plus codes. Free text from the Mini App is never stored.
    text: str | None = Field(default=None, min_length=1, max_length=4000)
    evidence_hash: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    category: Literal[vault.PROOF_CATEGORIES] = "other"
    source: Literal["text", "photo"] = "text"
    size: int = Field(default=0, ge=0, le=100_000_000)
    details: list[Literal[vault.PHOTO_DETAILS]] = Field(default_factory=list, max_length=5)

    @model_validator(mode="after")
    def _one_source(self):
        if (self.text is None) == (self.evidence_hash is None):
            raise ValueError("send either text or evidence_hash")
        return self

    def evidence(self) -> dict:
        if self.text is not None:
            return vault.evidence_from_text(self.text)
        return vault.evidence_from_codes(
            self.evidence_hash, self.category, self.source, self.size, list(self.details)
        )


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


NO_STORE = {"Cache-Control": "no-store"}


@router.post("/proof")
async def add_proof(body: ProofBody, request: Request, response: Response):
    tg_id = _telegram_user(request)
    evidence = body.evidence()
    with session() as conn:
        user, mode = _auth(conn, tg_id, body.pin)
        if mode == "real":  # decoy PIN: look normal, store nothing
            vault.add_proof(conn, user["id"], evidence)
    response.headers.update(NO_STORE)
    # The item is returned in both modes so the Mini App looks the same with a decoy PIN.
    item = {**evidence, "created_at": vault.now_iso()}
    return {"saved": True, "evidence_hash": evidence["evidence_hash"], "item": item}


@router.get("/proof")
async def list_proof(request: Request, response: Response):
    """Proof Box items (hash, category, code summary, date). Decoy PIN: an empty box."""
    tg_id = _telegram_user(request)
    with session() as conn:
        user, mode = _auth(conn, tg_id, request.headers.get("X-Gasha-Pin", ""))
        items = vault.list_proofs(conn, user["id"]) if mode == "real" else []
    response.headers.update(NO_STORE)
    return {"items": items}


@router.get("/proof/export.pdf")
async def export_proof(request: Request):
    tg_id = _telegram_user(request)
    with session() as conn:
        user, mode = _auth(conn, tg_id, request.headers.get("X-Gasha-Pin", ""))
        items = vault.list_proofs(conn, user["id"]) if mode == "real" else []
    try:
        pdf = evidence_pdf(items)
    except ImportError:
        raise HTTPException(status_code=503, detail="PDF engine not installed.") from None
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


# --- Researcher hub (verified researchers only; owner-only results) ------------------

login_limiter = RateLimiter(10, 300)


class LoginBody(BaseModel):
    researcher_id: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=8, max_length=128)


@router.post("/research/login")
async def research_login(body: LoginBody, request: Request):
    if not login_limiter.allow("login:" + (request.client.host if request.client else "?")):
        raise HTTPException(status_code=429, detail="Too many requests. Please try later.")
    with session() as conn:
        try:
            row = research.authenticate(conn, body.researcher_id.strip(), body.password)
        except research.AccountLocked as exc:
            raise HTTPException(
                status_code=423,
                detail="Locked. Try again later.",
                headers={"X-Locked-Until": exc.until},
            ) from None
    if row is None:
        raise HTTPException(status_code=401, detail="Wrong ID or password.")
    return {
        "token": make_session_token(row["id"], row["role"]),
        "researcher_id": row["id"],
        "organization": row["organization_label"],
    }


def current_researcher(request: Request):
    """Verified, active researcher from the Bearer token, else 401/403."""
    return _current_account(request, "researcher")


def _current_account(request: Request, role: str):
    auth = request.headers.get("Authorization", "")
    claims = read_session_token(auth[7:] if auth.startswith("Bearer ") else None)
    if not claims:
        raise HTTPException(status_code=401, detail="unauthorized")
    with session() as conn:
        row = research.get_responder(conn, claims["rid"])
    if row is None:
        raise HTTPException(status_code=401, detail="unauthorized")
    if row["role"] != role or not row["is_verified"]:
        raise HTTPException(status_code=403, detail="forbidden")
    return row


Option = Annotated[str, Field(min_length=1, max_length=80)]


class Question(BaseModel):
    text: str = Field(min_length=3, max_length=300)
    type: Literal["choice", "scale", "text"]
    options: list[Option] = Field(default_factory=list, max_length=8)

    @model_validator(mode="after")
    def _options(self):
        if self.type == "choice" and len(self.options) < 2:
            raise ValueError("choice questions need 2-8 options")
        if self.type != "choice":
            self.options = []
        return self


class SurveyBody(BaseModel):
    title: str = Field(min_length=5, max_length=120)
    purpose_summary: str = Field(min_length=20, max_length=1000)
    consent_text: str = Field(min_length=20, max_length=2000)
    estimated_minutes: int = Field(ge=1, le=30)
    ethics_ref: str | None = Field(default=None, max_length=120)
    questions: list[Question] = Field(min_length=1, max_length=15)


@router.post("/research/surveys", status_code=201)
async def create_survey(body: SurveyBody, request: Request):
    me = current_researcher(request)
    with session() as conn:
        survey_id = research.create_survey(conn, me["id"], body.model_dump())
    return {"id": survey_id, "status": "pending_review"}


@router.get("/research/surveys/mine")
async def my_surveys(request: Request):
    me = current_researcher(request)
    with session() as conn:
        return {"surveys": research.my_surveys(conn, me["id"])}


@router.get("/research/surveys/{survey_id}/responses")
async def survey_responses(survey_id: str, request: Request):
    me = current_researcher(request)
    with session() as conn:
        survey = research.get_survey(conn, survey_id)
        if survey is None:
            raise HTTPException(status_code=404, detail="not found")
        if survey["researcher_id"] != me["id"]:  # owner-only
            raise HTTPException(status_code=403, detail="forbidden")
        return research.results(conn, survey)


# --- Public policy / law brief -----------------------------------------------------------


@router.get("/policy/brief.pdf")
async def policy_brief():
    try:
        pdf = policy_brief_pdf()
    except ImportError:
        raise HTTPException(status_code=503, detail="PDF engine not installed.") from None
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'inline; filename="gasha-policy-brief.pdf"'},
    )


# --- Support-service dashboard: sign-up, sign-in, anonymous two-way cases ---------------

service_apply_limiter = RateLimiter(5, 3600)
service_action_limiter = RateLimiter(60, 300)
DOC_TYPES = {"application/pdf", "image/jpeg", "image/png"}
DOC_MAX_BYTES = 4 * 1024 * 1024
DOC_MAX_COUNT = 3


class ServiceDoc(BaseModel):
    filename: str = Field(min_length=1, max_length=120)
    mime: str = Field(max_length=40)
    data_b64: str = Field(min_length=4, max_length=DOC_MAX_BYTES * 4 // 3 + 8)


class ServiceApplyBody(BaseModel):
    org_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=5, max_length=254, pattern=EMAIL_PATTERN)
    documents: list[ServiceDoc] = Field(min_length=1, max_length=DOC_MAX_COUNT)
    website: str = Field(default="", max_length=200)  # honeypot


async def notify_admin_new_service(org_id: str) -> None:
    """Tell the private admin chat. No application details are sent."""
    if not (settings.bot_token and settings.admin_chat_id):
        return
    text = f"New service application {org_id[:8]}. Review: python scripts/review.py services"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            await client.post(
                f"https://api.telegram.org/bot{settings.bot_token}/sendMessage",
                json={"chat_id": settings.admin_chat_id, "text": text},
            )
    except httpx.HTTPError:
        log.warning("admin notification failed")


@router.post("/service/apply", status_code=201)
async def service_apply(body: ServiceApplyBody, request: Request, background: BackgroundTasks):
    ip = request.client.host if request.client else "?"
    if not service_apply_limiter.allow("service-apply:" + ip):
        raise HTTPException(status_code=429, detail="Too many requests. Please try later.")
    if body.website.strip():
        return {"ok": True}  # honeypot: look normal, store nothing
    docs = []
    for d in body.documents:
        if d.mime not in DOC_TYPES:
            raise HTTPException(status_code=422, detail="Documents must be PDF, JPG or PNG.")
        try:
            data = base64.b64decode(d.data_b64, validate=True)
        except (binascii.Error, ValueError):
            raise HTTPException(status_code=422, detail="A document could not be read.") from None
        if not data or len(data) > DOC_MAX_BYTES:
            raise HTTPException(status_code=422, detail="Each document must be 4 MB or less.")
        docs.append({"filename": d.filename, "mime": d.mime, "data": data})
    with session() as conn:
        try:
            org_id = services.apply(conn, body.org_name, body.email, docs)
        except services.ServiceError:
            return {"ok": True}  # never reveal whether an email is already registered
    background.add_task(notify_admin_new_service, org_id)
    return {"ok": True}


class ServiceLoginBody(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


@router.post("/service/login")
async def service_login(body: ServiceLoginBody, request: Request):
    if not login_limiter.allow("login:" + (request.client.host if request.client else "?")):
        raise HTTPException(status_code=429, detail="Too many requests. Please try later.")
    with session() as conn:
        try:
            row = services.authenticate(conn, body.email, body.password)
        except services.AccountLocked as exc:
            raise HTTPException(
                status_code=423,
                detail="Locked. Try again later.",
                headers={"X-Locked-Until": exc.until},
            ) from None
    if row is None:
        raise HTTPException(status_code=401, detail="Wrong email or password.")
    return {"token": make_session_token(row["id"], "service"), "organization": row["name"]}


def current_service(request: Request):
    """Approved service from the Bearer token, else 401."""
    auth = request.headers.get("Authorization", "")
    claims = read_session_token(auth[7:] if auth.startswith("Bearer ") else None)
    if not claims or claims.get("role") != "service":
        raise HTTPException(status_code=401, detail="unauthorized")
    with session() as conn:
        row = services.get_org(conn, claims["rid"])
    if row is None:
        raise HTTPException(status_code=401, detail="unauthorized")
    if not service_action_limiter.allow(f"service:{row['id']}"):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a moment.")
    return row


def _service_error(exc: services.ServiceError) -> HTTPException:
    if exc.status == 409:
        return HTTPException(status_code=409, detail="This case is closed.")
    return HTTPException(status_code=404, detail="Case not found.")


@router.get("/service/cases")
async def service_cases(request: Request, status: Literal["new", "open", "closed"] = "new"):
    me = current_service(request)
    with session() as conn:
        services.purge_expired(conn)
        return services.list_cases(conn, me["id"], status)


@router.get("/service/cases/{code}")
async def service_case(code: str, request: Request, view: bool = False):
    me = current_service(request)
    with session() as conn:
        try:
            return services.case_detail(conn, me["id"], code, log_view=view)
        except services.ServiceError as exc:
            raise _service_error(exc) from None


class ServiceReplyBody(BaseModel):
    text: str = Field(min_length=1, max_length=services.MESSAGE_MAX)


@router.post("/service/cases/{code}/reply")
async def service_reply(code: str, body: ServiceReplyBody, request: Request):
    me = current_service(request)
    text = body.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Write a message first.")
    with session() as conn:
        try:
            target = services.delivery_target(conn, me["id"], code)
        except services.ServiceError as exc:
            raise _service_error(exc) from None
    row = target["row"]
    delivered = row["is_demo"] or await relay.send_reply(
        target["chat_id"], target["language"], row["case_code"], text
    )
    with session() as conn:
        services.add_service_reply(conn, me["id"], row, text, bool(delivered))
    return {"delivered": bool(delivered)}


@router.post("/service/cases/{code}/offer-contact")
async def service_offer_contact(code: str, request: Request):
    me = current_service(request)
    with session() as conn:
        try:
            target = services.delivery_target(conn, me["id"], code)
        except services.ServiceError as exc:
            raise _service_error(exc) from None
    row = target["row"]
    delivered = row["is_demo"] or await relay.send_contact_offer(
        target["chat_id"], target["language"], row["case_code"]
    )
    with session() as conn:
        services.record_contact_offer(conn, me["id"], row, bool(delivered))
    return {"delivered": bool(delivered)}


@router.post("/service/cases/{code}/close")
async def service_close(code: str, request: Request):
    me = current_service(request)
    with session() as conn:
        try:
            target = services.delivery_target(conn, me["id"], code)
        except services.ServiceError as exc:
            raise _service_error(exc) from None
    row = target["row"]
    delivered = row["is_demo"] or await relay.send_closed(
        target["chat_id"], target["language"], row["case_code"]
    )
    with session() as conn:
        services.close_by_service(conn, me["id"], row, bool(delivered))
    return {"delivered": bool(delivered)}


# --- Meta OAuth callback (P2) ------------------------------------------------------------


def _page(message: str) -> HTMLResponse:
    html = (
        "<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' "
        "content='width=device-width'><title>Gasha</title></head><body>"
        f"<h1>Gasha</h1><p>{message}</p></body></html>"
    )
    return HTMLResponse(html, headers={"Cache-Control": "no-store"})


@router.get("/meta/callback", include_in_schema=False)
async def meta_callback(state: str = "", code: str = "", error: str = ""):
    from app.integrations import meta_oauth

    tg_id = meta_oauth.pop_state(state) if state else None
    if error or not code or not tg_id:
        return _page("Not connected. You can close this page and try /meta again in Telegram.")
    with session() as conn:
        user = vault.get_user(conn, tg_id)
        if not user:
            return _page("Not connected. Please open Gasha in Telegram first.")
        try:
            pages = await meta_oauth.exchange_code_for_pages(code)
        except (httpx.HTTPError, KeyError, ValueError):
            return _page("Facebook did not confirm the connection. Please try again.")
        meta_oauth.save_pages(conn, user["id"], pages)
    return _page(f"Connected {len(pages)} Page(s). Go back to Telegram and send /meta.")
