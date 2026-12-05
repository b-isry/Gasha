"""Channel posting and group comment shield.

- Channel: she adds the bot as admin of her channel; the bot links it (RAM only) and posts a
  draft only after she taps "Post now". Drafts get the caption risk check first.
- Groups (M13 triage): level >= 3 or a red flag is deleted; level 2 or yellow goes to her
  review queue (/review, RAM only, 24 h). The group sees one calm, static notice at most
  every 10 minutes; the person who added the bot gets one calm digest per burst (counts,
  categories and timing only, never the text), also in /summary. The bot never replies to
  the sender.
Nothing here logs message text. Links and counters live in memory only.
"""

import asyncio
import logging
import time

from telegram import ChatMember, Update
from telegram.ext import ContextTypes

from app import triage
from app.bot import captions, review
from app.bot import keyboards as kb
from app.bot.i18n import t

log = logging.getLogger("gasha.shield")

GROUP_NOTICE_EVERY = 600  # seconds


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
    stats = context.chat_data.setdefault("shield", {"total": 0, "last_notice": 0.0})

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
        if owner:
            triage.count(owner, "telegram_group", title, cat, "removed")
        now = time.time()
        if now - stats["last_notice"] > GROUP_NOTICE_EVERY:
            stats["last_notice"] = now
            await chat.send_message(t(lang, "shield_group_notice"))

    if owner and triage.note(owner, title, cat, "removed" if action == "remove" else "queued"):
        # First flagged comment of a new burst: one calm digest once it goes quiet.
        context.application.create_task(_digest_when_quiet(context, owner, title))


async def _digest_when_quiet(context, owner: int, place: str) -> None:
    while (wait := triage.burst_wait(owner, place)) is not None and wait > 0:
        await asyncio.sleep(wait + 1)
    data = triage.close_burst(owner, place)
    if data:
        lang = _user_lang(context, owner)
        await _dm(context, owner, review.digest_text(lang, place, data, len(triage.pending(owner))))


async def summary_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Private /summary: counts only, for her groups and Pages (never comment text)."""
    lang = context.user_data.get("lang", "en")
    uid = update.effective_user.id
    view = triage.overview(uid)
    places = {e["title"] for e in context.bot_data.get("shield_owner", {}).values()
              if e["owner"] == uid}
    places |= set(view["totals"]) | set(view["digests"])
    if not places:
        await update.effective_chat.send_message(t(lang, "shield_none"))
        return
    waiting = len(triage.pending(uid))
    blocks = []
    for place in sorted(places):
        tot = view["totals"].get(place, {})
        lines = [
            t(
                lang,
                "summary_place",
                title=place,
                removed=tot.get("removed", 0) + tot.get("hidden", 0),
                queued=tot.get("queued", 0),
                kept=tot.get("kept", 0),
            )
        ]
        if place in view["open"]:
            lines.append(review.digest_text(lang, place, view["open"][place], None, live=True))
        elif place in view["digests"]:
            lines.append(review.digest_text(lang, place, view["digests"][place], None))
        blocks.append("\n".join(lines))
    if waiting:
        blocks.append(t(lang, "review_waiting", n=waiting))
    await update.effective_chat.send_message("\n\n".join(blocks))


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
