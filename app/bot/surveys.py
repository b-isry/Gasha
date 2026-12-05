"""Bot "Optional surveys" menu. Pull-only: shown only when she opens it; never pushed.

- One survey at a time with Start / Skip / Don't ask again.
- Paused for 30 minutes after a red-level check (no offers right after a threat report).
- Every question can be skipped; she can stop at any time and nothing is saved.
- Answers are stored with no user/Telegram ID (see app.research.submit_response).
Opt-outs and progress live in memory only.
"""

import time

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M
from telegram import Update
from telegram.ext import ContextTypes

from app import research
from app.bot.i18n import t
from app.db import session

PAUSE_AFTER_THREAT = 1800


def _lang(context) -> str:
    return context.user_data.get("lang", "en")


def _sets(ud: dict) -> tuple[set, set, set]:
    return (
        ud.setdefault("survey_optout", set()),
        ud.setdefault("survey_done", set()),
        ud.setdefault("survey_skipped", set()),
    )


async def _send(update: Update, text: str, markup=None) -> None:
    await update.effective_chat.send_message(text, reply_markup=markup)


async def show_next(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ud, lang = context.user_data, _lang(context)
    if ud.get("last_threat_at", 0) > time.time() - PAUSE_AFTER_THREAT:
        await _send(update, t(lang, "surveys_paused") + "\n\n" + t(lang, "helplines"))
        return
    optout, done, skipped = _sets(ud)
    with session() as conn:
        surveys = research.approved_surveys(conn)
    for s in surveys:
        if s["id"] not in optout | done | skipped:
            text = t(
                lang,
                "survey_offer",
                title=s["title"],
                org=s["organization_label"],
                purpose=s["purpose_summary"],
                minutes=s["estimated_minutes"],
                n=len(s["questions"]),
            )
            markup = M(
                [
                    [B(t(lang, "btn_s_start"), callback_data=f"s:start:{s['id']}")],
                    [
                        B(t(lang, "btn_s_skip"), callback_data=f"s:skip:{s['id']}"),
                        B(t(lang, "btn_s_never"), callback_data=f"s:never:{s['id']}"),
                    ],
                ]
            )
            await _send(update, f"{text}\n\n{s['consent_text']}", markup)
            return
    await _send(update, t(lang, "surveys_none"))


def _find(context, survey_id: str) -> dict | None:
    with session() as conn:
        return next((s for s in research.approved_surveys(conn) if s["id"] == survey_id), None)


async def _ask(update: Update, context) -> None:
    ud, lang = context.user_data, _lang(context)
    run = ud["survey_run"]
    q = run["questions"][run["idx"]]
    header = t(lang, "survey_q", i=run["idx"] + 1, n=len(run["questions"])) + "\n" + q["text"]
    rows = []
    if q["type"] == "choice":
        rows = [[B(opt, callback_data=f"s:a:{k}")] for k, opt in enumerate(q["options"])]
    elif q["type"] == "scale":
        rows = [[B(str(k), callback_data=f"s:a:{k}") for k in research.SCALE]]
    else:
        ud["await"] = "survey_text"
        header += "\n\n" + t(lang, "survey_type_answer")
    rows.append(
        [
            B(t(lang, "btn_s_skip_q"), callback_data="s:a:-"),
            B(t(lang, "btn_s_stop"), callback_data="s:stop"),
        ]
    )
    await _send(update, header, M(rows))


async def _advance(update: Update, context) -> None:
    ud, lang = context.user_data, _lang(context)
    run = ud["survey_run"]
    run["idx"] += 1
    if run["idx"] < len(run["questions"]):
        await _ask(update, context)
        return
    ud.pop("survey_run", None)
    with session() as conn:
        research.submit_response(conn, run["id"], run["answers"])
    _sets(ud)[1].add(run["id"])
    await _send(update, t(lang, "survey_thanks") + "\n\n" + t(lang, "helplines"))


async def on_text_answer(update: Update, context) -> None:
    run = context.user_data.get("survey_run")
    if not run:
        return
    text = (update.message.text or "").strip()
    if text:
        run["answers"][str(run["idx"])] = text[: research.TEXT_ANSWER_MAX]
    await _advance(update, context)


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud, lang = context.user_data, _lang(context)
    parts = (query.data or "").split(":")
    action = parts[1] if len(parts) > 1 else ""
    optout, _done, skipped = _sets(ud)

    if action == "list":
        await show_next(update, context)
    elif action == "skip":
        skipped.add(parts[2])
        await show_next(update, context)
    elif action == "never":
        optout.add(parts[2])
        await _send(update, t(lang, "survey_never_ok"))
        await show_next(update, context)
    elif action == "start":
        survey = _find(context, parts[2])
        if not survey:
            await _send(update, t(lang, "surveys_none"))
            return
        ud["survey_run"] = {
            "id": survey["id"],
            "questions": survey["questions"],
            "idx": 0,
            "answers": {},
        }
        await _ask(update, context)
    elif action == "a" and ud.get("survey_run"):
        ud.pop("await", None)
        if parts[2] != "-":
            ud["survey_run"]["answers"][str(ud["survey_run"]["idx"])] = int(parts[2])
        await _advance(update, context)
    elif action == "stop":
        ud.pop("survey_run", None)
        ud.pop("await", None)
        await _send(update, t(lang, "survey_stopped"))
