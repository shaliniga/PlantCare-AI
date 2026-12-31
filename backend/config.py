"""Project settings in one place."""
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent


class Config:
    # Folder created by "npm run build" in frontend/
    FRONTEND_DIST = PROJECT_DIR / "frontend" / "dist"

    # Detection history. SQLite keeps the whole database in this one file.
    DATABASE_PATH = BACKEND_DIR / "instance" / "plantcare.db"

    # Uploaded images
    UPLOAD_DIR = BACKEND_DIR / "instance" / "uploads"
    MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
    # A small file can unpack into an enormous picture and fill the memory,
    # so the width x height is limited too.
    MAX_IMAGE_PIXELS = 64_000_000

    # Flask stops reading any request larger than this. It is slightly more
    # than 5 MB because a form upload contains extra text around the image.
    MAX_CONTENT_LENGTH = MAX_IMAGE_BYTES + 100 * 1024

    # Files created by ml/train.py
    MODEL_PATH = PROJECT_DIR / "ml" / "models" / "plant_disease_model.keras"
    LABELS_PATH = PROJECT_DIR / "ml" / "models" / "class_labels.json"

    # Created by ml/train_leaf_check.py. Photos that score below the threshold
    # are not treated as a leaf of a supported plant.
    LEAF_CHECK_PATH = PROJECT_DIR / "ml" / "models" / "leaf_check.npz"
    LEAF_THRESHOLD = 0.5

    # Results below this confidence are shown as "uncertain". On validation
    # images, 88% of results pass 0.70 and 96.6% of those are correct.
    CONFIDENCE_THRESHOLD = 0.70
