import json
import re

import pytest

from conftest import STATION, api, csrf, login, post

PAGES = ["/", "/bollywood", "/lollywood", "/hollywood", "/search", "/search?q=lahore", "/favorites", "/download",
         "/donate", "/about", "/contact", "/faq", "/privacy", "/terms", "/disclaimer", "/donation-disclaimer",
         "/cookies", "/login", "/signup", "/forgot"]


def test_pages_render(client):
    for p in PAGES:
        r = client.get(p)
        assert r.status_code == 200, p
        assert b"Mousa International Software House" in r.data, p  # MISH branding on every page


def test_404(client):
    r = client.get("/nope")
    assert r.status_code == 404 and b"Page not found" in r.data


def test_station_lists_rendered_on_server(client):
    html = client.get("/lollywood").get_data(as_text=True)
    assert "Lahore Sur FM" in html and 'data-station="' in html
    assert "Lollywood &amp; Pakistani Radio" in html


def test_security_headers_and_nonce(client):
    r = client.get("/")
    csp = r.headers["Content-Security-Policy"]
    nonce = re.search(r"'nonce-([^']+)'", csp).group(1)
    assert "frame-ancestors 'none'" in csp and "object-src 'none'" in csp
    assert r.headers["X-Frame-Options"] == "DENY" and r.headers["X-Content-Type-Options"] == "nosniff"
    html = r.get_data(as_text=True)
    for tag in re.findall(r"<script(?![^>]*application/ld\+json)[^>]*>", html):
        assert f'nonce="{nonce}"' in tag, tag
    assert client.get("/").headers["Content-Security-Policy"] != csp  # fresh nonce per request


def test_no_inline_handlers_or_styles(client):
    for p in PAGES:
        html = client.get(p).get_data(as_text=True)
        assert " style=" not in html, p
        assert "onclick=" not in html and "onerror=" not in html, p


def test_seo(client):
    html = client.get("/").get_data(as_text=True)
    assert '<link rel="canonical" href="https://surmusic.example/">' in html
    types = {json.loads(b)["@type"] for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)}
    assert {"WebSite", "WebApplication", "Organization"} <= types
    faq = client.get("/faq").get_data(as_text=True)
    assert '"FAQPage"' in faq
    titles = set()
    for p in ["/", "/bollywood", "/lollywood", "/hollywood", "/download", "/donate", "/about", "/contact", "/faq",
              "/privacy", "/terms", "/disclaimer", "/cookies"]:
        t = re.search(r"<title>(.*?)</title>", client.get(p).get_data(as_text=True)).group(1)
        assert t not in titles, t
        titles.add(t)
    assert b"noindex" in client.get("/search?q=abc").data
    assert b"noindex" in client.get("/login").data


def test_robots_sitemap_adstxt(client):
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert "Disallow: /admin" in robots and "Disallow: /api/" in robots and "Sitemap: https://surmusic.example/sitemap.xml" in robots
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    assert "https://surmusic.example/lollywood" in sm and "/admin" not in sm
    assert client.get("/ads.txt").get_data(as_text=True).startswith("google.com, pub-1108836433307648, DIRECT, f08c47fec0942fa0")


def test_healthz(client):
    assert client.get("/healthz").get_json()["status"] == "ok"


def test_api_stations_and_search(client):
    data = client.get("/api/stations/hollywood").get_json()
    # listening is free by default: visitors get playable stream URLs
    assert data["stations"] and all(s["url"].startswith("https://") for s in data["stations"])
    assert client.get("/api/search?q=hits").status_code == 200


def test_contact(client, app):
    r = post(client, "/contact", {"name": "A", "email": "bad"}, page="/contact")
    assert r.status_code == 400
    r = post(client, "/contact", {"name": "Ali", "email": "ali@example.com", "subject": "Advertising",
                                  "message": "I want to sponsor a station."}, page="/contact", follow_redirects=True)
    assert b"your message was received" in r.data
    r = post(client, "/contact", {"name": "Bot", "email": "b@example.com", "subject": "Spam spam",
                                  "message": "Spam spam spam", "website": "x"}, page="/contact")
    assert r.status_code == 400


