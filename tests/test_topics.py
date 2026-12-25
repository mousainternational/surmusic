"""v1.6: many radio types and countries, each with its own page and words for Google."""
import re

from app.topics import COUNTRY_PAGES, GENRE_PAGES, TOPICS


def test_every_type_and_country_page_works(client):
    assert len(TOPICS) >= 40
    for slug in GENRE_PAGES:
        if TOPICS[slug].get("people"):             # a person has a page only when podcasts or talks by them exist
            continue
        html = client.get(f"/genre/{slug}").get_data(as_text=True)
        assert TOPICS[slug]["seo_title"].replace("&", "&amp;") in html, slug
    for slug in COUNTRY_PAGES:
        r = client.get(f"/country/{slug}")
        assert r.status_code == 200, slug
    assert client.get("/genre/pakistan").headers["Location"].endswith("/country/pakistan")
    assert client.get("/country/naat").headers["Location"].endswith("/genre/naat")
    assert client.get("/country/nowhere").status_code == 404


def test_page_text_for_search(client):
    html = client.get("/genre/naat").get_data(as_text=True)
    assert "نعت شریف ریڈیو" in html and "naat sharif live" in html
    assert 'href="/radio-stations"' in html


def test_all_radio_page_links_everything(client):
    from app import public
    public._FOUND.clear()
    html = client.get("/radio-stations").get_data(as_text=True)
    from app.topics import SECT_PAGES
    for slug, t in TOPICS.items():
        if slug in SECT_PAGES:                      # kept for search engines only (sitemap), not shown as a button
            assert "/genre/" + slug + '"' not in html
            continue
        if t.get("people"):                         # nobody without a podcast or talk is linked: that page is a 404
            assert "/genre/" + slug + '"' not in html
            continue
        assert ("/country/" if t["kind"] == "country" else "/genre/") + slug + '"' in html


def test_sitemap_lists_all_pages(client):
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/radio-stations</loc>" in xml and "/country/pakistan</loc>" in xml and "/genre/pashto</loc>" in xml   # pashto has its own text
    assert "/genre/mumbai</loc>" not in xml                                                                     # a plain city list has not
    assert "/genre/lahore</loc>" in xml           # SEO plan (Dec 2026): the Pakistan FM hub's city pages have their own text now


def test_station_found_from_saved_list_with_one_query(client, app):
    client.get("/country/uae")
    html = client.get("/country/uae").get_data(as_text=True)
    href = re.findall(r'data-href="(/station/[^"]+)"', html)[0]
    app.extensions.get("lowdb") and app.extensions["lowdb"].cache.clear()
    page = client.get(href).get_data(as_text=True)
    assert 'href="/country/uae"' in page


def test_world_countries_and_continents(client, monkeypatch):
    from app import radio
    from app.topics import CONTINENTS
    assert len(COUNTRY_PAGES) > 200
    assert TOPICS["japan"]["native"] == "日本" and TOPICS["brazil"]["group"] == "south-america"
    assert TOPICS["uk"]["group"] == "europe" and TOPICS["pakistan"]["group"] == "asia"
    for c in CONTINENTS:
        assert client.get(f"/continent/{c}").status_code == 200
    assert client.get("/continent/mars").status_code == 404
    html = client.get("/country/germany").get_data(as_text=True)
    assert "/continent/europe" in html
    # only countries that really have stations are listed (when Radio Browser tells us the numbers)
    monkeypatch.setattr(radio, "country_counts", lambda: {"DE": 900, "NR": 0})
    html = client.get("/continent/oceania").get_data(as_text=True)
    assert "Nauru" not in html.split("<main", 1)[1] and "noindex" in html
    html = client.get("/radio-stations").get_data(as_text=True)
    assert "/country/germany" in html and "/country/nauru" not in html.split("<main", 1)[1]
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/country/germany</loc>" in xml and "/country/nauru</loc>" not in xml


def test_accessibility_page_and_world_links(client):
    html = client.get("/accessibility").get_data(as_text=True)
    assert "screen reader" in html.lower() and "<kbd>K</kbd>" in html
    home = client.get("/").get_data(as_text=True)
    menu = client.get("/menu/country").get_data(as_text=True)                 # the Country menu, loaded when opened
    assert 'href="/country/usa"' in menu and 'href="/continent/europe"' in menu and 'href="/accessibility"' in home
    assert 'id="sr-announce"' in home
    for slug in ("christian", "latin", "talk", "afrobeats"):
        assert client.get(f"/genre/{slug}").status_code == 200


def test_category_pages_have_no_tab_strip(client):
    for path in ("/bollywood", "/genre/quran", "/country/pakistan", "/genre/news"):
        html = client.get(path).get_data(as_text=True)
        assert "data-nav-tabs" not in html and 'class="cat-row"' not in html, path
    assert client.get("/genre/madani").status_code == 200          # the pages that hold those stations are still there for Google


def test_popular_list_merges_duplicates_and_never_links_to_a_missing_page(client, app):
    from app.db import Database, utcnow
    db = Database(app.config["DATABASE_URL"])
    for uuid, name, cat, n in [("e1b2c3d4-1111-2222-3333-444455556666", "Radio Pakistan Islamabad", "lollywood", 3),
                               ("e1b2c3d4-1111-2222-3333-444455556666", "Radio Pakistan Islamabad", "news", 2),
                               ("c1b2c3d4-1111-2222-3333-444455556666", "The Holy Quran by Sheikh Mahmoud Al-Husary — "
                                "Murattal Recitation 24/7 very long name", "quran", 4)]:
        for _ in range(n):
            db.execute("INSERT INTO plays (station_uuid, station_name, category, created_at) VALUES (?, ?, ?, ?)",
                       (uuid, name, cat, utcnow()))
    db.commit(); db.close()
    from app import public
    with app.test_request_context("/"):
        rows = public._popular_query()
    mine = [r for r in rows if r["station_name"] == "Radio Pakistan Islamabad"]
    assert len(mine) == 1 and mine[0]["n"] == 5                       # the same station played from two pages is one row
    for r in rows:
        assert client.get(r["href"].replace("&amp;", "&")).status_code == 200, r["href"]


