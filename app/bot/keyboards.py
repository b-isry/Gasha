"""Inline keyboards. Callback data: 'm:' menu, 'p:' proof, 'f:' friends, 'w:' wipe,
'l:<code>[:r]' language (':r' = then show the recipe screen), 'r:' recipe screen, 'v:' review queue,
'a:<invite_id>' friend accepts."""

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M
from telegram import KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

from app.bot.i18n import LANG_NAMES, t
from app.config import settings


def miniapp_url() -> str:
    """Public HTTPS URL of the Mini App, or '' when the server has no public URL."""
    base = settings.webhook_url.rstrip("/")
    return base + "/miniapp" if base.startswith("https://") else ""


def photo_keyboard(lang: str) -> ReplyKeyboardMarkup | None:
    """Reply-keyboard button: only Mini Apps opened this way can use sendData."""
    url = miniapp_url()
    if not url:
        return None
    button = KeyboardButton(t(lang, "btn_check_photo"), web_app=WebAppInfo(url=url))
    return ReplyKeyboardMarkup([[button]], resize_keyboard=True, is_persistent=True)


def main_menu(lang: str) -> M:
    proof_row = [B(t(lang, "btn_proof"), callback_data="m:proof")]
    url = miniapp_url()
    if url:  # Mini App Proof Box (initData + PIN); the in-chat Proof Box stays too
        proof_row.append(
            B(t(lang, "btn_proof_app"), web_app=WebAppInfo(url=url + "?view=proof#proof"))
        )
    return M(
        [
            [B(t(lang, "btn_report"), callback_data="h:start")],
            proof_row,
            [B(t(lang, "btn_friends"), callback_data="m:friends")],
            [B(t(lang, "btn_review"), callback_data="v:more")],
            [B(t(lang, "btn_boundary"), callback_data="m:boundary")],
            [B(t(lang, "btn_surveys"), callback_data="s:list")],
            [
                B(t(lang, "btn_help"), callback_data="m:help"),
                B(t(lang, "btn_lang"), callback_data="m:lang"),
            ],
            [
                B(t(lang, "btn_hide"), callback_data="m:hide"),
                B(t(lang, "btn_wipe"), callback_data="m:wipe"),
            ],
        ]
    )


def result_kb(lang: str, deep: bool = False) -> M:
    rows = [[B(t(lang, "btn_save"), callback_data="p:save")]]
    if deep:  # only when AI_MODE=hosted and a key is set
        rows.append([B(t(lang, "btn_deep"), callback_data="d:ask")])
    rows += [
        [
            B(t(lang, "btn_alert"), callback_data="f:alert"),
            B(t(lang, "btn_hide"), callback_data="m:hide"),
        ],
        [B(t(lang, "btn_menu"), callback_data="m:menu")],
    ]
    return M(rows)


def deep_consent(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_deep_yes"), callback_data="d:yes")],
            [B(t(lang, "btn_cancel"), callback_data="d:no")],
        ]
    )


def proof_create(lang: str) -> M:
    return M([[B(t(lang, "btn_create"), callback_data="p:create")]])


def proof_open(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_export"), callback_data="p:export")],
            [
                B(t(lang, "btn_lock"), callback_data="p:lock"),
                B(t(lang, "btn_hide"), callback_data="m:hide"),
            ],
        ]
    )


def friends(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_invite"), callback_data="f:invite")],
            [B(t(lang, "btn_alert"), callback_data="f:alert")],
        ]
    )


def wipe_confirm(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_wipe_yes"), callback_data="w:yes")],
            [B(t(lang, "btn_cancel"), callback_data="w:no")],
        ]
    )


def languages(then_recipe: bool = False) -> M:
    suffix = ":r" if then_recipe else ""
    return M([[B(name, callback_data=f"l:{code}{suffix}")] for code, name in LANG_NAMES.items()])


def recipe_view(lang: str, index: int) -> M:
    """Recipe front screen. No way into Gasha from here except her PIN."""
    return M(
        [
            [B(t(lang, "btn_recipe_next"), callback_data=f"r:next:{index}")],
            [B(t(lang, "btn_recipe_add"), callback_data="r:add")],
        ]
    )


def recipe_unlocked(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_recipe_write"), callback_data="r:write")],
            [B(t(lang, "btn_recipe_mine"), callback_data="r:mine")],
        ]
    )


def accept_invite(lang: str, invite_id: str) -> M:
    return M([[B(t(lang, "btn_accept"), callback_data=f"a:{invite_id}")]])


def post_confirm(lang: str, safer: bool = False, prefix: str = "c") -> M:
    """Nothing is posted until she taps one of the confirm buttons."""
    rows = []
    if safer:
        rows.append([B(t(lang, "btn_post_safer"), callback_data=f"{prefix}:safe")])
        rows.append([B(t(lang, "btn_post_as_is"), callback_data=f"{prefix}:post")])
    else:
        rows.append([B(t(lang, "btn_post_now"), callback_data=f"{prefix}:post")])
    rows.append([B(t(lang, "btn_cancel"), callback_data=f"{prefix}:cancel")])
    return M(rows)
