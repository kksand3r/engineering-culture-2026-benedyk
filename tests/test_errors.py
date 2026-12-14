from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_validation_error_returns_unified_fields_structure():
    storage.clear()

    response = client.post("/items", json={"title": ""})
    assert response.status_code == 422

    payload = response.json()
    assert isinstance(payload.get("error"), str) and payload["error"]
    assert isinstance(payload.get("fields"), list) and len(payload["fields"]) >= 1

    first_error = payload["fields"][0]
    assert first_error["field"] == "title"
    assert isinstance(first_error.get("reason"), str) and first_error["reason"]


def test_invalid_status_reports_status_field():
    storage.clear()

    response = client.post("/items", json={"title": "Літературний вечір", "status": "archived"})
    assert response.status_code == 422

    fields = response.json().get("fields", [])
    assert any(item.get("field") == "status" and item.get("reason") for item in fields)
