import pytest

from app import persist


class _StopLoop(Exception):
    pass


def test_visitor_stats_copy_runs_every_5_minutes_on_cloudflare(app, monkeypatch):
    monkeypatch.setenv("BACKUP_CF_ACCOUNT_ID", "acc")
    monkeypatch.setenv("BACKUP_CF_NAMESPACE_ID", "ns")
    monkeypatch.setenv("BACKUP_CF_TOKEN", "test-token")
    monkeypatch.delenv("STATS_BACKUP_MINUTES", raising=False)
    monkeypatch.setitem(persist._state, "started", False)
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

    sleeps = []

    def fake_sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 2:
            raise _StopLoop()

    monkeypatch.setattr(persist.time, "sleep", fake_sleep)
    monkeypatch.setattr(persist, "push_stats_url", lambda url, force=False: "unchanged")
    with pytest.raises(_StopLoop):
        targets[1]()

    assert sleeps[1] == 5 * 60
