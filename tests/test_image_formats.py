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