def test_titles_fit_in_a_search_result(client):
    """Google cuts titles at about 60-65 characters: country pages and the home page must stay short."""
    import re
    from app.topics import TOPICS
    for slug, t in TOPICS.items():
        if t["kind"] == "country" and len(t["label"]) < 20:
            html = client.get(f"/country/{slug}").get_data(as_text=True)
            m = re.search(r"<title>(.*?)</title>", html)
            if m:                                   # only listed countries (with stations) have a page
                assert len(m.group(1)) <= 70, m.group(1)
    home = re.search(r"<title>(.*?)</title>", client.get("/").get_data(as_text=True)).group(1)
    assert len(home) <= 65, home


def test_llms_txt_and_page_schema(client):
    r = client.get("/llms.txt")
    assert r.status_code == 200 and "surmusic.example/radio-stations" in r.get_data(as_text=True)
    assert "ContactPage" in client.get("/contact").get_data(as_text=True)
    assert "WebPage" in client.get("/donate").get_data(as_text=True)


def test_music_player_keywords_are_on_the_matching_pages(client):
    pop = client.get("/genre/pop").get_data(as_text=True)
    assert "free online music player" in pop
    dance = client.get("/genre/dance").get_data(as_text=True)
    assert "EDM radio" in dance
    assert "relaxing music player" in client.get("/genre/lofi").get_data(as_text=True)
    assert "classic hits" in client.get("/genre/old-songs").get_data(as_text=True)
    home = client.get("/").get_data(as_text=True)
    assert "free online music player and radio player" in home


def test_player_style_words_are_on_the_home_page(client):
    home = client.get("/").get_data(as_text=True)
    for word in ("neon music player", "vinyl record player", "glass music player", "EDM equalizer", "audio visualizer"):
        assert word in home


def test_indexnow_key_file(client, app):
    from app import indexnow
    key = indexnow.key_for(app.config["SECRET_KEY"])
    r = client.get(f"/{key}.txt")
    assert r.status_code == 200 and r.get_data(as_text=True) == key
    assert client.get("/" + "a" * 32 + ".txt").status_code == 404


def test_favourite_stars_only_for_members(client, app):
    from tests.conftest import signup
    html = client.get("/").get_data(as_text=True)
    assert re.search(r'<body class="[^"]*\bguest\b', html)
    c2 = app.test_client()
    signup(c2)
    assert "guest" not in c2.get("/").get_data(as_text=True).split("<body", 1)[1].split(">", 1)[0]
    css = open("app/static/css/site.css", encoding="utf-8").read()
    assert "body.guest .st-fav" in css


def test_share_picture_and_button(client, monkeypatch):
    from app import radio
    st = {"uuid": "9062f97c-7c49-4a6a-be28-4997a06aa001", "name": "OmniRadio - Islamic Audio Library (متنوع)",
          "country": "Qatar", "url": "https://example.com/s", "tags": "islam"}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st if u == st["uuid"] else None, "naat"))
    r = client.get(f"/og/station/{st['uuid']}.png")
    assert r.status_code == 200 and r.mimetype == "image/png" and r.data[:4] == b"\x89PNG"
    assert client.get("/og/station/zzzz.png").status_code == 404
    assert client.get("/og/station/ffffffff-0000-0000-0000-000000000000.png").status_code == 404
    page = client.get("/").get_data(as_text=True)
    assert 'id="pl-share"' in page and 'id="np-share"' in page


def test_long_lists_are_paged(client, monkeypatch):
    from app import radio
    fake = [{"uuid": f"id{i:04d}", "name": f"Station {i}", "url": "https://x.example/s", "favicon": "",
             "country": "Qatar", "tags": "ghazal", "bitrate": 128, "clicks": 1000 - i} for i in range(230)]
    monkeypatch.setattr(radio, "genre_stations", lambda slug: fake)
    p1 = client.get("/genre/ghazal").get_data(as_text=True)
    assert p1.split('class="with-side"', 1)[1].count('<li class="st') == 100 and "?page=2" in p1 and "230 live stations" in p1
    assert "noindex" not in p1.split("</head>")[0]      # a type with its own written text (ghazal) is for Google; its page 2, 3 are not
    p3 = client.get("/genre/ghazal?page=3").get_data(as_text=True)
    assert p3.split('class="with-side"', 1)[1].count('<li class="st') == 30 and "noindex" in p3.split("</head>")[0]
    assert client.get("/genre/ghazal?page=99").status_code == 200       # too high a page → the last one
    assert client.get("/genre/ghazal?page=abc").status_code == 200


