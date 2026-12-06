import re


def test_homepage_headline_is_global_not_country_specific(client):
    html = client.get("/").get_data(as_text=True)
    h1 = re.search(r"<h1>(.*?)</h1>", html, re.S).group(1)
    lead = re.search(r'<p class="lead">(.*?)</p>', html, re.S).group(1)
    assert "Free live radio and podcasts from around the world" in h1
    assert "from over 200 countries" in lead
    assert "Pakistani" not in lead and "ghazal" not in lead.lower()
    assert "Live desi" not in h1
    assert "Search: BBC, jazz, Tokyo, news, FM 100" in html