def test_open_redirect_blocked(client):
    r = post(client, "/login?next=//evil.example", {"email": "owner@example.com", "password": "correct-horse-battery-staple"})
    assert r.status_code == 302 and r.headers["Location"] in ("/", "/admin/")


def test_play_counts_popular(client):
    login(client)
    for _ in range(3):
        assert api(client, "POST", "/api/play", {"station": STATION, "category": "lollywood"}).status_code == 200
    assert b"Popular on Sur Music" not in client.get("/").data         # the weekly list was taken off the home page
    bad = dict(STATION, url="http://insecure.example/stream")
    assert api(client, "POST", "/api/play", {"station": bad}).status_code == 400
    assert client.post("/api/play", json={"station": STATION}).status_code == 403  # no CSRF header


def test_radio_normalize_filters():
    from app.radio import normalize
    raw = [
        {"stationuuid": "a", "name": "Good", "url_resolved": "https://x.example/a", "lastcheckok": 1, "hls": 0},
        {"stationuuid": "b", "name": "Http", "url_resolved": "http://x.example/b", "lastcheckok": 1, "hls": 0},
        {"stationuuid": "c", "name": "Broken", "url_resolved": "https://x.example/c", "lastcheckok": 0, "hls": 0},
        {"stationuuid": "d", "name": "Hls", "url_resolved": "https://x.example/d.m3u8", "lastcheckok": 1, "hls": 1},
        {"stationuuid": "a", "name": "Dup", "url_resolved": "https://x.example/a", "lastcheckok": 1, "hls": 0},
        {"stationuuid": "e", "name": "<script>x</script>", "url_resolved": "javascript:alert(1)", "lastcheckok": 1},
    ]
    out = normalize(raw)
    assert [s["uuid"] for s in out] == ["a"]


def test_radio_cache_and_stale_fallback(app, monkeypatch):
    from app import radio
    app.config["RADIO_DEMO"] = False
    calls = []

    def fake(path):
        calls.append(path)
        return [{"stationuuid": f"x{len(calls)}", "name": "Cached FM", "url_resolved": "https://s.example/1",
                 "lastcheckok": 1, "hls": 0}]
    monkeypatch.setattr(radio, "_fetch_json", fake)
    with app.test_request_context():
        first = radio.category_stations("hollywood")
        n = len(calls)
        again = radio.category_stations("hollywood")
        assert first == again and len(calls) == n  # served from cache
        from app.db import get_db
        db = get_db()
        db.execute("UPDATE station_cache SET fetched_at = '2000-01-01T00:00:00+00:00'")
        db.commit()

        def down(path):
            raise radio.RadioError("down")
        monkeypatch.setattr(radio, "_fetch_json", down)
        assert radio.category_stations("hollywood") == first  # stale data instead of an error
        with pytest.raises(radio.RadioError):
            radio.category_stations("bollywood")


def test_offline_directory_list_is_not_cached(app, monkeypatch):
    """When the online directory is down, the small offline copy is shown but never cached: the next visit asks the directory again."""
    from app import radio
    app.config["RADIO_DEMO"] = False
    state = {"up": False}

    def fake(path):
        if not state["up"]:
            raise radio.RadioError("down")
        return [{"stationuuid": "naat-online-1", "name": "Naat Online FM", "url_resolved": "https://s.example/naat",
                 "lastcheckok": 1, "hls": 0}]
    monkeypatch.setattr(radio, "_fetch_json", fake)
    offline = [{"stationuuid": "offline-1", "name": "Offline Naat FM", "url_resolved": "https://s.example/off",
                "lastcheckok": 1, "hls": 0}]
    monkeypatch.setattr(radio, "_local_lists", lambda paths, per, cap: list(offline))
    with app.test_request_context():
        first = radio.genre_stations("naat")
        assert [s["name"] for s in first] == ["Offline Naat FM"]
        state["up"] = True
        names = [s["name"] for s in radio.genre_stations("naat")]
        assert "Naat Online FM" in names


