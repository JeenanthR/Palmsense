"""
storage.py - SQLite database for users, protected templates and the audit log.

Privacy rules implemented here:
  * Only a pseudonymous user ID is stored (no names, no raw palm images).
  * Templates are encrypted with Fernet (AES) before being saved.
  * The audit log stores numbers only: attempt id, user id, time, score, outcome, duration.
  * Deleting a user removes the user row AND the templates (consent withdrawal).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import sqlite3
import uuid
from datetime import datetime

import numpy as np
from cryptography.fernet import Fernet, InvalidToken

from . import config

SCHEMA = """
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
"""


def _key() -> bytes:
    """Encryption key from .env (PALMSENSE_TEMPLATE_KEY) or a local, git-ignored key file."""
    if config.TEMPLATE_KEY:
        return config.TEMPLATE_KEY.encode()
    key_file = config.DATA_DIR / "template.key"
    if not key_file.exists():
        key_file.write_bytes(Fernet.generate_key())
    return key_file.read_bytes().strip()


def _fernet() -> Fernet:
    return Fernet(_key())


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(config.DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    # Migrate older databases that lack password_hash, email, or role
    cols = {r["name"] for r in con.execute("PRAGMA table_info(users)").fetchall()}
    if "password_hash" not in cols:
        con.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
    if "email" not in cols:
        con.execute("ALTER TABLE users ADD COLUMN email TEXT")
    if "role" not in cols:
        con.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
    _ensure_admin_user(con)
    return con


def _ensure_admin_user(con: sqlite3.Connection) -> None:
    """Seed the special admin user from .env if it does not exist yet."""
    admin_pw = config.ADMIN_PASSWORD or config.ADMIN_PIN
    admin_uid = config.ADMIN_USERNAME
    if not admin_uid or not admin_pw:
        return
    row = con.execute("SELECT user_id, role FROM users WHERE user_id=?", (admin_uid,)).fetchone()
    if row is None:
        ts = now()
        con.execute(
            "INSERT INTO users (user_id, email, password_hash, role, hand_side, thumb_side, n_samples, consent_at, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (admin_uid, "", hash_password(admin_pw), "admin", "right", None, 0, ts, ts),
        )
        con.commit()
    elif row["role"] != "admin":
        con.execute("UPDATE users SET role='admin' WHERE user_id=?", (admin_uid,))
        con.commit()


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ------------------------------- passwords --------------------------------- #
_PBKDF2_ITERS = 200_000


def hash_password(password: str) -> str:
    """Hash a password with PBKDF2-HMAC-SHA256 and a random 16-byte salt."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), _PBKDF2_ITERS)
    return f"pbkdf2_sha256${_PBKDF2_ITERS}${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    """Constant-time verification against a stored PBKDF2-HMAC-SHA256 hash."""
    if not stored_hash or not password:
        return False
    try:
        alg, iters_s, salt, hex_dk = stored_hash.split("$", 3)
        if alg != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iters_s))
        return hmac.compare_digest(dk.hex(), hex_dk)
    except (ValueError, TypeError):
        return False


# ------------------------------- users ------------------------------------- #
def user_exists(user_id: str) -> bool:
    with connect() as con:
        return con.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,)).fetchone() is not None


def get_user(user_id: str):
    with connect() as con:
        row = con.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        return dict(row) if row else None


def has_password(user_id: str) -> bool:
    u = get_user(user_id)
    return bool(u and u.get("password_hash"))


def set_user_password(user_id: str, password: str) -> bool:
    pw_hash = hash_password(password)
    with connect() as con:
        cur = con.execute("UPDATE users SET password_hash=? WHERE user_id=?", (pw_hash, user_id))
        return cur.rowcount > 0


def update_user_email(user_id: str, email: str) -> bool:
    with connect() as con:
        cur = con.execute("UPDATE users SET email=? WHERE user_id=?", (email.strip(), user_id))
        return cur.rowcount > 0


def update_user_template(user_id: str, hand_side: str, thumb_side: str, n_samples: int, template: dict) -> None:
    """Save or replace biometric templates for an existing user (e.g., admin enrolling biometrics)."""
    f = _fernet()
    with connect() as con:
        con.execute("UPDATE users SET hand_side=?, thumb_side=?, n_samples=? WHERE user_id=?",
                    (hand_side, thumb_side, n_samples, user_id))
        con.execute("DELETE FROM templates WHERE user_id=?", (user_id,))
        for method, vec in template.items():
            blob = f.encrypt(np.asarray(vec, np.float32).tobytes())
            con.execute("INSERT INTO templates VALUES (?,?,?,?)", (user_id, method, len(vec), blob))


def list_users() -> list[dict]:
    with connect() as con:
        rows = con.execute(
            "SELECT user_id, email, role, hand_side, thumb_side, n_samples, consent_at, created_at, "
            "CASE WHEN password_hash IS NOT NULL AND password_hash != '' THEN 1 ELSE 0 END AS has_password "
            "FROM users ORDER BY created_at DESC"
        )
        return [dict(r) for r in rows]


def save_enrollment(user_id: str, hand_side: str, thumb_side: str, n_samples: int,
                    template: dict, password: str | None = None,
                    email: str | None = None, role: str = "user") -> None:
    f = _fernet()
    ts = now()
    pw_hash = hash_password(password) if password else None
    clean_email = (email or "").strip()
    with connect() as con:
        con.execute("INSERT INTO users (user_id, email, password_hash, role, hand_side, thumb_side, n_samples, consent_at, created_at) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (user_id, clean_email, pw_hash, role, hand_side, thumb_side, n_samples, ts, ts))
        for method, vec in template.items():
            blob = f.encrypt(np.asarray(vec, np.float32).tobytes())
            con.execute("INSERT INTO templates VALUES (?,?,?,?)", (user_id, method, len(vec), blob))


def authenticate_password(user_id: str, password: str) -> tuple[bool, str]:
    """Verify a user's password and record the attempt in auth_log."""
    user = get_user(user_id) if user_id else None
    if user is None:
        log_attempt(user_id or "(empty)", "Authentication Failed", "Unknown user ID", method="password")
        return False, f"Unknown user ID '{user_id}'. Please sign up first."
    if not user.get("password_hash"):
        log_attempt(user_id, "Authentication Failed", "No password set for account", method="password")
        return False, f"Account '{user_id}' was enrolled without a password. Sign in with Palm Biometrics instead."
    if verify_password(password, user["password_hash"]):
        log_attempt(user_id, "Authentication Successful", "", method="password")
        return True, f"Welcome back, {user_id}!"
    log_attempt(user_id, "Authentication Failed", "Incorrect password", method="password")
    return False, "Incorrect password. Please try again."


