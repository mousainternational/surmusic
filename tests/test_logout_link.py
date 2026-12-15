def test_opening_logout_as_a_link_goes_home_instead_of_405(client):
    r = client.get("/logout")
    assert r.status_code == 302 and r.headers["Location"].endswith("/")     # no 405 page; a plain visit signs nobody out
