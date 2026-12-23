import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_dashboard_loads():
    response = client.get("/")
    assert response.status_code == 200


def test_openapi_documentation_loads():
    response = client.get("/openapi.json")
    assert response.status_code == 200

    data = response.json()
    assert "paths" in data


@pytest.mark.parametrize("endpoint", [
    "/portfolios/",
    "/stocks/",
    "/holdings/",
    "/transactions/",
    "/alerts/",
])
def test_protected_endpoints_require_authentication(endpoint):
    response = client.get(endpoint)
    assert response.status_code in (401, 403)