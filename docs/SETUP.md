# Setup — Gasha (ጋሻ)

1. Install Python 3.11+ and Node 20+. From the repo root: `pip install -r requirements.txt` (check `python -c "import reportlab"` works, or PDFs return 503).
2. `cp .env.example .env`. Never commit `.env` (it is in `.gitignore`).
3. Generate the Fernet key and put it in `GASHA_FERNET_KEY`:
   `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
4. Generate `GASHA_KEY_SALT` and `TELEGRAM_WEBHOOK_SECRET` (one run each):
   `python -c "import secrets; print(secrets.token_urlsafe(32))"`
5. Keep the Fernet key and salt stable. Changing them makes encrypted fields unreadable and existing users unfindable.
6. Create the bot with @BotFather and put its token in `TELEGRAM_BOT_TOKEN`.
7. Admin chat ID: make a private Telegram group for the admins, add the bot, and send any message there.
8. Open `https://api.telegram.org/bot<TOKEN>/getUpdates` (server stopped) and copy `chat.id` (a negative number for groups) into `GASHA_ADMIN_CHAT_ID`.
9. Nothing to load: the server reads the repo-root `.env` at startup. Real env vars override it, and empty values mean "use the default".
10. Build the frontend: `cd frontend && npm install && npm run build`. Vite reads `VITE_BOT_USERNAME` and `VITE_DONATE_URL` from the same `.env`.
11. Start the server: `uvicorn app.main:app --port 8000`. The schema is created automatically. Check `GET /health` returns 200.
12. Local demo: leave `GASHA_WEBHOOK_URL` empty and the bot uses polling.
13. Public demo: start an HTTPS tunnel, set `GASHA_WEBHOOK_URL` to its base URL, and restart. The webhook is set automatically with the secret.
14. In @BotFather, set the Mini App / menu button URL to `<GASHA_WEBHOOK_URL>/miniapp`.
15. Check the pages: `/` landing, `/miniapp`, `/hub`, `/research`, `/responder`.
16. Review researcher applications:
    - `python scripts/review.py list`, then `show <id>`
    - `approve <id>` creates a researcher login and prints a one-time password. Share it out-of-band, never by email.
17. Review surveys: `python scripts/review.py surveys`, `survey-show <id>`, then `survey-approve <id>` or `survey-reject <id>`.
18. Create a helper account (P2): `python scripts/review.py create-responder "<organization>"`.
19. Optional Meta (P2): set `META_APP_ID` and `META_APP_SECRET`, and add `<GASHA_WEBHOOK_URL>/api/v1/meta/callback` as a valid redirect in the Meta app. Only app-role test accounts work before app review.
20. Before the demo, run `pytest -q` and `ruff check .`. Use synthetic data only.
21. Reset the demo: stop the server and delete `gasha.db`, `gasha.db-wal` and `gasha.db-shm`.