def test_category_page_shows_error_gracefully(app, client, monkeypatch):
    from app import radio
    app.config["RADIO_DEMO"] = False

    def down(path):
        raise radio.RadioError("down")
    monkeypatch.setattr(radio, "_fetch_json", down)
    r = client.get("/bollywood")
    assert r.status_code == 200 and b"not reachable right now" in r.data


def test_markdown_policy_is_safe(client):
    login(client)
    post(client, "/admin/settings?section=policies", {"faq_md": "<script>alert(1)</script>\n\n[x](javascript:alert(1))",
                                                       "privacy_md": "p", "terms_md": "t", "disclaimer_md": "d",
                                                       "donation_disclaimer_md": "dd", "cookies_md": "c",
                                                       "policies_updated": "2026-10-28"}, page="/admin/settings")
    html = client.get("/faq").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html and 'href="javascript:' not in html


def test_static_urls_change_when_file_changes(client):
    """Browsers must never keep an old player.js after an update."""
    import re
    html = client.get("/").get_data(as_text=True)
    m = re.search(r'/static/js/player\.js\?v=([0-9a-f]{12})', html)
    assert m, "player.js should carry a content hash"
    assert "v=1.0.0" not in html


def test_ping_is_light(client):
    r = client.get("/ping")
    assert r.status_code == 200 and r.get_data(as_text=True) == "ok"


