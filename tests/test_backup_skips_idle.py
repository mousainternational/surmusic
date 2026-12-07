"""The backup loops must not read the whole database from Neon when nothing was written (free transfer limit)."""
import pytest

from app import persist
from app.db import WRITE_COUNTS, Database


class _StopLoop(Exception):
    pass


def _start_with_fake_threads(app, monkeypatch):
    monkeypatch.setenv("BACKUP_CF_ACCOUNT_ID", "acc")
    monkeypatch.setenv("BACKUP_CF_NAMESPACE_ID", "ns")
    monkeypatch.setenv("BACKUP_CF_TOKEN", "test-token")
    monkeypatch.setitem(persist._state, "started", False)
    monkeypatch.setitem(persist._state, "seen_writes", None)
    monkeypatch.setitem(persist._stats_state, "seen_writes", None)
    monkeypatch.setattr(persist, "enabled", lambda: True)
    app.config["TESTING"] = False
    targets = []

    class FakeThread:
        def __init__(self, target, name=None, daemon=None):
            targets.append(target)

        def start(self):
            pass

    monkeypatch.setattr(persist.threading, "Thread", FakeThread)
    persist.start(app)
    return targets


def test_main_backup_reads_neon_only_after_a_write(app, monkeypatch):
    targets = _start_with_fake_threads(app, monkeypatch)
    calls = []
    monkeypatch.setattr(persist, "push_url", lambda url, force=False: calls.append(url) or "pushed")
    sleeps = []

    def fake_sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 3:                      # second pass skipped (nothing written); now a settings change
            WRITE_COUNTS["other"] += 1
        if len(sleeps) == 5:
            raise _StopLoop()

    monkeypatch.setattr(persist.time, "sleep", fake_sleep)
    with pytest.raises(_StopLoop):
        targets[0]()

    # pass 1 (first start) reads; pass 2 skipped (no write); pass 3 reads after the write; pass 4 skipped
    assert len(calls) == 2


def test_visitor_copy_reads_neon_only_after_a_visit(app, monkeypatch):
    targets = _start_with_fake_threads(app, monkeypatch)
    calls = []
    monkeypatch.setattr(persist, "push_stats_url", lambda url, force=False: calls.append(url) or "pushed")
    sleeps = []

    def fake_sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 3:
            raise _StopLoop()

    monkeypatch.setattr(persist.time, "sleep", fake_sleep)
    with pytest.raises(_StopLoop):
        targets[1]()

    assert len(calls) == 1                         # first pass reads; the next two see no new visits


def test_write_counter_separates_visits_from_other_changes(app):
    url = app.config["DATABASE_URL"]
    db = Database(url)
    before = dict(WRITE_COUNTS)
    db.all("SELECT COUNT(*) AS n FROM events")
    assert WRITE_COUNTS == before                  # reads do not count
    db.execute("INSERT INTO events (kind, created_at) VALUES (?, ?)", ("play", "2026-12-07T09:00:00+00:00"))
    assert WRITE_COUNTS["events"] == before["events"] + 1
    assert WRITE_COUNTS["other"] == before["other"]
    db.execute("UPDATE settings SET value = ? WHERE key = ?", ("x", "no-such-key"))
    assert WRITE_COUNTS["other"] == before["other"] + 1
    db.rollback()
    db.close()


def test_pending_restore_is_retried_even_when_idle(app, monkeypatch):
    targets = _start_with_fake_threads(app, monkeypatch)
    monkeypatch.setitem(persist._state, "restore_failed", True)
    calls = []
    monkeypatch.setattr(persist, "push_url", lambda url, force=False: calls.append(url) or "unchanged")
    sleeps = []

    def fake_sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 3:
            raise _StopLoop()

    monkeypatch.setattr(persist.time, "sleep", fake_sleep)
    with pytest.raises(_StopLoop):
        targets[0]()

    assert len(calls) == 2                         # no writes, but the restore is still tried on every pass
