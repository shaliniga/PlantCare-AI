"""Response format, status codes and error handling."""
import pytest


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"success": True, "data": {"status": "ok"}}


def test_model_status_reports_missing_model(client):
    data = client.get("/api/model/status").get_json()["data"]
    assert data == {"ready": False, "loaded": False}


@pytest.mark.parametrize("method, path", [("GET", "/api/predict"), ("DELETE", "/api/health")])
def test_wrong_method(client, method, path):
    response = client.open(path, method=method)
    assert response.status_code == 405
    assert response.get_json()["error"]["code"] == "METHOD_NOT_ALLOWED"
    assert "Allow" in response.headers


@pytest.mark.parametrize("method", ["GET", "POST", "DELETE"])
def test_unknown_endpoint(client, method):
    response = client.open("/api/unknown", method=method)
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "NOT_FOUND"


def test_unexpected_error_hides_details(client, monkeypatch):
    def broken():
        raise RuntimeError("secret path /home/user")

    monkeypatch.setattr("app.services.prediction_service.get_status", broken)
    response = client.get("/api/model/status")
    assert response.status_code == 500
    assert response.get_json()["error"]["code"] == "SERVER_ERROR"
    assert b"secret" not in response.data


def test_browser_must_not_guess_file_types(client):
    assert client.get("/api/health").headers["X-Content-Type-Options"] == "nosniff"
