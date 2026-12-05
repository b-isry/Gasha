"""Admin CLI to review researcher applications (manual verification; no self-registration).

    python scripts/review.py list [--all]
    python scripts/review.py show <id-prefix>
    python scripts/review.py approve <id-prefix> [--admin <responder_id>] [--yes]
    python scripts/review.py reject <id-prefix> [--admin <responder_id>]
    python scripts/review.py create-responder "<organization label>"
    python scripts/review.py surveys [--all]
    python scripts/review.py survey-show <id-prefix>
    python scripts/review.py survey-approve <id-prefix> [--admin <responder_id>] [--yes]
    python scripts/review.py survey-reject <id-prefix> [--admin <responder_id>]

Approving creates a verified `researcher` account with a one-time password that is shown
once here and must be shared out-of-band (phone or in person), never by email from Gasha.
"""

import argparse
import json
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import init_db, session  # noqa: E402
from app.security import hash_secret  # noqa: E402
from app.vault import now_iso  # noqa: E402

CHECKLIST = [
    "Institution is real",
    "Email domain matches the institution",
    "Research purpose is clear and fits Gasha",
    "Ethics approval reference given where applicable",
]


def find(conn, prefix: str):
    rows = conn.execute(
        "SELECT * FROM researcher_applications WHERE id LIKE ?", (prefix + "%",)
    ).fetchall()
    if len(rows) != 1:
        sys.exit(f"{len(rows)} applications match '{prefix}'. Use a longer id prefix.")
    return rows[0]


def cmd_list(args) -> None:
    with session() as conn:
        sql = "SELECT id, status, institution, email, created_at FROM researcher_applications"
        if not args.all:
            sql += " WHERE status = 'new'"
        rows = conn.execute(sql + " ORDER BY created_at").fetchall()
    if not rows:
        print("No applications.")
    for r in rows:
        print(
            f"{r['id'][:8]}  {r['status']:<8}  {r['created_at'][:10]}  {r['institution']}  "
            f"<{r['email']}>"
        )


def cmd_show(args) -> None:
    with session() as conn:
        r = find(conn, args.id)
    for key in ("id", "status", "full_name", "institution", "email", "created_at", "message"):
        print(f"{key}: {r[key]}")


def cmd_approve(args) -> None:
    with session() as conn:
        app_row = find(conn, args.id)
        if app_row["status"] != "new":
            sys.exit(f"Application is already {app_row['status']}.")
        if not args.yes:
            print("Verification checklist:")
            for item in CHECKLIST:
                print(f"  [ ] {item}")
            if input("All checks passed? Type 'yes' to approve: ").strip().lower() != "yes":
                sys.exit("Not approved.")
        researcher_id = "r_" + secrets.token_hex(4)
        password = secrets.token_urlsafe(12)
        now = now_iso()
        conn.execute(
            "INSERT INTO responders (id, role, organization_label, password_hash, is_verified, "
            "created_at) VALUES (?, 'researcher', ?, ?, 1, ?)",
            (researcher_id, app_row["institution"], hash_secret(password), now),
        )
        conn.execute(
            "UPDATE researcher_applications SET status = 'approved', reviewed_by = ?, "
            "reviewed_at = ? WHERE id = ?",
            (args.admin, now, app_row["id"]),
        )
        conn.commit()
    print("Approved. Researcher account created.")
    print(f"  Login ID:           {researcher_id}")
    print(f"  One-time password:  {password}")
    print("Share these out-of-band (phone or in person). They are not shown again.")


def cmd_reject(args) -> None:
    with session() as conn:
        app_row = find(conn, args.id)
        if app_row["status"] != "new":
            sys.exit(f"Application is already {app_row['status']}.")
        conn.execute(
            "UPDATE researcher_applications SET status = 'rejected', reviewed_by = ?, "
            "reviewed_at = ? WHERE id = ?",
            (args.admin, now_iso(), app_row["id"]),
        )
        conn.commit()
    print("Rejected.")


SURVEY_CHECKLIST = [
    "No names, phone numbers, addresses, exact locations or Telegram handles requested",
    "No questions asking her to describe abuse in detail; no leading or blaming wording",
    "Consent text says who is asking, why, how long it takes and how answers are used",
    "Every question is skippable; free-text questions are few and short",
    "Helplines (7711, 991, EWLA) are shown on the final screen (the bot adds them)",
]


