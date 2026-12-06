"""Stage 1: accounts, admin and settings survive a restart on hosting without a permanent disk;
the A–Z list is full right after a restart; settings can come from the code / environment."""
import base64
import gzip
import json

from app import persist
from app.db import Database
from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, post


class FakeGitHub:
    """Stands in for the GitHub contents API (one file)."""

    def __init__(self):
        self.content = None
        self.sha = None
        self.puts = 0

    def __call__(self, method, url, body=None, token=None):
        assert token == "tok" and url.startswith("https://api.github.com/repos/me/backup/contents/")
        if method == "GET":
            if self.content is None:
                return 404, b"{}"
            return 200, json.dumps({"sha": self.sha, "content": self.content}).encode()
        if method == "PUT":
            if self.sha and body.get("sha") != self.sha:
                return 409, b"{}"
            self.puts += 1
            self.content = body["content"]
            self.sha = f"sha{self.puts}"
            return 201, json.dumps({"content": {"sha": self.sha}}).encode()
        raise AssertionError(method)


def _env(monkeypatch):
    monkeypatch.setenv("BACKUP_GITHUB_REPO", "me/backup")
    monkeypatch.setenv("BACKUP_GITHUB_TOKEN", "tok")
    fake = FakeGitHub()
    monkeypatch.setattr(persist, "_http", fake)
    persist._state.update({"last_hash": None, "sha": None})
    return fake


def test_backup_is_encrypted_and_restores_into_an_empty_database(app, tmp_path, monkeypatch):
    fake = _env(monkeypatch)
    url = app.config["DATABASE_URL"]
    db = Database(url)
    db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("adsense_client", "ca-pub-1234567890123456"))
    db.commit()
    db.close()
    assert persist.push_url(url) == "pushed"
    assert persist.push_url(url) == "unchanged"          # nothing changed: no new commit
    assert fake.puts == 1
    blob = base64.b64decode(fake.content)
    assert ADMIN_EMAIL.encode() not in blob and b"ca-pub" not in blob   # encrypted, not readable on GitHub

    # a restart on a free host: brand-new empty database file
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'fresh.db'}"
    dbmod.migrate(fresh)
    persist._state.update({"last_hash": None, "sha": None})
    assert persist.restore_if_empty(fresh) == "restored"
    db = Database(fresh)
    assert db.scalar("SELECT role FROM users WHERE email = ?", (ADMIN_EMAIL,)) == "admin"
    assert db.scalar("SELECT value FROM settings WHERE key = 'adsense_client'") == "ca-pub-1234567890123456"
    db.close()
    assert persist.restore_if_empty(fresh) == "not-needed"   # never overwrites a database that has accounts


def test_an_empty_database_never_replaces_a_good_copy(app, tmp_path, monkeypatch):
    fake = _env(monkeypatch)
    assert persist.push_url(app.config["DATABASE_URL"]) == "pushed"
    from app import db as dbmod
    empty = f"sqlite:///{tmp_path / 'empty.db'}"
    dbmod.migrate(empty)
    assert persist.push_url(empty) == "unchanged"
    assert fake.puts == 1


