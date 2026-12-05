"""Deliver dashboard actions to her Telegram chat through the Bot API.

Called by the web layer. Never logs message text or chat IDs; failures log the type only.
"""

import logging

import httpx

from app.bot.i18n import t
from app.config import settings

log = logging.getLogger("gasha.relay")


def _keyboard(rows: list[list[tuple[str, str]]]) -> dict:
    return {
        "inline_keyboard": [
            [{"text": text, "callback_data": data} for text, data in row] for row in rows
        ]
    }


async def _send(chat_id: str | None, text: str, rows=None) -> bool:
    if not (chat_id and settings.bot_token):
        return False
    payload = {"chat_id": chat_id, "text": text}
    if rows:
        payload["reply_markup"] = _keyboard(rows)
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(
                f"https://api.telegram.org/bot{settings.bot_token}/sendMessage", json=payload
            )
        return r.status_code == 200
    except httpx.HTTPError as exc:
        log.warning("relay failed: %s", type(exc).__name__)
        return False


def case_buttons(lang: str, code: str) -> list[list[tuple[str, str]]]:
    return [
        [
            (t(lang, "btn_case_reply"), f"h:reply:{code}"),
            (t(lang, "btn_case_close"), f"h:close:{code}"),
        ]
    ]


async def send_reply(chat_id: str | None, lang: str, code: str, text: str) -> bool:
    return await _send(
        chat_id, t(lang, "case_reply_in", code=code, text=text), case_buttons(lang, code)
    )


async def send_contact_offer(chat_id: str | None, lang: str, code: str) -> bool:
    rows = [
        [(t(lang, "btn_contact_yes"), f"h:cy:{code}")],
        [(t(lang, "btn_contact_no"), f"h:cn:{code}")],
    ]
    return await _send(chat_id, t(lang, "contact_offer", code=code), rows)


async def send_closed(chat_id: str | None, lang: str, code: str) -> bool:
    return await _send(
        chat_id, t(lang, "case_closed_by_service", code=code) + "\n\n" + t(lang, "helplines")
    )
