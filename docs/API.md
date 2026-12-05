# API — Gasha (ጋሻ)

Base: `/api/v1` unless noted. JSON in/out. Request bodies are never logged. Validation errors return `422 {"detail","fields"}` without echoing input. Every response carries the strict CSP (`connect-src 'self'`).

| Method & path | Auth | Built | Notes |
|---|---|---|---|
| `GET /health` | none | ✅ | `200 {"status":"ok"}` |
| `POST /telegram/webhook` | header `X-Telegram-Bot-Api-Secret-Token` | ✅ | `403` on a bad secret; `503` if the bot is not running |
| `POST /analyze/message` | none, rate-limited (`429`) | ✅ | `{text ≤4000, kind: incoming\|post}` → level 0–5, label, flags, badge; `post_risk` when `kind=post`. Zero storage |
| `POST /analyze/link` | none, rate-limited (`429`, 10/min) | ✅ | `{text ≤4000}` (link, SMS or message) → `badge`, `reasons[]`, `links[{badge, reasons}]`, `numbers[{type, note: cannot_verify_owner}]`. Echoes no link, number or text. Zero storage |
| `POST /analyze/deep` | none, rate-limited (`429`, 5/min) | ✅ | `{text ≤4000, consent: true}` (`400` without consent) → the `/analyze/message` fields, `deep: ok\|unavailable\|off`, `deep_raised`, optional `link{badge, reasons}`, `numbers[]`. Redacted copy (≤1000 chars) to Gemini only when `AI_MODE=hosted`; rule level is the floor; no model text returned. Zero storage |
| `POST /proof` | `X-Telegram-Init-Data` + PIN in body | ✅ | Body: `text` (hashed server-side, never stored) **or** `evidence_hash` (64 hex, made on the phone) + `category`, `source: text\|photo`, `size`, `details[]` (enum codes). Stores SHA-256 + code summary only; returns `item` (same shape with a decoy PIN, nothing stored). `401` wrong PIN, `423` locked (5 tries → 15 min), `429`, `422` free text in code fields. `no-store` |
| `GET /proof` | initData + header `X-Gasha-Pin` | ✅ | `{items: [{created_at, category, threat_level, redacted_summary, evidence_hash}]}`; decoy PIN → `[]`. `no-store` |
| `GET /proof/export.pdf` | initData + header `X-Gasha-Pin` | ✅ | Evidence PDF with "not verified" notice; `X-PDF-SHA256` header; `503` if reportlab missing |
| `POST /user/wipe` | initData + PIN | ✅ | Cascade delete → `wal_checkpoint(TRUNCATE)` → `VACUUM`. Decoy PIN: fake success |
| `POST /research/apply` | public, rate-limited, honeypot | ✅ | `201 {"ok":true}`; creates a `new` application; admin chat gets a notice (no text) |
| `GET/POST /admin/applications[/{id}/decision]` | role `admin` | ➖ | Done via `scripts/review.py list/approve/reject` (creates the researcher account) |
| `POST /research/login` | public, rate-limited | ✅ | `{researcher_id, password}` → `{token}` (8 h). `401`, `423` after 5 fails |
| `POST /research/surveys` | Bearer, verified researcher | ✅ | Creates `pending_review`; 1–15 questions (`choice`/`scale`/`text`) |
| `GET /research/surveys/mine` | Bearer, researcher | ✅ | Own surveys with status and response counts |
| `POST /admin/surveys/{id}/decision` | role `admin` | ➖ | Done via `scripts/review.py survey-approve/survey-reject` |
| `GET /research/surveys/public` | bot only | ➖ | Bot reads `app.research.approved_surveys()` in-process |
| `POST /research/surveys/{id}/responses` | anonymous | ➖ | Bot calls `app.research.submit_response()` in-process; no user ID, date-only |
| `GET /research/surveys/{id}/responses` | Bearer, owner researcher | ✅ | `403` non-owner; `{"locked":true,count,threshold}` below threshold; else per-question aggregates |
| `POST /responder/login` | public, rate-limited | ✅ | P2. Same body as research login; role `responder` only; `423` after 5 fails |
| `POST /responder/cases/open` | Bearer, verified responder | ✅ | P2. `{case_code, access_code}` → anonymized timeline; contact only if she opted in. First opener claims the case; others `403`; `404` expired/revoked |
| `GET /meta/callback` | OAuth `state` (single-use, 10 min) | ✅ | P2. Exchanges code → encrypted Page tokens in `meta_connections`. Small HTML reply |
| `GET /policy/brief.pdf` | public | ✅ | Policy/law brief; references marked for legal-lead verification; `503` if reportlab missing |

Pages served from `frontend/dist`: `/` landing, `/miniapp` Photo Guard, `/hub` message helper + policy brief, `/research` researcher hub, `/responder` responder portal (P2). Donate is a section of `/hub` linking to `VITE_DONATE_URL`.