def test_owner_can_sign_in_after_restart_when_backup_is_on(app, tmp_path, monkeypatch):
    _env(monkeypatch)
    persist.push_url(app.config["DATABASE_URL"])
    from app import create_app
    persist._state.update({"last_hash": None, "sha": None})
    monkeypatch.setattr(persist, "storage_is_persistent", lambda d: False)
    # create_app skips the restore in TESTING mode, so call it the way a real start does
    fresh = f"sqlite:///{tmp_path / 'restart.db'}"
    from app import db as dbmod
    dbmod.migrate(fresh)
    assert persist.restore_if_empty(fresh) == "restored"
    app2 = create_app({"TESTING": True, "DATABASE_URL": fresh, "STORAGE_DIR": str(tmp_path / "s2"),
                       "SITE_URL": "https://surmusic.example", "SESSION_COOKIE_SECURE": False,
                       "RATE_LIMITS_DISABLED": True, "TRUSTED_PROXIES": 0, "RADIO_DEMO": True})
    c = app2.test_client()
    r = post(c, "/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code in (302, 303)
    assert "Incorrect" not in c.get("/login").get_data(as_text=True)


def test_backup_off_without_settings(monkeypatch):
    monkeypatch.delenv("BACKUP_GITHUB_REPO", raising=False)
    monkeypatch.delenv("BACKUP_GITHUB_TOKEN", raising=False)
    assert persist.enabled() is False
    assert persist.restore_if_empty("sqlite:///unused.db") == "off"


def test_storage_persistence_check(monkeypatch, tmp_path):
    monkeypatch.delenv("RENDER", raising=False)
    assert persist.storage_is_persistent(str(tmp_path)) is True        # own computer / VPS
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.setattr("os.path.ismount", lambda p: p == "/")
    assert persist.storage_is_persistent("/data/storage") is False      # Render free: no disk mounted
    monkeypatch.setattr("os.path.ismount", lambda p: p in ("/", "/data"))
    assert persist.storage_is_persistent("/data/storage") is True       # Render paid disk at /data


def test_settings_from_environment_survive_an_empty_database(app, monkeypatch):
    from app import settings
    monkeypatch.setenv("SETTING_ADSENSE_CLIENT", "ca-pub-9999999999999999")
    monkeypatch.setenv("SETTING_ADS_ENABLED", "1")
    monkeypatch.setattr(settings, "_STATIC", None)
    with app.test_request_context("/"):
        s = settings.get_settings()
        assert s["adsense_client"] == "ca-pub-9999999999999999" and settings.ads_active()
    monkeypatch.setattr(settings, "_STATIC", None)


def _bundle(path, n_per_letter):
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        i = 0
        for letter in "ab":
            for k in range(n_per_letter):
                i += 1
                st = {"uuid": f"{i:08d}-0000-0000-0000-000000000000", "name": f"{letter.upper()}Station {k}",
                      "url": "https://example.com/s.mp3", "clicks": k}
                fh.write(json.dumps({"c": 0, "s": st}) + "\n")
        fh.write(json.dumps({"c": 1, "s": {"uuid": "99999999-0000-0000-0000-000000000000", "name": "101 FM",
                                           "url": "https://example.com/1.mp3", "clicks": 5}}) + "\n")


def test_a_to_z_is_full_right_after_a_restart(app, client, tmp_path):
    from app import directory
    bundle = tmp_path / "dir.jsonl.gz"
    _bundle(bundle, 250)
    assert directory.load_bundle(app, str(bundle)) == 501
    assert directory.letter_counts(app) == {"a": 250, "b": 250, "0": 1}
    html = client.get("/stations/a").get_data(as_text=True)
    assert "250 live radio stations" in html and "AStation 249" in html     # most listened first
    assert 'href="/stations/a?page=2"' in html
    page3 = client.get("/stations/a?page=3").get_data(as_text=True)
    assert "AStation 0" in page3
    assert client.get("/stations/a?page=9").status_code == 404
    assert "101 FM" in client.get("/stations/0").get_data(as_text=True)
    assert client.get("/sitemap-stations-1.xml").status_code == 200


def test_failed_refresh_keeps_the_old_list(app, tmp_path, monkeypatch):
    from app import directory, radio
    bundle = tmp_path / "dir.jsonl.gz"
    _bundle(bundle, 1000)
    directory.load_bundle(app, str(bundle))
    with directory._open(app) as conn:                       # make it a week old so a refresh runs
        conn.execute("UPDATE meta SET value = '2020-01-01T00:00:00+00:00' WHERE key = 'done'")

    def broken(path):
        raise radio.RadioError("down")
    monkeypatch.setattr(radio, "_fetch_json", broken)
    directory.refresh(app, pause=0)
    assert directory.count(app) == 2001


class FakeKV:
    def __init__(self):
        self.value = None
        self.puts = 0

    def __call__(self, method, url, data=None, token=None):
        assert token == "cftok" and url.startswith("https://api.cloudflare.com/client/v4/accounts/acc/storage/kv/namespaces/ns/values/")
        if method == "GET":
            return (404, b"{}") if self.value is None else (200, self.value)
        if method == "PUT":
            self.puts += 1
            self.value = data
            return 200, b'{"success":true}'
        raise AssertionError(method)


def test_cloudflare_kv_backup_and_restore(app, tmp_path, monkeypatch):
    for k in ("BACKUP_GITHUB_REPO", "BACKUP_GITHUB_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("BACKUP_CF_ACCOUNT_ID", "acc")
    monkeypatch.setenv("BACKUP_CF_NAMESPACE_ID", "ns")
    monkeypatch.setenv("BACKUP_CF_TOKEN", "cftok")
    kv = FakeKV()
    monkeypatch.setattr(persist, "_kv_http", kv)
    monkeypatch.setattr(persist, "_http", lambda *a, **k: (_ for _ in ()).throw(AssertionError("GitHub must not be used")))
    persist._state.update({"last_hash": None, "sha": None})
    assert persist.backend() == "cloudflare-kv"
    assert persist.push_url(app.config["DATABASE_URL"]) == "pushed"
    assert persist.push_url(app.config["DATABASE_URL"]) == "unchanged" and kv.puts == 1
    assert ADMIN_EMAIL.encode() not in kv.value
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'kvfresh.db'}"
    dbmod.migrate(fresh)
    assert persist.restore_if_empty(fresh) == "restored"
    db = Database(fresh)
    assert db.scalar("SELECT role FROM users WHERE email = ?", (ADMIN_EMAIL,)) == "admin"
    db.close()


def test_backup_is_saved_soon_after_a_change(app, client, monkeypatch):
    monkeypatch.setenv("BACKUP_CF_ACCOUNT_ID", "acc")
    monkeypatch.setenv("BACKUP_CF_NAMESPACE_ID", "ns")
    monkeypatch.setenv("BACKUP_CF_TOKEN", "cftok")
    kv = FakeKV()
    monkeypatch.setattr(persist, "_kv_http", kv)
    persist._state.update({"last_hash": None, "sha": None})
    persist._timer["t"] = None

    class NowTimer:                      # run at once instead of after 15 seconds
        def __init__(self, delay, fn):
            self.fn = fn
            self.daemon = True

        def start(self):
            self.fn()
    monkeypatch.setattr(persist.threading, "Timer", NowTimer)
    post(client, "/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert kv.puts == 1                     # the sign-in POST triggered a save of the (changed) data
    client.get("/")                         # a page view changes nothing and saves nothing
    assert kv.puts == 1


def test_visitor_statistics_survive_a_restart(app, tmp_path, monkeypatch):
    fake = _env(monkeypatch)
    persist._stats_state.update({"sha": None, "last_hash": None})
    url = app.config["DATABASE_URL"]
    db = Database(url)
    db.execute("DELETE FROM events")
    for i in range(3):
        db.execute("INSERT INTO events (kind, visitor_id, path, created_at) VALUES (?, ?, ?, ?)",
                   ("page_view", f"v{i}", "/", "2999-01-01T00:00:00+00:00"))
    db.commit()
    db.close()
    assert persist.push_stats_url(url) == "pushed"
    assert persist.push_stats_url(url) == "unchanged"
    assert b"page_view" not in base64.b64decode(fake.content)                # encrypted
    # an empty table never replaces the good copy
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'stats.db'}"
    dbmod.migrate(fresh)
    assert persist.push_stats_url(fresh) == "unchanged"
    # restart: new empty database, the visitors come back
    persist._stats_state.update({"sha": None, "last_hash": None})
    assert persist.restore_stats_if_empty(fresh) == "restored"
    d2 = Database(fresh)
    assert d2.scalar("SELECT COUNT(*) FROM events") == 3
    assert d2.scalar("SELECT COUNT(DISTINCT visitor_id) FROM events") == 3
    d2.close()
    assert persist.restore_stats_if_empty(fresh) == "not-needed"             # never doubles the numbers
    # the main account copy is untouched by this: it still pushes by itself
    assert persist.push_url(url) == "pushed"


def test_statistics_backup_off_without_settings(monkeypatch):
    monkeypatch.delenv("BACKUP_GITHUB_REPO", raising=False)
    monkeypatch.delenv("BACKUP_GITHUB_TOKEN", raising=False)
    assert persist.restore_stats_if_empty("sqlite:///unused.db") == "off"
    assert persist.push_stats_url("sqlite:///unused.db") == "off"


def test_failed_restore_never_overwrites_the_good_copy(app, tmp_path, monkeypatch):
    """A restore that fails at start (network or Cloudflare late after a wake-up) must not let the new, nearly
    empty database replace the saved copy: that is how social links and settings used to disappear."""
    fake = _env(monkeypatch)
    monkeypatch.setattr(persist.time, "sleep", lambda s: None)
    assert persist.push_url(app.config["DATABASE_URL"]) == "pushed"
    good = fake.content
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'late.db'}"
    dbmod.migrate(fresh)
    d = Database(fresh)
    d.execute("INSERT INTO users (email, password_hash, role, is_active, email_verified, created_at) "
              "VALUES (?, 'x', 'admin', 1, 1, '2026-12-07')", ("new-admin@example.test",))
    d.commit()
    d.close()
    persist._state.update({"last_hash": None, "sha": None, "restore_failed": False})
    real_get = fake.__call__
    calls = {"n": 0}

    def flaky(method, url, body=None, token=None):
        if method == "GET":
            calls["n"] += 1
            return 503, b"{}"
        return real_get(method, url, body, token)

    monkeypatch.setattr(persist, "_http", flaky)
    # empty database + GitHub down: restore fails (after retries) ...
    d = Database(fresh)
    d.execute("DELETE FROM users")
    d.commit()
    d.close()
    assert persist.restore_if_empty(fresh) == "failed" and calls["n"] == 4
    # ... then the admin is created by ADMIN_EMAIL, and the backup loop runs
    d = Database(fresh)
    d.execute("INSERT INTO users (email, password_hash, role, is_active, email_verified, created_at) "
              "VALUES (?, 'x', 'admin', 1, 1, '2026-12-07')", ("new-admin@example.test",))
    d.commit()
    d.close()
    assert persist.push_url(fresh) == "failed"
    assert fake.content == good                          # the good copy is untouched
    persist._state["restore_failed"] = False


