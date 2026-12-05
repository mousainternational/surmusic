from app import persist
from app.db import Database


def test_restore_visits_adds_only_older_events(app, monkeypatch):
    url = app.config["DATABASE_URL"]
    db = Database(url)
    db.execute("INSERT INTO events (kind, created_at) VALUES (?, ?)", ("play", "2026-12-05T09:00:00+00:00"))
    db.commit()
    saved = {"format": persist.STATS_FORMAT, "events": [
        {"kind": "play", "created_at": "2026-12-04T10:00:00+00:00"},
        {"kind": "page_view", "created_at": "2026-12-04T11:00:00+00:00"},
        {"kind": "play", "created_at": "2026-12-05T10:00:00+00:00"},   # newer than the oldest row now: already there
    ]}
    import json
    blob = persist.seal(json.dumps(saved).encode("utf-8"))
    monkeypatch.setattr(persist, "enabled", lambda: True)
    monkeypatch.setattr(persist, "_kv_on", lambda: True)
    monkeypatch.setenv("BACKUP_CF_TOKEN", "test-token")
    monkeypatch.setenv("BACKUP_CF_ACCOUNT_ID", "acc")
    monkeypatch.setenv("BACKUP_CF_NAMESPACE_ID", "ns")
    monkeypatch.setattr(persist, "_kv_http", lambda method, u, data=None, token=None: (200, blob))

    status, n = persist.restore_missing_visits(url)

    assert status == "restored"
    assert n == 2
    assert Database(url).scalar("SELECT COUNT(*) FROM events") == 3
