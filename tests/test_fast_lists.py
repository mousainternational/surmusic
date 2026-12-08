import json
import threading
import time

from app import radio
from app.db import get_db


def test_old_list_is_shown_at_once_and_refreshed_behind(app, monkeypatch):
    gate = threading.Event()
    built = []

    def slow_build(slug):
        gate.wait(5)
        built.append(slug)
        return [{"uuid": "new", "name": "New"}]

    monkeypatch.setattr(radio, "_build_genre", slow_build)
    monkeypatch.setattr(radio, "_refreshed", {})
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM station_cache")
        db.execute("INSERT INTO station_cache (cache_key, body, fetched_at) VALUES (?, ?, ?)",
                   ("genre:quran", json.dumps([{"uuid": "old", "name": "Old"}]), "2000-01-01T00:00:00+00:00"))
        db.commit()
        assert radio._genre_stations("quran")[0]["uuid"] == "old"     # no waiting
        gate.set()
        for _ in range(50):
            time.sleep(0.1)
            if radio._genre_stations("quran")[0]["uuid"] == "new":
                break
        assert radio._genre_stations("quran")[0]["uuid"] == "new" and built == ["quran"]


def test_old_podcast_list_is_shown_at_once(app, monkeypatch):
    from app import podcasts
    gate = threading.Event()

    def slow_build(slug):
        gate.wait(5)
        return [{"id": "2", "name": "New"}]

    monkeypatch.setattr(podcasts, "_build", slow_build)
    monkeypatch.setattr(podcasts, "_cat", {"top-pk": (0, [{"id": "1", "name": "Old"}])})
    monkeypatch.setattr(podcasts, "_building", set())
    assert podcasts.category("top-pk")[0]["name"] == "Old"          # no waiting
    gate.set()
    for _ in range(50):
        time.sleep(0.1)
        if podcasts.category("top-pk")[0]["name"] == "New":
            break
    assert podcasts.category("top-pk")[0]["name"] == "New"