def test_ai_and_search_optimisation(client, monkeypatch):
    import json as _json
    from app import radio
    fake = [{"uuid": f"id{i:04d}", "name": f"Station {i}", "url": "https://x.example/s", "favicon": "",
             "country": "Qatar", "tags": "ghazal", "bitrate": 128, "clicks": 100 - i} for i in range(12)]
    monkeypatch.setattr(radio, "genre_stations", lambda slug: fake)
    html = client.get("/genre/ghazal").get_data(as_text=True)
    assert '<meta name="keywords" content="Ghazal radio' in html
    blocks = [_json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    kinds = {b["@type"] for b in blocks}
    assert {"BreadcrumbList", "CollectionPage", "FAQPage"} <= kinds
    coll = next(b for b in blocks if b["@type"] == "CollectionPage")
    assert coll["mainEntity"]["numberOfItems"] == 12
    assert "Is Ghazal radio free to listen to?" in html and "Station 0, Station 1, Station 2" in html
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert "User-agent: GPTBot" in robots and "User-agent: ClaudeBot" in robots and "Disallow: /admin" in robots
    assert robots.strip().endswith("/sitemap.xml")
    llms = client.get("/llms.txt").get_data(as_text=True)
    assert "## Radio by type" in llms and "/genre/naat" in llms and "Facts for answers" in llms


def test_every_title_is_at_most_60_characters(client):
    from app.topics import TOPICS
    for slug in ("home", ):
        pass
    for slug, t in TOPICS.items():
        assert len(t["seo_title"]) <= 60, (slug, len(t["seo_title"]))
    for path in ("/", "/bollywood", "/lollywood", "/hollywood", "/genre/naat", "/genre/quran", "/genre/qawwali",
                 "/country/pakistan", "/download", "/radio-stations", "/islam", "/live-news", "/blog"):
        html = client.get(path).get_data(as_text=True)
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        assert len(title.replace("&amp;", "&")) <= 60, (path, title)


def test_city_pages_near_me_and_station_faq(client):
    for path in ("/genre/lahore", "/genre/karachi", "/genre/mumbai", "/genre/dubai", "/genre/hyderabad-sindh"):
        r = client.get(path)
        assert r.status_code == 200, path
        title = re.search(r"<title>(.*?)</title>", r.get_data(as_text=True), re.S).group(1).replace("&amp;", "&")
        assert len(title) <= 60 and "Radio" in title, (path, title)
    assert 'href="/genre/lahore"' in client.get("/radio-stations").get_data(as_text=True)
    assert client.get("/near-me").status_code == 302
    html = client.get("/genre/quran").get_data(as_text=True)
    href = re.search(r'href="(/station/[^"]+)"', html).group(1)
    page = client.get(href).get_data(as_text=True)
    assert "FAQPage" in page and "stops playing" in page


def test_now_playing_reads_the_song_name(app, monkeypatch):
    import threading, socket
    from app import radio
    meta = b"StreamTitle='Nusrat Fateh Ali Khan - Tere Bin';"
    block = meta + b"\0" * ((16 - len(meta) % 16) % 16)
    every = 1000
    body = b"a" * every + bytes([len(block) // 16]) + block + b"b" * every
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1)

    def serve():
        c, _ = srv.accept(); c.recv(2048)
        c.sendall(b"HTTP/1.0 200 OK\r\nicy-metaint: 1000\r\ncontent-type: audio/mpeg\r\n\r\n" + body); c.close()

    threading.Thread(target=serve, daemon=True).start()
    assert radio.parse_icy(block) == "Nusrat Fateh Ali Khan - Tere Bin"
    with app.app_context():
        # our own machine is never contacted (no private addresses), and http is refused
        assert radio.read_track(f"https://127.0.0.1:{srv.getsockname()[1]}/x") == ""
        assert radio.read_track("http://example.com/x") == ""
        monkeypatch.setattr(radio, "_public_host", lambda h: True)
        # plain-http fake server: read_track only talks https, so check the parser path with the fake https refusal
        assert radio.read_track(f"http://127.0.0.1:{srv.getsockname()[1]}/x", schemes=("http", "https")) == \
            "Nusrat Fateh Ali Khan - Tere Bin"
    srv.close()


def test_home_has_add_to_home_screen_button_and_recent_box(client):
    html = client.get("/").get_data(as_text=True)
    assert 'id="a2hs"' in html and 'id="recent-box"' in html
    assert 'class="cat-tile"' not in html


def test_news_strip_replaces_the_price_strip(client):
    html = client.get("/").get_data(as_text=True)
    assert 'id="nw-ticker"' not in html and 'data-ticker' not in html
    assert client.get("/api/headlines").get_json() == {"items": []}      # tests never touch the network
    from app import headlines
    xml = ("<rss><channel><item><title>Big news today - Dawn</title><link>https://news.google.com/rss/articles/x</link></item>"
           "<item><title>Bad link - X</title><link>http://insecure.example/a</link></item></channel></rss>")
    assert headlines.parse(xml) == [{"t": "Big news today", "s": "Dawn", "u": "https://news.google.com/rss/articles/x"}]
    assert headlines.parse("<!DOCTYPE x [<!ENTITY a 'b'>]><rss/>") == []
    assert "gl=IT" in headlines._feed_url("IT") and "ceid=PK%3Aen" in headlines._feed_url("PK")
    urls = headlines._feed_urls("PK")
    assert any("topic/BUSINESS" in u for u in urls) and any("topic/SPORTS" in u for u in urls) and any("bollywood" in u for u in urls)
    mixed = headlines.mix([[{"t": "a1"}, {"t": "a2"}], [{"t": "b1"}], [{"t": "a1"}, {"t": "c1"}]])
    assert [m["t"] for m in mixed] == ["a1", "b1", "a2", "c1"]


def test_song_name_is_clean_text():
    from app import radio
    enc = "Islam+Sobhi+%D8%A5%D8%B3%D9%84%D8%A7%D9%85+%D8%B5%D8%A8%D8%AD%D9%8A+-+%D8%B3%D9%88%D8%B1%D8%A9"
    assert radio.clean_title(enc) == "Islam Sobhi إسلام صبحي - سورة"
    assert radio.clean_title("Artist - Song") == "Artist - Song"
    assert radio.clean_title("http://example.com/x?a=1") == "" and radio.clean_title(" - ") == ""
    assert radio.parse_icy(b"StreamTitle='" + enc.encode() + b"';") == "Islam Sobhi إسلام صبحي - سورة"


def test_accessibility_tab_and_seo(client):
    home = client.get("/bollywood").get_data(as_text=True)
    assert 'data-tab="accessibility"' not in home
    page = client.get("/accessibility").get_data(as_text=True)
    assert 'id="keyboard-shortcuts"' in page
    assert "FAQPage" in page and "radio for blind people" in page and "نابینا" in page
    import re
    title = re.search(r"<title>(.*?)</title>", page, re.S).group(1)
    import html as _h
    assert len(_h.unescape(title)) <= 60, title



def test_reviews_submit_approve_show(client, app):
    import re
    from conftest import login, post
    assert b"Write a review" in client.get("/reviews").data
    assert post(client, "/reviews", {"name": "A", "rating": "9", "body": "short"}, page="/reviews").status_code == 400
    assert post(client, "/reviews", {"name": "Sara", "rating": "5", "body": "Visit http://spam.example now"}, page="/reviews").status_code == 400
    assert post(client, "/reviews", {"name": "Bot", "rating": "5", "body": "Great radio for everyone", "website": "x"}, page="/reviews").status_code == 400
    r = post(client, "/reviews", {"name": "Sara", "rating": "5", "body": "Great free radio, easy to use."}, page="/reviews",
             follow_redirects=True)
    assert b"will appear after a quick check" in r.data
    assert b"Great free radio" not in client.get("/reviews").data
    login(client)
    admin = client.get("/admin/reviews").get_data(as_text=True)
    assert "Great free radio" in admin
    rid = re.search(r"/admin/reviews/(\d+)/approve", admin).group(1)
    post(client, f"/admin/reviews/{rid}/approve", {}, page="/admin/reviews")
    assert b"Great free radio" in client.get("/reviews").data
    assert b"/reviews" in client.get("/sitemap.xml").data


def test_home_filters_are_a_to_z_and_category_has_only_big_names(client):
    import re
    html = client.get("/").get_data(as_text=True)
    header = html.split('<nav id="menu"', 1)[1].split("</nav>", 1)[0]
    order = [header.index(x) for x in ("hd-lang", "hd-country", "side-city", 'href="/radio"', 'href="/podcasts"', 'href="/near-me"')]
    assert order == sorted(order)                                   # Language, Country, Cities, Radio, Podcasts, Near me
    assert 'data-lazy-menu="/menu/cities"' in html
    assert "neon-sec" not in html and 'id="surprise"' not in html     # the neon cards are gone
    radio = client.get("/radio").get_data(as_text=True)
    assert "rc-row" in radio and "/genre/pop" in radio and "/genre/news" in radio
    assert 'class="pr-row' in client.get("/podcasts").get_data(as_text=True)
    rel = client.get("/genre/religious").get_data(as_text=True)
    assert 'class="chip' in rel and "/genre/islamic" in rel and "/genre/christian" in rel and "data-filter-list" in rel
    for url in ("/genre/music", "/genre/sports", "/genre/daily-life", "/genre/business", "/genre/talk", "/genre/religious", "/genre/islamic", "/genre/news", "/accessibility"):
        assert client.get(url).status_code == 200, url
    for slug in ("ghazal", "qawwali", "sufi", "old-songs", "pop"):      # the old pages stay for Google
        assert client.get(f"/genre/{slug}").status_code == 200


def test_channel_logo_http_is_upgraded_to_https():
    from app.radio import _logo
    assert _logo("http://example.com/logo.png") == "https://example.com/logo.png"
    assert _logo("https://example.com/logo.png") == "https://example.com/logo.png"
    assert _logo("") == "" and _logo("javascript:alert(1)") == "" and _logo(None) == ""


def test_lists_fall_back_to_the_saved_directory_when_the_online_one_is_down(app, monkeypatch):
    from app import radio
    pool = [{"uuid": f"u{i}", "name": f"Kids {i}", "url": "https://x.example/s", "favicon": "", "country": "Qatar",
             "tags": "kids, music", "language": "English", "bitrate": 128, "clicks": 100 - i} for i in range(40)]
    pool.append({"uuid": "other", "name": "Cars", "url": "https://x.example/c", "favicon": "", "country": "Qatar",
                 "tags": "cars", "language": "English", "bitrate": 128, "clicks": 999})
    monkeypatch.setattr(radio, "_local_all", pool)
    with app.app_context():
        out = radio._local_lists(["/json/stations/search?tag=kids&hidebroken=true"], None, 300)
        assert len(out) == 40 and out[0]["uuid"] == "u0" and all(s["uuid"] != "other" for s in out)
        assert radio._local_lists(["/json/stations/search?tag=nothing"], None, 300) == []


def test_local_radio_button_follows_the_visitor_country(client):
    r = client.get("/country/pakistan", headers={"Accept-Language": "en-IN"})
    assert 'href="/country/india"' in r.get_data(as_text=True) and "India radio stations" in r.get_data(as_text=True)
    r = client.get("/country/pakistan", headers={"Accept-Language": "ur-PK"})
    assert "Pakistan FM by frequency" in r.get_data(as_text=True)


def test_podcast_pages_and_strip_work(client):
    j = client.get("/api/podcasts").get_json()
    assert j["items"] and j["items"][0]["i"] == "1001"
    r = client.get("/podcasts"); assert r.status_code == 200 and "/podcasts/1001" in r.get_data(as_text=True)
    html = client.get("/podcasts/1001").get_data(as_text=True)
    assert "Sample episode 1" in html and 'class="st' in html
    assert client.get("/podcasts/999999").status_code == 404
    assert 'id="pd-ticker"' not in client.get("/").get_data(as_text=True)


def test_podcast_category_pages_work(client):
    assert client.get("/podcasts/c/islamic-scholars").status_code == 200
    assert client.get("/podcasts/c/nope").status_code == 404
    assert "oldest first" in client.get("/podcasts/1001?order=old").get_data(as_text=True)


def test_podcast_seo_titles_sitemap_and_noindex(client):
    import re
    from app.podcasts import CATEGORIES
    for path in ["/podcasts"] + [f"/podcasts/c/{k}" for k in CATEGORIES]:
        html = client.get(path).get_data(as_text=True)
        import html as _h; t = _h.unescape(re.search(r"<title>(.*?)</title>", html).group(1))
        assert len(t) <= 60, (path, t)
        assert 'name="description"' in html and 'rel="canonical"' in html and "ItemList" in html
    assert "noindex" in client.get("/podcasts?q=zzz").get_data(as_text=True)
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/podcasts</loc>" in sm and "/podcasts/c/islamic-scholars</loc>" not in sm and "/podcasts/1001" not in sm


def test_share_picture_is_cheap_and_never_starves_pages(client, monkeypatch):
    """A crawler asking for hundreds of different pictures must get 503 (retry later), not freeze the site."""
    from app import ogcard, public, radio
    st = {"uuid": "9062f97c-7c49-4a6a-be28-4997a06aa002", "name": "Busy Test FM", "country": "Peru",
          "url": "https://example.com/s", "tags": "pop"}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st if u == st["uuid"] else None, "pop"))
    ogcard._cache.clear()
    url = f"/og/station/{st['uuid']}.png"
    assert public._og_slot.acquire(blocking=False)               # someone else is already drawing a picture
    try:
        busy = client.get(url)
        assert busy.status_code == 503 and busy.headers.get("Retry-After") == "60"
    finally:
        public._og_slot.release()
    ok = client.get(url)                                          # free again: drawn and kept
    assert ok.status_code == 200 and ok.data[:4] == b"\x89PNG"
    assert ogcard.is_ready("Busy Test FM", "Peru")
    assert public._og_slot.acquire(blocking=False)               # a picture already drawn is served even when busy
    try:
        assert client.get(url).status_code == 200
    finally:
        public._og_slot.release()


