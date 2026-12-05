"""Admin CLI to review researcher applications (manual verification; no self-registration).

    python scripts/review.py list [--all]
    python scripts/review.py show <id-prefix>
    python scripts/review.py approve <id-prefix> [--admin <responder_id>] [--yes]
    python scripts/review.py reject <id-prefix> [--admin <responder_id>]

Approving creates a verified `researcher` account with a one-time password that is shown
once here and must be shared out-of-band (phone or in person), never by email from Gasha.
"""

import argparse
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

    args = parser.parse_args()
    init_db()
    args.func(args)


if __name__ == "__main__":
    main()