def test_failed_statistics_restore_blocks_overwrite_until_old_rows_are_back(app, tmp_path, monkeypatch):
    fake = _env(monkeypatch)
    persist._stats_state.update({"sha": None, "last_hash": None, "restore_failed": False})
    url = app.config["DATABASE_URL"]
    db = Database(url)
    db.execute("DELETE FROM events")
    for i in range(3):
        db.execute("INSERT INTO events (kind, visitor_id, path, created_at) VALUES (?, ?, ?, ?)",
                   ("page_view", f"v{i}", "/", "2999-01-01T00:00:00+00:00"))
    db.commit()
    db.close()
    assert persist.push_stats_url(url) == "pushed"
    good = fake.content
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'stats-late.db'}"
    dbmod.migrate(fresh)
    persist._stats_state["restore_failed"] = True        # what restore_stats_if_empty sets when it cannot read
    d = Database(fresh)
    d.execute("INSERT INTO events (kind, visitor_id, path, created_at) VALUES (?, ?, ?, ?)",
              ("page_view", "new", "/", "2999-06-01T00:00:00+00:00"))
    d.commit()
    d.close()
    # copy unreadable (not Cloudflare in this test, so restore_missing_visits cannot run): nothing is written
    assert persist.push_stats_url(fresh) == "failed"
    assert fake.content == good
    persist._stats_state["restore_failed"] = False


