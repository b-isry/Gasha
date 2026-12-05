# Security, Privacy & Do No Harm Specification — Gasha (ጋሻ)

## 1. Core GBV Tech Guardrails
- **Zero Server Storage of Private Media:** Intimate or personal photos checked in the Telegram Mini App are processed solely in browser RAM and never sent to backend endpoints. WebView `localStorage` and `IndexedDB` must never hold sensitive user artifacts. The Mini App ships a strict CSP (`connect-src 'self'`) and no analytics, so the network tab shows no image upload. On-device OCR and the nudity model are served from our own host (no CDN, no IndexedDB cache). Screenshot text leaves the phone only when she taps "Send screenshot text to Gasha" (Telegram `sendData`, at most 4096 bytes, after she can edit it).
- **No Abuser Engagement:** Gasha never generates open-ended AI replies to perpetrators. Optional auto-buffer notices use a single vetted, non-escalating static string. Social triage (M13) never drafts, suggests or sends replies to commenters: it only removes, queues for her Hide/Keep choice, or summarises counts. Queued comment text lives in RAM only (24 h), is shown behind a spoiler, and is dropped on Hide/Keep, expiry, `/hide` or `/wipe`; only daily category/action counts are persisted (`triage_counts`, no IDs). The deeper check on comments runs only if she switches it on in `/review`.
- **Coercive Control & Shared-Device Defense:** Bot notifications omit "GBV" terminology, the bot is locked by default (also after a restart or `/start`) and shows only a real Habesha recipe screen; nothing of Gasha (menu, message checks, Proof Box) appears until she logs in by typing her PIN on that screen, **🍲 Back to recipes** locks it again, and a first PIN is set via **Add new recipe** by sending it twice (only an Argon2id hash of the first entry is held in RAM; a matched pair counts toward the 5-try / 15-minute lockout; a mismatched pair is never checked against the stored hash), a decoy PIN displays a benign everyday screen and never the menu, and `/wipe` cascades deletion across `users`, `proof_items`, `friends_circle`, `case_shares`, `recipes`, and `meta_connections`. Recipes she adds are Fernet-encrypted and never logged or classified. Setting a PIN from the recipe screen is the Proof Box opt-in; viewing recipes or choosing a language creates no user row.
- **Real Erasure:** SQLite runs with `secure_delete = ON`. After `/wipe`, run `PRAGMA wal_checkpoint(TRUNCATE)` and `VACUUM`.
- **No Content Logging:** Never log request bodies (message text, survey answers, application text, evidence). Logs may hold only status codes and hashed keys.
- **Rule-Based by Default, AI Only With Consent:** All checks are rule-based unless `AI_MODE=hosted`. The optional deep check asks her consent for each single use, then sends only a redacted copy (links, phone numbers, emails, @handles and long numbers replaced) to a third-party AI service (Gemini). Names may remain; the consent text says so. Prompts are static and her text is sent as one JSON-quoted string (max 1000 chars), so it is data, not instructions. Output is enum-only (level, categories, scam type, confidence); anything else is discarded and every word she sees comes from Gasha's i18n templates, never from the model. The rule-based level is the floor: the AI can raise it, never lower it, and a low-confidence answer changes nothing. Blocked prompts, unfinished answers, HTTP errors, timeouts (8 s) and schema failures fall back silently to the rule result with a one-line "deeper check unavailable" note. Google's safety filters are set to their least restrictive level, because abusive text is exactly what must be classified. The API key travels only in the `x-goog-api-key` header and is never logged. In the bot, only the redacted copy (not the original) is held in RAM for up to 5 minutes until she taps the consent button; Hide and `/wipe` drop it.
- **Link Check:** Links are opened from the server, never in her browser, and never rendered: private/loopback/link-local addresses blocked, max 3 redirects, 3 s, no cookies. Only the domain name goes to RDAP. Caveat: opening a unique tracking link can tell the sender that *someone* opened it (from the server's address, not hers); set `GASHA_LINK_LOOKUPS=0` for offline rules only. Number checks are format-only and say that the owner cannot be verified.
- **Honest Evidence Claims:** The evidence hash shows a file is unchanged only if she keeps the original. The PDF states this and never says the content is "verified".
- **Data at Rest:** The SQLite file is not encrypted by default. Sensitive fields (`friend_telegram_id_enc`, `consented_contact_enc`, Meta tokens) are Fernet-encrypted. State this limit in the pitch and use disk-level encryption in any real deployment.

## 2. Authentication, Rate Limiting & Access Control
- **Password & PIN Hashing:** All user PINs, decoy PINs, and responder/researcher/admin passwords use Argon2id (`argon2-cffi`).
- **Brute-Force Protection:** 5 consecutive failed PIN or login attempts lock the account/PIN for 15 minutes (`HTTP 423`).
- **Sliding-Window Rate Limits:** Per-user/IP limits (stored as hashes) on webhook calls, message analysis, proof creation, researcher applications, and survey submissions (`HTTP 429`).
- **Roles:** `responder`, `researcher`, `admin`. Admin endpoints require `role = 'admin'`.
- **Strict Ownership Enforcement:**
  - Responders can view only cases explicitly granted via `case_shares` with a valid access code and unexpired timestamp.
  - Only accounts with `role = 'researcher'` and `is_verified = 1` can create surveys.
  - `GET /api/v1/research/surveys/{survey_id}/responses` must verify `survey.researcher_id == authenticated_user.id` (`HTTP 403` otherwise).

## 3. Researcher Applications & Survey Ethics
- **No self-registration:** Applications come from the landing page and are reviewed by hand. The form has a honeypot field, rate limiting, and length limits, and never echoes input back as HTML.
- **Verification checklist (admin):** real institution, email domain matches the institution, clear research purpose, ethics approval reference where applicable. Reject if any is missing.
- **Survey review checklist (admin):**
  - No names, phone numbers, addresses, exact locations, or Telegram handles requested.
  - No questions that ask her to describe abuse in detail, and no leading or blaming wording.
  - Consent text states who is asking, why, how long it takes, and how answers are used.
  - Every question is skippable. Free-text questions are limited in length and discouraged.
  - The survey provides helpline numbers (7711, 991, EWLA) on its final screen.
- **Pull-only offers:** Surveys appear only in the bot's "Optional surveys" menu. Gasha never pushes or sends reminders. Each survey has **Start / Skip / Don't ask again**. No offers during or right after a threat report, and none while disguise mode is active.
- **Anonymous answers:** `research_responses` stores no user or Telegram ID and only a date (`submitted_day`). The rate-limit key for submissions is a short-lived hash, never a raw ID.
- **Small-number protection:** Results stay locked until the survey has at least `min_results_threshold` responses (default 5).
- **No contact sharing:** Researchers never receive user contact details, and the public survey list never exposes researcher email.
- **Demo rule:** All demo applications, researchers, surveys, and answers are fictional.

## 4. Platform Caveats
- **Telegram Business mode** requires Telegram Premium on the user's side and her explicit consent. Confirm in the current Telegram docs what a connected bot may do (including deleting messages) before claiming it.
- **Meta OAuth** works for app-role test accounts until Meta app review. Public Instagram posting supports professional accounts only.
- **Legal references** (Computer Crime Proclamation No. 958/2016 and any newer data-protection law) must be checked by the legal lead before they appear in the policy PDF.