def load_template(user_id: str) -> dict | None:
    f = _fernet()
    with connect() as con:
        rows = con.execute("SELECT method, data FROM templates WHERE user_id=?", (user_id,)).fetchall()
    if not rows:
        return None
    try:
        return {r["method"]: np.frombuffer(f.decrypt(r["data"]), np.float32) for r in rows}
    except InvalidToken:
        raise RuntimeError("Template could not be decrypted (encryption key changed).")


def delete_user(user_id: str) -> bool:
    with connect() as con:
        cur = con.execute("DELETE FROM users WHERE user_id=?", (user_id,))
        con.execute("DELETE FROM templates WHERE user_id=?", (user_id,))
        return cur.rowcount > 0


# ------------------------------- audit log --------------------------------- #
def log_attempt(user_id, outcome, reason="", method=None, score=None, threshold=None,
                score_lines=None, score_lbp=None, duration_ms=None) -> str:
    attempt_id = "A-" + uuid.uuid4().hex[:8].upper()
    with connect() as con:
        con.execute("INSERT INTO auth_log VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (attempt_id, user_id, now(), method, score, threshold,
                     score_lines, score_lbp, outcome, reason, duration_ms))
    return attempt_id


def read_log(limit: int = 500) -> list[dict]:
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM auth_log ORDER BY timestamp DESC LIMIT ?", (limit,))]


def clear_log() -> None:
    with connect() as con:
        con.execute("DELETE FROM auth_log")


# ------------------------------ activity log ------------------------------- #
def log_activity(user_id: str, event_type: str, detail: str = "", role: str | None = None) -> str:
    """Record a user or guest action (login, logout, signup, reading, email_report, chat, etc.)."""
    event_id = "E-" + uuid.uuid4().hex[:8].upper()
    with connect() as con:
        con.execute(
            "INSERT INTO activity_log (event_id, user_id, role, event_type, detail, timestamp) VALUES (?,?,?,?,?,?)",
            (event_id, user_id, role or "", event_type, detail, now()),
        )
    return event_id


def read_activity(limit: int = 500) -> list[dict]:
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM activity_log ORDER BY timestamp DESC LIMIT ?", (limit,))]


def clear_activity() -> None:
    with connect() as con:
        con.execute("DELETE FROM activity_log")


def read_user_activity(user_id: str, limit: int = 100) -> list[dict]:
    """Return activity events ONLY for the given user_id (strictly user-scoped)."""
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT event_id, event_type, detail, timestamp FROM activity_log "
            "WHERE user_id=? ORDER BY timestamp DESC LIMIT ?",
            (user_id, limit),
        )]


def update_user_role(user_id: str, role: str) -> bool:
    if role not in ("user", "admin"):
        return False
    with connect() as con:
        cur = con.execute("UPDATE users SET role=? WHERE user_id=?", (role, user_id))
        return cur.rowcount > 0