def test_admin_from_environment(tmp_path, monkeypatch):
    """Render free has no shell: the first admin can come from ADMIN_EMAIL / ADMIN_PASSWORD."""
    from app import create_app
    monkeypatch.setenv("SECRET_KEY", "k" * 40)
    cfg = {"DATABASE_URL": f"sqlite:///{tmp_path / 'boot.db'}", "STORAGE_DIR": str(tmp_path / "st"),
           "TESTING": True, "RADIO_DEMO": True}
    monkeypatch.setenv("ADMIN_EMAIL", "Owner@Example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "short")
    from app.db import Database
    create_app(cfg)
    db = Database(f"sqlite:///{tmp_path / 'boot.db'}")
    assert db.scalar("SELECT COUNT(*) FROM users") == 0          # weak password ignored
    monkeypatch.setenv("ADMIN_PASSWORD", "a-long-owner-password")
    create_app(cfg)
    assert db.scalar("SELECT role FROM users WHERE email = 'owner@example.com'") == "admin"
    monkeypatch.setenv("ADMIN_PASSWORD", "another-long-password")
    create_app(cfg)                                                # existing account never changed
    from werkzeug.security import check_password_hash
    h = db.scalar("SELECT password_hash FROM users WHERE email = 'owner@example.com'")
    assert check_password_hash(h, "a-long-owner-password")
    db.close()


def test_old_render_address_redirects_to_own_domain(client, app):
    app.config["SITE_URL"] = "https://surmusic.com"
    r = client.get("/bollywood?x=1", base_url="https://surmusic-vv37.onrender.com")
    assert r.status_code == 301 and r.headers["Location"] == "https://surmusic.com/bollywood?x=1"
    assert client.get("/ping", base_url="https://surmusic-vv37.onrender.com").status_code == 200
    assert client.get("/", base_url="https://surmusic.com").status_code == 200
    app.config["SITE_URL"] = "https://surmusic-vv37.onrender.com"            # before a domain: no redirect
    assert client.get("/", base_url="https://surmusic-vv37.onrender.com").status_code == 200


def test_iphone_and_share_tags(client):
    html = client.get("/").get_data(as_text=True)
    for tag in ('name="apple-mobile-web-app-title" content="Sur Music"', 'rel="apple-touch-icon"',
                'viewport-fit=cover', 'property="og:image"', 'rel="canonical"', 'application/ld+json'):
        assert tag in html, tag


def test_admin_menu_has_clear_links(client):
    from conftest import login
    login(client)
    menu = client.get("/").get_data(as_text=True)
    assert "⚙️ Admin panel" in menu and "My account" in menu and "Sign out" in menu and 'hd-dd hd-acct' in menu
    assert ">Admin</a>" not in menu


def test_mobile_quick_row_has_sign_out_when_signed_in(client):
    from conftest import login
    login(client)
    html = client.get("/").get_data(as_text=True)
    bar = html.split('class="mbar"', 1)[1].split("</div>", 1)[0]
    assert "Sign out" in bar and "mbar-f" in bar


def test_android_license_allows_one_phone_per_subscription(client, app, monkeypatch):
    from datetime import datetime, timedelta, timezone
    from app.db import Database
    token = "purchase-token-" + "x" * 40
    body = lambda install: {"token": token, "install": install}
    a, b = "phone-a-" + "1" * 16, "phone-b-" + "2" * 16
    assert client.post("/api/app/license", json=body(a)).get_json() == {"ok": True}
    assert client.post("/api/app/license", json=body(a)).status_code == 200          # same phone again
    r = client.post("/api/app/license", json=body(b))                                  # a shared copy on another phone
    assert r.status_code == 403 and r.get_json()["reason"] == "other_device"
    assert client.post("/api/app/license", json={"token": "short", "install": a}).status_code == 400
    db = Database(app.config["DATABASE_URL"])                                          # the old phone went silent for 8 days
    old = (datetime.now(timezone.utc) - timedelta(days=8)).replace(microsecond=0).isoformat()
    db.execute("UPDATE app_licenses SET last_seen = ?", (old,)); db.commit(); db.close()
    assert client.post("/api/app/license", json=body(b)).get_json() == {"ok": True}    # the new phone takes over
    assert client.post("/api/app/license", json=body(a)).status_code == 403            # and the old one is locked out


def test_privacy_policy_mentions_the_android_subscription_check(client):
    html = client.get("/privacy").get_data(as_text=True)
    assert "Android app subscription" in html and "Google Play" in html and "transaction ID" not in html and "JazzCash" not in html
    assert "app open" in html and "Google AdMob" in html


def test_big_player_is_loaded_only_when_opened_and_static_files_are_cached_long(client):
    home = client.get("/").get_data(as_text=True)
    assert 'id="np"' in home and 'id="np-skin"' in home and home.count("<option") >= 15
    assert 'id="np-open"' not in home                                                  # nothing opens the big player any more: everything plays in the home player
    import re
    assert not re.search(r'<script[^>]+src="/static/js/nowplaying\.js', home)          # not on every page view
    v = re.search(r'/static/css/site\.css\?v=[0-9a-f]+', home).group(0)
    r = client.get(v)
    assert r.headers["Cache-Control"] == "public, max-age=31536000, immutable"
    assert client.get("/static/css/site.css").headers["Cache-Control"] == "public, max-age=2592000"


def test_download_page_explains_how_to_install_on_iphone(client):
    html = client.get("/download").get_data(as_text=True)
    assert 'id="iphone"' in html and "Add to Home Screen" in html and "Safari" in html
    assert "APK" in html and "iPhone" in html
    assert 'rel="apple-touch-icon"' in html and 'name="apple-mobile-web-app-capable"' in html


def test_accessibility_button_in_the_header_and_its_seo(client):
    import json, re
    home = client.get("/").get_data(as_text=True)
    head = home.split("</header>")[0]
    assert 'class="a11y-btn"' in head and 'href="/accessibility"' in head and "Accessibility" in head
    assert "screen reader friendly radio" in home
    page = client.get("/accessibility").get_data(as_text=True)
    assert "blind-friendly radio" in page and "TalkBack or VoiceOver radio" in page
    kinds = [json.loads(b).get("@type") for b in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S)]
    assert "WebPage" in kinds and "BreadcrumbList" in kinds
    ld = next(json.loads(b) for b in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S) if '"WebPage"' in b)
    assert "ARIA" in ld["accessibilityFeature"] and "fullKeyboardControl" in ld["accessibilityControl"]


