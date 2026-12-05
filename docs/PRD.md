# Product Requirements Document (PRD) — Gasha (ጋሻ)

## 1. Objective
Protect women in Ethiopia against cyberstalking, online harassment, digital blackmail/sextortion, non-consensual content sharing, impersonation, scams, and account takeovers through a survivor-centred, privacy-first Telegram ecosystem and web hub aligned with **Track 03: Protecting Women Online**.

## 2. Target Personas
- **Hana (29, Journalist):** Runs a Telegram channel and social pages; faces comment raids and threats to leak personal photos.
- **Meron (21, University Student):** Faces impersonation accounts, persistent DMs from new accounts, job/modeling scams, and login-code phishing.
- **Almaz (34, Trader):** Needs simple emergency numbers, SMS friend alerts, voice-accessible support, and safe check-ins.

## 3. Priorities for the Sprint
- **P0 (must work live):** classifier, bot core, Proof Box, Friends Circle, disguise, `/wipe`, Mini App EXIF/photo check, landing page with researcher application form.
- **P1 (build if P0 is done):** Telegram channel posting, group comment shield, researcher hub and survey flow, policy PDF.
- **P2 (slides or mock only):** Meta OAuth, responder portal, donate page, Telegram Business mode, voice transcription, USSD.

## 4. In-Scope Features
### A. Core Telegram Bot (No Login Required for Immediate Safety) — P0
1. **Multilingual 5-Level Threat Classifier (rule-based):** Classifies messages/transcripts in Amharic (Ge'ez & Latin script), Afaan Oromo, and English across Levels 1–5 (*Rude*, *Sexual Harassment*, *Blackmail*, *Stalking*, *Physical Danger*), plus Telebirr/mobile-money extortion and job/phishing scam flags. Rule-based by default. An optional deep check asks for consent each time it is used and sends only a redacted copy (links, numbers, emails, handles removed) to a third-party AI service; the answer is a badge and category codes only.
2. **Connected-Bot Screening & Non-Conversational Boundary Filter (P2):** Via Telegram Business/Chat Automation (requires Telegram Premium on the user's side; verify that deleting messages is allowed before promising it). Never chats back-and-forth with an abuser; sends at most one static boundary notice if auto-buffer mode is enabled. Fallback: bot as group admin deleting abusive comments.
3. **Voice-Note Threat Transcription (P2):** Stub only. Amharic speech-to-text quality must be tested before it is claimed.
4. **Blackmail, Sextortion & Scam Shields:** Calm first steps (*"Don't pay, don't delete"*), *"don't-reply"* helper, StopNCII.org local fingerprint guidance, Telebirr extortion trail logging, fake job/modeling/scholarship scam warnings, login-code phishing alerts, and helpline/legal paths (**7711**, **991**, **EWLA**).
5. **Stalking Shield & Security Checkup Wizard:** Tracks repeat/multi-account harassment timelines, guides Telegram privacy settings and active-session checks, and warns to consult a helpline before removing suspected spyware.
6. **Friends Circle & "Safe Bystander / Ally" Group Mode:** Lets 2–3 trusted friends (who must accept) review/report flagged messages with explicit words blurred until tapped, sending a calm weekly summary. Friends never see the Proof Box.
7. **Safe Proof Box & Integrity-Hashed PDF:** Argon2id PIN-locked vault (5-minute auto-lock). SHA-256 hashes support integrity checks **only if she keeps the original**; the PDF says so and does not claim the content is "verified". Includes trauma-informed psychosocial/peer recovery resources.
8. **Coercive Control, Disguise Mode & `/wipe`:** Neutral disguise/decoy PIN screen, no *"GBV"* text in notifications, quick `Hide` action, and `/wipe` permanent erasure (including WAL checkpoint and vacuum).

### B. Telegram Mini App (React + JavaScript — On-Device Photo Privacy) — P0
9. **Check Before Posting (`🟢` `🟡` `🔴`) & In-Memory EXIF Stripper:** Evaluates photos/captions using EXIF GPS/device metadata and caption rules (phone numbers, addresses, ID numbers, location words). Strips metadata in browser RAM (`<canvas>` re-encode) without uploading photos. Optional on-device nudity model (e.g. NSFWJS). Street-sign and landmark recognition is out of scope. The page ships a strict CSP (`connect-src 'self'`) and no analytics.

### C. Optional Social Publishing & Comment Shield
10. **Telegram channel posting and group comment shield (P1):** The bot posts approved content to a channel it administers and removes abusive comments in groups where it is admin, then sends a calm summary.
11. **Meta OAuth (P2):** Official consent flow (Gasha never sees passwords; scoped, revocable, encrypted tokens) to publish to Facebook Pages or Instagram professional accounts and hide abusive comments. Works for app-role test accounts until Meta app review.

### D. React Web Hub
12. **One-Page Landing Site (P0):** Public page that promotes the bot (what it does, privacy promises, helplines, "Open Gasha on Telegram" button, language switch) and contains the **"For researchers"** application form (see section 5).
13. **Verified-Researcher Opt-In Survey Hub (P1):** Verified researchers log in, submit surveys for review, and see answers to their own surveys only, once the response threshold is met (see section 5).
14. **Anonymous-First Responder Portal & Opt-In Reveal (P2):** Shares anonymized timelines/hashes first; unlocks contact info only after explicit user consent.
15. **Zero-Storage AI Helper, Policy/Law PDF & Donate Hub (P1/P2):** Zero-storage anonymous text analyzer; downloadable PDF on online harassment and laws/policies (including Ethiopia's Computer Crime Proclamation No. 958/2016, to be verified by the legal lead); donate view.

## 5. Researcher Application & Survey Flow
1. **Apply:** On the landing page a researcher enters name, institution, email, and a message (who they are, what they want to study, what form they want to send). Public, rate-limited, honeypot-protected. Stored in `researcher_applications`; the Gasha team is notified in a private admin Telegram chat.
2. **Verify (manual):** An admin checks the institution, email domain, and ethics approval where applicable. Approve or reject.
3. **Account:** On approval an admin creates a `researcher` account with a one-time password shared outside the site. Researchers cannot self-register.
4. **Submit survey:** The researcher logs in and submits title, purpose, consent text, estimated minutes, ethics reference, and questions. Status becomes `pending_review`.
5. **Gasha review:** An admin applies the checklist in `SECURITY_AND_ETHICS.md` (no names, phone numbers, exact locations; no questions that retraumatize; trauma-informed wording). Approve or reject.
6. **Offer (pull-only):** Approved surveys appear in the bot under "Optional surveys" with who is asking, why, how long, and **Start / Skip / Don't ask again**. Gasha never pushes or messages users about surveys, and never offers one right after a threat report.
7. **Answer:** Answers are saved with no user or Telegram ID and a date-only timestamp.
8. **Results:** Only the researcher who created the survey can read its answers, and only once the survey has at least 5 responses. Anyone else gets `403`.

## 6. Out of Scope (Do Not Build)
- Standalone installable mobile PWA or native mobile apps.
- Custom OS keyboards or outgoing censorship/lecturing of the user.
- Open-ended AI chatting or negotiation with abusers.
- Server-side or database storage of raw intimate/private photos.
- Pushing surveys or sending survey emails to users; sharing any user contact details with researchers.
- Live carrier USSD deployment (`*7272#` is documented/simulated only).
- Real survivor PII or real government passwords in demos. Demo researcher, application, and survey are fictional.
