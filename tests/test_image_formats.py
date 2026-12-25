"""An uploaded picture may only start the readers for PNG, JPEG, WebP and GIF."""
import io

import pytest
from PIL import Image
from werkzeug.datastructures import FileStorage

from app.storage import UploadError, save_image


@pytest.mark.parametrize("fmt", ["TIFF", "BMP", "PPM"])
def test_other_formats_are_never_read(app, fmt):
    b = io.BytesIO()
    Image.new("RGB", (9, 9)).save(b, fmt)
    b.seek(0)
    with app.app_context(), pytest.raises(UploadError):
        save_image(FileStorage(b, "x.png"), "og")


def test_owl_can_read_the_proof_of_ownership(client):
    r = client.get("/.well-known/owl.txt")
    assert r.status_code == 200 and r.get_data(as_text=True).startswith("owl-verify=")


def test_every_password_field_gets_the_eye(client):
    for path in ("/login", "/signup"):
        page = client.get(path).get_data(as_text=True)
        assert "js/eye.js" in page and "data-show" not in page      # one eye, not a second button
    assert client.get("/static/js/eye.js").status_code == 200
