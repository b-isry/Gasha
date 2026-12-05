"""Bot front door: language choice, recipe screen, double-PIN unlock, real menu.

Drives the real handlers (through the gate) with fake Telegram objects; no network.
All PINs and recipes are synthetic.
"""

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest
from telegram.ext import ApplicationHandlerStop

from app import vault
from app.bot import handlers, recipes
from app.bot.i18n import CHOOSE_LANG_FIRST, LANGS, t
from app.db import session

TG_ID = 900777
PIN = "4821"
DECOY = "1111"
MENU_ACTIONS = ["h:start", "m:proof", "m:friends", "v:more", "m:boundary", "s:list"]
MENU_ACTIONS += ["m:help", "m:lang", "m:hide", "m:wipe"]
MENU_KEYS = ["btn_report", "btn_proof", "btn_friends", "btn_review", "btn_boundary", "btn_surveys"]
MENU_KEYS += ["btn_help", "btn_lang", "btn_hide", "btn_wipe"]


@pytest.fixture(autouse=True)
def _reset_limits():
    handlers.bot_limiter.reset()


# --- fake Telegram ------------------------------------------------------------------


class FakeChat:
    type = "private"

    def __init__(self):
        self.sent: list[tuple[str, object]] = []

    async def send_message(self, text, reply_markup=None, **_kwargs):
        self.sent.append((text, reply_markup))
        return FakeMessage(self, text)


class FakeMessage:
    def __init__(self, chat, text=None):
        self.chat, self.text, self.deleted = chat, text, False
        self.photo = self.document = None

    async def delete(self):
        self.deleted = True

    async def reply_text(self, text, reply_markup=None, **_kwargs):
        return await self.chat.send_message(text, reply_markup)


class FakeQuery:
    def __init__(self, chat, data):
        self.data, self.message = data, FakeMessage(chat)

    async def answer(self):
        return None


class Her:
    """One synthetic user talking to the bot."""

    def __init__(self, tg_id: int = TG_ID, language_code: str = "en"):
        self.user = SimpleNamespace(id=tg_id, language_code=language_code)
        self.chat = FakeChat()
        self.user_data: dict = {}
        self.last_message: FakeMessage | None = None

    def _update(self, message=None, query=None):
        return SimpleNamespace(
            effective_user=self.user,
            effective_chat=self.chat,
            effective_message=message or (query.message if query else None),
            message=message,
            callback_query=query,
            my_chat_member=None,
        )

    def _run(self, update, handler, args=()):
        context = SimpleNamespace(user_data=self.user_data, args=list(args), bot=None)
        before = len(self.chat.sent)

        async def go():
            try:
                await handlers.gate(update, context)
            except ApplicationHandlerStop:
                return
            await handler(update, context)

        asyncio.run(go())
        return self.chat.sent[before:]

    def command(self, name: str, *args: str):
        msg = FakeMessage(self.chat, " ".join([f"/{name}", *args]))
        handler = {"start": handlers.start, "hide": handlers.hide}[name]
        return self._run(self._update(message=msg), handler, args)

    def say(self, text: str):
        self.last_message = FakeMessage(self.chat, text)
        return self._run(self._update(message=self.last_message), handlers.on_text)

    def tap(self, data: str):
        handler = handlers.on_recipe_callback if data.startswith("r:") else handlers.on_callback
        return self._run(self._update(query=FakeQuery(self.chat, data)), handler)


def buttons(markup) -> list[str]:
    return [b.callback_data for row in markup.inline_keyboard for b in row] if markup else []


def labels(markup) -> list[str]:
    return [b.text for row in markup.inline_keyboard for b in row] if markup else []


def user_row():
    with session() as conn:
        return vault.get_user(conn, TG_ID)


def make_user_with_pin(decoy: str | None = None) -> str:
    with session() as conn:
        user = vault.get_or_create_user(conn, TG_ID, "en")
        vault.set_pins(conn, user["id"], PIN, decoy)
        return user["id"]


def unlock(her: Her, pin: str = PIN):
    """Existing PIN: Add new recipe -> PIN twice."""
    her.tap("r:add")
    her.say(pin)
    return her.say(pin)