def test_admin_own_activity_is_not_counted_but_visitors_are(app):
    from conftest import login, signup
    from app.db import Database
    owner, visitor = app.test_client(), app.test_client()
    login(owner)                                              # the owner signs in, browses and downloads
    owner.get("/"); owner.get("/hollywood"); owner.get("/download/android")
    signup(visitor, "sara@example.com")
    visitor.get("/"); visitor.get("/hollywood")
    db = Database(app.config["DATABASE_URL"])
    admin_id = db.one("SELECT id FROM users WHERE role = 'admin'")["id"]
    assert db.scalar("SELECT COUNT(*) FROM events WHERE user_id = ?", (admin_id,)) == 0         # nothing from the owner
    assert db.scalar("SELECT COUNT(*) FROM events WHERE kind = 'signup'") == 1                   # visitors still counted
    again = app.test_client()
    login(again, "sara@example.com", "listen-to-ghazals-42")
    assert db.scalar("SELECT COUNT(*) FROM events WHERE kind = 'login'") >= 1
    db.close()


def test_old_admin_events_are_removed_once_at_start(tmp_path, monkeypatch):
    from app import db as dbmod
    from app.db import Database, utcnow
    url = f"sqlite:///{tmp_path / 'x.db'}"
    dbmod.migrate(url)
    d = Database(url)
    d.execute("INSERT INTO users (email, password_hash, role, display_name, created_at, is_active) VALUES ('a@x.com', 'h', 'admin', 'A', ?, 1)", (utcnow(),))
    d.execute("INSERT INTO users (email, password_hash, role, display_name, created_at, is_active) VALUES ('b@x.com', 'h', 'user', 'B', ?, 1)", (utcnow(),))
    d.execute("DELETE FROM schema_migrations WHERE version = 2")
    for uid, kind in ((1, "login"), (1, "page_view"), (1, "login_failed"), (2, "login")):
        d.execute("INSERT INTO events (kind, visitor_id, user_id, created_at) VALUES (?, 'v', ?, ?)", (kind, uid, utcnow()))
    d.commit(); d.close()
    dbmod.migrate(url)
    d = Database(url)
    kinds = sorted((r["user_id"], r["kind"]) for r in d.all("SELECT user_id, kind FROM events"))
    assert kinds == [(1, "login_failed"), (2, "login")]
    d.close()


def test_app_ads_txt_is_ads_txt_plus_the_admob_publisher_once(client):
    a, b = client.get("/ads.txt"), client.get("/app-ads.txt")
    line = "google.com, pub-1108836433307648, DIRECT, f08c47fec0942fa0"
    assert b.status_code == 200 and b.mimetype == "text/plain"
    assert b.get_data(as_text=True).splitlines().count(line) == 1 and a.get_data(as_text=True).splitlines().count(line) == 1
    assert a.get_data(as_text=True) == b.get_data(as_text=True)


def test_unreachable_postgres_falls_back_to_sqlite_on_disk(tmp_path):
    from flask import Flask
    from app import _database_or_fallback
    a = Flask("t")
    a.config.update(DATABASE_URL="postgresql://u:p@127.0.0.1:1/none", STORAGE_DIR=str(tmp_path))
    _database_or_fallback(a)
    assert a.config["DATABASE_URL"].startswith("sqlite:///") and a.config["DB_FALLBACK_ACTIVE"]