def test_neighbour_lists_only_name_real_countries():
    from app.neighbours import NEIGHBOURS
    for slug, others in NEIGHBOURS.items():
        assert slug in COUNTRY_PAGES, slug
        assert slug not in others, slug
        for n in others:
            assert n in COUNTRY_PAGES, (slug, n)


def test_country_page_links_to_neighbours(client):
    html = client.get("/country/paraguay").get_data(as_text=True)
    assert "Radio from neighbouring countries" in html
    for href in ("/country/bolivia", "/country/brazil", "/country/argentina"):
        assert f'href="{href}"' in html


def test_country_facts_and_regions_helpers():
    from app.public import _country_facts, _state_counts
    stations = [{"state": "Asuncion", "tags": "news, talk"}, {"state": "Asuncion", "tags": "news"},
                {"state": "Central", "tags": "pop"}, {"state": "", "tags": ""}]
    regions = _state_counts(stations)
    assert regions == [("Asuncion", 2), ("Central", 1)]
    text = _country_facts("Paraguay", 4, stations, regions)
    assert "4 live Paraguay radio stations" in text and "news" in text and "Asuncion and Central" in text
    assert _country_facts("Paraguay", 0, [], []) == ""
    assert "1 live Paraguay radio station that" in _country_facts("Paraguay", 1, [], [])