def signup(her: Her, decoy: str = "0"):
    """No PIN yet: Add new recipe -> PIN twice -> optional decoy ('0' skips)."""
    unlock(her)
    return her.say(decoy)


# --- (a) language selection ------------------------------------------------------------


def test_start_offers_three_languages_first(db_path):
    her = Her()
    sent = her.command("start")
    assert len(sent) == 1
    text, markup = sent[0]
    assert text == CHOOSE_LANG_FIRST
    assert buttons(markup) == ["l:en:r", "l:am:r", "l:om:r"]
    assert labels(markup) == ["English", "አማርኛ", "Afaan Oromoo"]
    assert user_row() is None  # no account just for opening the bot


@pytest.mark.parametrize("lang", LANGS)
def test_language_choice_localizes_everything_after(db_path, lang):
    her = Her()
    her.command("start")
    text, markup = her.tap(f"l:{lang}:r")[0]
    assert text == recipes.render(lang, 0) + "\n\n" + t(lang, "recipe_add_prompt")
    assert t(lang, "btn_recipe_add") in labels(markup)
    assert her.tap("r:add")[0][0] == t(lang, "rpin_new")
    # /start again skips the picker: the choice is remembered.
    assert her.command("start")[0][0].startswith("🍲")
    assert user_row() is None  # choosing a language never creates a row


def test_amharic_and_oromo_text_really_differ_from_english(db_path):
    en, am, om = (recipes.render(code, 0) for code in ("en", "am", "om"))
    assert len({en, am, om}) == 3
    assert "ሽሮ ወጥ" in am and "Ittoo Shiroo" in om
    for key in ("recipe_add_prompt", "btn_recipe_add", "rpin_confirm", "rpin_mismatch", "menu"):
        assert len({t("en", key), t("am", key), t("om", key)}) == 3, key


def test_language_button_in_menu_switches_and_persists(db_path):
    make_user_with_pin()
    her = Her()
    unlock(her)
    text, markup = her.tap("l:om")[0]
    assert text == t("om", "menu") and labels(markup)[0] == t("om", "btn_report")
    assert user_row()["language"] == "om"


# --- (b) recipe screen ---------------------------------------------------------------------


def test_recipe_is_real_and_cycles(db_path):
    her = Her()
    her.command("start")
    text, markup = her.tap("l:en:r")[0]
    assert "Shiro Wat" in text and "Ingredients:" in text and "Steps:" in text
    assert "injera" in text
    assert text.endswith("Do you want to add a new recipe?")
    assert buttons(markup) == ["r:next:0", "r:add"]  # no shortcut into Gasha

    names = []
    data = "r:next:0"
    for _ in range(recipes.count()):
        text, markup = her.tap(data)[0]
        names.append(text.splitlines()[0])
        data = buttons(markup)[0]
    assert names == ["🍲 Misir Wat (red lentil stew)", "🍲 Doro Wat (chicken stew)"] + [
        "🍲 Shiro Wat (chickpea stew)"
    ]


def test_every_recipe_has_all_three_languages():
    for entry in recipes.RECIPES:
        assert set(entry) == set(LANGS)
        for lang in LANGS:
            assert entry[lang]["name"] and entry[lang]["ingredients"] and entry[lang]["steps"]


def test_nothing_of_gasha_shows_before_login(db_path):
    her = Her()
    her.command("start")
    her.tap("l:en:r")
    assert her.tap("r:menu") == []  # old shortcut button does nothing
    for data in ("m:menu", "m:proof", "m:friends", "s:list", "p:create"):
        assert her.tap(data) == [], data
    # A forwarded message is not analysed while locked; it just looks like a note.
    assert her.say("synthetic: send money on telebirr now") == [(t("en", "note_saved"), None)]
    assert user_row() is None


def test_messages_analysed_after_login(db_path):
    her = Her()
    signup(her)
    text, _ = her.say("synthetic: send money on telebirr now")[0]
    assert t("en", "adv_telebirr_extortion") in text


