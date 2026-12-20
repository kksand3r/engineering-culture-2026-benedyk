from fastapi.testclient import TestClient

from app.main import app
from app.reports import build_csv
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    client.post("/items", json={"title": "Концерт у сквері"})
    client.post("/items", json={"title": "Лекція з архітектури"})

    items = storage.list_all()
    assert len(items) == 2

    output = build_csv(items)
    for item in items:
        assert item.title in output

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert "Концерт у сквері" in response.text
    assert "Лекція з архітектури" in response.text


def test_export_rejects_path_traversal(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    client.post("/items", json={"title": "Виставка"})

    response = client.get("/reports/export.csv?filename=../escape.csv")

    assert response.status_code == 400
    assert not (tmp_path / "escape.csv").exists()
