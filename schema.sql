-- PalmSense SQLite schema (created automatically by palmsense/storage.py)
-- No raw palm images are stored. Templates are Fernet-encrypted float32 vectors.

CREATE TABLE IF NOT EXISTS users (
    user_id       TEXT PRIMARY KEY,
    email         TEXT,
    password_hash TEXT,
    role          TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user','admin')),
    hand_side     TEXT NOT NULL DEFAULT 'right' CHECK (hand_side IN ('left','right')),
    thumb_side    TEXT,
    n_samples     INTEGER NOT NULL DEFAULT 0,
    consent_at    TEXT NOT NULL,
    created_at    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id       TEXT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    display_name  TEXT DEFAULT '',
    bio           TEXT DEFAULT '',
    avatar        BLOB,
    whatsapp      TEXT DEFAULT '',
    telegram      TEXT DEFAULT '',
    social_links  TEXT DEFAULT '{}',
    theme_pref    TEXT NOT NULL DEFAULT 'system',
    default_lang  TEXT NOT NULL DEFAULT 'en',
    updated_at    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS templates (
    user_id   TEXT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    method    TEXT NOT NULL,
    dim       INTEGER NOT NULL,
    data      BLOB NOT NULL,
    PRIMARY KEY (user_id, method)
);
CREATE TABLE IF NOT EXISTS reading_history (
    reading_id      TEXT PRIMARY KEY,
    user_id         TEXT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    created_at      TEXT NOT NULL,
    left_summary    TEXT,
    right_summary   TEXT,
    differences     TEXT,
    report_markdown TEXT,
    language        TEXT NOT NULL DEFAULT 'en',
    source          TEXT
);
CREATE TABLE IF NOT EXISTS chat_history (
    chat_id     TEXT PRIMARY KEY,
    user_id     TEXT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    question    TEXT NOT NULL,
    answer      TEXT NOT NULL,
    source      TEXT,
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS auth_log (
    attempt_id   TEXT PRIMARY KEY,
    user_id      TEXT NOT NULL,
    timestamp    TEXT NOT NULL,
    method       TEXT,
    score        REAL,
    threshold    REAL,
    score_lines  REAL,
    score_lbp    REAL,
    outcome      TEXT NOT NULL,
    reason       TEXT,
    duration_ms  REAL
);
CREATE TABLE IF NOT EXISTS activity_log (
    event_id   TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL,
    role       TEXT,
    event_type TEXT NOT NULL,
    detail     TEXT,
    timestamp  TEXT NOT NULL
);