def test_owner_gets_admin_back_by_confirming_email_when_no_admin_exists(app, client):
    from app.auth import _signer
    from app.db import get_db
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM users WHERE role = 'admin'")
        uid = db.insert("users", {"email": "mousainternational@gmail.com", "password_hash": "x", "display_name": "",
                                  "role": "user", "is_active": 1, "email_verified": 0, "created_at": "2026-01-01"})
        other = db.insert("users", {"email": "someone@example.com", "password_hash": "x", "display_name": "",
                                    "role": "user", "is_active": 1, "email_verified": 0, "created_at": "2026-01-01"})
        db.commit()
        t1 = _signer("verify").dumps({"uid": other, "email": "someone@example.com"})
        t2 = _signer("verify").dumps({"uid": uid, "email": "mousainternational@gmail.com"})
    client.get(f"/verify/{t1}")
    client.get(f"/verify/{t2}")
    with app.app_context():
        db = get_db()
        assert db.scalar("SELECT role FROM users WHERE id = ?", (other,)) == "user"
        assert db.scalar("SELECT role FROM users WHERE id = ?", (uid,)) == "admin"


def test_content_disclaimer_is_on_disclaimer_and_terms(client):
    d = client.get("/disclaimer").get_data(as_text=True)
    t = client.get("/terms").get_data(as_text=True)
    assert "Sur Music is not responsible for any content" in d
    assert "not responsible for the content, opinions or wording" in t


def test_download_page_does_not_send_app_users_to_pay_outside_google_play():
    from pathlib import Path
    html = Path("app/templates/download.html").read_text(encoding="utf-8")
    assert "Go Pro" not in html and "pay and send your transaction ID" not in html


def test_footer_social_icons(client, app):
    """Each social link in the footer shows its icon, and the icon file has every network."""
    from app import settings as site_settings
    with app.test_request_context():
        site_settings.save_settings({"social_facebook": "https://www.facebook.com/surmusicradio.com",
                                     "social_x": "https://x.com/surmusicradio",
                                     "social_tiktok": "https://www.tiktok.com/@surmusicradio.com"})
    html = client.get("/").get_data(as_text=True)
    assert re.search(r'facebook\.com/surmusicradio\.com"[^>]*><svg class="social-ico"[^>]*><use href="[^"]*img/social\.svg#social_facebook"', html)
    assert "social.svg#social_tiktok" in html and "social.svg#social_youtube" not in html
    # X's icon is already the letter X, so the word is only read out to screen readers (not shown twice)
    assert re.search(r'#social_x"/></svg><span class="visually-hidden">X</span></a>', html)
    sprite = client.get("/static/img/social.svg").get_data(as_text=True)
    for key in ("social_facebook", "social_youtube", "social_x", "social_instagram", "social_tiktok"):
        assert f'id="{key}"' in sprite


def test_local_top_for_the_home_banner_player(client):
    """The big Play button on the home banner asks for the visitor's own country (Pakistan when unknown)."""
    r = client.get("/api/local-top")
    d = r.get_json()
    assert r.status_code == 200 and d["country"] and d["stations"] and d["stations"][0]["url"]
    page = client.get("/").get_data(as_text=True)
    assert 'id="gb-play"' in page and 'id="gb-next"' in page and 'id="gb-prev"' in page


def test_app_home_bundle_is_one_request(client):
    r = client.get("/api/app/home?cc=PK&s=top-pk,faiths,cricket")
    assert r.status_code == 200
    d = r.get_json()
    assert d["cc"] == "PK" and set(d) == {"cc", "pods", "radio", "voices"}
    assert isinstance(d["pods"], dict) and isinstance(d["radio"], dict)
    assert client.get("/api/app/home?cc=%3Cx&s=nonsense").status_code == 200


def test_app_relax_shows_endpoint(client):
    assert client.get("/api/app/relax/rain").get_json() == {"items": []}      # demo mode: no network, same shape as the other app lists
    assert client.get("/api/app/relax/nope").status_code == 404


