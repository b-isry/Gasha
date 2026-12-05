"""M13 review queue in her private chat: /review.

Each queued comment is shown once, hidden behind a Telegram spoiler, with one-tap Hide or
Keep. After a tap the message is edited so the comment text leaves the chat, and the
item (with its text) is dropped from RAM.

No reply path exists here by design: there is no button, template or AI call that drafts,
suggests or sends a reply to a commenter. Only Hide and Keep.
"""

import html

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from app import triage, vault
from app.bot.i18n import t
from app.db import session
from app.integrations import meta_oauth

PAGE_SIZE = 5
_LEVEL_CATS = {"rude", "sexual_harassment", "blackmail", "stalking", "physical_danger"}


def cat_name(lang: str, cat: str) -> str:
    if cat in _LEVEL_CATS:
        return t(lang, "lvl_" + cat)
    if cat in ("scam", "phishing", "telebirr_extortion"):
        return t(lang, "flag_" + cat)
    return t(lang, "lvl_caution")


def digest_text(
    lang: str, place: str, data: dict, waiting: int | None, live: bool = False
) -> str:
    """One calm, counts-only burst summary. Never comment text."""
    key = "digest_live" if live else "digest_head"
    lines = [t(lang, key, title=place, n=data["n"], minutes=data["minutes"])]
    lines.append(t(lang, "digest_actions", removed=data["removed"], queued=data["queued"]))
    lines += [
        f"• {cat_name(lang, c)}: {k}"
        for c, k in sorted(data["cats"].items(), key=lambda kv: -kv[1])
    ]
    if data["raid"]:
        lines.append(t(lang, "digest_raid", peak=data["peak"]))
    if waiting:
        lines.append(t(lang, "review_waiting", n=waiting))
    if not live:
        lines.append(t(lang, "digest_calm"))
    return "\n".join(lines)


def _lang(context) -> str:
    return context.user_data.get("lang", "en")


def _menu(lang: str, owner: int, more: bool) -> M:
    rows = []
    if more:
        rows.append([B(t(lang, "btn_review_more"), callback_data="r:more")])
    if triage.provider.ai_enabled():
        key = "btn_review_deep_off" if triage.deep_enabled(owner) else "btn_review_deep_on"
        rows.append([B(t(lang, key), callback_data="r:deep")])
    return M(rows)


async def review_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _show(update, context)


async def _show(update: Update, context) -> None:
    lang, owner = _lang(context), update.effective_user.id
    chat = update.effective_chat
    items = triage.pending(owner)
    fresh = [it for it in items if not it.shown]
    if not items:
        await chat.send_message(t(lang, "review_empty"), reply_markup=_menu(lang, owner, False))
        return
    for item in fresh[:PAGE_SIZE]:
        item.shown = True
        header = t(lang, "review_item", cat=cat_name(lang, item.category), place=item.place)
        await chat.send_message(
            f"🟡 {html.escape(header)}\n<tg-spoiler>{html.escape(item.text)}</tg-spoiler>",
            parse_mode=ParseMode.HTML,
            reply_markup=M(
                [
                    [
                        B(t(lang, "btn_review_hide"), callback_data=f"r:h:{item.id}"),
                        B(t(lang, "btn_review_keep"), callback_data=f"r:k:{item.id}"),
                    ]
                ]
            ),
        )
    left = len(fresh) - PAGE_SIZE
    shown_before = len(items) - len(fresh)
    note = t(lang, "review_head", n=len(items))
    if shown_before:
        note += "\n" + t(lang, "review_shown_before", n=shown_before)
    await chat.send_message(note, reply_markup=_menu(lang, owner, left > 0))


async def _hide(context, item: triage.Item) -> bool:
    if item.source == "telegram_group":
        try:
            await context.bot.delete_message(item.ref["chat_id"], item.ref["message_id"])
            return True
        except Exception:  # noqa: BLE001 - message gone or no delete right
            return False
    with session() as conn:
        user = vault.get_user(conn, item.owner)
        pages = meta_oauth.get_pages(conn, user["id"]) if user else []
    page = next((p for p in pages if p["id"] == item.ref["page_id"]), None)
    return bool(page) and await meta_oauth.hide_comment(page, item.ref["comment_id"])


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    lang, owner = _lang(context), update.effective_user.id
    parts = (query.data or "").split(":")
    action = parts[1] if len(parts) > 1 else ""

    if action == "more":
        await _show(update, context)
    elif action == "deep":
        triage.set_deep(owner, not triage.deep_enabled(owner))
        key = "review_deep_on" if triage.deep_enabled(owner) else "review_deep_off"
        await query.message.reply_text(t(lang, key))
    elif action in ("h", "k") and len(parts) == 3:
        item = triage.take(owner, parts[2])
        if item is None:
            await query.edit_message_text(t(lang, "review_gone"))
            return
        cat = cat_name(lang, item.category)
        if action == "k":
            triage.count(owner, item.source, item.place, item.category, "kept")
            await query.edit_message_text(t(lang, "review_kept", cat=cat))
        elif await _hide(context, item):
            triage.count(owner, item.source, item.place, item.category, "hidden")
            await query.edit_message_text(t(lang, "review_hidden", cat=cat))
        else:
            await query.edit_message_text(t(lang, "review_hide_failed", cat=cat))