def test_typed_pin_once_on_recipe_screen_logs_in(db_path):
    make_user_with_pin()
    her = Her()
    her.command("start")
    sent = her.say(PIN)
    assert her.last_message.deleted
    assert [text for text, _ in sent] == [t("en", "unlocked"), t("en", "menu")]
    assert buttons(sent[1][1]) == MENU_ACTIONS


def test_wrong_typed_pin_reveals_nothing(db_path):
    make_user_with_pin()
    her = Her()
    her.command("start")
    assert her.say("0000") == [(t("en", "note_saved"), None)]
    assert her.tap("m:proof") == []


def test_bot_restart_is_locked(db_path):
    make_user_with_pin()
    her = Her()
    her.say(PIN)
    assert her.tap("m:help")  # logged in
    her.user_data.clear()  # bot restarted: in-memory session gone
    assert her.tap("m:help") == []
    assert her.tap("m:proof") == []


def test_start_logs_out_to_recipes(db_path):
    make_user_with_pin()
    her = Her()
    her.say(PIN)
    text, _ = her.command("start")[0]
    assert text.startswith("🍲")
    assert her.tap("m:proof") == []


def test_friend_invite_works_while_locked(db_path):
    with session() as conn:
        owner = vault.get_or_create_user(conn, 111, "en")
        invite_id = vault.create_invite(conn, owner["id"], "sis")
    friend = Her(tg_id=222)
    text, markup = friend.command("start", f"ally_{invite_id}")[0]
    assert text == t("en", "invite_received")
    assert friend.tap(buttons(markup)[0]) == [(t("en", "accepted"), None)]


# --- (c) two PIN entries -------------------------------------------------------------------


def test_first_pin_set_after_two_matching_entries(db_path):
    her = Her()
    her.command("start")
    her.tap("l:am:r")
    assert her.tap("r:add")[0][0] == t("am", "rpin_new")
    assert her.say(PIN)[0][0] == t("am", "rpin_confirm")
    assert her.last_message.deleted
    assert "rpin_hash" in her.user_data and PIN not in str(her.user_data)
    assert user_row() is None  # nothing stored until the second entry matches

    assert her.say(PIN)[0][0] == t("am", "set_decoy")
    assert her.last_message.deleted
    assert "rpin_hash" not in her.user_data
    assert user_row() is None  # still nothing until she answers the decoy step

    sent = her.say("0")
    row = user_row()
    assert row is not None and row["language"] == "am"
    assert row["pin_hash"].startswith("$argon2id$") and row["decoy_pin_hash"] is None
    assert [text for text, _ in sent] == [t("am", k) for k in ("box_ready", "unlocked", "menu")]


def test_mismatch_asks_again_without_hints(db_path):
    her = Her()
    her.command("start")
    her.tap("l:en:r")
    her.tap("r:add")
    her.say(PIN)
    assert her.say("9999")[0][0] == t("en", "rpin_mismatch")
    assert user_row() is None
    assert her.user_data["await"] == "rpin1"
    her.say(PIN)
    assert her.say(PIN)[0][0] == t("en", "set_decoy")


def test_mismatch_with_existing_pin_does_not_count_as_attempt(db_path):
    make_user_with_pin()
    her = Her()
    her.tap("r:add")
    her.say("1234")
    assert her.say("5678")[0][0] == t("en", "rpin_mismatch")
    assert user_row()["failed_pin_attempts"] == 0


def test_invalid_pin_rejected(db_path):
    her = Her()
    her.tap("r:add")
    assert her.say("12a")[0][0] == t("en", "pin_invalid")
    assert her.user_data["await"] == "rpin1"


def test_existing_pin_wrong_pair_then_right_pair(db_path):
    make_user_with_pin()
    her = Her()
    assert her.tap("r:add")[0][0] == t("en", "rpin_first")
    her.say("0000")
    assert her.say("0000")[0][0].startswith(t("en", "pin_wrong"))
    assert user_row()["failed_pin_attempts"] == 1
    her.say(PIN)
    assert her.say(PIN)[0][0] == t("en", "unlocked")
    assert user_row()["failed_pin_attempts"] == 0


