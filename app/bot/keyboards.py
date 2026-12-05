"""Inline keyboards. Callback data: 'm:' menu, 'p:' proof, 'f:' friends, 'w:' wipe,
'l:<code>[:r]' language (':r' = then show the recipe screen), 'r:' recipe screen,
'a:<invite_id>' friend accepts."""

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M

from app.bot.i18n import LANG_NAMES, t


def main_menu(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_proof"), callback_data="m:proof")],
            [B(t(lang, "btn_friends"), callback_data="m:friends")],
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


def result_kb(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_save"), callback_data="p:save")],
            [
                B(t(lang, "btn_alert"), callback_data="f:alert"),
                B(t(lang, "btn_hide"), callback_data="m:hide"),
            ],
            [B(t(lang, "btn_menu"), callback_data="m:menu")],
        ]
    )


def proof_create(lang: str) -> M:
    return M([[B(t(lang, "btn_create"), callback_data="p:create")]])


def proof_open(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_export"), callback_data="p:export")],
            [B(t(lang, "btn_share_case"), callback_data="p:share")],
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


def post_confirm(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_post_now"), callback_data="c:post")],
            [B(t(lang, "btn_cancel"), callback_data="c:cancel")],
        ]
    )


def share_case(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_share_contact"), callback_data="p:contact")],
            [B(t(lang, "btn_revoke_shares"), callback_data="p:revoke")],
        ]
    )
