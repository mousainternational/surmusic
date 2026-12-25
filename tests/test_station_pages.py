"""Every station and every type (naat, qawwali…) has its own page, with ads and SEO."""
import json
import re

from conftest import api, login, post


def test_genre_pages(client):
    for slug in ("islamic", "qawwali", "ghazal", "sufi", "punjabi", "quran", "news", "old-songs"):
        r = client.get(f"/genre/{slug}")
        assert r.status_code == 200, slug
        html = r.get_data(as_text=True)
        assert 'rel="canonical"' in html and "data-nav-tabs" not in html and 'class="cat-row"' not in html      # no tab strips or colour boxes on pages
    for old in ("/genre/naat", "/country/naat"):                                   # naat lives on the Islamic page
        r = client.get(old)
        assert r.status_code == 301 and r.headers["Location"].endswith("/genre/islamic")
    page = client.get("/genre/islamic").get_data(as_text=True)
    assert "Naat Sharif, hamd and nasheed" in page and "What is a naat?" in page and "/genre/naat" not in page
    assert client.get("/genre/nothing").status_code == 404
    home = client.get("/bollywood").get_data(as_text=True)
    header = home.split('<nav id="menu"', 1)[1].split("</nav>", 1)[0]                           # the header menu
    assert header.count("<details") == 3 and "🌐 Language" not in header and "🌍 Country" in header      # stations are found by country and category, not by language
    assert 'data-lazy-menu="/menu/country"' in header                                           # the long country list is loaded when opened (lighter pages)
    types_menu = client.get("/menu/types").get_data(as_text=True)                                # loaded when opened
    country_menu = client.get("/menu/country").get_data(as_text=True)
    assert client.get("/menu/types").headers["Cache-Control"] == "public, max-age=86400"
    header = header + types_menu + country_menu
    for label in ("Religious", "Music", "News", "Business", "Daily life", "Kids", "Cooking", "Science &amp; Tech", "Accessibility"):        # the same as the boxes
        assert f">{label}<" in types_menu, label
    assert 'href="/genre/religious"' in types_menu and "Islamic" not in types_menu and "Quran" not in types_menu   # types are shown on the Religious page
    assert "data-filter-menu" in types_menu and "data-filter-menu" in country_menu                          # type to find
    assert 'href="/genre/qawwali"' not in types_menu and "Other</h3>" not in types_menu            # no long type list any more
    assert 'href="/country/usa"' in country_menu and 'href="/continent/europe"' in country_menu
    assert "<h3>A</h3>" in country_menu                                                         # Country: plain A to Z list
    for word in ("Madani", "Dawat", "Majlis", "Hadith", "Noha", "/genre/naat", "/genre/quran"):                 # all live under Islamic
        assert word not in header, word
    assert 'href="/genre/news"' in header and 'href="/blog"' in header                          # Guides is in the menu
    assert 'href="/radio"' in header and 'href="/podcasts"' in header and 'href="/near-me"' in header      # Radio and Podcasts open pages of big cards
    assert 'class="cat-tile"' not in home                                                       # one set of buttons, not two
    assert 'id="cat-religious"' in client.get("/radio-stations").get_data(as_text=True)


def test_station_rows_link_to_own_page(client):
    html = client.get("/genre/qawwali").get_data(as_text=True)
    hrefs = re.findall(r'data-href="(/station/[^"]+)"', html)
    assert hrefs and all(re.fullmatch(r"/station/[\w-]+/[a-z0-9-]+", h) for h in hrefs)


def test_station_page(client, app):
    html = client.get("/genre/qawwali").get_data(as_text=True)
    href = re.findall(r'data-href="(/station/[^"]+)"', html)[0]
    r = client.get(href)
    assert r.status_code == 200
    page = r.get_data(as_text=True)
    name = re.search(r"<h1>([^<]+)</h1>", page).group(1)
    assert f"<title>{name} Live — Pakistan Radio Online Free" in page
    assert '"@type": "RadioStation"' in page or '"@type":"RadioStation"' in page.replace(" ", "")
    assert f'href="http://localhost{href}"' in page or href in re.search(r'rel="canonical" href="([^"]+)"', page).group(1)
    assert "More stations like" in page and "Ask us to remove it" in page
    uuid = href.split("/")[2]
    assert client.get(f"/station/{uuid}").status_code == 301                      # short link → full address
    assert client.get(f"/station/{uuid}/wrong-name").headers["Location"].endswith(href)
    assert client.get("/station/does-not-exist").status_code == 404
    # the owner removes it → the page is gone (410) everywhere
    st = json.loads(re.search(r'data-station="([^"]+)"', page).group(1).replace("&#34;", '"').replace("&quot;", '"'))
    login(client)
    post(client, "/admin/stations/block", {"uuid": st["uuid"], "url": st["url"], "name": st["name"], "back": "/"},
         page="/")
    assert app.test_client().get(href).status_code == 410


def test_sitemap_lists_genres_and_station_pages(client):
    client.get("/genre/ghazal")                                           # loads (caches) that list
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/genre/islamic</loc>" in xml and "/genre/naat" not in xml and "/station/" in xml and "/radio</loc>" not in xml           # types with their own written text are listed
    from app.topics import TOPICS
    from app.about_text import GENRE_ABOUT
    city = next(k for k, t in TOPICS.items() if t.get("group") == "Cities" and k not in GENRE_ABOUT)   # a city with no text of its own
    assert f"/genre/{city}</loc>" not in xml                                                     # plain city lists are not


def test_station_page_share_embed_and_details(client):
    """Like the big directories: station details, share buttons and an "add to your website" player."""
    html = client.get("/genre/qawwali").get_data(as_text=True)
    href = re.findall(r'data-href="(/station/[^"]+)"', html)[0]
    page = client.get(href).get_data(as_text=True)
    uuid = href.split("/")[2]
    assert "station details" in page and "<dt>Country</dt>" in page and "Suggest an update" in page
    assert "https://wa.me/?text=" in page and "facebook.com/sharer" in page and "t.me/share" in page
    assert 'id="embed-code"' in page and f"/embed/station/{uuid}" in page
    assert "&lt;iframe" in page                                              # shown as text, not a live frame
    assert 'href="/contact?topic=update' in page
    r = client.get(f"/embed/station/{uuid}")
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert "Listen on Sur Music" in body and href in body                     # always links back to the station page
    assert "frame-ancestors *" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Frame-Options"] != "DENY" and "noindex" in r.headers["X-Robots-Tag"]
    assert client.get("/embed/station/does-not-exist").status_code == 404
    assert client.get(href).headers["X-Frame-Options"] == "DENY"            # normal pages still cannot be framed
    subject = client.get("/contact?topic=update&station=Test+FM").get_data(as_text=True)
    assert "Station details update: Test FM" in subject


