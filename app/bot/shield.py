"""Channel posting and group comment shield.

- Channel: she adds the bot as admin of her channel; the bot links it (RAM only) and posts a
  draft only after she taps "Post now". Drafts get the caption risk check first.
- Groups (M13 triage): level >= 3 or a red flag is deleted; level 2 or yellow goes to her
  review queue (/review, RAM only, 24 h). The group sees one calm, static notice at most
  every 10 minutes; the person who added the bot gets a private summary (categories and
  counts only, never the text). The bot never replies to the sender.
Nothing here logs message text. Links and counters live in memory only.
"""

import logging
import time

from telegram import ChatMember, Update
from telegram.ext import ContextTypes

from app import triage
from app.bot import captions
from app.bot import keyboards as kb
from app.bot.i18n import t

log = logging.getLogger("gasha.shield")

GROUP_NOTICE_EVERY = 600  # seconds
OWNER_DM_EVERY = 300
_LEVEL_CATS = {"rude", "sexual_harassment", "blackmail", "stalking", "physical_danger"}


def _user_lang(context, user_id: int) -> str:
    return context.application.user_data.get(user_id, {}).get("lang", "en")


category_of = triage.category_of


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
    chat = update.effective_chat
    owner = context.bot_data.get("shield_owner", {}).get(chat.id, {}).get("owner")
    result = await triage.classify(owner, text)
    action = triage.decide(result)
    if action == "allow":
        return
    if action == "queue" and not owner:
        action = "remove"  # nobody to review it (owner unknown after a restart)
    lang = _user_lang(context, owner) if owner else "en"
    title, cat = chat.title or "", category_of(result)
    stats = context.chat_data.setdefault(
        "shield", {"total": 0, "pending": {}, "last_notice": 0.0, "last_dm": 0.0}
    )

    if action == "queue":
        ref = {"chat_id": chat.id, "message_id": msg.message_id}
        triage.enqueue(owner, "telegram_group", title, cat, text, ref)
        triage.count(owner, "telegram_group", title, cat, "queued")
    else:
        try:
            await msg.delete()
        except Exception:  # noqa: BLE001 - missing "Delete messages" right
            if owner:
                await _dm(context, owner, t(lang, "shield_need_admin", title=title))
            return
        stats["total"] += 1
        stats["pending"][cat] = stats["pending"].get(cat, 0) + 1
        if owner:
            triage.count(owner, "telegram_group", title, cat, "removed")
        now = time.time()
        if now - stats["last_notice"] > GROUP_NOTICE_EVERY:
            stats["last_notice"] = now
            await chat.send_message(t(lang, "shield_group_notice"))

    now = time.time()
    if owner and now - stats["last_dm"] > OWNER_DM_EVERY:
        stats["last_dm"] = now
        lines = [summary_text(lang, title, stats["pending"])] if stats["pending"] else []
        waiting = len(triage.pending(owner))
        if waiting:
            lines.append(t(lang, "review_waiting", n=waiting))
        if lines:
            await _dm(context, owner, "\n\n".join(lines))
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
    text, sug = captions.review_text(lang, msg.text or msg.caption or "")
    ud["post_draft"] = {
        "chat_id": msg.chat_id,
        "message_id": msg.message_id,
        "suggested": sug,
        "is_text": bool(msg.text),
    }
    await msg.reply_text(text, reply_markup=kb.post_confirm(lang, safer=sug is not None))


async def on_post_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud = context.user_data
    lang = ud.get("lang", "en")
    draft, channel = ud.pop("post_draft", None), ud.get("channel")
    if query.data in ("c:post", "c:safe") and draft and channel:
        sug = draft.get("suggested") if query.data == "c:safe" else None
        try:
            if sug and draft["is_text"]:
                await context.bot.send_message(channel["id"], sug)
            elif sug:
                await context.bot.copy_message(
                    channel["id"], draft["chat_id"], draft["message_id"], caption=sug
                )
            else:
                await context.bot.copy_message(
                    channel["id"], draft["chat_id"], draft["message_id"]
                )
            await query.edit_message_text(t(lang, "post_done", title=channel["title"]))
        except Exception:  # noqa: BLE001 - bot lost admin rights
            await query.edit_message_text(t(lang, "post_failed"))
    else:
        await query.edit_message_text(t(lang, "post_cancelled"))