def test_search_snippet_ends_on_a_sentence_and_fm_title_keeps_its_keywords(client, app):
    from app.seo import fit_description
    text = ("Free live Sufi radio. Sufi music carries kalam, qawwali and kafi, which are devotional poems sung for "
            "the love of God. Sufi radio also plays instrumental and spiritual music from many countries.")
    out = fit_description(text)
    assert len(out) <= 160 and out.endswith(".") and "…" not in out
    assert fit_description("Short text.") == "Short text."
    assert fit_description("word " * 80).endswith("…")                     # no sentence end at all: cut at a word as before
    page = client.get("/pakistan-fm-radio").get_data(as_text=True)
    assert "<title>Pakistan FM Radio Live — FM 100, City FM 89, Mast FM 103</title>" in page


def test_contact_form_variants_are_not_for_google(client):
    plain = client.get("/contact").get_data(as_text=True)
    removal = client.get("/contact?topic=removal&station=Some+Radio").get_data(as_text=True)
    assert 'content="index, follow' in plain
    assert 'content="noindex' in removal


def test_cricket_page_falls_back_to_sports_stations_when_none_is_tagged_cricket(app, monkeypatch):
    from app import radio
    sports = [{"name": "Sports FM", "tags": "sports", "url": "https://x.example/s", "uuid": "u1"}]
    monkeypatch.setattr(radio, "_genre_stations", lambda slug: [] if slug == "cricket" else sports)
    with app.app_context():
        assert [st["name"] for st in radio.genre_stations("cricket")] == ["Sports FM"]
        monkeypatch.setattr(radio, "_genre_stations", lambda slug: [{"name": "Cricket Live", "tags": "cricket", "uuid": "u2"}])
        assert [st["name"] for st in radio.genre_stations("cricket")] == ["Cricket Live"]       # its own stations first


def test_relax_sleep_page_has_its_own_written_text_and_a_clean_snippet(client):
    from app.about_text import GENRE_ABOUT
    assert len(GENRE_ABOUT["relax-sleep"]) == 2 and GENRE_ABOUT["relax-sleep"][0].startswith("Rain, ocean waves")
    html = client.get("/genre/relax-sleep").get_data(as_text=True)
    assert "timer button in the player" in html and "background play" in html
    desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
    assert desc.startswith("Free live Relax &amp; sleep radio. Rain, ocean waves") and len(desc) <= 160 and not desc.endswith("…")


def test_radio_keeps_stopping_guide_uses_the_words_people_search(client):
    html = client.get("/blog/radio-station-keeps-stopping-fixes").get_data(as_text=True)
    assert "<title>Why Does My Online Radio Keep Stopping? Easy Fixes" in html


def test_radio_stations_page_shows_real_listener_counts_by_country_and_hides_when_none(app, client):
    from app import public
    from app.db import get_db, utcnow
    assert "Where people are listening" not in client.get("/radio-stations").get_data(as_text=True)     # no data: no empty box
    with app.app_context():
        db = get_db()
        for vid, cc in (("a", "GB"), ("b", "GB"), ("c", "PK"), ("a", "GB")):
            db.execute("INSERT INTO events (kind, visitor_id, country, created_at) VALUES ('play', ?, ?, ?)", (vid, cc, utcnow()))
        db.commit()
        from app import lowdb
        lowdb.cache_set("where-listen", None, 0)                      # drop the saved copy so the new rows are read
        rows = public._listening_by_country()
    assert [(r["listeners"], r["plays"]) for r in rows] == [(2, 3), (1, 1)]          # 2 different people in the UK, 3 plays
    html = client.get("/radio-stations").get_data(as_text=True)
    assert "Where people are listening" in html and "2 listeners" in html and "1 listener<" in html
    assert 'style="' not in html.split("Where people are listening")[1].split("</section>")[0]      # the strict CSP ignores inline styles