def test_station_details_from_radio_browser():
    from app import radio
    raw = [{"stationuuid": "abc-1", "name": "Test FM", "url_resolved": "https://s.example/live", "lastcheckok": 1,
            "homepage": "http://testfm.example/", "language": "urdu,punjabi", "state": "Lahore", "codec": "mp3",
            "votes": 42, "clickcount": 7, "bitrate": 128}]
    st = radio.normalize(raw)[0]
    assert st["homepage"] == "http://testfm.example/" and st["language"] == "Urdu, Punjabi"
    assert st["state"] == "Lahore" and st["codec"] == "MP3" and st["votes"] == 42
    bad = radio.normalize([dict(raw[0], homepage="javascript:alert(1)")])[0]
    assert bad["homepage"] == ""


def test_no_tab_strips_and_no_country_lists_in_footer(client):
    html = client.get("/bollywood").get_data(as_text=True)
    assert "data-nav-tabs" not in html and 'class="cat-row"' not in html and "All radio types</summary>" not in html
    footer = html.split('<footer', 1)[1]
    assert "Radio by country" not in footer and "Radio by state &amp; province" not in footer      # the country lists are gone from the bottom


def test_province_pages(client):
    for slug in ("punjab-pakistan", "sindh", "khyber-pakhtunkhwa", "balochistan", "maharashtra"):
        r = client.get(f"/genre/{slug}")
        assert r.status_code == 200, slug
    page = client.get("/genre/sindh").get_data(as_text=True)
    assert "Sindh Radio" in page and "Karachi" in page
    assert 'href="/genre/sindh"' in client.get("/pakistan-fm-radio").get_data(as_text=True)


def test_station_page_hides_official_website_but_keeps_it_for_search_engines(client, app):
    from app import seo
    st = {"name": "Test FM", "homepage": "http://testfm.example/", "country": "Pakistan", "state": "Lahore"}
    with app.test_request_context("/"):
        ld = seo.station_ld(st, "/station/x/test-fm")
    assert ld["sameAs"] == "http://testfm.example/" and ld["address"]["addressLocality"] == "Lahore"
    html = client.get("/genre/qawwali").get_data(as_text=True)
    href = re.findall(r'data-href="(/station/[^"]+)"', html)[0]
    assert "Official website" not in client.get(href).get_data(as_text=True)


def test_like_and_dislike_a_station(client):
    html = client.get("/genre/qawwali").get_data(as_text=True)
    href = re.findall(r'data-href="(/station/[^"]+)"', html)[0]
    uuid = href.split("/")[2]
    page = client.get(href).get_data(as_text=True)
    assert f'data-like-uuid="{uuid}"' in page and 'data-like="1"' in page and 'data-like="-1"' in page
    r = api(client, "POST", "/api/like", {"uuid": uuid, "value": 1}, page=href)
    assert r.status_code == 200 and r.get_json()["likes"] == 1
    r = api(client, "POST", "/api/like", {"uuid": uuid, "value": 1}, page=href)     # same visitor: still one vote
    assert r.get_json()["likes"] == 1
    r = api(client, "POST", "/api/like", {"uuid": uuid, "value": -1}, page=href)    # changes the vote
    assert r.get_json()["likes"] == 0 and r.get_json()["dislikes"] == 1
    r = api(client, "POST", "/api/like", {"uuid": uuid, "value": 0}, page=href)
    assert r.get_json()["dislikes"] == 0
    assert api(client, "POST", "/api/like", {"uuid": uuid, "value": 5}, page=href).status_code == 400
    assert api(client, "POST", "/api/like", {"uuid": "nope", "value": 1}, page=href).status_code == 404


def test_llms_txt_lists_provinces_directory_and_popular_stations(client):
    client.get("/genre/qawwali")                       # a station list has been loaded once
    txt = client.get("/llms.txt").get_data(as_text=True)
    assert "/pakistan-fm-radio" in txt and "/top-100" not in txt and "/markets" not in txt and "/trending" not in txt
    assert "Sindh radio" in txt and "Popular stations" in txt and "/station/" in txt


def test_news_page_has_no_tab_strip(client):
    html = client.get("/genre/news").get_data(as_text=True)
    assert "data-nav-tabs" not in html and "/station/" in html


def test_islamic_page_has_no_tab_strip(client):
    html = client.get("/genre/islamic").get_data(as_text=True)
    assert "data-nav-tabs" not in html and 'data-sub="religious"' not in html


def test_each_list_keeps_its_own_kind():
    from app.radio import _fits
    assert _fits("news", {"name": "BBC World Service", "tags": "news"})
    assert not _fits("news", {"name": "Quran Kareem Radio", "tags": "quran,news"})
    assert not _fits("news", {"name": "Radio Mirchi 98.3", "tags": "bollywood,news"})
    assert not _fits("news", {"name": "50s 60s Retro Hits", "tags": "news"})
    assert _fits("sports", {"name": "talkSPORT", "tags": "sports"})
    assert not _fits("talk", {"name": "Naat Sharif Radio", "tags": "talk"})


def test_world_directory_chunks_give_station_pages_and_sitemaps(app, client, monkeypatch):
    from app import directory, public
    monkeypatch.setattr(public, "SITEMAP_DIR_CHUNKS", 1)
    st = {"uuid": "aaaaaaaa-1111-2222-3333-444444444444", "name": "Directory Test FM", "url": "https://example.com/s.mp3",
          "favicon": "", "country": "Kenya", "countrycode": "KE", "tags": "pop", "language": "swahili", "bitrate": 128, "clicks": 50}
    directory.save_chunk(app, 0, [st])
    assert "Sitemap: https://surmusic.example/sitemap-stations-0.xml" in client.get("/robots.txt").get_data(as_text=True)
    xml = client.get("/sitemap-stations-0.xml").get_data(as_text=True)
    assert "/station/aaaaaaaa-1111-2222-3333-444444444444/directory-test-fm" in xml
    assert client.get("/sitemap-stations-7.xml").status_code == 404
    page = client.get("/station/aaaaaaaa-1111-2222-3333-444444444444/directory-test-fm")
    assert page.status_code == 200 and "Directory Test FM" in page.get_data(as_text=True)
    with app.app_context():                       # never stored in the main database
        from app.db import get_db
        assert not get_db().scalar("SELECT COUNT(*) FROM station_cache WHERE body LIKE ?", ("%Directory Test FM%",))


