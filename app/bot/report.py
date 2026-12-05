"""Bot side of support-service cases: report, two-way thread, contact choice, close.

Callback data ('h:' prefix; 'r:' belongs to the recipe screen):
  h:start                 start a report
  h:who:me | h:who:child  who it is about
  h:org:<org_id>          chosen service
  h:reply:<code>          write a message on a case
  h:close:<code>          ask to close; h:closeyes:<code> confirms
  h:cy:<code> | h:cn:<code>  share / don't share contact after the service offers
She stays anonymous: the service sees only the case code. Text-only thread.
"""

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M
from telegram import Update
from telegram.ext import ContextTypes

from app import services
from app.bot.i18n import t
from app.db import session
from app.relay import case_buttons


def _lang(context) -> str:
    return context.user_data.get("lang", "en")


async def _send(update: Update, text: str, markup=None) -> None:
    await update.effective_chat.send_message(text, reply_markup=markup)


def _markup(rows: list[list[tuple[str, str]]]) -> M:
    return M([[B(text, callback_data=data) for text, data in row] for row in rows])


async def _delete(message) -> None:
    try:
        await message.delete()
    except Exception:  # noqa: BLE001 - best-effort
        pass


async def start_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(context)
    context.user_data.pop("report", None)
    await _send(
        update,
        t(lang, "rep_intro", days=services.PURGE_DAYS),
        _markup(
            [
                [(t(lang, "btn_rep_me"), "h:who:me")],
                [(t(lang, "btn_rep_child"), "h:who:child")],
                [(t(lang, "btn_cancel"), "m:menu")],
            ]
        ),
    )


async def cases_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(context)
    with session() as conn:
        rows = services.her_open_cases(conn, update.effective_user.id)
    if not rows:
        await _send(update, t(lang, "cases_none"))
        return
    for r in rows:
        await _send(
            update,
            t(lang, "case_line", code=r["case_code"], org=r["org_name"]),
            _markup(case_buttons(lang, r["case_code"])),
        )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    ud, lang, data = context.user_data, _lang(context), query.data or ""
    ud.pop("await", None)
    uid = update.effective_user.id
    parts = data.split(":", 2)
    action = parts[1] if len(parts) > 1 else ""
    arg = parts[2] if len(parts) > 2 else ""

    if action == "start":
        await start_report(update, context)
    elif action == "who":
        ud["report"] = {"child": arg == "child"}
        with session() as conn:
            orgs = services.approved_orgs(conn)
        if not orgs:
            await _send(update, t(lang, "rep_no_orgs") + "\n\n" + t(lang, "helplines"))
            return
        rows = [[(o["name"][:60], f"h:org:{o['id']}")] for o in orgs]
        rows.append([(t(lang, "btn_cancel"), "m:menu")])
        await _send(update, t(lang, "rep_choose_org"), _markup(rows))
    elif action == "org":
        report = ud.get("report")
        with session() as conn:
            org = services.get_org(conn, arg)
        if report is None or org is None:
            await start_report(update, context)
            return
        report["org_id"] = org["id"]
        ud["await"] = "report_text"
        text = t(lang, "rep_write", org=org["name"])
        if ud.get("pending"):
            text += "\n\n" + t(lang, "rep_with_fingerprint")
        await _send(update, text)
    elif action in ("reply", "close", "closeyes", "cy", "cn"):
        with session() as conn:
            case = services.her_case(conn, uid, arg)
            if case is None:
                await _send(update, t(lang, "case_missing"))
                return
            if case["status"] == "closed":
                await _send(update, t(lang, "case_closed_already", code=case["case_code"]))
                return
            code = case["case_code"]
            if action == "reply":
                ud["await"] = f"case_msg:{code}"
                await _send(update, t(lang, "case_write", code=code))
            elif action == "close":
                await _send(
                    update,
                    t(lang, "case_close_confirm", code=code),
                    _markup(
                        [
                            [(t(lang, "btn_case_close_yes"), f"h:closeyes:{code}")],
                            [(t(lang, "btn_cancel"), "m:menu")],
                        ]
                    ),
                )
            elif action == "closeyes":
                services.close_by_her(conn, case)
                await _send(update, t(lang, "case_closed_by_you", code=code))
            elif action == "cy":
                ud["await"] = f"case_contact:{code}"
                await _send(update, t(lang, "contact_ask"))
            else:
                services.decline_contact(conn, case)
                await _send(update, t(lang, "contact_declined"))


async def on_state(state: str, update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Handle report/case text states. Return True if the state was ours."""
    ud, lang = context.user_data, _lang(context)
    text = update.message.text or ""
    uid = update.effective_user.id

    if state == "report_text":
        report = ud.pop("report", None)
        if not report or not report.get("org_id"):
            await start_report(update, context)
            return True
        if len(text.strip()) < 2:
            ud["report"], ud["await"] = report, "report_text"
            await _send(update, t(lang, "rep_too_short"))
            return True
        with session() as conn:
            try:
                case = services.create_case(
                    conn,
                    org_id=report["org_id"],
                    telegram_user_id=uid,
                    text=text,
                    about_child=report.get("child", False),
                    language=lang,
                    evidence=ud.pop("pending", None),
                )
            except services.ServiceError:
                await _send(update, t(lang, "rep_no_orgs"))
                return True
        await _send(
            update,
            t(lang, "rep_sent", code=case["case_code"]),
            _markup(case_buttons(lang, case["case_code"])),
        )
        return True

    if state.startswith("case_msg:") or state.startswith("case_contact:"):
        kind, code = state.split(":", 1)
        with session() as conn:
            case = services.her_case(conn, uid, code)
            if case is None or case["status"] == "closed":
                await _send(update, t(lang, "case_closed_already", code=code))
                return True
            if kind == "case_contact":
                await _delete(update.message)
                services.set_contact(conn, case, text)
                await _send(update, t(lang, "contact_sent", code=code))
            else:
                services.add_her_message(conn, case, text)
                await _send(update, t(lang, "case_msg_sent"), _markup(case_buttons(lang, code)))
        return True
    return False
