from conftest import login

UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36"}


def test_google_analytics_on_public_pages_only(client, app):
    r = client.get("/", headers=UA)
    assert "gtag/js?id=G-9KG8VWCT36" in r.get_data(as_text=True)
    assert "https://*.google-analytics.com" in r.headers["Content-Security-Policy"]
    assert "Google Analytics" in client.get("/privacy", headers=UA).get_data(as_text=True)
    for path in ("/login", "/signup"):
        assert "gtag/js" not in client.get(path, headers=UA).get_data(as_text=True), path
    login(client)
    assert "gtag/js" not in client.get("/admin/", headers=UA).get_data(as_text=True)
    assert "Open Google Analytics reports" in client.get("/admin/analytics", headers=UA).get_data(as_text=True)


def test_google_analytics_can_be_switched_off(client, app):
    app.config["GA_MEASUREMENT_ID"] = ""
    assert "gtag/js" not in client.get("/", headers=UA).get_data(as_text=True)