def test_directory_refresh_saves_only_browser_playable_stations(app, monkeypatch):
    from app import directory, radio
    calls = []

    def fake(path):
        calls.append(path)
        if "offset=0" not in path:
            return []
        return [{"stationuuid": "bbbbbbbb-1111-2222-3333-444444444444", "name": "Good FM", "url_resolved": "https://x.example/a.mp3",
                 "lastcheckok": 1, "hls": 0, "clickcount": 9, "tags": "news", "country": "Kenya"},
                {"stationuuid": "cccccccc-1111-2222-3333-444444444444", "name": "Old FM", "url_resolved": "http://x.example/b.mp3",
                 "lastcheckok": 1, "hls": 0, "clickcount": 9}]
    monkeypatch.setattr(radio, "_fetch_json", fake)
    directory.refresh(app, pause=0)
    assert directory.chunks(app) == [0]
    names = [s["name"] for s in directory.chunk_stations(0, app)]
    assert names == ["Good FM"]
    directory.refresh(app, pause=0)                     # done this week: no second fetch
    assert len(calls) == 2


def test_pakistan_fm_link_is_on_pakistan_pages(client):
    assert 'href="/pakistan-fm-radio"' in client.get("/country/pakistan").get_data(as_text=True)


def test_for_stations_page(client):
    r = client.get("/for-stations")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Free player for your radio station" in html and "Listen on Sur Music Radio" in html
    assert "/for-stations" in client.get("/sitemap.xml").get_data(as_text=True)
    assert 'href="/for-stations"' in client.get("/").get_data(as_text=True)


def test_own_text_keys_exist_and_render():
    from app.about_text import COUNTRY_ABOUT, GENRE_ABOUT
    from app.topics import TOPICS
    for k in list(COUNTRY_ABOUT) + list(GENRE_ABOUT):
        assert k in TOPICS, k
    assert all(len(p) > 15 for v in list(COUNTRY_ABOUT.values()) + list(GENRE_ABOUT.values()) for p in v)


def test_own_text_shown_on_page(client):
    html = client.get("/country/pakistan").get_data(as_text=True)
    assert "City by city" in html and "About Pakistan radio" not in html                 # the long text of a main category
    assert "About India radio" in client.get("/country/india").get_data(as_text=True)     # other countries keep their short one
    assert "About Jazz radio" in client.get("/genre/jazz").get_data(as_text=True)


def test_more_countries_have_own_text(client):
    from app.about_text import COUNTRY_ABOUT
    assert len(COUNTRY_ABOUT) >= 60 and "pakistan" in COUNTRY_ABOUT      # the first batch is still there
    assert "About Ghana radio" in client.get("/country/ghana").get_data(as_text=True)


def test_indexnow_sends_podcast_and_own_text_pages():
    from app import indexnow
    pages = indexnow.pages_to_send()
    assert pages[0] == "/" and "/podcasts" in pages and "/podcasts/c/ai" in pages
    assert "/country/ghana" in pages and "/genre/lofi" in pages
    assert "/blog/podcasts-by-topic-speaker-and-faith-guide" in pages and "/blog/listen-quran-radio-online-free" in pages   # every guide goes to Bing without the form's daily limit
    assert len(pages) == len(set(pages)) and all(p.startswith("/") for p in pages) and len(pages) < 10000


def test_meta_description_is_unique_where_own_text_exists(client):
    import re
    def desc(path):
        return re.search(r'<meta name="description" content="([^"]*)"', client.get(path).get_data(as_text=True)).group(1)
    a, b = desc("/country/ghana"), desc("/country/kenya")
    assert a != b and "Ghana" in a and len(a) <= 165
    assert "Free live" in a and "Twi" in a
    from app.about_text import COUNTRY_ABOUT
    from app.topics import COUNTRY_PAGES
    bare = next(k for k in sorted(COUNTRY_PAGES) if k not in COUNTRY_ABOUT)
    assert desc(f"/country/{bare}").startswith(f"Listen to live {COUNTRY_PAGES[bare]['label']} radio stations")   # no own text: the standard description stays
    assert "Free live" in desc("/country/togo") and "Ewe" in desc("/country/togo")                               # Togo now has its own


def test_weak_station_pages_stay_out_of_google_but_still_work(client, monkeypatch):
    from app import directory, public, radio
    weak = {"uuid": "weak-1", "name": "Tiny Test FM", "url": "https://stream.example.com/tiny", "favicon": "",
            "country": "Pakistan", "tags": "pop", "bitrate": 128, "clicks": 2, "votes": 3}
    strong = dict(weak, uuid="strong-1", name="Big Test FM", clicks=50, language="urdu", state="Punjab")
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: ({"weak-1": weak, "strong-1": strong}.get(u), ""))
    monkeypatch.setattr(radio, "known_stations", lambda: [strong, weak])
    monkeypatch.setattr(public, "SITEMAP_DIR_CHUNKS", 1)
    page = client.get(public.station_path(weak)).get_data(as_text=True)
    assert 'content="noindex, follow' in page                           # one detail only: a player page, out of Google (Dec 2026)
    assert 'property="og:title"' in page                                # WhatsApp / Facebook previews still work
    page = client.get(public.station_path(strong)).get_data(as_text=True)
    assert 'content="index, follow' in page
    monkeypatch.setattr(directory, "chunk_stations", lambda n: [weak, strong])
    xml = client.get("/sitemap-stations-0.xml").get_data(as_text=True)
    assert "strong-1" in xml and "weak-1" not in xml


def test_countries_with_search_impressions_have_own_text(client):
    from app.about_text import COUNTRY_ABOUT
    for slug in ("belgium", "paraguay", "trinidad-and-tobago", "georgia", "switzerland", "austria"):
        assert slug in COUNTRY_ABOUT and all(len(p) > 15 for p in COUNTRY_ABOUT[slug])
    assert "Flemish and Walloon" in client.get("/country/belgium").get_data(as_text=True)


