from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"


def test_company_logo_is_the_globe():
    for name in ("templates/base.html", "templates/about.html", "seo.py"):
        text = (APP / name).read_text(encoding="utf-8")
        assert "mousa-globe-512.png" in text and "mish-logo" not in text, name
    assert (APP / "static/img/mousa-globe-512.png").is_file()
