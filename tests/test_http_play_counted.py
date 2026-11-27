"""A play press on a station whose link is http:// is still counted as a play (the response stays an error)."""
from conftest import api
from app.analytics import get_db


def _plays(app):
    with app.app_context():
        return get_db().scalar("SELECT COUNT(*) FROM events WHERE kind = 'play'") or 0


def test_http_station_press_is_counted(client, app):
    before = _plays(app)
    st = {"uuid": "http-1", "name": "Plain Http FM", "url": "http://example.com/stream", "country": "Pakistan"}
    r = api(client, "POST", "/api/play", {"station": st, "category": "naat"})
    assert r.status_code == 400
    assert _plays(app) == before + 1


def test_https_station_press_is_counted_once(client, app):
    before = _plays(app)
    st = {"uuid": "https-1", "name": "Good Https FM", "url": "https://example.com/stream", "country": "Pakistan"}
    assert api(client, "POST", "/api/play", {"station": st, "category": "naat"}).status_code == 200
    assert _plays(app) == before + 1
