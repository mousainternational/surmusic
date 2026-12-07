def test_first_press_retries_stream_lookup_once_after_a_wait():
    src = open("app/static/js/player.js", encoding="utf-8").read()
    assert "resolveUrlRetry(station).then(" in src
    body = src[src.index("function resolveUrlRetry"):]
    body = body[:body.index("\n  }\n") + 4]
    assert "status === 401 || status === 410" in body        # sign-in and removed stations are not retried
    assert "setTimeout(done, 4000)" in body
    assert body.count("resolveUrl(station)") == 2            # one retry only