def test_five_wrong_pairs_lock_for_15_minutes(db_path):
    make_user_with_pin()
    her = Her()
    for _ in range(4):
        unlock(her, "0000")
    assert unlock(her, "0000")[0][0] == t("en", "locked")
    assert user_row()["pin_locked_until"]
    # Still locked with the correct PIN; the menu never appears.
    sent = unlock(her, PIN)
    assert sent[0][0] == t("en", "locked")
    assert not her.user_data.get("unlocked_until")


def test_decoy_set_at_signup_shows_decoy_notes(db_path):
    her = Her()
    signup(her, decoy=DECOY)
    assert user_row()["decoy_pin_hash"].startswith("$argon2id$")
    her.tap("m:hide")
    assert her.say(DECOY) == [(t("en", "decoy_screen"), None)]
    assert her.tap("m:proof") == []
    assert her.say(PIN)[1][0] == t("en", "menu")


def test_decoy_pin_never_reveals_menu(db_path):
    make_user_with_pin(decoy=DECOY)
    her = Her()
    sent = unlock(her, DECOY)
    assert sent == [(t("en", "recipe_send"), None)]
    assert her.say("Fake recipe")[0][0] == t("en", "recipe_saved")
    with session() as conn:
        assert conn.execute("SELECT COUNT(*) FROM recipes").fetchone()[0] == 0
    assert not her.user_data.get("unlocked_until")


# --- (d) real menu after verification ---------------------------------------------------


@pytest.mark.parametrize("lang", LANGS)
def test_verified_user_sees_localized_real_menu(db_path, lang):
    her = Her()
    her.command("start")
    her.tap(f"l:{lang}:r")
    sent = signup(her)
    assert sent[0][0] == t(lang, "box_ready")
    (unlocked_text, unlocked_kb), (menu_text, menu_kb) = sent[1:]
    assert unlocked_text == t(lang, "unlocked")
    assert buttons(unlocked_kb) == ["r:write", "r:mine"]
    assert menu_text == t(lang, "menu")
    assert buttons(menu_kb) == MENU_ACTIONS
    assert labels(menu_kb) == [t(lang, key) for key in MENU_KEYS]
    assert t(lang, "btn_hide").startswith("🍲")  # "Back to recipes"


@pytest.mark.parametrize("lang", LANGS)
def test_back_to_recipes_button_locks_and_shows_recipe(db_path, lang):
    her = Her()
    her.command("start")
    her.tap(f"l:{lang}:r")
    signup(her)
    text, markup = her.tap("m:hide")[0]
    assert text == recipes.render(lang, 0) + "\n\n" + t(lang, "recipe_add_prompt")
    assert her.tap("m:proof") == []
    assert her.say(PIN)[1][0] == t(lang, "menu")


def test_saved_recipe_is_encrypted_and_wiped(db_path):
    her = Her()
    signup(her)
    her.tap("r:write")
    assert her.say("ZEBRA-TIBS\nBeef, onion, rosemary")[0][0] == t("en", "recipe_saved")
    assert "ZEBRA-TIBS" in her.tap("r:mine")[0][0]
    db = Path(db_path)
    wal = Path(str(db) + "-wal")
    raw = db.read_bytes() + (wal.read_bytes() if wal.exists() else b"")
    assert b"ZEBRA-TIBS" not in raw  # Fernet-encrypted at rest

    her.tap("w:yes")  # wipe asks for the PIN when one is set
    sent = her.say(PIN)
    assert sent[0][0] == t("en", "wiped") and sent[1][0].startswith("🍲")
    with session() as conn:
        assert conn.execute("SELECT COUNT(*) FROM recipes").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_hide_shows_recipe_and_blocks_menu_until_pin_twice(db_path):
    her = Her()
    signup(her)
    text, markup = her.tap("m:hide")[0]
    assert text.startswith("🍲") and buttons(markup) == ["r:next:0", "r:add"]
    assert her.tap("m:proof") == []  # real menu buttons are swallowed while hidden
    assert her.tap("r:write")[0][0] == t("en", "rpin_first")  # unlock was cleared
    her.say(PIN)
    assert her.say(PIN)[1][0] == t("en", "menu")
    assert her.user_data["disguised"] is False
