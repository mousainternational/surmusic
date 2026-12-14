"""The Android app reads its bell messages from /api/app/notices (written by the owner in the admin)."""


def test_app_notices_are_listed_newest_first_and_only_with_our_own_links(app, client):
    from app.settings import save_settings
    with app.app_context():
        save_settings({"app_notices": "n1 | First | Body one | /download\nn2 | Second | Body two | https://evil.example/x | !\nbroken line"})
    items = client.get("/api/app/notices").get_json()["items"]
    assert [i["id"] for i in items] == ["n2", "n1"]
    assert items[0]["i"] == 1 and items[0]["u"] == ""            # important flag kept; a foreign link is dropped
    assert items[1]["i"] == 0 and items[1]["u"] == "/download"


def test_app_notices_empty_by_default(client):
    assert client.get("/api/app/notices").get_json() == {"items": []}
