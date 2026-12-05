"""FastAPI entry point. Logs only method, path and status; never request bodies."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import settings
from app.db import init_db
from app.security import verify_webhook_secret
from app.web.routes import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
# httpx logs full Bot API URLs, which contain the bot token.
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("gasha")

bot_app = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global bot_app
    init_db()
    if settings.bot_token:
        from app.bot.handlers import build_application

        bot_app = build_application(settings.bot_token)
        await bot_app.initialize()
        await bot_app.start()
        if settings.webhook_url and settings.webhook_secret:
            await bot_app.bot.set_webhook(
                url=settings.webhook_url.rstrip("/") + "/telegram/webhook",
                secret_token=settings.webhook_secret,
            )
            log.info("bot: webhook mode")
        else:
            await bot_app.bot.delete_webhook()
            await bot_app.updater.start_polling()
            log.info("bot: polling mode")
    yield
    if bot_app:
        if bot_app.updater and bot_app.updater.running:
            await bot_app.updater.stop()
        await bot_app.stop()
        await bot_app.shutdown()


app = FastAPI(title="Gasha", lifespan=lifespan)
app.include_router(router)


@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    if not verify_webhook_secret(request.headers.get("X-Telegram-Bot-Api-Secret-Token")):
        return JSONResponse(status_code=403, content={"detail": "forbidden"})
    if bot_app is None:
        return JSONResponse(status_code=503, content={"detail": "bot not running"})
    from telegram import Update

    await bot_app.process_update(Update.de_json(await request.json(), bot_app.bot))
    return {"ok": True}


@app.middleware("http")
async def status_only_logging(request: Request, call_next):
    response = await call_next(request)
    log.info("%s %s -> %s", request.method, request.url.path, response.status_code)
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError):
    # Default handler echoes the submitted input; return field locations only.
    fields = [".".join(str(p) for p in e.get("loc", ())) for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "invalid request", "fields": fields})


@app.get("/health")
async def health():
    return {"status": "ok"}