def find_survey(conn, prefix: str):
    rows = conn.execute(
        "SELECT * FROM research_surveys WHERE id LIKE ?", (prefix + "%",)
    ).fetchall()
    if len(rows) != 1:
        sys.exit(f"{len(rows)} surveys match '{prefix}'. Use a longer id prefix.")
    return rows[0]


def cmd_surveys(args) -> None:
    with session() as conn:
        sql = "SELECT id, status, researcher_id, title, created_at FROM research_surveys"
        if not args.all:
            sql += " WHERE status = 'pending_review'"
        rows = conn.execute(sql + " ORDER BY created_at").fetchall()
    if not rows:
        print("No surveys.")
    for r in rows:
        print(f"{r['id'][:8]}  {r['status']:<14}  {r['researcher_id']}  {r['title']}")


def cmd_survey_show(args) -> None:
    with session() as conn:
        r = find_survey(conn, args.id)
    for key in (
        "id",
        "status",
        "researcher_id",
        "title",
        "purpose_summary",
        "consent_text",
        "estimated_minutes",
        "ethics_ref",
    ):
        print(f"{key}: {r[key]}")
    for i, q in enumerate(json.loads(r["questions_json"]), 1):
        opts = f"  options: {', '.join(q['options'])}" if q.get("options") else ""
        print(f"Q{i} [{q['type']}] {q['text']}{opts}")


def _decide_survey(args, status: str) -> None:
    with session() as conn:
        r = find_survey(conn, args.id)
        if r["status"] != "pending_review":
            sys.exit(f"Survey is already {r['status']}.")
        if status == "approved" and not args.yes:
            print("Survey review checklist:")
            for item in SURVEY_CHECKLIST:
                print(f"  [ ] {item}")
            if input("All checks passed? Type 'yes' to approve: ").strip().lower() != "yes":
                sys.exit("Not approved.")
        conn.execute(
            "UPDATE research_surveys SET status = ?, reviewed_by = ?, reviewed_at = ? WHERE id = ?",
            (status, args.admin, now_iso(), r["id"]),
        )
        conn.commit()
    print(f"Survey {status}.")


def cmd_create_responder(args) -> None:
    """Responder accounts (e.g. a verified legal-aid partner) are created by an admin only."""
    responder_id = "h_" + secrets.token_hex(4)
    password = secrets.token_urlsafe(12)
    with session() as conn:
        conn.execute(
            "INSERT INTO responders (id, role, organization_label, password_hash, is_verified, "
            "created_at) VALUES (?, 'responder', ?, ?, 1, ?)",
            (responder_id, args.organization, hash_secret(password), now_iso()),
        )
        conn.commit()
    print("Responder account created.")
    print(f"  Login ID:           {responder_id}")
    print(f"  One-time password:  {password}")
    print("Share these out-of-band. They are not shown again.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Review researcher applications.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("--all", action="store_true", help="include reviewed applications")
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("show")
    p.add_argument("id")
    p.set_defaults(func=cmd_show)
    p = sub.add_parser("approve")
    p.add_argument("id")
    p.add_argument("--admin", default=None, help="your admin responder id (optional)")
    p.add_argument("--yes", action="store_true", help="skip the checklist prompt")
    p.set_defaults(func=cmd_approve)
    p = sub.add_parser("reject")
    p.add_argument("id")
    p.add_argument("--admin", default=None)
    p.set_defaults(func=cmd_reject)

    p = sub.add_parser("create-responder")
    p.add_argument("organization")
    p.set_defaults(func=cmd_create_responder)
    p = sub.add_parser("surveys")
    p.add_argument("--all", action="store_true")
    p.set_defaults(func=cmd_surveys)
    p = sub.add_parser("survey-show")
    p.add_argument("id")
    p.set_defaults(func=cmd_survey_show)
    p = sub.add_parser("survey-approve")
    p.add_argument("id")
    p.add_argument("--admin", default=None)
    p.add_argument("--yes", action="store_true")
    p.set_defaults(func=lambda a: _decide_survey(a, "approved"))
    p = sub.add_parser("survey-reject")
    p.add_argument("id")
    p.add_argument("--admin", default=None)
    p.add_argument("--yes", action="store_true")
    p.set_defaults(func=lambda a: _decide_survey(a, "rejected"))

    args = parser.parse_args()
    init_db()
    args.func(args)


if __name__ == "__main__":
    main()
