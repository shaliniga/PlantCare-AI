"""Disease library content and dashboard numbers."""
import pytest

from conftest import CLASS_NAMES, send


def test_library_is_complete(client):
    items = client.get("/api/diseases").get_json()["data"]
    assert len({item["id"] for item in items}) == 10
    for item in items:
        for field in ("description", "symptoms", "treatment", "prevention", "references"):
            assert item[field], f"{item['id']} has no {field}"
        assert item["causes"] or item["is_healthy"]
        assert all(link["url"].startswith("https://") for link in item["references"])


def test_one_disease(client):
    data = client.get("/api/diseases/tomato-leaf-mold").get_json()["data"]
    assert data["name"] == "Leaf Mold"
    response = client.get("/api/diseases/unknown")
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "DISEASE_NOT_FOUND"


def test_statistics_without_records(client):
    data = client.get("/api/statistics").get_json()["data"]
    assert (data["total"], data["healthy"], data["diseased"]) == (0, 0, 0)
    assert [plant["plant"] for plant in data["by_plant"]] == ["Tomato", "Potato", "Bell Pepper"]
    assert data["by_disease"] == data["recent"] == []


@pytest.fixture
def seven_records(client, fake_model):
    names = ["Tomato___Late_blight"] * 3 + ["Potato___Late_blight"] * 2 + ["Tomato___healthy"] * 2
    for name in names:
        probabilities = [0.0] * 10
        probabilities[CLASS_NAMES.index(name)] = 0.9
        fake_model(probabilities)
        send(client)


def test_statistics_match_the_history(client, seven_records):
    data = client.get("/api/statistics").get_json()["data"]
    assert (data["total"], data["healthy"], data["diseased"]) == (7, 2, 5)
    assert data["by_plant"] == [
        {"plant": "Tomato", "healthy": 2, "diseased": 3},
        {"plant": "Potato", "healthy": 0, "diseased": 2},
        {"plant": "Bell Pepper", "healthy": 0, "diseased": 0},
    ]
    # Late blight of tomato and potato are separate, and healthy is not a disease.
    assert data["by_disease"] == [
        {"plant": "Tomato", "disease": "Late Blight", "count": 3},
        {"plant": "Potato", "disease": "Late Blight", "count": 2},
    ]
    history = client.get("/api/history").get_json()["data"]["items"]
    assert data["recent"] == history[:5]


def test_statistics_change_after_deleting(client, seven_records):
    newest = client.get("/api/history").get_json()["data"]["items"][0]
    client.delete(f"/api/history/{newest['id']}")
    data = client.get("/api/statistics").get_json()["data"]
    assert (data["total"], data["healthy"]) == (6, 1)
