# Build Milestones — Gasha (ጋሻ)

Hackathon rule: code freeze is **16:15**. Do the milestones in order. Run `pytest -q` and `ruff check .` on the critical tests only (classifier, ownership 403, wipe). Commit after each milestone.

**If time runs short, cut in this order:** Meta OAuth → responder portal → donate page → policy PDF → researcher hub. Never cut the classifier, bot core, Proof Box, Mini App check, or the landing page.

## Milestone 1 (P0): Scaffolding, Schema & Security Primitives
- [x] Create `app/`, `frontend/`, `tests/`, `schema.sql`.
- [x] Argon2id hashing, Fernet encryption, sliding-window rate limiter (hashed keys), webhook secret check, SHA-256 helper.
- [x] `GET /health` returns `200`. Logging config that never records request bodies.
- **Done when:** `pytest -q` and `ruff check .` pass.

Status: done, 2026-12-05, ruff clean + health/security smoke run; rate limiter is in-memory with HMAC-hashed keys; schema.sql copied from `schema (2).sql`; docs kept at repo root.

## Milestone 2 (P0): Rule-Based Classifier & Pre-Post Risk Engine
- [x] 5-level threat classification and `green` / `yellow` / `red` pre-post risk for Amharic (Ge'ez & Latin), Afaan Oromo, English, including blackmail, stalking, scam/phishing, Telebirr extortion.
- [x] `POST /api/v1/analyze/message` with validation and rate limiting.
- **Done when:** tests cover the 5-level mapping, risk badges, and `429`.

Status: done, 2026-12-05, 36 tests pass; `kind: post` returns caption risk; 422 never echoes input; am/om lexicon is a starter set needing native-speaker review.

## Milestone 3 (P0): Telegram Bot Core, Friends Circle, Proof Box & `/wipe`
- [x] Async handlers in three languages, disguise/PIN and decoy PIN, boundary filter, Friends Circle, Proof Box, hashed PDF export, `/wipe`.
- [x] User row created only when she opts into Proof Box or Friends Circle (`pin_hash` nullable).
- **Done when:** tests cover proof storage, SHA-256 hashes, `423` lockouts, and `/wipe` cascade with checkpoint and vacuum.

Status: done, 2026-12-05, 6 tests pass; Telegram IDs stored as HMAC hashes; decoy PIN fakes success and changes nothing; wipe needs PIN if set; PDF code untested (reportlab not installed, no network); am/om strings need native review.

## Milestone 4 (P0): Mini App Photo Guard
- [x] `PhotoGuard.jsx` (plain JS): read EXIF/GPS, strip via `<canvas>` re-encode in RAM, caption rules for risky details, green/yellow/red result.
- [x] CSP `connect-src 'self'`, no analytics, no storage of photos.
- **Done when:** `npm run build` succeeds and the network tab shows no image upload during the demo.

Status: done, 2026-12-05, build passes; own JPEG EXIF reader (no deps), caption rules run on-device (no fetch at all); CSP sent by FastAPI at `/miniapp`; network-tab check still to do live; bot menu has no Mini App button yet.

## Milestone 5 (P0): Landing Page & Researcher Application
- [x] `Landing.jsx`: promo, privacy promises, helplines, "Open Gasha on Telegram" button, language switch.
- [x] `ResearchApply.jsx` + `POST /api/v1/research/apply` (honeypot, rate limit, length limits) saving to `researcher_applications`, with a notification to the admin Telegram chat.
- [x] `scripts/review.py` to list and approve applications (creates the researcher account).
- **Done when:** a fictional application can be submitted from the page and approved from the script.

Status: done, 2026-12-05, build passes; end-to-end submit+approve not yet run (build-only check requested); honeypot fakes success; admin notice has no application text; researcher login ID is the responder id (schema has no username column); set VITE_BOT_USERNAME at build.

## Milestone 6 (P1): Channel Posting & Group Comment Shield
- [x] Bot posts approved content to a Telegram channel it administers.
- [x] Bot removes abusive comments in groups where it is admin and sends a calm summary.
- **Done when:** a synthetic abusive comment is removed live and the summary is sent.

Status: done, 2026-12-05, code + lint only, live group demo still to run; removes level>=2 or red-flag comments; static group notice max 1/10 min; owner DM summary (counts only) max 1/5 min; channel link and counters in RAM (lost on restart); posts only after she taps Post now.

## Milestone 7 (P1): Researcher Hub & Pull-Only Surveys
- [x] `ResearcherHub.jsx` and endpoints: researcher login, create survey (`pending_review`), admin approve/reject via `review.py`.
- [x] Bot "Optional surveys" menu with Start / Skip / Don't ask again; anonymous answers with date-only timestamp.
- [x] Owner-only results, locked below the response threshold.
- **Done when:** tests confirm `403` for a non-owner researcher, locked results below 5 responses, and no user ID in `research_responses`.

Status: done, 2026-12-05, 3 tests pass + build; results are per-question aggregates only; bot calls research.py in-process (no HTTP public/responses endpoints); surveys paused 30 min after a red check; opt-outs in RAM; login = responder id, no forced password change (schema has no flag); hub English-only.

## Milestone 8 (P1/P2): Policy PDF, Responder Portal, Meta OAuth
- [x] `GET /api/v1/policy/brief.pdf` (legal lead verifies the references).
- [x] Zero-storage AI helper page.
- [x] P2 only if time remains: responder portal, Meta OAuth and test-account publishing, donate page.
- **Done when:** the synthetic demo runs end to end. Everything else is shown on slides as roadmap.

Status: partly done, 2026-12-05, policy PDF endpoint + /hub helper built (ruff + build pass); PDF returns 503 until reportlab is installed; legal references marked for legal-lead check; helper is rule-based (no external AI); P2 skipped; docs/API.md and docs/DEMO_RUNBOOK.md written; end-to-end demo not yet run.
Status (P2): done, 2026-12-05, responder portal (anonymous-first, opt-in contact, first opener claims), Meta OAuth for Facebook Pages (text posts + hide comments; IG roadmap; needs an existing account), donate links to VITE_DONATE_URL; untested live; 45 tests pass + build.

## Milestone 9: AI Foundation & Link Check
- [x] `app/ai/`: `provider.py` (`AI_MODE` off|hosted, default off; hosted = Gemini), `redact.py`, `schema.py` (pydantic, enum-only output), `prompts.py` (static; her text is data, never instructions). Off or missing key means rule-based only, never an error.
- [x] `app/link_tools.py`: URL extraction, safe redirect follow (private/loopback/link-local blocked, max 3 redirects, 3 s, no cookies, no rendering), lookalike/punycode check vs Telebirr, CBE, Ethio Telecom, RDAP domain age, local phishing list from disk; `scripts/update_feeds.py` downloads the list.
- [x] `POST /api/v1/analyze/link` (rate-limited, body never logged) → green/yellow/red + reason codes. Bot checks links in any message and numbers in forwarded/scam messages (format and sender type only, "cannot verify who owns it"). en/am/om static advice.
- [x] CLAUDE.md rule 7, PRD A.1 and SECURITY §1 reworded: rule-based by default; optional deep check with per-use consent and a redacted copy.
- **Done when:** tests cover the SSRF blocklist, redaction, link verdicts and `429`.

Status: done, 2026-12-05, 80 tests pass + ruff clean; tests run offline (`GASHA_LINK_LOOKUPS=0`, network mocked); official brand domains (`ethiotelecom.et`, `telebirr.et`, `combanketh.et`) must be confirmed before the demo; am/om link strings need native review; deep check is built but not wired to the bot (M11); RDAP often has no data for `.et` (age = unknown, no penalty); opening a tracking link can tell the sender it was opened (server IP, not hers), noted in SECURITY.

## Milestone 10: Mini App Integration & On-Device Photo AI
- [x] Bot: "📷 Check a photo" reply-keyboard button (`web_app`, so `sendData` works) and chat menu button set on startup when `GASHA_WEBHOOK_URL` is HTTPS; en/am/om labels; removed on Hide.
- [x] Mini App: own entry (`miniapp.html`) loading `telegram-web-app.js`; `ready()`, `expand()`, `themeParams` → CSS variables (live on theme change), BackButton clears the screen.
- [x] `PhotoGuard.jsx`: lazy NSFWJS (MobileNetV2 only) and tesseract.js OCR (`amh+eng`), all files served from `/assets` and `/ocr` (no CDN, `cacheMethod: 'none'`). OCR text runs through the caption rules on the phone; "Send screenshot text to Gasha" calls `sendData` (≤ 4096 bytes) only on tap, and the bot classifies it.
- [x] CSP for `/miniapp` and `/ocr/` only: adds `https://telegram.org` and `'wasm-unsafe-eval'` to `script-src`, `worker-src 'self' blob:`. `connect-src 'self'` unchanged everywhere.
- **Done when:** `npm run build` passes and the network tab shows no image upload.

Status: done, 2026-12-05, build passes; headless Edge run against FastAPI with the production CSP: NSFW + OCR work, 0 CSP violations, no non-GET request, only external request is telegram.org, localStorage/IndexedDB empty; 80 tests + ruff pass. Sizes: initial Mini App 54 KB gzip, nudity check +2.7 MB gzip, OCR +6.6 MB gzip (lazy); dist 21.9 MB (three OCR engine variants, one is downloaded). Face-count warning skipped: no detector package ships its weights (TF Hub/Kaggle downloads only). Live phone test (sendData, theme, remote-debug network tab) still to run (DEMO_RUNBOOK 4b). Server does not gzip responses yet. am/om strings need native review.

## Milestone 11: Gemini Deep Check (Opt-In)
- [x] Hosted provider: Gemini REST `generateContent`, key in `x-goog-api-key`, `AI_MODEL`, httpx 8 s; static system instruction, redacted text (≤1000 chars) as one JSON-quoted string; `responseMimeType` JSON + `responseSchema` (level 0–5, categories, scam_type, confidence); temperature 0, `thinkingBudget` 0 on 2.5 Flash/Flash-Lite; safety thresholds `OFF`.
- [x] Block reason, non-STOP finish, HTTP errors, timeouts and schema failures → silent rule-based fallback + one-line "deeper check unavailable" note. Rule level is the floor; low confidence never raises; out-of-enum values discarded; user text only from i18n templates.
- [x] `POST /api/v1/analyze/deep` (explicit `consent: true`, else `400`; rate-limited). Bot: "🔎 Deeper check" button with a one-screen consent notice (en/am/om), also after link/number and Mini App screenshot-text checks.
- **Done when:** tests cover off mode, consent, injection, rule floor, schema rejection and block-reason fallback (HTTP mocked, no real key).

Status: done, 2026-12-05, 100 tests pass (20 new) + ruff clean; no real Gemini call made (no key), so request shape follows the REST docs and must be tried once with a real key before the demo; levels are string enums ("0"–"5") because Gemini schema enums are strings, and 0 = nothing found; the consent screen does not repeat the message text (avoids re-exposure); bot keeps only the redacted copy in RAM for 5 min; am/om consent text needs native review.

## Milestone 12: Mini App Proof Box
- [x] `ProofBox.jsx` at `/miniapp#proof` (hash routing; bot button uses `?view=proof#proof` in case Telegram rewrites the hash): PIN screen, list (date, category, code summary, fingerprint), add from pasted text or a photo-check result (SHA-256 made in the browser; only the hash + category/size/detail codes are sent), export PDF, wipe with a confirm step.
- [x] PIN and items in React state only; lock on button, on leaving the tab and after 5 minutes without activity; 423 shows the unlock time; decoy PIN handled by the server; `fetch` with `cache: 'no-store'`, server sends `no-store`.
- [x] Bot menu: "📱 Proof Box app" `web_app` button next to the in-chat Proof Box (en/am/om).
- [x] Backend (same initData + PIN auth, no new auth): `GET /api/v1/proof` lists items; `POST /proof` also accepts `evidence_hash` + enum codes, and the server builds the summary from codes (no client free text stored).
- **Done when:** tests cover 401/423 and the decoy path; build passes.

Status: done, 2026-12-05, `npm run build` passes; 107 tests + ruff pass (3 new backend tests: hash-only add + list, free-text rejection, list auth; existing tests cover 423 and decoy). Browser/phone test not run here (team will run DEMO_RUNBOOK 4c). PDF download from a blob may be blocked in some Telegram WebViews; the bot's Export PDF is the fallback. Item summaries are server-built English codes. am/om strings need native review.

## Milestone 13: Social Triage
- [x] Summaries of abusive comments across shielded groups and Pages, grouped by category and urgency, without making her read them.
- [x] Review queue (`app/triage.py`, `app/bot/review.py`, `/review` + menu button): Telegram group and Facebook Page comments; level >= 3 or red → delete (Telegram) / hide (Facebook); level 2 or yellow → queue shown behind a spoiler with one-tap Hide / Keep. Comment text in RAM only, 24 h expiry, dropped on Hide/Keep, `/hide`, `/wipe`. Daily counts only persisted (`triage_counts`, no IDs). Deeper check (Gemini, redacted) only if she turns it on in `/review`; rule result stays the floor.
- [x] Caption helper (`app/caption.py`, `/caption`, and before `/post` and Facebook posts): masks phones, ID numbers, @handles and address phrases; posts only after she taps Confirm (safer version or as written).
- [x] Raid digest: bursts end after 10 quiet minutes; one calm counts-only DM per burst (count, minutes, categories, removed/queued, "coordinated wave" when 5+ in 10 minutes); Facebook scans give one digest per scan using comment timestamps; `/summary` shows totals, live burst and last digest.
- [x] No reply drafting anywhere (documented in SECURITY_AND_ETHICS).
- **Done when:** a synthetic comment raid produces a counts-only triage summary.

Status: done, 2026-12-05, ruff check + format clean, app imports; no tests (as requested) and no live group/Page run yet. Skipped/limits: Facebook is scanned on tap (no webhook), so Facebook bursts are per scan; queue, deep-check toggle and bursts are RAM only (lost on restart; an unknown owner after restart means level 2 is removed, not queued); the comments deep-check toggle is a standing consent for her comments, not per-message (differs from rule 7's per-use wording; review with the team); review messages already sent stay in her chat until she taps Hide/Keep; Gemini calls capped at 20/min per owner; the old 5-minute owner DM was replaced by the burst digest; am/om strings need native review.
