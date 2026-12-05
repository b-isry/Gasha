"""Bot side of Meta OAuth (P2): /meta to connect, post, hide abusive comments, disconnect.

Needs an existing account (Proof Box or Friends Circle); no user row is created here.
Posts are published only after she taps "Post now", after the caption risk check.
"""

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M
from telegram import Update
from telegram.ext import ContextTypes

from app import triage, vault
from app.bot import captions, review
from app.bot.i18n import t
from app.db import session
from app.integrations import meta_oauth


def _lang(context) -> str:
    return context.user_data.get("lang", "en")


def _pages(update: Update) -> tuple[dict | None, list[dict]]:
    with session() as conn:
        user = vault.get_user(conn, update.effective_user.id)
        return user, (meta_oauth.get_pages(conn, user["id"]) if user else [])


async def meta_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(context)
    chat = update.effective_chat
    if not meta_oauth.enabled():
        await chat.send_message(t(lang, "meta_off"))
        return
    user, pages = _pages(update)
    if not user:
        await chat.send_message(t(lang, "meta_need_account"))
        return
    if not pages:
        url = meta_oauth.start_auth(update.effective_user.id)
        await chat.send_message(
            t(lang, "meta_connect_intro"),
            reply_markup=M([[B(t(lang, "btn_meta_connect"), url=url)]]),
        )
        return
    rows = []
    for i, page in enumerate(pages[:5]):
        rows.append([B(t(lang, "btn_meta_post", name=page["name"]), callback_data=f"g:post:{i}")])
        rows.append([B(t(lang, "btn_meta_hide", name=page["name"]), callback_data=f"g:hide:{i}")])
    rows.append([B(t(lang, "btn_meta_off"), callback_data="g:off")])
    await chat.send_message(t(lang, "meta_connected", n=len(pages)), reply_markup=M(rows))


async def on_draft(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ud, lang = context.user_data, _lang(context)
    text = (update.message.text or "").strip()[:5000]
    reply, sug = captions.review_text(lang, text)
    ud["meta_draft"] = text
    ud["meta_safer"] = sug
    rows = []
    if sug is not None:
        rows.append([B(t(lang, "btn_post_safer"), callback_data="g:safe")])
        rows.append([B(t(lang, "btn_post_as_is"), callback_data="g:send")])
    else:
        rows.append([B(t(lang, "btn_post_now"), callback_data="g:send")])
    rows.append([B(t(lang, "btn_cancel"), callback_data="g:cancel")])
    await update.message.reply_text(reply, reply_markup=M(rows))


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud, lang = context.user_data, _lang(context)
    parts = (query.data or "").split(":")
    action = parts[1] if len(parts) > 1 else ""
    user, pages = _pages(update)
    if not user:
        return

    if action == "post" and int(parts[2]) < len(pages):
        ud["meta_page"] = int(parts[2])
        ud["await"] = "meta_draft"
        await query.message.reply_text(
            t(lang, "meta_send_text", name=pages[ud["meta_page"]]["name"])
        )
    elif action in ("send", "safe"):
        draft, idx = ud.pop("meta_draft", None), ud.pop("meta_page", None)
        safer = ud.pop("meta_safer", None)
        if action == "safe" and safer:
            draft = safer
        ok = bool(draft) and idx is not None and idx < len(pages)
        ok = ok and await meta_oauth.publish(pages[idx], draft)
        await query.edit_message_text(t(lang, "meta_posted" if ok else "post_failed"))
    elif action == "cancel":
        ud.pop("meta_draft", None)
        ud.pop("meta_safer", None)
        await query.edit_message_text(t(lang, "post_cancelled"))
    elif action == "hide" and int(parts[2]) < len(pages):
        page = pages[int(parts[2])]
        owner = update.effective_user.id
        res = await meta_oauth.triage_comments(page, owner)
        if not res["ok"]:
            await query.message.reply_text(t(lang, "meta_hide_failed", name=page["name"]))
            return
        text = t(lang, "meta_triaged", name=page["name"], **res)
        data = triage.digest_from_scan(owner, page["name"], res)
        if data:  # one calm summary per scan, timed by the comments' own timestamps
            waiting = len(triage.pending(owner))
            text += "\n\n" + review.digest_text(lang, page["name"], data, waiting)
        await query.message.reply_text(text)
    elif action == "off":
        with session() as conn:
            meta_oauth.disconnect(conn, user["id"])
        await query.message.reply_text(t(lang, "meta_disconnected"))
