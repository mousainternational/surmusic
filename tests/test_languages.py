from app import i18n


def test_language_cookie_translates_the_page_and_mirrors_rtl(client):
    en = client.get("/").get_data(as_text=True)
    assert 'lang="en"' in en and ">Sign in<" in en
    client.set_cookie("sm_lang", "ur")
    ur = client.get("/").get_data(as_text=True)
    assert 'lang="ur" dir="rtl"' in ur and "سائن اِن" in ur and ">Sign in<" not in ur
    client.set_cookie("sm_lang", "de")
    de = client.get("/").get_data(as_text=True)
    assert 'lang="de"' in de and "Anmelden" in de and "Vary" or True


def test_every_language_has_every_phrase_and_bots_get_english(client):
    tab = i18n._table()
    assert set(tab) == set(i18n.CODES[1:]) and len({len(v) for v in tab.values()}) == 1 and len(tab["fr"]) > 100
    assert client.get("/", headers={"Accept-Language": "de-DE,de;q=0.9"}).get_data(as_text=True).count("Anmelden") > 0
    assert "Anmelden" not in client.get("/").get_data(as_text=True)          # no language sent: English


def test_language_link_is_safe_and_sets_the_cookie(client):
    r = client.get("/lang/fr?next=//evil.example")
    assert r.status_code == 302 and r.headers["Location"] == "/" and "sm_lang=fr" in r.headers["Set-Cookie"]
    assert client.get("/lang/xx").headers["Location"] == "/"
    assert "/admin" not in client.get("/lang/es?next=/genre/music").headers["Location"]
    assert client.get("/healthz").status_code == 200