def test_region_filter_is_not_indexed_and_unknown_region_is_ignored(client, monkeypatch):
    from app import public
    sts = [{"uuid": "a", "name": "Radio A", "url": "https://x.example/a", "state": "Asuncion", "tags": "", "country": "Paraguay", "favicon": "", "bitrate": 0},
           {"uuid": "b", "name": "Radio B", "url": "https://x.example/b", "state": "Central", "tags": "pop", "country": "Paraguay", "favicon": "", "bitrate": 64}]
    monkeypatch.setattr(public.radio, "genre_stations", lambda slug: list(sts))
    html = client.get("/country/paraguay?region=Asuncion").get_data(as_text=True)
    assert 'data-uuid="a"' in html and 'data-uuid="b"' not in html and "noindex" in html
    assert "Paraguay · Asuncion" in html                     # no tags: the region is shown instead
    full = client.get("/country/paraguay").get_data(as_text=True)
    assert 'data-uuid="a"' in full and 'data-uuid="b"' in full and "Asuncion (1)" in full and "noindex" not in full
    other = client.get("/country/paraguay?region=Nowhere").get_data(as_text=True)
    assert 'data-uuid="a"' in other and 'data-uuid="b"' in other


def test_every_country_page_has_neighbours():
    from app.neighbours import NEIGHBOURS
    assert set(COUNTRY_PAGES) <= set(NEIGHBOURS)


def _region_stations():
    mk = lambda i, state: {"uuid": f"u{i}", "name": f"Radio {i}", "url": f"https://x.example/{i}", "state": state, "tags": "pop",
                           "country": "Paraguay", "favicon": "", "bitrate": 64}
    return [mk(1, "Asunción"), mk(2, "Asunción"), mk(3, "Asunción"), mk(4, "Central"), mk(5, "Central")]


def test_region_page_exists_only_with_enough_stations(client, monkeypatch):
    from app import public
    monkeypatch.setattr(public.radio, "genre_stations", lambda slug: _region_stations())
    r = client.get("/country/paraguay/asuncion")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "Radio Asunción, Paraguay" in html and 'data-uuid="u1"' in html and 'data-uuid="u4"' not in html
    assert "noindex" not in html and 'href="/country/paraguay/asuncion"' in html
    for gone in ("central", "nowhere"):                  # 2 stations (too thin) or none: no own page, but never a 404 —
        r = client.get(f"/country/paraguay/{gone}")      # a city page whose count fell below 3 sends people to its country
        assert r.status_code == 301 and r.headers["Location"].endswith("/country/paraguay")
    assert client.get("/country/nowhere/asuncion").status_code == 404
    country = client.get("/country/paraguay").get_data(as_text=True)
    assert 'href="/country/paraguay/asuncion"' in country and "?region=Central" in country


def test_region_pages_are_in_the_sitemap(client, app):
    import json
    from app.db import get_db, utcnow
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM station_cache WHERE cache_key = ?", ("genre:paraguay",))
        db.execute("INSERT INTO station_cache (cache_key, body, fetched_at) VALUES (?, ?, ?)",
                   ("genre:paraguay", json.dumps(_region_stations()), utcnow()))
        db.commit()
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/country/paraguay/asuncion</loc>" in sm and "/country/paraguay/central" not in sm


def test_country_titles_use_the_words_people_search():
    assert TOPICS["paraguay"]["seo_title"] == "Radio Paraguay Live — Paraguay Radio Stations Online"
    assert "Paraguay radio stations" in TOPICS["paraguay"]["description"]
    assert TOPICS["new-zealand"]["seo_title"] == "Radio New Zealand Live — New Zealand Radio Stations Online"


def test_a_city_has_one_page_and_its_old_copy_redirects(client):
    from app.topics import TOPIC_ALIASES, CITY_SLUGS
    firsts = [TOPICS[s]["paths"][0] for s in CITY_SLUGS]
    assert len(firsts) == len(set(firsts))                 # no two city pages show the same stations
    assert TOPIC_ALIASES.get("vienna-at") == "vienna" and "vienna-at" not in TOPICS
    r = client.get("/genre/vienna-at")
    assert r.status_code == 301 and r.headers["Location"].endswith("/genre/vienna")
    assert client.get("/genre/vienna").status_code == 200
    assert client.get("/genre/not-a-city-xyz").status_code == 404


def test_removed_people_not_listed():
    from app.people import PEOPLE_DATA
    text = "|".join(PEOPLE_DATA.values())
    for name in ("Narendra Modi", "Benjamin Netanyahu", "Amit Shah", "Yogi Adityanath"):
        assert name not in text


def test_failed_news_fetch_is_not_marked_checked(monkeypatch):
    from app import headlines, public, create_app
    app = create_app({"TESTING": True, "SECRET_KEY": "x" * 40})
    monkeypatch.setattr(headlines, "demo_person_news", lambda name, upcoming=False: None)
    with app.app_context():
        assert public._person_news("elon-musk") == []
        assert public._stored_checked("elon-musk") is False


def test_trending_topic_pages(app, client):
    from app import public
    ctx = app.app_context()
    ctx.push()
    public._TREND_PAGES.clear()
    items = [{"t": "Big match tonight in Lahore", "s": "Daily Paper", "u": "https://news.test/a"},
             {"t": "Fans fill the stadium", "s": "Sports Desk", "u": "https://news.test/b"},
             {"t": "Sexy leaked video goes viral", "s": "Gossip", "u": "https://news.test/c"}]
    slug = public._trend_save("Pakistan vs England", "sports", "/genre/sports", items)
    assert slug == "pakistan-vs-england"
    html = client.get("/trending/pakistan-vs-england").get_data(as_text=True)
    assert "Big match tonight in Lahore" in html and "Fans fill the stadium" in html
    assert "Sexy" not in html and "news.test" not in html            # no adult headline, no outbound link
    assert client.get("/trending/never-seen").status_code == 404
    assert public._trend_save("Adult porn topic", "news", "/genre/news", items) is None
    assert public._trend_save("Thin topic", "news", "/genre/news", items[:1]) is None
    assert public._trend_save("Budget news", "news", "/genre/news", items) == "budget-news"
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/trending/budget-news" in sm and "/trending/pakistan-vs-england" not in sm    # matches and films: for visitors, not for Google
    assert "noindex" in html and "noindex" not in client.get("/trending/budget-news").get_data(as_text=True)
    public._TREND_PAGES.clear()
    ctx.pop()