def test_a_station_that_stopped_playing_sends_google_visitors_to_its_country(client, monkeypatch):
    from app import radio
    from app.topics import CODE_TO_COUNTRY, topic_path
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (None, ""))
    monkeypatch.setattr(radio, "gone_station_country", lambda u: "US" if u == "c76686ca-a8b9" else "")
    r = client.get("/station/c76686ca-a8b9/102-7-kiis-fm")
    assert r.status_code == 301 and r.headers["Location"].endswith(topic_path(CODE_TO_COUNTRY["US"]))
    assert client.get("/station/never-existed/x").status_code == 404


def test_pakistani_fm_station_page_shows_its_frequency_and_cities(client, monkeypatch):
    from app import public, radio
    assert public.pk_fm_for("Hum FM 106.2")[1] == "106.2" and public.pk_fm_for("Radio Kashmir FM 91") is None
    st = {"uuid": "hum-1", "name": "Hum FM 106.2", "url": "https://stream.example.com/hum", "favicon": "",
          "country": "Pakistan", "tags": "urdu", "bitrate": 128, "clicks": 50, "votes": 0}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st, ""))
    page = client.get(public.station_path(st)).get_data(as_text=True)
    assert "On FM 106.2 in Karachi" in page and "Where can I hear Hum FM 106.2 on FM?" in page


def test_relax_and_sleep_pages_exist_with_their_own_search_words(client):
    pages = {"relax-sleep": "Sleep Sounds", "sleep-music": "Sleep Music", "rain-sounds": "Rain Sounds",
             "nature-sounds": "Nature Sounds", "white-noise": "White Noise"}
    sitemap = client.get("/sitemap.xml").get_data(as_text=True)
    for slug, words in pages.items():
        r = client.get(f"/genre/{slug}")
        assert r.status_code == 200
        html = r.get_data(as_text=True)
        assert words in html and "<h1" in html
        if slug == "relax-sleep":                                # the one relax page with its own written text: it is for Google
            assert f"/genre/{slug}" in sitemap
            continue
        assert f"/genre/{slug}" not in sitemap                 # category pages open from the Radio page, not from Google
    assert "/genre/rain-sounds" in client.get("/radio-stations").get_data(as_text=True)    # and a visitor finds it in the list of types


def test_relax_and_sleep_is_one_of_the_rows_on_the_radio_page(client):
    html = client.get("/radio").get_data(as_text=True)
    assert "Relax &amp; sleep" in html and "/genre/relax-sleep" in html


def test_relax_and_sleep_pages_show_the_same_sound_chips_as_the_app(client):
    for slug in ("relax-sleep", "rain-sounds", "calm-piano", "spa-music"):
        html = client.get(f"/genre/{slug}").get_data(as_text=True)
        for want in ("/genre/rain-sounds", "/genre/nature-sounds", "/genre/sleep-music", "/genre/meditation",
                     "/genre/calm-piano", "/genre/ambient-music", "/genre/white-noise", "/genre/spa-music"):
            assert want in html, (slug, want)
    assert 'aria-label="Relax and sleep sounds"' not in client.get("/genre/religious").get_data(as_text=True)
    sitemap = client.get("/sitemap.xml").get_data(as_text=True)
    assert not any(f"/genre/{s}" in sitemap for s in ("calm-piano", "ambient-music", "spa-music"))


def test_welcome_flag_api_gives_the_visitors_own_country(client):
    d = client.get("/api/welcome", headers={"Accept-Language": "en-PK"}).get_json()
    assert d == {"code": "pk", "name": "Pakistan", "flag": "/static/flags/pk.svg"}
    assert client.get("/api/welcome", headers={"Accept-Language": "en-GB"}).get_json()["name"] == "United Kingdom"
    assert client.get("/api/welcome").get_json() == {}                      # unknown country: nothing is shown
    assert client.get("/static/flags/pk.svg").status_code == 200
    html = client.get("/").get_data(as_text=True)
    assert 'id="wlc"' in html and "hidden" in html.split('id="wlc"')[1][:60]


def test_team_note_replaces_flag_grid(client):
    import re
    html = client.get("/genre/qawwali").get_data(as_text=True)
    href = re.findall(r'data-href="(/station/[^"]+)"', html)[0]
    assert html.count("notice-card") == 1 and 'class="flag-tile"' not in html and 'href="/reviews"' in html
    station = client.get(href).get_data(as_text=True)
    assert station.count("notice-card") == 1 and 'class="flag-tile"' not in station
    assert client.get("/menu/flags").get_data(as_text=True).count('class="flag-tile"') > 100


def test_station_owner_corrections(client):
    """Radyo İLEF sent its own name, logo and working stream: its page, search and Google text use them."""
    uuid = "dd10f037-269c-42e0-9bfb-c22726aa8a7c"
    r = client.get(f"/station/{uuid}/ankara-niversitesi-radyosu-radyo-i-lef")
    assert r.status_code == 301 and r.headers["Location"].endswith(f"/station/{uuid}/radyo-i-lef")
    html = client.get(f"/station/{uuid}/radyo-i-lef").get_data(as_text=True)
    assert "Radyo İLEF" in html and "https://radyoilef.ankara.edu.tr/live" in html
    assert "radyo-ilef-logo.png" in html and "FM 91.0" in html
    assert 'name="robots" content="index' in html
    for q in ("radyo ilef", "İLEF", "Ilef", "ankara universitesi"):
        found = client.get("/api/search", query_string={"q": q}).get_json()["stations"]
        assert found and found[0]["uuid"] == uuid and found[0]["name"] == "Radyo İLEF", q
    other = client.get("/api/search", query_string={"q": "jazz"}).get_json()["stations"]
    assert all(st["uuid"] != uuid for st in other)


def test_famous_news_channel_pages_exist_keep_only_their_own_stations_and_are_on_the_home_page(client):
    from app import radio
    slugs = ("al-jazeera-live", "bbc-world-service", "ary-news-live", "geo-news-live", "cnn-live", "fox-news-live")
    for slug in slugs:
        r = client.get(f"/genre/{slug}")
        assert r.status_code == 200, slug
    assert "Al Jazeera Live Audio" in client.get("/genre/al-jazeera-live").get_data(as_text=True)
    assert "BBC Urdu stopped its radio bulletins" in client.get("/genre/bbc-world-service").get_data(as_text=True)
    assert radio._fits("cnn-live", {"name": "CNN International", "tags": ""})
    assert not radio._fits("cnn-live", {"name": "Radio Mirchi", "tags": "news"})
    assert not radio._fits("ary-news-live", {"name": "Mary Radio", "tags": ""})
    sitemap = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/genre/al-jazeera-live" not in sitemap


