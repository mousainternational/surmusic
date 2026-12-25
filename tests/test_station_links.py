"""Station pages link to their real neighbours, carry their own facts, and the station sitemap says when it was built."""
import re


def _seed(app):
    from app import directory
    sts = [{"uuid": f"u{i}", "name": n, "country": "Germany", "state": "Hessen", "clicks": 100 - i, "url": f"https://x/{i}",
            "tags": "rock, pop", "language": "German", "bitrate": 128, "codec": "MP3"}
           for i, n in enumerate(["Alpha FM", "Beta FM", "Gamma FM", "Delta FM"])]
    sts.append({"uuid": "other", "name": "Faraway", "country": "Spain", "state": "Madrid", "clicks": 5, "url": "https://x/f"})
    directory.save_chunk(app, 0, sts)
    return sts


def test_nearby_stations_are_same_region_only(app):
    from app import directory
    sts = _seed(app)
    near = directory.nearby(sts[0], 8, app=app)
    assert [s["name"] for s in near] == ["Beta FM", "Gamma FM", "Delta FM"]
    assert directory.nearby({"uuid": "z"}, 8, app=app) == []


def test_station_page_links_neighbours_and_has_no_country_list_in_html(app, client):
    sts = _seed(app)
    from app.public import station_path
    html = client.get(station_path(sts[0])).get_data(as_text=True)
    assert "More radio from Hessen, Germany" in html
    assert station_path(sts[1]) in html and station_path(sts[4]) not in html
    assert "Other stations from Hessen, Germany include" in html
    assert "Its programmes are listed under rock and pop." in html
    assert html.count('class="flag-grid">') == 0          # country list is fetched when shown, not repeated in the page


def test_station_sitemap_has_lastmod(app, client, monkeypatch):
    from app import directory, public
    monkeypatch.setattr(public, "SITEMAP_DIR_CHUNKS", 1)
    _seed(app)
    with directory._open(app) as conn:
        directory._set(conn, "done")
    xml = client.get("/sitemap-stations-0.xml").get_data(as_text=True)
    assert re.search(r"/station/u0/alpha-fm</loc><lastmod>\d{4}-\d\d-\d\d</lastmod>", xml)


def test_contact_links_with_station_names_are_not_followed(app, client):
    sts = _seed(app)
    from app.public import station_path
    html = client.get(station_path(sts[0])).get_data(as_text=True)
    links = re.findall(r'<a[^>]*href="/contact\?[^"]*"', html)
    assert links and all('rel="nofollow"' in x for x in links)


def test_station_profile_is_written_from_real_data(app, client):
    sts = _seed(app)
    from app import station_profile
    from app.public import station_path
    assert station_profile.standing(sts[1], app=app) == (
        "Among the 4 stations we list from Hessen, Germany, Beta FM ranks number 2 by recent plays. "
        "In Germany as a whole it ranks number 2 of 4 listed stations.")
    assert "about 58 MB" in station_profile.stream_note(sts[0]) and "MP3" in station_profile.stream_note(sts[0])
    assert [t for t, _ in station_profile.style_notes(sts[0])] == ["rock", "pop"]
    assert station_profile.style_notes({"tags": "unknown-style"}) == [] and station_profile.stream_note({}) == ""
    html = client.get(station_path(sts[1])).get_data(as_text=True)
    assert "Beta FM at a glance" in html and "ranks number 2" in html and "Stream quality and data use" in html


def test_most_listened_stations_get_the_fullest_page(app, client):
    sts = _seed(app)
    from app import directory
    from app.public import station_path
    directory._TOP.update(at=0.0, ids=frozenset())
    assert directory.top_uuids(app=app, n=2) == {"u0", "u1"}
    near = directory.same_style(sts[0], 16, app=app)
    assert [s["name"] for s in near] == ["Beta FM", "Gamma FM", "Delta FM"]
    directory._TOP.update(at=0.0, ids=frozenset())                                         # top 1000: all five stations count
    html = client.get(station_path(sts[0])).get_data(as_text=True)
    assert "More rock radio from Germany" in html
    assert "Where is Alpha FM based?" in html and "How popular is Alpha FM?" in html
    assert "Which stations are similar to Alpha FM?" in html
    from app import station_profile
    assert station_profile.extra_faqs({"name": "Z"}, []) == []
    directory._TOP.update(at=0.0, ids=frozenset())
