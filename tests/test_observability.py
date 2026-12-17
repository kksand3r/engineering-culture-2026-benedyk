"""Тести структурованого JSON-логування, X-Request-ID та метрик."""

from __future__ import annotations

import json

from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_metrics_endpoint_and_request_id(capsys):
    storage.clear()
    r1 = client.get("/health")
    r2 = client.get("/items/99999")

    assert r1.status_code == 200
    assert r2.status_code == 404
    assert r1.headers.get("X-Request-ID")
    assert r2.headers.get("X-Request-ID")
    assert r1.headers["X-Request-ID"] != r2.headers["X-Request-ID"]

    captured = capsys.readouterr().out.strip().splitlines()
    records = [json.loads(line) for line in captured]
    assert len(records) >= 2
    assert records[-2]["level"] == "info"
    assert records[-2]["request_id"] == r1.headers["X-Request-ID"]
    assert records[-1]["level"] == "warning"
    assert records[-1]["status"] == 404

    metrics_resp = client.get("/metrics")
    assert metrics_resp.status_code == 200
    data = metrics_resp.json()
    assert data["requests_total"] >= 2
    assert "errors_total" in data
    assert isinstance(data["status_codes"], dict)
    assert isinstance(data["duration_ms_p95"], float)


def test_middleware_logs_unhandled_exception(capsys):
    crash_router = APIRouter()

    @crash_router.get("/_test_crash")
    def _crash() -> None:
        raise RuntimeError("boom")

    app.include_router(crash_router)
    crash_client = TestClient(app, raise_server_exceptions=False)

    response = crash_client.get("/_test_crash")
    assert response.status_code == 500

    captured = capsys.readouterr().out.strip().splitlines()
    last_record = json.loads(captured[-1])
    assert last_record["level"] == "error"
    assert last_record["status"] == 500
    assert last_record["error"] == "RuntimeError"
