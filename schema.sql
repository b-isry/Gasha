PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA secure_delete = ON; -- /wipe must also run: PRAGMA wal_checkpoint(TRUNCATE); VACUUM;

-- A user row exists only after she opts into the Proof Box or Friends Circle.
-- pin_hash is NULL until she sets a PIN. Basic analysis needs no account.
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    telegram_user_id TEXT UNIQUE NOT NULL,
    language TEXT NOT NULL DEFAULT 'en',
    pin_hash TEXT,
    decoy_pin_hash TEXT,
    auto_buffer_enabled INTEGER NOT NULL DEFAULT 0,
    failed_pin_attempts INTEGER NOT NULL DEFAULT 0,
    pin_locked_until TEXT,
    created_at TEXT NOT NULL
);

-- evidence_hash proves integrity only if she keeps the original screenshot/text.
-- The PDF must say this plainly and must not claim the content is "verified".
CREATE TABLE IF NOT EXISTS proof_items (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    threat_level INTEGER NOT NULL,
    category TEXT NOT NULL,
    redacted_summary TEXT NOT NULL,
    evidence_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- friend_telegram_id_enc is Fernet-encrypted.
CREATE TABLE IF NOT EXISTS friends_circle (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    friend_label TEXT NOT NULL,
    friend_telegram_id_enc TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- role: 'responder' | 'researcher' | 'admin'. password_hash is Argon2id.
-- Researcher accounts are created only by an admin after an application is approved.
CREATE TABLE IF NOT EXISTS responders (
    id TEXT PRIMARY KEY,
    role TEXT NOT NULL CHECK (role IN ('responder', 'researcher', 'admin')),
    organization_label TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    is_verified INTEGER NOT NULL DEFAULT 0,
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

-- Filled by the landing-page "For researchers" form (public, rate-limited, honeypot).
-- Reviewed manually by an admin. Approval creates a researcher row in `responders`.
CREATE TABLE IF NOT EXISTS researcher_applications (
    id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL,
    institution TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'approved', 'rejected')),
    reviewed_by TEXT,
    reviewed_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (reviewed_by) REFERENCES responders(id)
);

-- Survey lifecycle: pending_review -> approved (visible in bot menu) | rejected | closed.
-- A survey may be offered to users only when status = 'approved'.
CREATE TABLE IF NOT EXISTS research_surveys (
    id TEXT PRIMARY KEY,
    researcher_id TEXT NOT NULL,
    title TEXT NOT NULL,
    purpose_summary TEXT NOT NULL,
    consent_text TEXT NOT NULL,
    estimated_minutes INTEGER NOT NULL DEFAULT 5,
    ethics_ref TEXT,
    questions_json TEXT NOT NULL,
    min_results_threshold INTEGER NOT NULL DEFAULT 5,
    status TEXT NOT NULL DEFAULT 'pending_review'
        CHECK (status IN ('pending_review', 'approved', 'rejected', 'closed')),
    reviewed_by TEXT,
    reviewed_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (researcher_id) REFERENCES responders(id),
    FOREIGN KEY (reviewed_by) REFERENCES responders(id)
);

-- No user or Telegram ID. submitted_day is date-only (YYYY-MM-DD) to prevent timing linkage.
CREATE TABLE IF NOT EXISTS research_responses (
    id TEXT PRIMARY KEY,
    survey_id TEXT NOT NULL,
    answers_json TEXT NOT NULL,
    submitted_day TEXT NOT NULL,
    FOREIGN KEY (survey_id) REFERENCES research_surveys(id) ON DELETE CASCADE
);

-- Recipes she adds behind the double-PIN step on the disguised recipe screen.
-- body_enc is Fernet-encrypted (dish name on the first line). Deleted with the user.
CREATE TABLE IF NOT EXISTS recipes (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    body_enc TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS meta_connections (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    platform TEXT NOT NULL,
    encrypted_token TEXT NOT NULL,
    expires_at TEXT,
    revoked_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- scope_key must be a hash (never a raw Telegram ID or IP). Purge old windows regularly.
CREATE TABLE IF NOT EXISTS rate_limits (
    scope_key TEXT PRIMARY KEY,
    window_start TEXT NOT NULL,
    request_count INTEGER NOT NULL DEFAULT 0
);

-- M13 social triage: counts only. No user, chat, page, comment ID or text.
-- day is date-only. source: 'telegram_group' | 'facebook_page'.
-- action: 'removed' | 'queued' | 'hidden' | 'kept' | 'expired'.
CREATE TABLE IF NOT EXISTS triage_counts (
    day TEXT NOT NULL,
    source TEXT NOT NULL,
    category TEXT NOT NULL,
    action TEXT NOT NULL,
    n INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, source, category, action)
);

-- Support services (shelters, child protection, legal aid). They apply with a name, work
-- email and documents; a Gasha admin approves them by hand before they can sign in.
CREATE TABLE IF NOT EXISTS service_orgs (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'approved', 'rejected', 'suspended')),
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT,
    reviewed_at TEXT,
    created_at TEXT NOT NULL
);

-- Verification documents, Fernet-encrypted. Read only by an admin through the review CLI.
CREATE TABLE IF NOT EXISTS service_documents (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    mime TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    data_enc BLOB NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (org_id) REFERENCES service_orgs(id) ON DELETE CASCADE
);

-- A report she sends from the bot to one service. Not linked to `users` (no account needed).
-- tg_key is a keyed hash (to find her own cases); chat_id_enc is Fernet-encrypted (to deliver
-- replies). The service never sees either. Deleted 30 days after the case closes, or at /wipe.
CREATE TABLE IF NOT EXISTS service_cases (
    id TEXT PRIMARY KEY,
    case_code TEXT UNIQUE NOT NULL,
    org_id TEXT NOT NULL,
    tg_key TEXT NOT NULL,
    chat_id_enc TEXT,
    language TEXT NOT NULL DEFAULT 'en',
    level INTEGER NOT NULL DEFAULT 0,
    category TEXT NOT NULL,
    flags TEXT NOT NULL DEFAULT '',
    about_child INTEGER NOT NULL DEFAULT 0,
    evidence_hash TEXT,
    contact_enc TEXT,
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'open', 'closed')),
    closed_by TEXT CHECK (closed_by IN ('her', 'service')),
    is_demo INTEGER NOT NULL DEFAULT 0,
    last_activity_at TEXT NOT NULL,
    closed_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (org_id) REFERENCES service_orgs(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_service_cases_org ON service_cases(org_id, status);
CREATE INDEX IF NOT EXISTS idx_service_cases_tg ON service_cases(tg_key);

-- Thread messages, text only (no images), Fernet-encrypted.
CREATE TABLE IF NOT EXISTS service_messages (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    sender TEXT NOT NULL CHECK (sender IN ('her', 'service', 'system')),
    body_enc TEXT NOT NULL,
    delivered INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    FOREIGN KEY (case_id) REFERENCES service_cases(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_service_messages_case ON service_messages(case_id, created_at);

-- Every view, reply, contact offer and close by a service. Never holds message text.
-- Kept after a case is purged (it holds only the case code, the action and the time).
CREATE TABLE IF NOT EXISTS service_audit (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL,
    case_code TEXT NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('view', 'reply', 'offer_contact', 'close')),
    created_at TEXT NOT NULL,
    FOREIGN KEY (org_id) REFERENCES service_orgs(id) ON DELETE CASCADE
);