def test_failed_restore_is_retried_by_itself(app, tmp_path, monkeypatch):
    fake = _env(monkeypatch)
    url = app.config["DATABASE_URL"]
    d = Database(url)
    d.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("social_facebook", "https://facebook.com/surmusic"))
    d.commit()
    d.close()
    assert persist.push_url(url) == "pushed"
    good = fake.content
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'retry.db'}"
    dbmod.migrate(fresh)
    d = Database(fresh)
    d.execute("INSERT INTO users (email, password_hash, role, is_active, email_verified, created_at) "
              "VALUES (?, 'x', 'admin', 1, 1, '2026-12-07')", ("boot@example.test",))
    d.commit()
    d.close()
    persist._state.update({"last_hash": None, "sha": None, "restore_failed": True})
    assert persist.push_url(fresh) == "unchanged"          # the retry restored it; nothing new to write
    assert persist._state["restore_failed"] is False
    d = Database(fresh)
    assert d.scalar("SELECT value FROM settings WHERE key = 'social_facebook'") == "https://facebook.com/surmusic"
    assert d.scalar("SELECT COUNT(*) FROM users WHERE email = ?", (ADMIN_EMAIL,)) == 1
    d.close()
    assert fake.content == good


def test_retry_waits_when_people_already_signed_up(app, tmp_path, monkeypatch):
    _env(monkeypatch)
    persist.push_url(app.config["DATABASE_URL"])
    from app import db as dbmod
    fresh = f"sqlite:///{tmp_path / 'busy.db'}"
    dbmod.migrate(fresh)
    d = Database(fresh)
    for i in range(2):
        d.execute("INSERT INTO users (email, password_hash, role, is_active, email_verified, created_at) "
                  "VALUES (?, 'x', 'user', 1, 1, '2026-12-07')", (f"u{i}@example.test",))
    d.commit()
    d.close()
    persist._state["restore_failed"] = True
    assert persist.retry_restore(fresh) == "waiting"
    d = Database(fresh)
    assert d.scalar("SELECT COUNT(*) FROM users") == 2        # nobody's account was touched
    d.close()
    persist._state["restore_failed"] = False