def test_adult_headlines_and_topics_are_dropped():
    from app import headlines
    feed = ("<rss><channel>" + "".join(f"<item><title>{t} - Paper</title><link>https://n.test/{i}</link></item>" for i, t in enumerate(
        ["Calm budget news", "Sexual content row", "Lingerie brand opens", "Stripper arrested", "Rapist jailed", "Good cricket win"])) + "</channel></rss>")
    out = [x["t"] for x in headlines.parse(feed)]
    assert out == ["Calm budget news", "Good cricket win"]


def test_quick_row_under_header(client):
    html = client.get("/").get_data(as_text=True)
    assert 'class="mbar"' in html and "Sign in" in html and "Sign up free" in html and "Favourites" in html
    assert 'id="a2hs-bar"' in html and 'id="a2hs-bar-help"' in html


def test_member_stays_signed_in_for_a_year(app, client):
    from tests.conftest import signup
    assert app.config["PERMANENT_SESSION_LIFETIME"].total_seconds() == 365 * 86400 if hasattr(app.config["PERMANENT_SESSION_LIFETIME"], "total_seconds") else app.config["PERMANENT_SESSION_LIFETIME"] == 365 * 86400
    signup(client)
    with client.session_transaction() as s:
        assert s.permanent and s.get("uid")


def test_topic_news_search_is_not_an_exact_phrase(monkeypatch):
    from app import headlines
    seen = []
    monkeypatch.setattr(headlines, "_fetch", lambda url, limit=6, strict=False: seen.append(url) or [])
    headlines._people.clear()
    headlines.person_news("south africa vs bangladesh", exact=False)
    headlines.person_news("Imran Khan")
    assert "%22south" not in seen[0] and "%22Imran" in seen[1]


def test_more_mentors_and_motivational_speakers_listed():
    from app.topics import TOPICS
    for k in ("robin-sharma", "andrew-huberman", "qasim-ali-shah", "sandeep-maheshwari", "nassim-nicholas-taleb"):
        assert k in TOPICS and TOPICS[k].get("people")


def test_menu_does_not_repeat_the_quick_row(client):
    html = client.get("/").get_data(as_text=True)
    assert html.count("mb-dup") >= 2 and 'class="mbar"' in html


def test_trending_strip_opens_topic_page_when_it_exists(app):
    from app import public
    with app.app_context():
        public._TREND_PAGES.clear()
        rows = [{"term": "Pakistan vs England", "href": "/genre/sports", "action": "▶ Live commentary", "kind": "sports"},
                {"term": "Unknown thing", "href": "/genre/news", "action": "▶ News radio", "kind": "news"}]
        public._trend_save("Pakistan vs England", "sports", "/genre/sports", [{"t": "One", "s": "A"}, {"t": "Two", "s": "B"}])
        out = public._trend_rows(rows)
        assert out[0]["href"] == "/trending/pakistan-vs-england" and out[0]["action"] == "Latest news"
        assert out[1]["href"] == "/genre/news"
        public._TREND_PAGES.clear()


def test_share_button_on_pages(client):
    assert "data-share-page" in client.get("/").get_data(as_text=True)


def _met_block(temp=31.4, sym="lightrain", days=2):
    from datetime import datetime, timedelta, timezone
    base = datetime(2026, 11, 23, 0, 0, tzinfo=timezone.utc)
    series = []
    for h in range(days * 24):
        t = base + timedelta(hours=h)
        series.append({"time": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "data": {"instant": {"details": {"air_temperature": temp - 6 + (h % 24) / 2, "relative_humidity": 40, "wind_speed": 2.5}},
                                                                             "next_1_hours": {"summary": {"symbol_code": sym + "_day"}}, "next_6_hours": {"summary": {"symbol_code": sym}}}})
    return {"properties": {"timeseries": series}}


def test_weather_pages(app, client):
    from app import weather
    weather._DATA.clear()
    names = [c[0] for c in weather.CITIES]
    got = weather.refresh_all(lambda url: _met_block())
    assert got == len(names)
    html = client.get("/weather/lahore").get_data(as_text=True)
    assert "Lahore Weather Today" in html and "25°C" in html and "Light rain" in html and "data-share-page" in html
    assert client.get("/weather/atlantis").status_code == 404
    assert "Lahore weather" in client.get("/weather").get_data(as_text=True)
    assert "/weather/lahore" in client.get("/sitemap.xml").get_data(as_text=True)
    weather._DATA.clear()
    assert client.get("/weather/lahore").status_code == 503


def test_todays_news_page(client):
    from app import today
    today._DATA.update(t=0.0, sections={})
    feed = lambda url: [{"t": f"Headline {i} here", "s": "Paper", "u": "https://n.test/x"} for i in range(5)]
    assert today.refresh_all(feed, pause=0) == len(today.SECTIONS)
    html = client.get("/today").get_data(as_text=True)
    assert "World headlines" in html and "Headline 1 here" in html and "n.test" not in html and "data-share-page" in html
    assert "/today" in client.get("/sitemap.xml").get_data(as_text=True)
    today._DATA.update(t=0.0, sections={})
    empty = client.get("/today")
    assert empty.status_code == 200 and "being loaded" in empty.get_data(as_text=True) and "noindex" in empty.get_data(as_text=True)
    assert "/today" not in client.get("/sitemap.xml").get_data(as_text=True)


def test_weather_gadget(client):
    from app import weather
    assert 'id="wx-chip"' in client.get("/").get_data(as_text=True)
    weather._DATA.clear()
    r = client.get("/api/weather-chip")
    assert r.get_json() == {} and "no-store" in r.headers["Cache-Control"]
    weather._DATA["lahore"] = {"t": 1, "temp": 29, "feels": 30, "hum": 40, "wind": 5, "text": "Light rain", "days": [{"d": "2026-11-23", "hi": 31, "lo": 18, "text": "Rain", "rain": 40}]}
    r = client.get("/api/weather-chip", headers={"Accept-Language": "en-PK"})
    assert r.get_json()["href"] == "/weather/lahore" and r.get_json()["temp"] == 29 and "🌧" in r.get_json()["icon"]
    weather._DATA.clear()


