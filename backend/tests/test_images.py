"""Image validation and safe saving."""
import io

import pytest
from PIL import Image

from app.services.image_service import read_image, save_image, to_rgb


def make_image(fmt="JPEG", size=(60, 40), mode="RGB", **options):
    buffer = io.BytesIO()
    Image.new(mode, size, "green" if mode == "RGB" else 0).save(buffer, fmt, **options)
    return buffer.getvalue()


def upload(client, data, filename):
    return client.post("/api/predict", data={"image": (io.BytesIO(data), filename)})


def error_code(response):
    return response.status_code, response.get_json()["error"]["code"]


@pytest.mark.parametrize("fmt, filename", [
    ("JPEG", "leaf.jpg"), ("JPEG", "leaf.JPEG"), ("PNG", "leaf.png"),
    ("MPO", "phone.jpg"),  # JPEG variant created by some phones
])
def test_valid_image_passes_checks_but_gets_no_fake_prediction(client, fmt, filename):
    response = upload(client, make_image(fmt), filename)
    assert error_code(response) == (503, "MODEL_UNAVAILABLE")
    assert "data" not in response.get_json()


def test_missing_image(client):
    assert error_code(client.post("/api/predict")) == (400, "NO_IMAGE")


@pytest.mark.parametrize("filename", ["notes.txt", "leaf.gif", "leaf.jpg.exe", "leaf"])
def test_wrong_extension(client, filename):
    assert error_code(upload(client, make_image(), filename)) == (415, "UNSUPPORTED_TYPE")


@pytest.mark.parametrize("data", [
    b"this is text", make_image("GIF"), make_image("PNG")[:60], make_image()[:200],
], ids=["text", "gif", "cut-off png", "cut-off jpeg"])
def test_renamed_or_damaged_file(client, data):
    assert error_code(upload(client, data, "leaf.jpg")) == (400, "INVALID_IMAGE")


def test_empty_file(client):
    assert error_code(upload(client, b"", "leaf.jpg")) == (400, "EMPTY_FILE")


def test_size_limit_is_exact(client, app):
    limit = app.config["MAX_IMAGE_BYTES"]
    image = make_image()
    exactly = image + b"\0" * (limit - len(image))
    assert upload(client, exactly, "leaf.jpg").status_code == 503  # accepted
    assert error_code(upload(client, exactly + b"\0", "leaf.jpg")) == (413, "FILE_TOO_LARGE")
    # Far too large: stopped by Flask before our own check runs.
    assert error_code(upload(client, exactly * 2, "leaf.jpg")) == (413, "FILE_TOO_LARGE")


@pytest.mark.parametrize("side", [9_000, 14_000])
def test_small_file_with_huge_dimensions(client, side):
    data = make_image("PNG", (side, side), mode="1")
    assert len(data) < 1_000_000
    assert error_code(upload(client, data, "leaf.png")) == (400, "IMAGE_DIMENSIONS_TOO_LARGE")


def test_saved_image_has_safe_name_correct_rotation_and_no_metadata(app):
    exif = Image.Exif()
    exif[0x0112] = 6  # "rotate this photo"
    exif[0x010F] = "PhoneMaker"

    class Upload:
        filename = "../../evil.jpg"
        stream = io.BytesIO(make_image(size=(60, 40), exif=exif))

    with app.app_context():
        first = save_image(read_image(Upload()))
        Upload.stream.seek(0)
        second = save_image(read_image(Upload()))

    folder = app.config["UPLOAD_DIR"]
    assert first != second
    assert {path.name for path in folder.iterdir()} == {first, second}
    with Image.open(folder / first) as saved:
        assert saved.size == (40, 60)
        assert len(saved.getexif()) == 0


@pytest.mark.parametrize("mode, transparent", [("RGBA", (0, 0, 0, 0)), ("LA", (0, 0))])
def test_transparent_background_becomes_white(mode, transparent):
    image = to_rgb(Image.new(mode, (10, 10), transparent))
    assert image.mode == "RGB"
    assert image.getpixel((5, 5)) == (255, 255, 255)
