"""Telegram bot handlers (private chats only).

Rules kept here: never log message text; never chat with an abuser (only one static
boundary string she may copy); screenshots are hashed in RAM and dropped; a user row
is created only when she opts into the Proof Box or Friends Circle.

Front door: the bot is locked by default (also after a restart) and shows only real Habesha
recipes. Gasha's real content appears only after she logs in: typing her PIN on the recipe
screen, or "Add new recipe" with the PIN twice (how a first PIN is set; only an Argon2id
hash of the first entry is held, in RAM). Setting a PIN is the Proof Box opt-in; viewing
recipes creates no account. "Back to recipes" locks it again.
"""

import io
import logging
import time

from telegram import InputFile, LinkPreviewOptions, ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    ApplicationHandlerStop,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    TypeHandler,
    filters,
)

from app import cases, link_tools, vault
from app.ai import provider
from app.ai.merge import merge
from app.ai.prompts import MAX_INPUT_CHARS
from app.ai.redact import redact
from app.bot import keyboards as kb
from app.bot import links, meta, recipes, shield, surveys
from app.bot.i18n import BADGE_EMOJI, CHOOSE_LANG_FIRST, LANGS, t
from app.classifier import classify_message
from app.db import session, wipe_user
from app.pdf_export import evidence_pdf
from app.security import RateLimiter, hash_secret, sha256_hex, verify_secret

log = logging.getLogger("gasha.bot")

UNLOCK_SECONDS = 300  # Proof Box auto-lock
DEEP_TTL = 300  # how long the "Deeper check" offer stays valid
bot_limiter = RateLimiter(30, 60)
PRIVATE = filters.ChatType.PRIVATE
NO_PREVIEW = LinkPreviewOptions(is_disabled=True)
# Typed-text states of the recipe flow; they must reach on_text even while disguised.
RECIPE_STATES = ("rpin1", "rpin2", "set_decoy", "recipe_text", "recipe_decoy")
# Callbacks allowed while locked: recipe screen, language picker, a friend accepting.
LOCKED_CALLBACKS = ("r:", "l:", "a:")


# --- helpers -------------------------------------------------------------------


def _uid(update: Update) -> int:
    return update.effective_user.id


def _lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    ud = context.user_data
    if "lang" not in ud:
        with session() as conn:
            user = vault.get_user(conn, _uid(update))
        code = user["language"] if user else (update.effective_user.language_code or "en")[:2]
        ud["lang"] = code if code in LANGS else "en"
        if user:
            ud["lang_chosen"] = True
    return ud["lang"]


def _lang_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """True once she picked a language here (RAM) or has a saved user row."""
    _lang(update, context)
    return bool(context.user_data.get("lang_chosen"))


def _has_pin(update: Update) -> bool:
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
    return bool(user and user["pin_hash"])


def _unlocked(context) -> bool:
    return context.user_data.get("unlocked_until", 0) > time.time()


async def _send(update: Update, text: str, markup=None):
    return await update.effective_chat.send_message(text, reply_markup=markup)


async def _delete(message) -> None:
    try:
        await message.delete()
    except Exception:  # noqa: BLE001 - deleting is best-effort
        pass


def format_result(lang: str, result: dict, boundary: bool) -> str:
    level, flags = result["level"], result["flags"]
    if level:
        header = t(lang, f"lvl_{result['label']}")
    else:
        header = t(lang, "lvl_caution" if flags else "lvl_none")
    lines = [f"{BADGE_EMOJI[result['badge']]} {header}", ""]
    if level:
        lines.append(t(lang, f"adv_{result['label']}"))
    lines += [t(lang, f"adv_{f}") for f in flags]
    if not level and not flags:
        lines.append(t(lang, "adv_none"))
    else:
        lines.append(t(lang, "dont_reply"))
    if boundary and (level or flags):
        lines += ["", t(lang, "boundary_hint"), t(lang, "boundary_text")]
    if level >= 3 or "telebirr_extortion" in flags:
        lines += ["", t(lang, "helplines")]
    return "\n".join(lines)


# --- gate: rate limit + disguise ---------------------------------------------------