def test_weather_of_the_visitors_own_town():
    from app import weather
    weather._PLACES.clear()
    block = _met_block(18.2, "cloudy", 1)
    calls = []
    def fake(url):
        calls.append(url)
        return {"results": [{"name": "Gilgit", "latitude": 35.9, "longitude": 74.3}]} if "geocoding" in url else block
    info = weather.fetch_place("PK", "Gilgit", fake)
    assert info["name"] == "Gilgit" and info["temp"] == 12 and info["text"] == "Overcast" and "countryCode=PK" in calls[0]
    assert weather.place("PK", "Gilgit")["temp"] == 12            # saved: no new lookup
    assert weather.fetch_place("PK", "Nowhereville", lambda url: {"results": []})["none"] is True
    assert weather.place("PK", "Nowhereville") is None
    assert weather.place("PK", "<script>") is None and weather.place("Pakistan", "Gilgit") is None
    weather._PLACES.clear()


def test_uk_and_quran_titles_use_the_words_people_search():
    # Search Console, Dec 2026: /country/uk showed at 17-29 for "play radio uk", "listen radio free", "play radio online";
    # /genre/quran at 20 for "quran listen". Titles carry those words and stay within 60 characters.
    uk, quran = TOPICS["uk"], TOPICS["quran"]
    assert "Play" in uk["seo_title"] and "Listen" in uk["seo_title"] and len(uk["seo_title"]) <= 60
    assert "Listen to Quran" in quran["seo_title"] and len(quran["seo_title"]) <= 60
    assert uk["description"].startswith("Play UK radio online free")
    assert quran["description"].startswith("Listen to the Quran online free")


def test_pages_with_search_console_descriptions_show_them(client):
    # The about text used to replace every description; the ones written from Search Console words must reach the page.
    import re as _re
    for path, start in (("/country/uk", "Play UK radio online free"), ("/genre/quran", "Listen to the Quran online free")):
        html = client.get(path).get_data(as_text=True)
        desc = _re.search(r'name="description" content="([^"]*)"', html).group(1)
        assert desc.startswith(start), (path, desc)
    html = client.get("/country/germany").get_data(as_text=True)               # other pages keep their own about text
    assert _re.search(r'name="description" content="Free live ', html)


def test_no_country_flag_tiles_on_pages(client):
    for path in ("/", "/radio"):
        assert "it-countries" not in client.get(path).get_data(as_text=True), path


def test_types_with_written_text_are_for_google_and_plain_ones_are_followed(client):
    # Quran, Naat, Qawwali ... have their own written text: Google lists them. Other types are left out, but
    # "noindex, follow" lets Google reach the station pages through them.
    import re as _re
    from app.about_text import GENRE_ABOUT
    assert "quran" in GENRE_ABOUT and "naat" in GENRE_ABOUT
    head = client.get("/genre/quran").get_data(as_text=True).split("</head>")[0]
    assert "noindex" not in head
    plain = next(k for k, t in TOPICS.items() if t["kind"] == "genre" and not t.get("people") and k not in GENRE_ABOUT
                 and t.get("group") != "Cities")
    robots = _re.search(r'name="robots" content="([^"]*)"', client.get(f"/genre/{plain}").get_data(as_text=True)).group(1)
    assert robots.startswith("noindex") and "nofollow" not in robots


def test_search_console_words_dec21_reach_titles_and_descriptions(client):
    # Search Console, 21 Dec 2026: /country/syria at 23 for "syria fm", /genre/sports at 13 for
    # "cricket commentary radio station frequency", /country/uk at 12 for "free online radio stations uk".
    import re as _re
    assert TOPICS["syria"]["seo_title"].startswith("Syria FM") and len(TOPICS["syria"]["seo_title"]) <= 60
    assert "Cricket Commentary" in TOPICS["sports"]["seo_title"] and len(TOPICS["sports"]["seo_title"]) <= 60
    assert "free online radio stations from the UK" in TOPICS["uk"]["description"]
    html = client.get("/country/syria").get_data(as_text=True)
    assert "Syria FM Radio Live" in html.split("</title>")[0]
    desc = _re.search(r'name="description" content="([^"]*)"', html).group(1)
    assert "Syria FM" in desc


def test_footer_is_grouped_and_finance_weather_are_in_the_small_more_section(client):
    # SEO plan (Dec 2026): footer silos Radio hubs / Audio formats / Tools & app; finance, weather and news sit in a small
    # "More from Sur Music" part, so their pages keep a link; the notice box no longer says "we are improving".
    html = client.get("/country/uk").get_data(as_text=True)
    foot = html.split("<footer", 1)[1]
    hubs = foot.split('aria-label="Radio hubs"', 1)[1].split("</nav>", 1)[0]
    main_part, more = hubs.split("More from Sur Music", 1)
    for href in ("/country/pakistan", "/pakistan-fm-radio", "/top-100", "/radio-stations"):
        assert f'href="{href}"' in main_part
    for href in ("/markets", "/weather", "/today", "/trending"):
        assert f'href="{href}"' in more and f'href="{href}"' not in main_part
    formats = foot.split('aria-label="Audio formats"', 1)[1].split("</nav>", 1)[0]
    assert all(f'href="{h}"' in formats for h in ("/bollywood", "/genre/ghazal", "/genre/quran", "/podcasts"))
    tools = foot.split('aria-label="Tools and app"', 1)[1].split("</nav>", 1)[0]
    assert all(f'href="{h}"' in tools for h in ("/download", "/my-music", "/accessibility", "/blog"))
    assert "We are improving Sur Music" not in html and "Help us make Sur Music better" in html


def test_hub_and_spoke_links(client):
    import re as _re
    home = client.get("/").get_data(as_text=True)
    hubs = home.split('aria-label="Main radio hubs"', 1)[1].split("</nav>", 1)[0]
    assert all(f'href="{h}"' in hubs for h in ("/top-100", "/radio-stations", "/podcasts", "/blog", "/download"))
    assert "/genre/quran" not in hubs and "/bollywood" not in hubs              # neutral: no faith or country preferred
    quran = client.get("/genre/quran").get_data(as_text=True)                    # a type page links back to its guides
    part = quran.split("Radio guides for", 1)[1].split("</nav>", 1)[0]
    assert 'href="/blog/listen-quran-radio-online-free"' in part and 'href="/blog"' in part
    assert "Listen with the screen off on the Sur Music Android app" in quran
    lahore = client.get("/genre/lahore").get_data(as_text=True).split("More cities nearby", 1)[1].split("</nav>", 1)[0]
    assert 'href="/pakistan-fm-radio"' in lahore and len(_re.findall(r'href="/genre/', lahore)) <= 4
    fm = client.get("/pakistan-fm-radio").get_data(as_text=True)
    assert 'href="/genre/lahore"' in fm and 'href="/genre/ghazal"' in fm and 'href="/genre/urdu"' in fm


