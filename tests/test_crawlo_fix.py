from conftest import login

LINE = "https://crawlo.mousainternational.com/api/live/p/"
KEY = "a" * 32


def test_line_on_public_pages_for_people_and_search_engines(client, app):
    app.config["CRAWLO_FIX_KEY"] = KEY
    for ua in ("Mozilla/5.0 Chrome/126 Safari/537.36", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"):
        r = client.get("/", headers={"User-Agent": ua})
        assert LINE + KEY + ".js" in r.get_data(as_text=True)
        assert "connect-src 'self' https://crawlo.mousainternational.com" in r.headers["Content-Security-Policy"]


def test_never_on_private_pages_and_can_be_switched_off(client, app):
    app.config["CRAWLO_FIX_KEY"] = KEY
    for path in ("/login", "/signup", "/forgot"):
        assert LINE not in client.get(path).get_data(as_text=True), path
    login(client)
    assert LINE not in client.get("/admin/").get_data(as_text=True)
    app.config["CRAWLO_FIX_KEY"] = ""
    assert LINE not in client.get("/").get_data(as_text=True)