# ------------------------------ user profiles ------------------------------ #
def get_profile(user_id: str) -> dict:
    """Return a user's profile dict with safe defaults if no row exists yet."""
    default = {
        "user_id": user_id,
        "display_name": "",
        "bio": "",
        "avatar": None,
        "whatsapp": "",
        "telegram": "",
        "social_links": {},
        "theme_pref": "system",
        "default_lang": "en",
        "updated_at": "",
    }
    with connect() as con:
        row = con.execute("SELECT * FROM user_profiles WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        return default
    d = dict(row)
    try:
        d["social_links"] = json.loads(d.get("social_links") or "{}")
    except (json.JSONDecodeError, TypeError):
        d["social_links"] = {}
    return {**default, **d}


def upsert_profile(
    user_id: str,
    *,
    display_name: str | None = None,
    bio: str | None = None,
    avatar: bytes | None = None,
    clear_avatar: bool = False,
    whatsapp: str | None = None,
    telegram: str | None = None,
    social_links: dict | None = None,
    theme_pref: str | None = None,
    default_lang: str | None = None,
) -> None:
    cur = get_profile(user_id)
    new_avatar = None if clear_avatar else (avatar if avatar is not None else cur["avatar"])
    new_social = json.dumps(social_links if social_links is not None else cur["social_links"])
    vals = (
        user_id,
        (display_name if display_name is not None else cur["display_name"]).strip(),
        (bio if bio is not None else cur["bio"]).strip(),
        new_avatar,
        (whatsapp if whatsapp is not None else cur["whatsapp"]).strip(),
        (telegram if telegram is not None else cur["telegram"]).strip(),
        new_social,
        theme_pref if theme_pref in ("system", "dark", "light") else cur["theme_pref"],
        default_lang if default_lang in ("en", "si", "ta") else cur["default_lang"],
        now(),
    )
    with connect() as con:
        con.execute(
            """
            INSERT INTO user_profiles
                (user_id, display_name, bio, avatar, whatsapp, telegram, social_links, theme_pref, default_lang, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET
                display_name=excluded.display_name,
                bio=excluded.bio,
                avatar=excluded.avatar,
                whatsapp=excluded.whatsapp,
                telegram=excluded.telegram,
                social_links=excluded.social_links,
                theme_pref=excluded.theme_pref,
                default_lang=excluded.default_lang,
                updated_at=excluded.updated_at
            """,
            vals,
        )


# ------------------------------ reading history ---------------------------- #
def save_reading(
    user_id: str,
    left_summary: dict,
    right_summary: dict,
    differences: list[str],
    report_markdown: str,
    language: str,
    source: str,
) -> str:
    rid = "R-" + uuid.uuid4().hex[:8].upper()
    with connect() as con:
        con.execute(
            "INSERT INTO reading_history "
            "(reading_id, user_id, created_at, left_summary, right_summary, differences, report_markdown, language, source) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (
                rid,
                user_id,
                now(),
                json.dumps(left_summary),
                json.dumps(right_summary),
                json.dumps(differences),
                report_markdown,
                language,
                source,
            ),
        )
    return rid


def get_user_readings(user_id: str, limit: int = 50) -> list[dict]:
    with connect() as con:
        rows = con.execute(
            "SELECT * FROM reading_history WHERE user_id=? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        for k in ("left_summary", "right_summary", "differences"):
            try:
                d[k] = json.loads(d[k] or "{}")
            except (json.JSONDecodeError, TypeError):
                pass
        out.append(d)
    return out


def delete_user_readings(user_id: str) -> None:
    with connect() as con:
        con.execute("DELETE FROM reading_history WHERE user_id=?", (user_id,))


# ------------------------------ chat history ------------------------------- #
def save_chat(user_id: str, question: str, answer: str, source: str) -> str:
    cid = "C-" + uuid.uuid4().hex[:8].upper()
    with connect() as con:
        con.execute(
            "INSERT INTO chat_history (chat_id, user_id, question, answer, source, created_at) VALUES (?,?,?,?,?,?)",
            (cid, user_id, question, answer, source, now()),
        )
    return cid


def get_user_chats(user_id: str, limit: int = 100) -> list[dict]:
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM chat_history WHERE user_id=? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        )]


def delete_user_chats(user_id: str) -> None:
    with connect() as con:
        con.execute("DELETE FROM chat_history WHERE user_id=?", (user_id,))


def export_user_data(user_id: str) -> dict:
    """Export only the requesting user's own data (no biometric blobs, no other users)."""
    user = get_user(user_id) or {}
    user_safe = {k: v for k, v in user.items() if k != "password_hash"}
    prof = get_profile(user_id)
    prof_safe = {k: v for k, v in prof.items() if k != "avatar"}
    return {
        "account": user_safe,
        "profile": prof_safe,
        "readings": get_user_readings(user_id, limit=200),
        "chats": get_user_chats(user_id, limit=500),
        "activity": read_user_activity(user_id, limit=500),
    }


def db_stats() -> dict:
    """Admin-only aggregate counts (never exposes raw images or templates)."""
    with connect() as con:
        return {
            "users": con.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "readings": con.execute("SELECT COUNT(*) FROM reading_history").fetchone()[0],
            "chats": con.execute("SELECT COUNT(*) FROM chat_history").fetchone()[0],
            "auth_attempts": con.execute("SELECT COUNT(*) FROM auth_log").fetchone()[0],
            "activity_events": con.execute("SELECT COUNT(*) FROM activity_log").fetchone()[0],
            "db_size_kb": round(config.DB_PATH.stat().st_size / 1024, 1) if config.DB_PATH.exists() else 0.0,
        }
