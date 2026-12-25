"""Genre pages have their own written text, and no two genre pages share the same opening sentence."""
from app.about_text import GENRE_ABOUT


def test_every_genre_text_has_two_sentences_of_real_text():
    for key, lines in GENRE_ABOUT.items():
        assert isinstance(lines, list) and len(lines) == 2, key
        assert isinstance(lines[0], str) and len(lines[0]) > 60, key
        assert isinstance(lines[1], str) and lines[1].strip(), key


def test_genre_openings_are_not_repeated():
    openings = [lines[0] for lines in GENRE_ABOUT.values()]
    assert len(openings) == len(set(openings))


def test_islamic_genre_page_shows_its_own_text(client):
    html = client.get("/genre/islamic").get_data(as_text=True)
    from app import main_pages
    assert main_pages.ARTICLES["/genre/islamic"].split("\n\n")[1][:40] in html        # the long hand-written text
