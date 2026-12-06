"""The Crawlo SEO file: pages listed in it get their new title, description and missing image text; no file, no change."""
import json
import re

from app import create_app


def _make(tmp_path, monkeypatch, seo):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-that-is-long-enough-0123456789")
    if seo is not None:
        f = tmp_path / "crawlo-seo.json"
        f.write_text(json.dumps(seo), encoding="utf-8")
        monkeypatch.setenv("CRAWLO_SEO_FILE", str(f))
    else:
        monkeypatch.setenv("CRAWLO_SEO_FILE", str(tmp_path / "missing.json"))
    return create_app({"TESTING": True, "DATABASE_URL": f"sqlite:///{tmp_path / 't.db'}", "STORAGE_DIR": str(tmp_path / "s"),
                       "SITE_URL": "https://surmusic.example", "SESSION_COOKIE_SECURE": False, "RATE_LIMITS_DISABLED": True,
                       "TRUSTED_PROXIES": 0, "RADIO_DEMO": True})


def test_pages_in_the_file_are_changed_and_others_are_not(tmp_path, monkeypatch):
    app = _make(tmp_path, monkeypatch, {"pages": {"/about": {"title": "About Sur Music Radio Test", "meta_description": "Crawlo test description."}}})
    c = app.test_client()
    html = c.get("/about").get_data(as_text=True)
    assert "<title>About Sur Music Radio Test</title>" in html
    assert re.search(r'<meta name="description" content="Crawlo test description\.">', html)
    other = c.get("/contact").get_data(as_text=True)
    assert "Crawlo test description" not in other


def test_without_the_file_nothing_changes(tmp_path, monkeypatch):
    base = _make(tmp_path / "a" if (tmp_path / "a").mkdir() is None else tmp_path, monkeypatch, None).test_client().get("/about").get_data(as_text=True)
    assert "<title>" in base and "Crawlo test" not in base
