"""The owner (Dec 2026): few strong pages. One page per category with a long text; the rest is for visitors, not for Google;
gold, trending, Top 100 and A to Z are gone."""
import re

from app import main_pages


def _head(html):
    return html.split("</head>")[0]


def test_every_main_category_has_a_long_text_and_is_offered_to_google(client):
    for path, _name in main_pages.MAIN:
        html = client.get(path).get_data(as_text=True)
        assert 'content="index, follow' in _head(html), path
        assert html.count("<h1") == 1, path
        text = main_pages.ARTICLES.get(path)
        if path == "/genre/relax-sleep":
            continue                                            # already had its own long text
        assert len(text.split()) > 380 and text.count("## ") >= 5, path
        assert text.split("\n")[0][3:].replace("'", "&#39;") in html or text.split("\n")[0][3:] in html, path
        assert "\u2014" not in text, path
    assert "topic-article" not in client.get("/podcasts?q=news").get_data(as_text=True)


def test_links_inside_the_texts_open(client):
    links = {h for t in main_pages.ARTICLES.values() for h in re.findall(r"\]\((/[^)]*)\)", t)}
    assert links and all(client.get(h).status_code == 200 for h in links)


def test_removed_systems_are_gone(client):
    for path in ("/trending", "/trending/some-match", "/markets"):
        assert client.get(path).status_code == 410, path
    for path in ("/top-100", "/stations/a", "/stations/0"):
        r = client.get(path)
        assert r.status_code == 301 and r.headers["Location"] == "/radio-stations", path
    assert client.get("/api/markets").get_json() == {"updated": "", "items": {}}           # older phone apps still ask
    for path in ("/", "/live-news", "/today", "/genre/sports", "/genre/news", "/podcasts"):
        html = client.get(path).get_data(as_text=True)
        assert not re.search(r'href="/(trending|markets|top-100|stations/)', html), path


def test_other_pages_open_but_are_not_offered(client):
    for path in ("/genre/jazz", "/genre/lahore", "/live-news", "/islam", "/weather"):
        r = client.get(path)
        assert r.status_code == 200 and 'content="noindex, follow' in _head(r.get_data(as_text=True)), path
        assert "og:title" in _head(r.get_data(as_text=True)) or path == "/weather", path       # sharing still shows a preview


def test_each_main_page_has_its_own_title_description_and_real_questions(client):
    from app import main_pages, main_seo
    paths = [p for p, _ in main_pages.MAIN]
    assert set(main_seo.META) == set(main_seo.QUESTIONS) == set(paths)
    assert len({t for t, _ in main_seo.META.values()}) == len(paths)
    for path in paths:
        title, text = main_seo.META[path]
        assert len(title) <= 60 and 110 <= len(text) <= 160, (path, len(title), len(text))
        page = client.get(path).get_data(as_text=True)
        assert title.replace("&", "&amp;") in page.split("</title>")[0], path
        assert '"FAQPage"' in page and len(main_seo.QUESTIONS[path]) >= 4
        for q, _a in main_seo.QUESTIONS[path]:
            assert q in page.replace("&#39;", "'"), (path, q)
    asked = [q for qs in main_seo.QUESTIONS.values() for q, _ in qs]
    assert len(asked) == len(set(asked))                      # no question is repeated on two pages


def test_saved_sitemap_of_an_older_version_is_replaced_after_a_restart(app, monkeypatch):
    import time
    from app import public, radio
    kept = {}
    monkeypatch.setitem(app.config, "TESTING", False)
    monkeypatch.setattr(public, "_READY", {})
    monkeypatch.setattr(radio, "_peek", lambda key: {"v": "old", "at": time.time()} if key == "ready:t-map" else None)
    monkeypatch.setattr(radio, "keep", lambda key, value: kept.update({key: value["v"]}))
    with app.app_context():
        assert public._ready("t-map", 3600, lambda: "new", saved=True) == "old"        # an answer at once
        for _ in range(50):
            if kept:
                break
            time.sleep(0.05)
        assert public._ready("t-map", 3600, lambda: "newer", saved=True) == "new" and kept == {"ready:t-map": "new"}


def test_naat_list_leaves_out_the_tamil_word_naatham():
    from app import radio
    assert not radio._fits("naat", {"name": "Sangu Naatham", "tags": "tamil radio"})
    assert radio._fits("naat", {"name": "Naat Sharif Radio", "tags": "naat, islamic"})


def test_sur_music_is_one_brand_owned_by_mousa_international(client):
    import json
    import re
    page = client.get("/").get_data(as_text=True)
    blocks = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
    org = next(b for b in blocks if b.get("@type") == "Organization")
    site = next(b for b in blocks if b.get("@type") == "WebSite")
    assert org["name"] == "Sur Music" and org["url"] and org["logo"] and site["publisher"]["@id"] == org["@id"]
    assert org["parentOrganization"]["@id"] == "https://www.mousainternational.com/#organization"
    assert 'property="og:site_name" content="Sur Music"' in page


def test_the_site_name_is_the_same_everywhere(client):
    for path in ("/", "/about", "/privacy"):
        page = client.get(path).get_data(as_text=True).split("<body", 1)[1]
        assert "Sur Music Radio &amp; Podcasts" in page and "Sur Music Player &amp; Radio" not in page, path
