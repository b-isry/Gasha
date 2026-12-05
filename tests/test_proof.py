"""Proof storage, SHA-256, 423 lockout and /wipe cascade. All data is synthetic."""

import hashlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import vault
from app.db import session
from app.main import app
from app.security import sha256_hex
from app.web import routes
from tests.conftest import make_init_data

client = TestClient(app)
TG_ID = 900001
PIN = "4821"
SECRET_TEXT = "Synthetic demo: send 5000 birr on telebirr or I will post your photos"


@pytest.fixture(autouse=True)
def _reset_limits():
    routes.proof_limiter.reset()


def _headers(tg_id: int = TG_ID) -> dict:
    return {"X-Telegram-Init-Data": make_init_data(tg_id)}


def _new_user(pin: str = PIN, decoy: str | None = None) -> str:
    with session() as conn:
        user = vault.get_or_create_user(conn, TG_ID, "en")
        vault.set_pins(conn, user["id"], pin, decoy)
        return user["id"]


def _raw_bytes(db: Path) -> bytes:
    data = db.read_bytes()
    wal = Path(str(db) + "-wal")
    return data + (wal.read_bytes() if wal.exists() else b"")


# --- SHA-256 -------------------------------------------------------------------


def test_sha256_helper_matches_known_vector():
    assert sha256_hex("abc") == ("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    assert sha256_hex(b"abc") == sha256_hex("abc")


def test_screenshot_hashed_in_memory():
    data = b"\x89PNG synthetic screenshot bytes"
    ev = vault.evidence_from_bytes(data)
    assert ev["evidence_hash"] == hashlib.sha256(data).hexdigest()
    assert ev["category"] == "screenshot"


# --- proof storage -----------------------------------------------------------------


def test_proof_stores_hash_and_summary_never_text(db_path):
    user_id = _new_user()
    r = client.post("/api/v1/proof", json={"pin": PIN, "text": SECRET_TEXT}, headers=_headers())
    assert r.status_code == 200
    assert r.json()["evidence_hash"] == sha256_hex(SECRET_TEXT)

    with session() as conn:
        items = vault.list_proofs(conn, user_id)
    assert len(items) == 1
    item = items[0]
    assert item["evidence_hash"] == sha256_hex(SECRET_TEXT)
    assert item["threat_level"] == 3 and item["category"] == "blackmail"
    assert "telebirr_extortion" in item["redacted_summary"]
    assert "5000" not in item["redacted_summary"]
    assert b"post your photos" not in _raw_bytes(db_path)


def test_decoy_pin_stores_nothing(db_path):
    user_id = _new_user(decoy="1111")
    r = client.post("/api/v1/proof", json={"pin": "1111", "text": SECRET_TEXT}, headers=_headers())
    assert r.status_code == 200
    with session() as conn:
        assert vault.list_proofs(conn, user_id) == []


# --- 423 lockout ----------------------------------------------------------------------


def test_five_wrong_pins_lock_with_423(db_path):
    _new_user()
    body = {"pin": "0000", "text": "synthetic"}
    for _ in range(4):
        assert client.post("/api/v1/proof", json=body, headers=_headers()).status_code == 401
    assert client.post("/api/v1/proof", json=body, headers=_headers()).status_code == 423
    # Still locked even with the correct PIN.
    r = client.post("/api/v1/proof", json={"pin": PIN, "text": "x"}, headers=_headers())
    assert r.status_code == 423
    r = client.post("/api/v1/user/wipe", json={"pin": PIN}, headers=_headers())
    assert r.status_code == 423


# --- /wipe cascade ------------------------------------------------------------------------


def test_wipe_cascades_and_scrubs_file(db_path):
    user_id = _new_user()
    with session() as conn:
        vault.add_proof(conn, user_id, vault.evidence_from_text(SECRET_TEXT))
        vault.accept_invite(conn, vault.create_invite(conn, user_id, "ZEBRA-FRIEND-LABEL"), 777)
        conn.execute(
            "INSERT INTO case_shares (id, case_code, user_id, access_code_hash, expires_at, "
            "created_at) VALUES ('c1', 'CASE-1', ?, 'h', '2099-01-01', '2026-01-01')",
            (user_id,),
        )
        conn.execute(
            "INSERT INTO meta_connections (id, user_id, platform, encrypted_token, created_at) "
            "VALUES ('m1', ?, 'facebook', 'enc', '2026-01-01')",
            (user_id,),
        )
        conn.commit()

    r = client.post("/api/v1/user/wipe", json={"pin": PIN}, headers=_headers())
    assert r.status_code == 200

    with session() as conn:
        for table in ("users", "proof_items", "friends_circle", "case_shares", "meta_connections"):
            assert conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0, table
    # secure_delete + checkpoint + VACUUM: the friend label is gone from the raw files.
    assert b"ZEBRA-FRIEND-LABEL" not in _raw_bytes(db_path)
    wal = Path(str(db_path) + "-wal")
    assert not wal.exists() or wal.stat().st_size == 0
