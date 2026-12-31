import pytest


@pytest.mark.parametrize(
    "path", ["/", "/detect", "/history", "/dashboard", "/library", "/library/tomato-leaf-mold", "/about"]
)
def test_page_addresses_return_the_react_app(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert b"id='root'" in response.data


def test_javascript_has_the_correct_type(client):
    response = client.get("/assets/app.js")
    assert response.status_code == 200
    assert response.mimetype == "text/javascript"


def test_unknown_page_uses_the_react_not_found_page(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert b"id='root'" in response.data


@pytest.mark.parametrize(
    "path", ["/assets/missing.js", "/assets/../../secret.txt", "/assets/%2e%2e/%2e%2e/secret.txt", "/secret.txt"]
)
def test_missing_files_and_path_traversal_return_404(client, path):
    assert client.get(path).status_code == 404


def test_missing_build_explains_what_to_do(client, dist):
    (dist / "index.html").unlink()
    response = client.get("/")
    assert response.status_code == 503
    assert b"npm run build" in response.data
