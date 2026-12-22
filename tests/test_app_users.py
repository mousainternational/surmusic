"""The Android app tells which phone and country it is used in; the owner sees it under Admin -> App users."""
import time

from conftest import login
from app.db import Database

PHONE = {"id": "a" * 8 + "-1111-2222-3333-" + "b" * 12, "maker": "samsung", "model": "SM-A155F", "os": "14", "app": "2.5.9",
         "store": "com.android.vending", "region": "PK", "tv": False, "plays": 0, "minutes": 0}
PATH, PAGE = "/api/app/usage", "/admin/app-users"


def rows(app):
    db = Database(app.config["DATABASE_URL"])
    try:
        return [dict(r) for r in db.all("SELECT * FROM app_phones")]
    finally:
        db.close()


def test_a_phone_is_stored_once_and_its_use_is_updated(app, client):
    installed = int(time.time()) - 3 * 86400
    assert client.post(PATH, json=dict(PHONE, installed=installed)).status_code == 200      # no browser session needed
    assert client.post(PATH, json=dict(PHONE, plays=4, minutes=37)).status_code == 200
    r, = rows(app)
    assert (r["phone"], r["country"], r["plays"], r["minutes"], r["days_used"]) == ("Samsung SM-A155F", "PK", 4, 37, 1)
    assert r["installed_at"] < r["last_seen"]
    assert PHONE["id"] not in str(r)                                                        # only a fingerprint is kept
    db = Database(app.config["DATABASE_URL"])
    db.execute("UPDATE app_phones SET last_seen = '2026-01-01T10:00:00+00:00'"); db.commit(); db.close()
    client.post(PATH, json=PHONE)
    assert rows(app)[0]["days_used"] == 2


def test_bad_messages_are_refused_or_cleaned(app, client):
    for bad in (None, [], {}, {"id": "short"}, {"id": 5}):
        assert client.post(PATH, json=bad).status_code == 400
    assert client.post(PATH, json={"id": "c" * 20, "model": "<b>x</b>", "plays": -5, "minutes": "9", "region": "P1",
                                   "installed": 10 ** 15}).status_code == 200
    r, = rows(app)
    assert (r["plays"], r["minutes"], r["country"]) == (0, 0, "")


def test_admin_page_shows_google_play_phones_and_all(app, client):
    client.post(PATH, json=dict(PHONE, plays=4, minutes=37))
    client.post(PATH, json=dict(PHONE, id="d" * 20, model="<b>Infinix</b> X6525", maker="", store="", region="US"))
    assert client.get(PAGE).status_code in (302, 403, 404)                                  # only the owner
    login(client)
    html = client.get(PAGE).get_data(as_text=True)
    assert "Samsung SM-A155F" in html and "Pakistan" in html and "Infinix" not in html
    html = client.get(PAGE + "?store=all").get_data(as_text=True)
    assert "&lt;b&gt;Infinix" in html and "<b>Infinix" not in html and "APK file" in html and "United States" in html


def test_privacy_policy_says_what_the_app_sends(client):
    page = client.get("/privacy").get_data(as_text=True)
    assert "Android app usage" in page
    assert page.count("Android app voice commands") == 1 and "Google AdMob" in page      # the same things as in Google Play's Data safety form
