"""Prediction logic with a stand-in model, plus a check with the real model."""
import json

import pytest

from app import create_app
from config import Config
from conftest import CLASS_NAMES, send


def test_confident_result(client, fake_model):
    fake_model([0.01, 0.9] + [0.01] * 8)
    data = send(client).get_json()["data"]
    assert data["uncertain"] is False
    assert data["confidence"] == 0.9
    assert data["prediction"]["class_name"] == CLASS_NAMES[1]


@pytest.mark.parametrize("confidence, uncertain", [(0.70, False), (0.6999, True)])
def test_threshold(client, fake_model, confidence, uncertain):
    fake_model([confidence, 1 - confidence] + [0.0] * 8)
    data = send(client).get_json()["data"]
    assert data["uncertain"] is uncertain
    assert (data["prediction"] is None) is uncertain


@pytest.mark.parametrize("leaf_score, accepted", [(0.5, True), (0.4999, False)])
def test_leaf_check(client, fake_model, leaf_score, accepted):
    # The model is very sure of a disease, but that must not matter.
    fake_model([0.99] + [0.001] * 9, leaf_score)
    data = send(client).get_json()["data"]
    assert data["supported_leaf"] is accepted
    assert data["saved"] is accepted
    if not accepted:
        assert data["prediction"] is None
        assert data["confidence"] is None
        assert client.get("/api/history").get_json()["data"]["total"] == 0


def test_missing_leaf_check_file_gives_503(client, app):
    # Without the leaf check, any photo would get a disease name again.
    app.config["MODEL_PATH"].write_bytes(b"x")
    app.config["LABELS_PATH"].write_text("{}")
    assert client.get("/api/model/status").get_json()["data"]["ready"] is False
    assert send(client).status_code == 503


def test_broken_model_file_gives_503_without_details(client, app):
    app.config["MODEL_PATH"].write_bytes(b"not a model")
    app.config["LABELS_PATH"].write_text(json.dumps({"0": CLASS_NAMES[0]}))
    app.config["LEAF_CHECK_PATH"].write_bytes(b"not a file from numpy")
    response = send(client)
    assert response.status_code == 503
    assert response.get_json()["error"]["code"] == "MODEL_UNAVAILABLE"
    assert str(app.config["MODEL_PATH"]).encode() not in response.data


@pytest.mark.skipif(not Config.MODEL_PATH.is_file(), reason="the model is not trained yet")
def test_real_model_recognises_sample_leaves(tmp_path):
    class RealModelConfig(Config):  # real model, but a temporary history
        DATABASE_PATH = tmp_path / "test.db"
        UPLOAD_DIR = tmp_path / "uploads"

    client = create_app(RealModelConfig).test_client()
    for name, disease_id in {
        "tomato_late_blight.jpg": "tomato-late-blight",
        "potato_early_blight.jpg": "potato-early-blight",
        "pepper_healthy.jpg": "bell-pepper-healthy",
    }.items():
        data = send(client, name).get_json()["data"]
        assert data["prediction"]["id"] == disease_id
        assert data["threshold"] <= data["confidence"] <= 1

    # A laptop on a desk is not a leaf.
    data = send(client, "not_a_leaf.jpg").get_json()["data"]
    assert data["supported_leaf"] is False
    assert data["prediction"] is None
    # Difficult, but still a leaf: uncertain, not rejected.
    data = send(client, "potato_uncertain.jpg").get_json()["data"]
    assert data["supported_leaf"] is True
    assert data["uncertain"] is True
    assert client.get("/api/model/status").get_json()["data"] == {"ready": True, "loaded": True}


@pytest.mark.skipif(not Config.LABELS_PATH.is_file(), reason="the model is not trained yet")
def test_class_list_is_complete():
    labels = json.loads(Config.LABELS_PATH.read_text(encoding="utf-8"))
    assert sorted(labels.values()) == sorted(CLASS_NAMES)
