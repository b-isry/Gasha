# System Architecture — Gasha (ጋሻ)

## 1. Repository Structure
```text
gasha/
├── CLAUDE.md
├── schema.sql
├── requirements.txt
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── API.md                   # to be written (endpoint list below)
│   ├── SECURITY_AND_ETHICS.md
│   ├── MILESTONES.md
│   └── DEMO_RUNBOOK.md          # to be written
├── scripts/
│   └── review.py                # CLI for admins: list/approve applications and surveys (demo-friendly)
├── app/
│   ├── main.py                  # FastAPI app, static Mini App/Web mount, webhook & routers
│   ├── config.py                # Environment settings
│   ├── db.py                    # SQLite helper, schema init, wipe (checkpoint + vacuum)
│   ├── security.py              # Rate limiter, Argon2id, Fernet, SHA-256, auth deps, role checks
│   ├── classifier.py            # Rule-based 5-level threat, scam & pre-post risk engine
│   ├── pdf_export.py            # Integrity-hashed evidence PDF & policy/law brief PDF
│   ├── bot/
│   │   ├── handlers.py          # Async handlers, language-first /start, recipe screen, double-PIN unlock, survey menu
│   │   ├── keyboards.py         # Inline menus, disguise gate, triage, Friends Circle, survey buttons
│   │   ├── recipes.py           # Real Habesha recipes (am/om/en) for the disguised front screen
│   │   └── i18n.py              # Amharic, Afaan Oromo, English
│   ├── web/
│   │   └── routes.py            # Proof, Meta OAuth, Responder, Research, Admin, AI helper, PDF
│   └── integrations/
│       └── meta_oauth.py        # Meta OAuth URL, code exchange, publish & hide comment (P2)
├── frontend/                    # React + Vite (plain JavaScript, no TypeScript)
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── miniapp/
│       │   └── PhotoGuard.jsx          # In-memory EXIF strip & green/yellow/red check
│       └── portal/
│           ├── Landing.jsx             # One-page site: promo + "For researchers" section
│           ├── ResearchApply.jsx       # Application form (name, institution, email, message)
│           ├── ResearcherHub.jsx       # Verified login, survey create, owner-only results
│           ├── ResponderPortal.jsx     # Anonymous-first case viewer (P2)
│           └── PublicHub.jsx           # Zero-storage AI helper, Policy PDF, Donate
└── tests/
    ├── test_classifier.py
    ├── test_security.py
    └── test_api.py
```

## 2. Researcher Application & Survey Data Flow
```text
Landing page form ──POST /research/apply──► researcher_applications (status: new)
        │                                         │ notify private admin Telegram chat
        ▼                                         ▼
 Admin verifies (institution, email, ethics) ──approve──► responders (role=researcher, is_verified=1)
                                                              │ one-time password shared out-of-band
                                                              ▼
 Researcher logs in ──POST /research/surveys──► research_surveys (pending_review)
                                                              │ admin checklist review
                                                              ▼
                                                    status = approved
                                                              │
 Bot "Optional surveys" menu (pull-only) ◄───GET /research/surveys/public
        │ user taps Start
        ▼
 POST /research/surveys/{id}/responses ──► research_responses (no user ID, date-only)
                                                              │
 Researcher ──GET /research/surveys/{id}/responses──► owner-only, locked until >= 5 responses
```

## 3. Endpoint List (for `docs/API.md`)
| Method & path | Auth | Notes |
|---|---|---|
| `GET /health` | none | 200 |
| `POST /api/v1/analyze/message` | rate-limited | Rule-based; never logs the body |
| `POST /api/v1/analyze/link` | rate-limited | Safe redirect follow, lookalike, RDAP age, local phishing list (`app/link_tools.py`); never logs the body |
| `POST /api/v1/analyze/deep` | rate-limited, `consent: true` | Optional Gemini deep check (`app/ai/`): redacted ≤1000 chars, enum-only answer, rule level is the floor; never logs the body |
| `POST /api/v1/proof`, `GET /api/v1/proof/export.pdf` | user PIN | 423 on lockout |
| `POST /api/v1/user/wipe` | user PIN | Cascade delete, checkpoint, vacuum |
| `POST /api/v1/research/apply` | public, rate-limited, honeypot | Creates a `new` application |
| `GET/POST /api/v1/admin/applications[/{id}/decision]` | role `admin` | Approve creates researcher account |
| `POST /api/v1/research/login` | researcher | Argon2id, lockout |
| `POST /api/v1/research/surveys` | verified researcher | Creates `pending_review` |
| `POST /api/v1/admin/surveys/{id}/decision` | role `admin` | Approve or reject |
| `GET /api/v1/research/surveys/public` | bot only | Approved surveys; no researcher contact details |
| `POST /api/v1/research/surveys/{id}/responses` | rate-limited, anonymous | No user ID stored |
| `GET /api/v1/research/surveys/{id}/responses` | owner researcher | 403 if not owner; returns locked state below threshold |
| `GET /api/v1/policy/brief.pdf` | public | Policy/law brief |

## 4. Hosting Notes
- The Mini App and Telegram webhook require public HTTPS. Use a tunnel or hosting service.
- Serve the built `frontend/dist` from FastAPI. The Mini App route sends a CSP with `connect-src 'self'`.
- SQLite on free hosting may lose data on restart. That is acceptable for the demo and must be stated honestly.
