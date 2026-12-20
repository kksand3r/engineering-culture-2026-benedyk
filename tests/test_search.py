"""Інтеграційні тести пошуку подій за підрядком назви (`GET /items?q=`)."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_case_insensitively():
    storage.clear()
    client.post(
        "/items",
        json={"title": "Вечір Акустичного Джазу", "description": "Камерна сцена"},
    )
    client.post(
        "/items",
        json={"title": "Лекція з історії музики", "description": "Згадується джаз в описі"},
    )

    lower_resp = client.get("/items", params={"q": "джаз"})
    upper_resp = client.get("/items", params={"q": "ДЖАЗ"})

    assert lower_resp.status_code == 200
    assert upper_resp.status_code == 200
    assert [item["title"] for item in lower_resp.json()] == ["Вечір Акустичного Джазу"]
    assert [item["title"] for item in upper_resp.json()] == ["Вечір Акустичного Джазу"]


def test_search_combines_with_status_filter():
    storage.clear()
    client.post("/items", json={"title": "Джаз на даху", "status": "in_progress"})
    client.post("/items", json={"title": "Джаз у філармонії", "status": "done"})
    client.post("/items", json={"title": "Виставка графіки", "status": "in_progress"})

    response = client.get("/items", params={"q": "джаз", "status": "in_progress"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Джаз на даху"]


def test_empty_search_query_returns_all_items():
    storage.clear()
    client.post("/items", json={"title": "Перша подія"})
    client.post("/items", json={"title": "Друга подія"})

    response = client.get("/items?q=")

    assert response.status_code == 200
    assert len(response.json()) == 2
