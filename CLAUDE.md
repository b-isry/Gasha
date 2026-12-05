# Gasha (ጋሻ) — AI Shield for Women Online

## Project Summary
Gasha (ጋሻ, "shield" in Amharic) is a survivor-centred digital safety system for women facing online abuse in Ethiopia under **Track 03: Protecting Women Online** (BRUH-Enat Women's Tech Innovation Hackathon 2026). It combines:
- a **Telegram Bot** (Amharic, Afaan Oromo, English),
- a **React Telegram Mini App** for in-memory, on-device photo risk checks and EXIF stripping,
- optional **Meta OAuth** publishing and comment shielding,
- a **React Web Hub**: a **one-page landing site** (promotes the bot, has the "For researchers" application form), Anonymous-First Responder Portal, Verified-Researcher Survey Hub, Zero-Storage AI Helper, Policy/Law PDF, Donate.

## Tech Stack
- **Backend & Bot:** Python 3.11+, FastAPI, `python-telegram-bot` (v20+ async), Uvicorn
- **Frontend & Mini App:** React 18 + Vite (plain **JavaScript**, no TypeScript), CSS
- **Database:** SQLite (`schema.sql`, `PRAGMA foreign_keys = ON`, `PRAGMA secure_delete = ON`)
- **Security & PDF:** `argon2-cffi` (Argon2id), `cryptography` (Fernet), `hashlib` (SHA-256), `reportlab`
- **Hosting:** the Mini App and Telegram webhook need public **HTTPS** (tunnel or host).

## Exact Commands
- **Backend + Bot Run:** `uvicorn app.main:app --reload --port 8000`
- **Frontend Build:** `cd frontend && npm install && npm run build`
- **Backend Test:** `pytest -q`
- **Lint & Format Check:** `ruff check . && ruff format --check .`

## Non-Negotiable Coding & Safety Rules
1. Use plain **JavaScript** (never TypeScript) in `frontend/`.
2. Never store raw intimate/private photos on disk, in SQLite, or in WebView `localStorage`/`IndexedDB`; photo checks and EXIF stripping run strictly in browser RAM.
3. Never let AI generate conversational replies to an abuser; allow only a single static boundary notice when explicitly toggled on by the user.
4. Hash all user PINs and responder/researcher passwords with Argon2id; enforce failed-attempt lockouts and rate limits.
5. Detach `research_responses` completely from `users` (zero user/Telegram ID stored) and enforce owner-only access (`researcher_id == current_user.id`) when reading survey answers.
6. Use synthetic demo data only.
7. **Never log request bodies** (message text, survey answers, application text). Checks are **rule-based by default**. An optional deep check (`AI_MODE=hosted`) sends only a **redacted** copy of one message to a third-party AI service, and only after her consent for that single use; output is enum-only. Off or missing key means rule-based only, never an error.
8. **Surveys are pull-only.** Gasha never messages a user to push a survey. Surveys appear only inside the bot's "Optional surveys" menu, only after Gasha review, and each has Start / Skip / Don't ask again.
9. A user row is created only when she opts into the Proof Box or Friends Circle. Basic analysis needs no account.
10. Researchers cannot self-register. Accounts are created by a Gasha admin after manual verification of a landing-page application.
11. Survey results stay locked until a survey has at least `min_results_threshold` responses (default 5).

## Documentation Index
- Product scope, priorities & out-of-scope rules: `docs/PRD.md`
- Architecture, folder layout & data flows: `docs/ARCHITECTURE.md`
- Database schema: `schema.sql`
- REST & webhook API contract: `docs/API.md` (to be written; endpoint list is in `docs/ARCHITECTURE.md`)
- Security, Do No Harm & GBV ethics checklist: `docs/SECURITY_AND_ETHICS.md`
- Ordered build milestones: `docs/MILESTONES.md`
- 4-person build split & live demo script: `docs/DEMO_RUNBOOK.md` (to be written)
- Render deployment (Docker, Blueprint, CI): `docs/DEPLOY.md`
