"""Інтеграційні тести HTTP-ендпойнтів сервісу «Афіша подій»."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_event_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_create_event_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_create_event_with_too_long_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "А" * 201})

    assert response.status_code == 422


def test_filter_by_unknown_status_returns_422():
    storage.clear()

    response = client.get("/items?status=archived")

    assert response.status_code == 422


def test_combined_status_filter_and_descending_sort():
    storage.clear()
    client.post("/items", json={"title": "Ранній анонс", "status": "in_progress"})
    client.post("/items", json={"title": "Чернетка", "status": "new"})
    client.post("/items", json={"title": "Пізній анонс", "status": "in_progress"})

    response = client.get("/items?status=in_progress&sort=-created_at")

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Пізній анонс", "Ранній анонс"]


def test_create_event_with_too_long_description_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Концерт", "description": "А" * 2001})

    assert response.status_code == 422
