"""Shared test setup. Lets tests import the backend from any folder."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app  # noqa: E402
from app.services import disease_service, prediction_service  # noqa: E402
from config import Config  # noqa: E402

SAMPLES = Path(__file__).resolve().parent / "samples"
CLASS_NAMES = [item["class_name"] for item in disease_service.get_all()]


def send(client, name="tomato_late_blight.jpg"):
    with (SAMPLES / name).open("rb") as file:
        return client.post("/api/predict", data={"image": (file, name)})


@pytest.fixture
def dist(tmp_path):
    """A small stand-in for frontend/dist, so tests do not need Node.js."""
    folder = tmp_path / "dist"
    (folder / "assets").mkdir(parents=True)
    (folder / "index.html").write_text("<div id='root'></div>")
    (folder / "assets" / "app.js").write_text("console.log('ok')")
    (tmp_path / "secret.txt").write_text("private")
    return folder


@pytest.fixture
def app(dist, tmp_path):
    """The application, using temporary folders instead of the real ones."""
    class TestConfig(Config):
        FRONTEND_DIST = dist
        DATABASE_PATH = tmp_path / "test.db"
        UPLOAD_DIR = tmp_path / "uploads"
        MODEL_PATH = tmp_path / "model.keras"
        LABELS_PATH = tmp_path / "labels.json"
        LEAF_CHECK_PATH = tmp_path / "leaf_check.npz"

    return create_app(TestConfig)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def fake_model(app, monkeypatch):
    """Replace the model, so the rules around it can be tested exactly."""
    def use(probabilities, leaf_score=1.0):
        monkeypatch.setitem(
            prediction_service._loaded, app.config["MODEL_PATH"], (None, CLASS_NAMES, None))
        monkeypatch.setattr(
            prediction_service, "_run_model",
            lambda model, leaf_check, image: (leaf_score, np.array(probabilities)))
    return use
