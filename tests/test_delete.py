from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_removes_event_and_keeps_others():
    storage.clear()
    first = client.post("/items", json={"title": "Кінопоказ просто неба"}).json()
    second = client.post("/items", json={"title": "Лекція про сучасну архітектуру"}).json()

    deleted = client.delete(f"/items/{first['id']}")
    assert deleted.status_code == 204
    assert deleted.content == b""

    assert client.get(f"/items/{first['id']}").status_code == 404
    remaining = client.get("/items").json()
    assert [item["id"] for item in remaining] == [second["id"]]


def test_delete_twice_or_missing_returns_404():
    storage.clear()
    created = client.post("/items", json={"title": "Чернетка виставки"}).json()

    assert client.delete(f"/items/{created['id']}").status_code == 204
    assert client.delete(f"/items/{created['id']}").status_code == 404
    assert client.delete("/items/999").status_code == 404
