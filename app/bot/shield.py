"""Channel posting and group comment shield.

- Channel: she adds the bot as admin of her channel; the bot links it (RAM only) and posts a
  draft only after she taps "Post now". Drafts get the caption risk check first.
- Groups: abusive comments (level >= 2 or a red flag) are deleted. The group sees one calm,
  static notice at most every 10 minutes; the person who added the bot gets a private summary
  (categories and counts only, never the text). The bot never replies to the sender.
Nothing here logs message text. Links and counters live in memory only.
"""

import logging
import time

from telegram import ChatMember, Update
from telegram.ext import ContextTypes

from app.bot import keyboards as kb
from app.bot.i18n import BADGE_EMOJI, t
from app.classifier import classify_message, post_risk

log = logging.getLogger("gasha.shield")

GROUP_NOTICE_EVERY = 600  # seconds
OWNER_DM_EVERY = 300
_LEVEL_CATS = {"rude", "sexual_harassment", "blackmail", "stalking", "physical_danger"}


def _user_lang(context, user_id: int) -> str:
    return context.application.user_data.get(user_id, {}).get("lang", "en")


def should_remove(result: dict) -> bool:
    return result["level"] >= 2 or result["badge"] == "red"


def category_of(result: dict) -> str:
    return result["label"] if result["level"] else (result["flags"] or ["other"])[0]


# --- bot added to a channel or group ------------------------------------------------


async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    change = update.my_chat_member
    chat, adder = change.chat, change.from_user
    status = change.new_chat_member.status
    lang = _user_lang(context, adder.id)

    if chat.type == "channel":
        if status == ChatMember.ADMINISTRATOR:
            context.user_data["channel"] = {"id": chat.id, "title": chat.title or ""}
            await _dm(context, adder.id, t(lang, "channel_linked", title=chat.title or ""))
        elif context.user_data.get("channel", {}).get("id") == chat.id:
            context.user_data.pop("channel", None)
        return

    if chat.type in ("group", "supergroup"):
        owners = context.bot_data.setdefault("shield_owner", {})
        if status in (ChatMember.LEFT, ChatMember.BANNED):
            owners.pop(chat.id, None)
            return
        owners[chat.id] = {"owner": adder.id, "title": chat.title or ""}
        key = "shield_on" if status == ChatMember.ADMINISTRATOR else "shield_need_admin"
        await _dm(context, adder.id, t(lang, key, title=chat.title or ""))


async def _dm(context, user_id: int, text: str) -> None:
    try:
        await context.bot.send_message(user_id, text)
    except Exception:  # noqa: BLE001 - she may not have started the bot
        log.info("dm not delivered")


# --- group comment shield ------------------------------------------------------------


async def on_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    text = (msg.text or msg.caption or "") if msg else ""
    if not text:
        return
    result = classify_message(text)
    if not should_remove(result):
        return
    chat = update.effective_chat
    owner = context.bot_data.get("shield_owner", {}).get(chat.id, {}).get("owner")
    lang = _user_lang(context, owner) if owner else "en"
    try:
        await msg.delete()
    except Exception:  # noqa: BLE001 - missing "Delete messages" right
        if owner:
            await _dm(context, owner, t(lang, "shield_need_admin", title=chat.title or ""))
        return

    stats = context.chat_data.setdefault(
        "shield", {"total": 0, "pending": {}, "last_notice": 0.0, "last_dm": 0.0}
    )
    cat = category_of(result)
    stats["total"] += 1
    stats["pending"][cat] = stats["pending"].get(cat, 0) + 1
    now = time.time()

    if now - stats["last_notice"] > GROUP_NOTICE_EVERY:
        stats["last_notice"] = now
        await chat.send_message(t(lang, "shield_group_notice"))

    if owner and now - stats["last_dm"] > OWNER_DM_EVERY:
        stats["last_dm"] = now
        await _dm(context, owner, summary_text(lang, chat.title or "", stats["pending"]))
        stats["pending"] = {}


def summary_text(lang: str, title: str, counts: dict) -> str:
    n = sum(counts.values())
    parts = [
        f"{t(lang, 'lvl_' + c) if c in _LEVEL_CATS else t(lang, 'flag_' + c)}: {k}"
        for c, k in counts.items()
    ]
    return t(lang, "shield_summary", title=title, n=n) + "\n" + "\n".join(f"• {p}" for p in parts)


_LEVEL_CATS = {"rude", "sexual_harassment", "blackmail", "stalking", "physical_danger"}


async def summary_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Private /summary: totals for groups this user added the bot to."""
    lang = context.user_data.get("lang", "en")
    uid = update.effective_user.id
    lines = []
    for chat_id, entry in context.bot_data.get("shield_owner", {}).items():
        if entry["owner"] != uid:
            continue
        stats = context.application.chat_data.get(chat_id, {}).get("shield", {})
        lines.append(t(lang, "shield_total", title=entry["title"], n=stats.get("total", 0)))
    await update.effective_chat.send_message("\n".join(lines) or t(lang, "shield_none"))


# --- channel posting -------------------------------------------------------------------


async def post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ud = context.user_data
    lang = ud.get("lang", "en")
    channel = ud.get("channel")
    if not channel:
        await update.effective_chat.send_message(
            t(lang, "channel_howto", bot=context.bot.username or "")
        )
        return
    ud["await"] = "post_draft"
    await update.effective_chat.send_message(t(lang, "post_send", title=channel["title"]))


async def on_post_draft(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ud = context.user_data
    lang = ud.get("lang", "en")
    msg = update.effective_message
    if msg.document:
        ud["await"] = "post_draft"
        await msg.reply_text(t(lang, "post_as_photo"))
        return
    risk = post_risk(msg.text or msg.caption or "")
    ud["post_draft"] = {"chat_id": msg.chat_id, "message_id": msg.message_id}
    lines = [f"{BADGE_EMOJI[risk['badge']]} {t(lang, 'post_check_' + risk['badge'])}"]
    lines += [f"• {t(lang, 'post_r_' + r)}" for r in risk["reasons"]]
    await msg.reply_text("\n".join(lines), reply_markup=kb.post_confirm(lang))


async def on_post_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud = context.user_data
    lang = ud.get("lang", "en")
    draft, channel = ud.pop("post_draft", None), ud.get("channel")
    if query.data == "c:post" and draft and channel:
        try:
            await context.bot.copy_message(channel["id"], draft["chat_id"], draft["message_id"])
            await query.edit_message_text(t(lang, "post_done", title=channel["title"]))
        except Exception:  # noqa: BLE001 - bot lost admin rights
            await query.edit_message_text(t(lang, "post_failed"))
    else:
        await query.edit_message_text(t(lang, "post_cancelled"))
