import time


def test_slow_answers_are_kept_ready_and_made_again_in_the_background(app, monkeypatch):
    from app import public
    saved = {}
    monkeypatch.setattr(public.radio, "_peek", lambda k: saved.get(k))
    monkeypatch.setattr(public.radio, "keep", lambda k, v: saved.__setitem__(k, v))
    public._READY.clear()
    n = []

    def make():
        n.append(1)
        return f"v{len(n)}"
    with app.app_context():
        app.config["TESTING"] = False
        try:
            assert public._ready("t", 100, make, saved=True) == "v1" and public._ready("t", 100, make, saved=True) == "v1"
            public._READY.clear()                                   # a restart: the saved copy answers at once
            assert public._ready("t", 100, make, saved=True) == "v1" and len(n) == 1
            public._READY["t"][1] = 0                               # old: still answered at once, made again behind the scenes
            assert public._ready("t", 100, make, saved=True) == "v1"
            for _ in range(50):
                if public._READY["t"][0] == "v2":
                    break
                time.sleep(0.02)
            assert public._ready("t", 100, make, saved=True) == "v2" and len(n) == 2
        finally:
            app.config["TESTING"] = True
            public._READY.clear()


def test_home_headline_never_says_radio_twice(client, app):
    from app.settings import save_settings
    with app.app_context():
        save_settings({"hero_title": "Radio & Podcasts"})
    html = client.get("/").get_data(as_text=True)
    h1 = html.split("<h1>")[1].split("</h1>")[0]
    assert "Radio</span> &amp; Podcasts" in h1 and h1.count("Radio") == 1