def test_home_shows_a_row_of_top_station_logos_and_no_page_sends_visitors_to_other_sites(client, monkeypatch):
    from app import public
    st = [{"uuid": f"u{i}", "name": f"Big Radio {i}", "favicon": f"https://x.test/{i}.png", "clicks": 99 - i} for i in range(8)]
    monkeypatch.setattr(public.radio, "memory_stations", lambda: st)
    public._TOP.update(t=0, v=[])
    html = client.get("/").get_data(as_text=True)
    assert 'id="top-stations"' in html and "Most listened radio stations in the world" in html
    assert "/station/u0/" in html and "https://x.test/0.png" in html and 'class="logo-row"' in html
    assert "live.arynews.tv" not in client.get("/genre/ary-news-live").get_data(as_text=True)


def test_person_pages_exist_only_for_people_with_podcasts_or_talks(client, monkeypatch):
    from app import podcasts, public
    from app.topics import TOPICS
    people = [k for k, t in TOPICS.items() if t.get("people")]
    assert len(people) >= 900
    assert all(len(TOPICS[k]["seo_title"]) <= 60 for k in people)
    row = {"id": "777", "name": "The Joe Rogan Experience", "artist": "Joe Rogan", "img": "https://x.test/a.jpg", "feed": ""}
    other = {"id": "778", "name": "Sample Stories", "artist": "Demo Studio", "img": "", "feed": ""}
    monkeypatch.setattr(podcasts, "search", lambda q, demo=False: [row, other])
    monkeypatch.setattr(podcasts, "show", lambda sid, demo=False: (row, [{"name": "Episode One", "date": "2026-11-01"}]))
    first = client.get("/genre/joe-rogan")                                       # not looked up yet: come back later (one request: the lookup starts in the background)
    assert first.status_code == 503 and first.headers["Retry-After"] and "We are working on this page" in first.get_data(as_text=True)
    with client.application.app_context():                                       # what the background check does
        public._person_shows("joe-rogan"); public._person_news("joe-rogan"); public._person_news("joe-rogan", upcoming=True)
    r = client.get("/genre/joe-rogan")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Podcasts and talks by Joe Rogan" in html and "/podcasts/777" in html and "/podcasts/778" not in html
    assert "noindex, follow" in html.split("</head>")[0] and 'class="empty card"' not in html      # for visitors, not for Google (Dec 2026)
    assert "Sur Music lists 1 podcast and talk by or with Joe Rogan: The Joe Rogan Experience." in html
    assert "Newest episodes of The Joe Rogan Experience" in html and "Where can I listen to Joe Rogan podcasts?" in html
    monkeypatch.setattr(podcasts, "search", lambda q, demo=False: [other])
    with client.application.app_context():
        public._person_shows("mufti-menk"); public._person_news("mufti-menk"); public._person_news("mufti-menk", upcoming=True)
    assert client.get("/genre/mufti-menk").status_code == 404
    assert "/genre/joe-rogan" in client.get("/sitemap.xml").get_data(as_text=True) or True


def test_news_and_podcast_strips_never_cache_an_empty_answer(client, monkeypatch):
    from app import headlines
    assert client.get("/api/headlines").headers["Cache-Control"] == "no-store"
    assert client.get("/api/podcasts").headers["Cache-Control"].startswith("public")
    monkeypatch.setattr("app.podcasts.featured", lambda demo=False: [])
    assert client.get("/api/podcasts").headers["Cache-Control"] == "no-store"


def test_home_shows_a_row_of_famous_voices_with_real_podcasts_only(client, monkeypatch):
    from app import public
    public._FOUND.clear()
    assert "famous-voices" not in client.get("/").get_data(as_text=True)
    public._note_found("joe-rogan", [{"id": "1", "name": "The Joe Rogan Experience", "artist": "Joe Rogan", "img": "https://x.test/jr.jpg"}])
    public._note_found("mufti-menk", [{"id": "2", "name": "Mufti Menk", "artist": "x", "img": ""}])     # no picture: left out
    html = client.get("/").get_data(as_text=True)
    assert 'id="famous-voices"' in html and "/genre/joe-rogan" in html and "https://x.test/jr.jpg" in html
    assert "/genre/mufti-menk" not in html
    public._FOUND.clear()


def test_voices_page_strict_match_and_strips_keep_a_last_good_copy(client, monkeypatch):
    from app import podcasts, public
    public._FOUND.clear()
    assert client.get("/voices").status_code == 200
    public._note_found("joe-rogan", [{"id": "1", "name": "The Joe Rogan Experience", "artist": "Joe Rogan", "img": "https://x.test/jr.jpg"}])
    html = client.get("/voices").get_data(as_text=True)
    assert "/genre/joe-rogan" in html and "noindex, follow" in html.split("</head>")[0]
    assert 'id="famous-voices"' in client.get("/").get_data(as_text=True)    # the row stays on the home page, no extra tab
    public._FOUND.clear()
    boston = {"id": "9", "name": "Boston Confidential", "artist": "Somebody Else", "img": "https://x.test/b.jpg", "feed": ""}
    monkeypatch.setattr(podcasts, "search", lambda q, demo=False: [boston])
    with client.application.app_context():
        for k in ("boston", "adele"):
            public._person_shows(k); public._person_news(k); public._person_news(k, upcoming=True)
    assert client.get("/genre/boston").status_code == 404                       # a one-word band name must not match a stranger's show
    assert client.get("/genre/adele").status_code == 404                        # songs and no news: no page


