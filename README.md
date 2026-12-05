# Gasha (ጋሻ): A Shield for Women Online

Gasha ("shield" in Amharic) is a survivor-centred, privacy-first digital safety system for women in Ethiopia facing cyberstalking, harassment, sextortion, non-consensual content sharing, impersonation, scams and account takeovers. It works inside Telegram, with a Telegram Mini App for on-device photo checks and a React web hub.

Built for **Track 03: Protecting Women Online**, BRUH-Enat Women's Tech Innovation Hackathon 2026.

Languages: **Amharic** (Ge'ez and Latin script), **Afaan Oromo**, **English**.

**Team:** Bezawit Megersa · Bisrat Teshome · Kidist H/Michael · Gelila Dawit

**Live MVP:** https://gasha-fm4n.onrender.com/

> All demo data in this repository (applications, researchers, surveys, messages, numbers, domains) is fictional. Never use real survivor data or real credentials in demos.

---

## Why Gasha: what our survey found

We surveyed **54 people** (in English and Amharic, 1–4 December 2026):

| Finding | Result |
|---|---|
| Received insulting, sexual or threatening messages online | **54%** |
| Say Telegram is where it happens most | **48%** |
| Say someone kept following or messaging them or a woman they know | **46%** |
| Delete the chat or block right away, losing their proof | **67%** |
| Save screenshots as proof | **17%** |
| Ever report it to the app, a lawyer or the police | **2%** |
| Would use a free, private Telegram safety tool (yes or maybe) | **70%** |

So Gasha's first message and main button is **"Before you block, save the proof."**

## How Gasha meets Track 03

| Track 03 asks for | Gasha's answer |
|---|---|
| Solutions for cyberstalking, harassment, non-consensual content and blackmail | 5-level threat check, Stalking Shield, blackmail steps, StopNCII guidance, Photo Guard, scam link check |
| Privacy-first communication tools and safe spaces | Proof Box, disguise mode, `/wipe`, Friends Circle, helpline case dashboard where she never shares her name or number |
| AI moderation and threat detection for Ethiopian languages | Threat detection in Amharic (both scripts), Afaan Oromo and English; on-device photo and screenshot AI; group comment shield |
| Deliverable: a security, threat detection or privacy tool | All three, inside Telegram |

### The five principles

| Principle | How Gasha follows it |
|---|---|
| **Survivor-centred** | She decides every action. No account needed to check a message. Surveys are pull-only. |
| **Privacy and confidentiality** | Photos never leave her phone. Proof is PIN-locked. No message text in logs. `/wipe` really erases. |
| **Do no harm** | Neutral bot name, decoy PIN, Hide, no "GBV" words in notifications. The bot never talks to abusers. |
| **Responsible AI** | Every result shows why. AI suggests, she decides. Optional hosted AI is opt-in, redacted and can only raise a level. |
| **Accessibility and inclusion** | Three languages, plain words, big buttons, works on slow networks. USSD/SMS for basic phones is on the roadmap. |

---

## Table of contents

1. [Features](#features)
   - [Helpline case dashboard](#8-helpline-case-dashboard)
2. [Privacy and safety guarantees](#privacy-and-safety-guarantees)
3. [Tech stack](#tech-stack)
4. [Repository structure](#repository-structure)
5. [Setup](#setup)
6. [Configuration](#configuration)
7. [Running](#running)
8. [Admin workflows](#admin-workflows)
9. [API overview](#api-overview)
10. [Testing](#testing)
11. [Known limits](#known-limits)
12. [Sustainability](#sustainability)
13. [Documentation index](#documentation-index)

---

## Features

### 1. Telegram bot (no login needed for immediate safety)

- **Multilingual 5-level threat classifier (rule-based).** Classifies messages in Amharic (Ge'ez and Latin), Afaan Oromo and English into five levels: Rude, Sexual Harassment, Blackmail, Stalking, Physical Danger. Also flags Telebirr/mobile-money extortion, job and scholarship scams, and login-code phishing. Returns a green/yellow/red risk badge.
- **Every result shows why.** For example: "Level 3 · Blackmail. Why: 'pay' + 'photos'."
- **Message and screenshot checks.** Forward or paste a message to get a level, calm first steps and helpline paths. Screenshots are fingerprinted in memory only; the Mini App can read the text inside a screenshot on her phone so she can send it for a check.
<!-- Keep the next bullet only if the ai-merge branch (local ML model) is merged into main. -->
- **Local ML model (hybrid).** A small model trained on synthetic data runs next to the rules on our own server: 89% on 200 hand-written synthetic test messages it never saw, with no false alarms (see `docs/ACCURACY.md`).
- **Blackmail, sextortion and scam shields.** Calm guidance ("don't pay, don't delete"), a don't-reply helper, StopNCII.org fingerprint guidance, Telebirr extortion trail logging, fake job/modeling/scholarship warnings, and login-code phishing alerts.
- **Helpline paths.** 7711, 991 and EWLA, shown where relevant.
- **Link and number check.** Any message containing a link is checked for lookalike and punycode domains, brand impersonation (Telebirr, CBE, Ethio Telecom), redirect chains, domain age and a phishing feed. Numbers get a format and sender-type check, with a clear note that Gasha cannot verify who owns a number. Domains are shown defanged (`example[.]com`) and link previews are off.
- **Stalking Shield and Security Checkup Wizard.** Tracks repeat and multi-account harassment timelines, guides Telegram privacy settings and active-session checks, and warns to consult a helpline before removing suspected spyware.
- **Non-conversational boundary filter.** One fixed, vetted boundary notice she can copy. The bot never chats back and forth with an abuser.
- **Disguise mode: a recipe bot on the outside.** When anyone opens the bot, it looks and talks like an ordinary food recipe bot. Decoy PIN, no "GBV" wording in notifications, and quick Hide (which also removes the photo-check button). See [How the disguise works](#how-the-disguise-works).
- **`/wipe`.** Permanent erasure across all tables, followed by a WAL checkpoint and VACUUM. Requires the PIN if one is set.
- **Optional surveys menu.** Pull-only research surveys with Start / Skip / Don't ask again.

#### How the disguise works

1. **It opens as a recipe bot.** On `/start`, the bot shows food recipes and cooking tips. Anyone who checks her phone sees an ordinary cooking chat.
2. **"Prepare new food" is the secret door.** When she chooses "prepare new food", the bot asks for her **PIN**.
3. **The right PIN opens the safety menu:** check a message or screenshot, save proof, get help, Friends Circle and more.
4. **A wrong PIN or the decoy PIN shows more recipes.** Nothing reveals that a safety tool is hidden. After 5 wrong tries, the PIN is locked for 15 minutes.
5. **It locks itself again** after 5 minutes without use, or right away when she taps **Hide**, and goes back to the recipe screen.

The bot's real name is kept private and is not written in this repository. The PIN is what protects her, so the disguise stays safe even if someone knows how it works.

### 2. Safe Proof Box

- Argon2id PIN-locked vault with 5-minute auto-lock and a 15-minute lockout after 5 failed attempts.
- Stores only a SHA-256 fingerprint and a short redacted summary, never the original text or image.
- **Integrity-hashed PDF export.** The PDF states plainly that a hash proves integrity only if she keeps the original, and never claims the content is "verified".
- Trauma-informed psychosocial and peer recovery resources.
- Also available as a page inside the Mini App.

### 3. Friends Circle and Safe Bystander mode

- 2 to 3 trusted friends, each must accept an invite.
- Friends can review and report flagged messages, with explicit words blurred until tapped, and receive check-in alerts.
- Friends never see the Proof Box.

### 4. Telegram Mini App (on-device photo privacy)

- **Check Before Posting** with a green/yellow/red result.
- Reads hidden location, phone model and date from JPEG metadata.
- **Strips metadata in browser memory** by re-encoding through `<canvas>`, then re-checks the cleaned copy. Save or share the cleaned photo.
- **Caption check** on the device for phone numbers, ID numbers, addresses and location words.
- **On-device nudity check** (NSFWJS) and **on-device OCR** (Tesseract, Amharic and English) to read text inside screenshots. She can edit the text and choose to send it to the bot for analysis.
- **Proof Box page** using Telegram sign-in data, with in-memory state and auto-lock.
- Strict CSP (`connect-src 'self'`), no analytics, no localStorage or IndexedDB, no photo upload.
- Opened from a bot menu button or a reply-keyboard button, with Telegram theme and back-button support.

### 5. Optional AI deep check (Gemini)

- **Off by default.** Enabled only with `AI_MODE=hosted` and an API key.
- Requires explicit consent each time. A redacted copy (phones, IDs, handles removed) is sent to Google's Gemini API, and Gasha does not store it.
- Output must match a strict schema. The rule-based level is the floor: AI can raise a level, never lower it.
- All user-facing wording comes from reviewed i18n templates, never from model text.
- If the mode is off, the key is missing, or the call fails or is blocked, Gasha silently falls back to the rule-based result.
- Photos are never sent to any AI service.

### 6. Social publishing and comment shield

- **Telegram channel posting.** `/post` sends text or a photo to a channel the bot administers, only after a privacy check and a "Post now" confirmation.
- **Group comment shield.** In groups where the bot is admin, it deletes abusive comments (level 3 or above, or red flags), posts a calm notice at most every 10 minutes, and DMs the person who added it a counts-only summary. `/summary` shows totals.
- **Review queue.** Ambiguous comments (level 2 or yellow) are shown blurred with one-tap Hide or Keep. Comment text is held in memory only and never written to disk.
- **Facebook Page tools (Meta OAuth).** `/meta` connects a Page through the official consent flow (Gasha never sees passwords). Tokens are Fernet-encrypted and revocable. She can post text after a check and confirm, hide abusive comments, or disconnect, which deletes the tokens.
- **Caption privacy helper.** Her draft goes in and a redacted suggestion comes out. Nothing posts until she confirms.
- **Raid digest.** Calm summary of counts, categories and burst timing using heuristics, no AI needed.
- Gasha never drafts replies to commenters.

### 7. React web hub

- **Landing page.** What Gasha does, privacy promises, helplines, an "Open Gasha on Telegram" button and an en/am/om language switch.
- **"For researchers" application form.** Public, rate-limited, honeypot-protected, with length limits.
- **Verified-researcher survey hub.** Researchers sign in, submit surveys for review and see only their own results, locked until a survey has at least 5 responses.
- **Responder portal (anonymous-first).** From the Proof Box she can share a case with a helper using a case code and an access code (valid 7 days, revocable). The responder sees dates, categories, summaries and fingerprints, but no name or Telegram ID. Contact details are shared only if she types them in, and are encrypted at rest.
- **Zero-storage message helper.** Paste text for a rule-based check. Nothing is stored.
- **Policy and law brief (PDF).** Downloadable brief on online harassment and relevant Ethiopian law (references to be verified by a legal lead).
- **Donate section.** Links to `VITE_DONATE_URL` if configured. No payment fields.

### 8. Helpline case dashboard

A private dashboard for verified helpline and NGO staff, so trained people can help her without ever learning who she is.

- **She stays in Telegram.** She asks for help in the bot. Staff reply from the dashboard, and their messages reach her through the bot. She never sees the dashboard and never shares her name or phone number.
- **Automatic urgency level.** Each case gets an urgency level from the threat check, so the most serious cases come first.
- **"About a child" tagging** so cases involving a minor get the right follow-up.
- **Scam flags** carried over from the classifier and link check.
- **Encrypted threads, auto-deleted after the case is closed.**
- **Staff sign-up with manual document verification.** No one can join without a check by the Gasha team.
- **Full audit log** of every staff action.

**Demo access:** open the site and press **Ctrl+Shift+X** (on a phone, add `#/service` to the address). Demo sign-in details are shared privately with the judges, not in this public file. All demo cases are fictional.

### 9. Researcher application and survey flow

1. **Apply** on the landing page. The Gasha team is notified in a private admin Telegram chat (without the application text).
2. **Verify** manually (institution, email domain, ethics reference).
3. **Account** created by an admin with a one-time password shared outside the site. Researchers cannot self-register.
4. **Submit survey** (`pending_review`).
5. **Gasha review** against the ethics checklist in `docs/SECURITY_AND_ETHICS.md`.
6. **Offer (pull-only)** in the bot's "Optional surveys" menu. Gasha never pushes surveys, never offers one right after a threat report, and never while disguise mode is active.
7. **Answer** with no user or Telegram ID and a date-only timestamp.
8. **Results** are owner-only (HTTP 403 for anyone else) and locked below 5 responses.

---

## Privacy and safety guarantees

- Rule-based classification by default. No message text is sent to an external AI unless she opts into the deep check for that use.
- Private photos are processed only in browser memory. They are never uploaded, stored on disk, in SQLite, localStorage or IndexedDB.
- Request bodies (message text, survey answers, application text, evidence) are never logged.
- A user record exists only after she opts into the Proof Box or Friends Circle. Telegram IDs are stored as hashes where the bot does not need to contact her first.
- All PINs and passwords use Argon2id, with lockouts (HTTP 423) and sliding-window rate limits (HTTP 429, hashed keys).
- Sensitive fields (friend IDs, consented contacts, Meta tokens) are Fernet-encrypted.
- SQLite runs with `secure_delete = ON`. `/wipe` runs `PRAGMA wal_checkpoint(TRUNCATE)` and `VACUUM`.
- Gasha never generates open-ended AI replies to an abuser.
- Survey answers are fully detached from users. Results are owner-only and threshold-locked.
- Link checks are SSRF-hardened: private, loopback and link-local addresses are blocked at every redirect hop, and page bodies are never read.

---

## Tech stack

| Layer | Tools |
|---|---|
| Backend and bot | Python 3.11+, FastAPI, python-telegram-bot v20+ (async), Uvicorn |
| Frontend and Mini App | React 18, Vite, plain JavaScript (no TypeScript), CSS |
| On-device AI | NSFWJS (MobileNetV2), Tesseract OCR (WASM) |
| Optional hosted AI | Google Gemini API (deep text check, off by default) |
| Database | SQLite (`schema.sql`, WAL, foreign keys, secure_delete) |
| Security and PDF | argon2-cffi (Argon2id), cryptography (Fernet), hashlib (SHA-256), reportlab |
| Integrations | Telegram Bot API and Mini Apps, Meta Graph API (Facebook Pages) |

---

## Repository structure

```text
gasha/
├── CLAUDE.md
├── README.md
├── schema.sql
├── requirements.txt
├── .env.example
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── SECURITY_AND_ETHICS.md
│   ├── MILESTONES.md
│   ├── SETUP.md
│   └── DEMO_RUNBOOK.md
├── scripts/
│   ├── review.py            # admin CLI: applications, surveys, responders
│   └── update_feeds.py      # downloads the phishing feed
├── app/
│   ├── main.py              # FastAPI app, static mount, webhook, CSP
│   ├── config.py            # environment settings
│   ├── db.py                # SQLite helper, schema init, wipe
│   ├── security.py          # rate limiter, Argon2id, Fernet, SHA-256, auth
│   ├── classifier.py        # rule-based threat, scam and pre-post risk engine
│   ├── link_tools.py        # safe link and number analysis
│   ├── pdf_export.py        # evidence PDF and policy brief
│   ├── ai/                  # optional Gemini provider, redaction, schema
│   ├── bot/                 # handlers, keyboards, i18n (am, om, en)
│   ├── web/                 # REST routes
│   └── integrations/        # Meta OAuth
├── frontend/                # React + Vite (plain JS)
│   └── src/
│       ├── miniapp/         # PhotoGuard, Proof Box
│       └── portal/          # Landing, ResearchApply, ResearcherHub,
│                            # ResponderPortal, PublicHub
└── tests/
```

---

## Setup

### Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer and npm
- A Telegram account
- A public HTTPS URL (a tunnel such as `cloudflared` or `ngrok` works) for the Mini App and webhook
- Optional: a Gemini API key, and a Meta developer app for Facebook Page features

### 1. Install

```bash
git clone <your-repo-url> gasha && cd gasha
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create the Telegram bot

1. Open **@BotFather** in Telegram and send `/newbot`. Give the bot a **neutral, everyday name** (for example a recipes or tips bot), so it looks ordinary if someone else sees her phone. Copy the token.
2. Send `/setprivacy`, choose your bot, and select **Disable** (needed for the group comment shield).
3. Send `/setjoingroups` and select **Enable**.

### 3. Generate secrets

```bash
# Fernet encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Webhook secret and key salt (any long random strings)
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4. Find your admin chat ID

Create a private Telegram group, add your bot, send any message, then open:

```
https://api.telegram.org/bot<TOKEN>/getUpdates
```

Copy the `chat.id` (a negative number). Application notices go to this chat.

### 5. Configure

```bash
cp .env.example .env
# fill in the values, see Configuration below
```

The server and `npm run build` read `.env` automatically. Real environment variables override it. Never commit `.env`.

### 6. Build the frontend

```bash
cd frontend
npm install
VITE_BOT_USERNAME=YourBotUsername npm run build
cd ..
```

Use your bot's username without the `@`. Add `VITE_DONATE_URL=<url>` if you want the donate link.

### 7. Connect the Mini App to Telegram

Start a tunnel (for example `cloudflared tunnel --url http://localhost:8000`) and set `GASHA_WEBHOOK_URL` to its HTTPS address. With the URL configured, the bot sets its own menu button to `<GASHA_WEBHOOK_URL>/miniapp` on startup. You can also set it manually in BotFather with `/setmenubutton`.

---

## Configuration

Copy `.env.example` to `.env`. `.env.example` is the full list. Key variables:

| Variable | Purpose |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot token from BotFather. Without a webhook URL the bot uses polling. |
| `GASHA_WEBHOOK_URL` | Public HTTPS base URL. Enables webhook mode and the Mini App menu button. |
| `TELEGRAM_WEBHOOK_SECRET` | Secret that Telegram sends with each webhook call. |
| `GASHA_ADMIN_CHAT_ID` | Private chat that receives researcher application notices. |
| `GASHA_FERNET_KEY` | Encryption key for sensitive fields and Meta tokens. |
| `GASHA_KEY_SALT` | Salt for hashed rate-limit and ID keys. Change it from the placeholder. |
| `GASHA_LINK_LOOKUPS` | Set to `0` to disable redirect-following and domain-age lookups (offline checks only). |
| `AI_MODE` | `off` (default) or `hosted` to enable the Gemini deep check. |
| `AI_API_KEY` | Gemini API key. Keep it out of git and logs. |
| `AI_MODEL` | Gemini model name. Check Google AI Studio for a current fast model. |
| `META_APP_ID`, `META_APP_SECRET` | Meta app credentials for Facebook Page features. |
| `VITE_BOT_USERNAME` | Build-time: bot username for the landing page button. |
| `VITE_DONATE_URL` | Build-time: optional donate link. |

A feature whose secrets are empty is switched off. It does not crash the app.

### Optional: Meta (Facebook Pages)

1. Create an app at developers.facebook.com and add Facebook Login.
2. Add your HTTPS redirect URL (see `docs/SETUP.md` for the callback path) as a valid OAuth redirect URI.
3. Request the page permissions Gasha uses: `pages_show_list`, `pages_manage_posts`, `pages_manage_engagement`, `pages_read_engagement`.
4. Keep the app in Development mode and add test accounts under App roles. Only app-role accounts work until Meta approves the app.

### Optional: phishing feed

```bash
python scripts/update_feeds.py
```

Downloads a community phishing list. Check the feed's terms before commercial use. The downloaded file is gitignored. The committed demo list contains only fake `.example` and `.test` names.

---

## Running

The hosted MVP is at **https://gasha-fm4n.onrender.com/** (free hosting: the first load after a quiet period can take a minute, and SQLite data may reset on restart). To run it yourself:

```bash
# Backend, bot and built frontend
uvicorn app.main:app --port 8000
```

Do not use `--reload` while testing: rate limits, review queues and some counters are held in memory and reset on restart.

Open:

- `http://localhost:8000/health` returns `200`
- `/` landing page and researcher application
- `/miniapp` Telegram Mini App
- `/research` researcher hub
- `/responder` responder portal
- `/hub` message helper, policy brief and donate

Then open your bot in Telegram and send `/start`.

---

## Admin workflows

Use `scripts/review.py` (run with `--help` for exact arguments):

```bash
python scripts/review.py list                # list researcher applications
python scripts/review.py show <id>
python scripts/review.py approve <id>        # creates a verified researcher, prints ID and one-time password
python scripts/review.py reject <id>
python scripts/review.py create-responder    # creates a responder account
```

The same script approves or rejects submitted surveys. Share one-time passwords outside the site.

Apply the checklists in `docs/SECURITY_AND_ETHICS.md` before approving any researcher or survey.

---

## API overview

Full details are in `docs/API.md`.

| Endpoint | Auth | Purpose |
|---|---|---|
| `GET /health` | none | Health check |
| `POST /api/v1/analyze/message` | rate-limited | Rule-based message and caption analysis |
| `POST /api/v1/analyze/link` | rate-limited | Link and number analysis |
| `POST /api/v1/analyze/deep` | rate-limited, consent flag | Optional Gemini deep check |
| `POST /api/v1/proof`, `GET /api/v1/proof/export.pdf` | user PIN or Mini App sign-in | Proof Box |
| `POST /api/v1/user/wipe` | user PIN | Cascade delete, checkpoint, vacuum |
| `POST /api/v1/research/apply` | public, rate-limited, honeypot | Researcher application |
| `POST /api/v1/research/login` | researcher | Sign-in with lockout |
| `POST /api/v1/research/surveys` | verified researcher | Create survey (`pending_review`) |
| `GET /api/v1/research/surveys/{id}/responses` | owner researcher | 403 if not owner, locked below 5 |
| `GET /api/v1/policy/brief.pdf` | public | Policy and law brief |

Responder, Meta and admin flows are served by the web routes, the bot, or `scripts/review.py`. See `docs/API.md` for which is which.

---

## Testing

```bash
pytest -q
ruff check . && ruff format --check .
cd frontend && npm run build
```

Manual end-to-end checklists, including live Mini App tests on a phone, the group shield, the researcher flow, the responder portal and Meta, are in `docs/DEMO_RUNBOOK.md`. Fictional test messages for every threat level, scam, lookalike link and photo case are in `docs/TEST_CASES.md` if you saved them.

---

## Known limits

- **Language coverage.** The Amharic and Afaan Oromo word lists and bot text need native-speaker review. Latin-script Amharic coverage is the weakest. Treat results as a safety aid, not a verdict.
- **Not a legal or forensic tool.** Evidence hashes show integrity only if she keeps the original. The PDF says so.
- **Legal references** in the policy brief must be verified by a legal lead before public use.
- **At-rest encryption.** The SQLite file is not encrypted by default. Sensitive fields are Fernet-encrypted. Use disk-level encryption in any real deployment.
- **In-memory state** (rate limiter, linked channels, group counters, review queue, survey opt-outs) resets on restart. SQLite on free hosting may also lose data on restart.
- **Number checks** verify format only. Gasha cannot confirm who owns a phone number.
- **Telegram Business mode** (connected-bot screening) and **voice-note transcription** are not implemented.
- **Meta** works for app-role test accounts until Meta app review. Facebook Pages only, text posts only. Instagram and photo posting are roadmap.
- **OCR and nudity models** are large first-time downloads on a phone (several MB) and Amharic OCR accuracy varies on screenshots.
- **Tracking links.** Following a link from the server can tell the sender that someone opened it. Set `GASHA_LINK_LOOKUPS=0` to avoid this.
- **AI deep check** depends on the provider's own data-retention terms. Confirm them before making any "not stored" claim about the provider. Use a paid tier for any real user data, and keep the feature for adults only, as the provider's terms require.
- **Case dashboard demo account** must only ever see fictional cases. Change its password after judging, and never reuse demo credentials in production.

### Roadmap

Instagram and photo posting, Friends weekly summaries, voice-note transcription, USSD access (`*7272#`, documented and simulated only), Telegram Business mode, a face-count warning (needs bundled model weights), gzip for static files.

---

## Sustainability

Gasha is **free for every woman**. It is funded in two ways:

1. **Donations** from people and organizations who support women's online safety (the donate section of the web hub).
2. **Anonymous numbers for verified researchers.** Only if she chooses to share (off by default, she can stop anytime). Researchers receive **counts only**, such as "blackmail reports on Telegram this month", never messages, photos, names or IDs. Results unlock only from 5 contributions or more, and researchers are verified by hand.

---

## Documentation index

- Product scope and priorities: `docs/PRD.md`
- Architecture and data flows: `docs/ARCHITECTURE.md`
- Database schema: `schema.sql`
- API contract: `docs/API.md`
- Security, privacy and ethics checklist: `docs/SECURITY_AND_ETHICS.md`
- Build milestones: `docs/MILESTONES.md`
- Setup checklist: `docs/SETUP.md`
- Demo script and live test checklists: `docs/DEMO_RUNBOOK.md`
- Coding rules for contributors and AI assistants: `CLAUDE.md`

---

## Emergency numbers (Ethiopia)

- **7711** and **991**: helplines referenced by Gasha
- **EWLA**: Ethiopian Women Lawyers Association

If you are in immediate danger, contact local emergency services first.

## Team

- Bezawit Megersa
- Bisrat Teshome
- Kidist H/Michael
- Gelila Dawit

## License

[Add license]
