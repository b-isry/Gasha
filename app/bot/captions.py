"""M13 caption helper in the bot: /caption, and the safer version offered before /post and
Facebook posts. Drafts stay in RAM; nothing is posted until she taps a Confirm button."""

from telegram import Update
from telegram.ext import ContextTypes

from app.bot.i18n import BADGE_EMOJI, t
from app.caption import suggest
from app.classifier import post_risk


def review_text(lang: str, draft: str) -> tuple[str, str | None]:
    """Risk lines plus, when something was masked, the suggested version.

    Returns (message for her, suggestion or None).
    """
    risk = post_risk(draft)
    lines = [f"{BADGE_EMOJI[risk['badge']]} {t(lang, 'post_check_' + risk['badge'])}"]
    lines += [f"• {t(lang, 'post_r_' + r)}" for r in risk["reasons"]]
    sug = suggest(draft) if draft.strip() else {"text": draft, "changed": []}
    if not sug["changed"]:
        return "\n".join(lines), None
    masked = ", ".join(t(lang, "post_r_" + c) for c in sug["changed"])
    lines += ["", t(lang, "caption_suggest", what=masked), "", sug["text"]]
    return "\n".join(lines), sug["text"]


async def caption_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = context.user_data.get("lang", "en")
    context.user_data["await"] = "caption_draft"
    await update.effective_chat.send_message(t(lang, "caption_send"))


async def on_caption_draft(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = context.user_data.get("lang", "en")
    text, sug = review_text(lang, (update.message.text or "")[:5000])
    if sug is None:
        text += "\n\n" + t(lang, "caption_clean")
    else:
        text += "\n\n" + t(lang, "caption_copy")
    await update.message.reply_text(text)
