"""Google Search Console in the admin panel. Google itself is faked: no request leaves the test."""
import re
from urllib.parse import parse_qs, urlparse

import pytest

from app import gsc
from app.db import Database

from conftest import ADMIN_EMAIL, ADMIN_PASSWORD, post

SECRET, REFRESH, ACCESS = "test-client-secret-XYZ", "refresh-token-XYZ", "access-token-XYZ"


@pytest.fixture
def google(app, monkeypatch):
    app.config["GOOGLE_CLIENT_SECRET"] = SECRET
    calls = {"token": {"access_token": ACCESS, "refresh_token": REFRESH, "scope": gsc.SCOPE}, "status": 200, "log": []}

    def fake(url, form=None, body=None, token=None):
        calls["log"].append((url, form, body))
        if url == gsc.TOKEN_URL:
            return calls["status"], calls["token"]
        assert token == ACCESS
        if url.endswith("/sites"):
            return 200, {"siteEntry": [{"siteUrl": "https://other.example/", "permissionLevel": "siteOwner"},
                                       {"siteUrl": "sc-domain:surmusic.example", "permissionLevel": "siteOwner"},
                                       {"siteUrl": "https://no.example/", "permissionLevel": "siteUnverifiedUser"}]}
        dims = (body or {}).get("dimensions")
        return 200, {"rows": [{"keys": ["live radio" if dims == ["query"] else "/p"] if dims else [],
                               "clicks": 12, "impressions": 340, "ctr": 0.0353, "position": 8.44}]}
    monkeypatch.setattr(gsc, "_http", fake)
    return calls


def login(client):
    assert post(client, "/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}).status_code == 302


def start(client):
    r = client.get("/admin/search-console/connect")
    return parse_qs(urlparse(r.headers["Location"]).query)


def test_only_the_admin_gets_in(client, google):
    for path in ("/", "/connect", "/callback?code=x&state=y"):
        r = client.get("/admin/search-console" + path)
        assert r.status_code == 302 and "/login" in r.headers["Location"]
    assert not google["log"]


def test_connect_and_show_numbers(app, client, google):
    login(client)
    q = start(client)
    assert q["redirect_uri"] == ["https://surmusic.example/admin/search-console/callback"]
    assert q["scope"] == [gsc.SCOPE] and q["access_type"] == ["offline"] and q["code_challenge_method"] == ["S256"]
    client.get("/admin/search-console/callback", query_string={"code": "abc", "state": q["state"][0]})
    form = google["log"][0][1]
    assert form["code"] == "abc" and form["code_verifier"] and form["redirect_uri"] == q["redirect_uri"][0]
    html = client.get("/admin/search-console/").get_data(as_text=True)
    assert "live radio" in html and "340" in html and "3.5%" in html
    assert re.search(r'value="sc-domain:surmusic.example" selected', html) and "no.example" not in html
    for hidden in (SECRET, REFRESH, ACCESS):
        assert hidden not in html
    db = Database(app.config["DATABASE_URL"])
    stored = " ".join(r["value"] for r in db.all("SELECT value FROM settings"))
    db.close()
    assert REFRESH not in stored and SECRET not in stored


def test_wrong_or_reused_state_is_refused(client, google):
    login(client)
    q = start(client)
    client.get("/admin/search-console/callback?code=abc&state=wrong")
    client.get("/admin/search-console/callback", query_string={"code": "abc", "state": q["state"][0]})
    assert not google["log"]


def test_missing_scope_is_not_saved(client, google):
    login(client)
    google["token"] = dict(google["token"], scope="openid")
    q = start(client)
    client.get("/admin/search-console/callback", query_string={"code": "abc", "state": q["state"][0]})
    assert "Connect Google Search Console</a>" in client.get("/admin/search-console/").get_data(as_text=True)


def test_ended_permission_and_disconnect(client, google):
    login(client)
    q = start(client)
    client.get("/admin/search-console/callback", query_string={"code": "abc", "state": q["state"][0]})
    google["status"], google["token"] = 400, {"error": "invalid_grant"}
    assert "permission has ended" in client.get("/admin/search-console/").get_data(as_text=True)
    post(client, "/admin/search-console/disconnect", page="/admin/search-console/")
    assert "Connect Google Search Console</a>" in client.get("/admin/search-console/").get_data(as_text=True)


def test_without_the_secret_nothing_starts(app, client):
    app.config["GOOGLE_CLIENT_SECRET"] = ""
    login(client)
    assert client.get("/admin/search-console/connect").headers["Location"].endswith("/admin/search-console/")
    assert "Not set up yet" in client.get("/admin/search-console/").get_data(as_text=True)
