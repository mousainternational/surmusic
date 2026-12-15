def test_my_music_page_is_open_indexable_and_in_the_sitemap(client):
    r = client.get("/my-music")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "Free music" in html and 'id="mm-page-open"' in html
    assert "noindex" not in html.split("</head>")[0]
    assert "<video" not in html and html.count('id="pl-audio"') == 1       # one player only: the radio player bar
    assert "FAQPage" in html and "BreadcrumbList" in html
    assert "/my-music" in client.get("/sitemap.xml").get_data(as_text=True)


def test_my_music_is_linked_from_every_page_and_the_script_is_served(client):
    about = client.get("/about").get_data(as_text=True)
    assert 'href="/my-music"' in about
    assert 'id="mm-open"' in about and 'id="mm-panel"' in about and 'id="mm-files"' in about and 'for="mm-files"' in about and 'id="mm-add"' in about and 'for="mm-files"' in about     # the whole feature sits in the player bar of every page
    js = client.get("/static/js/my-music.js")
    assert js.status_code == 200 and b"createObjectURL" in js.data
    assert b"fetch(" not in js.data and b"XMLHttpRequest" not in js.data      # files never leave the device
    pj = client.get("/static/js/player.js").data
    assert b"window.SurPlayer" in pj and b"station.local" in pj               # own files play in the radio player bar


def test_my_music_buttons_are_in_the_big_now_playing_screen_too(client):
    html = client.get("/about").get_data(as_text=True)
    big = html.split('id="np"', 1)[1]
    for act in ("playlists", "shuffle", "repeat", "speed"):
        assert f'data-act="{act}"' in big
    assert 'for="mm-files"' in big and big.count("data-mm-add") >= 1
    assert 'id="mm-panel"' in big and 'id="mm-panel"' not in html.split('id="np"', 1)[0]      # the song list is part of the big player, not a separate panel


def test_my_music_page_shows_a_visible_player_card_and_home_links_to_it(client):
    html = client.get("/my-music").get_data(as_text=True)
    assert 'class="mm-hero card"' in html and html.count("data-mm-add") >= 2     # the bar's button and the big one on the page
    assert 'id="mm-page-open"' in html and 'mm-page-big' not in html
    assert html.count('id="mm-files"') == 1 and html.count('id="pl-audio"') == 1  # still one hidden file input, one audio element
    assert html.count('class="card"><strong>') >= 8
    assert 'style="' not in html.split('class="mm-hero card"')[1].split("</ul>")[0]    # the strict CSP ignores inline styles
    home = client.get("/").get_data(as_text=True)
    banner = home.split('id="gb-player"')[1].split("</section>")[0]
    assert 'class="gb-mymusic" for="mm-files"' in banner and "data-mm-add" in banner       # a button in the banner player: own songs play in the same player
    assert 'id="gb-big"' not in home and "np-open" not in banner                          # nothing in the banner opens the big player
    assert 'href="/my-music"' not in banner and 'style="' not in banner                    # no other page opens, and no inline style (strict CSP)


def test_our_own_tools_are_easy_to_find_on_the_home_page_and_in_the_menu(client):
    home = client.get("/").get_data(as_text=True)
    box = home.split('id="home-tools-h"')[1].split("</section>")[0]
    for href in ("/my-music", "/accessibility"):
        assert f'href="{href}"' in box
    assert 'style="' not in box
    assert client.get("/radio-data-calculator").status_code == 404            # the data calculator was taken away on purpose


def test_my_music_does_not_open_a_big_player_by_itself(client):
    html = client.get("/my-music").get_data(as_text=True)
    assert "mm-auto" not in html and "o.click()" not in html                           # the owner wants no big player to pop up
    assert "What the player can do" in html and "Questions and answers" in html


def test_home_banner_is_a_player_screen_with_a_colourful_spectrum(client):
    home = client.get("/").get_data(as_text=True)
    assert home.count("<i></i>") >= 64 and 'id="gb-play"' in home and 'id="gb-now"' in home          # same buttons and ids as before
    css = open("app/static/css/site.css", encoding="utf-8").read()
    assert "Home banner as a player screen" in css and css.count(".gb-bars i:nth-child(") >= 64          # one colour for each bar
    assert ':has(.gb-player[data-state="playing"])' in css                                               # the bars move only while it plays


def test_home_player_has_all_its_buttons_inside_the_banner(client):
    home = client.get("/").get_data(as_text=True)
    banner = home.split('id="gb-player"')[1].split("</section>")[0]
    for act in ("playlists", "shuffle", "repeat", "speed"):
        assert f'data-act="{act}"' in banner                                              # these work through the existing my-music script
    assert 'id="gb-sleep"' in banner and 'id="gb-eq"' in banner and 'id="gb-panel"' in banner
    assert "np-open" not in banner and 'style="' not in banner                            # no big player, no inline style (strict CSP)
    assert "$(\"mm-panel\")" in home and "gb-eq" in home                                 # the song list is moved into the banner
    assert home.count('id="mm-panel"') == 1                                                # still one song list in the page
