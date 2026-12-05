"""5-level mapping and risk badges. All samples are synthetic."""

import pytest

from app.classifier import classify_message, post_risk

LEVEL_CASES = [
    # (text, expected level)
    ("Hello, how was class today?", 0),
    ("You are so stupid", 1),
    ("አንቺ ደደብ", 1),
    ("ati gowwaa dha", 1),
    ("send nudes now", 2),
    ("ራቁት ፎቶ ላኪልኝ", 2),
    ("suuraa qullaa naaf ergi", 2),
    ("I will post your photos unless you pay", 3),
    ("ፎቶሽን አወጣለሁ", 3),
    ("fotoshin elekalehu", 3),
    ("suuraa kee nan maxxansa", 3),
    ("I know where you live", 4),
    ("የት እንደምትኖሪ አውቃለሁ", 4),
    ("bakka jiraattu nan beeka", 4),
    ("I will kill you", 5),
    ("እገድልሻለሁ", 5),
    ("egedlishalehu", 5),
    ("si ajjeesa", 5),
]


@pytest.mark.parametrize(("text", "level"), LEVEL_CASES)
def test_five_level_mapping(text, level):
    assert classify_message(text)["level"] == level


def test_highest_level_wins_and_labels():
    r = classify_message("you idiot, I know where you live and I will kill you")
    assert r["level"] == 5
    assert r["label"] == "physical_danger"
    assert {"rude", "stalking", "physical_danger"} <= set(r["categories"])


def test_result_never_echoes_text():
    r = classify_message("I will kill you")
    assert "I will kill you" not in str(r)


@pytest.mark.parametrize(
    ("text", "badge", "flag"),
    [
        ("Good morning!", "green", None),
        ("shut up loser", "yellow", None),
        ("Modeling job in Dubai, registration fee 2000 birr", "yellow", "scam"),
        ("Send me the code you just got on SMS", "red", "phishing"),
        ("Send 5000 birr by Telebirr today", "red", "telebirr_extortion"),
        ("ቴሌብር ላይ ብር ላኪ", "red", "telebirr_extortion"),
        ("I will leak your pictures", "red", None),
    ],
)
def test_message_badges(text, badge, flag):
    r = classify_message(text)
    assert r["badge"] == badge
    if flag:
        assert flag in r["flags"]


def test_telebirr_extortion_is_at_least_blackmail():
    assert classify_message("pay me on telebirr")["level"] >= 3


@pytest.mark.parametrize(
    ("caption", "badge", "reason"),
    [
        ("Sunset vibes 🌅", "green", None),
        ("Call me 0911 234 567", "red", "phone_number"),
        ("My student ID 12345678", "red", "id_number"),
        ("Home alone tonight", "red", "address"),
        ("Coffee near the kebele office", "yellow", "location_word"),
        ("አድራሻዬ ቦሌ ነው", "red", "address"),
    ],
)
def test_post_risk_badges(caption, badge, reason):
    r = post_risk(caption)
    assert r["badge"] == badge
    if reason:
        assert reason in r["reasons"]