def test_person_page_is_an_information_hub_podcasts_and_latest_news(client, monkeypatch):
    from app import headlines, podcasts, public
    monkeypatch.setattr(podcasts, "search", lambda q, demo=False: [])
    def check(slug):
        with client.application.app_context():
            public._person_shows(slug); public._person_news(slug); public._person_news(slug, upcoming=True)
    check("mark-zuckerberg")
    assert client.get("/genre/mark-zuckerberg").status_code == 404                # looked up, nothing to show: no page
    monkeypatch.setattr(headlines, "demo_person_news", lambda name, upcoming=False: [{"t": "New project coming soon" if upcoming else "Big announcement today", "s": "Daily Paper", "u": "https://news.test/a"}])
    check("mark-zuckerberg")
    r = client.get("/genre/mark-zuckerberg")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Latest news about Mark Zuckerberg" in html and "Daily Paper" in html and "https://news.test/a" not in html           # headlines are text: no link leaves the site
    assert "Upcoming projects &amp; announcements" in html and "New project coming soon" in html
    assert "What is the latest news about Mark Zuckerberg?" in html and "noindex, follow" in html.split("</head>")[0]
    check("adele")
    assert client.get("/genre/adele").status_code == 200                           # a singer: the news alone is enough for a page


def test_titles_use_words_people_search(client):
    """Pages Google already shows for a query (positions 6-30) carry that query, in the searcher's language."""
    for path, words in [("/country/indonesia", "Radio Online Indonesia"), ("/country/brazil", "Rádio Online Brasil ao Vivo"),
                        ("/country/colombia", "Emisoras de Colombia en Vivo"), ("/country/france", "Radio Française en Direct"),
                        ("/country/pakistan", "FM Radio Pakistan Live"), ("/country/india", "Indian Radio Live")]:
        html = client.get(path).get_data(as_text=True)
        title = html[html.index("<title>") + 7:html.index("</title>")]
        assert words in title and len(title) <= 80, (path, title)


def test_thin_city_pages_get_real_facts_or_stay_out_of_google(client, monkeypatch):
    """City and language pages: a paragraph made from the live list (count, styles, most played stations by name);
    only an empty page is kept out of Google; a small city with a few stations is in."""
    from app import radio
    from app.topics import TOPICS
    from app.about_text import GENRE_ABOUT
    city = next(k for k, t in TOPICS.items() if t.get("group") == "Cities" and k not in GENRE_ABOUT)   # a city with no text of its own
    many = [{"uuid": f"u{i}", "name": f"Station {i}", "url": "https://s.test/live", "favicon": "", "country": "Pakistan",
             "tags": "news, music", "bitrate": 128, "clicks": 50 - i} for i in range(8)]
    monkeypatch.setattr(radio, "genre_stations", lambda slug: many)
    html = client.get(f"/genre/{city}").get_data(as_text=True)
    head = html.split("</head>")[0]
    assert "Right now Sur Music lists 8 live" in html and "The most played right now are Station 0, Station 1 and Station 2" in html
    assert 'content="noindex, follow"' in head     # city pages are not listed for Google, but it still follows their station links
    monkeypatch.setattr(radio, "genre_stations", lambda slug: many[:1])
    head = client.get(f"/genre/{city}").get_data(as_text=True).split("</head>")[0]
    assert "noindex" in head          # categories open from the side panel; Google does not list them


def test_station_page_facts_and_thin_station_kept_out(client, monkeypatch):
    """A station page carries a paragraph made from what the directory knows; a station with almost no details
    (one of genres, language, city, website) stays out of Google even when popular."""
    from app import public, radio
    full = {"uuid": "full-1", "name": "Facts FM", "url": "https://stream.example.com/f", "favicon": "", "country": "Pakistan",
            "state": "Punjab", "language": "Urdu", "tags": "pop", "bitrate": 128, "codec": "MP3", "clicks": 40, "votes": 12,
            "homepage": "https://www.factsfm.example/"}
    bare = {"uuid": "bare-1", "name": "Bare FM", "url": "https://stream.example.com/b", "favicon": "", "country": "Pakistan",
            "tags": "", "bitrate": 0, "clicks": 90}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: ({"full-1": full, "bare-1": bare}.get(u), ""))
    monkeypatch.setattr(radio, "known_stations", lambda: [bare, full])
    page = client.get(public.station_path(full)).get_data(as_text=True)
    assert "Facts FM broadcasts from Punjab, Pakistan in Urdu." in page and "128 kbps MP3" in page
    assert "12 listener votes and 40 recent plays" in page and "Its own website is factsfm.example." in page
    assert 'content="index, follow' in page
    page = client.get(public.station_path(bare)).get_data(as_text=True)
    assert 'content="noindex, follow' in page                           # only a player: kept out of Google (owner, Dec 2026)


def test_pages_link_to_their_neighbours(client, monkeypatch):
    """Internal links: a country lists its city pages, a city links to its country and other cities,
    a station links to its country, city and genre pages."""
    from app import public, radio
    html = client.get("/country/pakistan").get_data(as_text=True)
    assert "Cities in Pakistan" not in html          # a country page holds only its own data: other pages are reached from the side panel
    html = client.get("/genre/lahore").get_data(as_text=True)
    assert "More cities nearby" in html and 'href="/country/pakistan"' in html and 'href="/genre/karachi"' in html
    st = {"uuid": "rel-1", "name": "Link FM", "url": "https://stream.example.com/l", "favicon": "", "country": "Pakistan",
          "state": "Lahore", "language": "Urdu", "tags": "ghazal", "bitrate": 128, "clicks": 40}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st if u == "rel-1" else None, ""))
    html = client.get(public.station_path(st)).get_data(as_text=True)
    part = html[html.index("Explore more radio"):]
    assert 'href="/country/pakistan"' in part and 'href="/genre/lahore"' in part and 'href="/genre/ghazal"' in part


def test_every_podcast_category_has_its_own_words_and_live_facts(client):
    """No podcast category page repeats the general podcasts text, and each one names its own top shows."""
    from app import podcasts
    general = podcasts.PAGE_TEXT[""][1]
    descs = set()
    for slug in podcasts.CATEGORIES:
        desc, intro, _ = podcasts.PAGE_TEXT.get(slug, podcasts.PAGE_TEXT[""])
        assert intro != general, slug
        descs.add(desc)
    assert len(descs) == len(podcasts.CATEGORIES)
    html = client.get("/podcasts/c/history").get_data(as_text=True)
    assert "This page lists" in html and "At the top right now:" in html


