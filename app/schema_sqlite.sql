-- Sur Music website schema (SQLite). schema_postgres.sql is generated from this file.
CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  display_name TEXT NOT NULL DEFAULT '',
  role TEXT NOT NULL DEFAULT 'user',
  is_active INTEGER NOT NULL DEFAULT 1,
  email_verified INTEGER NOT NULL DEFAULT 0,
  session_version INTEGER NOT NULL DEFAULT 1,
  failed_attempts INTEGER NOT NULL DEFAULT 0,
  locked_until TEXT,
  last_login_at TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS favorites (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  station_uuid TEXT NOT NULL,
  station_json TEXT NOT NULL,
  created_at TEXT NOT NULL,
  UNIQUE (user_id, station_uuid)
);

CREATE TABLE IF NOT EXISTS history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  station_uuid TEXT NOT NULL,
  station_json TEXT NOT NULL,
  played_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_history_user ON history(user_id, played_at);

CREATE TABLE IF NOT EXISTS apps (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  platform TEXT NOT NULL UNIQUE,
  version TEXT NOT NULL DEFAULT '',
  external_url TEXT NOT NULL DEFAULT '',
  file_name TEXT,
  file_original_name TEXT,
  file_size INTEGER NOT NULL DEFAULT 0,
  file_sha256 TEXT,
  scan_status TEXT NOT NULL DEFAULT 'none',
  download_count INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS station_cache (
  cache_key TEXT PRIMARY KEY,
  body TEXT NOT NULL,
  fetched_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plays (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  station_uuid TEXT NOT NULL,
  station_name TEXT NOT NULL,
  category TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_plays_created ON plays(created_at);

CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  subject TEXT NOT NULL,
  body TEXT NOT NULL,
  email_status TEXT NOT NULL DEFAULT 'pending_setup',
  is_read INTEGER NOT NULL DEFAULT 0,
  ip_hash TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  admin_id INTEGER,
  action TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  ip TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rate_limits (
  bucket TEXT PRIMARY KEY,
  hits INTEGER NOT NULL,
  reset_at TEXT NOT NULL
);

-- Visitor analytics (no IP addresses are stored; visitor_id is a one-day keyed hash)
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kind TEXT NOT NULL,
  visitor_id TEXT NOT NULL DEFAULT '',
  user_id INTEGER,
  path TEXT NOT NULL DEFAULT '',
  referrer TEXT NOT NULL DEFAULT '',
  country TEXT NOT NULL DEFAULT '',
  region TEXT NOT NULL DEFAULT '',
  device TEXT NOT NULL DEFAULT '',
  browser TEXT NOT NULL DEFAULT '',
  os TEXT NOT NULL DEFAULT '',
  detail TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_created ON events(created_at);
CREATE INDEX IF NOT EXISTS idx_events_kind ON events(kind, created_at);
CREATE INDEX IF NOT EXISTS idx_events_user ON events(user_id, created_at);

CREATE TABLE IF NOT EXISTS live_sessions (
  session_key TEXT PRIMARY KEY,
  user_id INTEGER,
  station_name TEXT NOT NULL DEFAULT '',
  category TEXT NOT NULL DEFAULT '',
  country TEXT NOT NULL DEFAULT '',
  region TEXT NOT NULL DEFAULT '',
  device TEXT NOT NULL DEFAULT '',
  browser TEXT NOT NULL DEFAULT '',
  started_at TEXT NOT NULL,
  last_seen TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_live_seen ON live_sessions(last_seen);

-- Uploaded images (QR codes, share image) are also kept here, so they survive on hosts without a permanent disk.
CREATE TABLE IF NOT EXISTS media_blobs (
  name TEXT PRIMARY KEY,
  mime TEXT NOT NULL,
  data TEXT NOT NULL,
  created_at TEXT NOT NULL
);

-- Two-step sign-in (authenticator app). secret is encrypted with a key derived from SECRET_KEY.
CREATE TABLE IF NOT EXISTS user_2fa (
  user_id INTEGER PRIMARY KEY,
  secret TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 0,
  recovery_json TEXT NOT NULL DEFAULT '[]',
  last_step BIGINT NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);

-- One Android subscription may be used on one phone at a time (hashes only, no personal data).
CREATE TABLE IF NOT EXISTS app_licenses (
  token_hash TEXT PRIMARY KEY,
  install_hash TEXT NOT NULL,
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL
);

-- Phones that use the Android app (random number per install, hashed; no names, no IP addresses)
CREATE TABLE IF NOT EXISTS app_phones (
  install_hash TEXT PRIMARY KEY,
  phone TEXT NOT NULL DEFAULT '',
  os TEXT NOT NULL DEFAULT '',
  app_version TEXT NOT NULL DEFAULT '',
  store TEXT NOT NULL DEFAULT '',
  country TEXT NOT NULL DEFAULT '',
  plays INTEGER NOT NULL DEFAULT 0,
  minutes INTEGER NOT NULL DEFAULT 0,
  days_used INTEGER NOT NULL DEFAULT 1,
  installed_at TEXT NOT NULL,
  last_seen TEXT NOT NULL
);

-- App subscription sold directly: one row per payment request (pending -> active / rejected), one phone per account
CREATE TABLE IF NOT EXISTS app_subscriptions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  method TEXT NOT NULL DEFAULT '',
  reference TEXT NOT NULL DEFAULT '',
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  decided_at TEXT,
  expires_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_app_subs_user ON app_subscriptions (user_id, status);

-- Free trial of the app: one row per phone (so a new account or a reinstall on the same phone gets no second trial)
CREATE TABLE IF NOT EXISTS app_trials (
  install_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  started_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_app_trials_user ON app_trials (user_id);

CREATE TABLE IF NOT EXISTS app_devices (
  user_id INTEGER PRIMARY KEY,
  install_hash TEXT NOT NULL,
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  device TEXT NOT NULL DEFAULT '',
  os TEXT NOT NULL DEFAULT ''
);

-- The Android app signs in with e-mail + password and then holds a random token (only its hash is stored here)
CREATE TABLE IF NOT EXISTS app_tokens (
  token_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  install_hash TEXT NOT NULL,
  created_at TEXT NOT NULL,
  last_seen TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_app_tokens_user ON app_tokens (user_id);

CREATE TABLE IF NOT EXISTS reviews (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  rating INTEGER NOT NULL,
  body TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  ip_hash TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reviews_status ON reviews (status, created_at);

CREATE TABLE IF NOT EXISTS station_likes (
  station_uuid TEXT NOT NULL,
  ip_hash TEXT NOT NULL,
  value INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY (station_uuid, ip_hash)
);

CREATE TABLE IF NOT EXISTS digest_optin (
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  token TEXT NOT NULL UNIQUE,
  last_sent TEXT
);
