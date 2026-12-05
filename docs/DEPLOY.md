# Deploying Gasha on Render

Gasha runs as **one Docker web service**. The image builds the React app (landing site + Mini App) and FastAPI serves it next to the API and the Telegram webhook. The frontend must share the backend's origin: the CSP allows `connect-src 'self'` only, and the Mini App URL is `<service URL>/miniapp`. So do not deploy the frontend as a separate static site.

## Files
- `Dockerfile`: a Node 22 stage builds `frontend/dist`. A Python 3.12 stage runs `uvicorn` with one worker, as a non-root user, with proxy headers on so the rate limits see the real client IP.
- `render.yaml`: the Blueprint for the service, its health check (`/health`) and env vars.
- `.github/workflows/ci.yml`: ruff, pytest, the frontend build, then a Docker build with a smoke test. Render deploys only after these checks pass (`autoDeployTrigger: checksPass`).

## First deploy
1. In Render, choose **New → Blueprint** and pick this repo (branch `main`).
2. Fill in the `sync: false` values:
   - `GASHA_FERNET_KEY`: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. Never change it after data exists.
   - `TELEGRAM_BOT_TOKEN`: from @BotFather.
   - `TELEGRAM_WEBHOOK_SECRET`: `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Telegram accepts only letters, digits, `_` and `-`.
   - `VITE_BOT_USERNAME`: the bot username without `@`. It is used at build time, so redeploy after you change it.
   - Optional: `GASHA_ADMIN_CHAT_ID`, `VITE_DONATE_URL`, `AI_API_KEY` (and `AI_MODE=hosted`).
3. `GASHA_WEBHOOK_URL` can stay unset. The app falls back to Render's `RENDER_EXTERNAL_URL` (`https://<name>.onrender.com`) and registers the Telegram webhook on startup.
4. In @BotFather, set the Mini App / domain to the same `https://<name>.onrender.com` URL.

## Things to know
- **Data on the free plan is temporary.** The free plan has no disk, so the SQLite file resets on every deploy or restart. On a paid plan, uncomment the `disk:` block in `render.yaml`. `GASHA_DB_PATH` already points at `/var/data/gasha.db`.
- **Cold starts.** Free services sleep after about 15 minutes without traffic. A Telegram update wakes the service, and Telegram retries the update, so the first reply after a sleep can take up to a minute.
- **Keep one instance.** The bot, the comment review queue and the rate limiters live in process memory. Do not scale to more than one instance.
- **Phishing feed (optional):** `python scripts/update_feeds.py` fills `data/phishing_domains.txt`. Without that file, the link check uses the bundled demo list and its rules.