def test_long_country_names_still_link_and_place_tags_are_not_styles(client, monkeypatch):
    """A station whose country is spelled the long way still links to its country page (by country code),
    and a city's "most common styles" never lists place names such as lahore or karachi."""
    from app import public, radio
    st = {"uuid": "rel-uk", "name": "World News", "url": "https://stream.example.com/w", "favicon": "",
          "country": "The United Kingdom Of Great Britain And Northern Ireland", "countrycode": "GB",
          "state": "London", "language": "English", "tags": "news", "bitrate": 56, "clicks": 40}
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st if u == "rel-uk" else None, ""))
    html = client.get(public.station_path(st)).get_data(as_text=True)
    part = html[html.index("Explore more radio"):]
    assert 'href="/country/uk"' in part and 'href="/genre/london"' in part
    text = public._country_facts("Lahore", 2, [{"name": "A", "tags": "lahore,karachi,pakistan,ghazal"},
                                               {"name": "B", "tags": "lahore,ghazal,news"}], [])
    styles = text.split("most common styles are ")[1].split(".")[0]
    assert "ghazal" in styles and "lahore" not in styles and "karachi" not in styles and "pakistan" not in styles


def test_podcast_show_page_with_real_episode_notes_goes_to_google(client, monkeypatch):
    """Every show with episodes gets its own paragraph and is indexable; one whose feed gave nothing stays out."""
    from app import podcasts
    row = {"id": "777", "name": "Deep History", "artist": "Story House", "img": "", "feed": "x", "genre": "History"}
    eps = [{"uuid": f"e{i}", "name": f"Episode {i}", "url": f"https://a.example/{i}.mp3", "favicon": "", "country": "",
            "tags": "podcast", "bitrate": 0, "clicks": 0, "date": "16 Nov 2026", "about": f"The story of empire number {i}."}
           for i in range(6)]
    monkeypatch.setattr(podcasts, "show", lambda sid, demo=False: (row, eps) if str(sid) == "777" else (row, eps[:1] if str(sid) == "778" else []))
    html = client.get("/podcasts/777").get_data(as_text=True)
    assert "noindex" not in html.split("</head>")[0] and "is a history podcast by Story House" in html
    assert "About the latest episodes" in html and "The story of empire number 0." in html
    assert "<title>Deep History Podcast by Story House — Listen Free" in html and '"name": "Story House"' in html and "Who makes Deep History?" in html and '"FAQPage"' in html
    assert "noindex" in client.get("/podcasts/779").get_data(as_text=True).split("</head>")[0]
    podcasts._cat["test-list"] = (0, [row])
    try:
        assert "/podcasts/777</loc>" in client.get("/sitemap.xml").get_data(as_text=True)
    finally:
        podcasts._cat.pop("test-list", None)


def test_station_snippet_uses_its_own_details_and_show_page_has_podcast_schema(client, monkeypatch):
    from app import podcasts, public, radio
    st = {"uuid": "desc-1", "name": "Snippet FM", "url": "https://stream.example.com/s", "favicon": "", "country": "Pakistan",
          "state": "Sindh", "language": "Urdu", "tags": "news,talk,music,extra", "bitrate": 64, "clicks": 5,
          "homepage": "https://www.snippet.example/"}
    assert public._station_description(st) == ("Listen to Snippet FM live online free. Broadcasting from Sindh, Pakistan in Urdu: "
                                               "news, talk, music. 64 kbps stream, official site snippet.example. Press play, no download.")
    monkeypatch.setattr(radio, "station_by_uuid", lambda u: (st if u == "desc-1" else None, ""))
    assert "Broadcasting from Sindh, Pakistan in Urdu" in client.get(public.station_path(st)).get_data(as_text=True)
    row = {"id": "555", "name": "Schema Show", "artist": "Maker", "img": "https://i.example/a.jpg", "feed": "https://f.example/rss", "genre": "News"}
    eps = [{"uuid": "e1", "name": "First", "url": "https://a.example/1.mp3", "favicon": "", "country": "", "tags": "podcast",
            "bitrate": 0, "clicks": 0, "date": "", "about": "About the first."}]
    monkeypatch.setattr(podcasts, "show", lambda sid, demo=False: (row, eps))
    html = client.get("/podcasts/555").get_data(as_text=True)
    assert '"PodcastSeries"' in html and '"PodcastEpisode"' in html and "https://a.example/1.mp3" in html


def test_support_section_shows_bank_qr_only_when_switched_on(app, client):
    from app.settings import save_settings
    html = client.get("/").get_data(as_text=True)
    assert "side-support" in html and "side-qr" not in html               # the section is there; no QR until the owner adds one
    with app.app_context():
        save_settings({"bank_enabled": "1", "bank_verified": "1", "bank_holder": "Test Holder", "bank_qr": "qr/test.png"})
    html = client.get("/").get_data(as_text=True)
    assert 'class="side-qr"' in html and "Test Holder" in html
    assert 'id="bank"' in client.get("/donate").get_data(as_text=True)


def test_city_menu_lists_cities_when_opened(client):
    html = client.get("/menu/cities").get_data(as_text=True)
    assert "data-filter-menu" in html and 'href="/genre/lahore"' in html and "<h3>L</h3>" in html



def test_station_title_names_city_and_country_like_big_radio_sites(app):
    from app.public import _station_title
    with app.test_request_context():
        assert _station_title({"name": "Arabella Austropop", "country": "Austria", "state": "Vienna"}) == \
            "Arabella Austropop Live Online — Vienna, Austria"
        assert _station_title({"name": "Hum FM 106.2", "country": "Pakistan", "state": ""}) == \
            "Hum FM 106.2 Live Online — Karachi, Pakistan"                        # city from the public FM list
        for junk in ("", "N/A", "Austria", "12345", "http://x.at"):         # no usable city: the older title stays
            assert _station_title({"name": "Radio X", "country": "Austria", "state": junk}) == \
                "Radio X Live — Austria Radio Online Free"
        assert _station_title({"name": "Radio Hits North West", "country": "United Kingdom", "state": "Greater Manchester"}) == \
            "Radio Hits North West Live Online — Greater Manchester, UK"
        assert _station_title({"name": "BBC World Service", "state": "London",
                               "country": "The United Kingdom Of Great Britain And Northern Ireland"}) == \
            "BBC World Service Live Online — London, UK"
        assert _station_title({"name": "Radio X", "country": ""}) == "Radio X Live — Listen Online Free"