def test_descriptive_all_links_and_two_sentence_intros(client):
    import re as _re
    html = client.get("/radio").get_data(as_text=True)
    assert "All →</a>" not in html and "stations →</a>" in html
    one = [k for k, t in TOPICS.items() if t["kind"] in ("genre", "country") and not t.get("people")
           and len([x for x in _re.split(r"(?<=[.!?])\s+", t["intro"].strip()) if x]) < 2]
    assert not one, one[:10]
    assert "Breadcrumb" in client.get("/search").get_data(as_text=True)


def test_pakistan_hub_city_pages_with_own_text_are_offered_to_google(client, monkeypatch):
    from app import radio
    many = [{"uuid": f"c{i}", "name": f"City FM {i}", "url": "https://s.test/live", "favicon": "", "country": "Pakistan",
             "tags": "music", "bitrate": 128, "clicks": 9 - i} for i in range(5)]
    monkeypatch.setattr(radio, "genre_stations", lambda slug: many)
    html = client.get("/genre/lahore").get_data(as_text=True)
    assert "noindex" not in html.split("</head>")[0] and "capital of Punjab" in html


def test_long_guides_keep_their_text_but_only_five_inline_links(client):
    import re as _re
    from app import blog
    for slug in blog.CARD_LINK_POSTS:
        html = client.get(f"/blog/{slug}").get_data(as_text=True)
        body = html.split('class="prose card blog-body">', 1)[1].split("</div>", 1)[0]
        inline = _re.findall(r'<a href="/', body)
        assert len(inline) <= 5, (slug, len(inline))
        cards = html.split("Stations and pages in this guide", 1)[1].split("</nav>", 1)[0]
        assert len(_re.findall(r'class="chip" href="/', cards)) >= 1
        words = _re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", blog.BY_SLUG[slug]["body"])
        plain = _re.sub(r"<[^>]+>", "", body)
        assert words.split("\n")[0][:60] in plain                                 # the text itself is not cut
    other = client.get("/blog/listen-to-home-country-radio-abroad").get_data(as_text=True)
    assert "Stations and pages in this guide" not in other                          # other guides are unchanged


def test_new_guides_are_long_original_and_link_to_live_pages(client):
    import re as _re
    from app.blog_more1 import POSTS as a
    from app.blog_more2 import POSTS as b
    from app.blog_more3 import POSTS as c
    new = a + b + c
    assert len(new) >= 20 and len({p["slug"] for p in new}) == len(new)
    for p in new:
        words = len(_re.sub(r"[#*\[\]()]", " ", p["body"]).split())
        assert 600 <= words <= 1000, (p["slug"], words)
        assert len(p["title"]) <= 60, p["slug"]
        html = client.get(f"/blog/{p['slug']}").get_data(as_text=True)
        body = html.split('class="prose card blog-body">', 1)[1].split("</div>", 1)[0]
        assert len(_re.findall(r'<a href="/', body)) <= 5, p["slug"]
        for href in _re.findall(r"\]\((/[^)]+)\)", p["body"]):
            assert client.get(href).status_code == 200, (p["slug"], href)


def test_key_countries_and_top_stations_have_their_own_100_to_200_words(client, monkeypatch):
    from app.about_text import COUNTRY_ABOUT
    from app.public import ICON_COUNTRIES
    from app.station_about import STATION_ABOUT, STATION_ABOUT_MORE
    for k in ICON_COUNTRIES:
        assert 100 <= len(" ".join(COUNTRY_ABOUT[k]).split()) <= 200, k
    for k, text in STATION_ABOUT.items():
        assert 100 <= len((text + " " + STATION_ABOUT_MORE[k]).split()) <= 200, k
    from app import public, radio
    st = {"uuid": "598c4d0e-6b06-43fb-bff4-717c591213a9", "name": "BBC World Service", "url": "https://s.test/bbc",
          "favicon": "", "country": "The United Kingdom", "language": "english", "tags": "news", "bitrate": 64, "clicks": 9}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st if u == st["uuid"] else None, ""))
    html = client.get(public.station_path(st)).get_data(as_text=True)
    assert "international radio service, broadcasting news" in html
    assert 'name="description" content="BBC World Service is the BBC' in html


def test_google_starter_guide_fixes(client, monkeypatch):
    """Dec 2026, after Google's SEO starter guide: crawlers skip the language switch, every region page has a link,
    a page without stations is not in the sitemap, one main heading on About."""
    import json as _json
    from app import radio
    from app.db import get_db
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert robots.count("Disallow: /lang/") == robots.count("Disallow: /search")
    assert client.get("/about").get_data(as_text=True).count("<h1") == 1
    islam = client.get("/islam").get_data(as_text=True)
    for g in ("hadith", "majlis", "madani"):
        assert f'href="/genre/{g}"' in islam
    rows = [{"uuid": f"ffffffff-{r:04d}-{n:04d}-0000-000000000000", "name": f"R{r} S{n}", "url": "https://x.example/s", "country": "Peru",
             "state": f"Region {r:02d}", "tags": "pop", "language": "spanish", "clicks": 100 - r} for r in range(20) for n in range(3)]
    monkeypatch.setattr(radio, "genre_stations", lambda slug: rows)
    html = client.get("/country/peru").get_data(as_text=True)
    assert all(f'href="/country/peru/region-{r:02d}"' in html for r in range(20))
    with client.application.app_context():
        db = get_db()
        db.execute("DELETE FROM station_cache WHERE cache_key = ?", ("genre:qawwali",))
        db.execute("INSERT INTO station_cache (cache_key, body, fetched_at) VALUES (?, ?, ?)", ("genre:qawwali", _json.dumps([]), "2026-12-22T00:00:00+00:00"))
        db.commit()
    assert "/genre/qawwali</loc>" not in client.get("/sitemap.xml").get_data(as_text=True)


def test_footer_links_our_other_websites(client):
    foot = client.get("/").get_data(as_text=True).split("<footer", 1)[1]
    for u in ("https://crawlo.mousainternational.com", "https://tools.mousainternational.com"):
        assert foot.count(f'href="{u}"') == 1
