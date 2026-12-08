from app import radio


def _st(uuid, name, country, clicks, tags="", language=""):
    return {"uuid": uuid, "name": name, "country": country, "clicks": clicks, "tags": tags, "language": language,
            "url": f"https://example.com/{uuid}"}


def test_app_gets_stations_from_our_own_copy(client, monkeypatch):
    monkeypatch.setattr(radio, "_local_all", [
        _st("a", "Lahore FM", "Pakistan", 5, "pop", "urdu"),
        _st("b", "Karachi Naat", "Pakistan", 9, "naat, islamic"),
        _st("c", "Boston Hits", "The United States Of America", 50, "top 40")])
    rows = client.get("/api/app/radio?countrycode=PK&limit=600").get_json()
    assert [r["stationuuid"] for r in rows] == ["b", "a"]
    assert rows[0]["url_resolved"] == "https://example.com/b" and rows[0]["lastcheckok"] == 1
    assert [r["stationuuid"] for r in client.get("/api/app/radio?tag=naat").get_json()] == ["b"]
    assert [r["stationuuid"] for r in client.get("/api/app/radio?countrycode=US").get_json()] == ["c"]
    assert client.get("/api/app/radio?countrycode=ZZ").get_json() == []
    assert len(client.get("/api/app/radio?order=random&limit=2").get_json()) == 2
    assert [r["stationuuid"] for r in client.get("/api/app/radio?limit=1&offset=1").get_json()] == ["b"]