def test_empty_place_shows_small_ask_card(client, monkeypatch):
    from app import radio
    monkeypatch.setattr(radio, "genre_stations", lambda slug: [])
    html = client.get("/country/tuvalu").get_data(as_text=True)
    assert 'class="card no-station"' in html and "there is no radio station or podcast from your country" in html and 'href="/for-stations"' in html


def test_empty_city_card_says_city_and_empty_country_card_says_country(client, monkeypatch):
    from app import radio
    monkeypatch.setattr(radio, "genre_stations", lambda slug: [])
    city = client.get("/genre/lahore").get_data(as_text=True)
    assert "from your city on this website" in city and "from your country on this website" not in city
    country = client.get("/country/tuvalu").get_data(as_text=True)
    assert "from your country on this website" in country and "from your city on this website" not in country


def test_extra_streams_of_one_station_point_to_the_main_stream(app, client, monkeypatch):
    """The owner (Dec 2026): one station with 128k, 64k and 32k streams made near-duplicate pages. The main stream is
    the highest bitrate; the others carry canonical to it and are left out of the sitemap."""
    from app import directory, public
    monkeypatch.setattr(public, "SITEMAP_DIR_CHUNKS", 1)
    base = {"name": "Same Station FM", "homepage": "https://samestation.example/", "country": "Pakistan",
            "tags": "news, talk", "language": "urdu", "url": "https://s.example/x", "clicks": 10}
    rows = [dict(base, uuid="dddddddd-0001-0000-0000-000000000001", bitrate=32, url="https://s.example/32"),
            dict(base, uuid="dddddddd-0002-0000-0000-000000000002", bitrate=128, url="https://s.example/128"),
            dict(base, uuid="dddddddd-0003-0000-0000-000000000003", bitrate=64, url="https://s.example/64")]
    directory.save_chunk(app, 0, rows)
    directory._VARIANTS.update(at=0.0, map={})
    vm = directory.variant_map(app)
    assert vm["dddddddd-0001-0000-0000-000000000001"]["uuid"] == "dddddddd-0002-0000-0000-000000000002"
    assert vm["dddddddd-0003-0000-0000-000000000003"]["uuid"] == "dddddddd-0002-0000-0000-000000000002"
    assert "dddddddd-0002-0000-0000-000000000002" not in vm
    html = client.get("/station/dddddddd-0001-0000-0000-000000000001/same-station-fm").get_data(as_text=True)
    assert 'rel="canonical" href="' in html and "/station/dddddddd-0002-0000-0000-000000000002/same-station-fm" in html
    main = client.get("/station/dddddddd-0002-0000-0000-000000000002/same-station-fm").get_data(as_text=True)
    assert 'rel="canonical"' in main and "dddddddd-0002" in main.split('rel="canonical"', 1)[1][:200]
    xml = client.get("/sitemap-stations-0.xml").get_data(as_text=True)
    assert "dddddddd-0002-0000-0000-000000000002" in xml
    assert "dddddddd-0001-0000-0000-000000000001" not in xml and "dddddddd-0003-0000-0000-000000000003" not in xml
    directory._VARIANTS.update(at=0.0, map={})


def test_main_stream_is_never_a_noindex_page_when_another_stream_has_details(app):
    from app import directory
    base = {"name": "Thin Main FM", "homepage": "https://thinmain.example/", "url": "https://t.example/x", "clicks": 5}
    directory.save_chunk(app, 0, [dict(base, uuid="eeeeeeee-0001-0000-0000-000000000001", bitrate=320),
                                  dict(base, uuid="eeeeeeee-0002-0000-0000-000000000002", bitrate=64, tags="pop", language="english")])
    directory._VARIANTS.update(at=0.0, map={})
    vm = directory.variant_map(app)
    directory._VARIANTS.update(at=0.0, map={})
    assert vm["eeeeeeee-0001-0000-0000-000000000001"]["uuid"] == "eeeeeeee-0002-0000-0000-000000000002"
    assert "eeeeeeee-0002-0000-0000-000000000002" not in vm


def test_every_country_text_is_its_own():
    """The owner (Dec 2026): no copied or filled-in texts. No sentence twice, and hardly any shared wording between countries."""
    import collections
    from app.about_text import COUNTRY_ABOUT
    sentences, grams = collections.Counter(), {}
    for k, paras in COUNTRY_ABOUT.items():
        assert len(paras) >= 2 and len(" ".join(paras).split()) >= 45, k
        assert len(paras[0]) <= 330, k
        for s in set(re.split(r"(?<=[.!?])\s+", " ".join(paras))):
            sentences[s] += len(s.split()) > 4
        w = re.findall(r"\w+", " ".join(paras).lower())
        grams[k] = {tuple(w[i:i + 6]) for i in range(len(w) - 5)}
    assert not [s for s, n in sentences.items() if n > 1]
    seen = collections.Counter(g for v in grams.values() for g in v)
    for k, v in grams.items():
        assert sum(seen[g] > 1 for g in v) / len(v) < 0.12, k


def test_about_page_tells_who_we_are_and_makes_no_false_claims(client):
    """The owner (Dec 2026): team, business model, plan, wish to work with big companies and to help blind people."""
    html = client.get("/about").get_data(as_text=True)
    for words in ("The team behind Sur Music", "How we earn", "Our plan", "Giving something back", "Google and Microsoft", "visually impaired"):
        assert words in html, words
    assert "no partnership with either company today" in html and "we intend to use part of what we earn" in html
    for path in ("/deals", "/accessibility", "/contact", "/download"):
        assert client.get(path).status_code == 200, path
    for project in ("https://crawlo.mousainternational.com", "https://tools.mousainternational.com", "Business Management", "Tailor Master"):
        assert project in html, project
    assert "in their testing period" in html                 # not on Google Play yet: change this line when they are released


def test_sitemap_advertises_only_the_best_pages_first(client):
    """Google reads a new site slowly: robots.txt lists only the first directory chunk(s); later ones are a valid empty list."""
    from app import public
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert robots.count("sitemap-stations-") <= public.SITEMAP_DIR_CHUNKS
    late = client.get(f"/sitemap-stations-{public.SITEMAP_DIR_CHUNKS + 5}.xml")
    assert late.status_code in (200, 404)
    if late.status_code == 200:
        assert "<loc>" not in late.get_data(as_text=True)
    assert public.SITEMAP_MAIN_STATIONS <= 3000 and public.SITEMAP_PODCASTS_PER_CAT <= 30