def test_film_pages_show_saved_headlines_and_never_wait_for_the_news_feed(client, monkeypatch):
    import time
    from app import public
    monkeypatch.setitem(public._woods_seen, ("bollywood", False), (time.time(), [{"t": "Big film opens this Friday", "s": "Example News", "u": ""}]))
    monkeypatch.setitem(public._woods_seen, ("bollywood", True), (time.time(), [{"t": "Big film opens this Friday", "s": "Example News", "u": ""},
                                                                               {"t": "New thriller announced for 2027", "s": "Example Times", "u": ""}]))
    html = client.get("/bollywood").get_data(as_text=True)
    assert "Latest news about Bollywood" in html and html.count("Big film opens this Friday") == 1    # the same story is not shown twice
    assert "Upcoming projects" in html and "New thriller announced for 2027" in html
    assert "Latest news about" not in client.get("/hollywood").get_data(as_text=True)                 # nothing saved yet: no empty box


def test_paraguay_description_ends_on_a_full_sentence_and_keeps_its_words(client):
    html = client.get("/country/paraguay").get_data(as_text=True)
    desc = html.split('name="description" content="')[1].split('"')[0]
    assert desc.endswith(".") and "…" not in desc and "Paraguay" in desc and len(desc) <= 160
    assert "Spanish and Guarani" in desc


def test_canada_description_is_whole_and_home_links_to_weak_pages(client):
    html = client.get("/country/canada").get_data(as_text=True)
    desc = html.split('name="description" content="')[1].split('"')[0]
    assert desc.endswith(".") and "…" not in desc
    home = client.get("/").get_data(as_text=True)
    for path in ("/pakistan-fm-radio", "/podcasts", "/genre/relax-sleep", "/country/new-zealand"):
        assert f'href="{path}"' in home


def test_garbled_place_names_are_repaired_for_display():
    from app.analytics import fix_text
    assert fix_text("Quáº£ng NgÃ£i") == "Quảng Ngãi"
    assert fix_text("Lahore") == "Lahore"
    assert fix_text("Šalālah") == "Šalālah"
    assert fix_text("") == ""


def test_indonesia_description_is_short_and_whole(client):
    html = client.get("/country/indonesia").get_data(as_text=True)
    desc = html.split('name="description" content="')[1].split('"')[0]
    assert desc.endswith(".") and "…" not in desc and len(desc) <= 160
    assert "Radio online Indonesia" in desc


def test_app_home_radio_rows_are_quick_and_the_same(app, monkeypatch):
    """The Home answer took 1 to 15 seconds: the whole list was searched 32 times for every visitor. The rows must stay the same."""
    from app import public, radio
    pool = [{"uuid": f"h{i}", "name": n, "url": f"https://e.com/{i}", "country": c, "tags": t, "clicks": 500 - i} for i, (n, c, t) in enumerate(
        [("Khabar News", "Pakistan", "news"), ("Quran FM", "Pakistan", "islamic,quran"), ("Old Retro One", "Pakistan", "retro"), ("Punjabi Desi", "Pakistan", "punjabi"),
         ("Film Bollywood", "Pakistan", "hindi"), ("Delhi News", "India", "news")] * 20)]
    monkeypatch.setattr(radio, "_saved_pool", lambda: pool)

    def old_way(cc):
        rad = {}
        for key, (tags, words) in public._HOME_RADIO.items():
            seen, out = set(), []
            asks = [radio.app_stations(cc, tag=t, limit=30) for t in tags]
            for n, rows in enumerate(asks + [None] + [radio.app_stations(cc, name=w, limit=30) for w in words]):
                if rows is None:
                    if len(out) >= 8:
                        break
                    continue
                for st in rows:
                    if st["stationuuid"] not in seen:
                        seen.add(st["stationuuid"])
                        out.append(st)
            if out:
                rad[key] = out[:30]
        return rad
    public._home_radio_kept.clear()
    for cc in ("PK", "IN", "ZZ"):
        assert public._home_radio(cc) == old_way(cc)
    calls = []
    real = radio.app_stations
    monkeypatch.setattr(radio, "app_stations", lambda *a, **k: calls.append(1) or real(*a, **k))
    public._home_radio("PK")
    assert not calls                                  # kept for the next visitor
    public._home_radio_kept.clear()
    public._home_radio("PK")
    assert len(calls) == 1                            # one look through the list, not 32
    public._home_radio_kept.clear()
