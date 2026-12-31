"""Saving, searching and deleting detections."""
import sqlite3

import pytest

from app import create_app, database
from conftest import CLASS_NAMES, send


def predict_class(client, fake_model, class_name, confidence=0.9):
    probabilities = [0.0] * 10
    probabilities[CLASS_NAMES.index(class_name)] = confidence
    fake_model(probabilities)
    return send(client).get_json()["data"]


def get_items(client, **filters):
    return client.get("/api/history", query_string=filters).get_json()["data"]["items"]


def uploads(app):
    folder = app.config["UPLOAD_DIR"]
    return list(folder.iterdir()) if folder.exists() else []


@pytest.fixture
def three_records(client, fake_model):
    for name in ("Tomato___Late_blight", "Potato___Late_blight", "Tomato___healthy"):
        assert predict_class(client, fake_model, name)["saved"] is True


def test_empty_history(client):
    assert client.get("/api/history").get_json()["data"] == {"items": [], "total": 0}


def test_reliable_result_is_saved_with_its_image(client, fake_model):
    predict_class(client, fake_model, "Tomato___Late_blight")
    item = get_items(client)[0]
    assert (item["plant"], item["disease"]) == ("Tomato", "Late Blight")
    assert item["is_healthy"] is False
    assert item["confidence"] == 0.9
    assert item["created_at"].endswith("Z")
    image = client.get(item["image_url"])
    assert image.status_code == 200
    assert image.mimetype == "image/jpeg"


def test_uncertain_result_is_not_saved(client, app, fake_model):
    assert predict_class(client, fake_model, "Tomato___healthy", 0.5)["saved"] is False
    assert get_items(client) == []
    assert uploads(app) == []


@pytest.mark.parametrize("filters, expected", [
    ({}, ["Tomato Healthy", "Potato Late Blight", "Tomato Late Blight"]),  # newest first
    ({"search": "BLIGHT"}, ["Potato Late Blight", "Tomato Late Blight"]),
    ({"search": "tomato late"}, ["Tomato Late Blight"]),
    ({"plant": "Tomato"}, ["Tomato Healthy", "Tomato Late Blight"]),
    ({"status": "healthy"}, ["Tomato Healthy"]),
    ({"status": "diseased", "plant": "Potato"}, ["Potato Late Blight"]),
    ({"search": "%"}, []),
    ({"search": "' OR 1=1 --"}, []),
    ({"plant": "Tomato' OR '1'='1"}, []),
])
def test_filters(client, three_records, filters, expected):
    names = [f"{item['plant']} {item['disease']}" for item in get_items(client, **filters)]
    assert names == expected


def test_invalid_status(client):
    assert client.get("/api/history?status=sick").status_code == 400


def test_delete_one(client, app, three_records):
    item = get_items(client)[1]
    assert client.delete(f"/api/history/{item['id']}").status_code == 200
    assert item["id"] not in [other["id"] for other in get_items(client)]
    assert len(uploads(app)) == 2
    assert client.get(item["image_url"]).status_code == 404
    response = client.delete(f"/api/history/{item['id']}")
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "RECORD_NOT_FOUND"


def test_clear_history(client, app, three_records):
    unrelated = app.config["UPLOAD_DIR"] / "keep.txt"
    unrelated.write_text("not part of the history")
    assert client.delete("/api/history").get_json()["data"] == {"deleted": 3}
    assert client.get("/api/history").get_json()["data"]["total"] == 0
    assert uploads(app) == [unrelated]


def test_history_survives_a_restart(app, client, three_records):
    restarted = create_app(type("SameConfig", (), dict(app.config)))
    assert len(get_items(restarted.test_client())) == 3


def test_result_is_shown_even_if_saving_fails(client, app, fake_model, monkeypatch):
    def broken(*_args):
        raise sqlite3.OperationalError("disk full")

    monkeypatch.setattr(database, "add_detection", broken)
    data = predict_class(client, fake_model, "Tomato___healthy")
    assert data["prediction"]["id"] == "tomato-healthy"
    assert data["saved"] is False
    assert uploads(app) == []


def test_uploads_folder_does_not_expose_other_files(client, app):
    app.config["UPLOAD_DIR"].mkdir()
    for path in ("/uploads/../test.db", "/uploads/%2e%2e/test.db", "/uploads/..%2ftest.db"):
        assert client.get(path).status_code == 404


@pytest.mark.parametrize("record_id", ["0", "abc", "-1", "9" * 30])
def test_delete_with_impossible_id(client, record_id):
    assert client.delete(f"/api/history/{record_id}").status_code == 404
