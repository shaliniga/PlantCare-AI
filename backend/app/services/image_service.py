"""Checks uploaded images and saves them safely."""
import io
import uuid
from pathlib import Path

from flask import current_app
from PIL import Image, ImageOps

from app.responses import ApiError

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
# Large photos are reduced to this many pixels per side. The model needs only
# 224, and a smaller picture saves memory and disk space.
MAX_SIDE = 1024


def to_rgb(image):
    """Convert to RGB and show transparent areas as white, like a browser does.

    A plain convert("RGB") would show the hidden colours, which are often black.
    """
    if image.has_transparency_data:
        image = image.convert("RGBA")
        background = Image.new("RGBA", image.size, "white")
        image = Image.alpha_composite(background, image)
    return image.convert("RGB")


def read_image(upload):
    """Check an uploaded file and return it as an RGB Pillow image."""
    if upload is None or not upload.filename:
        raise ApiError(400, "NO_IMAGE", "Choose an image to upload.")

    if Path(upload.filename).suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ApiError(
            415, "UNSUPPORTED_TYPE",
            "This file type is not supported. Choose a JPG, JPEG or PNG image.",
        )

    # Read one byte more than allowed: enough to know that a file is too large.
    limit = current_app.config["MAX_IMAGE_BYTES"]
    data = upload.stream.read(limit + 1)
    if not data:
        raise ApiError(400, "EMPTY_FILE", "This file is empty. Choose another image.")
    if len(data) > limit:
        raise ApiError(
            413, "FILE_TOO_LARGE",
            "This image is larger than 5 MB. Choose a smaller image.",
        )

    # The file name proves nothing: anyone can rename notes.txt to leaf.jpg.
    # Pillow must be able to decode the content as a real JPEG or PNG.
    try:
        image = Image.open(io.BytesIO(data), formats=["JPEG", "PNG"])
        # The size comes from the file header, before the pixels are unpacked.
        too_many_pixels = image.width * image.height > current_app.config["MAX_IMAGE_PIXELS"]
        if not too_many_pixels:
            # Phones store rotation as a note in the file. Apply it to the pixels.
            image = ImageOps.exif_transpose(image)
            image.thumbnail((MAX_SIDE, MAX_SIDE))  # keeps the shape, never enlarges
            image = to_rgb(image)
    except Image.DecompressionBombError:
        too_many_pixels = True
    except Exception as exc:
        # Damaged files make Pillow raise many different error types.
        raise ApiError(
            400, "INVALID_IMAGE",
            "This image could not be opened. It may be damaged. Choose another one.",
        ) from exc

    if too_many_pixels:
        raise ApiError(
            400, "IMAGE_DIMENSIONS_TOO_LARGE",
            "The width and height of this image are too large. Choose a smaller image.",
        )
    return image


def delete_image(filename):
    """Delete a saved image. A file that is already gone is not a problem."""
    try:
        (current_app.config["UPLOAD_DIR"] / filename).unlink(missing_ok=True)
    except OSError as exc:
        # For example, Windows does not delete a file that is still open.
        current_app.logger.warning("Could not delete %s: %s", filename, exc)


def save_image(image):
    """Save a checked image under a random name and return that name.

    The user's file name is never used, so it cannot overwrite a file or
    point to another folder. Saving only the pixels also removes hidden
    details such as the GPS location where a phone photo was taken.
    """
    folder = current_app.config["UPLOAD_DIR"]
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.jpg"
    # A new image has no metadata from the original file.
    clean = Image.new("RGB", image.size)
    clean.paste(image)
    clean.save(folder / filename, "JPEG", quality=90)
    return filename