async def gate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.effective_chat:
        raise ApplicationHandlerStop
    if update.effective_chat.type != "private":
        # Groups reach only the comment shield; channels only membership updates.
        if update.my_chat_member or update.effective_chat.type in ("group", "supergroup"):
            return
        raise ApplicationHandlerStop
    if not bot_limiter.allow(f"bot:{_uid(update)}"):
        if update.callback_query:
            await update.callback_query.answer()
        raise ApplicationHandlerStop
    # Locked unless she logged in during this session (a restart locks it again).
    if context.user_data.get("disguised", True):
        await _disguised(update, context)


async def _disguised(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Locked: only the recipe screen. Real PIN logs in; decoy PIN shows decoy notes.

    Recipe/language/invite buttons, /start and the typed steps of the recipe flow pass
    through; the recipe handlers enforce the PIN themselves.
    """
    ud, lang = context.user_data, _lang(update, context)
    if update.callback_query:
        if (update.callback_query.data or "").startswith(LOCKED_CALLBACKS):
            return
        await update.callback_query.answer()
        raise ApplicationHandlerStop
    msg = update.effective_message
    text = (msg.text or "").strip() if msg else ""
    if ud.get("await") in RECIPE_STATES and text and not text.startswith("/"):
        return
    if text.startswith("/start"):
        return  # start() shows the language picker / recipes, or a friend's invite
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        has_pin = bool(user and user["pin_hash"])
        if has_pin and vault.valid_pin(text):
            await _delete(msg)
            try:
                mode = vault.check_pin(conn, user["id"], text)
            except vault.PinLocked:
                mode = "wrong"  # do not reveal anything while hidden
            if mode == "real":
                await _reveal_menu(update, context)
            elif mode == "decoy":
                await _send(update, t(lang, "decoy_screen"))
            else:
                await _send(update, t(lang, "note_saved"))
            raise ApplicationHandlerStop
    if msg:
        await _send(update, t(lang, "note_saved"))
    raise ApplicationHandlerStop


def _lock(context) -> None:
    ud = context.user_data
    for key in (
        "pending",
        "unlocked_until",
        "await",
        "rpin_hash",
        "survey_run",
        "post_draft",
        "meta_draft",
        "deep",
    ):
        ud.pop(key, None)
    ud["disguised"] = True


async def hide(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """'Back to recipes': lock Gasha and show the recipe screen."""
    _lock(context)
    if update.callback_query:
        await update.callback_query.answer()
        await _delete(update.callback_query.message)
    await _show_recipe(update, context)
    if kb.miniapp_url():
        # Remove the "Check a photo" keyboard so the recipe screen looks ordinary.
        await _send(update, "🍲", ReplyKeyboardRemove())


# --- commands ------------------------------------------------------------------------


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(update, context)
    arg = context.args[0] if context.args else ""
    if arg.startswith("ally_"):
        invite_id = arg[5:]
        with session() as conn:
            pending = vault.invite_is_pending(conn, invite_id)
        if pending:
            await _send(update, t(lang, "invite_received"), kb.accept_invite(lang, invite_id))
        else:
            await _send(update, t(lang, "invite_invalid"))
        return
    _lock(context)  # /start always lands on the recipes, logged out
    if not _lang_chosen(update, context):
        await _send(update, CHOOSE_LANG_FIRST, kb.languages(then_recipe=True))
        return
    await _show_recipe(update, context)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send(update, t(_lang(update, context), "helplines"))


async def wipe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(update, context)
    await _send(update, t(lang, "wipe_confirm"), kb.wipe_confirm(lang))


async def lang_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send(update, t(_lang(update, context), "choose_lang"), kb.languages())


# --- analysis ------------------------------------------------------------------------


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ud, lang = context.user_data, _lang(update, context)
    text = update.message.text
    state = ud.pop("await", None)
    if state == "post_draft":
        await shield.on_post_draft(update, context)
        return
    if state == "survey_text":
        await surveys.on_text_answer(update, context)
        return
    if state == "meta_draft":
        await meta.on_draft(update, context)
        return
    if state:
        await _on_state(state, update, context, text)
        return
    if link_tools.is_bare_number(text):  # "who is this number?": format check only
        await update.message.reply_text(await links.link_section(lang, text))
        return
    await _analyze(update, context, text)


async def _analyze(update: Update, context, text: str, header: str = "") -> None:
    """Classifier (+ link/number check) reply. Text is hashed for the Proof Box, never kept."""
    ud, lang = context.user_data, _lang(update, context)
    result = classify_message(text)
    if result["badge"] == "red":
        ud["last_threat_at"] = time.time()  # pauses the optional-surveys menu
    ud["pending"] = vault.evidence_from_text(text)  # hash + codes only, no text
    link_text = ""
    if links.wants_check(update, text, result["flags"]):
        await update.effective_chat.send_action("typing")
        link_text = "\n\n" + await links.link_section(lang, text)
    deep = provider.ai_enabled()
    if deep:
        # Kept in RAM only, for the optional Deeper check: the redacted copy (never the
        # original text), the rule result and the link/number lines. Dropped on use,
        # expiry, Hide or /wipe.
        ud["deep"] = {
            "redacted": redact(text)[:MAX_INPUT_CHARS],
            "rule": result,
            "link_text": link_text,
            "header": header,
            "until": time.time() + DEEP_TTL,
        }
    reply = header + format_result(lang, result, ud.get("boundary", False)) + link_text
    await update.message.reply_text(
        reply, reply_markup=kb.result_kb(lang, deep=deep), link_preview_options=NO_PREVIEW
    )


async def _deep_ask(update: Update, context) -> None:
    lang = _lang(update, context)
    pending = context.user_data.get("deep")
    if not pending or pending["until"] < time.time():
        context.user_data.pop("deep", None)
        await _send(update, t(lang, "deep_expired"))
        return
    await _send(update, t(lang, "deep_consent"), kb.deep_consent(lang))


async def _deep_run(update: Update, context) -> None:
    """She said yes for this one message: send the redacted copy, merge, reply."""
    ud, lang = context.user_data, _lang(update, context)
    pending = ud.pop("deep", None)
    if not pending or pending["until"] < time.time():
        await _send(update, t(lang, "deep_expired"))
        return
    await update.effective_chat.send_action("typing")
    answer = await provider.deep_check(pending["redacted"], consent=True)
    result = merge(pending["rule"], answer)
    if result["badge"] == "red":
        ud["last_threat_at"] = time.time()
    if result["deep"] == "unavailable":
        note = t(lang, "deep_unavailable")
    else:
        note = t(lang, "deep_raised" if result["deep_raised"] else "deep_same")
    text = (
        pending["header"]
        + format_result(lang, result, ud.get("boundary", False))
        + pending["link_text"]
        + "\n\n"
        + note
    )
    await _send(update, text, kb.result_kb(lang))


async def on_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Screenshot text the Mini App read on her phone and she chose to send (sendData)."""
    lang = _lang(update, context)
    text = (update.message.web_app_data.data or "").strip()[:4096]
    if not text:
        return
    await _analyze(update, context, text, header=t(lang, "ocr_received") + "\n\n")


async def _photo_kb(update: Update, lang: str) -> None:
    """Show the reply-keyboard "Check a photo" button (needs a public HTTPS URL)."""
    markup = kb.photo_keyboard(lang)
    if markup:
        await _send(update, t(lang, "photo_kb_hint"), markup)


async def on_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(update, context)
    msg = update.message
    if context.user_data.get("await") == "post_draft":
        context.user_data.pop("await")
        await shield.on_post_draft(update, context)
        return
    media = msg.photo[-1] if msg.photo else msg.document
    tg_file = await media.get_file()
    data = bytes(await tg_file.download_as_bytearray())  # RAM only, never written
    context.user_data["pending"] = vault.evidence_from_bytes(data)
    del data
    await msg.reply_text(t(lang, "screenshot_hashed"), reply_markup=kb.result_kb(lang))


# --- recipe front screen & double-PIN unlock ------------------------------------------


async def _show_recipe(update: Update, context, index: int = 0) -> None:
    lang = _lang(update, context)
    index %= recipes.count()
    text = recipes.render(lang, index) + "\n\n" + t(lang, "recipe_add_prompt")
    await _send(update, text, kb.recipe_view(lang, index))


async def _ask_pin_twice(update: Update, context) -> None:
    ud, lang = context.user_data, _lang(update, context)
    ud.pop("rpin_hash", None)
    ud["await"] = "rpin1"
    await _send(update, t(lang, "rpin_first" if _has_pin(update) else "rpin_new"))


async def _reveal_menu(update: Update, context) -> None:
    ud, lang = context.user_data, _lang(update, context)
    ud["disguised"] = False
    ud["unlocked_until"] = time.time() + UNLOCK_SECONDS
    await _send(update, t(lang, "unlocked"), kb.recipe_unlocked(lang))
    await _send(update, t(lang, "menu"), kb.main_menu(lang))
    await _photo_kb(update, lang)


async def _pin_first(update: Update, context, text: str) -> None:
    ud, lang = context.user_data, _lang(update, context)
    await _delete(update.message)
    if not vault.valid_pin(text):
        ud["await"] = "rpin1"
        await _send(update, t(lang, "pin_invalid"))
        return
    # Keep only an Argon2id hash of the first entry, never the PIN itself.
    ud["rpin_hash"] = hash_secret(text)
    ud["await"] = "rpin2"
    await _send(update, t(lang, "rpin_confirm"))


async def _pin_second(update: Update, context, text: str) -> None:
    """Both entries must match. A matched pair counts as one attempt against the lockout;
    a mismatch is not checked against the stored hash, so it reveals nothing."""
    ud, lang = context.user_data, _lang(update, context)
    await _delete(update.message)
    first_hash = ud.pop("rpin_hash", None)
    if not first_hash or not verify_secret(first_hash, text):
        ud["await"] = "rpin1"
        await _send(update, t(lang, "rpin_mismatch"))
        return
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        if user and user["pin_hash"]:
            try:
                mode = vault.check_pin(conn, user["id"], text)
            except vault.PinLocked:
                await _send(update, t(lang, "locked"))
                return
        else:
            # First PIN: offer an optional decoy, then create the account (set_decoy).
            ud["new_pin_hash"] = first_hash
            ud["await"] = "set_decoy"
            await _send(update, t(lang, "set_decoy"))
            return
    if mode == "wrong":
        ud["await"] = "rpin1"
        await _send(update, t(lang, "pin_wrong") + " " + t(lang, "rpin_first"))
    elif mode == "decoy":
        # Decoy PIN: looks like the recipe flow, saves nothing, never shows the menu.
        ud["await"] = "recipe_decoy"
        await _send(update, t(lang, "recipe_send"))
    else:
        await _reveal_menu(update, context)


async def _save_recipe(update: Update, context, text: str) -> None:
    ud, lang = context.user_data, _lang(update, context)
    if not _unlocked(context) or ud.get("disguised"):
        await _ask_pin_twice(update, context)
        return
    if not text.strip():
        ud["await"] = "recipe_text"
        await _send(update, t(lang, "recipe_send"))
        return
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        vault.add_recipe(conn, user["id"], text)
    await _send(update, t(lang, "recipe_saved"), kb.recipe_unlocked(lang))


async def on_recipe_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud, lang, data = context.user_data, _lang(update, context), query.data or ""
    ud.pop("await", None)
    ud.pop("rpin_hash", None)
    open_box = _unlocked(context) and not ud.get("disguised")

    if data.startswith("r:next:"):
        try:
            index = int(data.split(":")[2]) + 1
        except ValueError:
            index = 0
        await _show_recipe(update, context, index)
    elif data == "r:add":
        await _ask_pin_twice(update, context)
    elif data == "r:write":
        if open_box:
            ud["await"] = "recipe_text"
            await _send(update, t(lang, "recipe_send"))
        else:
            await _ask_pin_twice(update, context)
    elif data == "r:mine":
        if open_box:
            with session() as conn:
                user = vault.get_user(conn, _uid(update))
                titles = vault.list_recipe_titles(conn, user["id"]) if user else []
            body = "\n".join(f"• {title}" for title in titles) or t(lang, "recipes_none")
            await _send(update, f"{t(lang, 'btn_recipe_mine')}\n\n{body}")
        else:
            await _ask_pin_twice(update, context)


# --- multi-step input --------------------------------------------------------------


async def _on_state(state: str, update: Update, context, text: str) -> None:
    ud, lang = context.user_data, _lang(update, context)
    if state == "rpin1":
        await _pin_first(update, context, text)
    elif state == "rpin2":
        await _pin_second(update, context, text)
    elif state == "recipe_text":
        await _save_recipe(update, context, text)
    elif state == "recipe_decoy":
        await _send(update, t(lang, "recipe_saved"))
    elif state == "set_pin":
        await _delete(update.message)
        if not vault.valid_pin(text):
            ud["await"] = "set_pin"
            await _send(update, t(lang, "pin_invalid"))
            return
        ud["new_pin_hash"] = hash_secret(text)
        ud["await"] = "set_decoy"
        await _send(update, t(lang, "set_decoy"))
    elif state == "set_decoy":
        await _delete(update.message)
        pin_hash = ud.get("new_pin_hash")
        if not pin_hash:
            await _ask_pin_twice(update, context)
            return
        decoy_hash = None
        if text.strip() != "0":
            if not vault.valid_pin(text):
                ud["await"] = "set_decoy"
                await _send(update, t(lang, "pin_invalid"))
                return
            if verify_secret(pin_hash, text):
                ud["await"] = "set_decoy"
                await _send(update, t(lang, "decoy_same"))
                return
            decoy_hash = hash_secret(text)
        ud.pop("new_pin_hash", None)
        with session() as conn:
            user = vault.get_or_create_user(conn, _uid(update), lang)
            vault.set_pin_hashes(conn, user["id"], pin_hash, decoy_hash)
        await _send(update, t(lang, "box_ready"))
        if ud.get("pending"):
            ud["unlocked_until"] = time.time() + UNLOCK_SECONDS
            await _save_pending(update, context)
        await _reveal_menu(update, context)
    elif state.startswith("enter_pin:"):
        await _delete(update.message)
        await _enter_pin(state.split(":", 1)[1], update, context, text)
    elif state == "share_contact":
        await _delete(update.message)
        with session() as conn:
            user = vault.get_user(conn, _uid(update))
            n = cases.share_contact(conn, user["id"], text) if user and _unlocked(context) else 0
        await _send(update, t(lang, "contact_shared", n=n))
    elif state == "friend_label":
        with session() as conn:
            user = vault.get_or_create_user(conn, _uid(update), lang)
            invite_id = vault.create_invite(conn, user["id"], text.strip() or "friend")
        if not invite_id:
            await _send(update, t(lang, "max_friends"))
            return
        link = f"https://t.me/{context.bot.username}?start=ally_{invite_id}"
        await _send(update, t(lang, "invite_link", link=link))


async def _enter_pin(purpose: str, update: Update, context, pin: str) -> None:
    ud, lang = context.user_data, _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        if not user:
            return
        try:
            mode = vault.check_pin(conn, user["id"], pin)
        except vault.PinLocked:
            await _send(update, t(lang, "locked"))
            return
    if mode == "wrong":
        ud["await"] = f"enter_pin:{purpose}"
        await _send(update, t(lang, "pin_wrong"))
        return
    if mode == "decoy":
        # Decoy PIN: show a harmless, empty-looking result and change nothing.
        if purpose == "wipe":
            await _send(update, t(lang, "wiped"))
        else:
            await _send(update, t(lang, "box_open", n=0))
        return
    ud["unlocked_until"] = time.time() + UNLOCK_SECONDS
    if purpose == "save":
        await _save_pending(update, context)
    elif purpose == "export":
        await _export(update, context)
        return
    elif purpose == "wipe":
        await _do_wipe(update, context)
        return
    await _show_box(update, context)


# --- Proof Box ------------------------------------------------------------------------


async def _show_box(update: Update, context) -> None:
    lang = _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        n = len(vault.list_proofs(conn, user["id"])) if user else 0
    await _send(update, t(lang, "box_open", n=n), kb.proof_open(lang))


async def _save_pending(update: Update, context) -> None:
    ud, lang = context.user_data, _lang(update, context)
    evidence = ud.pop("pending", None)
    if not evidence:
        await _send(update, t(lang, "nothing_pending"))
        return
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        vault.add_proof(conn, user["id"], evidence)
    await _send(update, t(lang, "saved", h=evidence["evidence_hash"][:16] + "…"))


async def _export(update: Update, context) -> None:
    lang = _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        items = vault.list_proofs(conn, user["id"])
    pdf = evidence_pdf(items)
    await update.effective_chat.send_document(
        InputFile(io.BytesIO(pdf), filename="record.pdf"),
        caption=t(lang, "export_caption", h=sha256_hex(pdf)),
    )


async def _require_pin(update: Update, context, purpose: str) -> None:
    """Run purpose now if unlocked, else ask for the PIN. Offer to create a box if none."""
    ud, lang = context.user_data, _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
    if not user or not user["pin_hash"]:
        await _send(update, t(lang, "proof_intro"), kb.proof_create(lang))
        return
    if _unlocked(context):
        await {"save": _save_pending, "export": _export, "open": _show_box}[purpose](
            update, context
        )
        return
    ud["await"] = f"enter_pin:{purpose}"
    await _send(update, t(lang, "enter_pin"))


# --- Friends Circle ---------------------------------------------------------------


async def _friends(update: Update, context) -> None:
    lang = _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        rows = vault.list_friends(conn, user["id"]) if user else []
    lines = [t(lang, "friends_intro")]
    lines += [f"• {r['friend_label']}: {t(lang, 'st_' + r['status'])}" for r in rows]
    await _send(update, "\n".join(lines), kb.friends(lang))


async def _alert_friends(update: Update, context) -> None:
    lang = _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        ids = vault.accepted_friend_ids(conn, user["id"]) if user else []
    sent = 0
    for friend_id in ids:
        try:
            await context.bot.send_message(int(friend_id), t(lang, "friend_alert"))
            sent += 1
        except Exception:  # noqa: BLE001 - friend may have blocked the bot
            log.warning("friend alert not delivered")
    await _send(update, t(lang, "alert_sent", n=sent) if sent else t(lang, "no_friends"))


# --- wipe ----------------------------------------------------------------------------


async def _do_wipe(update: Update, context) -> None:
    lang = _lang(update, context)
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        if user:
            wipe_user(conn, user["id"])
    context.user_data.clear()
    context.user_data["lang"] = lang
    context.user_data["lang_chosen"] = True
    await _send(update, t(lang, "wiped"), ReplyKeyboardRemove() if kb.miniapp_url() else None)
    await _show_recipe(update, context)  # logged out: back to the recipes


# --- callback router ------------------------------------------------------------------


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud, lang, data = context.user_data, _lang(update, context), query.data or ""
    ud.pop("await", None)

    if data == "m:menu":
        await _send(update, t(lang, "menu"), kb.main_menu(lang))
    elif data == "m:proof":
        await _require_pin(update, context, "open")
    elif data == "m:friends":
        await _friends(update, context)
    elif data == "m:boundary":
        ud["boundary"] = not ud.get("boundary", False)
        with session() as conn:
            user = vault.get_user(conn, _uid(update))
            if user:
                vault.set_boundary(conn, user["id"], ud["boundary"])
        await _send(update, t(lang, "boundary_on" if ud["boundary"] else "boundary_off"))
    elif data == "m:help":
        await _send(update, t(lang, "helplines"))
    elif data == "m:lang":
        await _send(update, t(lang, "choose_lang"), kb.languages())
    elif data == "m:hide":
        await hide(update, context)
    elif data == "d:ask":
        await _deep_ask(update, context)
    elif data == "d:yes":
        await _delete(query.message)
        await _deep_run(update, context)
    elif data == "d:no":
        ud.pop("deep", None)
        await _delete(query.message)
    elif data == "m:wipe":
        await _send(update, t(lang, "wipe_confirm"), kb.wipe_confirm(lang))
    elif data.startswith("l:") and data.split(":")[1] in LANGS:
        _, code, *then = data.split(":")
        ud["lang"] = lang = code
        ud["lang_chosen"] = True
        # Persist only if she already has a row; choosing a language never creates one.
        with session() as conn:
            user = vault.get_user(conn, _uid(update))
            if user:
                vault.set_language(conn, user["id"], lang)
        if then == ["r"] or ud.get("disguised", True):
            await _show_recipe(update, context)
        else:
            await _send(update, t(lang, "menu"), kb.main_menu(lang))
            await _photo_kb(update, lang)  # button label in the new language
    elif data == "p:create":
        ud["await"] = "set_pin"
        await _send(update, t(lang, "set_pin"))
    elif data == "p:save":
        if not ud.get("pending"):
            await _send(update, t(lang, "nothing_pending"))
        else:
            await _require_pin(update, context, "save")
    elif data == "p:export":
        await _require_pin(update, context, "export")
    elif data in ("p:share", "p:contact", "p:revoke"):
        await _share_action(update, context, data)
    elif data == "p:lock":
        ud.pop("unlocked_until", None)
        await _delete(query.message)
    elif data == "f:invite":
        ud["await"] = "friend_label"
        await _send(update, t(lang, "ask_label"))
    elif data == "f:alert":
        await _alert_friends(update, context)
    elif data == "w:yes":
        with session() as conn:
            user = vault.get_user(conn, _uid(update))
        if user and user["pin_hash"]:
            ud["await"] = "enter_pin:wipe"
            await _send(update, t(lang, "enter_pin"))
        else:
            await _do_wipe(update, context)
    elif data == "w:no":
        await _delete(query.message)
    elif data.startswith("a:"):
        with session() as conn:
            ok = vault.accept_invite(conn, data[2:], _uid(update))
        await _send(update, t(lang, "accepted" if ok else "invite_invalid"))


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Log the error type only; never the update (it may hold message text).
    log.error("bot error: %s", type(context.error).__name__)


def build_application(token: str) -> Application:
    app = Application.builder().token(token).build()
    app.add_handler(TypeHandler(Update, gate), group=-1)
    app.add_handler(CommandHandler("start", start, filters=PRIVATE))
    app.add_handler(CommandHandler("help", help_cmd, filters=PRIVATE))
    app.add_handler(CommandHandler("hide", hide, filters=PRIVATE))
    app.add_handler(CommandHandler("wipe", wipe_cmd, filters=PRIVATE))
    app.add_handler(CommandHandler("lang", lang_cmd, filters=PRIVATE))
    app.add_handler(CommandHandler("post", shield.post_cmd, filters=PRIVATE))
    app.add_handler(CommandHandler("summary", shield.summary_cmd, filters=PRIVATE))
    app.add_handler(ChatMemberHandler(shield.on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
    app.add_handler(CallbackQueryHandler(shield.on_post_callback, pattern=r"^c:"))
    app.add_handler(CallbackQueryHandler(surveys.on_callback, pattern=r"^s:"))
    app.add_handler(CommandHandler("meta", meta.meta_cmd, filters=PRIVATE))
    app.add_handler(CallbackQueryHandler(meta.on_callback, pattern=r"^g:"))
    app.add_handler(CallbackQueryHandler(on_recipe_callback, pattern=r"^r:"))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, on_text))
    app.add_handler(MessageHandler(PRIVATE & filters.StatusUpdate.WEB_APP_DATA, on_web_app_data))
    app.add_handler(MessageHandler(PRIVATE & (filters.PHOTO | filters.Document.IMAGE), on_image))
    groups = filters.ChatType.GROUPS & (filters.TEXT | filters.CAPTION) & ~filters.COMMAND
    app.add_handler(MessageHandler(groups, shield.on_group_message))
    app.add_error_handler(on_error)
    return app


async def _share_action(update: Update, context, data: str) -> None:
    """Case sharing needs an unlocked Proof Box."""
    ud, lang = context.user_data, _lang(update, context)
    if not _unlocked(context):
        await _require_pin(update, context, "open")
        return
    with session() as conn:
        user = vault.get_user(conn, _uid(update))
        if data == "p:share":
            share = cases.create_share(conn, user["id"])
            await _send(update, t(lang, "share_created", **share), kb.share_case(lang))
        elif data == "p:contact":
            ud["await"] = "share_contact"
            await _send(update, t(lang, "ask_contact"))
        else:
            n = cases.revoke_all(conn, user["id"])
            await _send(update, t(lang, "shares_revoked", n=n))
